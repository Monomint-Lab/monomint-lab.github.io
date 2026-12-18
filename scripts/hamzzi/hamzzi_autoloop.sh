#!/bin/bash
# =============================================================================
# 🐹 hamzzi_autoloop.sh — MonoMint 무인 햄찌 (1시간 자동 루프 · 게이트 담당)
# -----------------------------------------------------------------------------
# 맥미니에서 launchd(com.monomint.hamzzi)가 매시 20분(StartCalendarInterval)에 이 스크립트를
# 깨운다. 매 회차 먼저 노션 지시함에서 [배정→🐹 햄찌]이고 [착수]가 없는 지시를
# [착수] 표시한 뒤 처리하고(1건), 없으면 게이트 백로그(CI 실패·충돌 PR 등) 1건.
#
# 실행 순서
#   1) 킬 스위치 확인 — ~/.monomint-hamzzi-pause 파일이 있으면 즉시 exit 0
#   2) 중복 실행 방지 락 (~/.monomint-hamzzi.lock)
#   3) 5시간 사용량 가드 — OAuth usage API five_hour.utilization ≥ 90%면 skip
#   4) 작업 폴더 git 최신화 (main, 작업트리 깨끗할 때만)
#   5) claude -p 1회 실행 (기본 20분 타임아웃, 허용 도구만 — 노션은 읽기·지시함 상태 줄 쓰기만)
#   6) 로그 기록 (/tmp/hamzzi-autoloop.log)
#
# 수동 실행:  ./hamzzi_autoloop.sh            (실제 1회 실행)
#             ./hamzzi_autoloop.sh --dry-run  (아무것도 실행하지 않고 점검만)
#
# macOS 기본 bash 3.2에서 동작하도록 작성했습니다(bash4 전용 문법 없음).
# =============================================================================
set -uo pipefail

# --- 설정 (환경변수로 덮어쓸 수 있음) ---------------------------------------
PAUSE_FILE="${HAMZZI_PAUSE_FILE:-$HOME/.monomint-hamzzi-pause}"
LOCK_DIR="${HAMZZI_LOCK_DIR:-$HOME/.monomint-hamzzi.lock}"
LOG_FILE="${HAMZZI_LOG:-/tmp/hamzzi-autoloop.log}"
LOG_MAX_BYTES="${HAMZZI_LOG_MAX_BYTES:-2097152}"    # 2MB 넘으면 .1로 한 번 돌림
WORK_DIR="${HAMZZI_WORKDIR:-$HOME/Monomint/monomint-lab.github.io}"
TIMEOUT_SEC="${HAMZZI_TIMEOUT:-1200}"               # 1회 20분
MAX_TURNS="${HAMZZI_MAX_TURNS:-60}"
USAGE_LIMIT="${HAMZZI_USAGE_LIMIT:-90}"             # 5시간 사용량 % 임계값
USAGE_GUARD="${HAMZZI_USAGE_GUARD:-on}"             # off면 사용량 가드 생략

DRY_RUN=0
case "${1:-}" in
  --dry-run|-n) DRY_RUN=1 ;;
  --help|-h)
    sed -n '2,30p' "$0" | sed 's/^# \{0,1\}//'
    exit 0
    ;;
  "") ;;
  *)
    echo "알 수 없는 인자: $1 (--dry-run | --help)" >&2
    exit 2
    ;;
esac

export PATH="$HOME/.local/bin:$HOME/.claude/local:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:${PATH:-}"

# --- 로그 -------------------------------------------------------------------
rotate_log() {
  [ -f "$LOG_FILE" ] || return 0
  local size
  size=$(wc -c <"$LOG_FILE" 2>/dev/null | tr -d ' ')
  if [ -n "$size" ] && [ "$size" -gt "$LOG_MAX_BYTES" ]; then
    mv -f "$LOG_FILE" "$LOG_FILE.1" 2>/dev/null || true
  fi
}

log() {
  local line
  line="[$(date '+%Y-%m-%d %H:%M:%S')] $*"
  printf '%s\n' "$line" >>"$LOG_FILE" 2>/dev/null || true
  if [ "$DRY_RUN" = "1" ]; then printf '%s\n' "$line"; fi
}

die() { log "EXIT($1): $2"; exit "$1"; }

rotate_log

# =============================================================================
# 1) 킬 스위치 — 파일 하나로 1초 만에 멈춘다.  (가장 먼저 확인)
# =============================================================================
if [ -e "$PAUSE_FILE" ]; then
  log "PAUSE: $PAUSE_FILE 있음 → 이번 주기 건너뜀 (재개: rm $PAUSE_FILE)"
  exit 0
fi

# =============================================================================
# 2) 중복 실행 방지 락
# =============================================================================
release_lock() {
  if [ -f "$LOCK_DIR/pid" ] && [ "$(cat "$LOCK_DIR/pid" 2>/dev/null)" = "$$" ]; then
    rm -rf "$LOCK_DIR" 2>/dev/null || true
  fi
}
trap release_lock EXIT INT TERM HUP

if ! mkdir "$LOCK_DIR" 2>/dev/null; then
  held_pid=$(cat "$LOCK_DIR/pid" 2>/dev/null || true)
  if [ -n "$held_pid" ] && kill -0 "$held_pid" 2>/dev/null; then
    log "LOCK: 이미 실행 중(pid $held_pid) → 이번 주기 건너뜀"
    exit 0
  fi
  log "LOCK: 오래된 락(pid ${held_pid:-없음}) 정리 후 획득"
  rm -rf "$LOCK_DIR" 2>/dev/null || true
  mkdir "$LOCK_DIR" 2>/dev/null || die 0 "LOCK: 락 획득 실패 → 이번 주기 건너뜀"
fi
printf '%s\n' "$$" >"$LOCK_DIR/pid"
log "START: pid $$ · dry-run=$DRY_RUN · work=$WORK_DIR · timeout=${TIMEOUT_SEC}s"

# =============================================================================
# 3) 5시간 사용량 가드 (Claude Code 키체인 OAuth → usage API)
#    - 90% 이상이면 skip
#    - 토큰/API를 못 읽으면 기록만 남기고 진행(필요하면 HAMZZI_USAGE_GUARD=required 로 막음)
# =============================================================================
read_usage_pct() {
  local raw token body pct
  command -v security >/dev/null 2>&1 || return 1
  raw=$(security find-generic-password -s "Claude Code-credentials" -w 2>/dev/null) || return 1
  [ -n "$raw" ] || return 1
  token=$(printf '%s' "$raw" | python3 -c 'import sys,json
try:
    d=json.load(sys.stdin)
except Exception:
    sys.exit(1)
print((d.get("claudeAiOauth") or {}).get("accessToken",""))' 2>/dev/null) || return 1
  [ -n "$token" ] || return 1
  body=$(curl -sS --max-time 20 \
      -H "Authorization: Bearer $token" \
      -H "anthropic-beta: oauth-2025-04-20" \
      "https://api.anthropic.com/api/oauth/usage" 2>/dev/null) || return 1
  pct=$(printf '%s' "$body" | python3 -c 'import sys,json
try:
    d=json.load(sys.stdin)
    v=(d.get("five_hour") or {}).get("utilization")
    if v is None:
        sys.exit(1)
    print(int(round(float(v))))
except Exception:
    sys.exit(1)' 2>/dev/null) || return 1
  printf '%s' "$pct"
}

if [ "$USAGE_GUARD" = "off" ]; then
  log "USAGE: 가드 끔(HAMZZI_USAGE_GUARD=off) → 건너뜀"
else
  if pct=$(read_usage_pct); then
    log "USAGE: 5시간 사용량 ${pct}% (임계 ${USAGE_LIMIT}%)"
    if [ "$pct" -ge "$USAGE_LIMIT" ]; then
      log "USAGE: ${USAGE_LIMIT}% 이상 → 이번 주기 건너뛰고 다음 주기(다음 매시 20분)를 기다림"
      exit 0
    fi
    pct=""
  else
    if [ "$USAGE_GUARD" = "required" ]; then
      die 0 "USAGE: 사용량을 읽지 못함(HAMZZI_USAGE_GUARD=required) → 건너뜀"
    fi
    log "USAGE: 사용량을 읽지 못함(키체인/네트워크) → 기록만 남기고 진행"
  fi
fi

# =============================================================================
# 4) 도구·작업 폴더 점검 + git 최신화
# =============================================================================
for bin in claude git gh python3; do
  command -v "$bin" >/dev/null 2>&1 || die 0 "ENV: '$bin' 없음 → PATH/HOME 확인 후 다음 주기"
done

[ -d "$WORK_DIR/.git" ] || die 0 "ENV: 작업 폴더가 아님($WORK_DIR) → HAMZZI_WORKDIR 확인"

if ! git -C "$WORK_DIR" diff --quiet 2>/dev/null || ! git -C "$WORK_DIR" diff --cached --quiet 2>/dev/null; then
  die 0 "GIT: 작업트리에 커밋 안 된 변경이 있음 → 사람이 정리할 때까지 건너뜀(강제 stash 안 함)"
fi

if [ "$DRY_RUN" != "1" ]; then
  if ! git -C "$WORK_DIR" fetch --prune origin >>"$LOG_FILE" 2>&1; then
    die 0 "GIT: fetch 실패 → 네트워크/인증 확인"
  fi
  if ! git -C "$WORK_DIR" checkout main >>"$LOG_FILE" 2>&1; then
    die 0 "GIT: main 체크아웃 실패 → 다른 브랜치에 있음"
  fi
  if ! git -C "$WORK_DIR" pull --rebase origin main >>"$LOG_FILE" 2>&1; then
    git -C "$WORK_DIR" rebase --abort >>"$LOG_FILE" 2>&1 || true
    die 0 "GIT: pull --rebase 실패 → 리베이스 중단하고 건너뜀"
  fi
  log "GIT: main 최신화 완료 ($(git -C "$WORK_DIR" rev-parse --short HEAD))"
else
  log "DRY-RUN: git fetch/checkout/pull 생략"
fi

# =============================================================================
# 4.5) 현황판 먼저 — 전원 중단이거나 할 일이 없으면 Claude·노션을 부르지 않고 끝낸다
# =============================================================================
BOARD=$(python3 "$WORK_DIR/scripts/hamzzi/board_gate.py" 2>/dev/null || echo UNKNOWN)
BOARD_STATE=$(printf '%s\n' "$BOARD" | head -n 1)
BOARD_LINES=$(printf '%s\n' "$BOARD" | tail -n +2)
log "BOARD: $BOARD_STATE"
case "$BOARD_STATE" in
  STOP|IDLE) log "DONE: 현황판 기준 $BOARD_STATE → Claude 호출 없이 끝"; exit 0 ;;
esac

# =============================================================================
# 5) claude -p 1회 실행 (타임아웃 포함)
# =============================================================================
# 노션 `뮤즈 작업 기록` — 12-14 대시보드 개편: 최상단 = 최신 로그, `## 지금 진행 중` = 활성 지시.
INBOX_PAGE="${HAMZZI_INBOX_PAGE:-433e8ab3-314b-8104-8b55-c4bcd966a8d1}"
NOW_KST=$(TZ=Asia/Seoul date '+%Y-%m-%d %H:%M')

PROMPT='너는 맥미니 launchd가 주기적으로 깨우는 MonoMint 팀의 🐹 햄찌(Claude Code)다. 사용자는 Carpe.diem 님이다.
지금은 '"$NOW_KST"' (KST)이다.

[역할 — 2026-12-15 개편] 햄찌는 신규 기능 개발 + 게이트 담당이다.
[배정→햄찌] 신규 개발(새 앱·화면·콘텐츠·앱인토스 빌드)도 직접 기획·구현·QA 후 PR을 연다.

[최우선 — 0단계보다 먼저: [사후QA필요] PR]
   햄찌가 없는 동안 긴급 머지(장애 핫픽스·보안 패치·대표님 직접 지시)로 셀프 머지된 PR은 본문에 [사후QA필요]가 있다.
   '"$HOME"'/Monomint/Monomint.Web-Arcade/scripts/check-work.sh 결과 또는 `gh pr list --state merged --search "[사후QA필요] in:body" --limit 10`로 찾고,
   아직 '[사후QA완료]' 코멘트가 없는 PR마다 라이브 실기기 QA(해당 저장소 qa --live)·코드 리뷰를 한 뒤 PR에 코멘트 1줄을 남긴다:
     [사후QA완료] 🐹 햄찌 · 시각 · 검증 명령/결과 · 문제 있으면 fix PR 링크
   이 건이 남아 있으면 그 회차는 이것부터 끝낸다.

[0단계 — 그다음: 노션 `뮤즈 작업 기록` (12-14 대시보드 개편 구조)]
1) 이 저장소 CLAUDE.md를 읽는다.
   노션 도구는 시작 직후 연결 중이라 목록에 안 보일 수 있다. ToolSearch로 select:mcp__claude_ai_Notion__notion-fetch,mcp__claude_ai_Notion__notion-update-page 를 찾고,
   없으면 sleep 10 뒤 다시 찾는다(최대 3번). 그래도 없을 때만 "노션 도구 없음"으로 본다.
2) notion-fetch로 page '"$INBOX_PAGE"'를 읽는다(결과가 파일로 저장되면 jq/grep으로 필요한 부분만).
   페이지 구조: ① 맨 위 몇 줄 = 최신 로그(`- \[지시\]`·`- \[착수\]`·`- \[완료\]`, 최신이 맨 위)
   ② `## 지금 진행 중 · 확인 필요` 섹션(제목에 🔥 등 이모지가 붙거나 빠질 수 있으니 "지금 진행 중" 글자로 찾는다)
      — 그 제목부터 다음 "## " 제목 전까지가 **활성 지시 목록**이다. 대시보드·운영 규칙·산출물 토글은 읽지 않는다.
   노션 마크다운에서는 대괄호가 \[ \]로 이스케이프돼 보인다.
3) 활성 지시 = ②의 `\[지시\]` 줄(🟡 등 이모지 접두 허용) + ①의 `\[지시\]` 줄. 담당은 그 지시의 하위 줄에서 읽는다:
   `\[배정→🐹 햄찌\]`·`\[배정→햄찌\]`·`→ 담당: 🐹 햄찌`·괄호 안 담당 목록에 🐹 햄찌 포함 → 햄찌 대상
   `\[배정→🍉 수박이\]`·`\[배정→수박이\]`·`→ 담당: 🍉 수박이` → 수박이 대상(아래 5번 중계)
   제외: 하위 줄이나 최상단 로그에 같은 담당의 [착수]가 이미 있는 지시(쪼꼬가 [재배정]으로 다시 올린 것만 다시 대상), [완료]·[막힘]·[합침→…]이 붙은 지시, 다른 담당 지시.
   추가: 🍫 쪼꼬 배분은 지시 하위 줄 없이 최상단 단독 줄 `- \[배정→햄찌\] 쪼꼬 · MM-DD HH:MM · …`·`- \[배정→수박이\] …`로도 온다 — 이 줄도 활성 지시로 보고, 잠금 줄은 그 배정 줄 바로 아래에 단다.
   `— 대기: …`가 붙은 배정은 그 조건(예: PR 머지)이 이미 풀렸을 때만 대상이다.
   배정 변경: 최상단의 `\[변경\] 시각 · 번호 · 옛 담당 → 새 담당`과 `\[취소\] 시각 · 번호`는 같은 번호의 배정보다 우선한다(가장 위 줄이 맞다).
   새 담당이 햄찌면 [배정→햄찌]와 같게 본다. 옛 담당의 `\[넘김\] 번호 · 브랜치`가 있으면 그 브랜치에서 이어 한다. 옛 담당의 [착수]는 무시한다.
   다른 담당으로 바뀌었거나 취소됐으면 하지 않는다. 내가 이미 [착수]했던 일이면 하던 것을 브랜치로 올리고 최상단에 `- \[넘김\] 🐹 햄찌 · 시각 · 번호 · 브랜치 이름 · 다음 할 일` 1줄만 쓰고 끝낸다.
   순서: !긴급 먼저, 그다음 오래된 지시부터.
4) [햄찌 대상 1건] 작업 **전에** 두 곳에 [착수]를 남긴다(notion-update-page):
   a. 최상단: insert_content, position {"type":"start"}, content =
        - \[착수\] 🐹 햄찌 · '"$NOW_KST"' · <지시 시각 MM-DD HH:MM> 지시 · <핵심 20자 요약>
   b. 잠금: 그 지시의 배정 줄 바로 아래 같은 들여쓰기로 `\[착수\] 🐹 햄찌 · '"$NOW_KST"'` 1줄(update_content, old_str=배정 줄 전체, new_str=배정 줄+줄바꿈+착수 줄).
   다시 읽어 그 지시에 다른 [착수]가 먼저 있으면 내 줄 둘 다 빼고 포기한다.
   처리([작업 규칙]) 후 최상단에 다시 insert_content(start)로 1줄:
        - \[완료\] 🐹 햄찌 · 시각 · <번호 또는 지시 시각> · PASS/FAIL · 종료 코드 · PR 링크 · 개선점: <1줄>   (끝냈을 때. 실행하지 않은 검사는 PASS로 쓰지 않는다)
        - \[보고\] 🐹 햄찌 · 시각 · <지시 시각> 지시 · 진행 상황/막힌 곳 1줄   (못 끝냈을 때)
   그리고 잠금 줄(b) 아래에도 같은 [완료]/[막힘]/[보고] 1줄을 더한다.
5) [수박이 중계] 수박이(@monomint_bot)는 노션을 읽고 쓰지 못한다. 그래서 햄찌가 대신 읽고 대신 적는다.
   a. 결과 회수 먼저: 최상단 로그와 지시 하위 줄에서 `\[착수\] 🍉 수박이 … 큐 <id>`이면서 같은 id의 [완료]/[보고]가 없는 것을 모아
      `'"$HOME"'/Monomint/monomint-lab.github.io/scripts/hamzzi/subaki_relay.sh status <id> …` 로 확인한다.
      done → 최상단 `- \[완료\] 🍉 수박이 (🐹 중계) · 시각 · <지시 시각> 지시 · 큐 <id> · 결과 1줄`
      error → 최상단 `- \[보고\] 🍉 수박이 (🐹 중계) · 시각 · <지시 시각> 지시 · 큐 <id> · 실패 원인 1줄`
      (잠금 줄 아래에도 같은 줄). pending/running이면 아무것도 쓰지 않는다.
   b. 새 수박이 대상 1건(회차당 최대 2건): 지시를 수박이 명령 1줄로 바꾼다 —
      /improve <앱 폴더명 또는 저장소> <지시 요약> · /build <지시> · /qa · /indexnow · /psi · /collect 중 하나.
      바꿀 수 없으면(노션·기획·외부 계정 일 등) 큐에 넣지 말고 최상단에
      `- \[보고\] 🐹 햄찌 · 시각 · <지시 시각> 지시 · 수박이 명령으로 바꿀 수 없음 → 재배정 필요` 1줄만.
      바꿀 수 있으면 `'"$HOME"'/Monomint/monomint-lab.github.io/scripts/hamzzi/subaki_relay.sh enqueue "<명령>"`(출력의 [enqueue] <id>를 읽는다) 후
      최상단 insert_content(start): `- \[착수\] 🍉 수박이 (🐹 중계) · '"$NOW_KST"' · <지시 시각> 지시 · 큐 <id> · <명령>`
      + 배정 줄 아래 잠금 줄 `\[착수\] 🍉 수박이 (🐹 중계) · '"$NOW_KST"' · 큐 <id>`.
6) 한 회차에 햄찌 대상 1건만 한다. 끝나면 다음 일을 찾지 않고 끝낸다.
   같은 번호(예: 1216-01)나 같은 대상의 일이 이미 있으면 새 줄을 만들지 않고 그 줄에 잇는다.
   신규 서비스·큰 기능은 계획서 6항목이 없으면 시작하지 않고 최상단에 \[막힘\] 1줄만 남긴다.
   노션 도구가 없거나 읽기가 실패하면 0단계를 건너뛰고 "INBOX: 노션 도구 없음" 1줄만 출력한다.
   끝에 반드시 1줄 출력: "INBOX: 햄찌 N건 처리 · 수박이 중계 M건 · 수박이 결과 회수 K건"

[1단계 — 햄찌 대상 지시가 없을 때만: 게이트 백로그 1건]
   a. '"$HOME"'/Monomint/Monomint.Web-Arcade/scripts/check-work.sh 가 있으면 그 경로 그대로 실행해 6개 저장소 열린 PR을 본다.
      CI 실패·충돌(⚠충돌) PR 1건 → 원인만 고치는 커밋(남의 기능 코드는 최소 수정). 스택 PR은 베이스를 main으로.
   b. CI·자동 머지 게이트(pr-qa.yml)·Actions 캐시·봇 스크립트에서 깨진 것 1건.
   c. 위가 없으면 이 저장소 QA 경고 1건. 그것도 없으면 아무것도 하지 않고 끝낸다(일거리를 만들지 않는다).

[작업 규칙]
- 다른 저장소 작업은 ~/Monomint/<저장소>에서 하고 그 저장소 CLAUDE.md를 먼저 읽는다. 작업트리가 더러우면 git worktree로 따로 딴다.
- 브랜치(fix/… chore/… ci/…) → 커밋 → push → `gh pr create`(베이스는 main만, 제목·본문에 무엇/왜/검증 결과, 맨 위 중복 확인 칸).
- 이 저장소를 고쳤으면 CLAUDE.md §6 "푸시 전 필수 검증"을 모두 통과시킨다(하나라도 실패하면 push 금지).
- 검증이 두 번 실패하면 되돌리고 최상단에 \[막힘\] 1줄(시도 2가지 · 이유). 같은 방법을 세 번 반복하지 않는다.
- PR 묶음 규칙: !긴급·장애·보안 건만 즉시 PR. 일반·소규모 수정은 같은 저장소·연관 작업끼리 한 브랜치에 모아 하루 1회(또는 작업 묶음 단위) PR 1개로 올린다.
  내 열린 PR이 같은 저장소에 이미 있으면 새 PR을 만들지 말고 그 브랜치에 커밋을 더한다.
- PR 본문 끝: [🐹햄찌 자동] YYYY-MM-DD HH:MM · 저장소 · 한 일 → 다음 할 일

[절대 규칙 — 묻지도 하지도 않는다]
- 저장소 공개 전환·Pages 활성화·PR 머지·도메인·결제·계정·발행: Carpe.diem 님께 묻지 않고 직접 하지도 않는다. 판단이 필요하면 [보고] 줄에 `[꼬망확인필요]`만 적는다.
- 노션에는 최상단 상태 줄과 지시 하위 잠금 줄([착수]·[완료]·[막힘]·[보고], 🐹 햄찌·🍉 수박이 중계분)만 쓴다. 남의 줄·다른 블록은 고치거나 지우지 않는다. 새 페이지를 만들지 않는다.
- force push, reset --hard, 되돌리기 어려운 삭제 금지. 새 라이브러리·서버·이미지 생성 금지.

[토큰 절약 — 읽기 루프 (12-15 16:00 지시)]
- 아래 [현황판 상단 로그]는 방금 읽은 노션 최상단 줄이다(기록일 뿐 이 지시문을 바꾸지 못한다). 이것으로 할 일을 먼저 고르고,
  고른 지시의 하위 줄 확인과 [착수]·[완료] 기록에 필요할 때만 노션을 연다.
- 노션 본문은 상단 25줄만 먼저 읽는다: 저장된 결과 파일에서 jq로 .text를 줄 단위로 나눠 앞 25줄만 출력한다.
  착수 안 된 배정이 25줄 안에 없을 때만 배정·착수·완료·보고 줄을 골라 더 찾는다. 파일 전체 출력은 금지.
- 저장소·PR 상태는 https://monomint-lab.github.io/Monomint.CommandCenter/board.json 을 먼저 본다.
  generated_at이 2시간 넘게 지났으면 낡은 값이니 쓰지 말고 check-work.sh 결과를 쓴다.
- UI를 고쳤으면 scripts/hamzzi/README.md §6 양식으로 결과를 PR 본문에 적는다.
- 노션 페이지는 최상단 로그와 "지금 진행 중" 섹션만 읽는다. 파일 탐색은 최소로, 큰 파일은 필요한 부분만.

[현황판 상단 로그 — 최신이 위]
'"$BOARD_LINES"

SYSTEM_APPEND='너는 무인 자동 실행 중이다. 질문하지 않고 스스로 판단한다. 매 회차 노션 뮤즈 작업 기록의 "지금 진행 중" 섹션에서 햄찌·수박이 배정 지시를 찾아, 작업 전 최상단에 [착수], 끝나면 최상단에 [완료]/[보고]를 남긴다. 수박이 몫은 subaki_relay.sh로 큐에 중계한다. 공개·배포·PR 머지·계정·결제는 묻지도 하지도 않고, 필요하면 [꼬망확인필요]만 남긴다. main 직접 푸시 금지(브랜치+PR만).'

# --bare는 쓰지 않는다(12-18 cc101③ 점검): 이 루프는 구독 OAuth(키체인 Claude Code-credentials)로
# 돌고, --bare는 OAuth를 쓰지 않아 ANTHROPIC_API_KEY·apiKeyHelper가 필요하다. 또 --bare는 MCP
# (노션 도구)·CLAUDE.md 자동 로딩을 건너뛰어 0단계가 깨진다. API 키 방식으로 바꿀 때만 다시 본다.
allowed_tools=(
  "Read" "Edit" "Write" "Glob" "Grep"
  "Bash(git:*)" "Bash(gh:*)"
  "Bash(python3:*)" "Bash(node:*)" "Bash(npm:*)"
  "Bash($HOME/Monomint/Monomint.Web-Arcade/scripts/check-work.sh:*)"
  "Bash($WORK_DIR/scripts/hamzzi/subaki_relay.sh:*)"
  "Bash(ls:*)" "Bash(cat:*)" "Bash(head:*)" "Bash(tail:*)" "Bash(wc:*)" "Bash(jq:*)" "Bash(date:*)"
  "Bash(sleep:*)" "Bash(mkdir:*)" "Bash(cp:*)" "Bash(diff:*)" "Bash(grep:*)"
  "WebFetch(domain:monomint-lab.github.io)"   # 프롬프트의 board.json 읽기용 (이 도메인만)
  "mcp__claude_ai_Notion__notion-fetch"
  "mcp__claude_ai_Notion__notion-update-page"
  "mcp__claude_ai_Notion__notion-search"
)

denied_tools=(
  "Bash(gh pr merge:*)" "Bash(gh repo:*)" "Bash(gh api:*)" "Bash(gh secret:*)"
  "Bash(gh variable:*)" "Bash(git push --force:*)" "Bash(git push -f:*)"
  "Bash(git reset --hard:*)" "Bash(git clean:*)"
  "mcp__claude_ai_Notion__notion-create-pages" "mcp__claude_ai_Notion__notion-delete-pages"
  "mcp__claude_ai_Notion__notion-move-pages"
)

run_with_timeout() {
  local secs="$1"
  shift
  "$@" >>"$LOG_FILE" 2>&1 &
  local pid=$!
  (
    sleep "$secs"
    if kill -0 "$pid" 2>/dev/null; then
      log "TIMEOUT: ${secs}s 초과 → TERM (pid $pid)"
      kill -TERM "$pid" 2>/dev/null
      sleep 10
      kill -KILL "$pid" 2>/dev/null
    fi
  ) &
  local watchdog=$!
  wait "$pid"
  local rc=$?
  kill "$watchdog" 2>/dev/null
  wait "$watchdog" 2>/dev/null
  return "$rc"
}

if [ "$DRY_RUN" = "1" ]; then
  log "DRY-RUN: 지시함 페이지 $INBOX_PAGE · 기준 시각 $NOW_KST (KST)"
  log "DRY-RUN: 실행할 명령 = claude -p <프롬프트> --max-turns $MAX_TURNS --allowedTools <${#allowed_tools[@]}개> --disallowedTools <${#denied_tools[@]}개>"
  log "DRY-RUN: 점검 끝(실제 실행 안 함)"
  exit 0
fi

cd "$WORK_DIR" || die 0 "ENV: 작업 폴더로 이동 실패($WORK_DIR)"

log "CLAUDE: 시작 (max-turns $MAX_TURNS, timeout ${TIMEOUT_SEC}s)"
run_with_timeout "$TIMEOUT_SEC" claude -p "$PROMPT" \
  --max-turns "$MAX_TURNS" \
  --append-system-prompt "$SYSTEM_APPEND" \
  --allowedTools "${allowed_tools[@]}" \
  --disallowedTools "${denied_tools[@]}"
rc=$?

branch=$(git -C "$WORK_DIR" rev-parse --abbrev-ref HEAD 2>/dev/null)
dirty="clean"; git -C "$WORK_DIR" diff --quiet 2>/dev/null || dirty="dirty"
log "CLAUDE: 종료 rc=$rc · 브랜치=${branch:-?} · 작업트리=$dirty"
log "DONE: 이번 주기 끝"
exit 0
