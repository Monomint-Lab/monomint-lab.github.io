# MonoMint SuperApp — 고객용 올인원 통합 허브 PRD · 아키텍처 · 수익화 설계서

- 작성: 2026-12-13 · 꼬망(피클) · **Draft v1.0 / 구현 착수용**
- 대상: `Monomint-Lab/monomint-lab.github.io`(Phase 1 허브 2.0) · 신규 `Monomint.Web`(Phase 2 단일 오리진 집계 배포) · 신규 `Monomint.App`(Phase 3 모바일 셸)
- 읽는 사람: 🌸 소피(대형 구현) · 🐹 햄찌(로컬 검증·PR·QA) · 🍫 쪼꼬(카피·홍보) · 수박이(자동 개선) · 꼬망(총괄) · Carpe.diem(결정)
- 참고: `sources-index.md` · `Monomint.Web-Arcade/DESIGN.md` · `docs/specs/2026-12-13-monomint-studio-prd.md` · `docs/specs/2026-12-13-global-next3-specs.md`
- 이 문서의 지위: **표시 없는 서술은 이 문서가 정한 사양**이다. 근거를 아직 못 찾았거나 사람이 정해야 하는 것은 **`확인 필요`**로 표시했다. 정책·요금 수치는 전부 **확인일(2026-12-13)과 출처**를 §22에 적었고, 출처 없는 금액은 상수로 넣지 않았다.

---

## 0. 30초 요약

Carpe.diem 님이 요구한 것은 **"무료·유료 웹앱을 모두 한방에 넣고 묶을 수 있는 앱"**이다. 그런데 웹사이트 12개를 웹뷰로 감싼 앱은 Apple 4.2/4.2.2와 Google Play 스팸 정책에서 **링크 모음·웹뷰 스팸**으로 반려된다(§2). 그래서 이 설계는 "앱 껍데기"가 아니라 **웹에는 없는 것 3종(통합 계정·오프라인·네이티브)** 을 먼저 만들고, 그 위에 유료 `MonoMint Pass`를 얹는다. 순서는 **PWA 허브 → 단일 오리진 SSO/Pass → 모바일 셸**이고, 소피 무료 크레딧이 끝나는 **2027-01-08 전에 Phase 1·2를 라이브**, Phase 3을 스토어 심사에 올리는 것이 목표다.

| 항목 | 결정 |
| --- | --- |
| 제품명 | **MonoMint** (스토어 표시명) · 앱 ID `app.monomint` · 웹 `monomint.app` |
| 한 줄 정의 | "무료 도구·게임·학습·유료 SaaS를 **한 계정과 한 결제**로 여는 앱." |
| Phase 1 (12/13~12/17) | 루트 허브를 **설치형 PWA 2.0**으로 — 즐겨찾기·최근 사용·무료/Pro 배지·검색·교차 추천·오프라인 셸. 로그인은 선택(익명 우선). |
| Phase 2 (12/18~12/26) | **단일 오리진 `monomint.app`** + Supabase Auth SSO + `user_entitlements` + **MonoMint Pass** 1결제 + 광고 분기 |
| Phase 3 (12/24~1/8) | **React+Vite+Capacitor 9 셸** → Android/iOS. 로컬 번들·푸시·위젯·오프라인 팩·다크모드. 내부 모듈은 번들 라우트(원격 코드 로딩 금지) |
| 무료 | 광고 있음 · 월 크레딧 20 · 최근 기록 20 · 즐겨찾기 무제한 · 오프라인 팩 1개 · Studio 체험 3건/월 |
| **MonoMint Pass** | 광고 제거 + 크레딧 무제한(공정사용 500/월) + 최근·동기화 무제한 + 오프라인 팩 전체 + **Studio 전 기능** + Global Pro |
| 가격(안) | **$12/월 · $99/년** (₩14,900 · ₩109,000) · Studio 단독 $9/월은 유지 — **Carpe.diem 확정** |
| 스택 | Phase 1 바닐라 JS(프레임워크 0) · Phase 2 Supabase Free + Cloudflare Pages Free · Phase 3 React 19 + Vite + Capacitor 9 |
| 고정비 | 사용자 1,000명까지 **$0/월** + 도메인 약 $14/년 + Apple $99/년 + Play $25 1회 (§9-3) |
| 1/8 목표 | Phase 1·2 라이브, Pass 결제 오픈, Android 폐쇄 테스트(12명) 진행, iOS 심사 제출 |

**이 문서로 바로 할 수 있는 일**: 소피에게 §20의 D0~D2 지시문을 주면 오늘 안에 Supabase 스키마·허브 2.0 뼈대가 서고, 햄찌에게 부록 B를 주면 `qa_root.py` 확장과 SQL 검증이 붙는다. Carpe.diem 님이 정할 것은 §21의 7개뿐이다(도메인·가격·MoR·스토어 계정·StudyQuest 포함 여부 등).

---

## 1. 이 문서가 정한 결정 (근거 포함)

| # | 결정 | 근거 | 확정자 |
| --- | --- | --- | --- |
| D1 | 슈퍼앱은 **링크 모음 앱이 아니라 "로컬 번들 + 네이티브 기능 3종 + 통합 계정"을 가진 앱**으로 만든다 | Apple 4.2.2가 "collection of links"를 명시적으로 반려 대상으로 적고, Google Play 스팸 정책이 "webview without permission"을 막는다. 링크만 감싸면 두 곳 모두에서 같은 사유로 떨어진다(§2) | 이 문서 |
| D2 | Phase 1은 **지금 오리진(`monomint-lab.github.io`)에서 PWA로 먼저 낸다** | 도메인·스토어 계정 결정을 기다리면 1/8까지 아무것도 못 낸다. PWA는 오늘 배포 가능하고, 같은 코드가 Phase 2·3의 화면 자산이 된다 | 이 문서 |
| D3 | 최종 주소는 **단일 오리진 `monomint.app` + 경로**(`/services/`, `/arcade/` …)로 통합한다 | ① 같은 오리진이면 Supabase 세션이 `localStorage` 하나로 공유돼 **SSO 인프라가 0** ② AdSense 사이트·`ads.txt`·GA4·동의 배너가 1개 ③ 도메인 평판이 한 곳에 쌓인다. 서브도메인은 쿠키·SEO가 갈라진다(§7) | 이 문서(도메인 구매는 Carpe.diem) |
| D4 | Phase 2 호스팅은 **Cloudflare Pages Free**로 옮긴다 | GitHub Pages 약관이 "상업 거래·SaaS 호스팅"을 명시적으로 금지한다. Cloudflare Pages는 정적 자산 무제한·상업 사용 허용·빌드 500회/월 무료(§9-3) | 이 문서 |
| D5 | 인증은 **Supabase Auth**, **익명 로그인 먼저 → 이메일/Google/Apple 연결**. 무료 도구는 로그인 없이 전부 사용 | Apple 5.1.1(v) "계정 기반 기능이 크지 않으면 로그인 없이 쓰게 하라" + 4.8(제3자 로그인 시 동등한 대안 제공). 익명 세션이 가입 마찰을 없애고, 저장·동기화 시점에 계정으로 승격한다 | 이 문서 |
| D6 | 크레딧은 **"서버가 대신 해 주는 일"에만** 매긴다(동기화 저장·공유 링크·내보내기·오프라인 팩). AI 토큰 크레딧으로 팔지 않는다 | 우리는 서버 LLM을 호출하지 않아 원가가 $0다. "AI 크레딧"으로 팔면 원가와 무관한 과금이 되어 신뢰를 잃고, Apple 3.1.1 디지털 재화 이슈만 키운다 | 이 문서 |
| D7 | **MonoMint Pass = 1결제 번들**(Studio 포함). Studio 단독 상품은 유지 | Studio PRD의 $9 단독가와 충돌하지 않게, Pass는 "Studio + Global Pro + 광고 제거 + 크레딧"을 묶어 $12로 책정. 단독 대비 25~30% 할인 체감 | 이 문서(가격은 Carpe.diem) |
| D8 | 앱 안 디지털 결제는 **iOS는 IAP 필수(미국 외)**, 미국은 외부 링크 허용. Android는 Play Billing 또는 미국 대체 결제 프로그램 | Apple 3.1.1(a): 미국 스토어프런트만 외부 링크에 권한이 필요 없고, 그 외 지역은 금지. Google은 2025-10-29 법원 명령으로 미국에서 Play Billing 강제가 사라졌지만 대체 결제 프로그램은 10~25% 수수료·보고 의무가 있다(§13-4) | 이 문서 |
| D9 | **앱 안 광고는 AdMob만.** AdSense를 앱 UI에 직접 넣지 않는다 | AdSense 정책이 "소프트웨어 애플리케이션에 통합 금지(AdMob 예외)"라고 적고, 웹뷰는 WebView API for Ads + Google Mobile Ads SDK 조합만 허용한다(§8) | 이 문서 |
| D10 | StudyQuest는 **보호자 게이트 모듈**로 넣고, 아동 대상 화면에는 광고·추적을 넣지 않는다. 별도 앱은 유지 | Apple 1.3/5.1.4, Google Play Families 정책. 학습 앱을 성인용 슈퍼앱에 그대로 노출하면 아동 대상 앱 요건이 슈퍼앱 전체에 번진다 | 이 문서 |
| D11 | Phase 3 셸은 **Capacitor 9 + 로컬 번들**. `server.url`로 웹사이트를 띄우지 않는다 | 원격 URL을 주 화면으로 쓰면 4.2.2 "repackaged website"와 Play "webview" 판정이 그대로 돌아온다. Capacitor 9.2.0이 2026-12-11 현재 최신(§22) | 이 문서 |
| D12 | 새 이미지 파일 금지 규칙 유지 | 기존 `favicon.svg`·`icon-*.png`·실제 화면 캡처만 사용. 앱 아이콘은 기존 SVG를 1024px로 래스터화, 스토어 스크린샷은 실기기 캡처 | 이 문서 |
| D13 | 결제 MoR은 **Paddle 1순위 유지, Creem 2순위** | Studio PRD와 일관성. Paddle은 구독·세금·분쟁 처리 성숙, 한국 개인/sole trader 가입 가능. Creem은 한국 개인 온보딩이 명시적이고 수수료가 낮아(3.9%+$0.40) **Paddle 심사가 막힐 때의 대안**으로 둔다(§13-1) | 이 문서(가입은 Carpe.diem) |
| D14 | Android는 **개인 계정이면 12명×14일 폐쇄 테스트를 12/26까지 시작**한다. 조직 계정(D-U-N-S)이면 이 요건이 없다 | Google Play는 2023-11-13 이후 생성된 개인 계정에 12명·14일 연속 테스트를 요구한다. 12/26 시작 → 1/9에 14일 충족 → 1/10 전후 프로덕션 승인. 1/8 이후가 되지만, 셸 뼈대가 12/26에 나오므로 이보다 앞당기려면 조직 계정이 필요하다(§6-4) | 이 문서(계정 유형은 Carpe.diem) |
| D15 | Phase 1의 로그인·동기화는 **허브 오리진 안에서만** 동작한다고 문서·화면에 명시한다 | GitHub Pages 오리진이 다르면 `localStorage`가 갈라진다. "전 앱 동기화"는 Phase 2 단일 오리진에서만 참이 된다. 과장하지 않는다 | 이 문서 |
| D16 | 광고 분기는 **`ADS_ENABLED` + 엔타이틀먼트** 두 값으로만 결정하고, Pass 회원에게는 광고 스크립트를 아예 로드하지 않는다 | 로드한 광고를 CSS로 숨기는 것은 정책 위반이고 CLS·신뢰 손실도 크다. 슬롯은 고정 높이로 예약하고, 자격 확인 전에는 요청하지 않는다(§8) | 이 문서 |
| D17 | Phase 1은 **정적 카드를 없애지 않고 JS로 강화**한다 | 카드 12장과 순서는 `tools/qa_root.py`의 `EXPECT_CARDS` 계약이고, 검색 색인·ItemList JSON-LD도 정적 마크업에 걸려 있다. JS 렌더로 바꾸면 SEO와 QA가 동시에 깨진다 | 이 문서 |
| D18 | 1/8 이후에는 **기능 동결**, 유지비 0 운영만 한다 | 소피 무료 크레딧 종료. 새 기능은 유료 전환이 측정된 것만 월 1회. 인프라는 Free 티어 안에서 자동 유지(§6-5) | 이 문서 |

---

## 2. 왜 리젝이 나는가 — 정책의 실제 문장

### 2-1. Apple: "웹사이트를 다시 포장한 앱"과 "링크 모음"

App Store 심사 지침(2026-10-16 개정판)의 관련 문장은 세 개다.

- **4.2 Minimum Functionality** — "Your app should include features, content, and UI that elevate it beyond a repackaged website. If your app is not particularly useful, unique, or 'app-like,' it doesn't belong on the App Store."
- **4.2.2** — "Other than catalogs, apps shouldn't primarily be marketing materials, advertisements, web clippings, content aggregators, or **a collection of links**."
- **4.7 Mini apps** — HTML5/JavaScript 미니앱은 허용되지만, 4.7.1이 **디지털 재화는 3.1(IAP)을 따르라**고 요구하고, 4.7.4가 **앱 안 소프트웨어 전체의 목록과 universal link**를 요구한다.

즉 "도구 12개로 가는 링크 카드"만 있는 앱은 4.2.2의 "collection of links"에 정확히 해당한다. 반대로 **4.7 구조를 제대로 갖추면** 미니앱 호스트는 허용된다. Apple은 최근 Mini Apps Partner Program도 운영하며, 요건을 갖춘 호스트 앱의 미니앱 IAP 수익 85%를 지급한다. 우리에게 필요한 것은 "카탈로그"가 아니라 **4.7.1·4.7.4를 만족하는 호스트**다.

또 하나, 4.2.3(ii)는 "최초 실행 때 추가 리소스를 내려받으면 **크기와 다운로드 사실을 먼저 고지**하라"고 한다. 오프라인 팩을 파는 순간 이 조항이 적용된다(§4-2).

### 2-2. Google Play: 웹뷰 스팸과 제한 기능

- **Spam — Webviews and Affiliate Spam** — "We don't allow apps whose primary purpose is to drive affiliate traffic to a website or **provide a webview of a website without permission** from the website owner or administrator."
- **Spam — Repetitive Content** — 같은 경험을 여러 앱으로 쪼개 올리면 위반. "여러 개의 작은 앱" 전략은 여기서 막힌다.
- **Functionality, Content, and User Experience — Limited Functionality and Content** — "Apps ... that do not have the basic degree of adequate utility as mobile apps ... are not allowed."

우리는 사이트 소유자이므로 "permission" 요건은 통과한다. 그러나 **Limited Functionality**는 별개 요건이라, 웹뷰에 사이트 헤더·푸터만 띄우면 여전히 반려된다. Google이 공식 블로그에서 "웹뷰 제출이 대부분이며, 사용자가 크롬에서 할 수 없는 일을 앱에서 하게 하라"고 적은 이유다. 통과 신호는 ① 소유 증명(개발자 프로필에 웹사이트 인증) ② 앱다운 내비게이션 ③ **크롬이 못 하는 네이티브 기능** ④ 끊김 없는 완결성이다.

### 2-3. 결론: 통과 공식은 하나다

| 심사관이 던지는 질문 | 필요한 증거 | 이 설계의 답 |
| --- | --- | --- |
| "이 사이트 네가 맞나?" | 개발자명·도메인·개인정보처리방침·소유 인증이 같은 브랜드 | `monomint.app` 단일 도메인, 스토어 개발자명 `MonoMint`, `app-ads.txt`, Search Console 소유 인증 |
| "크롬으로 열면 되잖아?" | 네이티브 기능 2개 이상이 실제 흐름에 쓰임 | 푸시(일일 챌린지·결제일), 위젯(스트릭·크레딧), 오프라인 팩(지하철), 생체 잠금, 공유 시트 |
| "앱 안에서 끝나나?" | 링크로 나가지 않고 화면·상태가 이어짐 | 로컬 번들 라우트, 최근 기록 이어서 하기, 앱 내 계정·결제·삭제 |
| "링크 모음 아닌가?" | 카탈로그가 아니라 **하나의 제품 경험** | 통합 계정·크레딧·즐겨찾기·최근 기록이 앱 전체에 걸림(§4) |
| "돈은 정당하게 받나?" | 디지털 재화는 IAP 또는 허용된 외부 결제 | iOS IAP, Android Play Billing/미국 프로그램, 웹은 MoR(§13) |

### 2-4. 이 설계가 일부러 하지 않는 것

- **링크만 있는 랜딩 앱**: 4.2.2·Play 웹뷰 스팸. 100% 반려.
- **앱마다 따로 올리기**: Play 반복 콘텐츠 정책과 심사·유지비 폭발. 대신 한 앱 안 미니앱 목록(4.7.4)으로 간다.
- **웹사이트를 `server.url`로 띄우기**: Capacitor에서 가장 빠른 길이지만 가장 확실한 반려 사유다.
- **광고를 앱 UI에 직접(AdSense)**: 정책 위반. 앱은 AdMob, 웹은 AdSense로 분리한다.
- **로그인 벽**: 5.1.1(v) 위반 소지 + 전환 손실. 익명으로 전부 쓰게 하고 저장 시점에만 계정을 요구한다.

---

## 3. 제품 정의 — 하나의 계정, 다섯 개의 문

### 3-1. 지금 있는 것 (2026-12-13 실측)

| 묶음 | 저장소 | 라이브 | 주소 패턴 |
| --- | --- | --- | --- |
| 게임 4 | `Monomint.Web-Arcade` | `01-orbit-merge`, `03-five-sec`, `07-sequence-memory`, `08-dodge-rush` | `/Monomint.Web-Arcade/apps/<slug>/` |
| 한국 도구 8 | `Monomint.Services` · `Monomint.Tools` · `ReviewReply` · `ClipBrief` | `02-salary-2027`, `04-quick-decision`, `05-prompt-builder`, `06-exam-maker`, `10-severance-leave`, Tools, ReviewReply, ClipBrief | `/Monomint.Services/apps/...`, `/Monomint.Tools/`, `/Monomint.ReviewReply/`, `/Monomint.ClipBrief/` |
| 글로벌 도구 | `Monomint.Global` | **3종 라이브**(`freelance-tax`, `w2-vs-1099`, `ai-roi`) + 4~6호 스펙 3종 | `/Monomint.Global/apps/<slug>/` |
| 학습 | `Monomint.StudyQuest` | React+PWA+Capacitor+Supabase, M1 프로토타입 | 별도 배포 |
| 유료 SaaS | `Monomint.Studio` (저장소 생성 예정) | PRD 완료, 구현 전 | `studio.monomint.app` 또는 `/studio/` |

> **숫자 정정**: Carpe.diem 요구사항에는 "글로벌 5종"으로 적혀 있으나 2026-12-13 저장소 실측은 **3종 라이브 + 3종 스펙(4~6호)** 이다. "5종"은 4호·5호가 머지되는 시점에 성립한다. 허브 카피에는 실제 라이브 수만 쓴다(현재 12 + 글로벌 3 = 15, 글로벌은 허브 카드에 아직 없음).

### 3-2. 카탈로그 (앱·웹 공통 단일 소스 `apps.json`)

Phase 1에서 `apps.json`을 만들고, 허브·PWA·Phase 3 셸이 **같은 파일**을 읽는다. 카드 마크업은 정적으로 유지하고(D17), `apps.json`은 배지·검색·추천·설치 목록에만 쓴다.

```json
{
  "version": "2026-12-13.1",
  "apps": [
    {
      "slug": "01-orbit-merge",
      "name": { "ko": "Orbit Merge", "en": "Orbit Merge" },
      "kind": "game",
      "tier": "free",
      "url": "/arcade/01-orbit-merge/",
      "legacyUrl": "/Monomint.Web-Arcade/apps/01-orbit-merge/",
      "platforms": ["web", "android", "ios"],
      "tags": ["puzzle", "daily"],
      "offline": { "pack": "orbit-merge-core", "bytes": 180000 },
      "order": 10
    }
  ]
}
```

- `tier`: `free` | `pro`(부분 유료) | `pass`(Pass 전용). 배지는 `FREE`·`PRO`·`PASS` 3종.
- `offline.pack`: 오프라인 팩이 있으면 파일명. 없으면 생략.
- `url`은 **Phase 2 최종 경로**, `legacyUrl`은 현재 GitHub Pages 경로. Phase 1은 `legacyUrl`, Phase 2는 `url`을 쓴다.
- 새 앱을 추가할 때 고치는 곳: `apps.json` → 정적 카드 → `qa_root.py EXPECT_CARDS` → `build_muse_bridge.py SERVICES` → 두 언어 문구(기존 규칙 그대로).

### 3-3. 사용자 여정 — 발견에서 결제까지 6단계

| 단계 | 사용자가 하는 일 | 우리가 거는 것 | 이탈 방지 |
| --- | --- | --- | --- |
| 1 발견 | 검색으로 도구 하나에 들어옴 | 정적 SEO 페이지, 3초 내 결과 | 로그인·설치 요구 없음 |
| 2 첫 성공 | 계산·게임 한 판 완료 | 결과 복사·공유 | 강제 가입 없음. 익명 세션만 조용히 생성 |
| 3 재방문 | 이틀 뒤 같은 도구 | PWA 설치 유도, 최근 사용 | 설치 배너는 2회 방문 후 1회만 |
| 4 축적 | 즐겨찾기 3개, 최근 5개 | "내 도구" 화면, 기기 간 동기화 | 동기화 시점에 계정 연결(익명→이메일) |
| 5 벽 | 크레딧 소진·광고 피로·Studio 공유 4번째 | Pass 제안(맥락형) | 벽은 **가치를 본 직후** 한 곳에서만 |
| 6 결제 | Pass 구독 | 웹 결제(MoR) 또는 앱 IAP | 결제 즉시 광고 제거·전 앱 해제 |

### 3-4. 안티 타깃

- 12개를 **한 화면에 다 보여 주려는 사람**: 검색·최근·즐겨찾기가 먼저다. 전체 목록은 두 번째 화면.
- **AI 채팅을 기대하는 사람**: 우리는 프롬프트·계산·점검 도구다. "AI가 대신 해 준다"는 카피 금지.
- **팀 협업**: 좌석·권한·공유 워크스페이스는 v1 금지(Studio PRD D10과 동일).
- **아동 단독 사용**: StudyQuest는 보호자 계정 전제. 슈퍼앱은 아동 혼자 쓰는 앱이 아니다.

---

## 4. 세 가지 구조 — 리젝을 피하면서 전환을 올리는 장치

세 구조는 장식이 아니라 **심사 통과 요건과 수익화 장치를 동시에 만족**하도록 짝지어져 있다. 하나라도 빠지면 "웹뷰"로 보이고, 셋이 다 붙으면 "앱"이 된다.

### 4-1. 구조 A — 통합 계정 · 크레딧 · 즐겨찾기 동기화

**무엇을 만드나**

- Supabase Auth 기반 **한 계정**. 익명 세션으로 시작해 이메일 매직링크·Google·Apple을 연결한다.
- `user_entitlements` 한 행이 Pass/Studio/Global Pro를 모두 표현한다. 앱·웹·Studio가 같은 함수로 자격을 읽는다.
- `favorites`(앱 단위) + `recent_items`(앱 안 작업 단위) + `credit_ledger`(append-only)를 서버에 둔다.
- 화면: `/account/`(프로필·구독·기기·데이터 내보내기·계정 삭제), 허브의 "내 도구" 섹션.

**왜 리젝을 피하나**

- 계정 기반 기능은 4.2의 "app-like" 신호다. 여러 앱에 걸친 동기화는 웹사이트 하나로는 제공하기 어렵다.
- Apple 4.8: Google 로그인을 넣으면 **Sign in with Apple**을 동등하게 제공해야 한다. Supabase Apple provider로 충족.
- Apple 5.1.1(v): 계정 생성이 있으면 **앱 안에서 계정 삭제**가 가능해야 한다. `/account/delete`는 앱 내 3탭 안에 둔다.
- Google Play 데이터 삭제 정책: 앱 내 삭제 + 웹 삭제 링크를 모두 제공한다.

**왜 전환이 오르나**

- **귀속**: 익명 → 계정 전환 순간이 LTV가 갈린다. 즐겨찾기 3개·최근 5개를 넘긴 사용자에게만 계정을 요구한다(전환율이 가장 높은 지점).
- **전환비용**: 즐겨찾기와 최근 기록이 쌓일수록 다른 도구로 옮기기 어렵다.
- **측정 가능한 가치**: 크레딧은 "남은 양"을 눈에 보이게 만든다. 무료 20개를 다 쓰고 21번째에서 벽을 만나면, 그때의 가치는 기능 목록이 아니라 **지금 하려는 일**이다.
- **번들 인식**: 한 계정으로 5개 문이 열리면 Pass 가격이 "도구 하나 값"이 아니라 "도구함 값"으로 읽힌다.

**구현 스펙**

| 항목 | 사양 |
| --- | --- |
| 익명 로그인 | Supabase `signInAnonymously()`, 기기 `localStorage`에 세션. 30일 미사용 시 정리 |
| 계정 연결 | `linkIdentity({ provider })`, 이메일은 `updateUser({ email })` + OTP |
| 로그인 수단 | 이메일 매직링크(Resend SMTP), Google, Apple. 그 외 금지 |
| 동기화 단위 | 즐겨찾기: 앱 slug. 최근: `(app_slug, item_key)` + `payload` ≤ 8KB |
| 무료 한도 | 즐겨찾기 무제한 · 최근 20 · 기기 2대 |
| Pass 한도 | 최근 200 · 기기 5대 · 내보내기 무제한 |
| 충돌 | `updated_at` 최신 우선(last-write-wins). 삭제는 tombstone 7일 |
| 오프라인 | 변경은 로컬 큐에 쌓고 복귀 시 `idempotency_key`로 재생 |
| 계정 삭제 | 30일 유예 후 cascade. 결제 기록은 법정 보존분만 남기고 익명화 |

**계측**

`auth_anon_created` → `auth_linked`(provider) → `fav_add` 3회 → `recent_open` 5회 → `pass_view` → `pass_purchase`. 퍼널 목표: 익명→계정 12%, 계정→Pass 2.5%(§17).

**실패 조건(이렇게 되면 되돌린다)**

- 첫 방문에 로그인 모달이 뜨면 실패. 익명 세션은 **화면에 보이지 않아야** 한다.
- 동기화가 2초를 넘거나 충돌로 즐겨찾기가 사라지면 실패. 로컬 우선 + 서버 병합으로 되돌린다.
- 크레딧 잔액이 화면마다 다르면 실패. 단일 `credit_balances` 뷰만 쓴다.

### 4-2. 구조 B — 오프라인 팩 · 최근 기록 이어하기

**무엇을 만드나**

- **오프라인 팩**: 가이드·프롬프트 팩·시험지 템플릿·게임 시드·StudyQuest 요약 노트를 버전·체크섬·크기와 함께 내려받아 기기에 저장한다. 웹은 Cache API, 앱은 IndexedDB + Filesystem.
- **최근 기록 이어하기**: 계산기 입력값, 만들던 시험지, 게임 런, 회의 타이머 상태를 `recent_items.payload`로 저장하고 "이어서 하기" 카드를 띄운다.
- **오프라인 셸**: 지하철·비행기에서 허브와 이미 받은 팩이 열린다. 서버가 죽어도 도구는 동작한다.

**왜 리젝을 피하나**

- 오프라인 동작은 **웹사이트와 구분되는 지속적 효용**이다. 4.2의 "lasting entertainment value or adequate utility"에 직접 대응한다.
- 4.2.3(ii): 팩 다운로드 전 **크기·용량·소요**를 고지하고 동의를 받는다(§16-4 화면).
- 네이티브 저장소(앱)와 서비스워커(웹)를 쓰므로 Play의 "Chrome이 못 하는 일" 신호가 된다.
- 콘텐츠가 앱 안에 있으므로 "링크 모음"이 아니라 **콘텐츠 앱**으로 읽힌다.

**왜 전환이 오르나**

- 무료는 팩 1개 포함, Pass는 전체. 추가 팩은 크레딧 2/개로도 열 수 있다(카드 결제 없이 체험). 첫 팩은 **가장 쓸모 있는 하나**(예: 시험지 템플릿)로 고정한다.
- "이어서 하기"는 재방문 이유를 만든다. 최근 기록이 5개를 넘으면 "동기화하려면 계정" → "무제한은 Pass".
- 오프라인 팩은 **환불 불가 디지털 콘텐츠**로 고지할 수 있어(전자상거래법 예외 요건 충족 시) 구독 이탈을 줄인다. 단, 요건·문구는 §18-3 검토 후.

**구현 스펙**

| 항목 | 사양 |
| --- | --- |
| 팩 형식 | `.zip`(JSON + HTML + SVG), `manifest.json`에 `version`·`sha256`·`bytes`·`minAppVersion` |
| 저장 위치 | 웹: Cache Storage `mm-pack-v1` / 앱: IndexedDB `mm-packs` + Filesystem |
| 최대 크기 | 팩 1개 ≤ 5MB, 전체 ≤ 50MB(무료 1개, Pass 전체) |
| 무결성 | 다운로드 후 SHA-256 검증, 실패 시 재시도 1회 후 삭제 |
| 만료 | `expires_at` 지나면 "업데이트" 배지. 강제 삭제는 안 함 |
| 최근 기록 | `payload` ≤ 8KB, 민감정보(주민번호·계좌) 저장 금지, 30일 후 자동 정리 |
| 웹 오프라인 | 서비스워커 프리캐시: 셸 + 앱 12개 아이콘 + 마지막 방문 가이드 3장 |
| 앱 오프라인 | 셸 번들에 핵심 3도구 포함(≤ 8MB), 나머지는 팩 |

**계측**: `pack_view` → `pack_download` → `pack_open_offline` → `pack_pass_cta`. 목표: 팩 다운로드 사용자의 D7 리텐션 +8%p.

**실패 조건**

- 팩이 낡아 도구 버전과 안 맞으면 실패. `minAppVersion`으로 차단하고 자동 갱신.
- 저장 용량이 50MB를 넘으면 실패. LRU로 오래된 팩부터 제안 삭제.

### 4-3. 구조 C — 네이티브 푸시 · 위젯 · 다크모드

**무엇을 만드나**

- **푸시**: 일일 챌린지, 스트릭 위험, 고정비 결제일, 시험 예정, StudyQuest 학습 시간·보상 승인, Pass 갱신 3일 전. 로컬 알림(시간 기반)과 원격 푸시(서버 이벤트)를 구분한다.
- **위젯**: Android App Widget / iOS WidgetKit. 스트릭·보유 크레딧·오늘의 챌린지·최근 도구 1개. 탭하면 딥링크로 해당 화면.
- **다크모드**: 시스템 따름 + 수동 전환. `--mm-*` 토큰만 명도 반전. 웹·앱 동일.

**왜 리젝을 피하나**

- 푸시·위젯·생체 잠금은 **네이티브 API**다. 웹앱이 대체할 수 없고, 4.2/Play Limited Functionality의 가장 강한 반증이다.
- 위젯은 홈 화면에 상주해 "이 앱은 웹사이트가 아니다"를 심사관과 사용자 모두에게 보여 준다.
- 다크모드는 심사 항목은 아니지만, iOS 시스템 다크모드에서 흰 화면이 튀면 4.0(디자인) 지적이 붙는다.

**왜 전환이 오르나**

- 푸시는 재방문을 만든다. 재방문이 없으면 크레딧도 소진되지 않고 Pass 벽도 만나지 않는다.
- 위젯의 "남은 크레딧"은 **매일 보이는 광고판**이다. 0에 가까워질 때 Pass CTA가 자연스럽다.
- 다크모드는 유료 인상이 아니라 **품질 신호**다. 이걸 유료로 팔지 않는다(평판 손실이 이득보다 크다).

**구현 스펙**

| 항목 | 사양 |
| --- | --- |
| 푸시 토큰 | FCM(Android) + APNs(iOS), `devices` 테이블에 기기별 저장 |
| 토픽 | `daily`, `billing`, `study`, `pass`, `product` 5종. 기본은 `daily`만 켜짐 |
| 조용시간 | 21:00~08:00 KST 발송 금지(로컬 알림 제외). 마케팅 푸시는 주 1회 |
| 아동 | 14세 미만 계정·보호자 미승인 계정에는 마케팅 푸시 금지 |
| 위젯 갱신 | 15분~1시간(OS 정책), 앱 열 때 즉시 갱신. 서버 호출 없이 로컬 캐시 |
| 위젯 데이터 | App Group(iOS) / SharedPreferences(Android)에 `tier`, `credits`, `streak`, `lastTool` |
| 딥링크 | `https://monomint.app/open/<slug>?...` + `monomint://` (앱) |
| 다크모드 | `prefers-color-scheme` + `mm.theme`(system/dark/light). FOUC 방지 인라인 스크립트 |
| 접근성 | 다크 대비 4.5:1, 모션 감소 존중, 44px |

**계측**: `push_permission` → `push_open` → `widget_add` → `widget_open` → `pass_view`. 목표: 푸시 허용 40%, 위젯 설치 8%, 위젯 사용자 D30 +10%p.

**실패 조건**

- 주 3회 넘는 푸시는 실패. 알림 피로는 삭제로 이어진다.
- 위젯이 30분 넘게 낡으면 실패. 마지막 갱신 시각을 위젯에 표시한다.

### 4-4. 셋이 한 몸인 이유

```
[발견] 웹 검색 → 정적 도구 페이지 (로그인 없음)
   │
   ├─(A) 익명 세션 → 즐겨찾기 3개 → 계정 연결 → 기기 간 동기화
   │                                   └→ 크레딧 잔액이 모든 문에서 동일
   ├─(B) 최근 기록 → "이어서 하기" → 오프라인 팩 다운로드 → 지하철에서 사용
   │                                   └→ 팩 전체는 Pass
   └─(C) 앱 설치 → 푸시·위젯 → 매일 재방문 → 크레딧 소진 → Pass 벽
```

- A는 **누구인지**를 만들고, B는 **돌아올 이유**를 만들고, C는 **매일 보이게** 만든다.
- 셋 중 하나만 있으면 각각 "로그인 앱", "다운로드 앱", "알림 앱"으로 보인다. 셋이 겹칠 때 비로소 "슈퍼앱"이 된다.
- 수익화는 A의 벽(크레딧·동기화), B의 벽(팩 전체), C의 벽(광고 제거)에서 각각 발생한다. 같은 Pass가 세 곳에서 다른 이유로 팔린다.

---

## 5. 무료 / MonoMint Pass 경계와 가격

### 5-1. 경계표

| 기능 | Free | Pass | 왜 이 경계인가 |
| --- | --- | --- | --- |
| 모든 무료 도구·게임 | 사용 | 사용 | 입구는 막지 않는다(SEO·심사·신뢰) |
| 광고 | 있음 | 없음 | 가장 즉각적인 체감 가치 |
| 월 크레딧 | 20 | 무제한(공정사용 500) | 반복 사용의 벽 |
| 즐겨찾기 | 무제한 | 무제한 | 습관은 막지 않는다 |
| 최근 기록 동기화 | 20개 · 기기 2대 | 200개 · 기기 5대 | 축적의 벽 |
| 오프라인 팩 | 1개 포함(추가 팩은 크레딧 2/개) | 전체 | 콘텐츠의 벽 |
| 내보내기(PDF/CSV) | 일 3회 | 무제한 | 업무 사용의 벽 |
| Studio | 체험 3건/월 | 전 기능 | 고가 상품을 번들에 넣어 가격 정당화 |
| Global Pro(저장 프리셋·비교 저장) | 1개 | 무제한 | 해외 사용자 업셀 |
| StudyQuest 연동 | 보호자 1자녀 | 보호자 3자녀 + 보상 템플릿 | 가족 번들 |
| 우선 지원 | 일반 | 48시간 이내 | 유료의 실질 혜택 |
| 새 기능 얼리 액세스 | 없음 | 있음 | 유지 동기 |

원칙 3개:
1. **무료로 실제 일이 끝나야 한다.** 크레딧 20개는 "한 달에 한 번은 끝까지" 쓸 수 있는 양.
2. **벽은 가치 직후에만.** 계산 결과를 보기 전, 게임 시작 전, 저장 버튼 누르기 전에 막지 않는다.
3. **광고 제거는 Pass의 최소 조건이지 전부가 아니다.** 광고만 없애는 $3 상품은 만들지 않는다(번들 가치 훼손).

### 5-2. 가격 3안

| 안 | 월 | 년 | Pass 포함 | 장점 | 단점 |
| --- | --- | --- | --- | --- | --- |
| A 저가 | $6.99 | $59 | 광고 제거+크레딧+팩 | 전환 쉬움 | Studio $9 단독과 역전 → Studio 잠식 |
| **B 권장** | **$12** | **$99** | **Studio 전 기능 포함** | Studio+Global+광고 제거 합계 $14~17 대비 25~30% 할인. 객단가 방어 | $12 심리 저항 |
| C 고가 | $19 | $149 | B + 우선 지원 + 평생 할인 | ARPU 높음 | 초기 볼륨 부족, 검증 전 위험 |

- **권장 B**: 월 $12 / 년 $99(31% 할인). 한국 표시 ₩14,900 / ₩109,000.
- Studio 단독 $9는 유지한다. "Studio만 필요"한 사람을 죽이지 않고, Pass는 "도구함 전체"를 산다.
- 연간 결제를 기본 탭으로. 월간은 "먼저 해 보기"로 둔다.
- 1/8까지는 **런칭 가격**(년 $79, 선착순 100명)을 쓸 수 있다. 가격 실험은 Carpe.diem 결정.

### 5-3. 크레딧 설계 — "서버가 해 주는 일"만 센다

D6에 따라 서버 LLM을 크레딧으로 팔지 않는다. 크레딧은 **우리 서버 자원을 쓰는 행동**에만 붙는다.

| 행동 | 차감 | 이유 |
| --- | --- | --- |
| 최근 기록 서버 저장(20개 초과분) | 1/건 | DB·egress |
| 공유 링크 생성(Studio·도구) | 1/건 | 저장·만료 관리 |
| PDF/CSV 내보내기(일 3회 초과) | 1/건 | 서버 렌더가 아니라도 공유 저장 |
| 오프라인 팩 추가 다운로드 | 2/개 | 대역폭 |
| StudyQuest 보호자 리포트 생성 | 3/건 | 집계 쿼리 |
| 계산·게임·프롬프트 생성 | 0 | 전부 브라우저에서 끝남 |

- 무료 월 20, Pass는 원장에 차감하지 않고 `usage_counters`에만 기록(공정사용 500).
- 잔액은 `credit_balances` 뷰 하나로만 읽는다. 화면·서버·앱이 같은 값을 본다.
- 크레딧은 **이월하지 않는다**(월 단위 리셋). 이월은 부채가 되고 가격을 복잡하게 만든다.
- 크레딧을 현금처럼 팔지 않는다(Apple 3.1.1·전자상거래법 이슈). Pass에 포함된 사용량이다.

### 5-4. Paywall 7곳 — 문구는 짧게, 이유는 구체적으로

| # | 위치 | 트리거 | 문구(ko) | 문구(en) |
| --- | --- | --- | --- | --- |
| 1 | 크레딧 0 | 21번째 저장 | "이번 달 저장을 다 썼어요. Pass면 계속 저장됩니다." | "You've used this month's saves. Pass keeps them going." |
| 2 | 최근 20개 | 21번째 최근 | "최근 기록 20개까지 무료. Pass는 200개를 기기 간에 맞춥니다." | "Free keeps 20 recents. Pass syncs 200 across devices." |
| 3 | 오프라인 팩 2번째 | 다운로드 클릭 | "이 팩은 Pass에 포함. 지하철에서도 열립니다." | "Included with Pass — works offline." |
| 4 | 내보내기 4번째 | PDF 클릭 | "오늘 3번 내보냈어요. Pass는 무제한입니다." | "Three exports today. Pass is unlimited." |
| 5 | 광고 | 3세션 연속 | "광고 없이 쓰기 — 월 $12, 언제든 해지." | "Go ad-free — $12/mo, cancel anytime." |
| 6 | Studio 공유 4번째 | 공유 클릭 | "이번 달 공유 3건을 썼어요. Pass에 Studio가 포함됩니다." | "Three shares this month. Studio is included in Pass." |
| 7 | 설정 | 상시 | "Pass 관리" | "Manage Pass" |

- 모든 문구에 **가격·해지 조건**을 함께 쓴다. 다크패턴 금지.
- "평생", "무제한" 단독 표기는 금지(공정사용·약관 근거 없음). "공정사용 500/월"을 같은 화면에 적는다.

### 5-5. 광고 수익 vs 구독 수익 — 왜 구독이 먼저인가

가정: 국내·해외 혼합 AdSense RPM $1~5, 페이지뷰 1회당 광고 수익 $0.001~0.005.

| 항목 | 광고 | Pass |
| --- | --- | --- |
| 1,000 페이지뷰 | $1~5 | — |
| Pass 1건(월) | — | 순 $10.4~11.1(수수료 차감 후) |
| 같은 $10.4를 광고로 | 2,000~10,000 PV | 결제 1건 |
| 이탈 위험 | 광고 차단·CLS·신뢰 | 해지 |

- 광고는 **무료 사용자의 비용을 상쇄**하는 장치로만 두고, 성장 엔진은 Pass로 잡는다.
- 광고 승인 전(현재 심사 중)에도 Pass는 팔 수 있다. 승인되면 무료 사용자 ARPU만 올라간다.
- 광고를 없애는 것이 Pass의 **첫 번째 메시지**지만, 가격 정당화는 Studio·크레딧·동기화가 한다.

---

## 6. 3단계 로드맵

### 6-1. Phase 1 — 웹 통합 허브 2.0 (PWA) · 12/13~12/17

**목표**: 지금 오리진에서 "링크 목록"을 "설치형 앱"으로 바꾼다. 서버 없이, 새 라이브러리 없이.

**범위**

1. `manifest.webmanifest` — 이름 `MonoMint`, `start_url:/`, `display:standalone`, 테마 `#060809`, 아이콘은 기존 `favicon.svg` + `icon-192/512` 재사용.
2. `sw.js` — 셸 프리캐시, 가이드 stale-while-revalidate, 오프라인 폴백 `offline.html`, 버전 갱신 토스트.
3. `apps.json` + `assets/hub.js` — 배지·검색·즐겨찾기·최근 사용·교차 추천. 정적 카드는 그대로 둔다(D17).
4. 즐겨찾기: 카드 별 버튼(44px), `monomint.favs.v1`, "내 도구" 섹션 상단 고정.
5. 최근 사용: 카드 클릭 시 `{slug, ts}` 기록, 최대 8개 노출. `monomint.recent.v1`.
6. 무료/Pro/PASS 배지: `apps.json`의 `tier`에서 렌더. Studio·Global Pro 카드에 `PRO`, Pass 전용 팩에 `PASS`.
7. 교차 추천 배너: 규칙 기반 1개. 예) 급여 계산 → 퇴직금 / 시험지 → StudyQuest / 3세션 → Pass. 닫으면 7일 숨김.
8. 검색·필터: `/` 포커스, Esc 초기화, 카테고리 칩(게임·도구·글로벌·학습·유료), 결과 수 ARIA 라이브.
9. 설치 유도: `beforeinstallprompt` 버튼, iOS는 "공유 → 홈 화면에 추가" 시트. standalone이면 숨김.
10. 선택 로그인: Supabase 익명 → 이메일/Google/Apple. **동기화는 허브 오리진 안에서만**(D15). Phase 2에서 전 앱으로 확장.

**산출물**

```
index.html                 # 정적 카드 유지 + hub.js 로드 + manifest
manifest.webmanifest
sw.js
offline.html
apps.json
assets/hub.js              # ≤ 25KB gzip, 프레임워크 0
assets/hub.css             # 기존 인라인 스타일에서 분리(선택)
docs/specs/...             # 이 문서
tools/qa_root.py           # PWA·즐겨찾기·최근·배지 검사 추가
```

**완료 정의(DoD)**

- 390·320·1280, KO/EN 6뷰에서 콘솔 에러 0·가로 스크롤 0·카드 12장 순서 유지.
- 오프라인 모드에서 허브·오프라인 페이지·마지막 가이드 1장이 열린다.
- 즐겨찾기·최근 사용이 새로고침 후 유지되고, 44px·대비 4.5:1 충족.
- LCP ≤ 2.0s(4G, 모바일), CLS ≤ 0.02, JS ≤ 25KB gzip.
- `python3 tools/qa_root.py` PASS, `--live` 배포 후 PASS.

### 6-2. Phase 2 — 단일 오리진 · SSO · MonoMint Pass · 12/18~12/26

**목표**: 한 주소·한 계정·한 결제. 광고 분기와 자격 게이팅을 전 표면에 붙인다.

**범위**

1. 도메인 `monomint.app` 연결(Cloudflare DNS → Pages), `Monomint.Web` 집계 저장소 신설.
2. 경로 매핑과 리다이렉트(§7). 기존 GitHub Pages URL은 12개월 유지 + canonical.
3. Supabase 프로젝트 `monomint`(서울 리전) + §10 스키마·RLS·함수.
4. Auth: 익명·이메일(Resend SMTP)·Google·Apple. `/account/` 화면.
5. Pass 페이지 `/pass/`: 3플랜, 비교표, FAQ, 환불·해지 정책, MoR 체크아웃.
6. Paddle 어댑터 + 웹훅(Pages Function) + `billing_events` 멱등 처리 + 자격 반영.
7. `mm-entitlement.js` + `mm-ads.js` 공용 스크립트. 전 앱에 `ADS_ENABLED` 분기.
8. Studio·Global·StudyQuest 자격 연동(§12-4).
9. 법적 페이지 갱신: 처리방침(수집 항목·위탁·국외 이전), 약관(구독·환불), 계정 삭제.
10. `qa_pass.py` 신설: 결제 샌드박스·웹훅 재생·자격 전파·계정 삭제 E2E.

**완료 정의**

- `monomint.app`에서 5개 표면이 같은 세션으로 열린다(로그인 1회).
- Pass 결제(샌드박스) 후 30초 안에 광고 슬롯이 사라지고 Studio가 열린다.
- 웹훅 중복 2회 → 자격 1회만 반영. 환불 → 기간 말 해지 → 만료.
- 계정 삭제 → 30일 유예 → 데이터 삭제, 결제 기록만 익명 보존.
- RLS: 남의 `recent_items` 조회 0건, `credit_ledger` 쓰기 거부.

### 6-3. Phase 3 — 모바일 슈퍼앱 패키징 · 12/24~1/8

**목표**: 스토어에 "웹뷰가 아닌 앱"으로 통과한다.

**범위**

1. `Monomint.App` — React 19 + Vite + Capacitor 9. `appId: app.monomint`, `appName: MonoMint`.
2. 로컬 번들 셸: 홈·도구·게임·학습·내 정보 5탭. 각 도구는 번들된 로컬 라우트(원격 URL 금지).
3. 네이티브: 푸시(FCM/APNs), 로컬 알림, 위젯, 공유 시트, 생체 잠금, 파일 저장, 딥링크, 햅틱.
4. 오프라인 팩 다운로드·검증·열기. 4.2.3(ii) 고지 화면.
5. 인증: `ASWebAuthenticationSession`/Custom Tabs → universal link 콜백.
6. 결제: iOS StoreKit 2, Android Play Billing. 서버 영수증 검증(Pages Function).
7. 스토어 자산: 아이콘(기존 SVG 래스터), 실기기 스크린샷, 설명, 개인정보처리방침 URL, 심사 노트.
8. Android 폐쇄 테스트 12명·14일(개인 계정) 또는 조직 계정.

**완료 정의**

- 비행기 모드에서 홈·최근·받은 팩이 열린다.
- 푸시 수신 → 딥링크로 해당 도구. 위젯 탭 → 앱 열림.
- 앱 안에서 계정 삭제·구독 복원·로그아웃이 모두 된다.
- iOS 심사 제출, Android 내부 테스트 빌드 배포.

### 6-4. 일정표 (D-day, KST)

| 날짜 | D | 소피(대형) | 햄찌(검증·PR) | 쪼꼬(카피·홍보) | 꼬망(마감) |
| --- | --- | --- | --- | --- | --- |
| 12/13 | D0 | 스키마 초안, `apps.json`, 허브 2.0 설계 | PGlite 검증 하네스, `qa_root` 확장 설계 | Pass 카피 초안 | 이 문서 배포, Carpe.diem 결정 목록 |
| 12/14 | D1 | manifest·SW·허브 2.0 | PWA QA(오프라인·LCP) | 설치 유도 문구 | PR 리뷰 |
| 12/15 | D2 | 즐겨찾기·최근·검색·배지 | 6뷰 회귀, 접근성 | 도구별 추천 문구 | QA PASS → 라이브 |
| 12/16 | D3 | 교차 추천·설치 시트 | `qa_root --live` | 블로그/스레드 1편 | 배포 |
| 12/17 | D4 | Phase 1 마감, 계측 | 퍼널 대시보드 | 첫 사용 후기 템플릿 | Phase 1 완료 보고 |
| 12/18 | D5 | 도메인·Cloudflare·집계 스크립트 | 리다이렉트 맵 검증 | — | 도메인 구매 확인 |
| 12/19 | D6 | 집계 배포·canonical | 링크 200 크롤 | — | Search Console 변경 |
| 12/20 | D7 | Supabase 스키마·RLS | RLS 시나리오 12 | — | 스키마 리뷰 |
| 12/21 | D8 | Auth UI·익명→계정 | 계정 삭제 E2E | — | — |
| 12/22 | D9 | 동기화·크레딧 | 원장 불변식 테스트 | — | — |
| 12/23 | D10 | Paddle 어댑터·샌드박스 | 웹훅 재생 | Pass 페이지 카피 | MoR 계정 상태 |
| 12/24 | D11 | Pass 페이지·게이팅 (소피1) / Capacitor 셸 뼈대 (소피2) | 결제 E2E | — | — |
| 12/25 | D12 | Studio·Global·StudyQuest 연동 (소피1) / 5탭·로컬 번들 (소피2) | 자격 전파 테스트 | — | — |
| 12/26 | D13 | Phase 2 마감 (소피1) / Android 조기 빌드 (소피2) | `qa_pass.py` PASS | 런칭 공지 | **Android 폐쇄 테스트 시작(12명)** |
| 12/27 | D14 | Capacitor 셸 | 빌드 파이프라인 | — | — |
| 12/28 | D15 | 5탭·로컬 번들 | 기기 매트릭스 | — | — |
| 12/29 | D16 | 푸시·로컬 알림 | 권한·조용시간 테스트 | — | — |
| 12/30 | D17 | 위젯·딥링크 | 위젯 갱신 테스트 | — | — |
| 12/31 | D18 | 오프라인 팩 | 저장·무결성 테스트 | — | — |
| 1/1 | D19 | IAP 샌드박스 | 영수증 검증 | — | — |
| 1/2 | D20 | 내부 테스트 빌드 | 실기기 QA | 스토어 카피 | — |
| 1/3 | D21 | 심사 대응 수정 | 스크린샷 캡처 | — | — |
| 1/4 | D22 | iOS 제출 | 제출 체크리스트 | — | 제출 확인 |
| 1/5 | D23 | 심사 피드백 대응 | — | — | — |
| 1/6 | D24 | 수정 빌드 | 재검증 | — | — |
| 1/7 | D25 | Android 프로덕션 신청 | — | — | 신청 확인 |
| 1/8 | D26 | **기능 동결**, 인계 문서 | 최종 QA | 런칭 홍보 | 0원 운영 전환 |

> Android 12명·14일: 12/26 시작 → 1/9에 14일 충족 → 1/9 신청, 1/10 전후 승인. 개인 계정 기준이며 조직 계정이면 이 대기가 없다(D14). 조기 빌드는 5탭 셸 + 홈·도구 2개만 있어도 시작할 수 있고, 테스트 기간에 기능을 계속 올린다(같은 트랙에 새 버전 배포 가능).

### 6-5. 1/8 이후 0원 운영 체크리스트

- [ ] Cloudflare Pages Free: 정적 요청 무제한, 빌드 500/월 — 집계 빌드는 **하루 1회 + 수동**만(PR마다 빌드 금지).
- [ ] Supabase Free: 프로젝트 2개(prod·dev), 7일 무활동 일시정지 방지 — 매일 1회 health RPC(GitHub Actions schedule).
- [ ] R2 Free 10GB: 오프라인 팩·큰 자산만. Pages 25MB/파일 제한 우회.
- [ ] Resend Free: 월 3,000통(일 100통) — 매직링크만. 초과 시 Google 로그인 우선.
- [ ] Apple $99/년·Play $25 1회 — 갱신일 캘린더 등록.
- [ ] GA4·Search Console·AdSense: 소유 확인·사이트맵 자동 제출.
- [ ] 의존성: Capacitor·Supabase·Vite만. 새 라이브러리는 꼬망 승인.
- [ ] 비용 알림: Cloudflare·Supabase·Resend 사용량 80% 알림.
- [ ] 월 1회 복구 훈련: Supabase 백업(무료는 없음) → `pg_dump`를 R2에 주 1회 저장(무료 한도 내).

> **무료 플랜의 진짜 위험은 요금이 아니라 일시정지와 백업 부재**다. Supabase Free는 자동 백업이 없으므로 주 1회 `pg_dump`를 R2에 두는 것을 운영 규칙으로 넣는다(§9-4).

---

## 7. 도메인 · URL · 라우팅 구조

### 7-1. 세 가지 안 비교

| 안 | 구조 | SSO | SEO | AdSense/ads.txt | 운영 | 판정 |
| --- | --- | --- | --- | --- | --- | --- |
| ① 현행 유지 | `monomint-lab.github.io/<Repo>/...` | 오리진 1개라 이미 공유됨 | 공용 호스트라 브랜드 도메인 평판을 쌓기 어렵다 | `ads.txt` 1개 | 저장소별 독립 | 도메인 없음·상업 호스팅 약관 위반 소지 |
| ② 서브도메인 | `services.monomint.app`, `arcade.monomint.app` … | 쿠키 `Domain=.monomint.app` 필요. 정적 오리진은 서버 쿠키 불가 → JS 쿠키/토큰 핸드오프 | 하위 도메인별로 분리 | 사이트별 추가·`ads.txt`는 루트 1개 | 저장소별 CNAME, 빌드 0 | 빠르지만 SSO가 취약 |
| **③ 단일 오리진 + 경로** | `monomint.app/services/...`, `/arcade/...` | **`localStorage` 하나로 자동 공유** | 한 도메인에 평판 집중 | 사이트 1개·`ads.txt` 1개 | 집계 빌드 1개 | **권장** |

### 7-2. 권장안 — `monomint.app` 아래 경로

| 경로 | 내용 | 원본 저장소 | Phase |
| --- | --- | --- | --- |
| `/` | 루트 허브(PWA) | `monomint-lab.github.io` | 1 |
| `/services/` | 도구함 포털 + `02-salary-2027`·`05-prompt-builder`·`06-exam-maker`·`10-severance-leave` | `Monomint.Services` | 1·2 |
| `/arcade/` | 게임 포털 + 4게임 + `04-quick-decision` | `Monomint.Web-Arcade` | 1·2 |
| `/tools/` | 고정비 누수 진단 | `Monomint.Tools` | 2 |
| `/reviewreply/` | 계약서 독소조항 | `Monomint.ReviewReply` | 2 |
| `/clipbrief/` | 회의 비용 타이머 | `Monomint.ClipBrief` | 2 |
| `/global/` | 글로벌 도구 3~6종 | `Monomint.Global` | 2 |
| `/studyquest/` | 학습(보호자 게이트) | `Monomint.StudyQuest` | 2·3 |
| `/studio/` | 유료 SaaS | `Monomint.Studio` | 2·3 |
| `/app/` | Phase 3 셸의 웹 폴백 | `Monomint.App` | 3 |
| `/account/` | 계정·구독·기기·삭제 | `Monomint.Web` | 2 |
| `/pass/` | Pass 소개·결제·관리 | `Monomint.Web` | 2 |
| `/legal/` | privacy·terms·refund·child | `Monomint.Web` | 2 |
| `/open/<slug>` | 딥링크 진입(앱/웹 공통) | `Monomint.Web` | 3 |

- **왜 경로인가**: 같은 오리진이면 Supabase JS가 세션을 `localStorage`에 두고 모든 경로가 자동으로 같은 세션을 본다. 서브도메인이면 쿠키 `Domain=.monomint.app`를 서버가 내려줘야 하는데, GitHub Pages·Cloudflare Pages 정적 자산만으로는 **HttpOnly 쿠키를 설정할 수 없다**. JS로 쿠키를 쓰면 XSS에 노출되고 SameSite·만료 관리가 취약하다. 경로 방식은 이 문제를 통째로 없앤다.
- **서비스워커도 하나**: 루트 `/sw.js`가 scope `/`를 잡아 허브·도구·오프라인 셸을 한 번에 캐시한다.
- **GA4·AdSense·동의 배너도 하나**: 스트림·사이트·`ads.txt`가 1개라 측정·승인·정산이 단순해진다.

### 7-3. 집계 빌드 — `Monomint.Web`

각 저장소는 지금처럼 독립 배포를 유지하고, `Monomint.Web`이 **읽어서 합쳐** Cloudflare Pages에 올린다. 새 프레임워크·서버 없이 Python 1개 + GitHub Actions.

```
Monomint.Web/
  tools/assemble.py       # 저장소 tarball → dist/ 복사 + 링크 재작성
  site/                   # 루트 허브·계정·패스·법적 페이지(직접 작성)
  dist/                   # 생성물(.gitignore)
  _redirects              # 옛 경로 → 새 경로
  _headers                # 캐시·보안 헤더
  wrangler.toml           # Pages 프로젝트
  .github/workflows/deploy.yml
```

`assemble.py` 규칙:

| 원본 | 대상 | 링크 재작성 |
| --- | --- | --- |
| `Monomint.Services/apps/*` | `/services/apps/*` | `/Monomint.Services/apps/` → `/services/apps/` |
| `Monomint.Web-Arcade/apps/*` | `/arcade/apps/*` | `/Monomint.Web-Arcade/apps/` → `/arcade/apps/` |
| `Monomint.Tools/*` | `/tools/*` | `/Monomint.Tools/` → `/tools/` |
| `Monomint.Global/apps/*` | `/global/apps/*` | 동일 |
| `Monomint.StudyQuest/dist/*` | `/studyquest/*` | `base: '/studyquest/'`로 빌드 |
| `Monomint.Studio/dist/*` | `/studio/*` | `base: '/studio/'`로 빌드 |

- 링크 재작성은 HTML·JS·JSON·XML의 **문자열 치환만**(정규식 1패스). 상대 경로를 우선 쓰고, 절대 경로는 매핑표에 있는 것만 바꾼다.
- `canonical`·`og:url`도 새 경로로 바꾼다. `sitemap.xml`은 저장소별 것을 합쳐 하나로 만든다.
- 빌드 실패 시 **직전 `dist/`를 유지**한다(부분 배포 금지).
- 빌드 트리거: `repository_dispatch`(각 저장소 main 푸시) + 매일 04:00 KST. PR 미리보기는 Pages preview.

### 7-4. 마이그레이션 — GitHub Pages는 301을 못 준다

GitHub Pages는 다른 도메인으로의 서버 301을 지원하지 않는다. 따라서:

1. **지금 일찍 옮긴다.** 색인이 적을수록 손실이 작다. 12/18~19에 옮기는 이유다.
2. 옛 URL은 **12개월 유지**하고, 각 페이지 `<head>`에 새 URL `canonical` + `<meta http-equiv="refresh" content="0; url=...">`를 넣는다. Google은 meta refresh를 리다이렉트 신호로 처리하지만 301보다 약하다.
3. 모든 내부 링크·`sitemap.xml`·`robots.txt`의 `Sitemap:`을 새 도메인으로 바꾼다. 옛 저장소의 `robots.txt`는 새 사이트맵을 가리킨다.
4. Search Console에 `monomint.app` 속성 추가 → 소유 확인 → **주소 변경 도구** 요청(301이 없어 "일부만 반영"될 수 있음을 감수).
5. 네이버 서치어드바이저·IndexNow에 새 사이트 등록, 옛 사이트는 수집 요청 중단.
6. AdSense에 `monomint.app` 사이트 추가·검토 요청. 승인 전에는 새 도메인에 광고 코드를 넣지 않는다(정책상 승인된 사이트에만).
7. 12개월 뒤 옛 페이지는 안내 1장으로 축소(콘텐츠 삭제 아님, 링크 유지).

> **정직한 한계**: 이 방식은 301이 아니므로 검색 순위가 2~6주 흔들릴 수 있다. 초기 트래픽이 적을 때 옮기는 것이 유일한 완화책이다.

### 7-5. 서브도메인만 쓸 경우의 차이 (대안 기록)

- 쿠키: `@supabase/ssr`의 `cookieOptions.domain = '.monomint.app'`로 공유 가능하지만, **서버 라우트(Pages Function)가 있어야** HttpOnly 쿠키를 내려줄 수 있다. 정적만으로는 불가.
- SEO: `services.`·`arcade.`는 별도 사이트로 취급되어 링크 평가가 분산된다. 브랜드 검색에는 유리하지만, "무료 계산기" 롱테일에는 불리.
- AdSense: 사이트 목록에 하위 도메인을 각각 추가할 수 있고 `ads.txt`는 루트 도메인 것으로 커버된다. 다만 승인 심사가 사이트별로 반복된다.
- 서비스워커: 하위 도메인별로 따로 등록. 오프라인 셸이 갈라진다.
- 결론: 서브도메인은 **Studio처럼 독립 브랜드·독립 배포가 필요한 것 하나**에만 허용한다. 기본은 경로.

### 7-6. DNS·TLS·비용

| 항목 | 사양 |
| --- | --- |
| 도메인 | `monomint.app` — 2026-12-13 RDAP 기준 **미등록**(등록 가능). `monomint.com`은 2023-11-06 등록된 타인 소유, `monomint.io`·`.dev`는 미등록 |
| 등록기관 | Cloudflare Registrar(원가) 권장. `.app`은 HSTS 프리로드 TLD라 **HTTPS 필수** — Cloudflare가 자동 인증서 |
| 비용 | `.app` 약 $14/년, `.io` 약 $30~60/년(**확인 필요** — 등록기관·시점별 변동) |
| DNS | Cloudflare 무료. `A/AAAA`는 Pages, `CNAME www` → apex |
| 이메일 인증 | SPF·DKIM·DMARC를 Cloudflare DNS에 설정(Resend 안내값) |
| 보안 헤더 | `_headers`: HSTS, `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`, CSP(AdSense·GA4·Supabase 허용) |

> 도메인 구매·연결은 **Carpe.diem 결정·결제**다. 이 문서는 사양만 정한다. 미등록 상태는 2026-12-13 조회 결과이며 예약이 아니다.

---

## 8. 광고와 `ADS_ENABLED`

### 8-1. 정책 사실 3개 (2026-12-13 확인)

1. **AdSense는 소프트웨어 앱에 넣을 수 없다.** AdSense 프로그램 정책(2026-08-04 개정): "Google ads, search boxes or search results may not be: **Integrated into a software application (does not apply to AdMob)** of any kind, including toolbars."
2. **웹뷰 안의 AdSense는 제한된 방식만 허용된다.** 같은 정책의 "Technical requirements for web content viewing frames for apps": ① **WebView API for Ads**(Android WebView/iOS WKWebView를 Google Mobile Ads SDK에 등록) ② Android는 Chrome Custom Tabs·**TWA**, iOS는 SFSafariViewController(iOS 9/10 한정). 그리고 "AdMob and Ad Manager in-app ads may be shown in an app **next to** a WebView as long as the Google Mobile Ads SDK is in use".
3. **앱 안 광고는 AdMob**이 정답이다. 앱에는 `app-ads.txt`가 필요하고, 개발자 웹사이트 루트에서 읽힌다.

### 8-2. 어디에 무엇을 붙이나

| 표면 | 광고 | 방식 | 비고 |
| --- | --- | --- | --- |
| 웹 허브·도구·게임 (`monomint.app`) | AdSense | 수동 슬롯 1~2개, 고정 높이 | 승인 후. Pass는 로드 안 함 |
| Studio·Pass·계정·결제 | **없음** | — | 유료 랜딩·체크아웃에 광고 금지(전환·신뢰) |
| StudyQuest 아동 화면 | **없음** | — | Families·아동 대상 |
| 앱 셸(Phase 3) | AdMob | 배너 1개(홈 하단) + 전면 없음 | Pass는 로드 안 함. WebView API for Ads 등록 |
| 앱 안 도구 웹뷰 | AdMob(웹뷰 옆) 또는 광고 없음 | WebView API for Ads | AdSense 태그를 웹뷰에 직접 넣지 않음 |

### 8-3. `ADS_ENABLED` 구현 규칙

```
우선순위: ① 페이지 빌드 플래그(사이트별) ② 사용자 tier ③ 동의 상태 ④ 슬롯 위치
```

```js
// assets/mm-ads.js (개념)
const siteAds = window.MM_FLAGS?.ads?.[SITE] === true;      // Studio·StudyQuest는 false
const tier = MM.tierCached();                                // 'free' | 'pro' | 'pass' (동기 캐시)
const consent = MM.consentGranted('ads');                    // EEA/UK는 CMP, KR은 선택 동의
if (siteAds && tier !== 'pass' && consent && !MM.isChildFacing()) {
  MM.mountAdSlot('hub-bottom');   // 고정 높이 예약 후 스크립트 로드
}
```

- **로드 순서**: 슬롯 컨테이너를 먼저 그리고(고정 높이, CLS 0), 자격 확인 후 AdSense 스크립트를 주입한다. Pass면 스크립트 자체를 요청하지 않는다.
- **숨김 금지**: 로드된 광고를 `display:none`으로 숨기지 않는다(정책 위반·무효 노출). 렌더 자체를 하지 않는다.
- **금지 위치**: 체크아웃·로그인·계정 삭제·법적 페이지·아동 화면·에러 페이지·콘텐츠 없는 페이지.
- **자동 광고 끔**: Auto ads는 CLS·레이아웃 침범 위험이 커서 수동 슬롯만 쓴다.
- **동의**: EEA/UK는 Google 인증 CMP, 한국은 PIPA에 맞춘 쿠키 배너(필수/광고 분리). 거부 시 광고 미로드.
- **측정**: `ad_impression`은 GA4로 보내지 않는다(AdSense 보고서로 충분, 중복·정책 risk).

### 8-4. `ads.txt` · `app-ads.txt`

```
# https://monomint.app/ads.txt
google.com, pub-4329093663684341, DIRECT, f08c47fec0942fa0
```

```
# https://monomint.app/app-ads.txt  (AdMob)
google.com, pub-4329093663684341, DIRECT, f08c47fec0942fa0
```

- `ads.txt`는 **도메인 루트**에서만 읽힌다. 경로 기반 통합이므로 루트 1개로 전 표면 커버.
- `app-ads.txt`는 스토어 개발자 웹사이트가 `monomint.app`일 때 루트에서 읽힌다. 스토어 등록 전에 반드시 배포.
- AdSense 승인 전에는 `ads.txt`만 두고 광고 코드는 넣지 않는다(현재 상태와 동일).

### 8-5. AdSense 승인 전후 운영

| 단계 | 할 일 |
| --- | --- |
| 승인 전 | 사이트 품질(가이드·법적 페이지·문의)·`ads.txt`·소유 확인. 광고 코드는 이미 있으나 `ADS_ENABLED=false` |
| 승인 직후 | 허브·도구에 수동 슬롯 1개씩, 2주간 RPM·CLS 측정. Pass CTA와 위치 경합 금지 |
| 안정화 | RPM 상위 3페이지만 슬롯 추가. 모바일 하단 고정 배너는 금지(전환·UX) |
| Pass 성장 | 무료 사용자 광고 유지, Pass 사용자 0. 광고 수익이 Pass 매출의 20%를 넘으면 슬롯 재검토 |

---

## 9. 아키텍처

### 9-1. 그림

```
[브라우저 / 앱 WebView]
   │  정적 자산 (Cloudflare Pages, 무제한)
   ▼
monomint.app
 ├─ /                허브 PWA (정적 + hub.js + sw.js)
 ├─ /services /arcade /tools /global /reviewreply /clipbrief
 ├─ /studyquest /studio
 ├─ /account /pass /legal
 └─ /api/*           Pages Functions (무료 100k req/일)
        ├─ /api/auth/*        (선택: 쿠키 세션·SSO 브리지)
        ├─ /api/billing/webhook   Paddle/Creem 서명 검증
        ├─ /api/iap/verify        Apple/Google 영수증 검증
        └─ /api/health            Supabase keepalive
   │
   ▼
Supabase (Free, 서울)
 ├─ Auth (익명·이메일·Google·Apple)
 ├─ Postgres (profiles·entitlements·credits·favorites·recents·devices)
 ├─ RLS (본인 행만)
 └─ Edge Functions (선택: 푸시 발송·SSO 코드 교환)
   │
   ├─ Resend (매직링크 SMTP, 무료)
   ├─ FCM / APNs (푸시)
   └─ Paddle/Creem (구독·세금)
```

### 9-2. 원칙 8개

1. **정적 우선**: 읽기·계산·게임은 브라우저에서 끝난다. 서버는 계정·자격·결제·동기화에만.
2. **단일 오리진**: 세션·광고·측정·서비스워커가 하나.
3. **단일 소스**: 앱 목록은 `apps.json`, 자격은 `user_entitlements`, 잔액은 `credit_balances` 뷰. 복제 금지.
4. **로컬 우선**: 네트워크가 없어도 도구가 동작하고, 동기화는 큐로 따라간다.
5. **멱등**: 크레딧·웹훅·동기화는 `idempotency_key`/`event_id`로 두 번 적용되지 않는다.
6. **최소 수집**: 이메일·닉네임·언어·테마·구독 상태만. 입력값(급여·계약서·아동 이름)은 서버에 보내지 않는다.
7. **자격은 서버가 진실**: 클라이언트의 `tier` 캐시는 표시용. 결제·해지는 웹훅과 DB가 확정.
8. **실패해도 열린다**: Supabase·결제가 죽어도 무료 도구·게임은 전부 동작한다.

### 9-3. 무료 한도와 비용 (2026-12-13 확인)

| 서비스 | 무료 한도 | 우리 사용량(1,000명 가정) | 비용 |
| --- | --- | --- | --- |
| Cloudflare Pages | 정적 요청·대역폭 무제한, 빌드 500/월, 파일 20,000, 25MiB/파일 | 빌드 30/월, 파일 ~2,000 | $0 |
| Cloudflare Pages Functions | Workers Free 100,000 req/일, CPU 10ms | 웹훅·검증 ~1,000/일 | $0 |
| Cloudflare R2 | 10GB 저장, Class A 100만, Class B 1,000만, egress 무료 | 팩 5GB | $0 |
| Supabase Free | DB 500MB, MAU 50,000, egress 5GB, Edge 50만 회, 프로젝트 2개, **7일 무활동 일시정지**, 자동 백업 없음 | DB < 100MB, MAU < 1,000 | $0 |
| Resend | 월 3,000통·일 100통(**확인 필요**) | 매직링크 ~300/월 | $0 |
| GitHub | public 저장소 Actions 무료 | 집계·백업 주 1회 | $0 |
| Paddle | 거래별 5%+$0.50 (**확인 필요**) | — | 변동 |
| Creem | 3.9%+$0.40, 정산 7달러/1% | — | 변동 |
| Apple Developer | $99/년 | — | $99/년 |
| Google Play | $25 1회 | — | $25 |
| 도메인 | `.app` ~$14/년 | — | ~$14/년 |

**첫해 고정비 약 $138, 이후 연 $113+도메인.** 사용자 1,000명까지 서버비 $0.

### 9-4. 0원 유지 체크리스트 (기술)

- [ ] Supabase 일시정지 방지: GitHub Actions 매일 09:00 KST `POST /rest/v1/rpc/ping`(anon, `select 1`). 실패 시 텔레그램 알림.
- [ ] DB 백업: 주 1회 `pg_dump` → R2(암호화). 30일 보관. 복구 절차 문서 1장.
- [ ] egress 5GB: 이미지·팩은 R2/Pages에서. Supabase Storage는 아바타 정도만.
- [ ] Edge Function 호출 50만/월: 푸시는 배치 1회/일, 웹훅은 Pages Function에서 처리.
- [ ] Pages Functions 100k/일: 정적 페이지는 Function을 거치지 않게 라우팅.
- [ ] Resend 일 100통: 매직링크만, Google 로그인 우선. 초과 시 "내일 다시" 안내.
- [ ] Cloudflare 빌드 500/월: PR마다 빌드하지 않고 `main`만. 미리보기는 수동.
- [ ] 의존성 잠금: `package-lock.json` 커밋, Dependabot은 보안 패치만.

### 9-5. 장애·일시정지 대응

| 상황 | 증상 | 대응 |
| --- | --- | --- |
| Supabase 일시정지 | 로그인·동기화 실패, 도구는 정상 | 배너 "동기화 잠시 중지", 로컬 큐 유지. 대시보드에서 복구(1년 내) |
| 결제 웹훅 지연 | 결제했는데 광고가 남음 | "결제 확인 중" 화면 + 30초 폴링. 24시간 지나면 수동 확인 |
| AdSense 스크립트 차단 | 빈 슬롯 | 슬롯 접기(높이 0) + 재시도 없음. CLS 0 유지 |
| Pages 배포 실패 | 이전 버전 유지 | `dist` 롤백 1클릭, 원인 1줄 보고 |
| 푸시 토큰 만료 | 알림 미수신 | 앱 열 때 토큰 갱신, `devices.last_seen_at` 90일 정리 |

---

## 10. 데이터 모델 — SQL 초안 (Supabase / PostgreSQL)

### 10-1. ERD

```mermaid
erDiagram
  AUTH_USERS ||--|| PROFILES : "1:1"
  AUTH_USERS ||--o{ USER_ENTITLEMENTS : "구독·자격"
  AUTH_USERS ||--o{ CREDIT_LEDGER : "append-only"
  AUTH_USERS ||--o{ FAVORITES : ""
  AUTH_USERS ||--o{ RECENT_ITEMS : ""
  AUTH_USERS ||--o{ DEVICES : ""
  AUTH_USERS ||--o{ CONSENTS : ""
  AUTH_USERS ||--o{ USAGE_COUNTERS : ""
  USER_ENTITLEMENTS }o--|| BILLING_EVENTS : "웹훅이 갱신"
```

### 10-2. 테이블 목록

| 테이블 | 목적 | 쓰기 주체 | 보존 |
| --- | --- | --- | --- |
| `profiles` | 닉네임·언어·테마·마케팅 동의 | 본인 | 계정 삭제 시 cascade |
| `user_entitlements` | Pass·Studio·Global Pro 자격 | 서버(웹훅·검증) | 만료 후 1년(회계) |
| `billing_events` | 웹훅 원본·멱등 | 서버만 | 2년 |
| `credit_ledger` | 크레딧 원장(append-only) | 함수만 | 2년 |
| `favorites` | 앱 즐겨찾기 | 본인 | cascade |
| `recent_items` | 최근 작업·이어하기 | 본인(한도 트리거) | 30일/200개 |
| `usage_counters` | 월별 사용량(공정사용) | 함수만 | 13개월 |
| `devices` | 푸시 토큰·기기 | 본인 | 90일 무활동 정리 |
| `consents` | 약관·개인정보·마케팅 동의 | 본인 | 영구(증빙) |
| `sso_codes` | StudyQuest·Studio 일회용 SSO 코드 | 서버만 | 10분 |
| `feature_flags` | 광고·가격·점검 스위치 | 서버만 | — |

### 10-3. DDL (초안 — `supabase/migrations/0001_superapp_core.sql`)

```sql
-- MonoMint SuperApp core schema (draft v1.0, 2026-12-13)
-- Supabase: auth.users / auth.uid()가 이미 존재한다고 가정한다.

create schema if not exists app;

create type public.mm_tier as enum ('free', 'pro', 'pass');
create type public.mm_entitlement_status as enum
  ('active', 'trialing', 'past_due', 'canceled', 'expired', 'paused');
create type public.mm_entitlement_source as enum
  ('paddle', 'creem', 'polar', 'apple', 'google', 'manual', 'grant');
create type public.mm_credit_reason as enum
  ('monthly_grant', 'purchase', 'spend_sync', 'spend_share',
   'spend_export', 'spend_pack', 'refund', 'adjust');

-- 공통 updated_at
create or replace function app.touch_updated_at()
returns trigger language plpgsql as $$
begin
  new.updated_at := now();
  return new;
end $$;

-- 1) 프로필
create table public.profiles (
  id            uuid primary key references auth.users(id) on delete cascade,
  handle        text unique check (handle is null or handle ~ '^[a-z0-9_]{3,20}$'),
  display_name  text check (char_length(display_name) <= 40),
  locale        text not null default 'ko' check (locale in ('ko', 'en')),
  theme         text not null default 'system' check (theme in ('system', 'dark', 'light')),
  marketing_opt_in boolean not null default false,
  created_at    timestamptz not null default now(),
  updated_at    timestamptz not null default now()
);
create trigger trg_profiles_touch before update on public.profiles
  for each row execute function app.touch_updated_at();

-- auth.users insert → profiles
create or replace function app.handle_new_user()
returns trigger language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles (id) values (new.id) on conflict (id) do nothing;
  return new;
end $$;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function app.handle_new_user();

-- 2) 자격(구독·번들)
create table public.user_entitlements (
  id                        uuid primary key default gen_random_uuid(),
  user_id                   uuid not null references auth.users(id) on delete cascade,
  product_key               text not null check (product_key in
                              ('pass', 'studio', 'global_pro', 'studyquest_plus')),
  tier                      public.mm_tier not null default 'free',
  status                    public.mm_entitlement_status not null,
  source                    public.mm_entitlement_source not null,
  provider_customer_id      text,
  provider_subscription_id  text,
  current_period_end        timestamptz,
  cancel_at_period_end      boolean not null default false,
  trial_end                 timestamptz,
  metadata                  jsonb not null default '{}'::jsonb,
  created_at                timestamptz not null default now(),
  updated_at                timestamptz not null default now(),
  unique (user_id, product_key)
);
create index idx_ent_sub on public.user_entitlements (source, provider_subscription_id);
create trigger trg_ent_touch before update on public.user_entitlements
  for each row execute function app.touch_updated_at();

-- 3) 결제 이벤트(웹훅 원본, 멱등)
create table public.billing_events (
  id           uuid primary key default gen_random_uuid(),
  provider     text not null,
  event_id     text not null,
  event_type   text not null,
  payload      jsonb not null,
  received_at  timestamptz not null default now(),
  processed_at timestamptz,
  unique (provider, event_id)
);
create index idx_billing_unprocessed on public.billing_events (received_at)
  where processed_at is null;

-- 4) 크레딧 원장(append-only)
create table public.credit_ledger (
  id              bigint generated always as identity primary key,
  user_id         uuid not null references auth.users(id) on delete cascade,
  delta           integer not null check (delta <> 0),
  reason          public.mm_credit_reason not null,
  ref             text,
  idempotency_key text not null,
  created_at      timestamptz not null default now(),
  unique (user_id, idempotency_key)
);
create index idx_credit_user_time on public.credit_ledger (user_id, created_at desc);

-- 5) 즐겨찾기
create table public.favorites (
  user_id    uuid not null references auth.users(id) on delete cascade,
  app_slug   text not null,
  position   integer not null default 0,
  created_at timestamptz not null default now(),
  primary key (user_id, app_slug)
);
create index idx_fav_user_pos on public.favorites (user_id, position);

-- 6) 최근 기록
create table public.recent_items (
  user_id    uuid not null references auth.users(id) on delete cascade,
  app_slug   text not null,
  item_key   text not null,
  item_kind  text not null default 'doc',
  payload    jsonb not null default '{}'::jsonb
             check (pg_column_size(payload) <= 8192),
  updated_at timestamptz not null default now(),
  primary key (user_id, app_slug, item_key)
);
create index idx_recent_user_time on public.recent_items (user_id, updated_at desc);

-- 7) 월별 사용량(공정사용)
create table public.usage_counters (
  user_id      uuid not null references auth.users(id) on delete cascade,
  app_slug     text not null,
  feature      text not null,
  period_start date not null,
  used         integer not null default 0 check (used >= 0),
  primary key (user_id, app_slug, feature, period_start)
);

-- 8) 기기·푸시
create table public.devices (
  id                    uuid primary key default gen_random_uuid(),
  user_id               uuid not null references auth.users(id) on delete cascade,
  platform              text not null check (platform in ('ios', 'android', 'web')),
  push_token            text,
  app_version           text,
  notifications_enabled boolean not null default false,
  topics                text[] not null default '{daily}',
  last_seen_at          timestamptz not null default now(),
  unique (user_id, platform, push_token)
);
create index idx_devices_user on public.devices (user_id);

-- 9) SSO 일회용 코드 (StudyQuest·Studio 브리지)
create table public.sso_codes (
  id         uuid primary key default gen_random_uuid(),
  code_hash  text not null unique,
  user_id    uuid not null references auth.users(id) on delete cascade,
  target     text not null check (target in ('studyquest', 'studio')),
  expires_at timestamptz not null,
  used_at    timestamptz,
  created_at timestamptz not null default now()
);
create index idx_sso_expiry on public.sso_codes (expires_at);

-- 10) 동의
create table public.consents (
  user_id    uuid not null references auth.users(id) on delete cascade,
  kind       text not null check (kind in ('terms', 'privacy', 'marketing', 'child_guardian')),
  version    text not null,
  granted    boolean not null,
  granted_at timestamptz not null default now(),
  primary key (user_id, kind, version)
);

-- 11) 기능 플래그
create table public.feature_flags (
  key        text primary key,
  value      jsonb not null,
  updated_at timestamptz not null default now()
);
insert into public.feature_flags (key, value) values
  ('ads.enabled', '{"hub":true,"services":true,"arcade":true,"global":true,
                    "tools":true,"reviewreply":true,"clipbrief":true,
                    "studio":false,"studyquest":false}'::jsonb),
  ('pass.price', '{"usd_month":12,"usd_year":99,"krw_month":14900,"krw_year":109000}'::jsonb),
  ('credits.monthly', '{"free":20,"pro":60,"pass":500}'::jsonb)
on conflict (key) do nothing;

-- updated_at 없는 테이블용 트리거는 생략(원장·이벤트는 불변)
```

### 10-4. 자격·잔액 조회 함수

```sql
-- 사용자의 유효 tier (pass > pro > free)
-- RLS가 본인 행만 보게 하므로 security definer가 필요 없다.
-- (내부 함수 consume_credit·grant_monthly는 definer라 전체 행을 본다.)
create or replace function app.tier_of(p_user uuid)
returns public.mm_tier
language sql stable set search_path = public as $$
  select coalesce(
    (select e.tier
       from public.user_entitlements e
      where e.user_id = p_user
        and e.status in ('active', 'trialing')
        and (e.current_period_end is null or e.current_period_end > now())
      order by case e.tier when 'pass' then 3 when 'pro' then 2 else 1 end desc
      limit 1),
    'free'::public.mm_tier);
$$;

create or replace function app.current_tier()
returns public.mm_tier
language sql stable set search_path = public as $$
  select app.tier_of(auth.uid());
$$;

create or replace function app.has_pass(p_user uuid default auth.uid())
returns boolean
language sql stable set search_path = public as $$
  select app.tier_of(p_user) = 'pass';
$$;

-- SSO 코드 1회 소비(원자적). 유효하지 않으면 null.
create or replace function app.consume_sso_code(p_hash text)
returns uuid
language sql security definer set search_path = public as $$
  update public.sso_codes
     set used_at = now()
   where code_hash = p_hash
     and used_at is null
     and expires_at > now()
  returning user_id;
$$;
```

### 10-5. 크레딧 소비·월 지급 (멱등·동시성)

```sql
-- 크레딧 소비. 반환: 남은 잔액, Pass면 -1(무제한)
create or replace function app.consume_credit(
  p_amount integer,
  p_reason public.mm_credit_reason,
  p_app text default 'hub',
  p_ref text default null,
  p_idem text default null
) returns integer
language plpgsql security definer set search_path = public as $$
declare
  v_user uuid := auth.uid();
  v_tier public.mm_tier;
  v_bal  integer;
  v_idem text := coalesce(p_idem, gen_random_uuid()::text);
begin
  if v_user is null then
    raise exception 'not_authenticated' using errcode = '28000';
  end if;
  if p_amount is null or p_amount <= 0 then
    raise exception 'invalid_amount' using errcode = '22023';
  end if;

  -- 같은 사용자의 동시 소비를 직렬화
  perform 1 from public.profiles where id = v_user for update;
  v_tier := app.tier_of(v_user);

  if v_tier = 'pass' then
    insert into public.usage_counters (user_id, app_slug, feature, period_start, used)
    values (v_user, p_app, p_reason::text,
            date_trunc('month', now())::date, p_amount)
    on conflict (user_id, app_slug, feature, period_start)
    do update set used = public.usage_counters.used + excluded.used;
    return -1;
  end if;

  select coalesce(sum(delta), 0) into v_bal
    from public.credit_ledger where user_id = v_user;

  if v_bal < p_amount then
    raise exception 'insufficient_credits' using errcode = 'P0001';
  end if;

  insert into public.credit_ledger (user_id, delta, reason, ref, idempotency_key)
  values (v_user, -p_amount, p_reason, p_ref, v_idem)
  on conflict (user_id, idempotency_key) do nothing;

  select coalesce(sum(delta), 0) into v_bal
    from public.credit_ledger where user_id = v_user;
  return v_bal;
end $$;
```

```sql
-- 월 지급(매월 1일 00:05 KST). 무료 20, pro 60. Pass는 원장 대신 usage만.
create or replace function app.grant_monthly_credits()
returns void
language plpgsql security definer set search_path = public as $$
declare
  v_period date := date_trunc('month', now())::date;
  v_key    text := 'monthly:' || to_char(v_period, 'YYYY-MM');
begin
  insert into public.credit_ledger (user_id, delta, reason, ref, idempotency_key)
  select p.id,
         case app.tier_of(p.id) when 'pro' then 60 else 20 end,
         'monthly_grant',
         to_char(v_period, 'YYYY-MM'),
         v_key
    from public.profiles p
   where app.tier_of(p.id) in ('free', 'pro')
  on conflict (user_id, idempotency_key) do nothing;
end $$;
```

### 10-6. 최근 기록 한도 트리거

```sql
create or replace function app.trim_recents()
returns trigger language plpgsql security definer set search_path = public as $$
declare
  v_limit integer;
begin
  v_limit := case app.tier_of(new.user_id) when 'pass' then 200 else 20 end;
  delete from public.recent_items
   where user_id = new.user_id
     and (app_slug, item_key) not in (
       select app_slug, item_key
         from public.recent_items
        where user_id = new.user_id
        order by updated_at desc
        limit v_limit
     );
  return new;
end $$;
create trigger trg_recent_trim after insert or update on public.recent_items
  for each row execute function app.trim_recents();
```

### 10-7. RLS 정책

```sql
alter table public.profiles            enable row level security;
alter table public.user_entitlements   enable row level security;
alter table public.billing_events      enable row level security;
alter table public.credit_ledger       enable row level security;
alter table public.favorites           enable row level security;
alter table public.recent_items        enable row level security;
alter table public.usage_counters      enable row level security;
alter table public.devices             enable row level security;
alter table public.consents            enable row level security;
alter table public.sso_codes           enable row level security;
alter table public.feature_flags       enable row level security;

-- 본인 행만
create policy p_profiles_own on public.profiles
  for all using (auth.uid() = id) with check (auth.uid() = id);

create policy p_ent_own_read on public.user_entitlements
  for select using (auth.uid() = user_id);

create policy p_credit_own_read on public.credit_ledger
  for select using (auth.uid() = user_id);

create policy p_fav_own on public.favorites
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

create policy p_recent_own on public.recent_items
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

create policy p_usage_own_read on public.usage_counters
  for select using (auth.uid() = user_id);

create policy p_devices_own on public.devices
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

create policy p_consents_own on public.consents
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

create policy p_flags_read on public.feature_flags
  for select using (true);

-- user_entitlements·billing_events·usage_counters·sso_codes·feature_flags의 쓰기 정책은
-- 만들지 않는다 → anon/authenticated는 쓸 수 없고 service_role만 가능.
-- credit_ledger도 쓰기 정책 없음 → app.consume_credit(security definer)만 기록.
```

### 10-8. 뷰

```sql
create view public.credit_balances
with (security_invoker = true) as
  select user_id, coalesce(sum(delta), 0)::integer as balance
    from public.credit_ledger
   group by user_id;

-- 앱이 한 번에 읽는 자격 요약
create view public.my_entitlement
with (security_invoker = true) as
  select auth.uid() as user_id,
         app.tier_of(auth.uid()) as tier,
         app.has_pass() as is_pass,
         coalesce((select balance from public.credit_balances
                    where user_id = auth.uid()), 0) as credits;
```

### 10-9. 검증 시나리오 (2026-12-13 실행 결과)

| # | 시나리오 | 기대 |
| --- | --- | --- |
| 1 | `auth.users` insert | `profiles` 1행 자동 생성 |
| 2 | 같은 `(provider,event_id)` 웹훅 2회 | `billing_events` 1행, 자격 1회 반영 |
| 3 | Pass 활성 + `current_period_end` 미래 | `tier_of = 'pass'` |
| 4 | Pass `past_due` | `tier_of = 'free'`(또는 유예 §13-5) |
| 5 | 무료 잔액 20, 3 소비 | 잔액 17, 원장 2행 |
| 6 | 같은 `idempotency_key` 2회 소비 | 잔액 1회만 차감 |
| 7 | 잔액 1, 2 소비 | `insufficient_credits` |
| 8 | Pass 소비 | 원장 0행, `usage_counters.used` 증가, 반환 -1 |
| 9 | 최근 21번째 insert | 무료는 20행 유지(가장 오래된 것 삭제) |
| 10 | 남의 `recent_items` select | 0행 |
| 11 | `credit_ledger` 직접 insert | 권한 거부 |
| 12 | 계정 삭제(cascade) | 프로필·즐겨찾기·최근·기기 0행, `billing_events` 유지 |
| 13 | `my_entitlement` 뷰 | `tier='pass'`, `is_pass=true`, `credits` 일치 |
| 14 | SSO 코드 2회 교환 | 1회차 user_id, 2회차 null(재사용 불가) |

**실행 기록 (2026-12-13)**: `auth.users`·`auth.uid()`를 흉내 낸 PGlite 0.6.3(PostgreSQL WASM)에서 위 DDL 전체를 적용하고 14개 시나리오를 실행해 **14/14 PASS**를 확인했다(프로필 자동 생성, 웹훅 멱등, pass/past_due 판정, 크레딧 20→17, 멱등 소비, 잔액 부족 예외, Pass 무제한(-1·원장 0), 최근 20개 트림, RLS 타인 행 0, 원장 직접 insert 거부, 계정 삭제 cascade, `my_entitlement` 뷰, SSO 코드 1회 교환).

> 로컬 검증은 문법·제약·RLS 동작까지다. Supabase 실제 환경의 `auth.users` 트리거 권한, `pg_cron` 스케줄, Edge Function 런타임은 스테이징에서 1회 더 확인한다(햄찌 담당, `tools/qa_sql.py`로 이관).

### 10-10. 운영 규칙

- **append-only**: `credit_ledger`·`billing_events`는 UPDATE/DELETE 금지. 정정은 반대 부호 행.
- **시간**: 모두 `timestamptz`(UTC 저장), 날짜 경계는 `Asia/Seoul`. 월 지급은 KST 1일 00:05.
- **멱등 키 규칙**: `monthly:{YYYY-MM}`, `webhook:{provider}:{event_id}`, `sync:{device}:{uuid}`, `iap:{transaction_id}`.
- **PII 금지**: `recent_items.payload`에 주민번호·계좌·계약서 원문·아동 실명 금지. 서버는 암호화하지 않고 **받지 않는다**.
- **보존**: 원장·결제 2년(세무), 최근 30일, 기기 90일, 동의 영구.

---

## 11. API 계약

| 목적 | 경로/함수 | 입력 | 출력 | 인증 |
| --- | --- | --- | --- | --- |
| 내 자격 | `GET /rest/v1/my_entitlement` | — | `{tier,is_pass,credits}` | JWT |
| 즐겨찾기 목록 | `GET /rest/v1/favorites?select=app_slug,position` | — | 배열 | JWT |
| 즐겨찾기 추가 | `POST /rest/v1/favorites` | `{app_slug,position}` | 201 | JWT |
| 최근 저장 | `POST /rest/v1/recent_items` (upsert) | `{app_slug,item_key,item_kind,payload}` | 201 | JWT |
| 최근 목록 | `GET /rest/v1/recent_items?order=updated_at.desc&limit=20` | — | 배열 | JWT |
| 크레딧 소비 | `POST /rest/v1/rpc/consume_credit` | `{p_amount,p_reason,p_app,p_ref,p_idem}` | `int` | JWT |
| 기기 등록 | `POST /rest/v1/devices` (upsert) | `{platform,push_token,app_version,topics}` | 201 | JWT |
| 동의 | `POST /rest/v1/consents` | `{kind,version,granted}` | 201 | JWT |
| 웹훅 | `POST /api/billing/webhook` | Paddle/Creem 서명 | 200 | 서명 |
| IAP 검증 | `POST /api/iap/verify` | `{platform,receipt,product_id}` | `{tier,period_end}` | JWT+영수증 |
| 헬스 | `GET /api/health` | — | `{ok,ts}` | 없음 |
| SSO 코드 발급 | `POST /api/sso/issue` | `{target:'studyquest'}` | `{code,expires}` | JWT |
| SSO 코드 교환 | `POST /api/sso/exchange` | `{code}` | 세션 토큰 | 코드 |

- 모든 쓰기는 `Prefer: resolution=merge-duplicates`로 upsert. 충돌은 `updated_at` 최신 우선.
- 에러 코드: `not_authenticated`(401), `insufficient_credits`(402), `rate_limited`(429), `invalid_receipt`(422).
- API 버전: `/rest/v1`은 Supabase 자동, `/api/*`는 `?v=1` 없이 경로로만. breaking change는 `/api/v2`.

---

## 12. SSO 상세

### 12-1. 왜 단일 오리진이 SSO의 전부인가

Supabase JS는 기본적으로 세션을 `localStorage`에 저장한다. `localStorage`는 **오리진(스킴+호스트+포트) 단위**다.

- `monomint.app/services/...`와 `monomint.app/arcade/...`는 **같은 오리진** → 세션 자동 공유. 추가 코드 0.
- `services.monomint.app`와 `arcade.monomint.app`는 **다른 오리진** → 각자 로그인하거나, 쿠키 `Domain=.monomint.app`를 서버가 내려줘야 한다. 정적 호스팅에서는 HttpOnly 쿠키를 못 내린다.

그래서 D3(단일 오리진)이 SSO 설계의 절반이다. 나머지 절반은 **익명 → 계정 연결**이다.

### 12-2. 익명 → 계정 연결 흐름

```
1. 첫 방문: supabase.auth.signInAnonymously()
   - profiles 1행, JWT에 is_anonymous=true
2. 즐겨찾기 3개 또는 최근 5개 도달 → "기기 간 동기화" 카드
3. 이메일 입력 → signInWithOtp({ email }) (Resend SMTP)
4. 메일 링크 클릭 → /auth/callback?code=... → exchangeCodeForSession
5. updateUser({ email }) 또는 linkIdentity({ provider })
   - 익명 user_id 유지 → 즐겨찾기·최근 그대로
6. JWT 재발급(is_anonymous=false) → 전 앱 즉시 반영
```

- 익명 세션은 30일 미사용 시 정리. 정리 전 이메일 1회 안내(동의한 경우만).
- 익명 사용자도 계정 삭제 가능(5.1.1(v)는 자동 생성 계정도 포함).
- 같은 이메일로 이미 계정이 있으면 **익명 데이터 병합** 제안(중복 생성 금지).

### 12-3. Google·Apple 로그인

| 항목 | 사양 |
| --- | --- |
| Google | Supabase Google provider, scope `openid email profile`만. Drive 접근 금지 |
| Apple | Supabase Apple provider. Apple Developer 계정 필요($99/년). 4.8 충족 |
| 표시 순서 | Apple · Google · 이메일 (한국은 이메일 우선) |
| 계정 연결 | `linkIdentity`. 이미 다른 provider로 가입한 이메일이면 안내 후 연결 |
| 로그아웃 | `signOut({scope:'global'})` + 로컬 캐시 삭제 |
| 삭제 | `/account/delete` → 30일 유예 → cascade. Apple 토큰 revoke(REST API) |

### 12-4. StudyQuest 브리지 (별도 Supabase 프로젝트)

StudyQuest는 자체 Supabase 프로젝트·스키마(`students`·`guardians`·원장)를 이미 갖고 있다. 이를 한 프로젝트로 합치면 마이그레이션 위험이 크므로, **일회용 코드 교환**으로 세션만 넘긴다.

```
1. monomint.app/studyquest → 미로그인 시 /account로
2. 로그인 상태에서 "학습 열기" → POST /api/sso/issue
   - sso_codes(code_hash, user_id, target, expires_at=now()+60s, used_at)
   - 반환: { code } (원문은 응답에만, DB에는 sha256)
3. https://studyquest.../auth?code=...&target=studyquest
4. StudyQuest Function: POST /api/sso/exchange {code}
   - `app.consume_sso_code(sha256(code))` → 1회 사용 처리(원자적 UPDATE)
   - 같은 이메일의 StudyQuest 계정 조회/생성
   - StudyQuest 프로젝트의 매직링크/세션 발급
5. 보호자 미등록이면 기존 ensure_guardian 흐름으로
```

- 코드 TTL 60초, 1회 사용, IP·UA 바인딩은 하지 않는다(모바일 전환 대비).
- 자녀 데이터는 **monomint 프로젝트로 복제하지 않는다**. Pass 자격만 `studyquest_plus`로 내려보낸다.
- StudyQuest 화면에 광고·GA4 맞춤 측정 금지(아동).

### 12-5. 앱 딥링크·콜백

| 목적 | URL | 처리 |
| --- | --- | --- |
| 앱 열기 | `https://monomint.app/open/<slug>` | Universal Link / App Link → 앱 라우트 |
| 로그인 콜백 | `https://monomint.app/auth/callback` | 앱이 열려 있으면 앱, 아니면 웹 |
| 결제 복귀 | `https://monomint.app/pass/return?session=...` | 앱이면 딥링크로 복귀 |
| 초대·공유 | `https://monomint.app/open/<slug>?ref=<short>` | 추천 코드는 8자, 개인정보 없음 |

### 12-6. 세션 수명·보안

- Access token 1시간, refresh token 30일(기기 기억). 민감 작업(삭제·결제)은 재인증.
- `mm.tier` 로컬 캐시는 5분. 웹훅 반영 후 `supabase.auth.refreshSession()`으로 JWT 갱신.
- 앱은 생체 잠금(선택) + 기기 키체인 저장. 웹은 `localStorage`(XSS 방지는 CSP).
- CSP: `script-src 'self' https://pagead2.googlesyndication.com https://www.googletagmanager.com https://*.supabase.co; connect-src 'self' https://*.supabase.co https://*.paddle.com`.

---

## 13. 결제 상세

### 13-1. MoR 비교 (2026-12-13 확인)

| 서비스 | 한국 판매자 | 개인 가입 | 수수료 | 정산 | 비고 |
| --- | --- | --- | --- | --- | --- |
| **Paddle** | 가능(미지원국 목록 없음) | Individual·sole trader 가능 | 5%+$0.50 | 월 1일 확정, 15일까지, 최소 $100 | 지급 통화에 KRW 없음. SWIFT 수수료 |
| **Creem** | 가능(South Korea 표기) | individual 온보딩 명시 | 3.9%+$0.40 | 1일·15일, 최소 $50, 7~12일 보류 | 개인은 개인 명의 계좌만. USDC 가능 |
| Polar | 가능 | individual 가능 | 5%+$0.50(+미국 외 1.5%) | Stripe Connect | 대안 |
| Stripe | **불가**(한국 사업자) | — | — | — | Studio PRD와 동일 |
| Lemon Squeezy | 신규 가입 종료(2026-11-16), 2027-03-31 결제 종료 | — | — | — | 사용 금지 |

**권장**: Paddle 1순위(Studio와 동일 어댑터), **Creem 2순위**(Paddle 심사 지연·거절 시). 두 곳 모두 MoR이라 해외 부가세를 대신 처리한다. 가입·KYC는 Carpe.diem 몫.

### 13-2. 가입 준비물 (Carpe.diem 체크리스트)

- [ ] 신분증(여권 또는 주민등록증) — KYC
- [ ] 정산 계좌(개인 명의, 해외 송금 수취 가능)
- [ ] 사업자 여부 결정 — 개인으로 시작하면 개인 계좌·개인 이름 일치 필요
- [ ] 주소·전화·세금 ID(개인은 없을 수 있음)
- [ ] 제품 설명·가격·환불 정책 URL(`monomint.app/legal/refund`)
- [ ] 도메인 소유 확인(이메일·DNS)

### 13-3. 웹훅 상태표

| 이벤트 | 자격 반영 | 비고 |
| --- | --- | --- |
| `subscription.created` | `active`, `current_period_end` 설정 | 최초 결제 |
| `subscription.updated` (renewal) | `current_period_end` 연장 | |
| `subscription.past_due` | `past_due` (유예 7일) | §13-5 |
| `subscription.canceled` | `cancel_at_period_end=true` | 기간 말 만료 |
| `subscription.expired` | `expired` | 즉시 free |
| `transaction.refunded` | `expired` + 원장 `refund` | 환불 정책 |
| `transaction.completed` (1회권) | 해당 product만 | 크레딧 팩 없음 |

- 서명 검증 → `billing_events` insert(중복이면 200) → 처리 → `processed_at`.
- 처리 실패는 3회 재시도(1분·5분·30분). 3회 실패 시 텔레그램 알림 + 수동 큐.
- 웹훅은 **자격의 유일한 진실**이다. 클라이언트의 "결제 완료" 콜백만 믿지 않는다.

### 13-4. 앱 내 결제 — Apple/Google 매트릭스

| 표면 | 디지털 구독(Pass) | 근거·수수료 |
| --- | --- | --- |
| iOS (미국 외) | **IAP 필수**. 30%(Small Business 15%, 구독 1년 후 15%) | 3.1.1: 미국 외 스토어프런트는 외부 결제 링크 금지 |
| iOS (미국) | 외부 링크 허용, 현재 수수료 0(법정 미확정) | 3.1.1(a). Apple 제안 15/10/5%, Supreme Court 계류. **5~15% 대비** |
| Android (한국·그 외) | Play Billing. 15%(첫 $1M)·30% | Payments policy. 한국은 대체 결제 프로그램 별도 |
| Android (미국) | Play Billing 또는 대체 결제/외부 링크 프로그램. 10~25% + 보고 | 2025-10-29 법원 명령. 외부 링크 프로그램은 2026-10-01부터 보고, 2027-02-01 마감 |
| 웹 | Paddle/Creem | MoR. 앱에서 "웹에서 결제" 유도는 iOS 미국 외 금지 |

- **앱 안에서 "웹에서 더 싸게" 문구 금지**(iOS). 미국 스토어프런트에서만 허용.
- 구독 관리·복원 버튼을 앱 설정에 둔다(3.1.2).
- 가격은 스토어별로 다를 수 있다(수수료 반영). 웹 $12, iOS $14.99, Android $13.99 같은 차등은 **Carpe.diem 결정**.
- 가족 공유·프로모 코드는 v1 금지.

### 13-5. 환불·해지·유예

| 상황 | 처리 |
| --- | --- |
| 사용자 해지 | 기간 말까지 유지, 자동 갱신 중지. 앱·웹 모두 동일 |
| 결제 실패 | 7일 유예(`past_due`), 3일·6일 알림. 7일 후 free |
| 환불 요청(7일 내, 미사용) | MoR 정책 따름. 사용량 많으면 부분 환불 |
| 환불(디지털 팩) | 다운로드 전 100%, 후 불가(약관 고지) |
| 분쟁(chargeback) | 자격 즉시 정지, 증빙 제출. 악용 시 계정 정지 |
| 앱스토어 환불 | Apple/Google 정책. 우리가 임의 처리 불가 |

### 13-6. 세금·법인

- MoR가 부가세(VAT/GST)·미국 sales tax를 판매자 대신 처리. 우리는 MoR의 역인보이스로 비용 처리.
- 한국 사업자로 전환하면 부가세 신고 주체가 바뀐다. **개인 → 사업자 전환 시점은 Carpe.diem 결정**.
- Apple/Google 정산은 별도 세금계산서가 아니라 플랫폼 보고서. 국내 세무 처리는 세무사 확인 필요.

---

## 14. 앱 패키징 상세 (Phase 3)

### 14-1. 셸 구조

```
Monomint.App/
  src/
    App.tsx                 # 5탭 라우터
    shell/                  # 홈·도구·게임·학습·내 정보
    modules/                # 각 도구 화면(로컬 번들)
    lib/supabase.ts         # 세션·딥링크
    lib/entitlement.ts      # tier 캐시
    lib/offline.ts          # 팩 다운로드·검증
    lib/native.ts           # 푸시·위젯·공유·생체
  ios/                      # Capacitor 9 (SPM)
  android/
  capacitor.config.ts
```

```ts
// capacitor.config.ts
export default {
  appId: 'app.monomint',
  appName: 'MonoMint',
  webDir: 'dist',
  server: { androidScheme: 'https' },   // server.url 없음 (D11)
  plugins: {
    PushNotifications: { presentationOptions: ['badge', 'sound', 'alert'] },
    SplashScreen: { launchAutoHide: true, backgroundColor: '#060809' },
    SystemBars: { style: 'DARK' }
  }
};
```

### 14-2. 플러그인 (공식 우선)

| 기능 | 플러그인 | 비고 |
| --- | --- | --- |
| 푸시 | `@capacitor/push-notifications` | FCM/APNs |
| 로컬 알림 | `@capacitor/local-notifications` | 결제일·시험·학습 |
| 저장 | `@capacitor/preferences` | 토큰·설정 |
| 파일 | `@capacitor/filesystem` | 팩 저장 |
| 공유 | `@capacitor/share` | 결과 공유 |
| 브라우저 | `@capacitor/browser` | 로그인·결제 |
| 앱·딥링크 | `@capacitor/app` | `appUrlOpen` |
| 햅틱 | `@capacitor/haptics` | 게임·버튼 |
| 상태바 | `@capacitor/status-bar` / SystemBars | 다크 |
| 위젯 | **커스텀 네이티브** | Android AppWidget / iOS WidgetKit |
| 생체 | 커스텀 또는 `capacitor-native-biometric` | 선택 |

- 위젯은 공식 플러그인이 없다. Android는 `AppWidgetProvider` + `RemoteViews`, iOS는 WidgetKit extension + App Group. 네이티브 코드는 햄찌(맥미니 Xcode) 또는 소피가 담당.
- 새 플러그인은 Capacitor 9 호환 확인 후 추가. 유지보수 중단 플러그인 금지.

### 14-3. 로컬 번들 원칙

- 셸·도구 화면·핵심 자산은 **앱 바이너리에 포함**. `server.url`·원격 HTML 로딩 금지.
- 콘텐츠(가이드·문제·팩)만 API/JSON으로 갱신. 코드는 스토어 심사를 거친다.
- 원격 코드 로딩은 Apple 4.7(HTML5/JS 미니앱)로 허용될 수 있지만, 4.7.1(3.1 준수)·4.7.4(목록)까지 맞춰야 하므로 **v1은 번들**이 안전하다.
- 번들 크기 목표: 셸 + 핵심 3도구 ≤ 8MB, 전체 ≤ 30MB.

### 14-4. 푸시 설계

| 토픽 | 예시 | 기본 | 빈도 |
| --- | --- | --- | --- |
| `daily` | "오늘의 챌린지가 열렸어요" | 켜짐 | 1/일 |
| `billing` | "넷플릭스 결제일 D-1" | 꺼짐 | 이벤트 |
| `study` | "보호자가 보상를 승인했어요" | 꺼짐 | 이벤트 |
| `pass` | "Pass 갱신 3일 전" | 켜짐 | 월 1회 |
| `product` | "새 도구가 나왔어요" | 꺼짐 | 주 1회 이하 |

- 조용시간 21:00~08:00 KST. 긴급(보안·결제 실패)만 예외.
- 아동·보호자 미승인 계정은 `study` 외 금지.
- 푸시 클릭 → 딥링크 `https://monomint.app/open/<slug>?src=push`.
- 발송은 Edge Function 1개(배치) + FCM/APNs. 실패 토큰은 `devices`에서 비활성.

### 14-5. 위젯 설계

| 항목 | Android | iOS |
| --- | --- | --- |
| 크기 | 4×2(기본), 2×2 | small, medium |
| 표시 | 스트릭·크레딧·오늘의 도구 | 동일 |
| 갱신 | 30분~1시간, 앱 열 때 | timeline 1시간, 앱 열 때 reload |
| 탭 | `monomint://open/<slug>` | `widgetURL` |
| 데이터 | SharedPreferences(JSON) | App Group UserDefaults |
| Pass 표시 | 크레딧 "∞" + 작은 배지 | 동일 |

- 위젯은 서버를 직접 호출하지 않는다(배터리·프라이버시). 앱이 마지막으로 받은 값을 공유 저장소에 쓴다.
- 위젯에 광고 금지.

### 14-6. 오프라인 팩 (앱)

```
[팩 목록 API] → GET /packs/index.json
  { slug, version, bytes, sha256, url, minAppVersion, tier }
[다운로드] @capacitor/filesystem downloadFile → Documents/mm-packs/<slug>.zip
[검증] JS에서 sha256 계산(Web Crypto) → 불일치 시 삭제·재시도 1회
[열기] 팩 안 index.html을 로컬 서버 없이 로드하는 대신,
       팩은 "데이터(JSON/이미지)"로만 두고 화면은 번들 코드가 그린다.
```

> **중요**: 앱 안에서 임의 HTML을 로컬 파일로 여는 구조는 보안·심사 리스크가 크다. 팩은 **데이터 팩**으로 제한하고, 화면은 번들된 코드가 렌더한다. 웹의 오프라인 팩은 서비스워커 캐시로 HTML까지 허용하되, 앱과 형식을 분리한다.

### 14-7. 빌드·서명·CI

| 항목 | 사양 |
| --- | --- |
| iOS 빌드 | 맥미니 Xcode(로컬). GitHub Actions macOS 러너는 분 소모 → 릴리스만 |
| Android 빌드 | GitHub Actions ubuntu + JDK 21, `assembleRelease` |
| 서명 키 | GitHub Secrets / 로컬 키체인. 저장소 커밋 금지 |
| 버전 | `versionName` = `1.0.<build>`, `versionCode` 증가. iOS `CFBundleShortVersionString` |
| 테스트 | `npm run build`, `npx cap sync`, 실기기 스모크 12항목 |
| 배포 | Android 내부 → 폐쇄 → 프로덕션. iOS TestFlight → 심사 |

### 14-8. 스토어 자산·심사 노트

- **아이콘**: 기존 `favicon.svg`/`icon-512.png`를 1024×1024로 래스터화(새 이미지 생성 아님).
- **스크린샷**: 실기기 캡처 6장(홈·도구·게임·위젯·오프라인·Pass). 합성 목업 금지.
- **설명**: "12개 무료 도구 + 게임 + 학습 + 유료 Studio를 한 계정으로. 오프라인, 푸시, 위젯."
- **심사 노트**:
  - 데모 계정(이메일·비밀번호 또는 OTP 우회 코드) 제공
  - 네이티브 기능 3개(푸시·위젯·오프라인) 설명과 재현 경로
  - 미니앱 목록(4.7.4)과 universal link 전체
  - 계정 삭제 경로: 내 정보 → 계정 → 삭제
  - 구독 복원 경로: 내 정보 → Pass → 구매 복원
  - 광고: AdMob만 사용, 아동 화면 없음
- **개인정보**: `PrivacyInfo.xcprivacy`(수집·필수 이유 API), Play Data safety, 계정 삭제 URL.

---

## 15. 스토어 심사 대응 매트릭스

### 15-1. Apple App Store

| 지침 | 심사관이 보는 것 | 우리 구현 | 증빙 |
| --- | --- | --- | --- |
| 4.2 Minimum Functionality | 웹사이트를 다시 포장했는가 | 로컬 번들 + 푸시·위젯·오프라인·생체 잠금 + 통합 계정 | 심사 노트의 네이티브 기능 3개 재현 경로 |
| 4.2.2 Collection of links | 링크 모음·마케팅 앱인가 | 링크가 아니라 앱 안 화면. 카탈로그는 4.7 목록으로 | 홈·도구·게임 화면 캡처 |
| 4.2.3(ii) Download disclosure | 최초 다운로드 크기 고지 | 팩 다운로드 시트에 용량·소요·Wi-Fi 권장 | 시트 캡처 |
| 4.7 Mini apps | 미니앱 목록·메타데이터·universal link | `/open/<slug>` 전체 목록, 각 앱 메타데이터 | 심사 노트의 목록 표 |
| 4.7.1 Digital goods | 미니앱 디지털 재화가 3.1을 따르는가 | Pass는 IAP, 웹 결제 유도 없음(미국 외) | 결제 화면 캡처 |
| 3.1.1 In-App Purchase | 디지털 구독에 IAP를 쓰는가 | StoreKit 2. 미국 외 외부 링크 없음 | 영수증 검증 로그 |
| 3.1.2 Subscriptions | 자동 갱신·가격·해지 고지 | 결제 화면에 기간·가격·해지 안내, 설정에 관리 링크 | 화면 캡처 |
| 4.8 Login Services | Google 로그인 시 동등 대안 | Sign in with Apple 제공 | 로그인 화면 |
| 5.1.1(i) Privacy policy | 앱 내·메타데이터 정책 링크 | `/legal/privacy` 앱 내 링크 | 설정 화면 |
| 5.1.1(v) Account deletion | 앱 안 계정 삭제 | 내 정보 → 계정 → 삭제(3탭) | 경로 캡처 |
| 5.1.4 Kids | 아동 데이터·광고 | StudyQuest는 보호자 게이트, 광고·추적 없음 | 화면·설정 |
| Privacy manifest | `PrivacyInfo.xcprivacy` | 수집 항목·필수 이유 API | 파일 |
| 2.1 App Completeness | 빈 화면·크래시·데모 계정 | 전 메뉴 동작, 데모 계정 제공 | QA 리포트 |

### 15-2. Google Play

| 정책 | 심사관이 보는 것 | 우리 구현 | 증빙 |
| --- | --- | --- | --- |
| Spam — Webview | 소유자 허락·웹뷰가 전부인가 | 개발자 프로필 웹사이트 `monomint.app` 인증, 로컬 번들 | Play Console 웹사이트 인증 |
| Spam — Repetitive | 비슷한 앱 반복 | 단일 앱 + 미니앱 목록 | 앱 1개 |
| Limited Functionality | 앱다운 효용 | 푸시·위젯·오프라인·계정 | 기능 설명·스크린샷 |
| Payments | 디지털 재화 결제 | Play Billing(또는 미국 프로그램) | 결제 화면 |
| Data safety | 수집·공유 고지 | 이메일·기기·사용량만, 아동 데이터 별도 | Data safety 양식 |
| Account deletion | 앱 내·웹 삭제 | 3탭 내 삭제 + URL | 경로·URL |
| Families | 아동 대상 콘텐츠 | StudyQuest 보호자 게이트, 광고 없음 | 정책 페이지 |
| Target API level | 최신 요구 API | 매년 상향(2026 요구값 **확인 필요**) | 빌드 설정 |
| Closed testing | 개인 계정 12명·14일 | 12/26 시작 | Play Console 기록 |

### 15-3. 리젝 시 대응 순서

1. **거절 문구를 그대로 읽는다.** "4.2.2"인지 "Limited Functionality"인지에 따라 처방이 다르다.
2. **심사 노트를 보강**한다(기능 재현 경로·데모 계정·영상). 코드를 고치기 전에 설명으로 풀리는 경우가 많다.
3. **네이티브 기능을 하나 더** 붙인다(위젯 → 생체 잠금 → 공유 시트). 링크를 줄이고 화면을 늘린다.
4. **재심사 1회** 후 같은 사유면 **범위를 줄여** 다시 낸다(예: 게임 4종만 있는 앱 → 통과 후 도구 추가).
5. 3회 실패 시 **별도 앱 전략**으로 전환(게임 앱·도구 앱 분리). 단, Play 반복 콘텐츠 정책을 피하기 위해 기능·콘텐츠를 다르게.

---

## 16. 화면 · UX 스펙

### 16-1. 허브 2.0 (390px, Phase 1)

```
┌─────────────────────────────────┐
│ MonoMint        KR EN   ⚙       │  상단바(44px)
├─────────────────────────────────┤
│ 한 손으로 여는,                  │ H1
│ 매일의 도구함.                   │
│ 설치 없이 링크만 열면 바로.       │
│ [도구함 열기 →] [내 도구]        │
├─────────────────────────────────┤
│ ★ 내 도구 (3)                   │  즐겨찾기·최근
│ ┌───────┐ ┌───────┐ ┌───────┐  │
│ │급여   │ │퇴직금 │ │Orbit  │  │
│ └───────┘ └───────┘ └───────┘  │
│ 최근: 시험지 · 1시간 전          │
├─────────────────────────────────┤
│ [🔍 도구 찾기        ] [게임][도구][글로벌][학습][PRO] │
├─────────────────────────────────┤
│ 지금 열려 있는 도구 15            │
│ ┌─────────────┐ ┌─────────────┐ │
│ │ No.01 퍼즐  │ │ No.02 타이밍│ │
│ │ Orbit Merge │ │ 5초 감각    │ │
│ │ [플레이] ★  │ │ [플레이] ★  │ │
│ └─────────────┘ └─────────────┘ │
│ ...                             │
├─────────────────────────────────┤
│ [📲 홈 화면에 추가]              │  2회 방문 후 1회
├─────────────────────────────────┤
│ Pass — 광고 없이, 전부.          │  맥락형 1개
│ 월 $12 · [자세히]                │
├─────────────────────────────────┤
│ 푸터 · by Carpe.diem             │
└─────────────────────────────────┘
```

- 상단바 아래 **검색이 첫 화면에** 보인다. 카드 15장을 스크롤로 찾게 하지 않는다.
- "내 도구"는 즐겨찾기 1개 이상일 때만 나타난다(빈 상태 노출 금지).
- 카드의 ★는 44px, 카드 링크와 겹치지 않게 별도 버튼.
- Pass 배너는 **3세션 이후** 또는 **크레딧 50% 소진** 시 1회. 닫으면 7일.
- 설치 배너는 iOS에서 자동 프롬프트가 없으므로 시트로 안내(스크린샷 1장 + 3단계).
- 다크 기본, 라이트 토글은 설정에. 시스템 따름.

### 16-2. Pass 페이지 (Phase 2)

```
┌─────────────────────────────────┐
│ ← MonoMint Pass                 │
│ 도구함 전체를, 광고 없이.        │
│ 월 $12 · 연 $99 (31% 할인)      │
│ [연간 $99  — 가장 저렴]          │
│ [월간 $12]                      │
│ ✓ 광고 제거                     │
│ ✓ 크레딧 무제한(공정사용 500)    │
│ ✓ 최근·즐겨찾기 기기 간 동기화   │
│ ✓ 오프라인 팩 전체               │
│ ✓ Studio 전 기능                │
│ ✓ Global Pro                    │
│ [결제하기 →]                    │
│ 7일 환불 · 언제든 해지           │
│ FAQ 6개                         │
└─────────────────────────────────┘
```

- 가격은 **KRW/USD 병기**, 세금 포함 여부 명시(MoR가 처리).
- 결제 버튼 아래에 "Paddle(또는 Creem)이 판매자" 고지(전자상거래법).
- 로그인 전이면 이메일부터 받고 결제로. 로그인 후 결제가 원칙.

### 16-3. 계정 화면

```
내 정보
 ├ 프로필 (닉네임·언어·테마)
 ├ 구독: Pass · 다음 결제일 · [관리] [해지]
 ├ 기기 (3대) · [이 기기 로그아웃]
 ├ 데이터: [내보내기] [동기화 지금]
 ├ 알림: 일일/결제/학습/제품
 └ 계정: [로그아웃] [계정 삭제]
```

- 계정 삭제는 2단계 확인 + 삭제 범위·보존 항목 고지 + 30일 유예.
- 데이터 내보내기는 JSON 1파일(즐겨찾기·최근·구독 상태). 입력값 원문은 없음.

### 16-4. 오프라인 팩 다운로드 시트

```
┌─────────────────────────────────┐
│ 시험지 템플릿 팩                 │
│ 2.4MB · Wi-Fi 권장 · 10초       │
│ 포함: 빈칸 20장, 4지선다 20장    │
│ [다운로드]  [나중에]             │
│ 무료는 1개, Pass는 전체.         │
└─────────────────────────────────┘
```

- 4.2.3(ii) 고지: 용량·시간·네트워크.
- 다운로드 후 "오프라인에서 열기" 버튼. 실패 시 이유 1줄.

### 16-5. 위젯 (Android 4×2 / iOS medium)

```
┌─────────────────────────┐
│ MonoMint        🔥 7일   │
│ 크레딧 12 · 오늘의 도구  │
│ [퇴직금 계산기 →]        │
└─────────────────────────┘
```

- 데이터는 마지막 동기화 시각 표시("3분 전").
- Pass면 "∞" + 작은 PASS 배지.
- 탭 영역: 왼쪽 = 앱 홈, 오른쪽 = 추천 도구.

### 16-6. 앱 5탭

| 탭 | 내용 |
| --- | --- |
| 홈 | 내 도구·최근·오늘의 챌린지·Pass 상태 |
| 도구 | 한국 도구 8 + 글로벌 3~6, 검색·카테고리 |
| 게임 | 4게임 + 일일 챌린지 |
| 학습 | StudyQuest(보호자 로그인) |
| 내 정보 | 계정·구독·기기·알림·오프라인 팩 |

- 탭은 5개를 넘기지 않는다. Studio는 "도구 > 유료" 또는 홈 카드로.
- 하단 탭 44px, 안전 영역(safe-area) 대응, 뒤로가기 안드로이드 하드웨어 처리.

---

## 17. 계측 · KPI

### 17-1. GA4 이벤트 (개인정보 없음)

| 이벤트 | 파라미터 | 목적 |
| --- | --- | --- |
| `hub_view` | `lang`, `install_state` | 허브 방문 |
| `hub_search` | `query_len`, `result_count` | 검색 사용 |
| `fav_add` / `fav_remove` | `slug` | 즐겨찾기 |
| `recent_open` | `slug`, `age_bucket` | 이어하기 |
| `install_prompt` / `install_done` | `platform` | PWA 설치 |
| `pack_view` / `pack_download` | `slug`, `bytes` | 오프라인 |
| `pass_view` / `pass_checkout` / `pass_purchase` | `plan`, `currency` | 결제 퍼널 |
| `auth_anon_created` / `auth_linked` | `provider` | 계정 |
| `ad_impression` | `slot` | 광고(AdSense 보고서와 교차) |
| `push_open` | `topic` | 푸시 |
| `widget_open` | `size` | 위젯 |

- 입력값·금액·계약서 내용·아동 정보는 **절대 파라미터로 보내지 않는다**.
- 광고 클릭·구매 금액은 GA4 전자상거래로 보내지 않는다(MoR·스토어가 진실).

### 17-2. 퍼널과 목표

```
방문 → 도구 사용(60%) → 재방문(25%) → 즐겨찾기/최근(35%) → 계정(12%)
     → Pass 페이지(8%) → 결제(2.5%)
```

| 단계 | 지표 | Phase 1 목표 | Phase 2 목표 | Phase 3 목표 |
| --- | --- | --- | --- | --- |
| 설치 | PWA 설치율 | 3% | 5% | — |
| 재방문 | D7 | 15% | 20% | 25% |
| 축적 | 즐겨찾기 3+ | 20% | 30% | 40% |
| 계정 | 익명→계정 | 8% | 12% | 15% |
| 유료 | 계정→Pass | — | 2.5% | 4% |
| 리텐션 | D30 | 6% | 8% | 12% |
| 광고 | 무료 ARPU | — | $0.15 | $0.25 |

- 목표는 **가설**이다. 2주마다 실측으로 바꾼다. 목표를 못 맞췄다고 기능을 더 넣지 않는다(1/8 동결).

### 17-3. 대시보드

- GA4 탐색 보고서 1장: 설치·계정·Pass·리텐션.
- 주 1회 수박이가 숫자만 노션 `📊 일별 진행 보고`에 적는다. 해석은 꼬망.
- 결제·환불·MRR은 MoR 대시보드 + `billing_events` 집계(주 1회).

---

## 18. 법무 · 개인정보

### 18-1. 수집 항목 (최소)

| 항목 | 목적 | 보존 | 위탁 |
| --- | --- | --- | --- |
| 이메일 | 계정·영수증 | 계정 삭제 +30일 | Supabase, Resend |
| 닉네임(선택) | 표시 | 동일 | Supabase |
| 언어·테마 | UI | 동일 | Supabase |
| 구독 상태 | 자격 | 2년(세무) | Paddle/Creem, Apple/Google |
| 기기·푸시 토큰 | 알림 | 90일 | FCM, APNs |
| 즐겨찾기·최근 | 동기화 | 30일/200개 | Supabase |
| 접속 기록(IP) | 보안·부정 방지 | 90일 | Cloudflare |

- **수집하지 않는 것**: 주민번호, 계좌, 계약서 원문, 급여·계산 입력값, 아동 실명·위치.
- 국외 이전: Supabase(싱가포르/서울 선택), Cloudflare(글로벌), Paddle(영국/미국). 처리방침에 국가·항목·목적·보유기간을 표로.

### 18-2. 동의 (PIPA)

- 필수: 이용약관, 개인정보 수집·이용, 만 14세 이상.
- 선택: 마케팅 정보 수신, 광고 쿠키.
- 선택 미동의로 서비스 제한 금지.
- 동의 철회: 설정 → 알림/마케팅, 쿠키 배너.
- 14세 미만: 법정대리인 동의. StudyQuest는 기존 보호자 동의 흐름을 그대로 쓰고, 슈퍼앱에서는 **보호자 계정만** 만든다.

### 18-3. 전자상거래·구독

- 판매자 표시: MoR 법인명·주소·연락처(결제 화면·약관).
- 청약철회: 7일. 디지털 콘텐츠는 **다운로드 전** 철회 가능, 후 불가(사전 고지).
- 정기결제: 결제 전 가격·주기·해지 방법 고지, 결제 3일 전 알림(푸시·이메일).
- 환불: §13-5 표를 약관과 동일하게.
- 가격 변경: 30일 전 고지, 기간 중 변경 없음.

### 18-4. 계정 삭제·데이터 내보내기

- 앱·웹 3탭 내 삭제. 30일 유예(로그인 시 취소 가능). 유예 후 cascade.
- 보존: 결제·세무 기록 2년(익명화), 분쟁 대비 로그 90일.
- 내보내기: JSON 1파일 즉시 다운로드. 30일 내 재요청 가능.
- Apple 토큰 revoke, Google 연결 해제.

### 18-5. 문서 갱신 규칙

- 수집 항목·위탁·국외 이전이 바뀌면 **같은 날** privacy.html·terms.html·앱 Data safety를 수정.
- 광고 도입·제거, 아동 기능 추가, 결제 수단 변경은 법무 검토 1회.
- 각 문서에 버전·시행일·변경 요약 3줄.

---

## 19. 리스크와 대응

| # | 리스크 | 확률 | 영향 | 대응 | 주인 |
| --- | --- | --- | --- | --- | --- |
| R1 | Apple 4.2/4.2.2 반려 | 높음 | 출시 지연 | 로컬 번들+네이티브 3종+심사 노트. 1회 반려 후 기능 추가 | 꼬망·소피 |
| R2 | Google 웹뷰 스팸 반려 | 중 | 출시 지연 | 소유 인증·네이티브 기능·폐쇄 테스트 피드백 | 꼬망 |
| R3 | 도메인 이전 SEO 하락 | 높음 | 유입 2~6주 감소 | 초기에 이전, canonical·사이트맵·주소 변경, 옛 URL 12개월 유지 | 꼬망 |
| R4 | Supabase 일시정지 | 중 | 로그인·동기화 중단 | 매일 ping, 로컬 우선, 상태 배너, 백업 | 햄찌 |
| R5 | MoR 가입 거절·지연 | 중 | 결제 불가 | Paddle·Creem 동시 준비, 12/23까지 샌드박스 | Carpe.diem |
| R6 | Play 12명·14일 미충족 | 중 | Android 출시 1/10 이후 | 12/26 시작, 15명 모집, 조직 계정 검토 | 꼬망 |
| R7 | 아동 정책 위반 | 낮음 | 앱 전체 정지 | StudyQuest 보호자 게이트·광고 없음 | 꼬망 |
| R8 | 광고 정책 위반(웹뷰 AdSense) | 중 | AdSense 정지 | 앱은 AdMob만, 웹뷰 API 등록 | 소피 |
| R9 | 범위 폭발 | 높음 | 1/8 미완 | 1/8 동결, Must/Should/Could 표 기준 | 꼬망 |
| R10 | 번들 크기·성능 | 중 | 설치 이탈 | 셸 8MB, 도구 lazy, LCP 2초 | 소피 |
| R11 | 무료 티어 비용 초과 | 낮음 | 월 $25+ | 사용량 알림, R2 분산, Function 최소화 | 햄찌 |
| R12 | 결제 분쟁·환불 악용 | 낮음 | 소액 손실 | 7일 유예·사용량 확인·증빙 | 꼬망 |

**중단 기준(Stop rules)**: 같은 심사 사유 2회 → 범위 축소. 결제 연동 2일 지연 → Pass 출시를 Phase 3 이후로 미루고 허브·계정 먼저. Supabase 장애 2일 → 정적 모드로 전환하고 동기화 기능 숨김.

---

## 20. 작업 분할표 — 소피·햄찌가 바로 착수

### 20-1. Must / Should / Could (1/8까지)

| 구분 | 항목 | Phase |
| --- | --- | --- |
| Must | 허브 2.0 PWA(설치·즐겨찾기·최근·배지·검색) | 1 |
| Must | 오프라인 셸·팩 1개 | 1 |
| Must | 단일 오리진·리다이렉트·canonical | 2 |
| Must | Supabase 스키마·RLS·익명/이메일/Google | 2 |
| Must | Pass 페이지·Paddle 샌드박스·웹훅·게이팅 | 2 |
| Must | 계정 삭제·법적 페이지 | 2 |
| Must | Capacitor 셸·5탭·푸시·오프라인 | 3 |
| Must | iOS 심사 제출·Android 내부/폐쇄 테스트 | 3 |
| Should | 위젯·딥링크·생체 잠금 | 3 |
| Should | StudyQuest 브리지 | 2 |
| Should | Global Pro 게이팅 | 2 |
| Could | Pass 연간 할인 실험 | 2 |
| Could | 위젯 테마 | post-1/8 |

> **소피 인스턴스 분담**: 소피1 = Phase 2(도메인·Supabase·Pass), 소피2 = Phase 3(셸·네이티브), 소피3 = Global 4~6호·콘텐츠. 한 사람이 순차로 하면 1/8에 못 미치므로, 표의 "소피"는 위 분담을 뜻한다.

### 20-2. 담당·산출물·검증

| 작업 | 담당 | 산출물 | 검증 명령/기준 |
| --- | --- | --- | --- |
| 허브 2.0 PWA | 소피 | `manifest.webmanifest`·`sw.js`·`offline.html`·`assets/hub.js` | `qa_root.py` 확장 PASS, Lighthouse PWA 설치 가능 |
| 앱 목록 단일화 | 소피 | `apps.json` + `hub.js` 렌더 | 카드 12장 순서 유지, JSON 스키마 검사 |
| 즐겨찾기·최근 | 소피 | `hub.js` 로컬 저장 | 새로고침 유지, 44px, 8개 제한 |
| 검색·배지·추천 | 소피 | `hub.js`·`hub.css` | 6뷰, KO/EN, 결과 수 ARIA |
| PWA QA | 햄찌 | `tools/qa_root.py` 확장 | 오프라인·설치·LCP·CLS·콘솔 0 |
| 집계 배포 | 소피 | `Monomint.Web/tools/assemble.py`·`_redirects` | 링크 200 크롤, canonical 일치 |
| DB 스키마 | 소피 | `0001_superapp_core.sql` | PGlite 12 시나리오 PASS |
| RLS·원장 테스트 | 햄찌 | `tools/qa_sql.py` | 남의 행 0, 이중 차감 0, 계정 삭제 |
| Auth UI | 소피 | `/account/`·`/auth/callback` | 익명→이메일→Google, 삭제 E2E |
| Paddle 어댑터 | 소피 | `api/billing/webhook.ts`·`mm-billing.js` | 샌드박스 결제→30초 내 자격 |
| Pass 페이지 | 소피·쪼꼬 | `/pass/` | 가격·환불·MoR 고지, 6뷰 |
| 광고 분기 | 소피 | `mm-ads.js`·`/flags.json` | Pass 0회 요청, CLS 0 |
| StudyQuest 브리지 | 소피 | `api/sso/*`·`sso_codes` | 코드 1회·60초 만료 |
| Capacitor 셸 | 소피 | `Monomint.App` 5탭 | 빌드·실기기 스모크 |
| 푸시·위젯·딥링크 | 소피·햄찌 | 네이티브 모듈 | 권한·수신·딥링크·위젯 갱신 |
| 스토어 제출 | 꼬망·햄찌 | 스크린샷·심사 노트 | 제출 체크리스트 |
| 카피·스토어 문구 | 쪼꼬 | `docs/promo/superapp-copy.md` | 금지 표현 0, 가격 일치 |
| 계측 | 꼬망 | GA4 이벤트 표 | 실시간 1회씩 확인 |

### 20-3. 지시문 (그대로 복사)

**소피 — D0~D2 (허브 2.0)**

```txt
Monomint-Lab/monomint-lab.github.io 저장소에서 docs/specs/2026-12-13-monomint-superapp-prd.md 를 읽고 Phase 1만 구현해줘. 브랜치 feat/hub-pwa-2. 새 파일: manifest.webmanifest, sw.js, offline.html, apps.json, assets/hub.js, assets/hub.css. index.html은 정적 카드 12장·순서·qa_root 마커를 그대로 두고 hub.js만 추가해. 기능: 즐겨찾기(★, 44px, localStorage monomint.favs.v1), 최근 사용(8개, monomint.recent.v1), 무료/PRO 배지(apps.json tier), 검색(/ 포커스, Esc), 카테고리 칩, 설치 유도(beforeinstallprompt + iOS 시트), 오프라인 셸. 새 이미지·외부 CDN·프레임워크 금지, JS 25KB gzip 이하, KO/EN 동등. tools/qa_root.py에 manifest·SW·즐겨찾기·최근·배지 검사를 추가하고 PASS까지 확인해. main 직접 수정 금지, PR로 올리고 검증 결과를 본문에 적어줘.
```

**소피 — Phase 2 (SSO·Pass)**

```txt
docs/specs/2026-12-13-monomint-superapp-prd.md 의 §7, §10~§13만 구현해줘. 새 저장소 Monomint.Web에 tools/assemble.py(저장소 tarball을 /services /arcade /tools /global 로 복사·링크 재작성), _redirects, _headers, site/(허브·account·pass·legal), api/(billing/webhook, iap/verify, sso/issue, sso/exchange, health)를 만들어. Supabase는 0001_superapp_core.sql 그대로 적용하고, Pass는 Paddle 샌드박스로 결제→웹훅→user_entitlements 반영까지. 광고는 flags.json + mm-ads.js로 Pass면 스크립트 자체를 로드하지 않게. RLS는 본인 행만, credit_ledger는 함수로만. 계정 삭제 3탭·30일 유예. 검증: 결제 샌드박스 1건, 웹훅 중복 2회→1회 반영, 남의 recent 0건, 삭제 E2E. PR 본문에 명령·결과를 적어줘.
```

**소피 — Phase 3 (셸)**

```txt
docs/specs/2026-12-13-monomint-superapp-prd.md §14를 구현해줘. 새 저장소 Monomint.App, React 19 + Vite + Capacitor 9, appId app.monomint. server.url 금지, 셸·도구 화면은 로컬 번들. 5탭(홈·도구·게임·학습·내 정보), 푸시(FCM/APNs), 로컬 알림, 오프라인 팩(데이터 팩만), 딥링크(https://monomint.app/open/<slug>), 생체 잠금(선택), 공유 시트. iOS StoreKit 2·Android Play Billing은 샌드박스까지. 위젯은 Android AppWidget·iOS WidgetKit 네이티브 모듈로 스트릭·크레딧·오늘의 도구. 실기기 스모크 12항목(비행기 모드·푸시·딥링크·위젯·삭제·복원) 통과 후 PR.
```

**햄찌 — QA·SQL**

```txt
docs/specs/2026-12-13-monomint-superapp-prd.md 의 §10-9 시나리오 12개를 PGlite 하네스로 검증하는 tools/qa_sql.py를 만들어줘. auth 스키마와 auth.uid()를 흉내 내고, 0001_superapp_core.sql을 적용한 뒤 12개를 실행해 exit 0/1로 판정. 이어서 tools/qa_root.py에 PWA 검사(manifest 필수 필드·SW 등록·오프라인 폴백·즐겨찾기 유지·최근 8개·배지 3종·검색 포커스·LCP/CLS)를 추가해. 390·320·1280 KO/EN 6뷰에서 콘솔 0·가로 스크롤 0·44px를 유지하고, 라이브는 --live로 카드 링크 200까지 확인. 실패하면 고쳐서 다시, 2회 실패면 원인 1줄 보고.
```

**쪼꼬 — 카피**

```txt
docs/specs/2026-12-13-monomint-superapp-prd.md 의 §5-4, §16을 읽고 Pass 페이지·설치 유도·스토어 설명·푸시 5종 카피를 한국어/영어로 써줘. 금지: "평생", "무제한" 단독, "광고 없음" 약속, 수익 보장, 마감 문구. 가격은 $12/월·$99/년·₩14,900·₩109,000만 쓰고, 해지·환불 문구를 같은 화면에 넣어. 산출물은 docs/promo/superapp-copy.md 한 파일.
```

### 20-4. 검증 명령 묶음

```bash
# 저장소 공통
python3 tools/build_muse_bridge.py --check
python3 tools/qa_root.py
python3 tools/qa_muse_bridge.py
python3 tools/qa_pickle_invite.py
python3 tools/qa_root.py --live

# Phase 1 추가 (--pwa 플래그는 햄찌가 추가)
python3 tools/qa_root.py --pwa
npx lighthouse http://localhost:8000 --only-categories=pwa,performance --chrome-flags="--headless"

# Phase 2 추가 (스크립트 3종은 신규 작성)
python3 tools/qa_sql.py                 # PGlite 13 시나리오
python3 tools/qa_pass.py --sandbox      # 결제·웹훅·자격
python3 tools/qa_links.py --base https://monomint.app   # 전 링크 200

# Phase 3
cd Monomint.App && npm run build && npx cap sync
npx cap run android --target <device>   # 내부 테스트
```

---

## 21. Carpe.diem 결정이 필요한 것 (7개)

| # | 결정 | 선택지 | 권장 | 영향 |
| --- | --- | --- | --- | --- |
| 1 | 도메인 | `monomint.app` / `monomint.io` / 보류 | **`.app`** (미등록, ~$14/년, HTTPS 필수) | SSO·SEO·AdSense·브랜드 |
| 2 | Pass 가격 | A $6.99 / **B $12** / C $19 | **B**, 연 $99·₩109,000 | 매출·Studio 잠식 |
| 3 | MoR | Paddle / Creem | **Paddle 1순위, Creem 2순위** | 결제 개시일·수수료 |
| 4 | Apple Developer | 개인 / 조직(D-U-N-S) | **개인**으로 시작(즉시 가입) | $99/년, 심사 이름 |
| 5 | Play 계정 | 개인(12명·14일) / 조직 | **개인 + 12/26 테스트 시작** | Android 출시일 |
| 6 | StudyQuest 포함 | 보호자 게이트 포함 / 링크만 | **보호자 게이트 포함**(광고 없음) | 아동 정책·번들 가치 |
| 7 | 판매자 표기 | 개인 `Carpe.diem` / 사업자 | 개인으로 시작, 매출 발생 후 검토 | 약관·세금·정산 |

> 이 7개 외의 실행 세부(파일 구조·문구·색·일정)는 이 문서가 정한 대로 진행한다. 결정이 오면 §1의 해당 D항목과 §20 일정만 갱신한다.

---

## 22. 출처 (2026-12-13 확인)

| # | 내용 | 출처 | 확인일 |
| --- | --- | --- | --- |
| 1 | Apple 4.2·4.2.2·4.2.3(ii)·4.7·4.8·5.1.1(v)·3.1.1(a) 문장, 2026-10-16 개정 | https://developer.apple.com/app-store/review/guidelines/ | 2026-12-13 |
| 2 | Apple 계정 삭제 지침(자동 생성 계정 포함) | https://developer.apple.com/help/app-review/guideline-reference/5-1-1-account-deletion/ | 2026-12-13 |
| 3 | Apple Mini Apps Partner Program(85% 지급) | https://developer.apple.com/programs/mini-apps-partner/ | 2026-12-13 |
| 4 | Apple 개인정보 매니페스트 | https://developer.apple.com/documentation/bundleresources/privacy-manifest-files | 2026-12-13 |
| 5 | Google Play Spam(Webviews and Affiliate Spam·Repetitive Content) | https://support.google.com/googleplay/android-developer/answer/9899034 | 2026-12-13 |
| 6 | Google Play Functionality·Limited Functionality | https://support.google.com/googleplay/android-developer/answer/9898783 | 2026-12-13 |
| 7 | Google Play 미국 정책 변경(2025-10-29)·대체 결제·외부 링크 프로그램 | https://support.google.com/googleplay/android-developer/answer/15582165 · https://support.google.com/googleplay/android-developer/answer/16470497 · https://support.google.com/googleplay/android-developer/answer/16497028 | 2026-12-13 |
| 8 | Google Play 개인 계정 12명·14일 | https://support.google.com/googleplay/android-developer/answer/14151465 | 2026-12-13 |
| 9 | AdSense 정책(소프트웨어 통합 금지·웹뷰 프레임 요건), 2026-08-04 개정 | https://support.google.com/publisherpolicies/answer/48182 · https://support.google.com/adsense/answer/3394713 | 2026-12-13 |
| 10 | AdMob WebView API for Ads | https://developers.google.com/admob/android/browser/webview/api-for-ads | 2026-12-13 |
| 11 | Supabase Free 한도·7일 일시정지·프로젝트 2개 | https://supabase.com/pricing · https://supabase.com/docs/guides/platform/free-project-pausing | 2026-12-13 |
| 12 | Supabase 기본 메일 2통/시간·커스텀 SMTP | https://supabase.com/docs/guides/auth/auth-smtp · https://supabase.com/docs/guides/auth/rate-limits | 2026-12-13 |
| 13 | Supabase 쿠키 도메인(서브도메인 세션) | https://supabase.com/docs/guides/auth/server-side/creating-a-client | 2026-12-13 |
| 14 | Cloudflare Pages 한도(정적 무제한·빌드 500/월·25MiB) | https://developers.cloudflare.com/pages/platform/limits/ · https://developers.cloudflare.com/pages/functions/pricing/ | 2026-12-13 |
| 15 | Cloudflare R2 무료 10GB·egress 무료 | https://developers.cloudflare.com/r2/pricing/ | 2026-12-13 |
| 16 | GitHub Pages 상업 호스팅 금지 | https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits | 2026-12-13 |
| 17 | Capacitor 9.2.0(2026-12-11) | https://github.com/ionic-team/capacitor/releases | 2026-12-13 |
| 18 | Creem 한국 지원·수수료·정산 | https://docs.creem.io/merchant-of-record/supported-countries · https://docs.creem.io/merchant-of-record/finance/payouts | 2026-12-13 |
| 19 | Paddle·Creem·Polar 한국 판매자 비교(2026-10-17) | https://blog.cortexys.team/lemon-squeezy-polar-creem-paddle-korea-seller-comparison | 2026-12-13 |
| 20 | Apple 미국 외부 링크 현황(2026-10-06·12-07 업데이트) | https://appsubmit.io/blog/us-external-purchase-links-october-2026 · https://miniwall.app/blog/web-checkout-links-in-ios-apps | 2026-12-13 |
| 21 | 도메인 등록 상태(RDAP) | `rdap.verisign.com`(com) · `pubapi.registry.google`(app·dev) · `rdap.identitydigital.services`(io) | 2026-12-13 |

> **확인 필요로 남긴 값**: Resend 무료 한도(월 3,000·일 100), Paddle 공식 수수료·한국 개인 가입 조건, `.app`/`.io` 등록 가격, Google Play 2026 target API 요구값, 한국·Apple 대체 결제 수수료. 모두 결제·출시 전에 공식 문서로 재확인한다.

---

## 부록 A. Phase 1 파일 변경 계획 (소피용)

| 파일 | 변경 | 비고 |
| --- | --- | --- |
| `index.html` | `<link rel="manifest">`, `hub.js`·`hub.css` 로드, 카드에 `data-slug`/`data-tier`/`data-cat` 추가, "내 도구" 섹션, 검색 바 | **카드 12장·순서·기존 마커 불변** |
| `manifest.webmanifest` | 신규 | name·short_name·start_url·display·theme·icons·lang |
| `sw.js` | 신규 | 셸 프리캐시, 가이드 SWR, offline fallback, 버전 |
| `offline.html` | 신규 | 오프라인 안내 + 받은 팩 목록 |
| `apps.json` | 신규 | 15개 앱 메타(12 + 글로벌 3) |
| `assets/hub.js` | 신규 | 즐겨찾기·최근·검색·배지·추천·설치 |
| `assets/hub.css` | 신규 | 카드·검색·배지·시트 (기존 인라인과 충돌 금지) |
| `tools/qa_root.py` | 수정 | PWA·즐겨찾기·최근·배지 검사 추가 |
| `sitemap.xml` | 불변 | Phase 1은 URL 변화 없음 |
| `privacy.html`·`terms.html` | Phase 1 불변 | Phase 2에서 계정·결제 조항 추가 |

## 부록 B. `qa_root.py` 확장 체크리스트 (햄찌용)

- [ ] `manifest.webmanifest` 200, `name`·`short_name`·`start_url`·`display=standalone`·`icons` 192/512
- [ ] `sw.js` 200, `navigator.serviceWorker.ready` 성공, scope `/`
- [ ] 오프라인(네트워크 차단)에서 `/offline.html` 또는 캐시된 허브 표시
- [ ] 즐겨찾기 ★ 클릭 → 새로고침 후 상단 고정, 44px, `aria-pressed`
- [ ] 최근 사용 8개 제한·최신순, 카드 클릭 시 기록
- [ ] 배지 3종(FREE/PRO/PASS)이 `apps.json`과 일치, 오표기 0
- [ ] 검색 `/` 포커스·Esc 초기화·결과 수 ARIA 라이브
- [ ] 교차 추천 1개·닫기 7일·CLS 0
- [ ] 설치 배너: standalone에서 숨김, 2회 방문 전 미노출
- [ ] LCP ≤ 2.0s, CLS ≤ 0.02, JS ≤ 25KB gzip
- [ ] 390·320·1280 KO/EN 콘솔 0·가로 스크롤 0·카드 12장 순서 유지
- [ ] 기존 `MARKERS`·`LEGAL_MARKERS`·`SITEMAP_PAGES` 전부 유지

## 부록 C. 용어

| 용어 | 뜻 |
| --- | --- |
| PWA | 설치형 웹앱. manifest + 서비스워커 + HTTPS |
| SSO | 한 번 로그인으로 여러 표면 사용 |
| 엔타이틀먼트 | 사용자가 가진 권한(Pass·Studio·Pro) |
| MoR | Merchant of Record. 판매자 대신 세금·환불을 처리하는 결제 사업자 |
| IAP | 앱 내 결제(Apple StoreKit·Google Play Billing) |
| TWA | Trusted Web Activity. Android에서 PWA를 앱처럼 띄우는 방식 |
| ADS_ENABLED | 사이트·사용자별 광고 표시 플래그 |
| 오프라인 팩 | 기기에 저장하는 데이터 묶음(가이드·템플릿) |
| 공정사용 | 무제한처럼 보이지만 상한이 있는 사용 정책(Pass 500/월) |

---

*이 문서는 2026-12-13 기준 초안이다. §21의 7개 결정이 오면 D항목·일정·가격만 갱신하고, Phase 1 구현은 결정을 기다리지 않는다.*
