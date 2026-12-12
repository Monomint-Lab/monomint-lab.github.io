# 창의·인간중심 바이럴 5종 — 기획·구현 스펙

- 작성: 2026-12-13 · 꼬망(피클) · **Draft v1.0 / 구현 착수용**
- 읽는 사람: 🌸 소피(Claude Duet, 구현) · 🐹 쪼꼬(제작·콘텐츠) · 🐹 햄찌(리뷰·CI) · 꼬망(총괄) · Carpe.diem(결정)
- 참고: `docs/specs/2026-12-13-monomint-studio-prd.md` · `docs/specs/2026-12-13-global-next3-specs.md` · 노션 `💡 신규 수익화 니치 아이디어 뱅크` · `Monomint.Global/docs/PLAN.md`
- 이 문서의 지위: **표시 없는 서술은 이 문서가 정한 사양**이다. 외부 수치·가격·요율은 전부 **출처와 확인일**을 붙였고, 확인하지 못한 것(제휴 프로그램 조건 등)은 **`확인 필요`**로 남겼다. 수익 예측은 증거와 분리해 `추정`으로 표시했다.

---

## 0. 30초 요약

기존 아이디어 뱅크 10선은 **"결제가 이미 증명된 카테고리"** 를 1차 기준으로 골랐다. 이 5선은 기준을 하나 더 얹었다 — **"사람이 돈을 내서라도 남에게 보여주고 싶어 하는 결과물"** 을 만드는 것. 바이럴은 광고비가 아니라 **결과물 자체가 공유 단위**가 될 때 일어난다.

| # | 서비스 | 경로 | 한 줄 | 바이럴 공유 단위 | 돈이 나는 곳(AdSense 외) | 분량 | 저장소 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | **RaiseDay** | `apps/raise-day/` | 프리랜서가 단가 인상을 "캠페인"으로 설계한다. 클라이언트 8곳, 인상률, 메일 8통, 결과 추적 | "7 accepted · +$1,840/mo" 결과 영수증(이름 없음) | $19 평생 팩(템플릿 12종·CSV) + Studio 업셀 | 2일 | `Monomint.Global` |
| 2 | **CancelCoach** | `apps/cancel-coach/` | 해지 방어 상담원과의 9분 통화를 미리 리허설한다. 내 숫자·6개 문장·절대 받지 말 것 | "40% off · 6 lines · 9 min" 보스 클리어 카드 | 제휴(청구서 협상·요금 비교) + $12 플레이북 | 1~2일 | `Monomint.Global` |
| 3 | **Before It's Too Late** | `apps/before-too-late/` | 부모님·조부모에게 물어볼 60문항. 답을 브라우저에서 녹음하고, 인쇄용 인터뷰 북과 릴스용 질문 카드로 | 9:16 질문 카드(크리에이터가 영상에 들고 나옴) | Storyworth·포토북 제휴 + $9 인터뷰 키트 | 2일 | `Monomint.Services` |
| 4 | **Creator Counter** | `apps/creator-rate/` | 10만 미만 크리에이터의 단가표 + 로우볼 역제안. 로그인 없이 링크 하나 | 단가표 링크 자체(브랜드에게 보내는 문서) | $9 1회 내보내기 + 크리에이터 툴 제휴 | 3일 | `Monomint.Global` |
| 5 | **Invisible Work Receipt** | `apps/invisible-work/` | 집안의 '아무도 안 보는 일' 36개를 두 사람이 따로 체크하고 영수증으로 비교 | 영수증 이미지(과제만, 이름·판정 없음) | $6.99~7.49 프린터블 + 도서 제휴 | 2일 | `Monomint.Services` |

**바로 할 수 있는 일**: 문서 끝 **부록 A의 5줄**을 소피·쪼꼬 창에 그대로 붙여넣으면 다섯 개가 동시에 시작된다. 순서를 정해야 하면 §12의 권장 순서(3 → 2 → 1 → 5 → 4)를 따른다.

---

## 1. 선별 기준 — 그리고 일부러 뺀 것

### 1-1. 기준 (전부 통과해야 후보)

1. **공유가 결과물에 박혀 있다** — 결과물을 만드는 행위 자체가 "남에게 보여줄 것"을 낳는다(영수증·카드·링크·질문 카드). "공유 버튼"을 붙인 것과 다르다.
2. **받는 사람에게도 쓸모가 있다** — 받은 사람이 "왜 보냈지?"가 아니라 "이거 나도 써야겠다"가 되어야 2차 확산이 된다.
3. **개인정보 없이 성립한다** — 공유 카드에 이름·금액·회사명이 들어가면 아무도 안 올린다. 기본값이 "이름 없음"이어야 한다.
4. **서버 0** — 정적 HTML/CSS/JS + `localStorage` + URL 해시. 1/9 이후 고정비 0원(결제 수수료 제외).
5. **1~3일 안에 MVP** — 소피가 PR 하나로 올릴 수 있는 크기. 콘텐츠(문항·템플릿)는 쪼꼬가 JSON으로 먼저 깔아 준다.
6. **결제 의사가 관찰된다** — 같은 일을 하는 유료 제품이 지금 팔리고 있고, 가격이 공개돼 있다(§11 출처).
7. **인간을 더 인간답게** — 시간을 아끼거나, 관계를 망치지 않게 하거나, 사라질 것을 남긴다. 셋 중 하나에 반드시 걸린다.

### 1-2. 뺀 것과 이유

| 후보 | 왜 뺐나 |
| --- | --- |
| 흔한 투두·뽀모도로·PDF 변환기·QR 생성기 | 기준 1·2·6 전부 미달. 검색 유입은 있어도 공유가 없다 |
| "회의 안 열었으면 얼마 벌었나" 영수증 | 이미 `Monomint.ClipBrief`(회의 비용 타이머)가 같은 축. 실시간 타이머 ↔ 사후 영수증으로 나눠도 브랜드 안에서 자기잠식 |
| 구독 누수 진단의 글로벌판 | `Monomint.Global/docs/PLAN.md`에서 이미 "새 제품이 아니다"로 탈락 |
| AI가 글 써 주는 류(자소서·블로그·이메일 생성) | 서버 LLM 비용이 원칙(D3: 서버 LLM 호출 없음)과 충돌. 게다가 이 시장은 이미 ChatGPT가 무료로 한다 |
| 익명 연봉 비교·실시간 투표 | 서버·모더레이션·개인정보가 필요. 서버 0 원칙 위반 |
| 사과문 점수기(비사과 탐지) | 재미는 있으나 **돈이 붙는 지점이 제휴(상담)뿐**이고, 상대를 채점하는 도구라 브랜드 톤 리스크가 큼. 2차 후보로 보류 |

### 1-3. 기존 자산과의 경계 (중복 금지선)

- `Monomint.Global` 1호 **Freelance Rate & Tax Calculator** = 단가의 *계산*(세금·실수령). **RaiseDay** = 단가의 *대화*(인상 메일·거절·추적). 1호 결과 화면에서 "이 단가를 올리는 대화는 여기"로 한 줄 링크한다.
- `Monomint.Studio` **Scope Guard** = 클라이언트에게 보내는 변경 지시서(유료 SaaS, React). **RaiseDay** = 보내기 *전*의 문장 연습(무료 정적). Studio가 유료, RaiseDay가 유입구다.
- `Monomint.Tools` **LeakFinder** = 새는 구독을 *찾는다*. **CancelCoach** = 찾은 것을 *실제로 끊는다*. 두 앱은 서로 링크만 하고 기능을 합치지 않는다.

---

## 2. 공통 구현 규칙 (5종 전부)

1. **빌드 없음.** `npm`은 테스트용(jsdom·Playwright)만. 프레임워크·번들러·PDF 라이브러리 금지 — PDF는 브라우저 인쇄(`@media print`)만.
2. **이미지 파일 0장.** 아이콘·차트·영수증·카드는 CSS·인라인 SVG·캔버스. 사용자 브라우저에서 생성하는 결과물(공유 카드 PNG)은 허용.
3. **서버·로그인·키 없음.** 외부 요청은 GA4·AdSense 로더뿐. 공유는 URL 해시(`#d=`)로만.
4. **개인정보를 보내지 않는다.** 입력한 이름·금액·회사명·녹음은 GA4로 절대 안 보낸다(이벤트는 이름만). 공유 카드 기본값은 **이름·금액 없음**(§9-2).
5. **가격·제휴 링크는 상수 하나.** 값이 비면 버튼을 숨긴다. 계정·정산은 Carpe.diem 승인 후.
6. **표현 규칙**: "보장·승인·확정" 금지. 요율·수수료·할인은 "추정·참고, 원문 확인" 고지. 경쟁사 로고·상표를 화면에 쓰지 않는다(서비스 이름은 텍스트로만).
7. **KO/EN**: `Services` 2종은 한/영 토글(`?lang=en`), `Global` 3종은 영어 단일. 화면 문구는 영어, 문서·커밋은 한국어.
8. **계측**: GA4 `G-SLP33NQ8TS`, `select_app`·`<앱>_start`·`<앱>_result`·`copy_result`·`share_result`·`pay_click` — 파라미터 없음.
9. **QA 관문**: 320·390·1280에서 200·콘솔 에러 0·가로 스크롤 0·44px 탭·인쇄 1장 넘침 0·공유 링크 왕복 일치. 두 번 실패하면 되돌리고 원인만 남긴다.
10. **콘텐츠는 데이터로 분리**: 문항·템플릿·대화 트리는 `*.js`의 `window.<X>` 상수로. 화면 코드를 고치지 않고 쪼꼬가 문구만 늘릴 수 있어야 한다.

---

## 3. 1호 — RaiseDay (프리랜서 단가 인상 캠페인)

### 3-1. 컨셉

단가 인상은 계산 문제가 아니라 **감정 노동**이다. 프리랜서는 "얼마로 올릴까"는 계산기로 풀지만, "어떻게 말하지"에서 8개월을 미룬다. RaiseDay는 그 8개월을 **캠페인 한 판**으로 바꾼다: 클라이언트를 적고 → 인상률과 시행일을 정하고 → 클라이언트별 메일이 나오고 → 누가 수락/협상/이탈했는지 기록하면 **잃어도 되는 클라이언트 수**가 실시간으로 계산된다.

- 영문 키워드: `freelance rate increase email template`, `how to raise rates with existing clients`, `rate increase letter`, `freelance client pushback`
- KO 키워드(2단계): 단가 인상 메일, 프리랜서 단가 올리기

### 3-2. 바이럴 훅 — 왜 자발적으로 공유되는가

1. **숫자가 자랑거리다.** "8곳에 보냈고 7곳이 수락, 월 +$1,840"은 트위터·레딧 r/freelance에서 그 자체로 콘텐츠다. 사람들은 매출 숫자를 올리고 싶어 한다 — 단, **클라이언트 이름이 없을 때만**.
2. **문장이 밈이 된다.** "I'm not raising my rate because I need more money. I'm raising it because my rate is the price of my next hour, and that hour got better." 같은 한 줄이 스크린샷으로 돈다. 12개 템플릿 중 3개는 **인용 가능한 한 문장**을 넣어 설계한다.
3. **손실 회피 계산이 공유된다.** "이 인상으로 2곳을 잃어도 총매출은 늘어난다"는 계산 결과는 "생각보다 안전하다"는 안도로 공유된다.
4. **반대편 이야기가 논쟁을 만든다.** r/freelance에는 "레이트 올렸더니 다 떠났다"는 글도 올라온다. 그 논쟁의 댓글에 우리 링크가 붙는다(콘텐츠를 쪼꼬가 먼저 써서 뿌리는 게 아니라, 도구가 답이 된다).

### 3-3. 공유 단위

- **Campaign receipt** (1080×1350 PNG, 캔버스): `"RATE RAISE — 8 clients · 7 accepted · 1 renegotiated · +$1,840/mo · break-even: 2 losses"`. 이름·금액 단위는 사용자가 켠 경우만, 기본은 %와 인원수만.
- **한 문장 카드** (1080×1080): 고른 템플릿의 핵심 문장 + `raiseday` 워터마크 없음(무료도 워터마크 없음 — 바이럴이 우선).

### 3-4. 어디서 돈이 나는가

| 층 | 내용 | 근거 |
| --- | --- | --- |
| 무료 | 클라이언트 3곳, 메일 1종, 화면 복사, 공유 카드 | 유입·바이럴 담당 |
| **$19 평생 팩** | 클라이언트 무제한, 템플릿 12종(인상·리테이너 갱신·스코프 초과 거절·가격 이의 응답·신규 견적·인상 유예), 인쇄용 PDF, 추적 CSV, "인상 후 첫 30일" 체크리스트 | 같은 일을 하는 유료 정보상품 **"The Rate Increase Conversation Kit" $24**(Gumroad, 19개 파일)가 현재 판매 중 — 결제 의사 확인 |
| 제휴 | 인보이스·계약 툴(Bonsai 등), 환율·해외송금(Wise) — `확인 필요`(프로그램 가입은 Carpe.diem) | 프리랜서가 인상 직후 실제로 여는 도구 |
| 업셀 | `MonoMint.Studio` 제안서·스코프·인보이스($9/월) | 같은 사용자의 다음 30분 |
| AdSense | 가이드 글에만(도구 카드 안·결과 카드 안 금지) | 프리랜서·비즈니스 RPM은 커머스보다 낮음 — 보조 수단 |

**추정**: 무료 도구로 월 300방문 → 팩 전환 1.5~3%(월 5~9건) → 월 $95~170 + Studio 전환 소수. (검증된 값이 아니라 가정. 첫 30일 실측으로 교체한다.)

### 3-5. 경쟁·차별화 (REA)

관찰: FreelanceRateIQ는 3단계 스크립트 + 이의 응답을 한 페이지에 템플릿으로 판다. Clodou는 6개 메일 템플릿과 "언제 누구에게 먼저 말할지" 표를 제공한다(2026-11-07). Gumroad 키트는 PDF 4종 + 케이스 스토리.

추론: 전부 **문서**다. 문서는 "내 상황"에 맞추는 순간 다시 어려워진다.

차별화(우리 것):
1. **캠페인 단위** — 클라이언트 8곳을 한 판에 놓고, 각자 다른 인상률·시행일을 줄 수 있다(문서는 1통씩이다).
2. **손익 계산이 붙어 있다** — 인상률·이탈률을 움직이면 총매출과 "잃어도 되는 수"가 즉시 바뀐다.
3. **거절 문장이 별도 제품급** — 스코프 초과·할인 요구·"작년엔 이 가격이었는데" 3종은 이 도구의 진짜 무기.
4. **추적** — 보낸 뒤 수락/협상/이탈을 기록하면 다음 분기 캠페인이 자동으로 남는다.

불명: 이 카테고리의 실제 검색량·전환율은 우리 데이터가 없다 → 첫 30일 GA4로 측정.

### 3-6. 1페이지 스펙 (소피·쪼꼬가 바로 코드)

**경로**: `Monomint.Global/apps/raise-day/`

```
index.html      화면 (영어)
calc.js         window.Raise — 계산 코어 (DOM 없음, node 테스트 가능)
templates.js    window.RaiseTemplates — 12종 (ko/en 본문은 영어만)
app.js          입력·렌더·localStorage·복사·인쇄·캔버스 카드
guide.html      장문 영어 가이드 + FAQ 8 + FAQPage JSON-LD
style.css       페이지 고유 규칙
tests/raise.test.js   계산 회귀
```

**상태 모델**

```js
state = {
  currency: "USD",
  clients: [{ id, label: "Client A", rate: 85, unit: "hour"|"month"|"project",
              qty: 20,            // 월 기준 시간 또는 월 1
              mode: "moderate"|"significant"|"major" }],
  campaign: { pct: 15, effective: "2027-01-01", noticeDays: 30 },
  results: { [clientId]: "accepted"|"renegotiated"|"lost" } // 사용자가 나중에 기록
}
localStorage key: "monomint.raise.v1"
```

**계산 규칙 (calc.js)**

```
oldMonthly(c)   = c.unit==="hour" ? c.rate*c.qty : c.rate
newMonthly(c)   = c.unit==="hour" ? c.rate*(1+pct/100)*c.qty : c.rate*(1+pct/100)
delta(c)        = newMonthly-oldMonthly
totalDelta      = Σ delta(c)  (results[accepted|renegotiated]만 반영, lost는 0)
breakEvenLosses = floor(totalDelta / avgDeltaPerClient)   // 이 수만큼 잃어도 총액 불변
annualDelta     = totalDelta * 12
```
- **경계**: `pct` 0~60 클램프, `qty` 0~200, 클라이언트 0~8(무료 3).
- `breakEvenLosses`는 "인상 후 전원 유지 시 총액"에서 "k명 이탈"을 뺀 값이 기존 총액 이상인 최대 k.
- 반올림은 표시에서만. 테스트는 정수 입력으로 고정 케이스 6개.

**화면 5개**

1. **Clients** — "Who do you bill?" / 8행 리스트. label은 기본 "Client A~H"(이름 입력은 선택, 입력해도 저장은 로컬).
2. **Campaign** — 인상률 슬라이더(0~60) + 시행일 + 통지일(D-30 기본) + 미리보기 표(클라이언트별 old→new, Δ). 하단에 `You can lose 2 of 8 clients and still earn more.`
3. **Scripts** — 클라이언트 선택 → 탭 3개: `Email` / `Call` / `Pushback`. 복사 버튼. 템플릿은 `[Client]`·`[new rate]`·`[date]`만 치환.
4. **Track** — 보낸 뒤 `accepted/renegotiated/lost` 토글 → §3-3 영수증 카드 즉시 갱신.
5. **Receipt** — 캔버스 카드 1080×1350 + `Download PNG` + `Share`(Web Share API, 실패 시 복사).

**카피(확정)**

- H1: `Raise your rates without losing the client.`
- Lede: `Eight clients, eight emails, and the math before you hit send.`
- 결과 한 줄: `You can lose 2 of 8 clients and still earn more than today.`
- 팩 버튼: `Get the 12-script pack — $19 once` (상수 `PRICE_URL`이 비면 숨김)

**이벤트**: `raise_start`, `raise_calc`, `script_copy`, `receipt_share`, `pay_click` — 파라미터 없음.

**QA 5개**: ① 클라이언트 0곳일 때 NaN 없음 ② 인상률 60에서 표 깨짐 없음 ③ 영수증에 이름 미포함(기본) ④ `#d=` 공유 링크 왕복 후 동일 숫자 ⑤ 320px에서 표 가로 스크롤 없음(카드형 전환).

**복붙 지시문**: `Monomint.Global/apps/raise-day/에 위 §3-6 스펙대로 정적 앱을 만들어라. calc.js는 window.Raise로 DOM 없이, 테스트 6케이스 통과, 이미지 0장·서버 0·영어. 완료 후 PR.`

---

## 4. 2호 — CancelCoach (해지 방어 리허설)

### 4-1. 컨셉

해지 전화는 **정보 부족**이 아니라 **대화 압박**이다. 상담원은 스크립트로 밀고, 고객은 즉석에서 말한다. CancelCoach는 그 통화를 **미리 6턴 리허설**한다: 내가 낼 숫자(현재가·신규가·경쟁사가·목표가·철수선), 상담원이 할 말 4종, 내가 할 말 6문장, 끝까지 가면 받는 "콜 시트" 1장.

- 영문 키워드: `how to cancel cable and get a discount`, `retention offer script`, `cancel subscription phone script`, `lower my internet bill`
- KO(2단계): 인터넷 해지 방어, 요금 인하 협상

### 4-2. 바이럴 훅

1. **원본 사건이 이미 바이럴이다.** 2014년 AOL 임원 Ryan Block의 컴캐스트 해지 통화 10분이 공개되며 전 세계 기사가 됐다(Ars Technica, 2014-07-19). "해지가 이렇게 힘들다"는 공감은 10년째 유효하다.
2. **승리 인증이 명확하다.** "40% off, 9분, 6문장"은 자랑할 수 있는 숫자다. Bogleheads 포럼에는 해지 예약 후 40% 할인을 받은 절차가 2021년에도 상세히 공유된다.
3. **레딧이 이미 큐레이션한다.** "어떤 이유를 골라야 할인 창이 뜨나"를 사용자들이 크라우드소싱한다(Orbit Money 가이드). 우리는 그 지식을 **대화 트리**로 고정한다.
4. **받는 사람에게 즉시 쓸모** — 카드가 아니라 **콜 시트**를 공유한다. 받은 사람은 내일 전화해서 그대로 읽는다.

### 4-3. 공유 단위

- **Boss-clear card**: `INTERNET · 40% off · 6 lines · 9 min · saved $312/yr`. 제공사 이름은 사용자가 켤 때만(기본 `INTERNET`).
- **Call sheet** (A4 1장, 인쇄): 내 숫자 5개, 6문장, 절대 받지 말 것 3개, 통화 후 확인 4개.

### 4-4. 어디서 돈이 나는가

| 층 | 내용 | 근거 |
| --- | --- | --- |
| 무료 | 리허설 + 콜 시트 + 카드 (전부 무료) | 유입·바이럴. 이 도구는 **무료여야** 공유된다 |
| **$12 플레이북** | 5개 제공사 유형별 확장 트리(12턴), 통화 녹취 요약 템플릿, "요금 인상 통지서에 반박하는 1장", 가계 요금 점검표 | 문서 1장이 $12에 팔리는 시장(§11) |
| 제휴 | 청구서 협상 대행·요금 비교·구독 관리 서비스 | **Rocket Money**: 2026-11-02부터 협상은 Premium+(월 $15)에 포함, 그 전에는 **성공한 절감액 1년치의 35~60%** 를 수수료로 받았다(공식 도움말). "대신 해 주는 데 얼마인가"를 우리가 계산해 보여주고 제휴로 넘긴다 — `확인 필요`(제휴 프로그램 조건) |
| AdSense | 개인금융 RPM이 가장 높은 축(기존 뱅크 인용: US 커머스·비즈니스 RPM $13.78) | 가이드 글 3~5편 |
| 구독(2단계) | 요금 인상 알림 — **서버 필요 → v1 제외** | 원칙 위반 |

**추정**: 이 카테고리는 검색 수요가 계절(요금 인상 시즌·연말)에 몰린다. 무료 도구 + 제휴 클릭 1~3%면 월 $50~200 수준. 플레이북이 더 크게 벌 가능성.

### 4-5. 경쟁·차별화

관찰: Kill the Sub(2026)는 "무엇을 말할지" 3문장을 준다. Orbit Money는 "왜 해지 화면을 끝까지 가야 하는지"를 설명한다. 대행 서비스는 전화를 대신 한다.

추론: 다들 **조언**이고, 조언은 통화 중에 꺼내 보기 어렵다.

차별화:
1. **리허설 모드** — 상담원 말을 탭하면 내 선택지 3개와 각 선택의 결과(할인 창이 닫힌다 / 상담원이 다음 단계로 간다)가 나온다. 조언을 **연습**으로 바꾼다.
2. **내 숫자 5개를 먼저 채운다** — 현재가·신규고객가·경쟁사가·목표가·철수선. 이 5개 없이 전화하는 사람이 대부분이다.
3. **"받지 말 것" 3개를 명시** — 12·24개월 재약정, 프로모션 종료 후 자동 인상, 해지 위약금. 대부분의 손해는 할인보다 이쪽이다.
4. **대행 수수료와 비교** — "이걸 대신 해 주는 서비스는 절감액의 35~60%(2026-11-02 이전 구조)를 가져갔다. 여기서는 0." (역사적 구조임을 명시)

### 4-6. 1페이지 스펙

**경로**: `Monomint.Global/apps/cancel-coach/`

```
index.html
tree.js        window.Cancel — 대화 트리 엔진 (DOM 없음)
data/providers.js  window.CancelData — 5개 유형 + 12턴 확장
app.js
guide.html
style.css
tests/cancel.test.js   트리 도달성·계산
```

**데이터 구조**

```js
provider = {
  id: "internet", label: "Internet / cable", channel: "phone"|"chat"|"app",
  reason: "too expensive",              // 해지 사유 선택지 기본값
  stages: [{
    id, agent: "I can offer you $10 off for 6 months.",
    options: [{ say: "...", next: "s3", effect: "keeps_window_open"|"closes_window"|"escalates" }]
  }],
  redLines: ["12-month contract", "auto-renew at a higher price", "early termination fee"],
  afterCall: ["ask for the offer in writing", "note the promo end date", "set a reminder 1 week before"]
}
```
- 5개 유형: `internet`·`mobile`·`gym`·`streaming`·`software`. 각 4스테이지, 총 20노드 + 공통 3노드(거절·재협상·종료).
- **도달성 테스트**: 모든 노드가 시작에서 도달 가능, dead-end 0, 모든 선택지 `next` 존재.

**계산**

```
savingsYear = (current - target) * 12
agencyFee   = savingsYear * 0.35  // 하한, "historical 35~60%" 표기
```
- `current`·`target`은 사용자 입력. `newCustomerPrice`·`competitor`는 선택(비우면 문장에서 빠진다 — 빈 값으로 문장을 만들지 않는다).

**화면 5개**

1. **Pick** — 5개 카드(전화/채팅/앱 표시).
2. **My numbers** — 5필드 + "목표가를 모르면: 현재가 -20%" 제안 버튼.
3. **Rehearsal** — 채팅형. 상담원 말 → 내 선택지 3개 → 결과 문장. 상단에 턴 카운터(1/6).
4. **Call sheet** — A4 1장 인쇄: 숫자 5, 6문장, 받지 말 것 3, 통화 후 3.
5. **Card** — 1080×1350 PNG.

**카피**
- H1: `The 9-minute call they hope you never make.`
- Lede: `Rehearse the retention call before you dial — with your own numbers, not theirs.`
- 금지 문구: "guaranteed discount", "always works", 제공사 로고.

**이벤트**: `cancel_start`, `rehearse_step`, `sheet_print`, `card_share`, `affiliate_click`.

**QA 5개**: ① 모든 노드 도달성 ② 콜 시트 A4 1장 ③ 숫자 비었을 때 문장에 `$undefined` 없음 ④ 금액 0·음수 방어 ⑤ 320px 채팅 말풍선 넘침 없음.

**복붙 지시문**: `Monomint.Global/apps/cancel-coach/에 §4-6 스펙대로 만들어라. tree.js는 도달성 테스트 통과, 5개 유형×4스테이지, 인쇄 1장, 서버 0·이미지 0·영어. PR로.`

---

## 5. 3호 — Before It's Too Late (부모님·조부모 인터뷰)

### 5-1. 컨셉

부모님께 "그때 이야기 좀 해 주세요"를 못 하는 이유는 관심이 없어서가 아니라 **물을 말을 모르기 때문**이다. 60문항을 관계·나이대에 맞춰 12개로 추리고, 한 화면에 하나씩 띄우고, 답이 짧으면 **되묻는 문장**을 준다. 답은 브라우저에서 녹음되고(업로드 없음), 끝나면 인쇄용 인터뷰 북과 **릴스에 들고 나올 9:16 질문 카드**가 나온다.

- 영문 키워드: `questions to ask your parents`, `questions to ask grandparents`, `record my parents story`, `family interview questions`
- KO: 부모님 인터뷰 질문, 부모님께 물어볼 것

### 5-2. 바이럴 훅 — 증거가 가장 강한 축

1. **포맷이 이미 바이럴이다.** 2024년 한 딸이 틱톡에서 본 질문 목록으로 말기 암인 어머니를 인터뷰한 영상이 **290만 회** 재생됐고(Mamamia, 2024-06-12), 2026년 8월 인스타그램의 "죽기 전에 부모님께 물어볼 것" 릴스는 **110만 회·좋아요 7.68만·참여율 7%**(ViralHooks 기록, 2026-08-20)로 계정 평균의 42.5배를 냈다. 2026년 6월 할머니(90세)에게 "가장 행복했던 때"를 물은 틱톡도 67만 회(Newsweek, 2026-06-27).
2. **공유 단위가 "질문 카드"다.** 크리에이터는 제품을 소개하지 않고 **질문을 들고 카메라 앞에 앉는다**. 우리가 9:16 카드(질문 1개 + 작은 워드마크)를 내보내면, 그 카드가 영상의 소품이 되고 시청자는 "질문 더 주세요"로 들어온다 — 제품 광고보다 전환 경로가 짧다.
3. **감정이 댓글을 만든다.** "이거 우리 엄마한테 물어봐야겠다" · "이미 돌아가셔서 못 물어봤다" — 댓글이 알고리즘을 민다.
4. **시즌이 반복된다** — 어버이날(5월)·추석·크리스마스·생신. 매년 같은 콘텐츠가 다시 돈다.

### 5-3. 공유 단위

- **9:16 질문 카드** (1080×1920 PNG): 큰 질문 1개, 작은 `why this works` 한 줄은 선택, 하단에 작은 워드마크 + `beforetoolate` 해시태그 제안.
- **질문 팩 링크**: 12문항 세트가 URL 해시에 인코딩돼 링크 하나로 전달(서버 0).
- **인터뷰 북 1장 미리보기** (A4): 질문 + 사용자가 적은 답 요약. (녹음 파일은 절대 공유 대상이 아님)

### 5-4. 어디서 돈이 나는가

| 층 | 내용 | 근거 |
| --- | --- | --- |
| 무료 | 60문항 중 12개 세트 + 녹음 + 인쇄 북 + 질문 카드 | 유입·바이럴 |
| **$9 인터뷰 키트(PDF)** | 60문항 전체, 12개 레이아웃, 인터뷰 북 템플릿(A4·레터), 질문 카드 30장, "민감한 질문을 꺼내는 3문장" | 아래 Storyworth 가격이 이 시장의 지불 의사를 증명 |
| 제휴 | **Storyworth**($69 기본 / $99 컬러 / $199 무제한, 1년 주 1문항 + 하드커버 1권) — 1년짜리 깊은 상품으로 넘기는 링크 / 포토북(Mixbook 등) — `확인 필요` | Storyworth 자사 가격 페이지(확인 2026-12-13). 우리는 "이번 주말 1회 인터뷰", 그쪽은 "1년 내내" — 경쟁이 아니라 다음 단계 |
| 인쇄 | POD로 인터뷰 북 1권 주문(2단계) | 제휴 수수료 |
| AdSense | 가이드("부모님께 물어볼 60가지" 장문 글) | 낮은 단가, 보조 |

**추정**: 감정 카테고리는 전환율이 낮고 **선물 시즌에 몰린다**. 5월·12월에 트래픽 3~5배를 가정. 연 $500~1,500 수준이 현실적이며, Storyworth 제휴가 성립하면 1건당 수수료가 팩 판매 1건보다 클 수 있다(`확인 필요`).

### 5-5. 경쟁·차별화

관찰: Storyworth는 "주 1문항 × 1년 + 책"으로 $69~199, 500+ 질문 라이브러리와 전화 녹음(Story Calls)까지 갖췄다. 무료로는 블로그·비영리 자료가 40문항 목록을 뿌린다.

추론: 무료 목록은 **종이**라서 질문이 화면에 없고, 유료 서비스는 **1년을 기다려야** 한다.

차별화:
1. **이번 주말 40분** — 12문항, 1회 인터뷰. "1년"이 아니라 "오늘 저녁".
2. **짧은 답을 되묻는 문장** — 답이 40자 미만이면 "그때 기분이 어땠어요?" 같은 후속 질문이 자동으로 뜬다. 무료 목록에는 없는 것.
3. **녹음이 기기 밖으로 안 나간다** — 부모님 목소리는 가장 민감한 데이터인데, 우리는 업로드하지 않는다(대부분의 AI 서비스와 정반대).
4. **질문 카드가 콘텐츠가 된다** — 도구가 곧 촬영 소품.

### 5-6. 1페이지 스펙

**경로**: `Monomint.Services/apps/before-too-late/` (KO/EN 토글, 기본 KO)

```
index.html
questions.js   window.BeforeData — 60문항 × 6테마
engine.js      window.Before — 선택·되묻기·세트 구성 (DOM 없음)
recorder.js    MediaRecorder 래퍼
app.js
guide.html
style.css
tests/before.test.js
```

**문항 데이터**

```js
q = { id:"child-03", ko:"어릴 때 살던 집은 어떤 집이었어요?", en:"What was the house you grew up in like?",
      theme:"childhood", sensitive:false,
      why:"장소는 기억의 문을 가장 쉽게 연다.",
      follow:{ ko:"그 집에서 가장 좋아했던 자리는?", en:"Which spot in that house did you love most?" } }
```
- 6테마 × 10문항: `childhood`·`love`·`work`·`hardship`·`me`(나 어릴 때)·`legacy`.
- `sensitive:true` 문항(죽음·후회·실수)은 세트에 **최대 2개**, 마지막에 배치.
- 관계 프리셋: `mother`·`father`·`grandmother`·`grandfather`·`in-law`·`mentor` → 테마 가중치(예: 조부모는 `childhood`·`legacy`↑).

**엔진 규칙**
- 세트 = 12문항: 테마별 2개 + 관계 가중치로 나머지 채움, `sensitive` 최대 2.
- 한 화면 1문항, 큰 글씨(최소 28px), "다음"은 답을 적거나 녹음을 멈춘 뒤 활성.
- 답 길이 < 40자 → `follow`를 한 번만 제안.
- 5문항마다 "쉬는 시간" 카드(부모님이 피곤해하시면 여기서 멈추세요).
- 세션 종료 시 자동 다운로드 프롬프트(녹음 파일), 탭 닫기 경고.

**화면 6개**
1. **Setup** — 관계·나이대·언어·"한 번에 몇 문항"(5/12).
2. **Deck** — 질문 카드 1장(진행 3/12), `되묻기` 버튼, `녹음` 버튼.
3. **Record** — 3·2·1 카운트, 레벨 미터, 경과 시간, 정지 → 파일명 `엄마_2026-12-13_child-03.webm`, 즉시 다운로드 제안.
4. **Book** — 인쇄 미리보기(질문 + 메모), A4.
5. **Card** — 9:16 질문 카드 캔버스 export.
6. **Remind** — `.ics` "일요일 19:00, 3문항 더" (RRULE 주 1회 4회).

**카피**
- H1(KO): `지금 물어보세요. 나중에 고마워하게 됩니다.`
- H1(EN): `Ask now. Thank yourself later.`
- Lede: `12 questions, one evening, their own voice. Nothing leaves this browser.`
- 마이크 거부 시: `녹음 없이도 괜찮아요. 답을 적으면 똑같이 책이 됩니다.`

**이벤트**: `before_start`, `question_shown`, `record_saved`, `book_print`, `card_share`, `kit_click`.

**QA 5개**: ① 마이크 거부 → 텍스트 모드 정상 ② iOS Safari에서 MediaRecorder 미지원 감지 시 안내 ③ 5분 녹음 파일 크기 경고 ④ `.ics`가 캘린더에 4회 반복으로 들어감 ⑤ 320px에서 질문 카드 잘림 없음.

**복붙 지시문**: `Monomint.Services/apps/before-too-late/에 §5-6 스펙대로 KO/EN 정적 앱. questions.js 60문항(6테마×10), engine.js 테스트 통과, MediaRecorder 로컬 전용, 인쇄 북 A4 1장/문항, 9:16 카드 export. 서버 0·이미지 0. PR로.`

---

## 6. 4호 — Creator Counter (단가표 + 로우볼 역제안)

### 6-1. 컨셉

1만~10만 팔로워 구간은 **단가표를 만들 줄 모르고, 로우볼을 받아도 반박을 못 한다**. Creator Counter는 두 장면만 다룬다: ① 내 숫자로 단가표 1장(포맷별·사용권 포함) ② 브랜드가 "3개 영상에 $150"이라고 보냈을 때 **앵커·목표·철수선 3개 숫자와 회신 메일**.

- 영문 키워드: `influencer rate card calculator`, `how much to charge for sponsored post`, `brand deal counter offer`, `ugc rate card`
- KO(2단계): 인플루언서 단가, 협찬 단가 계산

### 6-2. 바이럴 훅

1. **단가표는 보내라고 만든 물건이다.** 결과물이 링크 하나면, 크리에이터가 브랜드에게 보낼 때마다 우리 URL이 따라간다 — 사용 자체가 배포.
2. **로우볼 스크린샷 문화.** "브랜드가 3개 영상에 $150을 제안했다"는 캡처가 크리에이터 커뮤니티(X·레딧 r/NewTubers·r/InfluencerMarketing)에서 계속 돈다. 우리가 그 캡처에 **회신 문장**을 붙인다.
3. **숫자 비교가 논쟁을 만든다** — "내 미디언 조회수 기준으로 이건 단가의 1/4"라는 문장은 인용된다.
4. **받는 사람(브랜드)에게도 유용** — 단가표를 받은 브랜드는 "정리돼 있다"고 느낀다. 2차 확산은 크리에이터끼리("이거 써 봐").

### 6-3. 공유 단위

- **단가표 링크** `…#k=`: 로그인 없이 열리는 1장(포맷·단가 범위·사용권·연락). 3개 템플릿(Editorial / Rate Card / Minimal).
- **Counter card** (1080×1350): `OFFER $150 → COUNTER $900 · 3 deliverables · 30-day usage`. 브랜드명 없음.

### 6-4. 어디서 돈이 나는가

| 층 | 내용 | 근거 |
| --- | --- | --- |
| 무료 | 단가표 1개 + 워터마크 없는 공유 링크 + 카운터 1회 | 이 시장은 **무료가 기본값**이다(Beacons·Mysocial 무료 티어) |
| **$9 1회** | 키트 3개(브랜드별), PDF·PNG 내보내기(브랜드 없는 버전), 사용권 계산기 전체, 회신 템플릿 6종 | 경쟁 가격: **airatekit** Day Pass $9.9 / Pro $29.9·월 / Lifetime $99, **ADLiked** Pro $6·월, **Beacons** Creator $10·월, **GetSponsored** Pro $20·월(연 결제) — 1회 $9는 가장 낮은 진입 |
| 제휴 | 인보이스·계약(Bonsai), 스폰서 매칭(Passionfroot·GetSponsored) | 크리에이터가 다음에 여는 도구 |
| 구독(2단계) | 자동 단가 갱신(연동 필요 → **서버 필요, v1 제외**) | 원칙 |

**추정**: 경쟁이 가장 많은 축이라 **가격이 아니라 각도로 이긴다**. 1회 $9 × 월 20~40건 = $180~360. 단, 트래픽 확보가 관건.

### 6-5. 경쟁·차별화 (가장 치열한 축 — 각도를 좁힌다)

관찰: airatekit은 프로필 URL만 넣으면 AI가 단가를 뽑고 9개 언어·PDF·공유 링크를 준다($29.9/월). ADLiked는 수동 입력 라이브 카드($6/월). Beacons는 연동형($10/월). 전부 **구독**이고 **계정**이 필요하다.

추론: 1만 팔로워 크리에이터에게 월 $10~30 구독은 과하다. 그리고 대부분 **팔로워 수**로 단가를 뽑는데, 브랜드가 실제로 보는 것은 **미디언 조회수**다.

차별화:
1. **로그인 없음** — 링크가 곧 제품. 계정을 만들지 않아도 단가표가 영원히 열린다.
2. **미디언 조회수 기준** — 팔로워가 아니라 최근 10개 게시물의 중간값으로 계산. 카드에 "왜 이 숫자인지" 1줄.
3. **사용권·독점 배수** — 30일 사용 +25%, 유료광고(화이트리스트) +50%, 카테고리 독점 30일 +15%. 신인 크리에이터가 가장 많이 당하는 부분(§6-6에 "우리 기본값"으로 명시).
4. **역제안** — 단가표만 주는 도구는 많고, **받은 제안을 반박하는** 도구는 드물다.

### 6-6. 1페이지 스펙

**경로**: `Monomint.Global/apps/creator-rate/`

```
index.html
rate.js     window.CreatorRate — 계산 (DOM 없음)
copy.js     window.CreatorCopy — 회신 템플릿 6종
app.js
guide.html
style.css
tests/rate.test.js
```

**상태**

```js
state = {
  platform:"instagram", followers:18000, medianViews:4200, engagement:3.8,
  niche:"lifestyle", region:"US",
  formats:{ story:true, post:true, reel:true, video:false, ugc:true },
  rights:{ organicDays:30, paidAds:false, exclusivity:false }
}
offer = { total:150, deliverables:3, format:"video", usageDays:0, exclusive:false }
```

**계산 (rate.js)** — 값은 **우리 기본값**이며 화면에 "starting point, not market truth" 고정 문구를 붙인다.

```
base = medianViews * nicheCPM[niche] / 1000 * regionFactor[region]
nicheCPM = { lifestyle: 18, beauty: 22, tech: 28, finance: 35, gaming: 15, food: 16, fitness: 20, parenting: 18 }
regionFactor = { US: 1.0, UK: 0.9, CA: 0.9, AU: 0.9, DE: 0.85, KR: 0.6, other: 0.7 }
formatMult = { story: 0.35, post: 0.6, reel: 1.0, video: 1.4, ugc: 0.8 }
low = base * formatMult * 0.8 ; high = base * formatMult * 1.25
rights: organicDays>0 → +0.25 (30일 기준 선형: days/30*0.25), paidAds → +0.5, exclusivity → +0.15
counter.target  = max(rateHigh(deliverables), offer.total * 1.6)
counter.anchor  = target * 1.3
counter.walkAway= target * 0.85
```
- 모두 반올림은 표시에서만. 범위는 항상 `low ≤ high`.
- `deliverables` 1~10, `medianViews` 0이면 계산 막고 "조회수를 먼저 넣어 주세요".

**화면 5개**
1. **Numbers** — 6필드. "최근 10개 게시물 중간 조회수" 툴팁.
2. **Rates** — 포맷별 표(범위), 사용권 체크 시 재계산.
3. **Card** — 3템플릿 미리보기(인쇄 1장), `#k=` 링크 생성·복사.
4. **Counter** — 제안 입력 → 앵커/목표/철수선 3숫자 + 회신 메일(복사) + "왜 이 숫자인가" 3줄.
5. **Pay** — $9 키트(상수 URL).

**카피**
- H1: `Know your number before the brand says theirs.`
- Lede: `A rate card brands can open without a login — and the counter to a lowball offer.`
- 고지: `These are starting multipliers from our own model, not published market rates.`

**이벤트**: `rate_start`, `rate_calc`, `card_share`, `counter_copy`, `pay_click`.

**QA 5개**: ① `#k=` 왕복 동일 ② 카드 인쇄 1장 ③ 숫자 0·음수 방어 ④ 9개 니치 모두 값 존재(누락 시 기본값) ⑤ 320px 표 카드 전환.

**복붙 지시문**: `Monomint.Global/apps/creator-rate/에 §6-6 스펙대로. rate.js 테스트 6케이스, #k= 공유 왕복, 인쇄 1장, 로그인·서버 0, 영어. PR로.`

---

## 7. 5호 — Invisible Work Receipt (마음 노동 영수증)

### 7-1. 컨셉

집안일은 "설거지"가 아니라 **알아차리고·계획하고·확인하는 일**이다. 36개 항목을 두 사람이 **따로** 체크하고(서로 안 보이게), 6자리 코드로 비교하면 **영수증**이 나온다: 누가 몇 개를 "알아차리고/계획하고/실행하는지", 아무도 책임지지 않는 항목 몇 개, 그리고 **통째로 넘길 5개**.

- 영문 키워드: `mental load checklist`, `invisible labor in relationships`, `fair play cards`, `who does more housework`
- KO: 마음 노동, 가사 분담 체크, 집안일 눈에 안 보이는 일

### 7-2. 바이럴 훅

1. **주제가 이미 베스트셀러다.** Eve Rodsky의 『Fair Play』는 NYT 베스트셀러이고 2023년까지 **25만 부 이상** 팔렸으며, 100장 카드 덱과 다큐멘터리로 확장됐다. 즉 "보이지 않는 노동"은 설명이 필요 없는 대화다.
2. **영수증 포맷이 밈이다.** 계산서·영수증 이미지는 텍스트보다 캡처·공유가 쉽다. 그리고 우리 영수증은 **이름도, 판정도 없다** — "당신이 더 많이 한다"고 찍지 않고 "이 5개는 주인이 없다"고 찍는다. 그래서 싸움의 증거가 아니라 **대화의 입구**로 공유된다.
3. **두 사람이 함께 쓰는 도구** — 한 명이 만들면 상대에게 코드를 보내야 완성된다. 초대가 제품 루프에 박혀 있다.
4. **커뮤니티가 이미 큐레이션한다** — 맘카페·인스타 카드뉴스·레딧 r/Parenting에서 같은 목록이 반복해서 돈다.

### 7-3. 공유 단위

- **Receipt** (1080×1350 PNG, 열감지 영수증 스타일): 항목 수·영역별 분포·"unowned 7"·"top 3 invisible". 이름 없음, % 없음(순위 없음).
- **Compare code** `#p=`: 36비트 마스크 + 선택적 이니셜. 서버 없이 상대 기기에서 복원.

### 7-4. 어디서 돈이 나는가 — 이 축은 지불 증거가 가장 선명하다

| 층 | 내용 | 근거(가격 그대로) |
| --- | --- | --- |
| 무료 | 36항목 1회 점검 + 비교 + 영수증 | 유입 |
| **$6.99~7.49** | 프린터블 팩: 주간 점검표, 인수인계 카드, 기준 카드("다 됐다"의 정의), 30일 리셋 플랜 | **Crushed Between**(Etsy/Gumroad): Invisible Load Inventory **$6.99**, Mental Load Tracker **$7.49**, Household Responsibilities Agreement **$5.99** — 같은 물건이 이미 팔린다 |
| **€2.99~49.99** | (참고 경쟁) 단품 프린터블 €2.99, 워크북 €9.99, PDF 책 €49.99 | **familyfairplay.com** 가격표(확인 2026-12-13) |
| 제휴 | 『Fair Play』 책·카드 덱(Amazon Associates — `확인 필요`), 가사 대행 서비스 | 주제의 원전으로 보내는 것이 자연스럽다 |
| AdSense | 가이드("마음 노동이란 무엇인가" 장문) | 보조 |

**추정**: 국내는 맘카페·인스타 확산이 강하고 결제 단가가 낮다(₩9,900 수준). 해외 프린터블은 객단가 $7 안팎이지만 **재구매·선물**이 없다. 연 $1,000~3,000 수준 추정.

### 7-5. 경쟁·차별화

관찰: 경쟁은 **PDF와 엑셀**이다. Crushed Between은 17개 책임 × 7단계 = 119단계 엑셀, familyfairplay는 36항목 체크리스트 PDF를 €2.99에 판다. Fair Play는 100장 물리 카드.

추론: 종이는 **한 번 쓰고 책상 서랍**으로 간다. 그리고 PDF는 두 사람이 같이 채우기 어렵다.

차별화:
1. **두 기기 비교** — 각자 폰에서 따로 체크하고 코드로 합친다. 종이·엑셀로는 안 되는 것.
2. **판정 없음** — 순위·퍼센트를 만들지 않는다(브랜드 안전 + 공유 가능성). "누가 더 하는가"가 아니라 "무엇이 주인 없는가".
3. **5개 인수인계** — 진단에서 끝나지 않고, 넘길 5개와 그 5개의 "기준 카드"까지 출력.
4. **무료** — €2.99짜리 체크리스트를 무료로 주고, 인쇄·플랜에서 받는다.

### 7-6. 1페이지 스펙

**경로**: `Monomint.Services/apps/invisible-work/` (KO/EN, 기본 KO)

```
index.html
tasks.js     window.InvisibleData — 36항목 × 6영역
audit.js     window.Invisible — 점수·비교·영수증 데이터 (DOM 없음)
app.js
guide.html
style.css
tests/invisible.test.js
```

**항목 데이터**

```js
task = { id:"plan-04", area:"planning",
  ko:"이번 주 저녁 메뉴를 정한다", en:"Decides this week's dinners",
  steps:{ notice:true, plan:true, do:false } }   // 이 항목이 요구하는 단계
```
- 6영역 × 6항목: `planning`(계획)·`remembering`(기억)·`buying`(구매)·`scheduling`(일정)·`emotional`(정서 노동)·`admin`(가족 행정).
- 사용자 체크는 항목별 3택: `내가 알아차림` / `내가 계획함` / `내가 실행함` (복수 선택).

**계산**
```
carried(u) = Σ over tasks: (u.notice?1:0)+(u.plan?1:0)+(u.do?1:0)   // 최대 108
unowned    = tasks where A와 B 모두 0
overlap    = tasks where A와 B 모두 ≥1
rebalance  = 상대가 0이고 내가 3단계 모두 하는 항목 상위 5 (area 균형: 영역당 최대 1)
```
- **퍼센트·순위·"더 많이" 문구 금지.** 영수증에는 개수와 영역 분포만.
- `#p=` 인코딩: 36항목 × 2비트 = 72비트 → base64url. 이니셜은 선택(기본 미포함).

**화면 6개**
1. **Who** — `나 혼자` / `둘이서`.
2. **Check** — 영역별 6항목, 각 3토글. 상단 진행(12/36).
3. **Compare** — 내 코드 복사 → 상대 코드 입력 → 비교.
4. **Receipt** — 영수증(캔버스/프린트): `CARRIED 84 · UNOWNED 7 · OVERLAP 5`, 영역 막대(텍스트+CSS).
5. **Hand over 5** — 5개 + 각 항목의 "기준 카드"(무엇이 '됐다'인지 1문장) + 대화 시작 3문장.
6. **Print** — A4·80mm 영수증 2종.

**카피**
- H1(KO): `집은 아무도 안 보는 일로 돌아갑니다. 세어 봅시다. 비난 없이.`
- H1(EN): `A home runs on work nobody sees. Let's count it — without blame.`
- 금지: "당신이 더 많이 한다", "불공평", 성별 표현, 배우자 비난.

**이벤트**: `iw_start`, `iw_compare`, `receipt_share`, `pack_click`.

**QA 5개**: ① 36×3 토글 상태 유지 ② `#p=` 왕복 동일 ③ 영수증에 이름 미포함(기본) ④ 인쇄 80mm에서 잘림 없음 ⑤ 비교 전에는 영수증 버튼 비활성.

**복붙 지시문**: `Monomint.Services/apps/invisible-work/에 §7-6 스펙대로 KO/EN. tasks.js 36항목, audit.js 테스트, #p= 비교 왕복, 영수증 2종 인쇄, 판정·순위 문구 0. 서버 0·이미지 0. PR로.`

---

## 8. 바이럴 루프 — 5종 공통 설계

### 8-1. 공유물 3원칙

1. **이름 없이 성립** — 기본값이 익명. 켜는 것은 사용자 선택.
2. **받는 사람이 쓸 수 있다** — 카드가 아니라 *도구로 이어지는 물건*(콜 시트·질문·단가표·체크리스트·메일 문장).
3. **자랑과 위로 중 하나** — 숫자 자랑(RaiseDay·CancelCoach·Creator Counter) 또는 위로·공감(Before It's Too Late·Invisible Work). 중간은 안 퍼진다.

### 8-2. 채널별 첫 배포 (쪼꼬 담당)

| 서비스 | 1차 채널 | 콘텐츠 형태 | 주의 |
| --- | --- | --- | --- |
| RaiseDay | r/freelance, X | "8 clients, 7 yes" 숫자 + 템플릿 1문장 | 자기 홍보 금지 규칙 있는 서브레딧은 댓글 답변형으로만 |
| CancelCoach | r/personalfinance, r/Frugal, r/cordcutters | "해지 통화 9분 리허설" + 내 숫자 5개 | 제공사 비방 금지, "결과는 다름" 고지 |
| Before It's Too Late | TikTok/Reels/Shorts, 인스타 | 9:16 질문 카드 1장 = 영상 1편 | 부모님 얼굴·음성은 당사자 동의 없이 쓰지 않는다(우리 콘텐츠도) |
| Creator Counter | r/NewTubers, X 크리에이터 | 로우볼 → 역제안 3숫자 | 브랜드 실명 금지 |
| Invisible Work | 맘카페·인스타 카드뉴스·r/Parenting | 영수증 이미지 + "주인 없는 7개" | 성별 대결 프레임 금지 |

### 8-3. 측정 (첫 30일)

- 앱별: 방문 → 결과 생성률 → 공유 클릭률 → 유료 클릭률. **공유 클릭률이 3% 미만이면 공유물을 다시 설계**한다(광고를 늘리지 않는다).
- 유입원: GA4 `utm_source` 없이 referrer로만(외부 링크에 파라미터를 붙이지 않는다 — 스팸으로 보인다).
- 판정: 2주 내 공유 클릭 30건 미만이면 그 앱은 "개선"이 아니라 **각도 교체** 후보.

---

## 9. 수익화 배선 요약

| 서비스 | 무료 상한 | 유료(가격) | 제휴(확인 상태) | 2단계(서버 필요 → 보류) |
| --- | --- | --- | --- | --- |
| RaiseDay | 3 clients · 1 script | $19 평생 팩 | Bonsai·Wise `확인 필요` | — |
| CancelCoach | 전부 무료 | $12 플레이북 | Rocket Money 등 `확인 필요` | 요금 인상 알림 |
| Before It's Too Late | 12문항·녹음·북 | $9 키트 | Storyworth·포토북 `확인 필요` | 인쇄 주문 |
| Creator Counter | 1 kit · counter 1회 | $9 1회 | Bonsai·Passionfroot `확인 필요` | 자동 갱신 |
| Invisible Work | 36항목·비교·영수증 | $6.99~7.49 팩 | Fair Play(Amazon) `확인 필요` | 주간 리뷰 구독 |

**공통**: 결제 링크는 상수 하나(`PRICE_URL`), 값이 없으면 버튼 미노출. 가격은 Carpe.diem이 바꿀 수 있는 값이며 코드에 하드코딩하지 않는다. 제휴 프로그램 가입·정산은 Carpe.diem 승인 후 진행한다.

---

## 10. 리스크·금지선

| 리스크 | 대응 |
| --- | --- |
| **조언처럼 읽히는 것** (금융·법률·노무) | "추정·참고, 원문 확인" 고지. CancelCoach에 "요금·할인은 제공사 재량" 고정 문구. 세금·법률 계산 없음 |
| **관계 도구가 싸움 도구가 되는 것** | Invisible Work: 판정·순위·성별 프레임 금지, "비난 없이" H1 고정, 비교 전 영수증 비활성 |
| **녹음·개인정보** | 기기 밖 반출 0. 탭 닫기 경고, 자동 다운로드, 클라우드 저장 없음. GA4에 파일명·질문 ID도 보내지 않음 |
| **경쟁사 상표** | 로고·UI 모방 금지. 제공사명은 텍스트(사실적 언급)만. "공식"이라는 표현 금지 |
| **단가·요율 오해** | Creator Counter·RaiseDay: "우리 모델의 시작값" 고지, 범위로 표시, 확정 단가처럼 보이는 단일 숫자 금지 |
| **바이럴 실패** | 광고비를 쓰지 않는다. 2주 지표로 각도 교체(§8-3) |
| **번아웃성 콘텐츠** (부모님 죽음) | 민감 문항 최대 2개·마지막 배치, "쉬는 시간" 카드, "지금 못 하셔도 괜찮습니다" 문구 |

---

## 11. 외부 근거 (확인일 2026-12-13)

**부모님 인터뷰**
- Mamamia, "My mum is terminal so I'm asking her this list of questions before it's too late", 2024-06-12 — 틱톡 질문 목록에서 시작, 영상 290만 회. https://www.mamamia.com.au/questions-to-ask-your-parents/
- ViralHooks DB, `@youchoosepodcast` "Asking parents questions before death", 2026-08-20 — 인스타 110만 회·좋아요 76.8K·참여율 7%·계정 평균 42.5배. https://viralhooks.org/database/39780-asking-parents-questions-before-death/
- Newsweek, "Woman Asks Grandma, 90, About Happiest Memory", 2026-06-27 — 틱톡 67만 회. https://www.newsweek.com/woman-asks-grandma-90-about-happiest-memory-unprepared-for-her-response-12108933
- Storyworth 요금: Basic $69 / Color $99 / Unlimited $199, 500+ 질문, Story Calls, 하드커버 1권 포함 — https://welcome.storyworth.com/frequently-asked-questions

**마음 노동**
- Fair Play: NYT 베스트셀러, 2023년까지 25만 부 이상, 100장 카드 덱·다큐멘터리 — https://fairplaydeck.com/
- Crushed Between 판매가: Invisible Load Inventory $6.99 / Mental Load Tracker $7.49 / Household Responsibilities Agreement $5.99 — https://crushedbetween.com/products
- Family Fair Play 판매가: PDF 책 €49.99, 워크북 €9.99, 단품 프린터블 €2.99 — https://www.familyfairplay.com/en/mental-load-book.html

**해지 방어**
- Ars Technica, "A guide to winning the customer service cancellation phone battle", 2014-07-19 — 컴캐스트 해지 통화 10분 바이럴. https://arstechnica.com/information-technology/2014/07/a-guide-to-winning-the-customer-service-cancellation-phone-battle/
- Bogleheads 포럼, "Cox Retention Department", 2019~2021 — 해지 예약 후 40% 할인 적용 사례. https://www.bogleheads.org/forum/viewtopic.php?t=276962
- Rocket Money 도움말, "Bill Negotiation charge explained", 2026-11-02 — 2026-11-02 이전 **성공 절감액 1년치의 35~60%** 수수료; 이후 Premium+(월 $15) 포함. https://help.rocketmoney.com/en/articles/9744474-bill-negotiation-charge-explained
- Orbit Money, "Subscriptions That Offer Discounts When You Cancel" — 해지 사유 'too expensive' 선택이 할인 창의 방아쇠, 레딧 크라우드소싱. https://orbitmoney.io/deals/blog/subscription-cancellation-discounts

**프리랜서 단가**
- Margins Co, "The Rate Increase Conversation Kit" — **$24**, 19개 파일, Gumroad 판매 중. https://marginsco.gumroad.com/l/ccltt
- FreelanceRateIQ, "Freelance Rate Increase Letter Template" — 3단계 스크립트 + 이의 응답. https://freelancerateiq.com/templates/freelance-rate-increase-letter
- Clodou, "How to Tell Clients About a Rate Increase (6 Email Templates)", 2026-11-07 — 통지 30~60일, 진행 중 프로젝트 예외. https://clodou.com/blog/how-to-tell-clients-about-a-rate-increase

**크리에이터 단가**
- airatekit 요금: Free / Day Pass $9.9 / Pro $29.9·월 또는 $79·년 / Lifetime $99, 9개 언어. https://airatekit.com/
- ADLiked 요금: Free / Pro $6·월 / Duo $10·월. https://adliked.com/
- Beacons 요금: Creator $10·월($100·년), Creator Plus $30·월 (QKAP 정리, 2026-10-17). https://qkap.app/blog/best-media-kit-tools-for-creators
- GetSponsored 요금: Pro $20·월(연 결제 $240), 월 결제 $29. https://getsponsored.io/pricing

**광고 단가**: 기존 아이디어 뱅크(2026-12-13) 인용 — US 커머스·비즈니스 RPM $13.78, 금융·법률 $15 안팎(DataForSEO 기반, 2026-11-17). 이 문서는 새로 조사하지 않고 그 값을 그대로 인용한다.

---

## 12. 권장 순서와 다음 행동

**순서 (근거: 바이럴 증거 강도 × 개발 난이도 × 계절)**

1. **Before It's Too Late** (2일) — 바이럴 증거가 가장 강하고(290만·110만), 서버 0, 12월·5월 시즌. 첫 카드 3장을 쪼꼬가 바로 만들 수 있다.
2. **CancelCoach** (1~2일) — 가장 빨리 서고, 무료라 공유 장벽이 없고, 금융 RPM이 높다.
3. **RaiseDay** (2일) — 결제 의사 증거($24 키트)가 가장 직접적이고 Studio 업셀로 이어진다.
4. **Invisible Work** (2일) — 지불 증거 선명($6.99~7.49), 단 두 사람 사용이라 확산 속도는 느리다.
5. **Creator Counter** (3일) — 시장은 가장 크지만 경쟁도 가장 많아, 앞의 4개 지표를 본 뒤 각도를 확정한다.

**Carpe.diem 결정 필요**

1. 다섯 개를 **동시에** 소피·쪼꼬에 넣을지, 위 순서대로 2개씩 넣을지.
2. 유료 팩 가격($19·$12·$9·$9·$6.99) 확정 — 이 문서는 제안값이다.
3. 결제 수단(Paddle/Polar, Studio PRD D4와 동일)과 제휴 프로그램 가입 시점.

**꼬망(다음 회차)**: 결정된 1건의 **문항·템플릿·대화 트리 JSON**을 먼저 작성해 쪼꼬에 전달하고, 소피에는 §5·§4의 복붙 지시문을 그대로 넘긴다.

---

## 부록 A — 복붙 지시문 5줄

```
1) Monomint.Services/apps/before-too-late/ — §5-6 스펙. 60문항·12문항 세트·되묻기·MediaRecorder 로컬·인쇄 북·9:16 카드·.ics. KO/EN. 서버0·이미지0. 테스트 통과 후 PR.
2) Monomint.Global/apps/cancel-coach/ — §4-6 스펙. 5유형×4스테이지 트리·도달성 테스트·콜시트 A4·보스클리어 카드. 영어. 서버0. PR.
3) Monomint.Global/apps/raise-day/ — §3-6 스펙. calc.js(brake-even 포함)·템플릿 12종·영수증 PNG·추적. 영어. 서버0. PR.
4) Monomint.Services/apps/invisible-work/ — §7-6 스펙. 36항목×3단계·#p= 두 기기 비교·영수증 2종·인수인계 5개. KO/EN. 판정 문구 0. PR.
5) Monomint.Global/apps/creator-rate/ — §6-6 스펙. 미디언 조회수 기준 단가·사용권 배수·역제안 3숫자·#k= 링크. 영어. 서버0. PR.
```

## 부록 B — 이 문서가 만들지 않은 것

- 코드·화면 시안·이미지: 만들지 않았다. 이 문서는 사양이고, 구현은 소피 PR로 한다.
- 새 저장소: 만들지 않았다. 다섯 개 모두 **기존 저장소의 하위 경로**다(`Monomint.Global` 3, `Monomint.Services` 2).
- 루트 허브 카드·뮤즈 브릿지: 앱이 라이브가 된 뒤 별도 회차에서 12→17로 맞춘다(지금은 손대지 않는다).
