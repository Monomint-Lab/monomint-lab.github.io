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

역할 재설계(2026-12-13 19:05, Carpe.diem 승인) 기준입니다. 원본·자원 배분·꼬망 업무 이관표는 노션 `📣 뮤즈 ↔ 꼬망 협업 브릿지` 맨 위 **▶ 새 역할표**이고, 이 표는 그 요약입니다.

| 이름 | 정체 · 자원 한도 | 맡는 일 |
| --- | --- | --- |
| 🧠 꼬망 | 피클 · 일일 토큰 | **대표님 비서·전달자만** — 대표님 말씀 해석·지시함 1줄 전달, 노션 작업 기록 상단 25줄 정리, 21:00 확인 묶음 전달, 계정/외부 설정 지원. 기획·스펙·개발·검수·PR 머지·배정은 하지 않음 |
| 🌸 소피 1·2·3 | Claude Duet · 일 $75 공유(기본 $30·$25·$20) | 저장소 주인 개발 + **자기 저장소 스펙 카드 직접 작성**. 소피2는 화·금 정기 기획 리드·크레딧 배분 |
| 🐹 햄찌 | Claude Code (맥미니 로컬) · 구독 5시간 창 — **이 파일의 독자** | 게이트(CI·머지·충돌·실기기 QA·봇 인프라) + **역할표·문서 정합성 관리**·우선순위 충돌 1줄 판정 |
| 🍫 쪼꼬 | 메타 뮤즈 · 주간 무료 | **업무 배분(배정) 단독 전담** — 미배정 `[지시]`·`[건의]`·바통을 `[배정→담당]`으로 배정·재배정 + 루트 허브·블로그·홍보, 카피 규칙 갱신 |
| 🍉 수박이 | 맥미니 텔레그램 봇(`@monomint_bot`) · 무료 API 7종 | SEO·색인·**통계 집계·13:00/21:00 보고 초안** (PR로만) |
| 🦙 올라마 | 맥미니 로컬 모델 · 무제한 | 초안·번역·퀴즈·링크 점검·스펙 카드 초안 골격 |

**배분 담당 · 1시간 순환 시간표 (2026-12-14 08:47 Carpe.diem 직접지시)**
- 🤖 자동 배정기는 **폐기·중단**되었습니다(2026-12-14 09:57). 배정·재배정·직접지시 수합·햄찌 무응답 시 긴급 머지 재배정은 모두 🍫 쪼꼬가 맡습니다. 스크립트·문서에서 자동 배정기를 호출하거나 기다리지 않습니다.
- 매시 순환(KST): **05분** 🍫 쪼꼬 배분(미배정 `[지시]`·`[건의]`·바통) + 🦙 올라마 아카이브 이동 → **20분** 🐹 햄찌 개발·빌드·QA·머지·수박이 큐 중계(12-15 09:17 확정, plist `StartCalendarInterval Minute=20`) → **15분** 🌸 소피·🍉 수박이 착수·제작 → **56~59분** 🧠 꼬망 상단 25줄 정리.

**역할표 보완 규칙 (2026-12-13 19:40)**
- **SSOT** — 역할표 원본은 노션 브릿지 ▶ 새 역할표 하나이고, 저장소 쪽 사본은 **이 파일 §1뿐**입니다. 하위 저장소 `CLAUDE.md`에는 공통 역할표 전문을 복붙하지 않고 **그 저장소 주인 역할 요약 2~3줄 + 이 파일 링크**(`https://github.com/Monomint-Lab/monomint-lab.github.io/blob/main/CLAUDE.md`)만 둡니다.
- **긴급 머지** — 햄찌가 2시간 넘게 응답하지 않을 때 저장소 주인이 머지할 수 있는 것은 ① 프로덕션 장애 핫픽스(`qa --live` P0) ② 보안 패치 ③ 대표님 직접 지시(`[Carpe.diem직접지시]`·`!긴급`)뿐입니다. **셀프 머지 금지**: 다른 소피 1명의 교차 확인 코멘트(`교차확인: 소피N · 시각 · 본 것`)를 받거나, 그럴 수 없으면 PR 본문에 `[사후QA필요]`를 남기고 햄찌가 복귀 후 첫 회차에 실기기 QA·리뷰 기록을 남깁니다.
- **보고 타임라인** — 수박이 보고 초안 마감 12:45·20:45. 12:55·20:55까지 없으면 꼬망은 `수박이 초안 지연` 메모만 붙여 13:00·21:00 정각에 발송합니다. CI 같은 저장소 연속 3회 실패·서비스 장애·크레딧/쿼터 고갈·비밀값 노출 의심은 지시함 맨 위 `!긴급` 1줄 → 꼬망이 즉시 전달합니다.
- **PR 묶음 (2026-12-13 20:00)** — `!긴급`·장애·보안 건만 즉시 PR. 일반·소규모 수정은 같은 저장소·연관 작업끼리 한 브랜치에 모아 하루 1회(또는 작업 묶음 단위) PR 1개로 올리고, 같은 저장소에 내 열린 PR이 있으면 그 브랜치에 커밋을 더합니다. **코드 변경 없는 문서 정합성 PR**(`CLAUDE.md`·README 등)은 CI 통과 시 대표님 승인 대기 없이 `auto-merge` 또는 햄찌가 즉시 머지하고, 묶음이 끝나면 1줄만 보고합니다.
- **자원 재량** — 소피2는 소피별 일 크레딧을 기본값에서 ±$5까지 자율 조정(합계 $75 고정)합니다. 그 이상, 한도 초과, 추가 충전은 대표님 승인 사항입니다. 올라마 스펙 카드 뼈대는 필수 6항목(가치·경로·화면 목록·완료 기준·금지 사항·KO/EN·GA4·AdSense)을 채웁니다. 2개 이하가 빠지면 소피가 보완하고, 3개 이상 빠졌거나 사실 오류가 있으면 올라마에 1회 재요청합니다.

- 햄찌는 **한 번에 한 가지 일**을 끝까지: 구현 → 검증 → PR → 보고까지 스스로 마칩니다.
- 이 저장소는 **여섯 사이트가 함께 걸린 입구**입니다. 루트 한 파일을 고치면 다른 다섯 사이트의 검색·광고·언어 동작이 같이 흔들릴 수 있으니, 카드·마커를 지우는 변경은 특히 조심합니다.

## 2. 사용자 호칭

- 사용자는 **`Carpe.diem` 님**입니다. 대화·커밋 본문·노션 기록 모두 이 호칭을 씁니다.
- GitHub는 조직 `Monomint-Lab`, 푸시 계정은 `woong0327-debug`(noreply 주소)입니다.

## 3. 모든 저장소 공통 절대 규칙

1. **`main` 직접 푸시 금지.** 기본은 브랜치 + PR입니다. 예외적으로 QA·테스트를 100% 통과한 경우에만 직접 푸시를 허용합니다. 검증을 통과하지 못한 커밋은 절대 올리지 않습니다.
2. **수익화 · 단순성 · 초보자 직관성 최우선.** 새 라이브러리·프레임워크·서버·계정 기능은 Carpe.diem 결정 없이 추가하지 않습니다(`[꼬망확인필요]` 1줄 → 꼬망이 21:00에 전달). 이 저장소는 **정적 HTML/CSS/JS + Python 검증 스크립트**만 씁니다.
3. **외부 이미지 생성 금지.** 새 이미지 파일을 만들거나 받아 넣지 않고 **CSS·SVG**로 그립니다. 이미 있는 `favicon.svg`·`Monomint.Web-Arcade/assets/icon-*.png` 재사용은 됩니다.
4. **비밀 금지.** API 키·토큰·`.env`·개인정보·실제 사용자 데이터는 커밋하지 않습니다.
5. **되돌릴 수 없는 일은 스스로 하지 않습니다.** 도메인·계정·결제·발행·삭제는 Carpe.diem 결정 후에(`[꼬망확인필요]` 1줄 → 꼬망이 21:00 묶음으로 전달, 꼬망은 판단하지 않음). CI 통과 PR의 머지·Pages 배포는 햄찌가 처리합니다.
6. **주소는 함부로 바꾸지 않습니다.** 기존 URL은 검색 색인·공유 링크 보존을 위해 남기고, 옮겨야 하면 이전 주소를 리다이렉트로 유지합니다.
7. **커밋 메시지는 저장소 기존 형식**을 따릅니다 — 한국어 + `feat(범위): …` / `fix(범위): …` / `docs: …`.
8. **버전 표기·문서는 같은 커밋에서** 갱신합니다.
9. 검증 없이 "아마 될 것"이라고 보고하지 않습니다. 무엇을 어떻게 확인했는지 함께 적습니다.
10. **공개·배포·머지 질문 금지(2026-12-13 Carpe.diem 지시).** 저장소 공개 전환·Pages 활성화·PR 머지 검토·도메인·결제 시점은 **Carpe.diem 님께 절대 묻지 않습니다.** 노션 `📣 협업 브릿지`의 결정 경계 표대로 정해진 담당(머지·배포는 햄찌, 대표님 결정 항목은 `[꼬망확인필요]` 1줄 → 꼬망이 21:00에 전달)이 처리하고, 노션 `뮤즈 작업 기록`에 1줄 보고만 남긴 뒤 곧바로 다음 백로그로 넘어갑니다.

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

## 6. 이 저장소 — `Monomint-Lab/monomint-lab.github.io`

**무엇:** MonoMint 스튜디오의 **루트 허브**. 게임 4종 + 도구 7종 = 카드 11장을 한 화면에 걸고, 같은 오리진의 다섯 저장소(`Monomint.Services`·`Monomint.Web-Arcade`·`Monomint.Tools`·`Monomint.ReviewReply`·`Monomint.ClipBrief`)로 내보냅니다. GitHub Pages `main` 브랜치 루트 배포, `https://monomint-lab.github.io/`.

**파일 지도**
```
index.html                  루트 허브 (카드 12장, KO/EN, GA4, AdSense, 허브 2.0 검색·즐겨찾기·최근·설치)
manifest.webmanifest        허브 PWA 매니페스트 (scope `/`, 아이콘은 Web-Arcade icon-192/512·favicon.svg 재사용)
sw.js                       허브 서비스 워커 — 허브 자체 경로만 캐시(`mm-hub-*`), `/Monomint.*/`는 절대 건드리지 않음
offline.html                오프라인 폴백 (noindex, sitemap 제외)
apps.json                   허브 카탈로그(slug·이름·검색 태그) — 카드 순서·`data-slug`와 같아야 함
assets/hub.js               허브 2.0 스크립트 (`monomint.favs.v1`·`monomint.recent.v1`, ≤25KB gzip)
privacy.html · terms.html  루트 허브 전용 법적 문서 (v1.0, 2026-12-13) — GA4·AdSense 포함
assets/legal.css            법적 문서 레이아웃 (Monomint.Tools 사본)
assets/brand.css            공용 디자인 시스템 사본 (문서형 페이지용)
muse-bridge.html            쪼꼬(메타 뮤즈)가 읽는 공개 브리프 — ⚠ 생성물, 손으로 고치지 않음
muse-bridge.html.tpl        그 템플릿 (robots Disallow, 페이지 아님)
pickle-invite.html          Pickle 초대 랜딩 (초대코드 Z26ILC, KO/EN)
sources-index.md            에이전트 공용 참고 소스 색인 (목적 → 저장소 → 1줄 적용법)
blog/                       자체 블로그 (목록·글·posts.json 대장·blog.js·assets/blog.css) — 글 URL은 `/blog/{slug}/`, 발행 후 slug 불변
tools/build_blog.py         블로그 목록·sitemap BLOG 블록 생성기 (`blog/posts.json`이 유일한 출처, `--check`)
tools/qa_blog.py            블로그 검증 (head·스키마·FAQ 일치·CTA·링크, `--live`)
tools/build_muse_bridge.py  muse-bridge 생성기 — `SERVICES` 11개가 유일한 출처
tools/qa_root.py            루트 허브 검증 (카드 11장·링크 200·언어·마커)
tools/qa_muse_bridge.py     브리지 검증 (도구 11개 URL 200, JSON 팩트시트, 복사 버튼)
tools/qa_pickle_invite.py   초대 랜딩 검증 (초대 링크·문구·KO/EN·FAQ JSON-LD)
tools/qa_pwa.py             허브 2.0 검증 (manifest·SW·apps.json·검색·즐겨찾기·최근·오프라인 열기, `--live`)
tools/monomint/inbox.json   에이전트 공용 작업 기록 (append only, `entries[]`)
scripts/hamzzi/            🐹 무인 햄찌 1시간 자동 루프(매시 20분)(launchd 데몬, 사용량 가드는 5시간 창 기준) — 등록·정지·해제는 `scripts/hamzzi/README.md`
ads.txt · robots.txt · sitemap.xml · favicon.svg · googled476ad45cfa77f72.html
```

**푸시 전 필수 검증 (하나라도 실패하면 푸시 금지)**
```bash
python3 tools/build_muse_bridge.py --check   # 브리지가 낡았으면 exit 1 → 먼저 재생성
python3 tools/qa_root.py           # 로컬 — exit 0 통과 / 1 P0 위반 / 2 관찰 실패
python3 tools/qa_muse_bridge.py    # 브리지 — 11개 도구 URL이 실제로 200인지까지
python3 tools/qa_pickle_invite.py  # 초대 랜딩
python3 tools/build_blog.py --check  # 블로그 목록·sitemap 블록이 posts.json과 같은지
python3 tools/qa_blog.py           # 블로그 — head·스키마·FAQ·CTA·링크 (배포 후 --live)
python3 tools/qa_pwa.py            # 허브 2.0 — manifest·SW·검색·즐겨찾기·오프라인 (배포 후 --live)
python3 tools/qa_root.py --live    # 배포 후 라이브 확인 (셋 다 --live·--json 지원)
```

**이 저장소 고유 규칙**
- **카드 11장이 계약입니다.** 순서는 `tools/qa_root.py`의 `EXPECT_CARDS` 그대로 — 게임 4(`01-orbit-merge`·`03-five-sec`·`07-sequence-memory`·`08-dodge-rush`) → 도구 7(`02-salary-2027`·`04-quick-decision`·`05-prompt-builder`·`06-exam-maker`·Tools·ReviewReply·ClipBrief). 카드를 빼거나 순서를 바꾸면 P0입니다.
- **허브 번호(No.01~11)와 앱 폴더 번호는 다릅니다.** 예: 허브 `No.02`는 `apps/03-five-sec`, 허브 `No.05`는 `Monomint.Services/apps/02-salary-2027`, 허브 `No.06`은 `apps/04-quick-decision`. 카드에 앱 폴더 번호를 그대로 옮겨 적지 않습니다.
- **지우면 안 되는 마커** (qa_root `MARKERS`): 네이버 소유확인 메타 2개(`628981e2…`·`4683ecd7…`), GA4 `G-SLP33NQ8TS`(로드+config), canonical `https://monomint-lab.github.io/`, `ItemList` JSON-LD, `by Carpe.diem`, 언어 스위치 `data-setlang="en"`, 저장 키 `monomint.lang`. `googled476ad45cfa77f72.html`·`ads.txt`도 삭제·개명 금지.
- **KO/EN 규칙**: URL `?lang=en|ko` > `localStorage('monomint.lang')` > `navigator.language`(ko가 아니면 en). 한국어 원문은 마크업에 그대로 두고 영어는 `data-en`·`data-en-html`·`data-en-aria`로 붙입니다. 토글 버튼 44px, 한쪽 언어만 고치면 P1. 허브·초대 페이지 모두 같은 규칙입니다.
- **`muse-bridge.html`은 생성물입니다.** 문구·수치·도구 목록은 `tools/build_muse_bridge.py`의 `SERVICES`·`UPDATED`에서 고치고 `--check`로 최신을 유지합니다. 산출물을 직접 손으로 고치면 다음 생성에서 사라집니다. `.tpl`은 껍데기(robots Disallow), `muse-bridge.html`은 `<meta name="robots" content="noindex, follow">`를 **반드시 유지**하고 `sitemap.xml`에 넣지 않습니다(내부 홍보 브리프).
- **`robots.txt`는 오리진 루트에서만 읽힙니다.** 그래서 여섯 사이트의 `Sitemap:` 6줄이 모두 이 파일에 있어야 합니다. 새 저장소 폴더를 오리진 아래 붙이면 `Sitemap:` 한 줄을 같은 커밋에서 추가합니다.
- **`sitemap.xml`은 이 저장소의 네 페이지**(`/`, `/privacy.html`, `/terms.html`, `/pickle-invite.html`)**와 블로그 BLOG 생성 블록**(`/blog/` + 발행된 글, `tools/build_blog.py`가 `blog/posts.json`에서 생성 — 손으로 고치지 않음)을 답니다. 다른 사이트의 페이지는 각 저장소 sitemap이 답니다 — 여기에 중복으로 넣지 않습니다.
- **`sources-index.md`는 두 곳이 같은 내용**이어야 합니다: 이 저장소 루트와 `Monomint.Web-Arcade/docs/sources-index.md`. 한쪽만 고치면 P1. 값이 갈릴 때 기준은 `Monomint.Web-Arcade/assets/brand.css` > `DESIGN.md` > 이 문서 순서입니다.
- **`tools/monomint/inbox.json`은 append only.** 새 항목 하나(`date`·`detail`·`link`·`status`·`title`·`type`)를 더하고 남의 항목은 고치지 않습니다. `muse-bridge`가 이 경로를 공개 코드 제출 채널로 안내하므로(`tools/monomint/inbox.json`) **파일을 옮기거나 이름을 바꾸지 않습니다** — `qa_muse_bridge.py`가 문자열을 검사합니다.
- **새 도구를 허브에 걸 때 함께 고칠 것**: `index.html` 카드(번호·제목·3줄 설명·링크·`data-slug`·`data-kind`) → `apps.json` 항목 → `tools/qa_root.py`의 `EXPECT_CARDS`·`EXPECT_GROUPS` → `tools/build_muse_bridge.py`의 `SERVICES`와 `UPDATED` → `sitemap.xml`(이 저장소 페이지일 때만) → 두 언어 문구. 라이브 반영 뒤 `python3 tools/qa_root.py --live`와 `qa_muse_bridge.py --live`로 카드 링크 200을 확인합니다.
- **애드센스·GA4는 심사 중 상태**입니다(`ca-pub-4329093663684341`, 검토 요청 2026-12-11). "광고 없음"을 영구 약속처럼 쓰지 않습니다 — 승인되면 광고가 뜹니다. 새 페이지에도 GA4와 AdSense 메타·스크립트를 넣고, 수집 항목이 늘면 루트 `privacy.html`·`terms.html`과 해당 도구 사이트의 법적 페이지 문구를 같은 날 맞춥니다. `tools/qa_root.py`의 `LEGAL_MARKERS`·`SITEMAP_PAGES`가 이 페이지들의 마커·링크·사이트맵을 검사합니다.
- **허브 2.0 서비스 워커는 오리진 전체(scope `/`)에 등록됩니다.** 다른 다섯 사이트가 영향을 받지 않도록 `sw.js`는 허브 자체 경로(`/`, `/assets/`, `/blog/`, 법적 문서 등)만 응답하고 `mm-hub-*` 캐시만 지웁니다. 허브 파일을 바꿨으면 `sw.js`의 `VERSION`과 `index.html`의 `hub.js?v=`를 같이 올립니다(`qa_pwa.py`가 검사).
- 이 저장소에는 README가 없습니다. 사람이 보는 설명은 허브 화면과 `muse-bridge.html`이 대신하므로, **필요해지면 `README.md`를 새로 만들되 허브 카피와 같은 사실만** 적습니다.
