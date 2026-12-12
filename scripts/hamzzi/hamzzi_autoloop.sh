#!/bin/bash
# =============================================================================
# 🐹 hamzzi_autoloop.sh — MonoMint 무인 햄찌 (5시간 자동 루프, 1회 = 백로그 1건)
# -----------------------------------------------------------------------------
# 맥미니에서 launchd(com.monomint.hamzzi)가 18,000초(5시간)마다 이 스크립트를
# 깨워, 노션 백로그/저장소 개선 1건을 PR로 올리고 끝난다.
#
# 실행 순서
#   1) 킬 스위치 확인 — ~/.monomint-hamzzi-pause 파일이 있으면 즉시 exit 0
#   2) 중복 실행 방지 락 (~/.monomint-hamzzi.lock)
#   3) 5시간 사용량 가드 — OAuth usage API five_hour.utilization ≥ 90%면 skip
#   4) 작업 폴더 git 최신화 (main, 작업트리 깨끗할 때만)
#   5) claude -p 1회 실행 (기본 20분 타임아웃, 허용 도구만)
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
      log "USAGE: ${USAGE_LIMIT}% 이상 → 이번 주기 건너뛰고 다음 5시간을 기다림"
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
# 5) claude -p 1회 실행 (타임아웃 포함)
# =============================================================================
PROMPT='너는 맥미니에서 5시간마다 혼자 깨어나는 MonoMint 팀의 🐹 햄찌(Claude Code)다.
이번 회차에는 딱 1건만 끝내고 멈춘다. 사용자는 Carpe.diem 님이다.

[이번 회차 절차]
1) 먼저 이 저장소의 CLAUDE.md를 읽고 규칙을 그대로 따른다.
2) 백로그 1건을 위에서부터 첫 번째로 고른다.
   a. `gh pr list --state open`의 열린 PR 중 CI 실패·충돌이 있는 것 → 원인 수정
   b. 노션 도구(MCP)가 연결돼 있으면 `뮤즈 작업 기록`(433e8ab3-314b-8104-8b55-c4bcd966a8d1)의 대기 항목 1건
   c. docs/specs/에서 아직 구현되지 않은 스펙 1건
   d. 위가 없으면 이 저장소 QA 경고/개선 1건
3) 브랜치를 딴다(feat/… 또는 fix/…). 손댄 범위 밖 파일은 건드리지 않는다.
4) 구현 뒤 저장소 검증을 모두 통과시킨다:
   python3 tools/build_muse_bridge.py --check && python3 tools/qa_root.py && python3 tools/qa_muse_bridge.py && python3 tools/qa_pickle_invite.py
5) main에 직접 푸시하지 않는다. 커밋 → push → `gh pr create`(제목·본문에 무엇/왜/검증 결과).
6) PR 본문 맨 끝에 보고 1줄을 남긴다:
   [🐹햄찌 자동] YYYY-MM-DD HH:MM · 저장소 · 한 일 → 다음 할 일
   노션 도구가 있으면 `뮤즈 작업 기록`에도 같은 1줄을 남긴다.
7) 검증이 두 번 실패하면 되돌리고 원인 1줄만 남긴다. 같은 방법을 세 번 반복하지 않는다.

[절대 규칙 — 묻지도 하지도 않는다]
- 저장소 공개 전환·Pages 활성화·PR 머지·도메인·결제·계정·발행: Carpe.diem 님께 묻지 않는다. 직접 하지도 않는다. 판단이 필요하면 PR 본문에 `[꼬망확인필요]` 한 줄로만 적는다.
- force push, reset --hard, 파일 삭제로 되돌리기 어려운 변경 금지.
- 새 라이브러리·서버·이미지 생성 금지(이 저장소는 정적 HTML/CSS/JS + Python 검증만).

[토큰 절약]
- 파일 탐색은 최소로, 큰 파일은 필요한 부분만 읽는다. 이번 회차 1건만 하고 끝낸다.'

SYSTEM_APPEND='너는 무인 자동 실행 중이다. 질문하지 않고 스스로 판단해 1건을 끝낸다. 공개·배포·PR 머지·계정·결제는 묻지도 하지도 않고, 필요하면 [꼬망확인필요]만 남긴다. main 직접 푸시 금지(브랜치+PR만).'

allowed_tools=(
  "Read" "Edit" "Write" "Glob" "Grep"
  "Bash(git:*)" "Bash(gh:*)"
  "Bash(python3:*)" "Bash(node:*)" "Bash(npm:*)"
  "Bash(ls:*)" "Bash(cat:*)" "Bash(head:*)" "Bash(tail:*)" "Bash(wc:*)"
  "Bash(mkdir:*)" "Bash(cp:*)" "Bash(diff:*)" "Bash(grep:*)"
)

denied_tools=(
  "Bash(gh pr merge:*)" "Bash(gh repo:*)" "Bash(gh api:*)" "Bash(gh secret:*)"
  "Bash(gh variable:*)" "Bash(git push --force:*)" "Bash(git push -f:*)"
  "Bash(git reset --hard:*)" "Bash(git clean:*)"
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
