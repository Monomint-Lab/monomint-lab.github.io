# 🐹 무인 햄찌 — 1시간 자동 루프 (launchd · 매시 20분)

맥미니가 **매시 20분마다 혼자 깨어나** ① 셀프 머지된 `[사후QA필요]` PR 사후 QA → ② 노션 `뮤즈 작업 기록`의 `## 지금 진행 중` 섹션에서 `[배정→🐹 햄찌]` 지시(회차당 1건) — 작업 전 페이지 최상단에 `[착수]`, 끝나면 최상단에 `[완료]`/`[보고]` + 수박이 배정 지시 중계 → ③ 게이트 백로그(CI 실패·충돌 PR) 순서로 처리하고 멈추는 데몬입니다. 일반 수정은 저장소별로 묶어 PR 1개로 올립니다.
Claude Code(🐹 햄찌)는 이미 맥미니에 Pro 구독으로 로그인돼 있으므로 **API 키는 넣지 않습니다.**

| 파일 | 역할 |
| --- | --- |
| `hamzzi_autoloop.sh` | 1회 실행분. 킬 스위치 → 락 → 사용량 가드 → `git pull` → `claude -p`(20분) |
| `subaki_relay.sh` | 노션 → 🍉 수박이 큐 중계. 수박이는 노션 토큰이 없어, 햄찌가 `지금 진행 중`의 수박이 배정 지시를 `/improve`·`/build` 등 명령으로 바꿔 `Monomint.Web-Arcade/tools/monomint/inbox.json`에 넣고(`enqueue`), 다음 회차에 결과(`status <id>`)를 노션 최상단 `[완료]`/`[보고]`로 대신 적는다 |
| `com.monomint.hamzzi.plist` | launchd 설정. `StartCalendarInterval` **Minute=20 = 매시 20분** (12-15 09:15·09:17 Carpe.diem 확정 — 30분 변경 취소, 05분 쪼꼬 배분 직후 실행) |
| `README.md` | 이 문서(등록·정지·해제 명령) |

로그: **`/tmp/hamzzi-autoloop.log`** (2MB 넘으면 `.log.1`로 한 번 돌림)

---

## 1. 처음 한 번만 — 등록 (1줄 복붙)

```bash
mkdir -p ~/Library/LaunchAgents && cp ~/Monomint/monomint-lab.github.io/scripts/hamzzi/com.monomint.hamzzi.plist ~/Library/LaunchAgents/ && launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.monomint.hamzzi.plist
```

등록 직후에는 **바로 돌지 않습니다**(`RunAtLoad=false`). 첫 자동 실행은 **다음 매시 20분**입니다.
이미 등록돼 있으면 `launchctl bootstrap`이 실패합니다 — 아래 ③ `launchctl bootout`으로 먼저 해제한 뒤 다시 실행하세요.

작업 폴더가 `~/Monomint/monomint-lab.github.io`가 아니면, 복사 전에 plist 안 경로 3곳을 바꿉니다:

```bash
sed -i '' "s#/Users/carpe.diem#${HOME}#g" ~/Monomint/monomint-lab.github.io/scripts/hamzzi/com.monomint.hamzzi.plist
```

### 잘 붙었는지 확인

```bash
launchctl print gui/$(id -u)/com.monomint.hamzzi | grep -E 'state|program|runs|interval'
```

`state = not running` 이고 `calendarinterval` 아래 `Minute => 20` 이 보이면 정상입니다(지금은 잘 시간이라 안 도는 게 맞습니다).

### 지금 한 번 시험 실행 (선택)

```bash
launchctl kickstart -k gui/$(id -u)/com.monomint.hamzzi && sleep 3 && tail -f /tmp/hamzzi-autoloop.log
```

스크립트만 따로 점검하고 싶으면(아무것도 실행하지 않음):

```bash
~/Monomint/monomint-lab.github.io/scripts/hamzzi/hamzzi_autoloop.sh --dry-run && tail -20 /tmp/hamzzi-autoloop.log
```

---

## 2. 멈추기 — 킬 스위치 3단계

**① 1초 일시정지** (다음 주기부터 아무 일도 안 함, 등록은 그대로)

```bash
touch ~/.monomint-hamzzi-pause
```

**② 재개**

```bash
rm ~/.monomint-hamzzi-pause
```

**③ 완전 해제** (launchd에서 아예 빼기)

```bash
launchctl bootout gui/$(id -u)/com.monomint.hamzzi
```

지금 **돌고 있는 회차**까지 즉시 끊으려면:

```bash
launchctl kill SIGTERM gui/$(id -u)/com.monomint.hamzzi
```

상태 확인:

```bash
ls -l ~/.monomint-hamzzi-pause 2>/dev/null && echo "⏸ 일시정지 중" || echo "▶ 돌아가는 중"
launchctl print gui/$(id -u)/com.monomint.hamzzi >/dev/null 2>&1 && echo "등록됨" || echo "해제됨"
```

> 파일 하나(`~/.monomint-hamzzi-pause`)만 있으면 다음 주기에 깨어나도 즉시 `exit 0`으로 끝납니다. 스크립트 맨 앞에서 확인합니다.

---

## 3. 한 회차에 하는 일

1. **킬 스위치** — `~/.monomint-hamzzi-pause` 있으면 `exit 0`
2. **락** — `~/.monomint-hamzzi.lock`로 중복 실행 방지(이전 프로세스가 살아 있으면 skip)
3. **사용량 가드** — macOS 키체인의 Claude Code OAuth 토큰으로 usage API를 조회해 **5시간 사용량 90% 이상이면 skip**. 토큰/네트워크를 못 읽으면 기록만 남기고 진행하고, 막고 싶으면 `HAMZZI_USAGE_GUARD=required`
4. **git 최신화** — `main`의 최신 상태로 `pull --rebase`. **작업트리에 커밋 안 된 변경이 있으면 손대지 않고 skip**(강제 stash 안 함)
5. **`claude -p` 1회** — 20분 타임아웃, 최대 60턴. 백로그 1건 → 브랜치 → 검증 → 커밋 → push → **PR** → 보고 1줄
6. 로그 기록 후 종료

### 허용/금지 도구

- 허용: `Read` `Edit` `Write` `Glob` `Grep` + `git` `gh`(PR 생성) `python3` `node` `npm` `ls` `cat` `head` `tail` `wc` `jq` `date` `sleep` `mkdir` `cp` `diff` `grep` + `check-work.sh`·`subaki_relay.sh` + `WebFetch`(`monomint-lab.github.io`만, board.json 읽기) + 노션 `fetch`·`update-page`·`search`
- 금지: **`gh pr merge`** `gh repo` `gh api` `gh secret` `gh variable`, `git push --force` `git push -f` `git reset --hard` `git clean`
- `--bare`는 쓰지 않습니다: 구독 OAuth 로그인을 쓰지 않아 API 키가 필요하고, 노션 도구(MCP)·`CLAUDE.md` 자동 로딩도 건너뜁니다. API 키 방식으로 바꿀 때만 다시 봅니다.
- **저장소 공개 전환·Pages 활성화·PR 머지·도메인·결제·계정은 묻지도 하지도 않습니다.** 판단이 필요하면 PR 본문에 `[꼬망확인필요]`만 남깁니다.

---

## 4. 자주 막히는 곳

| 로그에 이렇게 나오면 | 뜻 / 대처 |
| --- | --- |
| `PAUSE: … 있음` | 일시정지 파일이 있음 → `rm ~/.monomint-hamzzi-pause` |
| `LOCK: 이미 실행 중` | 앞 회차가 아직 돌고 있음(정상 skip) |
| `USAGE: 90% 이상` | 5시간 한도를 아끼는 중 → 다음 주기(다음 매시 20분)에 자동 재개 |
| `GIT: 작업트리에 커밋 안 된 변경` | 사람이 정리해야 함. `cd ~/Monomint/monomint-lab.github.io && git status` |
| `GIT: main 체크아웃 실패` | 다른 브랜치에 있음 → `git checkout main` |
| `ENV: 'claude' 없음` | `claude`가 PATH에 없음 → `which claude` 확인 후 plist의 PATH에 추가 |
| `TIMEOUT: 1200s 초과` | 20분 안에 못 끝냄 → 다음 주기에 이어서 |
| 아무 로그도 안 쌓임 | `launchctl print`로 등록 상태, plist 경로·HOME 확인 |

**수동 실행**으로 한 번 돌려 보려면:

```bash
cd ~/Monomint/monomint-lab.github.io && scripts/hamzzi/hamzzi_autoloop.sh && tail -40 /tmp/hamzzi-autoloop.log
```

---

## 5. 끄고 켜는 값 (환경변수)

| 변수 | 기본값 | 뜻 |
| --- | --- | --- |
| `HAMZZI_WORKDIR` | `~/Monomint/monomint-lab.github.io` | 작업 폴더 |
| `HAMZZI_TIMEOUT` | `1200` | 1회 타임아웃(초) |
| `HAMZZI_MAX_TURNS` | `60` | claude 최대 턴 |
| `HAMZZI_USAGE_LIMIT` | `90` | 5시간 사용량 skip 임계값(%) |
| `HAMZZI_USAGE_GUARD` | `on` | `off` / `required`(못 읽으면 skip) |
| `HAMZZI_LOG` | `/tmp/hamzzi-autoloop.log` | 로그 경로 |

plist에 값을 넣으려면 `EnvironmentVariables` 딕셔너리에 같은 이름으로 추가하면 됩니다.

---

## 6. 게이트 표준 양식 v1 (12-15 15:05·16:05 배정)

PR 본문이나 노션 보고에 아래 한 줄씩 붙입니다. 값은 `PASS` / `FAIL(사유)` / `미확인(사유)`만 쓰고, 실측하지 않은 칸은 `PASS`로 적지 않습니다.

**① 디자인 규칙** — 만들기 전에 확인

```
[디자인] 화면 | 기준: brand.css 토큰만 사용 | 새 색·폰트: 0 | 주 버튼: 화면당 1개 | KO/EN 길이: PASS
예) [디자인] 허브 카드 | 기준: brand.css 토큰만 사용 | 새 색·폰트: 0 | 주 버튼: 화면당 1개 | KO/EN 길이: PASS
```

**② UI·실기기 QA** — PR 올리기 전에 확인

```
[UI/QA] 화면 | 가독성 | 대비 | 390px | 터치 | 링크 | 이미지 | 콘솔 | 실기기
예) [UI/QA] /blog/ | 가독성 PASS | 대비 PASS | 390px PASS | 터치 PASS | 링크 PASS | 이미지 PASS | 콘솔 PASS | 실기기 미확인(무인 회차)
```

| 칸 | PASS 기준 |
| --- | --- |
| 가독성 | 본문 16px 이상, 줄 간격 1.5 이상, 글자 잘림·겹침 없음 |
| 대비 | 본문 4.5:1 이상, 큰 글자·아이콘 3:1 이상 (라이트·다크 모두) |
| 390px | 폭 390px에서 가로 스크롤 0, 고정 요소가 내용을 가리지 않음 |
| 터치 | 누르는 요소 44px 이상, 첫 터치에 반응(소리 포함) |
| 링크 | 내부·외부 링크 404 없음 |
| 이미지 | 깨진 이미지 0, 원본 비율 유지 |
| 콘솔 | 에러 0 |
| 실기기 | 안드로이드 실기기 확인. 에뮬레이션만 했으면 `미확인` |

**③ 프롬프트 검증** — 지시문·봇 프롬프트를 바꿀 때 확인

```
[프롬프트] 대상 | 사례: 정상 N·경계 N·금지 N | 통과: 전 N/N → 후 N/N | 판정
예) [프롬프트] 블로그 초안 | 사례: 정상 3·경계 2·금지 2 | 통과: 전 5/7 → 후 7/7 | PASS
```

바꾼 뒤 통과 수가 줄거나 금지 사례를 하나라도 어기면 `FAIL`입니다.
