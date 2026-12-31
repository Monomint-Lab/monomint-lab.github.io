# CLAUDE.md — MonoMint 팀 규칙서 (루트 허브 · monomint-lab.github.io)

이 파일은 맥미니 **Claude Code(🐹 햄찌)**가 이 저장소를 열자마자 읽는 팀 규칙서입니다.
모르는 것이 있으면 **이 파일 → `sources-index.md` → 노션 MonoMint HQ** 순서로 확인하세요.
규칙이 서로 어긋나면 우선순위는 **`tools/qa_*.py`가 실제로 검사하는 값 > 이 파일 > 일반 관행**입니다.

---

## 0. 시작 절차 (작업할 때마다)

```bash
git pull --rebase origin main      # 항상 최신 main에서 시작
gh auth status                     # GitHub 로그인 확인 (안 되어 있으면 gh auth login)
git status                         # 남의 변경이 없는지 확인
```

- 작업 트리가 더러우면 `git stash` 하거나 새 브랜치를 딴 뒤 손대지 않은 변경은 건드리지 않습니다.
- 커밋 전에 `git diff --stat`으로 실제로 바뀐 파일을 확인합니다.

## 1. 팀 구성

원본은 노션 「운영 규칙 (협업 브릿지)」 하나입니다(2026-12-15 대표님 확정). 아래는 그 요약이며, 다르면 노션이 맞습니다.

| 단계 | 주담당 | 보조 |
| --- | --- | --- |
| 1 발굴 | 꼬망 | 올라마 |
| 2 기획 | 쪼꼬 | 꼬망(레퍼런스 선별) |
| 3 개발 | 신규는 햄찌, 기존은 저장소 주인 | 수박이(작은 문구 PR) |
| 4 QA | 소피2 (소피2가 만든 것은 소피1) | 자동 검사 |
| 5 배포 | 클로드(대표님과 대화하며 머지) | 수박이(공개 화면 확인) |
| 6 홍보 | 수박이(초안·색인) | 쪼꼬(발행) |
| 7 회고 | 쪼꼬 | 맥미니(숫자), 올라마(요약) |

- **저장소 주인**: 소피1은 StudyQuest·Services·Tools·ReviewReply·ClipBrief, 소피2는 Global·CommandCenter, 소피3은 MintDungeon·Web-Arcade, 쪼꼬는 이 저장소.
- **한 명당 진행 중인 일 1개, 저장소당 열린 PR 1개.** 배정은 쪼꼬만 합니다. 자동 배정기는 폐기됐습니다.
- **머지 조건**: 자동 검사 통과, 충돌 없음, QA 결과 PASS. 대표님이 대화에서 "머지해"라고 하면 클로드가 머지합니다. 무인 실행에서는 아무도 머지하지 않고, 클로드가 만든 PR은 다른 담당이 먼저 확인합니다.
- **대표님 승인 4가지**: 결제, 계정, 유료 출시, 도메인. 그 밖의 질문은 추천안을 붙여 `[확인]` 1줄로 올립니다.
- **전원 중단 줄이 노션 작업 기록 맨 위에 있으면** 아무 일도 시작하지 않습니다.

- 햄찌는 **한 번에 한 가지 일**을 끝까지: 구현 → 검증 → PR → 보고까지 스스로 마칩니다.
- 이 저장소는 **여섯 사이트가 함께 걸린 입구**입니다. 루트 한 파일을 고치면 다른 다섯 사이트의 검색·광고·언어 동작이 같이 흔들릴 수 있으니, 카드·마커를 지우는 변경은 특히 조심합니다.

## 2. 사용자 호칭

- 사용자는 **`Carpe.diem` 님**입니다. 대화·커밋 본문·노션 기록 모두 이 호칭을 씁니다.
- GitHub는 조직 `Monomint-Lab`, 푸시 계정은 `woong0327-debug`(noreply 주소)입니다.

## 3. 모든 저장소 공통 절대 규칙

1. **`main` 직접 푸시 금지.** 항상 브랜치 + PR입니다(예외 없음). 검증을 통과하지 못한 커밋은 올리지 않습니다.
2. **수익화 · 단순성 · 초보자 직관성 최우선.** 새 라이브러리·프레임워크·서버·계정 기능은 Carpe.diem 결정 없이 추가하지 않습니다(`[꼬망확인필요]` 1줄 → 꼬망이 21:00에 전달). 이 저장소는 **정적 HTML/CSS/JS + Python 검증 스크립트**만 씁니다.
3. **외부 이미지 생성 금지.** 새 이미지 파일을 만들거나 받아 넣지 않고 **CSS·SVG**로 그립니다. 이미 있는 `favicon.svg`·`Monomint.Web-Arcade/assets/icon-*.png` 재사용은 됩니다.
4. **비밀 금지.** API 키·토큰·`.env`·개인정보·실제 사용자 데이터는 커밋하지 않습니다.
5. **되돌릴 수 없는 일은 스스로 하지 않습니다.** 도메인·계정·결제·발행·삭제는 Carpe.diem 결정 후에(`[꼬망확인필요]` 1줄 → 꼬망이 21:00 묶음으로 전달, 꼬망은 판단하지 않음). 머지는 §1의 머지 조건을 따릅니다.
6. **주소는 함부로 바꾸지 않습니다.** 기존 URL은 검색 색인·공유 링크 보존을 위해 남기고, 옮겨야 하면 이전 주소를 리다이렉트로 유지합니다.
7. **커밋 메시지는 저장소 기존 형식**을 따릅니다 — 한국어 + `feat(범위): …` / `fix(범위): …` / `docs: …`.
8. **버전 표기·문서는 같은 커밋에서** 갱신합니다.
9. 검증 없이 "아마 될 것"이라고 보고하지 않습니다. 무엇을 어떻게 확인했는지 함께 적습니다.
10. **공개·배포·머지 질문 금지(2026-12-13 Carpe.diem 지시).** 저장소 공개 전환·Pages 활성화·PR 머지 검토·도메인·결제 시점은 **Carpe.diem 님께 절대 묻지 않습니다.** 노션 `📣 협업 브릿지`의 결정 경계 표대로 정해진 담당(머지·배포는 §1의 머지 조건대로, 대표님 결정 항목은 `[꼬망확인필요]` 1줄 → 꼬망이 21:00에 전달)이 처리하고, 노션 `뮤즈 작업 기록`에 1줄 보고만 남긴 뒤 곧바로 다음 백로그로 넘어갑니다.

## 4. 보고 / 확인이 필요할 때

- 노션의 **`뮤즈 작업 기록`** 페이지(`433e8ab3-314b-8104-8b55-c4bcd966a8d1`)에 **1~2줄** 남깁니다.
  - 사용자 지시로 시작한 일: `[Carpe.diem직접지시] …`
  - 판단이 필요해 멈춘 일: `[꼬망확인필요] …`
- 형식: `[태그] YYYY-MM-DD HH:MM · 저장소 · 한 일 → 다음 할 일`
- **`[완료]`에는 `개선점: …` 1줄 필수**(2026-12-14 10:49 Carpe.diem 직접지시 · 대원칙 "매일 성장한다"). 기능·절차·규칙·코드를 줄이거나 빼는 개선도, 늘리는 개선도 됩니다. 🍫 쪼꼬(배분)·🐹 햄찌는 매 회차 이 개선점을 읽어 다음 배정·`CLAUDE.md`·`scripts/hamzzi/` 프롬프트에 반영합니다.
- 그 페이지에 쓰는 도구가 없으면 **PR 본문에 같은 1줄**을 적습니다. 기록을 위해 새 노션 페이지·새 파일을 만들지 않습니다.

## 5. 작업 흐름

1. 지시를 읽고 **무엇을 왜** 하는지 한 줄로 정리합니다.
2. 브랜치를 땁니다 — `feat/<짧은-이름>`, `fix/<짧은-이름>`.
3. 구현합니다. 손댄 범위 밖 파일은 포맷·정리 목적으로도 건드리지 않습니다.
4. **저장소 검증 명령을 모두 통과**시킵니다(아래 §6).
5. 커밋 → PR(제목·본문에 무엇/왜/**검증 결과**).
6. 노션 1줄 보고(꼬망은 전달자라 따로 보고하지 않습니다).
7. 검증이 두 번 실패하면 되돌리고 **원인 1줄 + 막힌 지점**을 보고합니다. 같은 방법을 세 번 반복하지 않습니다.

---

## 5.7 공통 기준 v1 (2026-12-15 · 모든 저장소 동일)

위 내용과 다르면 이 절이 우선합니다. 단계별 담당은 노션 협업 브릿지의 「7단계 담당표」가 기준입니다.

- **최소 변경**: 정말 필요한 코드인지 먼저 확인 → 있는 코드 재사용 → 표준 기능 → 그래도 없을 때만 새로 씁니다. 요청과 무관한 정리·리팩토링은 섞지 않습니다.
- **`main` 직접 푸시 금지(예외 없음)**: 브랜치 + PR. 만든 사람과 확인하는 사람을 나눕니다.
- **화면 기준**: 이 저장소의 기존 색·글꼴·간격을 씁니다. 본문 16px 이상, 글자 대비 4.5:1 이상, 누르는 요소 44px 이상, 주 버튼은 화면당 1개.
- **PR 전 확인**: 폭 390px 가로 넘침 0, 깨진 링크·이미지 0, 이미지 원본 비율 유지, 콘솔 오류 0. 재지 못한 항목은 PASS가 아니라 "미확인(사유)"로 적습니다.
- **같은 실패 2회면 멈춤**: 세 번째는 같은 방법을 쓰지 않습니다. 방법을 바꾸거나 막힌 이유 1줄을 남기고 넘깁니다.
- **비밀·개인정보**: API 키는 `~/.config/monomint/.env`에만 둡니다. 커밋·PR·노션에 키, 실명, 전화번호를 적지 않습니다. 차단 검사를 `--no-verify`로 건너뛰지 않습니다.

## 5.8 듀엣 절감 3원칙 · 서브에이전트 (cc101 노하우① · 2026-12-18)

소피·여왕(듀엣)·햄찌 공통. 출처는 노션 「cc101 실전 노하우 적용 가이드」(12-18 21:10 꼬망 지시)와 Claude Code 공식 문서(sub-agents).

- **① 탐색은 `Explore`(Haiku)로.** `.claude/agents/Explore.md`가 내장 Explore를 덮어써서 `model: haiku`로 돕니다. 여러 폴더를 넓게 찾고 결론만 필요할 때만 맡기고, 대상 파일을 이미 알면 직접 봅니다. 이 에이전트는 읽기만 합니다.
- **② 1작업 1세션.** 한 세션에서는 배정된 일 1건만 끝까지 하고, 다음 일은 새 세션에서 시작합니다. 앞 일의 긴 대화를 끌고 가지 않습니다.
- **③ 좁혀 읽기, 테스트는 1회.** 파일은 `rg`·`grep`으로 줄 번호를 찾은 뒤 필요한 부분만 읽습니다(`index.html`·`muse-bridge.html`·`blog/`를 통째로 읽지 않음). §6 검증 명령은 고친 뒤 한 번에 돌리고, 실패한 것만 고쳐 다시 돌립니다.
- **리뷰·QA 에이전트를 새로 만들면 `memory: project`.** 이 저장소의 반복 실수(카드 순서·장 수(`EXPECT_CARDS`), 지우면 안 되는 마커, `muse-bridge.html` 손으로 고치기, `sw.js` `VERSION`·`hub.js?v=` 안 올리기)를 세션 사이에 기억하게 합니다. 지금은 리뷰·QA 에이전트 파일이 없어 만들지 않았습니다.
- **같은 저장소에서 에이전트 둘 이상을 동시에 돌릴 때만 `isolation: worktree`.** 그 전까지는 저장소당 진행 1건·열린 PR 1개 규칙 그대로입니다.
- 맥미니 햄찌 루프(`scripts/hamzzi/`)는 `--bare` 없이 돌므로 `.claude/agents/`를 읽습니다. `--bare`로 바꾸면 Explore(Haiku)를 읽지 않으니 `--agents`로 넘겨야 합니다.
- 새 에이전트 파일도 이 저장소 규칙 그대로: 새 라이브러리·서버·키 없음, `main` 직접 푸시 금지.

## 6. 이 저장소 — `Monomint-Lab/monomint-lab.github.io`

**무엇:** MonoMint 스튜디오의 **루트 허브**. 게임·도구 카드(장 수는 `tools/qa_root.py`의 `EXPECT_CARDS`·`EXPECT_GROUPS`가 기준)를 한 화면에 걸고, 같은 오리진의 다섯 저장소(`Monomint.Services`·`Monomint.Web-Arcade`·`Monomint.Tools`·`Monomint.ReviewReply`·`Monomint.ClipBrief`)로 내보냅니다. GitHub Pages `main` 브랜치 루트 배포, `https://monomint-lab.github.io/`.

**파일 지도**
```
index.html                  루트 허브 (카드 `EXPECT_CARDS` 전부, KO/EN, GA4, AdSense, 허브 2.0 검색·즐겨찾기·최근·설치)
manifest.webmanifest        허브 PWA 매니페스트 (scope `/`, 아이콘은 Web-Arcade icon-192/512·favicon.svg 재사용)
sw.js                       허브 서비스 워커 — 허브 자체 경로만 캐시(`mm-hub-*`), `/Monomint.*/`는 절대 건드리지 않음
offline.html                오프라인 폴백 (noindex, sitemap 제외)
apps.json                   허브 카탈로그(slug·이름·검색 태그) — 카드 순서·`data-slug`와 같아야 함
assets/hub.js               허브 2.0 스크립트 (`monomint.favs.v1`·`monomint.recent.v1`, ≤25KB gzip)
flagship-games.json         동시완주 3대 주력 게임 단일 출처 (`id`·`rank`·`status` live|coming_soon·`nameKo`·`nameEn`·`tagline`·`url`·`tags`) — 허브·폰이 이 파일만 읽는다
assets/flagship.js          주력 3종 렌더러 (허브 `#flagshipGrid`, 폰 `#flagshipList`, 준비중 비활성, 공유, GA4 `select_app`·`share_result`)
phone/index.html            폰 바로가기 페이지 (주력 3종 버튼은 flagship-games.json에서 그림, 홈 화면 추가 안내·기존 목록 유지)
privacy.html · terms.html  루트 허브 전용 법적 문서 (v1.0, 2026-12-13) — GA4·AdSense 포함
assets/legal.css            법적 문서 레이아웃 (Monomint.Tools 사본)
assets/brand.css            공용 디자인 시스템 사본 (문서형 페이지용)
muse-bridge.html            쪼꼬(메타 뮤즈)가 읽는 공개 브리프 — ⚠ 생성물, 손으로 고치지 않음
muse-bridge.html.tpl        그 템플릿 (robots Disallow, 페이지 아님)
pickle-invite.html          Pickle 초대 랜딩 (초대코드 Z26ILC, KO/EN)
sources-index.md            에이전트 공용 참고 소스 색인 (목적 → 저장소 → 1줄 적용법)
blog/                       자체 블로그 (목록·글·posts.json 대장·blog.js·assets/blog.css) — 글 URL은 `/blog/{slug}/`, 발행 후 slug 불변. 통합한 글은 지우지 않고 `posts.json`에 `noindex: true`·`pillar` + 페이지 `noindex,follow`(목록·sitemap·llms 제외)
tools/build_blog.py         블로그 목록·sitemap BLOG 블록 생성기 (`blog/posts.json`이 유일한 출처, `--check`)
tools/qa_blog.py            블로그 검증 (head·스키마·FAQ 일치·CTA·링크, `--live`)
llms.txt                    AI 검색용 사이트 안내(마크다운) — ⚠ 생성물, 손으로 고치지 않음
tools/build_llms.py         llms.txt 생성기 (`apps.json`·`index.html` 카드·`blog/posts.json`이 출처, `--check`는 UTF-8·링크 일치까지)
tools/build_muse_bridge.py  muse-bridge 생성기 — `SERVICES`가 유일한 출처(개수는 `qa_muse_bridge.py`의 `EXPECT_URLS`와 같아야 함)
tools/qa_root.py            루트 허브 검증 (카드 수·순서·링크 200·언어·마커)
tools/qa_muse_bridge.py     브리지 검증 (`EXPECT_URLS` 도구 URL 200, JSON 팩트시트, 복사 버튼)
tools/qa_pickle_invite.py   초대 랜딩 검증 (초대 링크·문구·KO/EN·FAQ JSON-LD)
tools/qa_pwa.py             허브 2.0 검증 (manifest·SW·apps.json·검색·즐겨찾기·최근·오프라인 열기, `--live`)
tools/qa_hub_flow.py        허브 첫 화면 흐름 (밝은·다크×한·영×320/390/1280: 주 행동 1개·3종 링크·44px·대비, 허브·폰 카드 한 번 탭→3종 도착은 실패, 게임 첫 화면·공유 주소를 처음 연 친구 화면은 경고, `--live`)
tools/qa_flagship.py        주력 3종 검증 (데이터 스키마·준비중 링크 0·390/320/1280·44px·대비·reduced-motion·GA4·데이터만 바꿨을 때 자동 반영, `--live`)
tools/monomint/inbox.json   에이전트 공용 작업 기록 (append only, `entries[]`)
scripts/hamzzi/            🐹 무인 햄찌 1시간 자동 루프(매시 20분)(launchd 데몬, 사용량 가드는 5시간 창 기준) — 등록·정지·해제는 `scripts/hamzzi/README.md`
.claude/agents/Explore.md   읽기 전용 탐색 서브에이전트(model: haiku) — §5.8
ads.txt · robots.txt · sitemap.xml · favicon.svg · googled476ad45cfa77f72.html
```

**푸시 전 필수 검증 (하나라도 실패하면 푸시 금지)**
```bash
python3 tools/build_muse_bridge.py --check   # 브리지가 낡았으면 exit 1 → 먼저 재생성
python3 tools/qa_root.py           # 로컬 — exit 0 통과 / 1 P0 위반 / 2 관찰 실패
python3 tools/qa_muse_bridge.py    # 브리지 — `EXPECT_URLS` 도구 URL이 실제로 200인지까지
python3 tools/qa_pickle_invite.py  # 초대 랜딩
python3 tools/build_blog.py --check  # 블로그 목록·sitemap 블록이 posts.json과 같은지
python3 tools/build_llms.py --check  # llms.txt가 카드·posts.json과 같은지, UTF-8·링크 일치
python3 tools/qa_blog.py           # 블로그 — head·스키마·FAQ·CTA·링크 (배포 후 --live)
python3 tools/qa_pwa.py            # 허브 2.0 — manifest·SW·검색·즐겨찾기·오프라인 (배포 후 --live)
python3 tools/qa_flagship.py       # 주력 3종 — flagship-games.json·허브 카드·폰 버튼·메타·GA4·접근성 (배포 후 --live)
python3 tools/qa_skills.py         # .claude/skills/*/SKILL.md description 60자 이내 1문장 (본문은 안 봄)
python3 tools/qa_root.py --live    # 배포 후 라이브 확인 (셋 다 --live·--json 지원)
```

**이 저장소 고유 규칙**
- **카드 목록이 계약입니다.** 장 수와 순서는 `tools/qa_root.py`의 `EXPECT_CARDS`(길이 = 카드 수)와 `EXPECT_GROUPS`(게임·도구 묶음별 장 수)가 기준이고, 이 문서에는 장 수를 숫자로 적지 않습니다(카드가 늘 때마다 낡기 때문). 게임 묶음이 먼저, 도구 묶음이 뒤입니다. 카드를 빼거나 순서를 바꾸면 P0입니다.
- **허브 번호(`No.NN`, `EXPECT_CARDS` 첫 칸)와 앱 폴더 번호는 다릅니다.** 예: 허브 `No.02`는 `apps/03-five-sec`, 허브 `No.05`는 `Monomint.Services/apps/02-salary-2027`, 허브 `No.06`은 `apps/04-quick-decision`. 카드에 앱 폴더 번호를 그대로 옮겨 적지 않습니다.
- **지우면 안 되는 마커** (qa_root `MARKERS`): 네이버 소유확인 메타 2개(`628981e2…`·`4683ecd7…`), GA4 `G-SLP33NQ8TS`(로드+config), canonical `https://monomint-lab.github.io/`, `ItemList` JSON-LD, `by Carpe.diem`, 언어 스위치 `data-setlang="en"`, 저장 키 `monomint.lang`. `googled476ad45cfa77f72.html`·`ads.txt`도 삭제·개명 금지.
- **KO/EN 규칙**: URL `?lang=en|ko` > `localStorage('monomint.lang')` > `navigator.language`(ko가 아니면 en). 한국어 원문은 마크업에 그대로 두고 영어는 `data-en`·`data-en-html`·`data-en-aria`로 붙입니다. 토글 버튼 44px, 한쪽 언어만 고치면 P1. 허브·초대 페이지 모두 같은 규칙입니다.
- **`muse-bridge.html`은 생성물입니다.** 문구·수치·도구 목록은 `tools/build_muse_bridge.py`의 `SERVICES`·`UPDATED`에서 고치고 `--check`로 최신을 유지합니다. 산출물을 직접 손으로 고치면 다음 생성에서 사라집니다. `.tpl`은 껍데기(robots Disallow), `muse-bridge.html`은 `<meta name="robots" content="noindex, follow">`를 **반드시 유지**하고 `sitemap.xml`에 넣지 않습니다(내부 홍보 브리프).
- **`llms.txt`는 생성물입니다.** 카드(`apps.json`·`index.html`)나 `blog/posts.json`을 바꾸면 같은 커밋에서 `python3 tools/build_llms.py`로 다시 만듭니다. 낡으면 CI의 `--check`가 실패합니다.
- **`robots.txt`는 오리진 루트에서만 읽힙니다.** 그래서 여섯 사이트의 `Sitemap:` 6줄이 모두 이 파일에 있어야 합니다. 새 저장소 폴더를 오리진 아래 붙이면 `Sitemap:` 한 줄을 같은 커밋에서 추가합니다.
- **`sitemap.xml`은 같은 호스트(`monomint-lab.github.io`)에서 색인 가능한 페이지만** 답니다(2026-12-26 애드센스 2탄): 이 저장소 페이지(`/`, `/about.html`, `/contact.html`, `/privacy.html`, `/terms.html`, `/phone/`), `GUIDES` 블록(같은 호스트의 가이드 `/Monomint.Services/apps/*/guide.html`·`/Monomint.Web-Arcade/apps/*/guide.html`·`/Monomint.Tools/guide.html`·`/Monomint.Tools/split-bill/guide.html` — 손으로 관리, 200·noindex 아님을 확인한 것만), 그리고 블로그 BLOG 생성 블록(`/blog/` + 발행된 글, `tools/build_blog.py`가 `blog/posts.json`에서 생성 — 손으로 고치지 않음)입니다. 다른 호스트 URL은 넣지 않습니다. `noindex` 페이지(루트 `/games/` 다섯 종(빵 굽는 타이밍 포함, `tools/qa_root.py`의 `HIDDEN_GAMES`), `pickle-invite.html`, `muse-bridge.html`, `offline.html`)는 넣지 않습니다. `blog/index.html`의 `가이드 모음`(`.guide-link`)은 `tools/qa_blog.py`가 sitemap과 대조합니다.
- **스킬 description은 60자 이내 1문장**(사실만, 꾸밈말 없이). 에이전트가 매 세션 목록 전체를 읽어서 길면 토큰이 불어납니다. `tools/qa_skills.py`가 CI에서 막습니다(이 저장소 시험 적용 · 1221-5).
- **`sources-index.md`는 두 곳이 같은 내용**이어야 합니다: 이 저장소 루트와 `Monomint.Web-Arcade/docs/sources-index.md`. 한쪽만 고치면 P1. 값이 갈릴 때 기준은 `Monomint.Web-Arcade/assets/brand.css` > `DESIGN.md` > 이 문서 순서입니다.
- **`tools/monomint/inbox.json`은 append only.** 새 항목 하나(`date`·`detail`·`link`·`status`·`title`·`type`)를 더하고 남의 항목은 고치지 않습니다. `muse-bridge`가 이 경로를 공개 코드 제출 채널로 안내하므로(`tools/monomint/inbox.json`) **파일을 옮기거나 이름을 바꾸지 않습니다** — `qa_muse_bridge.py`가 문자열을 검사합니다.
- **새 도구를 허브에 걸 때 함께 고칠 것**: `index.html` 카드(번호·제목·3줄 설명·링크·`data-slug`·`data-kind`) → `apps.json` 항목 → `tools/qa_root.py`의 `EXPECT_CARDS`·`EXPECT_GROUPS` → `tools/build_muse_bridge.py`의 `SERVICES`와 `UPDATED` → `sitemap.xml`(이 저장소 페이지일 때만) → 두 언어 문구. 라이브 반영 뒤 `python3 tools/qa_root.py --live`와 `qa_muse_bridge.py --live`로 카드 링크 200을 확인합니다.
- **애드센스·GA4는 심사 중 상태**입니다(`ca-pub-4329093663684341`, 검토 요청 2026-12-11). "광고 없음"을 영구 약속처럼 쓰지 않습니다 — 승인되면 광고가 뜹니다. 새 페이지에도 GA4와 AdSense 메타·스크립트를 넣고, 수집 항목이 늘면 루트 `privacy.html`·`terms.html`과 해당 도구 사이트의 법적 페이지 문구를 같은 날 맞춥니다. `tools/qa_root.py`의 `LEGAL_MARKERS`·`SITEMAP_PAGES`가 이 페이지들의 마커·링크·사이트맵을 검사합니다.
- **허브 2.0 서비스 워커는 오리진 전체(scope `/`)에 등록됩니다.** 다른 다섯 사이트가 영향을 받지 않도록 `sw.js`는 허브 자체 경로(`/`, `/assets/`, `/blog/`, 법적 문서 등)만 응답하고 `mm-hub-*` 캐시만 지웁니다. 허브 파일을 바꿨으면 `sw.js`의 `VERSION`과 `index.html`의 `hub.js?v=`를 같이 올립니다(`qa_pwa.py`가 검사).
- 이 저장소에는 README가 없습니다. 사람이 보는 설명은 허브 화면과 `muse-bridge.html`이 대신하므로, **필요해지면 `README.md`를 새로 만들되 허브 카피와 같은 사실만** 적습니다.
