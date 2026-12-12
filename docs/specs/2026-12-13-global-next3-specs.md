# Monomint.Global 4~6호 구현 스펙 — Invoice·VisaSnap·FeeProof

- 작성: 2026-12-13 · 꼬망(피클) · **Draft v1.0 / 구현 착수용**
- 대상 저장소: `Monomint-Lab/Monomint.Global` (정적 HTML/CSS/JS, 빌드 없음, 서버 없음)
- 읽는 사람: 🌸 소피2·소피3(구현) · 🐹 햄찌(리뷰·CI) · 꼬망(총괄) · Carpe.diem(결정)
- 참고: `Monomint.Global/CLAUDE.md` · `Monomint.Global/docs/PLAN.md` · `Monomint.Global/apps/freelance-tax/`(1호 구현) · `docs/specs/2026-12-13-monomint-studio-prd.md`(Studio PRD)
- 이 문서의 지위: **표시 없는 서술은 이 문서가 정한 사양**이다. 근거를 아직 못 찾았거나 사람이 정해야 하는 것은 **`확인 필요`**로 표시했다. 수수료·규격 수치는 전부 **확인일과 공식 출처**를 함께 적었고, 출처가 없는 값은 상수로 넣지 않고 사용자 입력 필드로 둔다.

---

## 0. 30초 요약

| # | 앱 | 경로 | 한 줄 | 수익화 | 분량 | 예상 버전 |
| --- | --- | --- | --- | --- | --- | --- |
| 4 | **Invoice & Scope-Aligned Quote** | `apps/invoice/` | 프리랜서가 인보이스·견적서를 브라우저에서 만들고 인쇄 PDF로 보낸다. 견적서에는 "포함/불포함" 스코프가 인쇄된다 | 무료 SEO → `MonoMint Studio` 업셀(스코프 추적·승인·링크) | 2일 | v0.6.0 |
| 5 | **VisaSnap** | `apps/visa-photo/` | 여권·비자 사진을 **업로드 없이** 브라우저에서 규격 검사·크롭·JPG 생성. 국가 프리셋 6종 | 단건 판매 훅($7.99, 결제 링크는 Carpe.diem 결정) + 인화 제휴 | 3일 | v0.7.0 |
| 6 | **FeeProof** | `apps/marketplace-fees/` | Etsy·Gumroad·Upwork·Fiverr·Paddle 수수료를 공식 출처와 함께 계산하고, 목표 순수익에서 판가를 역산한다 | 애드센스(고단가 커머스) + 셀러툴 제휴 | 2일 | v0.8.0 |

**왜 이 셋인가**: 4호는 1·2호(세금·W-2 비교)로 들어온 프리랜서를 "문서를 보내는 순간"에 붙잡아 Studio로 넘기는 다리다. 5호는 이미 사진관에 돈을 내는 시장을 대체하고 서버가 0이며, 6호는 수수료 인상·가격 인상 시점마다 검색되는 반복 수요다. 셋 다 **정적·localStorage·서버 0**이라 1/9 이후 유지비가 0원이다.

**바로 할 수 있는 일**: 문서 맨 끝 **부록 A의 3줄**을 소피 창에 그대로 붙여넣으면 세 앱이 동시에 시작된다.

---

## 1. 공통 규칙 (셋 다 해당)

### 1-1. 저장소 현재 상태 (2026-12-13 01:50 기준)

| 항목 | 상태 |
| --- | --- |
| 1호 `apps/freelance-tax/` | v0.3.0 라이브(main). `calc.js` + `app.js` + `guide.html` + 자체 `style.css`, 테스트 3종, CI 3단계 |
| 2호 W-2 vs 1099 | PR #2 (v0.4.0) 리베이스·검증 중 |
| 3호 AI/SaaS ROI | 소피2가 이어서 착수 |
| 버전 | **머지 시점의 다음 빈 번호를 쓴다.** 이 문서의 v0.6/0.7/0.8은 예시다 |
| 호스팅 | 저장소 private, Pages 미활성 → `--live` 검증 불가. **공개 전환은 Carpe.diem** |
| 법적 페이지 | `privacy.html`·`terms.html` **없음**(CLAUDE.md에 미결로 적혀 있음). 애드센스가 실제로 뜨기 전에 필요 |

### 1-2. 새 앱 파일 레이아웃 (공통)

```
apps/<slug>/
  index.html      화면 (영어 단일 언어)
  calc.js         계산·검사 코어 — DOM 없음, 브라우저(window.X)·Node(module.exports) 공용
  app.js          입력·렌더·저장·복사·다운로드
  guide.html      장문 영어 가이드 + FAQ + FAQPage JSON-LD
  style.css       페이지 고유 규칙만 (공통은 assets/global.css)
assets/global.css 공통 토큰·컴포넌트 (아래 1-3에서 1회 추출)
tests/<slug>.test.js       코어 회귀 (node, exit 0 = PASS)
tests/<slug>-guide.test.js 가이드 수치·FAQ/JSON-LD 일치
```

코어 파일명은 앱마다 하나로 고정한다: 4호 `calc.js`(window.`Invoice`), 5호 `spec.js`(window.`Visa`), 6호 `fees.js`(window.`Fees`).

**`assets/global.css`를 새로 만드는 이유**: 같은 골격(상단바·hero·카드·필드·결과·면책)을 세 번 복사하면 색·간격이 갈라진다. `apps/freelance-tax/style.css`에서 **토큰 + 공용 컴포넌트만** 그대로 옮겨 `assets/global.css`로 만들고, **1호 파일은 건드리지 않는다**(Surgical Changes). 1호 마이그레이션은 별도 회차.

### 1-3. 절대 규칙 (위반 시 PR 반려)

1. 빌드 없음. `npm`은 테스트용 jsdom·Playwright만. 프레임워크·번들러·PDF 라이브러리(jsPDF·html2pdf 등) 금지. **PDF는 브라우저 인쇄만.**
2. 이미지 파일 0장. 아이콘·차트·워터마크는 **CSS·인라인 SVG**. 캔버스로 그리는 출력물(사진·공유 카드)은 사용자 브라우저에서 생성하는 결과물이므로 허용.
3. 서버·로그인·결제 키 없음. 외부 요청은 GA4·AdSense 로더뿐.
4. 비밀키·`.env` 커밋 금지. 결제는 **URL 상수 하나**로만 연결하고, 값이 비면 버튼을 숨긴다.
5. 영어 단일 언어. 화면·가이드·주석의 사용자 문구는 영어, 문서(이 파일)·커밋은 한국어.
6. `main` 직접 푸시 금지(CI 100% 통과 시 예외). 브랜치 `feat/<slug>` + PR.
7. canonical은 `https://monomint-lab.github.io/Monomint.Global/apps/<slug>/`.
8. GA4 `G-SLP33NQ8TS`, AdSense `ca-pub-4329093663684341` 메타·로더를 새 페이지에도 넣는다.
9. **입력값·금액·이름·사진은 절대 GA4로 보내지 않는다.** 이벤트는 이름만.
10. 광고 슬롯은 **고정 높이**로 결과·미리보기 카드 **밖**에만. (CLS)

### 1-4. 화면 골격 (1호와 동일)

```
[상단바] 브랜드 + 버전 pill
[hero]  eyebrow(예: "Freelancers · 2027") / H1 / lede 1~2문장
[도구]  카드: 입력 → 결과(aria-live="polite") → 액션 3개(복사·저장·초기화)
[광고]  고정 높이 .ad-slot (승인 전 빈 상태)
[설명]  "How this works" 3문단 + 가이드 링크
[면책]  1문단 (세금·법률·비자·수수료 공통: 추정·참고, 원문 확인)
[푸터]  MonoMint · by Carpe.diem · Runs in your browser — nothing is uploaded.
```

모바일 우선: 390px에서 스크롤 1열, 320px에서 가로 스크롤 0, 1280px에서 2열(입력|결과). 터치 타깃 44px, 본문 대비 4.5:1 이상, `prefers-reduced-motion` 존중.

### 1-5. 검증 (푸시 전 전부 통과)

```bash
node tests/calc.test.js            # 1호 (기존)
node tests/guide.test.js
node tests/invoice.test.js         # 4호 신규
node tests/invoice-guide.test.js
node tests/visa-photo.test.js      # 5호 신규
node tests/visa-photo-guide.test.js
node tests/fees.test.js            # 6호 신규
node tests/fees-guide.test.js
npx playwright install chromium
node tests/browser.test.js         # PAGES 9개로 확장 (아래)
```

`tests/browser.test.js`의 `PAGES`를 다음으로 확장한다 — 각 페이지 390/320/1280, 콘솔 에러 0, 가로 스크롤 0, 탭 44px:

```js
const PAGES = [
  '/', '/apps/freelance-tax/', '/apps/freelance-tax/guide.html',
  '/apps/invoice/', '/apps/invoice/guide.html',
  '/apps/visa-photo/', '/apps/visa-photo/guide.html',
  '/apps/marketplace-fees/', '/apps/marketplace-fees/guide.html',
];
```

CI(`.github/workflows/ci.yml`)에 세 테스트 쌍을 같은 커밋에서 추가한다.

### 1-6. 성능·접근성 예산

| 항목 | 기준 |
| --- | --- |
| 초기 JS(gzip) | 앱당 30KB 이하 |
| 외부 요청 | GA4·AdSense 외 0 (폰트·CDN·아이콘 금지) |
| LCP(모바일 4G) | 2.0s 이하 |
| CLS | 0.05 이하 |
| 접근성 | axe 치명·심각 0, 모든 입력 label 연결, 결과 `aria-live="polite"` |
| 키보드 | 사진 정렬 핸들·탭·모달 전부 키보드 조작 가능 |

### 1-7. GA4 이벤트 (파라미터 금지)

| 앱 | 이벤트 |
| --- | --- |
| 4호 | `inv_start`, `inv_quote_mode`, `inv_print`, `inv_save`, `inv_json_export`, `inv_json_import`, `inv_studio_click` |
| 5호 | `vs_start`, `vs_upload`, `vs_preset`, `vs_check`, `vs_download`, `vs_sheet`, `vs_checkout_click`, `vs_partner_click` |
| 6호 | `fp_start`, `fp_platform`, `fp_calc`, `fp_reverse`, `fp_compare`, `fp_csv`, `fp_png`, `fp_changelog` |

이벤트 이름에 금액·국가·플랫폼명을 **파라미터로 싣지 않는다**(플랫폼명은 이벤트명 분기가 아니라 화면 상태로만).

### 1-8. 프라이버시 원칙

- 저장은 `localStorage` 한 곳: `monomint.global.invoice.v1`, `monomint.global.visa.v1`, `monomint.global.fees.v1`.
- **인보이스·견적서 공유 링크를 만들지 않는다.** 클라이언트 이름·금액이 URL 해시·브라우저 기록·리퍼러에 남기 때문이다. 문서 공유는 인쇄 PDF 또는 JSON 파일로만. (Studio가 링크 공유를 유료로 제공하는 이유이기도 하다.)
- 사진은 `File`→`ImageBitmap`→`<canvas>`로만 다루고 어디에도 전송·저장하지 않는다. `localStorage`에도 넣지 않는다(새로고침하면 사라진다 — 화면에 그렇게 적는다).
- 삭제: "Delete everything" 버튼이 자기 `localStorage` 키만 지운다.

### 1-9. 카피 톤

짧은 문장, 동사로 시작, 과장 금지("revolutionary"·"10x" 금지). 숫자는 구체적으로. "보장·승인·확정" 금지. AI가 판단한다고 쓰지 않는다. 도구가 못 하는 일은 화면에 그대로 적는다(1호의 "Known simplifications" 방식).

---

## 2. Global #4 — Freelance Invoice & Scope-Aligned Quote Generator

### 2-1. 포지셔닝 — Studio와의 경계 (가장 중요한 결정)

`MonoMint Studio`(유료 SaaS)에도 제안서·스코프·인보이스가 있다. 같은 것을 두 번 만들면 유입만 나뉘고 전환은 사라진다. 경계를 이렇게 긋는다.

| | Global #4 (무료·정적) | MonoMint Studio (유료) |
| --- | --- | --- |
| 목적 | **한 장을 예쁘게 만들어 인쇄·PDF로 보낸다** | **보낸 뒤를 관리한다** |
| 계정 | 없음 | 있음 |
| 저장 | 브라우저(localStorage) | 클라우드 |
| 클라이언트 링크 | 없음(프라이버시상 의도적) | 있음, 읽음 확인 |
| 수락·승인 | 없음(회신으로 수락) | 원클릭 수락 기록 |
| 스코프 | 견적서에 "포함/불포함"을 **인쇄** | 변경 요청 판정·변경 지시서 |
| 인보이스 | 라인·세금·예치금·인쇄 | 승인된 변경 자동 합산·리마인더·CSV |
| 가격 | $0 | $9/월 |
| CTA | "Sending this? Track it in Studio →" | — |

**규칙**: 4호는 링크 공유·클라이언트 승인·다중 클라이언트 관리·리마인더 자동화를 **만들지 않는다**. Studio CTA는 **결과 카드와 가이드에만** 두고 **인쇄물에는 넣지 않는다**(클라이언트가 보는 문서에 우리 광고를 실으면 전문성이 깎인다 — §2-9).

### 2-2. 화면 흐름

```
탭: [Invoice]  [Quote]                      ← 같은 데이터, 인쇄 레이아웃만 다름
좌: 입력 폼(아코디언 4묶음: Your business / Client / Items & money / Terms & scope)
우: 실시간 미리보기(A4/Letter 비율 문서)
하단 고정 dock: [Print / Save as PDF]  [Save draft]  [New]
보조: [Export JSON] [Import JSON] [Delete everything]
```

- 입력 변경 → **120ms 디바운스** 후 미리보기 갱신. 입력 DOM은 다시 그리지 않는다(포커스 유지).
- 미리보기는 `textContent`로만 값을 넣는다. **`innerHTML` 금지**(클라이언트 이름에 HTML이 들어와도 문자로 보인다).
- 900px 미만: 미리보기는 "Preview" 토글로 전체 화면 시트. 인쇄는 항상 미리보기 내용만.

### 2-3. 입력 필드 (Invoice 공통)

| 묶음 | 필드 | 타입·기본값 | 검증·규칙 |
| --- | --- | --- | --- |
| Your business | `fromName` | text, "" | 필수. 인쇄 시 없으면 "Your name" |
| | `fromBusiness` | text, "" | 선택(상호) |
| | `fromEmail`, `fromAddress` | email / textarea | 이메일 형식(없어도 저장 가능, 인쇄엔 생략) |
| | `fromTaxId` | text, "" | 선택. 라벨을 `taxIdLabel`로(기본 "Tax ID") |
| Client | `toName` | text, "" | 필수 |
| | `toCompany`, `toEmail`, `toAddress` | text/textarea | 선택 |
| Document | `kind` | tab `invoice`\|`quote` | 탭 전환이 인쇄 제목·번호 접두·CTA를 바꾼다 |
| | `number` | auto `INV-2026-0001` | 직접 수정 가능. 패턴 `/^(INV\|Q)-\d{4}-\d{4}$/` 아니면 경고만 |
| | `issueDate` | 오늘(로컬) | `YYYY-MM-DD` |
| | `dueDate` | issue + `netDays` | `dueDate >= issueDate` 위반 시 오류 |
| | `netDays` | select 7/14/30/45, 기본 14 | 변경하면 `dueDate` 재계산 |
| | `currency` | select USD/EUR/GBP/CAD/AUD/KRW/JPY, 기본 USD | 소수 자릿수는 통화가 결정(§2-5) |
| Items | `items[]` | 행 추가/삭제/드래그 정렬, 기본 1행 | `desc` 필수(비면 미리보기에서 흐린 안내), `qty` 0.01~9999, `price` 0 이상 |
| | `items[].taxable` | 체크, 기본 true | 세금 모드가 `added`/`included`일 때만 의미 |
| Money | `discountMode` | none/pct/amount, 기본 none | pct 0~100, amount ≤ 소계 |
| | `taxMode` | none/added/included, 기본 none | 기본 세율 없음(국가별로 다름) |
| | `taxPct`, `taxLabel` | 0 / "Tax" | 0~40%, 라벨 예: VAT·GST·Sales tax |
| | `depositPct` | 0~100, 기본 0 | 0이면 예치금 줄 숨김 |
| Terms | `notes` | textarea | 인쇄됨 |
| | `terms` | textarea, 기본 "Payment due within {netDays} days of the invoice date." | 인쇄됨 |
| | `payTo` | textarea, "" | "Bank transfer — IBAN …" 자유 입력. **계좌번호는 저장 전 경고 1줄**: "Saved only in this browser." |
| | `showCredit` | 체크, 기본 true | 문서 하단 `Prepared with MonoMint Global` 1줄. 끄면 인쇄물에 브랜드 문구가 없다(클라이언트-facing 문서라 끌 수 있어야 한다) |
| Scope (Quote만) | `included[]` | 칩 프리셋 + 자유 입력 | 기본 4개 프리셋(§2-8) |
| | `notIncluded[]` | 칩 프리셋 + 자유 입력 | 기본 5개 프리셋 |
| | `revisions` | number, 기본 2 | 0~10 |
| | `extraRate` | 금액, 0 | 0이면 문장 생략 |
| | `scopeClause` | 체크, 기본 true | 체크 시 고정 문장 인쇄(§2-8) |

검증은 **저장을 막지 않는다**. 오류는 해당 필드 테두리 + 미리보기 상단 1줄로 표시하고, 인쇄 버튼만 비활성화한다(이유: 반쯤 쓴 초안을 잃지 않게).

### 2-4. 데이터 모델·저장

```js
// localStorage key: monomint.global.invoice.v1
{
  version: 1,
  activeId: 'doc_1734...',
  docs: [ /* 최대 20개, updatedAt 내림차순 */ ],
  seq: { '2026': { invoice: 3, quote: 1 } }
}

// docs[i]
{
  id: 'doc_' + Date.now().toString(36),
  kind: 'invoice',                       // 'invoice' | 'quote'
  number: 'INV-2026-0003',
  issueDate: '2026-12-13', dueDate: '2026-12-27', netDays: 14,
  currency: 'USD',
  from: { name, business, email, address, taxId, taxIdLabel },
  to:   { name, company, email, address },
  items: [{ desc, qty: 1, price: 150000, taxable: true }],   // price는 통화 최소단위 정수
  discount: { mode: 'none', value: 0 },
  tax: { mode: 'none', pct: 0, label: 'Tax' },
  depositPct: 0,
  notes: '', terms: '', payTo: '', showCredit: true,
  scope: { included: [], notIncluded: [], revisions: 2, extraRate: 0, clause: true },
  meta: { createdAt, updatedAt }
}
```

- **금액은 전부 정수 최소단위**(USD 1달러 = 100). 부동소수 금지. 입력 문자열 → 최소단위 변환은 `toMinor(str, currency)` 하나만 쓴다.
- 저장 시점: 입력 300ms 디바운스 + `visibilitychange`(hidden) + 인쇄 직전. 저장 실패(용량 초과)하면 "Couldn't save locally — export JSON" 안내.
- 20개 초과: 가장 오래된 것 삭제 **전에** 확인 1회. 삭제 시 `seq`는 유지(번호 재사용 방지).
- 마이그레이션: `version` 없거나 0이면 기본값으로 채워 v1로 올린다(테스트 대상).
- "New"는 현재 문서를 저장한 뒤 새 번호를 발급한다. 번호 연도는 `issueDate`의 연도.

### 2-5. 계산 규칙 (`calc.js`, 순수 함수)

```js
// apps/invoice/calc.js — 1호 calc.js와 같은 봉투 패턴
//   (function (root) { ... root.Invoice = API; })(typeof window !== 'undefined' ? window : this);
//   if (typeof module !== 'undefined') module.exports = API;
// @typedef {{subtotal:number, discount:number, base:number, tax:number,
//            total:number, deposit:number, balance:number, ratePct:number}} Totals
Invoice.totals(doc) -> Totals
Invoice.addDays('2026-12-13', 14) -> '2026-12-27'
Invoice.toMinor('1,234.56', 'USD') -> 123456
Invoice.format(123456, 'USD', 'en-US') -> '$1,234.56'
Invoice.nextNumber('invoice', '2026', seq) -> { number: 'INV-2026-0004', seq }
Invoice.validate(doc) -> [{ field, code, message }]
Invoice.save(storageLike, state) -> { ok: true } | { ok: false, code }
```

**알고리즘 (반올림은 전부 half-up, 음수는 0으로 클램프)**

```
subtotal = Σ halfUp(qty × price)                 // taxable 여부와 무관하게 소계에 포함
discount = mode==='pct' ? halfUp(subtotal × v/100)
         : mode==='amount' ? min(v, subtotal) : 0
base = subtotal − discount
tax:
  'none'     → 0,                       total = base
  'added'    → halfUp(base × pct/100),  total = base + tax
  'included' → halfUp(base × pct/(100+pct)), total = base
deposit = halfUp(total × depositPct/100)
balance = total − deposit
```

- **세금 모드는 셋 다 필요하다**: 미국은 `added`(판매세를 위에 더함), EU·영국은 `included`(표시가에 포함), 면세·비과세는 `none`. 앱은 **어느 쪽이 맞는지 판단하지 않는다** — 인쇄 하단 고정 문구: "Tax treatment is your responsibility; this tool only multiplies the rate you enter."
- 세금 과세 대상: `items[].taxable`만 합산해 `taxableBase`를 따로 계산하고, 화면에 "Taxable $X of $Y"를 보여 준다(전체 과세가 아닐 때만).
- `qty`는 소수 2자리 허용(시간 청구 1.5h). `qty × price`는 **행마다** 반올림하고 그 합을 쓴다(합계 후 반올림과 1센트 달라질 수 있음 — 행별이 회계 관행).
- 통화 소수 자릿수: `USD/EUR/GBP/CAD/AUD = 2`, `KRW/JPY = 0`. `Intl.NumberFormat`이 처리하되, 내부 값은 항상 최소단위 정수라 JPY는 "엔 단위 정수"가 된다. **KRW를 2자리로 반올림해 저장하지 않는다.**
- 음수·NaN 방어: 모든 입력은 `Number.isFinite` 검사 후 0으로 클램프. `qty` 0인 행은 합계에서 빠지지만 인쇄에는 남기지 않는다(빈 행 자동 숨김).
- 인쇄에는 **할인·세금·예치금 줄을 값이 0이면 숨긴다**(빈 줄로 보이지 않게).

### 2-6. 미리보기·인쇄 PDF (`@media print`, 라이브러리 0)

**문서 레이아웃 (인쇄 1장 기준, 폭 178mm)**

```
┌──────────────────────────────────────────────┐
│ [INVOICE]            Logo text (fromName)    │  좌: 문서 종류·번호 / 우: 보낸 사람
│ INV-2026-0003                                │
│                                              │
│ Bill to                    Issue   2026-12-13 │
│ Acme Inc.                  Due     2026-12-27 │
│ accounts@acme.com          Terms   Net 14     │
│                                              │
│ Description              Qty    Rate    Amount│
│ ────────────────────────────────────────────  │
│ Website redesign          1   $1,500   $1,500 │
│ Extra page                3     $250     $750 │
│ ────────────────────────────────────────────  │
│                        Subtotal     $2,250.00 │
│                        Tax 10%        $225.00 │
│                        Total        $2,475.00 │
│                        Deposit 50%  $1,237.50 │
│                        Balance due  $1,237.50 │
│                                              │
│ Payment: Bank transfer — …                    │
│ Notes: …                                      │
│ Terms: Payment due within 14 days …           │
│                       Prepared with MonoMint │  ← showCredit일 때만 (끄기 가능)
└──────────────────────────────────────────────┘
```

- 문서 하단 브랜드 1줄은 **기본 켜짐·끄기 가능**한 크레디트다. 인쇄물은 클라이언트가 보는 문서이므로 `showCredit`을 끄면 완전히 사라져야 한다(가짜 워터마크·로고 강제 없음). 값은 `.doc-credit` DOM 노드로 렌더하고 `html[data-credit]`로 켜고 끈다(미리보기와 인쇄가 같아야 하므로 `::after` 금지).

- 견적서는 제목 `QUOTE`, `Due` 대신 `Valid until`(issue + 14일), 하단에 **Included / Not included 2단 블록**(§2-8), 그리고 `Total` 아래 "This quote is not an invoice." 1줄.
- **A4/Letter를 강제하지 않는다.** `@page { margin: 14mm 14mm 16mm; }`만 두고 `size`는 생략 → 사용자가 인쇄 대화상자에서 고른 용지(Letter/A4)를 그대로 쓴다. 본문 폭 178mm는 둘 다에 들어간다(Letter 216−28=188, A4 210−28=182).
- 긴 문서: 라인 표는 `<table>` + `<thead>`를 써서 페이지가 넘어가도 **헤더 행이 반복**된다. `.terms`, `.pay`, `.totals`는 `break-inside: avoid`. 12행 초과 시 미리보기 상단에 "Compact" 토글(행 높이 6.5mm→5mm, 폰트 11px→10px).

```css
/* 용지 크기는 강제하지 않는다 — 인쇄 대화상자에서 고른 Letter/A4를 그대로 쓴다 */
@page { margin: 14mm 14mm 16mm; }

@media print {
  html, body { background: #fff !important; color: #111 !important; }
  .app-chrome, .tabs, .form, .dock, .ad-slot, .mm-bar, .mm-foot, .toast, .cta { display: none !important; }
  .doc { width: 178mm; max-width: none; margin: 0; border: 0; box-shadow: none; border-radius: 0; }
  .doc, .doc * { color: #111 !important; border-color: #d8d8d8 !important; }
  .doc .accent { background: #111 !important; }        /* 민트는 인쇄에서 먹색 */
  thead { display: table-header-group; }
  tr, .totals, .terms, .pay, .scope-block { break-inside: avoid; }
  a { color: inherit; text-decoration: none; }
  .doc-credit { display: block; margin-top: 6mm; font-size: 8pt; color: #777; }
}

/* 크레디트는 미리보기와 인쇄가 같아야 하므로 ::after가 아니라 실제 DOM 노드로 그린다. */
.doc-credit { margin-top: 18px; font-size: 11px; color: var(--mm-text-2); }
html[data-credit="off"] .doc-credit { display: none; }
```

- **다크 UI → 인쇄는 흰 종이**: 미리보기는 화면에서 다크 카드 위 종이(흰 배경)로 보여 주고, 인쇄는 그 종이만 나간다. 화면 미리보기의 종이 배경은 `#fff`, 글자는 `#111` 고정(다크 모드에서도).
- 파일명: 인쇄 직전 `document.title = 'INV-2026-0003_Acme-Inc'`, `afterprint`에서 원래 제목 복원. 브라우저의 "PDF로 저장"이 이 이름을 쓴다.
- `window.print()`는 사용자 제스처(버튼)에서만 호출. `beforeprint`에서 미리보기를 최신 상태로 강제 렌더.
- 인쇄 버튼 비활성 조건: `fromName`·`toName` 비어 있음, 항목 0행, `dueDate < issueDate`. 비활성 사유를 버튼 옆 1줄로.

### 2-7. 저장·내보내기

| 동작 | 규칙 |
| --- | --- |
| Save draft | 즉시 저장 + "Saved" 토스트 1.5초 |
| Export JSON | 파일명 `invoice-2026-0003.json`, `JSON.stringify(doc, null, 2)`. **문서 1건**만(전체 백업은 "Export all") |
| Import JSON | 읽어서 `validate()` 후 `version` 확인. 다른 통화·번호 충돌 시 확인 1회 |
| Copy summary | 텍스트 요약(번호·합계·납기) 클립보드. 클라이언트에게 메일로 보낼 때 |
| Delete everything | `localStorage.removeItem` + 메모리 초기화. 확인 1회 |
| 공유 링크 | **없음** — §1-8 이유. 결과 카드에 "Why no link?" 접기로 이유 1문단 |

### 2-8. 견적서의 스코프 블록 (제품의 심장)

인쇄물에 아래 3블록이 반드시 들어간다. 이게 Studio의 Scope Guard와 같은 문법이라, 나중에 같은 데이터로 옮겨간다.

```
INCLUDED
• Design of up to 5 pages          • 2 revision rounds
• Responsive build (mobile + desktop)   • Handover call (60 min)

NOT INCLUDED — quoted separately if you need them
• A 3rd round of revisions ($85/hour)
• New pages beyond the 5 above
• Copywriting or photography
• Moving the site to a different platform
• Rush delivery (under 10 business days): +30%

Any request that is not in the list above is a change. We will confirm the price and the
new delivery date in writing before starting it.
```

- `included[]` 프리셋: `2 revision rounds`, `Responsive build`, `Source files`, `Handover call`, `30 days of bug fixes`, `Basic SEO setup`, `One round of content edits`.
- `notIncluded[]` 프리셋: `Extra revision rounds`, `New pages or sections`, `Copywriting`, `Photography or video`, `Platform migration`, `Rush delivery (+30%)`, `Third-party licences and fees`, `Ongoing maintenance`.
- `extraRate > 0`이면 `notIncluded` 첫 줄에 `(${format(extraRate)}/hour)`를 붙인다.
- `revisions`는 `included` 첫 줄에 숫자로 반영: `2 revision rounds`.
- `scopeClause` 체크 시 마지막 문단 고정(위 영어 문장 그대로). 끄면 사용자가 쓴 `notes`만.
- 견적서에서 인보이스로: **[Convert to invoice]** → `items`·`to`·`from`·`currency` 복사, `kind:'invoice'`, 새 번호, 인보이스 `notes` 첫 줄에 `Per quote Q-2026-0001.` 자동 삽입. 견적서는 그대로 남는다(이력).

### 2-9. Studio 업셀 훅

- 위치: 결과 카드 하단(인쇄물 아님) + 가이드 본문 마지막. **인보이스 인쇄물에는 넣지 않는다**(클라이언트에게 우리 광고가 보이면 전문성이 깎인다).
- 문구(확정): `Sending this to a client? MonoMint Studio turns the same document into a tracked link — with approval, change orders and reminders.` 버튼 `See MonoMint Studio →`
- `const STUDIO_URL = '';` 값이 비면 버튼을 **숨기고** `Coming soon — details in the guide`만 남긴다. Studio PRD의 공개 시점은 Carpe.diem 결정(§7).
- 클릭 시 `inv_studio_click` 전송.

### 2-10. SEO — 4호

| 항목 | 값 |
| --- | --- |
| title | `Free Invoice & Quote Generator for Freelancers (with scope) — MonoMint` |
| description | `Make a clean one-page invoice or quote in your browser. Add a scope list so "small favors" are priced. No sign-up, nothing uploaded, PDF by print.` |
| H1 | `Invoice and quote, one page — with the scope written down` |
| 주 검색어 | freelance invoice template · free invoice generator · freelance quote template · invoice with scope of work · net 30 invoice template · invoice payment terms · scope creep clause · how to invoice a client |

**`guide.html` 구조** (영어 2,400단어 이상, H2 6~8):

1. `What a freelancer invoice legally needs` — 보낸이/받는이, 번호, 날짜, 항목, 세금, 결제 조건 (표 1개: 필수/권장)
2. `Invoice vs quote vs estimate` — 3줄 정의 + "견적서는 인보이스가 아니다" 문단
3. `Payment terms that actually get you paid` — Net 7/14/30, 예치금 50%, 연체 조항 (표 1개)
4. `Put the scope on the page` — Included / Not included 예시 + 변경 지시 문장(§2-8 문장 그대로)
5. `Tax on a freelance invoice` — added vs included, VAT/GST/reverse charge를 **사용자가 정한다**는 고지
6. `One page, PDF, no software` — 인쇄 최적화 이유(선택 가능 텍스트·접근성·0KB)
7. `What to do when a client asks for more` — 3문장 회신 예시, Studio 링크
8. `FAQ` — 8문항 + `FAQPage` JSON-LD (아래)

FAQ 8: Is this really free? · Do I need an account? · Where is my data stored? · Can my client open a link? (→ 아니오, PDF로 보낸다) · Does it calculate tax for me? (→ 아니오) · Can I use it for quotes too? · What currency? · Is a printed invoice acceptable? (→ 국가별로 다름, 원문 확인)

JSON-LD: `WebApplication`(index) + `FAQPage`(guide). 내부 링크: 1호(세금 계산기)·2호(W-2 vs 1099)·6호(수수료 계산기)에서 "what to charge"로 연결, 5호는 무관하므로 링크하지 않는다.

### 2-11. 4호 파일 목록

```
apps/invoice/index.html
apps/invoice/calc.js
apps/invoice/app.js
apps/invoice/guide.html
apps/invoice/style.css            (문서 시트·인쇄 고유 규칙)
assets/global.css                 (신규, 공통 추출)
tests/invoice.test.js
tests/invoice-guide.test.js
index.html                        (카드 1장 추가)
sitemap.xml                       (2 URL 추가)
CHANGELOG.md · docs/PLAN.md · README.md (표 1행)
tests/browser.test.js             (PAGES 2개 추가)
.github/workflows/ci.yml          (테스트 2개 추가)
```

### 2-12. 4호 테스트 (기대값은 전부 손검산)

`tests/invoice.test.js` — 계산·날짜·번호·검증:

| # | 케이스 | 기대 |
| --- | --- | --- |
| I1 | 1×$1,500 + 3×$250, 세금 10% added | subtotal 225000 · tax 22500 · total **247500** |
| I2 | 위 + 할인 10% (세금 전) | discount 22500 · base 202500 · tax 20250 · total **222750** |
| I3 | 위 + 세금 10% included | tax **20455** · total **225000** |
| I4 | I1 + 예치금 50% | deposit **123750** · balance **123750** |
| I5 | JPY 3×¥15,000, 세금 없음 | total **45000**(소수 없음), format → `¥45,000` |
| I6 | issue 2026-12-20 + Net 30 | due **2027-01-19** |
| I7 | issue보다 이른 due | `validate()`에 `DUE_BEFORE_ISSUE` 1건 |
| I8 | 3×$0.10, 세금 7.25% | tax **2** · total **32** (센트 반올림) |
| I9 | qty 0인 행 | 합계에서 제외, 인쇄 행에서 숨김 |
| I10 | 2×$45.50, 세금 8.25% | subtotal 9100 · tax **751** · total **9851** |
| I11 | 번호 발급 | `INV-2026-0001`→`0002`, 2027년이면 `INV-2027-0001` |
| I12 | `toMinor('1,234.56','USD')` / `('1,234','KRW')` | **123456** / **1234** |
| I13 | 빈 문서 `validate()` | `FROM_NAME`, `TO_NAME`, `NO_ITEMS` 3건 |
| I14 | (브라우저) 이름에 `<img src=x onerror=alert(1)>` | 미리보기에 글자로 보이고 `document.querySelector('.doc img')` = **null** |
| I15 | 마이그레이션 `{version:0}` | v1 기본 구조로 채워짐, 예외 없음 |
| I16 | 20개 초과 저장 | 21번째 저장 시 가장 오래된 문서 삭제, `seq` 유지 |

`tests/invoice-guide.test.js` — 가이드에 §2-8의 "Any request that is not in the list above is a change." 문장, FAQ 8문항과 JSON-LD 문항 수·질문 문자열 일치, 내부 링크 3개가 실재하는 파일을 가리키는지.

**브라우저 검사 추가**(`browser.test.js` 안에서 4호만):
- 견적서 12행으로 인쇄 미리보기 → `page.emulateMedia({media:'print'})` 상태에서 `.form`·`.dock`이 `display:none`, `.doc` 폭 178mm 이하.
- 390px에서 입력 4묶음이 아코디언으로 접히고 가로 스크롤 0.
- 미리보기 합계가 입력 후 300ms 안에 갱신.

### 2-13. 4호 완료 정의

1. 계정·서버 없이 인보이스와 견적서를 만들고 **브라우저 인쇄로 PDF**가 나온다(여백·페이지 나눔 정상, 링크·버튼 안 찍힘).
2. 견적서 인쇄물에 Included / Not included / 변경 문장이 보인다.
3. 새로고침 후 초안이 그대로다. JSON 내보내기·가져오기가 왕복한다.
4. 입력한 이름·금액이 GA4·URL·외부로 나가지 않는다.
5. `tests/invoice.test.js` 16케이스 + `browser.test.js` 9페이지 통과, 콘솔 에러 0.
6. 1호 파일이 한 줄도 바뀌지 않았다(`git diff --stat`으로 확인).

---

## 3. Global #5 — VisaSnap (Passport & Visa Photo Spec Checker)

### 3-1. 포지셔닝·차별화·수익 모델

경쟁(Snap2Pass·PhotoAiD·idphoto.ai·VisaPhotoCheck)은 대부분 **사진을 서버로 올려 AI로 검사**한다. 우리 차별점은 셋이다.

1. **사진이 기기를 떠나지 않는다** — 업로드 0. 캔버스에서 검사·크롭·JPG 생성. 이 한 줄이 프라이버시 민감한 신분 서류 시장에서 가장 강한 카피다.
2. **점수가 아니라 3분기 판정** — `PASS` / `FIX IT` / `RETAKE`, 각 판정에 **측정값과 근거 문장**을 붙인다("Head 30.4 mm — the range is 32–36 mm").
3. **막연한 "AI 검사"가 아니라 측정** — 줄자로 잰 값(머리 길이·여백·배경 밝기·해상도)을 숫자로 보여 준다. 얼굴 인식이 안 되는 항목은 **수동 체크리스트**로 정직하게 넘긴다(§3-7).

| 항목 | 결정 |
| --- | --- |
| 대상 | 여권·비자 사진을 직접 찍어 제출하는 개인(미국·영국·EU·한국·일본) |
| 프리셋 | US passport · US visa · UK passport · Schengen visa · KR passport · JP passport (6종, §3-2) |
| 무료 | 규격 선택·정렬·**전체 검사 리포트**·수동 체크리스트·다시 하기 |
| 판매 훅 | 인화용 300dpi 파일 + 인화 시트(4×6/Letter/A4). 결제 링크가 비어 있는 동안은 **무료로 내려받기 허용**(죽은 결제 벽을 만들지 않는다) |
| 가격 표기 | `$7.99` (표기만. 실제 금액·통화는 결제 페이지가 결정) |
| 제휴 | 인화·사진관 파트너 블록. `url`이 빈 항목은 렌더하지 않는다 |
| 서버·계정 | 없음 |
| 저장 | 규격 선택만 `localStorage('monomint.global.visa.v1')`. **사진은 저장하지 않는다** |

### 3-2. 국가 프리셋 (공식 출처·확인일 2026-12-13)

| id | 문서 | 인쇄 크기 | 머리(정수리~턱) | 배경 | 디지털·여백 요건 | 출처 |
| --- | --- | --- | --- | --- | --- | --- |
| `us-passport` | US passport | 2×2 in (50.8×50.8 mm) | 25–35 mm | plain white / off-white / light | 300dpi 인쇄 기준 600×600 px 이상 | 8 FAM 402.1-2 (state.gov) |
| `us-visa` | US visa (DS-160 / DV) | 2×2 in (50.8×50.8 mm) | 25–35 mm, 머리가 이미지 높이의 50–69% | plain white / off-white | 정사각 · **600×600–1200×1200 px**, JPEG, **≤240 KB** | 9 FAM 303.6-2, DV instructions (state.gov) |
| `uk-passport` | UK passport | 35×45 mm | 29–34 mm | plain light-coloured (cream/light grey) | **≥600×750 px**, 50 KB–10 MB, 컬러 | gov.uk/photos-for-passports |
| `schengen` | Schengen visa | 35×45 mm | 32–36 mm (사진 높이의 70–80%) | 단색·밝음(중립 회색 권장), 그림자 없음 | 인쇄 600dpi 권장 | Visa Code(ICAO 9303) + 독일·스페인 공관 규격서 |
| `kr-passport` | KR passport | 35×45 mm | 32–36 mm | **흰색**, 테두리 없음 | **413×531 px 권장**, JPG/JPEG, **≤500 KB**, 300dpi 권장 | 외교부 여권안내(passport.go.kr) |
| `jp-passport` | JP passport | 35×45 mm | 34±2 mm | 무배경, 흰색 권장 | 상단 여백 4±2 mm, 턱 아래 7±2 mm, 좌우 17±2 mm | 외무성 旅券用提出写真 규격(mofa.go.jp) |

**불확실 표시**
- UK: gov.uk 안내는 최대 10 MB, 관련 법규(2022/1382 Schedule 2)는 20 MB다. **앱은 10 MB로 검사**하고 가이드에 두 수치를 함께 적는다.
- Schengen: 35×45 mm는 Visa Code 본문이 아니라 회원국 실무(독일·체코·프랑스 공관 규격서)의 표준이다. 프리셋 설명에 "national practice"로 표기한다.
- US passport의 `2×2 in`은 50.8 mm이지만 정부 문서는 "약 51 mm"로 쓴다. 화면에는 `2×2 in (51 mm)`로 병기.
- **CA·AU·VN·PH 프리셋은 v1.1.** 각국 공식 규격을 확인한 뒤에만 추가한다(추측 금지).

### 3-3. 흐름 (3단계, 한 화면)

```
① Choose the document          [US passport] [US visa] [UK] [Schengen] [KR] [JP]
   └ 각 칩 아래 1줄: "2×2 in · head 25–35 mm"

② Add a photo                  [Choose photo]  or drag & drop  or paste (Ctrl+V)
   └ 안내: "Your photo stays on this device. Nothing is uploaded."

③ Line up three guides         [crown] [chin] [center]  ← 사진 위를 드래그/화살표
   └ 확대 슬라이더 (50–300%), [Rotate 90°], [Reset]
   └ 실시간: "Head 30.4 mm — too small (32–36 mm)"

[Check my photo]  → 결과 카드 + 수동 체크리스트 + 다운로드
```

- 사진은 `<input type="file" accept="image/jpeg,image/png,image/heic,image/webp">`. HEIC는 브라우저가 못 읽으면 "iPhone: Settings → Camera → Formats → Most Compatible, or export as JPG"로 안내(실패를 조용히 넘기지 않는다).
- EXIF 회전: `createImageBitmap(file, { imageOrientation: 'from-image' })`. 미지원 브라우저는 `<img>`+`URL.createObjectURL` 폴백.
- 큰 사진: 긴 변 3,000px로 줄여 메모리 보호(원본은 저장하지 않음).
- 정렬 핸들: 포인터 드래그 + `ArrowUp/Down`(1px, Shift 10px) + `aria-valuenow`. 크라운·턱·중심선 3개.
- 자동 배치(선택): `window.FaceDetector`가 있으면 얼굴 박스로 턱·크라운 위치를 **추정해 놓고** "Estimated — adjust the lines"라고 표시. 없으면 이미지 높이 60% 중앙에서 시작. **WASM 얼굴검출 라이브러리(MediaPipe 등)는 넣지 않는다** — 번들·CDN·오프라인 규칙 위반이고, 정확도 이득보다 첫 로딩 비용이 크다.

### 3-4. 검사 엔진 (`spec.js`, 순수 함수)

```js
// apps/visa-photo/spec.js — window.Visa / module.exports
Visa.mmToPx(mm, dpi)                       // 50.8, 300 → 600
Visa.pxToMm(px, dpi)                       // 600, 300 → 50.8
Visa.headMm(headPx, cropHeightPx, printHeightMm)
Visa.evaluate(preset, measure) -> { verdict, rows: [{ id, label, value, unit, status, message }] }
Visa.classifyBackground(samples) -> { status, meanLuma, maxSat, stdLuma, message }
Visa.pickJpegQuality(sizeAtQuality, capBytes, minBytes) -> { quality, bytes, status }
Visa.sheetGrid(sheetW, sheetH, cellW, cellH, margin, gap) -> { cols, rows, count }
Visa.fitGuide(headMmByPx, preset) -> { suggestedScale, message }
```

`measure` = `{ cropW, cropH, printWmm, printHmm, headPx, centerOffsetPx, crownGapPx, chinGapPx, sourcePx }` (전부 크롭 프레임 기준 픽셀).

**검사 항목과 판정 임계값**

| id | 계산 | PASS | WARN | FAIL |
| --- | --- | --- | --- | --- |
| `resolution` | `sourcePx / (printWmm/25.4)` (실효 dpi) | ≥300 | 240–299 | <240 |
| `head` | `headMm` vs 프리셋 범위 | 범위 안, 양 끝에서 1 mm 이상 | 범위 안이지만 끝에서 1 mm 이내 | 범위 밖 |
| `centering` | `abs(centerOffsetPx) / cropW` | ≤3% | 3–6% | >6% |
| `topMargin` | `crownGapPx` → mm | ≥ 프리셋 최소(없으면 1.5 mm) | 최소−0.5 mm까지 | 그 미만 |
| `chinMargin` | `chinGapPx` → mm | ≥ 2 mm (JP: 7±2) | 1–2 mm | <1 mm |
| `aspect` | 출력 px 비율 vs 프리셋 | ±1 px | — | 초과 |
| `background` | 아래 분류 | pass | warn | fail |
| `fileSize` | 내보낸 JPEG 바이트 | ≤ 상한(≥ 하한) | 상한 −10% 이내 | 초과/미달 |

**배경 분류** (크롭 프레임의 네 모서리 12% 정사각 + 상단 6% 띠에서 표본)

```
luma = (0.2126R + 0.7152G + 0.0722B) / 255
sat  = (max−min)/max          (max=0이면 0)
PASS: meanLuma ≥ 0.80  and maxSat ≤ 0.10  and stdLuma ≤ 0.06
WARN: meanLuma 0.65–0.80 or maxSat 0.10–0.18 or stdLuma 0.06–0.10
FAIL: meanLuma < 0.65  or maxSat > 0.18 or stdLuma > 0.10
좌/우 띠 평균 luma 차 > 0.08 → "shadow on one side" 경고 추가
```

판정 문구는 측정값을 포함한다(예: `Background looks plain and light (mean 0.93, colour 0.02)` / `Background is too dark for this spec (mean 0.58)`). **얼굴 그림자·적목·표정·안경은 검사하지 않는다** — §3-7로 넘긴다.

### 3-5. 내보내기

```js
const DPI = 300;
const outPx = Math.round(printMm / 25.4 * DPI);   // 50.8mm → 600, 35mm → 413, 45mm → 531

renderCrop(bitmap, view, outW, outH) -> canvas    // drawImage, imageSmoothingQuality 'high'
canvas.toBlob(cb, 'image/jpeg', quality)
```

- **JPEG 품질 탐색**: `[0.95, 0.90, 0.85, 0.80, 0.75, 0.70, 0.65, 0.60, 0.55, 0.50, 0.45, 0.40]` 중 **상한 이하이면서 가장 높은** 품질. 전부 초과면 0.40으로 내보내고 "This file may be too large for the portal — try a plain background" 경고. 하한(UK 50 KB) 미달이면 0.95로 한 번 더 시도하고, 그래도 미달이면 "The UK portal needs at least 50 KB — add background detail (do not edit your face)" 경고.
- 파일명: `passport-us-600x600.jpg`, `visa-uk-413x531.jpg` (규격·픽셀 포함 — 사용자가 어느 파일인지 헷갈리지 않게).
- **인화 시트**: `sheetGrid`로 계산. 예: 4×6 in(1200×1800 @300) → US 2장, 35×45 mm 6장 / Letter(2550×3300) → US 20장, 35×45 mm 30장. 회색 절단선 + 하단 캡션 `US passport · 2×2 in · 300 dpi · cut along the lines`. 파일명 `passport-us-sheet-4x6.jpg`.
- 다운로드는 `a[download]` + `URL.createObjectURL`. 생성 후 `revokeObjectURL`.
- **편집 금지 고지**: 미국·한국 모두 얼굴 보정·배경 합성을 금지한다. 우리 도구는 **크롭·리사이즈만** 한다. "Beautify"·"smooth skin"·배경 제거 기능은 만들지 않는다.

### 3-6. 프라이버시·보안

| 항목 | 규칙 |
| --- | --- |
| 업로드 | `fetch`·`XMLHttpRequest`·`sendBeacon`·`WebSocket`으로 이미지 바이트를 보내는 코드 0. `FileReader`는 로컬에서 읽어 캔버스로 넘기는 용도로만 허용(외부 전송 금지). PR 리뷰에서 이 네 가지가 이미지 경로에 엮이면 반려 |
| 저장 | `localStorage`에 사진 없음. 규격 id만 |
| 캐시 | 서비스워커 없음. `Cache API` 없음 |
| 메모리 | 새 사진 선택 시 이전 `ImageBitmap.close()`, 페이지 이탈 시 `URL.revokeObjectURL` |
| GA4 | 이벤트 이름만. 파일명·크기·국가·판정 결과를 보내지 않는다 |
| 서드파티 | GA4·AdSense 로더 외 0. 사진 처리에 CDN 라이브러리 없음 |
| 화면 문구 | 상단 고정: `Your photo stays in this browser tab. Nothing is uploaded, saved or sent.` |

### 3-7. 수동 체크리스트 (검사기가 못 하는 것 — 정직하게 넘긴다)

결과 카드 아래 6개 체크박스. 사용자가 직접 확인하고, 인쇄/다운로드 요약에 "6/6 checked"로 남는다.

1. Taken within the last 6 months (UK: last month)
2. No glasses, or glasses with no glare and eyes fully visible
3. Neutral expression, mouth closed, eyes open
4. No shadows on the face, no red eye
5. Plain background with nothing behind you
6. No filters, no retouching, no AI edits

### 3-8. 면책 (영어 고정 문구)

```
This tool measures the photo's geometry, background and resolution against the published
specification. It does not decide whether your application will be accepted, and it cannot
check expression, shadows, glasses or how recently the photo was taken. Rules change without
notice: always confirm with the official source linked under each preset before you submit.
```

프리셋 표 아래에 항상 `Last checked 2026-12-13 · source: <공식 링크>`.

### 3-9. 수익화 훅 (결제는 Carpe.diem 결정)

```js
// apps/visa-photo/config.js — 값이 비면 해당 UI를 숨긴다. 키·가격 계산 없음.
const VISA_CONFIG = {
  checkout: { provider: '', url: '', priceLabel: '$7.99' },  // provider: 'gumroad'|'paddle'|'polar'|'stripe'
  gate: 'free_until_checkout',   // 'free_until_checkout' | 'paid_download'
  partners: [                    // 인화·사진관 제휴. url 빈 항목은 렌더하지 않는다
    { id: 'print-us', countries: ['US'], label: 'Print at a photo lab near you', url: '' },
    { id: 'print-uk', countries: ['GB'], label: 'Print at a photo shop', url: '' }
  ]
};
```

- `gate: 'free_until_checkout'`(기본): 결제 URL이 비어 있는 동안 다운로드 무료, 버튼 아래 `Free while we set up payments` 1줄. URL이 채워지면 자동으로 `Buy the print-ready file — $7.99` + `Already bought? Enter your email`(메일 확인은 결제 페이지가 담당, 앱은 링크만).
- `gate: 'paid_download'`: 무료는 워터마크 미리보기(대각선 텍스트, 얼굴 위 최소)만, 유료가 300dpi 파일.
- **결제 제공자 추천(결정은 Carpe.diem)**: 디지털 단건 $7.99에는 **Gumroad**(10%+$0.50, MoR, 즉시 개설, 심사 없음)가 가장 빨리 첫 매출을 낸다. Paddle(5%+$0.50)은 수수료가 낮지만 판매자 심사와 **최소 정산 $100**이 있어 초기 볼륨에서 불리하다. Stripe는 한국 개인 사업자 가입 불가(Studio PRD §11-1 검증). → `확인 필요: Gumroad의 한국 정산 경로(PayPal/은행)와 수수료`.
- 제휴 프로그램은 **가입·승인 후에만** URL을 넣는다. 승인 전 빈 문자열 유지(깨진 링크·미승인 광고 금지).

### 3-10. SEO — 5호

| 항목 | 값 |
| --- | --- |
| title | `Passport & Visa Photo Checker — free, private, no upload` |
| description | `Check your passport or visa photo against US, UK, Schengen, Korean and Japanese rules in 30 seconds. Measured, not guessed. Nothing is uploaded.` |
| H1 | `Will your passport photo be rejected?` |
| 주 검색어 | passport photo checker · visa photo requirements · passport photo size · 2x2 photo · 35x45 photo · passport photo background · photo rejected |

**`guide.html`** (2,500단어, H2 7): `The three things that get photos rejected` / `Size and head height by country`(§3-2 표를 HTML로, 출처 링크 포함) / `Background and lighting` / `Digital file rules (pixels, KB, format)` / `Printing at home or at a lab` / `What you must not edit` / `FAQ` 8문항 + JSON-LD.

FAQ: Is it really free? · Do you upload my photo? (→ 아니오) · Can it tell me if it will be accepted? (→ 아니오, 규격만) · Why does my country's rule differ? · Can I use a phone photo? · What DPI should I print at? · Can I wear glasses? · What if my photo is rejected after using this?

### 3-11. 5호 파일 목록·테스트·DoD

```
apps/visa-photo/index.html · config.js · spec.js · app.js · guide.html · style.css
tests/visa-photo.test.js · tests/visa-photo-guide.test.js
assets/global.css (4호에서 생성)
index.html · sitemap.xml · CHANGELOG.md · docs/PLAN.md · README.md · browser.test.js · ci.yml
```

| # | 케이스 | 기대 |
| --- | --- | --- |
| V1 | `mmToPx(50.8,300)` / `mmToPx(35,300)` / `mmToPx(45,300)` | **600** / **413** / **531** |
| V2 | `pxToMm(600,300)` | **50.8** |
| V3 | UK 크롭 531 px, 머리 360 px | **30.5 mm** → PASS |
| V4 | UK 크롭 531 px, 머리 330 px | **28.0 mm** → FAIL(`head`) |
| V5 | Schengen 머리 32.9 mm (범위 32–36) | **WARN** — 범위 안이지만 하한에서 1 mm 이내 |
| V6 | 중심 오프셋 20 px / 크롭 413 px | **4.8%** → WARN |
| V7 | `classifyBackground` 흰색 표본(245,245,245) | PASS, meanLuma ≈ **0.96** |
| V8 | 회색 표본(150,150,150) | FAIL(luma 0.59) |
| V9 | 파란 배경(30,80,200) | FAIL(sat > 0.18) |
| V10 | 좌우 띠 차 30/255 | `shadow` 경고 1건 |
| V11 | `pickJpegQuality` 상한 240 KB, q0.90=260 KB/q0.85=210 KB | **0.85** |
| V12 | 전 품질 초과 | 0.40 + 초과 경고 |
| V13 | UK 하한 50 KB, q0.95=40 KB | 하한 미달 경고 |
| V14 | 4×6(1200×1800) US 2×2 | **2장** |
| V15 | 4×6 35×45 mm | **6장** |
| V16 | Letter(2550×3300) US 2×2 | **20장** |
| V17 | `evaluate()`가 8개 행을 모두 반환 | rows.length **8** |

**DoD**: ① 사진이 네트워크로 나가지 않는다(DevTools Network에 이미지 요청 0). ② 390px에서 정렬 핸들이 손가락으로 잡히고(44px), 키보드로도 움직인다. ③ 규격 위반 사진은 FAIL 사유가 숫자와 함께 보인다. ④ 내려받은 JPG가 정확히 600×600(US)/413×531(UK·KR·JP·Schengen)이다. ⑤ 면책·출처 확인일이 화면과 가이드에 있다. ⑥ `vs_*` 이벤트 외 파라미터 0.

---

## 4. Global #6 — FeeProof (Seller Fee & Net Profit Calculator)

### 4-1. 포지셔닝 — "실시간"의 정의와 보류 판단 재검토

- **"실시간"은 서버에서 요율을 긁어온다는 뜻이 아니다.** 입력을 바꾸면 즉시 다시 계산한다는 뜻이다(클라이언트 계산). 요율은 **상수 + 공식 출처 + 확인일**이고, 확인일이 180일을 넘으면 화면 상단에 "Fees may have changed since 2026-12-13 — check the official pages" 띠를 띄운다. 요율 페이지를 스크래핑하지 않는다(서버 없음·깨지기 쉬움·약관).
- 아이디어 뱅크에서 FeeProof를 **보류·차순위**로 뒀던 이유("경쟁 많고 방어 쉬움")는 지금도 유효하다. 그래서 방어선을 제품 기능으로 박는다: ① 모든 요율에 **공식 출처 링크 + 확인일** ② **5개 플랫폼 동시 비교**(대부분 1개만 한다) ③ **목표 순수익 역산** ④ 요율 변경 이력 페이지(2차 검색 유입) ⑤ 반응형·속도·디자인(경쟁 계산기는 광고 범벅이다).
- 이 앱의 광고 단가는 커머스·비즈니스 키워드라 높다. 애드센스 승인 후 결과 카드 **밖** 고정 높이 슬롯 1개.

### 4-2. 수수료 상수표 (`fees.js`, 확인일 2026-12-13)

```js
const FEE_META = { checked: '2026-12-13', reviewAfterDays: 180 };
const PLATFORMS = {
  etsy: {
    label: 'Etsy',
    listing: 20,                     // $0.20 per listing / per extra unit
    transactionPct: 6.5,
    processing: { default: 'US', by: { US: { pct: 3.0, fixed: 25 }, KR: { pct: 6.5, fixed: 30 } } },  // USD로 고정비가 매겨지는 국가만. GB(4%+£0.20)는 통화가 달라 v1 제외 → 'Other' 직접 입력
    offsite: { low: 15, high: 12, threshold: 1_000_000, cap: 10_000 },   // 15%/12%, $10k 기준, 주문당 $100 상한
    source: 'https://help.etsy.com/hc/en-us/articles/115014483627'
  },
  gumroad: {
    label: 'Gumroad',
    direct: { pct: 10, fixed: 50 }, highVolume: { pct: 5, thresholdMonth: 2_000_000 },
    processing: { pct: 2.9, fixed: 30 }, discoverPct: 30,
    source: 'https://gumroad.com/help/article/66-gumroads-fees'
  },
  upwork: {
    label: 'Upwork',
    freelancerPct: { min: 0, max: 15, suggested: 10 }, connects: 15,   // $0.15
    clientFee: { basic: 5, businessPlus: 10, note: '2027-01-14부터 Basic 5%(ACH)/7%(카드)' },
    source: 'https://support.upwork.com/hc/en-us/articles/211062538'
  },
  fiverr: {
    label: 'Fiverr',
    commissionPct: 20,
    buyerFee: { pct: 5.5, fixed: 300, underPrice: 10_000 },
    withdrawal: { paypal: 0, bank: 100, payoneer: 300 }, earlyPayoutPct: 1,
    source: 'https://help.fiverr.com/hc/en-us/articles/9234443621137'
  },
  paddle: {
    label: 'Paddle',
    checkout: { pct: 5, fixed: 50 }, invoiceBankPct: 3.5,
    fxMargin: { major: 2, minor: 2.5, other: 3 },        // 정산 통화가 다를 때
    note: 'SRP에서 판매세를 먼저 빼고, 5%는 SRP 기준으로 계산된다',
    source: 'https://www.paddle.com/pricing'
  }
};
```

| 플랫폼 | 검증된 값 | 공식 출처 |
| --- | --- | --- |
| Etsy | 리스팅 $0.20(개별·추가 수량·자동갱신), 거래 6.5%(상품+배송+포장), 결제처리 미국 3%+$0.25 / **한국 계좌 6.5%+$0.30** / 영국 4%+£0.20, Offsite Ads 15%(연 $10k 미만)·12%(이상), **주문당 $100 상한** | help.etsy.com `/115014483627`, `/115015628847`, `/360000338367` |
| Gumroad | 직접 판매 10%+$0.50 **+ 카드처리 2.9%+$0.30**(PayPal 별도), 월 $20,000 초과분 5%+$0.50, Discover 30%(처리비 포함), MoR(2025-01-01~) | gumroad.com/pricing, help `/66-gumroads-fees` |
| Upwork | 프리랜서 서비스 수수료 **0–15%(계약마다 다름, 오퍼 화면에 표시)**, Connects $0.15, 클라이언트 Basic 3%(ACH)/5%(카드·PayPal)·일부 지역 7.99%, **2027-01-14부터 Basic 5%/7%**, 계약개시비 $0.99–$14.99(클라이언트) | support.upwork.com `/211062538`, `/211062898`, `/26106318334611`, upwork.com/pricing/client |
| Fiverr | 판매자 수령 80%(수수료 20%, Gig Extras·팁 포함), 구매자 수수료 5.5%+$3($100 미만), 출금 PayPal $0·은행 $1·Payoneer $3, Early Payout 1% | help.fiverr.com `/9234443621137`, `/360010558038`, `/360010530058` |
| Paddle | Checkout 5%+$0.50, 인보이스(계좌이체) 3.5%, **SRP − 판매세 − Paddle 수수료** 순으로 정산, FX 마진 2%(USD/EUR/GBP)·2.5%(CZK/DKK/NOK/THB)·3%(그 외), $10 미만 상품은 별도 협의 | paddle.com/pricing, /legal/terms §3.2 |

**`확인 필요`(상수로 넣지 말 것)**
- Etsy **규제 운영 수수료(regulatory operating fee)**: 국가별로만 부과(영국·프랑스·이탈리아·스페인·튀르키예 등). 요율이 공개 표로 확인되지 않아 **사용자 입력 %(기본 0)** 로 둔다.
- Etsy 수수료에 붙는 VAT(영국·EU 판매자): 사용자 입력 토글.
- **Etsy 영국 처리 4%+£0.20처럼 고정비가 GBP·EUR인 국가**: USD 계산에 섞으면 숫자가 틀린다. v1 상수는 USD 고정비인 **US·KR만** 넣고, 그 외 국가는 `Other`에서 %·고정비를 직접 입력받는다(가이드에 이유 1줄).
- Upwork 출금 수수료: 결제수단별로 다르고 자주 바뀐다 → **사용자 입력 금액(기본 0)**.
- Gumroad 한국 정산 경로·수수료: 확인 필요.
- Fiverr 수수료에 대한 VAT: 확인 필요(사용자 입력).

### 4-3. 계산 엔진 (`fees.js`, 순수 함수)

```js
// apps/marketplace-fees/fees.js — window.Fees / module.exports
Fees.compute(platformId, input) -> {
  gross, lines: [{ id, label, amount }], feesTotal, taxDeducted,
  costsTotal, net, marginPct, clientPays, notes: []
}
Fees.solvePrice(platformId, input, targetNet) -> { price, achievedNet, iterations }
Fees.solveBreakEven(platformId, input) -> price
Fees.compare(input, platformIds) -> [{ platformId, net, marginPct }]
Fees.isStale(todayIso) -> boolean
```

`input` = `{ price, shippingCharged, shippingCost, cogs, units, adPct, returnPct, taxPct, taxIncluded, currency, etsyRegion, gumroadDiscover, gumroadHighVolume, upworkPct, connects, withdrawalFee, fiverrWithdrawal, paddlePayoutCurrency }` (금액은 최소단위 정수).

**플랫폼별 식 (모든 반올림 half-up, 행별 반올림 후 합산)**

```
Etsy            O = price + shippingCharged
                transaction = O × 6.5%
                processing  = O × procPct + procFixed        (판매자 계좌 국가)
                listing     = $0.20 × units
                offsite     = min(O × adPct, $100)           (adPct>0일 때만)
                net = O − Σfees − shippingCost − cogs

Gumroad(직접)   platform = price × (high ? 5% : 10%) + $0.50
                processing = price × 2.9% + $0.30
                net = price − platform − processing − cogs
Gumroad(Discover) fee = price × 30%  (처리비 포함), net = price − fee − cogs

Upwork          fee = price × pct        (0–15%, 기본 10)
                connects = proposals × $0.15
                net = price − fee − connects − withdrawalFee − cogs
                clientPays = price × (1 + clientFeePct)      (표시용)

Fiverr          commission = price × 20%
                buyerFee = price × 5.5% + ($3 if price < $100)
                net = price − commission − withdrawalFee − (early ? price×1% : 0) − cogs
                clientPays = price + buyerFee

Paddle          salesTax = taxIncluded ? SRP × v/(1+v) : 0
                fee = SRP × 5% + $0.50                       ← SRP 기준(세전 아님)
                fx  = (SRP − salesTax − fee) × fxPct          (정산 통화가 SRP와 다를 때)
                net = SRP − salesTax − fee − fx − cogs
```

- **세금 처리 차이를 숨기지 않는다**: Etsy·Fiverr·Upwork는 판매세를 판매자 수익에서 빼지 않는다(플랫폼이 구매자에게서 받아 납부). Paddle은 MoR이라 표시가에 포함된 세금을 먼저 떼고 수수료를 계산한다 → 같은 $49라도 Paddle의 실수령이 더 낮다. 결과 카드 `notes`에 이 차이를 1줄로 쓴다.
- 반품률(`returnPct`, 기본 0): 정확한 모델이 아니라 **근사**다. `net = net × (1 − returnPct%)`로 적용하고 라벨에 `approx.` 를 붙인다(플랫폼별 환불 수수료 정책이 달라 정확히 모델링하지 않는다고 가이드에 명시).
- 광고비: Etsy Offsite Ads는 상한이 있어 그대로, 그 외 플랫폼은 `adPct`를 **매출 대비 광고비**로 적용(`net −= (price+shipping) × adPct`). 두 경우를 `lines` 라벨로 구분.
- `clamp`: pct 0–100, 금액 ≥0, `units` 1–9999, 결과 `net`은 음수 허용(적자도 보여 준다 — 그게 이 도구의 쓸모다).
- `marginPct = net / gross × 100` (소수 1자리).

### 4-4. 역산 (목표 순수익 → 판가)

닫힌 공식은 상한·구간·세금 포함 모드에서 깨진다. **같은 `compute()`를 이분법으로 뒤집는다.**

```js
function solvePrice(id, input, targetNet, hi = 10_000_000) {  // hi = $100,000
  let lo = 0;
  for (let i = 0; i < 64; i++) {
    const mid = Math.floor((lo + hi) / 2);
    if (compute(id, { ...input, price: mid }).net < targetNet) lo = mid + 1; else hi = mid;
  }
  return hi;   // 목표를 만족하는 최소 가격(최소단위)
}
```

- `net(price)`는 가격에 대해 **단조 비감소**다(모든 수수료가 비율·고정·상한 구조). 상한(Offsite $100)과 구간(Gumroad $20k) 때문에 기울기가 바뀔 뿐 감소하지 않는다 — 이 성질이 이분법의 전제이고 테스트로 확인한다.
- `solveBreakEven` = `solvePrice(..., 0)`.
- 결과에 `achievedNet`(그 가격에서의 실제 순수익)을 함께 보여 준다(반올림 때문에 목표와 1센트 다를 수 있음).
- 64회 반복은 2^64 분해능이라 1센트 수렴에 충분하고, 계산은 즉시 끝난다.

### 4-5. 화면·출력

```
탭: [One platform]  [Compare 5]  [Target net]

One platform
  플랫폼 칩 5개 + 그 플랫폼 전용 필드(예: Etsy → 판매자 계좌 국가 US/KR + 직접 입력(기타), Offsite Ads %)
  공통 입력: Sale price · Shipping charged · Shipping cost · Item cost · Units ·
             Ad spend % · Returns % · Tax % (+ included 토글) · Withdrawal fee
  결과:  You keep $18.22  (52.1% margin)
         수수료 막대(CSS): Transaction $2.28 · Processing $1.30 · Listing $0.20
         [Price for $20 net → $32.55]   [Break-even → $10.44]
         Client pays $30.00 (표시용, Etsy/Fiverr/Upwork만)

Compare 5
  같은 가격·원가로 5개 플랫폼 표: Net / Margin / Fees / Client pays
  최고 순수익 행 강조 + "Comparing a $30 mug on Etsy with a $30 hour on Upwork is not
  apples to apples — the inputs mean different things." 1줄
  [Download CSV] [Copy table]

Target net
  목표 순수익 입력 → 플랫폼별 필요 판가 표 + "round up to $32.99" 제안
```

- 결과는 `aria-live="polite"`, 숫자는 400ms 카운트업(`prefers-reduced-motion`이면 즉시).
- CSV: `platform,price,fees,net,margin_pct,client_pays` (헤더 1행, UTF-8 BOM 없음).
- PNG 공유 카드: 1200×630 캔버스, "I keep $18.22 of $30.00 on Etsy — FeeProof" (금액은 1건 기준, 개인정보 없음).
- 요율 변경 이력: `FEE_CHANGELOG = [{ date, platform, change, source }]` 배열을 페이지 하단 표로 렌더. 2027-01-14 Upwork 클라이언트 수수료 인상도 여기 들어간다(미래 날짜는 `scheduled: true`로 "from 2027-01-14" 표기).

### 4-6. 단위 테스트 (기대값 손검산)

| # | 케이스 | 기대 |
| --- | --- | --- |
| F1 | Etsy $30 + 배송 $5, 배송원가 $4, 원가 $9, US 처리, 광고 0 | 수수료 378 · **net 1822** · margin **52.1%** |
| F2 | F1 + Offsite Ads 15% | 수수료 903 · **net 1297** |
| F3 | Etsy $800, Offsite 15% → 상한 | offsite **10000** · net **62355** |
| F4 | Gumroad $30 직접 | fee 350 + proc 117 · **net 1633** |
| F5 | Gumroad $30 Discover | fee 900 · **net 1200** |
| F6 | Gumroad $30 월 $20k 초과 구간 | fee 200 · **net 1783** |
| F7 | Fiverr $100, 은행 출금 | commission 2000 · **net 7900** |
| F8 | Fiverr $50, 출금 0 | 구매자 수수료 **575** · clientPays **5575** · net **4000** |
| F9 | Upwork $1,000, 10% | fee 10000 · **net 90000** |
| F10 | Upwork $1,000, 15% + 제안 8건 | fee 15000 + connects 120 · **net 84880** |
| F11 | Paddle $49, VAT 20% 포함, KRW 정산(3%) | tax 817 · fee 295 · fx 114 · **net 3674** |
| F12 | Paddle $49, 세금 없음(미국식) | fee 295 · fx 138 · **net 4467** |
| F13 | Etsy $30, **한국 계좌** 처리 | processing **258** · net **1694** |
| F14 | `solveBreakEven('etsy', 원가 900)` | **1044** |
| F15 | `solvePrice('gumroad', {}, 2000)` | **2388** (그 가격의 net = 2000) |
| F16 | `solvePrice('etsy', 원가 900, 2000)` | **3255** |
| F17 | `solvePrice('fiverr', 출금 100, 8000)` | **10125** |
| F18 | 단조성: Etsy 가격 0→100000에서 net 100회 표본 | 감소 구간 0 |
| F19 | `isStale('2027-09-01')` (checked 2026-12-13, 180일) | **true** |
| F20 | 금액 0·음수·NaN 입력 | 예외 없이 0 클램프, net 음수 허용 |

`tests/fees-guide.test.js`: 가이드의 요율 HTML 표 숫자와 `fees.js` 상수가 **같은지**(1호 `guide.test.js` 방식), 출처 링크 5개가 `https://`로 시작하고 확인일 문자열이 페이지에 있는지, FAQ 8문항/JSON-LD 개수 일치.

### 4-7. SEO — 6호

| 항목 | 값 |
| --- | --- |
| title | `Etsy, Gumroad, Fiverr & Upwork Fee Calculator (2026–2027) — FeeProof` |
| description | `See exactly what you keep after platform fees. Etsy, Gumroad, Upwork, Fiverr and Paddle side by side, with official sources and a target-profit reverse mode.` |
| H1 | `What do you actually keep after fees?` |
| 주 검색어 | etsy fee calculator 2026 · etsy fees explained · gumroad fees calculator · fiverr 20% fee · upwork service fee · ebay etsy fee comparison · how much profit after fees · marketplace fee comparison |

**`guide.html`** (2,200단어, H2 7): `Every fee on one sale`(요율 표) / `Etsy fees in 2026` / `Gumroad: 10% + 50¢, and what that misses` / `Fiverr takes 20% — here is the math` / `Upwork's 0–15% service fee` / `Paddle and merchant-of-record tax` / `Pricing to a profit target` + `Fee change log` + `FAQ` 8 + JSON-LD.

FAQ: Which platform takes the least? · Why do the same $50 look different on each? · Are these fees current? · Do you include taxes? · What about returns and refunds? · Is Etsy's Offsite Ads fee mandatory? · How do I price to make $20 a sale? · Does this work for digital products?

### 4-8. 6호 파일·DoD

```
apps/marketplace-fees/index.html · fees.js · app.js · guide.html · style.css
tests/fees.test.js · tests/fees-guide.test.js
assets/global.css (4호에서 생성) · index.html · sitemap.xml · CHANGELOG.md · docs/PLAN.md · README.md
```

**DoD**: ① 5개 플랫폼이 같은 화면에서 비교된다. ② 모든 요율 옆에 출처 링크·확인일이 있다(클릭 시 새 탭). ③ 목표 순수익 역산이 1센트 안에 수렴한다. ④ 요율 상수가 바뀌면 가이드 일치 테스트가 실패한다(조용한 불일치 금지). ⑤ 180일 지난 요율은 경고 띠. ⑥ CSV·PNG가 내려받아진다. ⑦ 320/390/1280 통과.

---

## 5. 셋의 연결 (허브·사이트맵·상호 링크)

| 위치 | 변경 |
| --- | --- |
| `Monomint.Global/index.html` | 카드 3장 추가(순서: Invoice → VisaSnap → FeeProof), 각 카드 eyebrow에 `Freelancers`·`Travel documents`·`Marketplace sellers` |
| `sitemap.xml` | 앱·가이드 6 URL 추가(총 9) |
| `CHANGELOG.md` | 버전 3개 절 추가, 각 절에 "Added …" 3~5줄 |
| `docs/PLAN.md` | 도구 표에 3행 + "Why this tool" 3문단 + 다음 후보(CA/AU 프리셋, Storefront 비교) |
| `README.md` | 표 3행 추가 |
| 상호 링크 | Invoice ↔ FeeProof("what to charge" ↔ "what you keep"), Invoice → 1호·2호, VisaSnap → 가이드만. **VisaSnap은 다른 앱과 링크로 얽지 않는다**(주제가 멀어 신뢰만 깎인다) |
| Studio 연결 | Invoice 결과 카드·가이드에서만. VisaSnap·FeeProof는 Studio CTA 없음(주제 불일치) |

---

## 6. 일정·배분 (내일 D1~D3)

| 날 | 소피2 | 소피3 |
| --- | --- | --- |
| D1 | `assets/global.css` 추출 + **4호** 입력·계산·미리보기·인쇄 + 테스트 → PR | **5호** 프리셋·정렬 UI·검사 엔진 + 테스트 → PR (스켈레톤 먼저) |
| D2 | 4호 견적 스코프 블록·가이드·JSON 입출력 → PR 머지 | 5호 캔버스 내보내기·인화 시트·면책·가이드 → PR |
| D3 | **6호** 상수표·엔진·비교·역산 + 테스트 → PR | 6호 가이드·CSV/PNG·changelog + 5호 브라우저 QA |

- 각 PR은 **스크린샷 390/1280 + 테스트 출력**을 본문에 붙인다(저장소 규칙).
- 두 사람이 같은 파일(`index.html`·`sitemap.xml`·`CHANGELOG.md`·`browser.test.js`)을 동시에 고치면 충돌한다. **규칙: 그 4개 파일은 그날 마지막에 머지하는 사람이 한 번에 고친다.** 각자 자기 앱 폴더만 PR에 넣는다.
- 검증이 두 번 실패하면 되돌리고 원인 1줄 + 막힌 지점을 보고한다(저장소 규칙 §5-7).

---

## 7. Carpe.diem 결정이 필요한 것

| # | 결정 | 선택지 | 권장 / 이유 |
| --- | --- | --- | --- |
| 7-1 | VisaSnap 결제 링크 | Gumroad / Paddle / Polar / 없음(무료 유지) | **Gumroad 먼저** — 즉시 개설·심사 없음·MoR, $7.99 단건에 최소 정산액 없음. Paddle은 수수료는 낮지만 심사·최소 정산 $100 |
| 7-2 | VisaSnap 판매 게이트 | `free_until_checkout` / `paid_download` / 영구 무료(제휴만) | **`free_until_checkout`** — 결제 계정이 없을 때 죽은 벽을 만들지 않는다 |
| 7-3 | `Monomint.Global` 공개·Pages | 지금 / 4~6호 끝난 뒤 / 미정 | 4~6호 끝난 뒤 한 번에. canonical은 이미 공개 URL을 가리킨다 |
| 7-4 | Studio 공개 시점·URL | — | Invoice의 CTA가 `Coming soon`으로 남는다. URL이 정해지면 상수 1줄 교체 |
| 7-5 | 애드센스 전 `privacy.html`·`terms.html`(영어) | 지금 / 승인 직전 | 승인 직전. Global에는 아직 없다 |
| 7-6 | 제휴 프로그램 가입 | 인화(사진관)·셀러툴(Shopify·Printful) | 승인 후 URL만 넣는다. 앱은 빈 URL을 렌더하지 않는다 |
| 7-7 | Etsy 규제 운영 수수료·VAT 기본값 | 0 고정 / 사용자 입력 | **사용자 입력** — 공식 요율표를 확인하지 못했다(추측 금지) |

---

## 8. 출처 (2026-12-13 확인)

- Etsy: <https://help.etsy.com/hc/en-us/articles/115014483627> · <https://help.etsy.com/hc/en-us/articles/115015628847> · <https://help.etsy.com/hc/en-us/articles/360000338367>
- Gumroad: <https://gumroad.com/pricing> · <https://gumroad.com/help/article/66-gumroads-fees>
- Upwork: <https://support.upwork.com/hc/en-us/articles/211062538> · <https://support.upwork.com/hc/en-us/articles/211062898> · <https://www.upwork.com/pricing/client/>
- Fiverr: <https://help.fiverr.com/hc/en-us/articles/9234443621137> · <https://help.fiverr.com/hc/en-us/articles/360010558038>
- Paddle: <https://www.paddle.com/pricing> · <https://www.paddle.com/legal/terms> (§3.2)
- US 사진: <https://fam.state.gov/fam/08fam/08fam040201.html> (8 FAM 402.1) · <https://fam.state.gov/fam/09FAM/09FAM030306.html> (9 FAM 303.6) · <https://travel.state.gov>
- UK 사진: <https://www.gov.uk/photos-for-passports> · <https://www.gov.uk/government/publications/photographic-standards/photo-standards-accessible>
- Schengen: Visa Code (EC 810/2009, ICAO 9303) + 독일 공관 촬영 규격서 · <https://www.france-visas.gouv.fr>
- KR 사진: <https://www.passport.go.kr/home/kor/contents.do?menuPos=32>
- JP 사진: <https://www.mofa.go.jp/mofaj/toko/passport/ic_photo.html>
- 수익 근거(Snap2Pass $5,070/월, Passport Photos AI $12K/30일, 셀러툴 $8,747 MRR): `handoffs/💡-글로벌-국내-고수익-니치-아이디어-10선-발굴-노션-등록/ideas.md`

---

## 부록 A. 소피에게 그대로 보내는 3줄

```txt
1) (Global #4) Monomint-Lab/Monomint.Global에 4호 apps/invoice/를 추가해줘 — Freelance Invoice & Scope-Aligned Quote Generator. index.html·calc.js·app.js·guide.html·style.css + tests/invoice.test.js·tests/invoice-guide.test.js, 루트 카드·sitemap·CHANGELOG·docs/PLAN/README 갱신. specs/2026-12-13-global-next3-specs.md §2(필드·계산·인쇄 CSS·가이드 H2·테스트 기대값 16개) 그대로: 브라우저 인쇄만(PDF 라이브러리 0), 금액은 정수 최소단위, 세금 added/included/none, 견적서에 Included/Not included 인쇄, 공유 링크 없음, Studio CTA는 상수 URL이 빌 때 숨김. 결제·서버·외부 라이브러리·이미지 금지, main 직접 푸시 금지, PR에 390/1280 스크린샷과 node 테스트 출력 첨부.
2) (Global #5) Monomint-Lab/Monomint.Global에 5호 apps/visa-photo/를 추가해줘 — VisaSnap, 여권·비자 사진 규격 검사기. 사진은 업로드 0: File→ImageBitmap→canvas에서만 처리하고 localStorage에도 저장하지 마. 프리셋 6종(us-passport·us-visa·uk-passport·schengen·kr-passport·jp-passport)의 크기·머리범위·배경·디지털 요건은 specs §3-2 표 그대로(출처·확인일 포함), 검사 엔진 spec.js는 순수 함수로 8항목(해상도·머리mm·중심·상단/턱 여백·비율·배경 분류·파일크기), WASM 얼굴검출 금지·FaceDetector 있으면 추정 배치만, 300dpi JPG(600×600 / 413×531)와 4×6·Letter 인화 시트(2·6·20·30장) 내보내기, JPEG 품질 탐색으로 ≤240KB·≤500KB·50KB–10MB 맞추기, 수동 체크리스트 6항목과 면책 고지, 결제는 config.js의 빈 URL 상수(비면 무료 다운로드 유지). tests/visa-photo.test.js 17케이스 통과 후 PR.
3) (Global #6) Monomint-Lab/Monomint.Global에 6호 apps/marketplace-fees/를 추가해줘 — FeeProof, Etsy·Gumroad·Upwork·Fiverr·Paddle 수수료·순수익 계산기. fees.js 상수표는 specs §4-2의 검증된 값만(출처 URL·확인일 2026-12-13 포함, Etsy 규제운영수수료·Upwork 출금료·Gumroad 한국정산은 사용자 입력), 계산은 행별 half-up 반올림, Paddle은 SRP−판매세−5%×SRP−FX, 역산은 같은 compute를 이분법(solvePrice/solveBreakEven), 5개 동시 비교표·CSV·PNG·180일 경과 경고 띠, 가이드 요율 표는 fees.js와 숫자가 같아야 하고(tests/fees-guide.test.js) 테스트 20케이스(예: Etsy $30+$5배송 net 1822, Gumroad $30 net 1633, Paddle $49 VAT20 net 3674, break-even 1044)를 통과한 뒤 PR.
```
