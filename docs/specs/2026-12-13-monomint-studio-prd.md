# Monomint.Studio — 글로벌 유료 SaaS 1호 상세 PRD · 아키텍처 · 결제 연동 설계서

- 작성: 2026-12-13 · 꼬망(피클) · **Draft v1.0 / 구현 착수용**
- 대상 저장소: `Monomint-Lab/Monomint.Studio` (Carpe.diem 님이 생성 예정)
- 읽는 사람: 🌸 소피(Claude Duet, 구현) · 🐹 햄찌(Claude Code, 리뷰·QA) · 꼬망(총괄) · Carpe.diem(결정)
- 참고: `projects/web-arcade/docs/sources-index.md` · `Monomint.Web-Arcade/DESIGN.md` · `sources-index.md`
- 이 문서의 지위: **결정된 것은 결정으로, 확인이 필요한 것은 "확인 필요"로 표시**한다. 표시 없는 서술은 이 문서가 정한 사양이다.

---

## 0. 30초 요약

프리랜서가 클라이언트를 만나면 반복해서 하는 일이 셋이다. **제안서 쓰기 → "이것도 해줄 수 있죠?"를 처리하기 → 인보이스 보내고 돈 받기.** 지금은 이 셋이 서로 다른 문서·기억·카톡에 흩어져 있어서, 프리랜서는 "작은 부탁" 하나하나를 무료로 떠안는다. Monomint.Studio는 **하나의 클라이언트 작업(engagement)에서 세 문서를 같은 데이터로 굴리는 마이크로 스위트**다. 제안서의 "범위 밖" 목록이 그대로 스코프 가드의 판정 기준이 되고, 승인된 변경 지시서가 그대로 인보이스 라인이 된다.

| 항목 | 결정 |
| --- | --- |
| 공개 제품명 | **MonoMint Studio** (리포지토리명과 동일. 별도 브랜드명은 §17에서 Carpe.diem 결정) |
| 한 줄 정의 | "Proposals, scope, and invoices — one line of client work." |
| 3개 모듈 | ① Proposal(1페이지 제안서) ② Scope Guard(변경 지시서·클라이언트 회신) ③ Invoice & Tax-Ready Pack |
| 무료 | 공유·내보내기 **월 3건**, 워터마크, 링크 7일 만료, 브랜딩 없음 |
| Pro | **$9/월 · $79/년(27% 할인) · $29 평생(선착순 100명, 이후 $49)** — 무제한·워터마크 제거·커스텀 브랜딩·영구 링크·PDF·AI 프롬프트 팩·클라이언트 승인·읽음 확인 |
| 스택 | React 19 + Vite + Tailwind v4 + Supabase Free(Auth/Postgres/RLS) + Cloudflare Pages(정적+Functions) |
| 결제 | 제공자 중립 어댑터(`src/lib/billing.ts`) · **1순위 Paddle, 2순위 Polar** (§11 검증 근거) |
| AI 비용 | **서버에서 LLM을 호출하지 않는다.** "AI Ops"는 프롬프트 팩 + 붙여넣기 회수 방식 → 원가 $0 |
| 유지비 | 사용자 1,000명까지 **$0/월**, 자동 일시정지 방지 크론 포함 (§8) |
| 1/9 목표 | M0~M4: 결제 포함 전 기능 라이브, 무료 도구로 유입, 유료 전환 배선 완료 |

**이 문서로 바로 할 수 있는 일**: 소피에게 §15의 1줄 지시문을 주면 D0에 리포지토리 골격·배포·결제(Mock)까지 서고, 다음 날 Carpe.diem 님이 결제 코드를 가져오면 §10의 어댑터에 한 파일만 채워 넣으면 라이브 결제가 된다.

---

## 1. 이 문서가 정한 결정 (근거 포함)

| # | 결정 | 근거 | 확정자 |
| --- | --- | --- | --- |
| D1 | 컨셉은 "Client & AI Ops Micro-Suite" 중 **제안서·스코프·인보이스 3종**으로 자른다 | 셋이 같은 데이터(engagement)를 공유해 한 제품으로 묶이는 유일한 조합. CRM·시간관리·계약 전체를 넣으면 4주 안에 못 끝나고 경쟁사(HoneyBook·Bonsai) 정면 충돌 | 이 문서 |
| D2 | 무료 티어는 "생성"이 아니라 **"공유·내보내기 3건/월"** 을 센다 | 사용자는 만들 때가 아니라 **클라이언트에게 보낼 때** 돈을 낸다. 무제한 미리보기 → 첫 성공 경험 → 4번째 공유에서 결제 벽 | 이 문서 |
| D3 | 서버 LLM 호출 없음. AI는 **프롬프트 팩 + 결과 붙여넣기** | (a) 1/9 이후 유지비 0원 원칙과 정면 충돌하는 유일한 항목이 토큰비다 (b) 사용자는 이미 ChatGPT/Claude 구독을 갖고 있다 (c) 남용·요금 폭탄·프롬프트 주입 리스크가 사라진다 | 이 문서 |
| D4 | 결제 제공자는 **Paddle 1순위 / Polar 2순위**, 코드는 중립 어댑터 | §11: Stripe는 한국 사업자 가입 불가, Lemon Squeezy는 종료 절차 중. 두 곳 모두 MoR이라 해외 부가세를 대신 처리 | 이 문서(제안) · **가입은 Carpe.diem** |
| D5 | PDF는 라이브러리 없이 **인쇄용 CSS + 브라우저 인쇄** | 0KB 추가, 서버 0회, 품질 충분. `@react-pdf` 계열은 번들 +400KB | 이 문서 |
| D6 | 마케팅 페이지는 **빌드 시 정적 생성(vite-react-ssg)**, 앱 화면은 SPA | 유입의 전부가 검색이다. SPA 빈 HTML은 색인·LCP 모두 불리 | 이 문서 |
| D7 | 광고 없음 | 유료 SaaS 랜딩에 애드센스를 붙이면 신뢰·전환·심사 모두 손해. 광고는 기존 아케이드 사이트에만 | 이 문서 |
| D8 | 다크 기본 + **라이트 모드 제공**(앱 한정) | 유료 도구는 사무실·인쇄 맥락이 있어 라이트 수요가 실재. 기존 "라이트 금지" 규칙의 예외이며, 토큰은 하나만 쓰고 명도만 뒤집는다 | 이 문서 |
| D9 | 클라이언트는 **로그인하지 않는다** | 링크만 열면 보인다. 이게 HoneyBook·Bonsai 대비 최대 차별점 | 이 문서 |
| D10 | 3개 모듈 외 기능(팀 좌석·결제 수취·전자서명·계약서 생성)은 v1 금지 | 범위 폭발 방지. v2 후보로만 남긴다 | 이 문서 |
| D11 | 평생권은 **선착순 100명 $29**, 이후 $49 | 초기 현금·리뷰 확보. 유지비가 $0라 평생권이 적자나지 않는다(지원 비용만) | 이 문서(가격은 Carpe.diem 변경 가능) |
| D12 | 제품명은 v1에서 저장소명 그대로 `MonoMint Studio` | 브랜드 비용 0. 별도 이름이 필요하면 §17-1 | Carpe.diem(1줄로 변경 가능) |

---

## 2. 왜 이 제품인가

### 2-1. 지금 프리랜서가 실제로 새는 돈

1. **스코프 크립**: "이것도 살짝만"이 반복되면 프로젝트 수익률이 30~50% 날아간다. 그런데 거절하는 말을 쓰는 데 심리적 비용이 커서 그냥 해준다.
2. **제안서 지연**: 잘 쓴 제안서 한 장이 계약률을 올리는데, 만드는 데 2~3시간이 걸려 미룬다.
3. **입금 지연**: 인보이스 보내고 2주 뒤 리마인더 쓰는 걸 잊는다.

이 셋은 **한 클라이언트, 한 프로젝트**라는 같은 데이터에서 나온다. 그래서 하나의 도구로 묶는 것이 자연스럽고, 각각을 따로 파는 경쟁사(제안서 툴·인보이스 툴)보다 "클라이언트 한 명을 끝까지"라는 축이 선명하다.

### 2-2. 경쟁 지형과 우리 자리

| 경쟁 | 가격 | 그들이 못 하는 것 / 우리가 이기는 것 |
| --- | --- | --- |
| HoneyBook | $36~$79/월 | 미국 중심, 클라이언트 계정·결제 수취 전제, 무겁다 |
| Bonsai | $25~$39/월 | 기능 과다(회계·계약·CRM), 무료 티어 약함 |
| Canva Docs / Notion 템플릿 | $0~$15 | 데이터가 안 이어진다. 스코프 판정·인보이스 연결 없음 |
| Google Docs + 수작업 | $0 | 시간이 든다. "범위 밖" 목록을 매번 새로 쓴다 |
| 스코프 계산기 단품 사이트 | 무료 | 계산만 하고 문서로 이어지지 않는다 |

**우리 자리**: 올인원이 아니라 **"클라이언트 1명을 위한 3장의 문서"**. 가격은 경쟁의 1/3, 시작은 로그인 없이 30초. "HoneyBook을 쓰기엔 내가 너무 작다"는 사람이 정확한 타깃이다.

### 2-3. 왜 사람이 돈을 내는가

- $9는 "고민하는 비용"보다 싸다. 한 번의 스코프 크립(2시간 × 시급 $60 = $120)만 막아도 13개월치다.
- 지불 동기는 "기능"이 아니라 **① 손실 회피(스코프) ② 전문성(제안서·인보이스의 겉모습) ③ 귀찮음 제거(리마인더·문구)**.
- 그래서 랜딩의 주 메시지는 기능 목록이 아니라 **"한 번의 '작은 부탁'이 공짜가 되지 않게"** 여야 한다.

### 2-4. 유입 구조 (검색이 전부)

무료 계산기 1개 + 가이드 10편이 SEO 입구이고, 계산기 결과물을 클라이언트에게 보내는 순간이 바이럴 루프다. §13에 키워드·문서 목록을 고정했다.

### 2-5. 스튜디오 모토와의 정합

| 모토 | 이 제품에서 |
| --- | --- |
| 인간을 더 인간답게 | AI가 결정하지 않는다. 판정 근거를 칩으로 보여 주고, 마지막 결정은 사람이 한다 |
| 최대한 니치하게 | "프리랜서의 스코프 크립"이라는 좁고 아픈 지점 하나 |
| 해외 포함 | 영어 우선 UI, USD 가격, MoR로 해외 부가세 처리 |
| 1/9 이후 유지비 0원 | 서버 LLM 없음·무료 티어만·자동 일시정지 방지 크론 (§8-3, §8-4) |
| 광고 없음 | 유료 제품에는 광고를 넣지 않는다(§1 D7) |

---

## 3. 타깃과 JTBD

### 3-1. 1차 타깃 (전환의 80%)

**"1인 프리랜서 디자이너·개발자·카피라이터, 월 2~6건 프로젝트, 시급 $40~$120, 영어권"**
- 클라이언트는 대부분 중소기업·스타트업 담당자 1명.
- 계약서는 있지만 "범위"가 느슨하다. 변경 요청은 이메일·슬랙·카톡으로 온다.
- 쓰는 도구: Notion/Google Docs, Stripe/PayPal 인보이스, 엑셀.

### 3-2. 2차 타깃

- **소규모 에이전시(2~5명)**: 대표가 제안서를 쓰고, 주니어가 스코프 판정을 한다. → v2 팀 좌석 후보.
- **크리에이터(영상·사진·일러스트)**: 수정 라운드가 곧 스코프. "수정 3회 초과" 규칙이 그대로 먹힌다.
- **한국 프리랜서**: 국내는 세금·인보이스 요건이 달라 v1은 영어 우선. 한국어 UI는 있되 세금 필드는 "직접 입력"으로 둔다(§12).

### 3-3. JTBD 문장

> "클라이언트가 '이것도 되나요?'라고 물었을 때, **기분 상하지 않게, 그런데 공짜는 아니라고** 3분 안에 답하고 싶다. 그리고 그 답이 나중에 인보이스에 그대로 붙었으면 좋겠다."

> "제안서를 보낼 때 '이 사람은 일을 정리해서 하는 사람'으로 보이고 싶다. 예쁜 템플릿을 찾아 헤매는 데 시간을 쓰고 싶지 않다."

### 3-4. 안티 타깃 (일부러 잡지 않는다)

- 클라이언트 결제를 대신 받아주길 원하는 사람(→ 결제 대행 = KYC·수수료·분쟁, v1 금지)
- 팀 협업·권한 관리가 필요한 조직
- 계약서 법률 검토가 필요한 사람

---

## 4. 제품 정의 — 하나의 데이터 줄기, 세 장의 문서

```
Client ──< Engagement ──< Document(proposal | change_order | invoice)
                 │                 │
                 └── scope_items[] └── payload(JSONB) ── 공개 링크(/p·/c·/i/{slug})
                 └── rate, revision_rounds, currency
```

- **Engagement = 클라이언트 1명 + 프로젝트 1개.** 모든 문서는 여기 매달린다.
- **scope_items** = "무엇이 포함인가"의 목록. 제안서에 그대로 인쇄되고, 스코프 가드의 판정 기준이 된다.
- **Document.payload** = 문서 종류별 JSON. 스키마는 §9-3.
- 문서 상태: `draft → sent → accepted | declined → invoiced → paid | void`.

### 4-1. 모듈 ① Proposal — 1페이지 제안서

**입력 (한 화면, 6블록)**
| 블록 | 필드 | 기본값·규칙 |
| --- | --- | --- |
| 누구에게 | client_id(신규 생성 가능), 받는 사람 이름·이메일 | 클라이언트 1명당 1개 |
| 무엇을 | 프로젝트 제목, 한 줄 결과(outcome), 산출물 3~8개(이름·설명·선택 가격) | 산출물은 드래그로 순서 변경 |
| 언제 | 시작일, 납기일, 마일스톤(선택) | 납기일은 영업일 기준 표시 |
| 얼마에 | 통화, 가격, 결제 일정(50/50 · 3분할 · 완불), 수정 라운드 수(기본 2) | 가격은 "시급 × 예상시간" 자동 제안 버튼 제공 |
| 무엇이 아닌가 | **범위 밖 목록 3~6개** (체크박스 프리셋 + 직접 입력) | 예: "3번째 수정 라운드", "신규 페이지 추가", "A 플랫폼에서 B로 이전" |
| 조건 | 견적 유효기간(기본 14일), 결제 조건(Net 7/14/30) | |

**출력 (`/p/{slug}`)**: 로그인 없는 1페이지.
1. 상단: 보낸 사람 브랜드(Pro: 로고·색 / 무료: "MonoMint Studio" 워터마크)
2. 제목 + 한 줄 outcome (큰 글씨)
3. 산출물 표(이름 · 설명 · 포함/선택)
4. 타임라인 (시작 → 마일스톤 → 납기)
5. 가격 카드 (총액 · 결제 일정 · 유효기간)
6. **Included / Not included 2단 목록** — 이 화면이 제품의 심장이다
7. 수락 버튼: Pro는 `Accept this proposal`(이름 입력 → 기록), 무료는 `Reply to accept`(mailto)
8. 하단: 보낸 사람 이름·이메일, "Made with MonoMint Studio"(무료만)

**Pro 전용**: PDF(인쇄), 영구 링크, 비밀번호, 승인 기록·읽음 확인, 커스텀 브랜딩.

### 4-2. 모듈 ② Scope Guard — "이것도 되나요?"를 3분에 정리

이 제품의 훅(hook)이다. 계산기만 무료로 공개해 유입을 만들고, 결과를 문서로 저장할 때 계정이 필요하다.

**입력**
1. engagement 선택 (또는 무료 계산기에서는 시급만 입력)
2. 클라이언트가 보낸 문장 붙여넣기 (예: "Can you also add a pricing page and change the header?") — **선택 사항**. 없으면 카테고리 칩으로 직접 고른다.
3. 카테고리 칩 (복수 선택, 기본 시간 프리셋):
   | 칩 | 기본 시간 | 비고 |
   | --- | --- | --- |
   | 문구 수정 | 1h | 라운드 내면 포함 |
   | 새 섹션 | 2h | |
   | 새 페이지 | 4h | |
   | 디자인 시안 추가 | 3h | |
   | 연동/API | 6h | |
   | 플랫폼 이전 | 8h | |
   | 회의 1회 | 0.5h | |
   | 수정 라운드 초과 | 2h/회 | engagement.revision_rounds 기준 |
   | 일정 앞당김(러시) | +30% | 배수 |

**판정 (결정적 규칙, LLM 없음)**

`engagement.scope_items`는 `{label, category, limit?}` 목록이고, 입력도 같은 `category`를 갖는다. 그래서 판정은 순수 함수 `classify(input, engagement)` 하나로 끝난다.

```
1) 입력 카테고리가 scope_items.category 에 있고 used_rounds < revision_rounds
      → IN SCOPE          (무료. "이번 라운드 안에서 처리")
2) 수정 라운드 요청인데 used_rounds >= revision_rounds
      → OUT OF SCOPE       (라운드 초과, +2h/회)
3) 새 페이지·연동·플랫폼 이전 등 scope 에 없는 카테고리
      → OUT OF SCOPE       (가격·지연 산출)
4) 기존 산출물을 대체하거나 범위를 바꾸는 요청(문구에 replace/change instead/switch 등)
      → NEEDS DECISION     (체크리스트 3문항: 대체인가? 일정 영향? 라운드 소진?)
5) 그 외
      → NEEDS DECISION
```

- 우선순위는 위에서 아래(1→5). 같은 요청에 여러 카테고리가 섞이면 **가장 강한 판정**을 택한다(OUT_OF_SCOPE > NEEDS_DECISION > IN_SCOPE).
- 문장에서 카테고리를 추출하는 것은 **키워드 사전 + 칩 선택**이다. 자유 문장 파싱이 실패하면 칩을 직접 고르게 하고, "자동 분류"라고 주장하지 않는다.
- 금액 = Σ(시간 × 시급) × 러시 배수, 최소 청구 단위 0.5h.
- 지연일 = Σ(시간) ÷ 1일 가용시간(기본 6h), 올림.
- 판정 근거를 **칩으로 노출**한다("새 페이지 +4h · 라운드 2/2 사용"). 블랙박스 금지.

**출력 (`/c/{slug}` Chapter Order 카드)**
```
Change Order #3 — Acme Inc.
요청: "가격 페이지 추가 + 헤더 변경"
판정: OUT OF SCOPE — 새 페이지(4h) · 디자인 변경(2h)
금액: $360   일정: +1일   결제: 다음 인보이스에 합산
[Approve $360]  [Ask a question]        ← Pro만 버튼, 무료는 회신 문구 복사
```
+ **클라이언트 회신 문구 3종** (Warm / Firm / Short) — 복사 버튼. 영어 기본, 한국어 토글.
+ **AI 프롬프트 팩**: "아래 클라이언트 메시지를 더 부드럽게 바꿔줘" 류의 프롬프트를 복사해 자기 ChatGPT/Claude에 붙여넣고, 돌아온 문장을 카드에 붙여넣는 입력칸(Pro). **앱은 AI를 호출하지 않는다.**

**무료 공개 도구** `/tools/scope-creep-calculator`: 위 입력 1·2·3만으로 동작, 저장 없음(localStorage), 결과 카드에 워터마크 + "Make it official" CTA. 이 페이지가 SEO·바이럴 입구다.

### 4-3. 모듈 ③ Invoice & Tax-Ready Pack

**입력**: engagement + 승인된 변경 지시서 선택 → 라인 자동 생성.
- 라인 = 제안서 산출물(마일스톤 단위) + 승인된 change order
- 필드: 인보이스 번호(사용자별 `INV-2026-0001` 자동, 수정 가능), 발행일, 납기(Net 7/14/30), 통화, 세금 모드, 메모, 은행/결제 안내문
- **세금 모드**: `No tax` / `VAT·GST %` / `Reverse charge (EU B2B)` / `Out of scope (0%)` — 요율은 사용자가 입력. **앱이 세법을 판단하지 않는다**는 문구를 화면에 고정.
- **"회계사에게 넘길 CSV"**: 연도별 · 클라이언트별 · 통화별 합계, 발행/입금 상태. 통화가 섞이면 환율 열은 비우고 "직접 입력" 안내.
- **리마인더 팩**: 납기 3일 전 / 납기일 / +7일 / +14일 4단계 문구(영·한). 복사해서 보내는 방식. Pro는 "보냄 표시" 체크와 다음 리마인더 예정일 표시.
- 상태: `draft → sent → paid → void`. 입금은 **수동 체크**(v1에서 결제 수취 없음).

**v1에서 하지 않는 것**: 카드 결제 링크, 세금 자동 계산, 전자세금계산서, 회계 소프트웨어 연동.

### 4-4. AI 프롬프트 팩 (Pro)

"AI Ops"의 실체. 서버 비용 0으로 AI 가치를 준다. 30개 내외, 영어/한국어 각각.

| 묶음 | 개수 | 예 |
| --- | --- | --- |
| 제안 | 6 | 통화 메모 → 제안서 초안 / 가격 근거 문장 / 범위 밖 목록 뽑기 |
| 스코프 | 8 | 변경 요청 분류 / 정중한 거절 / 가격 인상 통보 / 라운드 초과 안내 |
| 인보이스·수금 | 6 | 1차 리마인더 / 3차 독촉 / 분할 결제 제안 / 인상된 요율 공지 |
| 클라이언트 관리 | 6 | 킥오프 메일 / 진행 보고 / 지연 사과 / 프로젝트 종료·후기 요청 |
| 가격·포지셔닝 | 4 | 시급→프로젝트가 전환 / 패키지 설계 / 레퍼런스 요청 |

각 항목은 `{{client}}`·`{{project}}`·`{{scope}}`가 engagement 값으로 자동 치환된 상태로 복사된다. **복사 버튼 = Pro 게이트.**

---

## 5. 무료 / Pro 경계와 가격

### 5-1. 경계표

| 기능 | Guest(로그인 없음) | Free(계정) | Pro |
| --- | --- | --- | --- |
| 스코프 계산기 | ✅ | ✅ | ✅ |
| 제안서·인보이스 작성·미리보기 | ✅(브라우저 저장) | ✅ 클라우드 저장 | ✅ |
| 공유 링크 | ❌ | 월 3건 · **7일 만료** | 무제한 · 영구 |
| PDF(인쇄) | 워터마크 | 워터마크 | 워터마크 없음 |
| 클라이언트 수락·승인 버튼 | ❌ | ❌ | ✅ |
| 읽음 확인(언제 열었나) | ❌ | ❌ | ✅ |
| 커스텀 브랜딩(로고·색·보낸이) | ❌ | ❌ | ✅ |
| AI 프롬프트 팩 | 맛보기 3개 | 맛보기 3개 | 30개 |
| CSV(회계사용) | ❌ | ❌ | ✅ |
| 클라이언트·작업 수 | 1 | 3 | 무제한 |
| 좌석 | 1 | 1 | 1 (v2에서 팀) |

- 계정 수: **월 3건은 공유 링크 생성 + PDF 내보내기를 합쳐 센다**(`exports`). 초안 저장은 무제한 — "만들다 만 게 벽에 막히는" 경험을 없앤다.
- 무료 링크 7일 만료는 **삭제가 아니라 만료**로 처리하고, 만료 화면에서 "소유자에게 다시 요청" + 소유자에게는 업그레이드 안내를 띄운다.

### 5-2. 가격

| 플랜 ID | 표시 | USD | 결제 | 비고 |
| --- | --- | --- | --- | --- |
| `free` | Free | $0 | — | |
| `pro_monthly` | Pro · Monthly | $9 | 매월 | |
| `pro_yearly` | Pro · Yearly | $79 | 매년 | 월 $6.58, "Save 27%" |
| `lifetime` | Founding Lifetime | $29 | 1회 | **선착순 100명**, 이후 $49 |

- 통화 표시는 USD 기준. Paddle/Polar가 구매자 국가에 맞춰 KRW·EUR로 현지화(제공자 기능).
- 세금은 MoR이 표시·징수한다(§11). 화면에는 "Tax included where applicable" 한 줄.
- **환불**: 14일 무조건 환불(§12). 평생권 포함.
- **체험판 없음**: 무료 티어가 곧 체험판이다. 카드 등록 없이 시작.

### 5-3. 전환 설계 (어디서 벽을 만나나)

| 순간 | 무료 사용자가 보는 것 | Pro가 주는 것 |
| --- | --- | --- |
| 4번째 공유 클릭 | "이번 달 3건을 다 썼어요. Pro는 무제한이고 워터마크가 사라집니다." | 즉시 공유 |
| 클라이언트가 링크를 열 때 | 하단 워터마크 "Made with MonoMint Studio" | 자기 로고 |
| 링크 만료 7일 | "이 링크가 만료됐어요" | 영구 |
| 수락 버튼 없음 | "회신으로 수락" | 원클릭 수락 기록 |
| 프롬프트 4번째 | 잠금 + 미리보기 1줄 | 30개 |

결제 벽은 **딱 한 번, 가치를 확인한 직후**에만 세운다(생성 시점 금지).

---

## 6. 핵심 플로우

### 6-1. 첫 90초 (Guest → 첫 공유)

```
랜딩 → "Scope Creep Calculator" (무료 도구)
  → 시급 $60 입력, "Can you also add a pricing page?" 붙여넣기
  → 3초: OUT OF SCOPE · 6h · $360 카드
  → [Copy the reply]  ← 여기서 이미 가치 획득
  → [Make it official →]  → Google/이메일 로그인(또는 익명)
  → 제안서로 승격: 클라이언트명·프로젝트명만 입력
  → [Share link]  (1/3 사용)
  → 클라이언트가 링크를 연다 (읽음 기록)
```
설계 원칙: **로그인은 가치를 본 뒤에 요구한다.** 랜딩 첫 화면에 회원가입 버튼을 크게 두지 않는다.

기술 메모: 초안은 `localStorage`(키 `monomint.studio.draft.v1`)에 먼저 쓰고, 로그인 시점에 **Supabase 익명 로그인 → `linkIdentity`**로 이어받아 서버에 업로드한다. 이메일·Google 로그인으로 새 세션을 만들면 익명 사용자의 초안이 끊기므로, 반드시 `linkIdentity` 경로를 쓴다. 실패하면 "초안을 이 계정으로 옮길까요?" 확인 후 복사한다.

### 6-2. 스코프 판정 → 변경 지시서 → 인보이스

```
클라이언트 메일 도착 → /app/engagements/{id}/scope
  → 메일 붙여넣기 → 칩 자동 추천 → 판정 확인 → 금액·지연 확정
  → [Create change order] → 링크 복사 → 클라이언트가 Approve
  → 인보이스 작성 시 "승인된 변경 2건" 체크 → 라인 자동 합산 → 발행
  → 리마인더 팩에서 1차 문구 복사 (D-3)
```

### 6-3. 결제

```
[Upgrade] → /app/billing → 플랜 카드 → [Go Pro]
  → billing.startCheckout({plan, userId}) → 제공자 호스팅 체크아웃(리다이렉트 또는 오버레이)
  → 결제 완료 → successUrl(/app/billing/success?checkout=...)
  → 웹훅(subscription.created) → entitlements 갱신
  → 앱이 entitlements를 재조회(최대 5초 폴링 1회) → Pro 배지
```
- 결제 성공 화면은 웹훅을 기다리지 않고 **"확인 중"** 상태를 먼저 보여 준다(웹훅 지연 5~30초 대비).
- 웹훅이 60초 내 오지 않으면 `restore` 버튼을 노출: 이메일로 고객 조회 → 제공자 API로 구독 확인 → 수동 반영.

### 6-4. 해지·환불·복구

- 해지: 제공자 고객 포털(`/api/billing/portal`)로 이동. 우리 앱에서 해지 플로우를 직접 만들지 않는다(MoR 정책·세금 일관성).
- 해지해도 **기간 말까지 Pro 유지**, 이후 free로 강등. 데이터는 삭제하지 않고 초과분만 읽기 전용.
- 환불: 앱은 `mailto:support@…?subject=Refund` 링크만. 실제 환불은 제공자 대시보드에서 Carpe.diem이 처리.
- 복구(`restore purchase`): 평생권은 이메일 + 주문번호로 조회, 구독은 포털에서 카드 갱신.

---

## 7. 화면 · UX 스펙

### 7-1. 라우트

| 경로 | 렌더 | 목적 |
| --- | --- | --- |
| `/` | SSG | 랜딩(히어로·데모 GIF 대신 정적 목업·가격·FAQ) |
| `/pricing` | SSG | 가격·비교표·환불 |
| `/tools/scope-creep-calculator` | SSG+CSR | 무료 훅(로그인 없음) |
| `/guides`, `/guides/{slug}` | SSG | SEO 10편(§13) |
| `/legal/{privacy,terms,refund}` | SSG | 법적 고지 |
| `/auth` | CSR | Google · 이메일 코드 · 익명 |
| `/app` | CSR | 대시보드(사용량 미터, 최근 문서, 다음 할 일) |
| `/app/clients/{id}` | CSR | 클라이언트 상세 |
| `/app/engagements/{id}` | CSR | 탭: Scope · Change orders · Invoices |
| `/app/new/{proposal\|change-order\|invoice}` | CSR | 작성 마법사(3~4스텝) |
| `/app/billing`, `/app/billing/success` | CSR | 플랜·영수증·포털 |
| `/p/{slug}`, `/c/{slug}`, `/i/{slug}` | CSR(공개) | 클라이언트가 보는 문서 |
| `/api/health` | Function | Supabase keep-alive |
| `/api/billing/{checkout\|portal\|restore\|webhook}` | Function | §10 |

### 7-2. 디자인 토큰 (MonoMint 확장)

기존 `brand.css`의 `--mm-*`를 그대로 쓰고, 라이트 모드와 제품용 밀도만 추가한다. **두 번째 포인트색 금지**는 유지한다.

```css
:root[data-theme="dark"]{
  --bg:#060809; --bg-2:#0b0f10; --panel:rgba(255,255,255,.035);
  --ink:#f0f4f2; --soft:#b6c1be; --dim:#7f8a87;
  --line:rgba(255,255,255,.085); --line-2:rgba(255,255,255,.15);
  --mint:#38f2c7; --mint-ink:#04120e; --coral:#ff7a6b;
}
:root[data-theme="light"]{
  --bg:#f7f9f8; --bg-2:#ffffff; --panel:#ffffff;
  --ink:#0b1512; --soft:#3d4b47; --dim:#5f6f6a;
  --line:rgba(6,8,9,.10); --line-2:rgba(6,8,9,.18);
  --mint:#0f9f84; --mint-ink:#ffffff; --coral:#d24a3a;
}
```
- 라이트에서 `#38f2c7`을 글자·링크에 쓰지 않는다(대비 1.9:1). 채움 전용으로만, 그 위 글자는 `--mint-ink`.
- 활자: 기존 5단계(`h1/h2/h3/body/caption`) 그대로. 제품 화면은 `body` 14px까지 허용.
- 밀도: 카드 패딩 16~20px, 표 행 44px, 터치 타깃 44px, 라운드 카드 16px·버튼 12px·칩 999px.
- 아이콘: 인라인 SVG 1.7px stroke만. 아이콘 폰트·이모지 아이콘 금지(브랜드 마크 제외).

### 7-3. 모션 (rea 참고)

| 상황 | 값 |
| --- | --- |
| 기본 전환 | 180ms `cubic-bezier(.2,.7,.2,1)` |
| 카드 삽입·판정 배지 | 240ms, `translateY(6px)→0` + `opacity` |
| 숫자 변경(금액) | 400ms 카운트업, `prefers-reduced-motion`이면 즉시 |
| 시트·모달 | 220ms 아래→위, 배경 스크림 `rgba(0,0,0,.5)` |
| 금지 | 패럴랙스, 장식용 무한 애니메이션, 스크롤 하이재킹, 3D 틸트 |

### 7-4. 상태 설계 (모든 화면 공통)

| 상태 | 규칙 |
| --- | --- |
| 로딩 | 300ms 이내면 스피너 없음(깜빡임 방지). 이후 스켈레톤 |
| 빈 상태 | "무엇을 하면 되는지" 1문장 + 주 버튼 1개 |
| 에러 | 원인 1줄 + 재시도 + (결제면) 지원 메일. 스택트레이스 노출 금지 |
| 오프라인 | 상단 띠 "오프라인 — 저장 안 됨", 초안은 localStorage에 보존 |
| 권한 없음(무료가 Pro 기능) | 잠금 카드 + Pro 혜택 1줄 + `See plans` (모달 아님, 인라인) |
| 한도 도달 | 사용량 미터 + "다음 달 1일 리셋" + 업그레이드 |

### 7-5. 카피 톤

- 영어 우선. 짧은 문장, 동사로 시작, 과장 금지("revolutionary"·"10x" 금지).
- 숫자는 구체적으로("in 90 seconds", "3 documents a month").
- 한국어는 직역이 아니라 같은 뜻의 자연스러운 문장.
- 금지: "AI가 알아서 다 해줍니다" — 실제로는 프롬프트를 주는 것이므로 **"AI에게 시킬 말을 대신 써 줍니다"**로 정확히 쓴다.

### 7-6. 랜딩 구성 (위→아래)

1. 상단 바: 로고 · Pricing · Guides · Calculator · `Sign in` · `Start free`
2. Hero: H1 `Stop doing "small favors" for free.` / 서브 `Turn a client brief into a proposal in 90 seconds — then price every extra request before you say yes.` / CTA `Price an extra request — free` + `See a sample proposal`
3. 3단 증거: `Paste the message` → `Get the price` → `Send the change order` (정적 목업 3장, 실제 UI 스크린샷 대신 CSS 목업)
4. "Included / Not included" 화면 클로즈업 (제품의 심장을 먼저 보여 준다)
5. 가격 3카드 + `Founding lifetime $29 · 100 seats`
6. FAQ 6문항(로그인 필요? 클라이언트도 가입? 환불? 세금? AI? 데이터는 어디에?)
7. 푸터: `by Carpe.diem` · Privacy · Terms · Refund · 상태 페이지

---

## 8. 아키텍처

### 8-1. 그림

```
[브라우저]
  React 19 + Vite + Tailwind v4  ──빌드──▶  Cloudflare Pages (정적, 무제한 대역폭)
        │                                        │
        ├─ supabase-js (anon key) ──▶ Supabase Postgres + Auth + Storage
        │      └ RLS: 본인 행만 / 공개문서는 RPC 1개로만
        │
        └─ /api/*  ──▶ Cloudflare Pages Functions (무료 100k req/일)
                             ├ /api/health              → Supabase keep-alive
                             ├ /api/billing/checkout    → (필요 시) 세션 생성
                             ├ /api/billing/portal      → 고객 포털 링크
                             ├ /api/billing/restore     → 이메일로 구매 복구
                             └ /api/billing/webhook     → 서명검증 → 정규화 → entitlements upsert
                                                              │
                                                              └ service_role (서버에만)
[결제 제공자] Paddle / Polar / Stripe  ──webhook──▶ /api/billing/webhook
```

**왜 GitHub Pages가 아닌가**: ① Functions 같은 서버 실행이 없어 결제 웹훅을 받을 수 없다(웹훅 시크릿을 브라우저에 둘 수는 없다) ② GitHub Pages는 상업적 이용에 제한이 있다. Cloudflare Pages는 정적 대역폭 무제한 + Functions 무료 한도로 **같은 $0**을 유지하면서 웹훅을 받는다. 정적 부분만 GitHub Pages에 두는 혼합 구성은 오리진이 갈라져 쿠키·CORS·sitemap이 복잡해지므로 쓰지 않는다.

### 8-2. 핵심 원칙 6개

1. **비밀키는 브라우저에 절대 들어가지 않는다.** `SUPABASE_SERVICE_ROLE_KEY`·제공자 API 키·웹훅 시크릿은 Cloudflare Pages 환경변수에만 둔다. `VITE_` 접두사가 붙은 값은 전부 공개값으로 취급한다.
2. **권한은 DB가 결정한다.** 화면의 `isPro` 불리언은 표시용일 뿐이고, 실제 제한은 `consume_export()` RPC와 RLS가 건다.
3. **결제 제공자는 한 겹 뒤에 숨는다.** 앱 코드는 `billing.startCheckout()`·`useEntitlement()`만 안다. 제공자 교체 = `src/lib/billing.ts` 수정.
4. **서버 LLM 없음.** 토큰비 0. 나중에 넣더라도 Pro 게이트 + 일일 상한 + Workers AI 무료 한도 안에서만.
5. **마케팅은 정적, 앱은 SPA.** 크롤러가 보는 HTML에 실제 콘텐츠와 JSON-LD가 있어야 한다.
6. **모든 외부 실패는 사용자 데이터를 잃지 않는다.** 초안은 항상 localStorage에 먼저 쓰고(디바운스 400ms), 서버 저장은 그 다음이다.

### 8-3. 무료 한도와 비용 (2026-12-13 확인)

| 구성요소 | 무료 한도 | 우리 사용량(사용자 1,000명 추정) | 넘으면 |
| --- | --- | --- | --- |
| Cloudflare Pages 정적 | 요청·대역폭 무제한, 빌드 500회/월 | 빌드 30~60회/월 | 빌드만 주의 |
| Cloudflare Pages Functions | 10만 요청/일 | 평시 < 2,000/일 | 거의 없음 |
| Supabase DB | 500MB | 문서 1건 2~5KB → 10만 건 ≈ 400MB | 400MB에서 Pro($25) 검토 |
| Supabase MAU | 50,000 | 1,000 | 없음 |
| Supabase Storage | 1GB | 로고 200KB × 300명 ≈ 60MB | 없음 |
| Supabase 무활동 일시정지 | **7일 무활동 시 정지** | `/api/health` 크론으로 방지 | — |
| Resend(매직링크) | 3,000통/월, 100통/일 | 가입 1통 | 없음 |
| GA4 | 무료 | — | — |

**자동 일시정지 방지**: Cloudflare Worker Cron Trigger(무료) 1개 — 매일 09:00 KST `GET https://{도메인}/api/health` → 함수가 `health_ping` 테이블에 1행 insert. Supabase 공식 문서는 "하루 몇 번의 요청이면 충분하다"고 안내하므로 이것으로 정지를 막는다. 크론은 리포지토리의 `workers/keepalive/`에 두고 `wrangler.toml`의 `[triggers] crons = ["0 0 * * *"]`(UTC 00:00 = KST 09:00)로 등록한다.

### 8-4. "1/9 이후 유지비 0원" 체크리스트

| 항목 | 0원 유지 조건 | 깨지는 순간 |
| --- | --- | --- |
| 호스팅 | 정적 + 무료 Functions 한도 | 일 10만 요청 초과(사용자 수만 명) |
| DB | 500MB 이내 + keep-alive 크론 | 400MB 접근 → Pro $25 |
| 인증 | Google OAuth + Resend 무료 | 일 100통 초과(가입 폭증) |
| 결제 | MoR 수수료만(고정비 0) | 없음 — 매출에 비례 |
| AI | **호출 없음** | 프롬프트 팩은 정적 JSON |
| 이메일(영수증) | 제공자가 발송 | 없음 |
| 도메인 | `*.pages.dev` 사용 | 커스텀 도메인 구매 시 연 $10~25 (Carpe.diem 결정) |
| 모니터링 | Cloudflare Analytics + GA4 | 없음 |

**원칙**: 매출이 나기 전에는 유료 플랜으로 올리지 않는다. 올릴 판단 기준은 ① DB 400MB ② 일 요청 8만 ③ 결제 정산 지연으로 인한 CS 증가 — 이 셋 중 하나가 실제로 발생했을 때만.

---

## 9. 데이터 모델

### 9-1. 테이블

| 테이블 | 역할 | 핵심 열 |
| --- | --- | --- |
| `profiles` | 사용자 공개 정보·브랜딩 | `id`(=auth.uid), `email`, `display_name`, `brand jsonb`, `locale` |
| `entitlements` | **요금제의 유일한 진실** | `user_id` PK, `plan`, `status`, `features jsonb`, `current_period_end`, `cancel_at_period_end`, `source`, `provider_customer_id`, `provider_subscription_id`, `updated_at` |
| `clients` | 클라이언트 | `id`, `user_id`, `name`, `email`, `company`, `currency`, `notes` |
| `engagements` | 프로젝트(문서의 부모) | `id`, `user_id`, `client_id`, `title`, `status`, `currency`, `rate_cents`, `revision_rounds`, `scope_items jsonb[]`, `start_date`, `due_date` |
| `documents` | 제안서·변경지시서·인보이스 | `id`, `user_id`, `engagement_id`, `kind`, `slug` unique, `is_public`, `share_expires_at`, `payload jsonb`, `status`, `accepted_at`, `accepted_by`, `version` |
| `document_views` | 읽음 확인 | `document_id`, `viewed_at`, `country`, `ua_hash` |
| `usage_monthly` | 월별 사용량 | `(user_id, period)` PK, `exports int`, `docs int` |
| `billing_events` | 웹훅 원장(멱등·감사) | `id`, `provider`, `provider_event_id` unique, `type`, `payload jsonb`, `processed_at` |
| `health_ping` | keep-alive | `id`, `at` |
| `waitlist` | 평생권 대기(선착순 100) | `email`, `created_at`, `seat_no` |

> 금액은 전부 **정수 센트**(`*_cents`)로 저장한다. 부동소수 금지. 통화는 ISO 4217 3글자.

### 9-2. RLS·함수 (방향)

```sql
-- 1) 본인 행만 읽는다. 쓰기는 service_role(웹훅·서버 함수)만.
alter table public.entitlements enable row level security;
create policy "ent_own_read" on public.entitlements
  for select using (auth.uid() = user_id);

-- clients / engagements / documents / usage_monthly 도 동일 패턴
-- (for all using (auth.uid() = user_id) with check (auth.uid() = user_id))

-- 2) 공개 문서는 RPC 1개로만. payload에서 필요한 키만 골라 돌려준다.
create or replace function public.get_public_doc(p_slug text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare d record; begin
  select * into d from documents
   where slug = p_slug and is_public
     and (share_expires_at is null or share_expires_at > now());
  if not found then return jsonb_build_object('error','not_found'); end if;
  insert into document_views(document_id, ua_hash) values (d.id, null);
  return jsonb_build_object(
    'kind', d.kind, 'payload', d.payload, 'status', d.status,
    'accepted_at', d.accepted_at, 'accepted_by', d.accepted_by,
    'brand', (select brand from profiles where id = d.user_id),
    'expired_at', d.share_expires_at);
end $$;

-- 3) 내보내기 카운터 — 무료 한도의 실제 집행 지점
create or replace function public.consume_export()
returns jsonb language plpgsql security definer set search_path = public as $$
declare v_uid uuid := auth.uid(); v_plan text; v_period text := to_char(now(),'YYYY-MM'); v_used int;
begin
  if v_uid is null then return jsonb_build_object('error','auth_required'); end if;
  select plan into v_plan from entitlements where user_id = v_uid;
  if v_plan in ('pro_monthly','pro_yearly','lifetime') then
    return jsonb_build_object('ok', true, 'unlimited', true);
  end if;
  insert into usage_monthly(user_id, period, exports) values (v_uid, v_period, 0)
    on conflict do nothing;
  update usage_monthly set exports = exports + 1
    where user_id = v_uid and period = v_period and exports < 3
    returning exports into v_used;
  if v_used is null then
    return jsonb_build_object('error','quota_exceeded','limit',3);
  end if;
  return jsonb_build_object('ok', true, 'used', v_used, 'limit', 3);
end $$;
```

- `consume_export()`는 **공유 링크 생성·PDF 내보내기 버튼이 호출하는 유일한 경로**다. 클라이언트에서 `exports < 3`을 판단하지 않는다.
- 공개 문서 조회는 anon 역할에도 허용해야 하므로 `grant execute on function public.get_public_doc(text) to anon, authenticated;`.
- 남용 방지: 같은 IP·UA의 분당 30회 초과 조회는 Cloudflare Rate Limiting Rule(무료 1개)로 차단.

### 9-3. `documents.payload` 스키마

```ts
// kind: 'proposal'
type ProposalPayload = {
  version: 1;
  to: { name: string; company?: string; email?: string };
  title: string; outcome: string;                 // 한 줄 결과
  deliverables: { name: string; detail?: string; price_cents?: number; optional?: boolean }[];
  timeline: { start?: string; milestones?: { label: string; date?: string }[]; due?: string };
  price: { currency: string; total_cents: number };
  payment_plan: { label: string; percent: number }[];   // 50/50 등
  revision_rounds: number;
  included: string[]; not_included: string[];      // ★ 핵심
  terms: { valid_until?: string; net_days: 7 | 14 | 30 };
  from: { name: string; email: string; brand?: Brand };
};

// kind: 'change_order'
type ChangeOrderPayload = {
  version: 1; number: string; engagement_id: string;
  request_text?: string;
  items: { label: string; hours: number; category: CategoryKey }[];
  verdict: 'in_scope' | 'out_of_scope' | 'needs_decision';
  reasons: string[];                               // "새 페이지 +4h" 등 근거 칩
  amount: { currency: string; cents: number };
  delay_days: number;
  decision: { status: 'pending' | 'approved' | 'declined'; at?: string; by?: string; note?: string };
};

// kind: 'invoice'
type InvoicePayload = {
  version: 1; number: string;
  issue_date: string; due_date: string; net_days: number;
  lines: { label: string; qty: number; unit_cents: number; doc_id?: string }[];
  tax: { mode: 'none' | 'rate' | 'reverse_charge'; label?: string; rate_pct?: number };
  currency: string; total_cents: number; tax_cents: number; grand_total_cents: number;
  pay_to: { method: string; details: string };
  reminders: { sent: ('pre' | 'd0' | 'd7' | 'd14')[] };
};
```

- 마이그레이션·타입은 `supabase/migrations/*.sql` + `src/types/documents.ts`로 1:1 유지한다. 스키마 버전은 `payload.version`으로 올린다.

---

## 10. 결제 연동 설계 — 한 파일에 꽂는 어댑터

### 10-1. 구조 (왜 파일이 2개인가)

| 파일 | 실행 위치 | 내용 |
| --- | --- | --- |
| `src/lib/billing.ts` | 브라우저 + Functions 공용 | 타입, `PLANS`, 정규화 이벤트, **제공자 레지스트리**(체크아웃/포털 호출) |
| `src/lib/billing.server.ts` | **Functions 전용** | 웹훅 서명 검증·원시 이벤트 파싱(비밀키 사용) |

**왜 하나로 안 합치나**: 웹훅 시크릿을 쓰는 코드가 브라우저 번들에 들어가면 비밀이 공개된다. Vite는 `import` 그래프를 따라 번들하므로 같은 파일에 있으면 클라이언트로 샌다. 그래서 "구매 버튼 쪽 1파일 + 웹훅 쪽 1파일"로 나눈다. **앱 코드는 이 둘을 직접 부르지 않고 `billing` 파사드만 본다** — 제공자를 바꿀 때 고치는 곳은 이 2파일뿐이다.

### 10-2. `src/lib/billing.ts` (그대로 구현할 계약)

```ts
export type PlanId = 'free' | 'pro_monthly' | 'pro_yearly' | 'lifetime';
export type ProviderId = 'paddle' | 'polar' | 'stripe' | 'mock';
export type EntStatus = 'active' | 'trialing' | 'past_due' | 'canceled' | 'expired';
export type Feature =
  | 'unlimited_exports' | 'no_watermark' | 'custom_brand' | 'permanent_links'
  | 'client_approval' | 'read_receipts' | 'prompt_pack' | 'csv_export';

export interface Plan {
  id: PlanId; name: string; priceCents: number; currency: 'USD';
  interval: 'month' | 'year' | 'none';
  providerPriceId?: string;            // ← 제공자 콘솔의 price/product id
  badge?: string;                      // "Save 27%" / "100 seats"
}

export interface Entitlement {
  userId: string; plan: PlanId; status: EntStatus;
  features: Record<Feature, boolean>;
  currentPeriodEnd: string | null; cancelAtPeriodEnd: boolean;
  source: ProviderId | 'manual'; updatedAt: string;
}

export interface CheckoutRequest {
  plan: PlanId; userId: string; email?: string;
  locale?: 'en' | 'ko';
  successUrl?: string; cancelUrl?: string;
  coupon?: string; metadata?: Record<string, string>;
}
export interface CheckoutResult { mode: 'redirect' | 'overlay'; url?: string; checkoutId?: string; }
export interface PortalResult { url: string; }

export type NormalizedEvent =
  | { type: 'subscription.activated' | 'subscription.renewed' | 'subscription.updated';
      providerEventId: string; occurredAt: string;
      customer: { providerCustomerId: string; userId?: string; email?: string };
      subscription: { providerId: string; planId?: PlanId; status: EntStatus;
                     currentPeriodEnd?: string; cancelAtPeriodEnd?: boolean }; }
  | { type: 'subscription.canceled' | 'subscription.past_due' | 'payment.succeeded'
        | 'payment.failed' | 'refund.issued' | 'dispute.opened';
      providerEventId: string; occurredAt: string;
      customer: { providerCustomerId: string; userId?: string; email?: string };
      subscription?: { providerId: string; planId?: PlanId };
      amount?: { cents: number; currency: string }; };

export interface BillingProvider {
  id: ProviderId;
  plans(): Plan[];
  startCheckout(req: CheckoutRequest): Promise<CheckoutResult>;
  openPortal(req: { userId: string; email?: string; returnUrl?: string }): Promise<PortalResult>;
}

/** 앱이 쓰는 유일한 진입점 */
// 선언 순서 주의: PLANS → PROVIDERS → billing (PROVIDERS가 아래에 정의되므로 이 줄은 파일 맨 끝으로 옮긴다)
export const billing: BillingProvider = PROVIDERS[resolveProvider()];

export const PLANS: Plan[] = [
  { id: 'free', name: 'Free', priceCents: 0, currency: 'USD', interval: 'none' },
  { id: 'pro_monthly', name: 'Pro · Monthly', priceCents: 900, currency: 'USD', interval: 'month', badge: '' },
  { id: 'pro_yearly', name: 'Pro · Yearly', priceCents: 7900, currency: 'USD', interval: 'year', badge: 'Save 27%' },
  { id: 'lifetime', name: 'Founding Lifetime', priceCents: 2900, currency: 'USD', interval: 'none', badge: '100 seats' },
];

function resolveProvider(): ProviderId {
  // 1) 빌드타임 env  2) 없으면 mock (개발)
  return (import.meta.env.VITE_BILLING_PROVIDER as ProviderId) || 'mock';
}
```

> 단독 `tsc` 검사에서 오류가 **정확히 2개**(`Cannot find name 'PROVIDERS'`, `Property 'env' does not exist on type 'ImportMeta'`)만 나오는 것이 정상이다. 앞은 아래 레지스트리 블록이 같은 파일에 있으면 사라지고, 뒤는 `vite/client` 타입을 `tsconfig`의 `types`에 넣으면 사라진다(2026-12-13 실제 검사).

**제공자 레지스트리** — `PROVIDERS` 객체 안의 각 항목이 유일한 교체 지점이다.

```ts
const PROVIDERS: Record<ProviderId, BillingProvider> = {
  paddle: { id: 'paddle', plans: () => PLANS, startCheckout, openPortal },
  polar:  { id: 'polar',  plans: () => PLANS, startCheckout: polarCheckout, openPortal: polarPortal },
  stripe: { id: 'stripe', plans: () => PLANS, startCheckout: stripeCheckout, openPortal: stripePortal },
  mock:   { id: 'mock',   plans: () => PLANS, startCheckout: mockCheckout,   openPortal: mockPortal },
};

// 이 줄이 파일의 마지막 export여야 한다 (위 선언들이 모두 끝난 뒤 평가).
// export const billing: BillingProvider = PROVIDERS[resolveProvider()];
};
```

### 10-3. 제공자별 구현 스케치 (Sophie가 채울 부분)

**Paddle (권장)** — 오버레이 체크아웃이라 서버 체크아웃 호출이 필요 없다.
```ts
function startCheckout(req: CheckoutRequest): Promise<CheckoutResult> {
  return new Promise((resolve, reject) => {
    if (!window.Paddle) return reject(new Error('paddle_js_missing'));
    window.Paddle.Environment.set(import.meta.env.VITE_PADDLE_ENV);   // 'sandbox' | 'production'
    window.Paddle.Initialize({ token: import.meta.env.VITE_PADDLE_CLIENT_TOKEN,
                               eventCallback: (e) => e.name === 'checkout.completed' && close() });
    window.Paddle.Checkout.open({
      items: [{ priceId: planToPriceId(req.plan), quantity: 1 }],
      customer: req.email ? { email: req.email } : undefined,
      customData: { user_id: req.userId, plan: req.plan },
      settings: { locale: req.locale === 'ko' ? 'ko' : 'en', successUrl: req.successUrl },
    });
    resolve({ mode: 'overlay', checkoutId: 'paddle_overlay' });
  });
}
// 포털: Paddle에는 구독 셀프서비스 화면이 없어 서버에서 portal-session 생성
async function openPortal({ userId }: { userId: string }) {
  const r = await fetch('/api/billing/portal', { method: 'POST', headers: authHeader(),
    body: JSON.stringify({ provider: 'paddle', userId }) });
  const j = await r.json(); if (!r.ok) throw new Error(j.error);
  return { url: j.url };
}
```

**Polar** — 체크아웃 세션을 서버에서 만든다(정적 링크로는 `user_id`를 동적으로 못 넣음).
```ts
async function polarCheckout(req: CheckoutRequest): Promise<CheckoutResult> {
  const r = await fetch('/api/billing/checkout', { method: 'POST', headers: authHeader(),
    body: JSON.stringify({ provider: 'polar', ...req }) });
  const j = await r.json(); if (!r.ok) throw new Error(j.error);
  return { mode: 'redirect', url: j.url, checkoutId: j.id };
}
```

**Stripe** (한국 법인으로는 계정 불가 — §11. 미국 법인 보유 시에만)
```ts
async function stripeCheckout(req: CheckoutRequest) {
  const r = await fetch('/api/billing/checkout', { method: 'POST', headers: authHeader(),
    body: JSON.stringify({ provider: 'stripe', ...req }) });
  const { url } = await r.json(); return { mode: 'redirect', url };
}
```

**Mock** (개발·QA 전용, 프로덕션 빌드에서 제거)
```ts
async function mockCheckout(req: CheckoutRequest) {
  if (import.meta.env.PROD && import.meta.env.VITE_ALLOW_MOCK !== '1') throw new Error('mock_disabled');
  await fetch('/api/billing/mock-grant', { method: 'POST', headers: authHeader(),
    body: JSON.stringify({ plan: req.plan }) });
  return { mode: 'redirect', url: '/app/billing/success?mock=1' };
}
```

### 10-4. `src/lib/billing.server.ts` — 웹훅 검증

| 제공자 | 헤더 | 검증 방식 |
| --- | --- | --- |
| Paddle | `Paddle-Signature: ts=…;h1=…` | `HMAC_SHA256(ts + ":" + rawBody, secret)` == h1, `|now-ts| < 300s` |
| Polar | `webhook-id`·`webhook-timestamp`·`webhook-signature` | Standard Webhooks: `HMAC_SHA256("{id}.{ts}.{body}")` base64, 시크릿 `polar_whs_…` |
| Stripe | `stripe-signature` | `stripe.webhooks.constructEvent(rawBody, sig, secret)` (raw body 필수) |

```ts
export async function verifyAndParse(provider: ProviderId, rawBody: string, headers: Headers): Promise<NormalizedEvent | null> {
  // 1) 서명 검증 실패 → null (호출측이 400)
  // 2) 원시 이벤트 → NormalizedEvent 매핑 (아래 표)
  // 3) 알 수 없는 이벤트 → { type: 'ignored' } 대신 null + 200 (제공자 재시도 방지)
}
```

**원시 이벤트 → 정규화 매핑**

| Paddle | Polar | Stripe | 정규화 |
| --- | --- | --- | --- |
| `subscription.created` | `subscription.created` | `checkout.session.completed` / `customer.subscription.created` | `subscription.activated` |
| `subscription.updated`(status=active) | `subscription.updated` | `customer.subscription.updated` | `subscription.renewed` 또는 `.updated` |
| `subscription.updated`(cancel_at_period_end) | `subscription.updated`(cancelAtPeriodEnd) | ditto | `subscription.updated` |
| `subscription.canceled` | `subscription.canceled` | `customer.subscription.deleted` | `subscription.canceled` |
| `subscription.past_due` | `subscription.past_due` | `invoice.payment_failed` | `payment.failed` |
| `transaction.completed` | `order.paid` | `invoice.paid` | `payment.succeeded` |
| `transaction.payment_failed` | `order.updated`(failed) | `invoice.payment_failed` | `payment.failed` |
| `adjustment.created`(action=refund) | `order.refunded` | `charge.refunded` | `refund.issued` |
| `adjustment.created`(action=chargeback) | `dispute.*` | `charge.dispute.created` | `dispute.opened` |

### 10-5. 엔타이틀먼트 반영 규칙 (순수 함수 + 표)

**사용자 매칭 순서** (웹훅이 `user_id`를 모를 때): ① `custom_data.user_id` ② `entitlements.provider_customer_id` ③ `profiles.email`(제공자 이메일과 완전 일치). 셋 다 없으면 `billing_events`에만 남기고 `200`을 돌려준다(관리자가 나중에 수동 연결).

```ts
export function resolveEntitlement(e: NormalizedEvent, prev: Entitlement | null): Partial<Entitlement> {
  const pro = ALL_FEATURES;
  switch (e.type) {
    case 'subscription.activated':
    case 'subscription.renewed':
      return { plan: e.subscription.planId ?? 'pro_monthly', status: 'active', features: pro,
               currentPeriodEnd: e.subscription.currentPeriodEnd, cancelAtPeriodEnd: false };
    case 'subscription.updated':
      return { status: 'active', cancelAtPeriodEnd: !!e.subscription.cancelAtPeriodEnd,
               currentPeriodEnd: e.subscription.currentPeriodEnd };
    case 'subscription.canceled':
      return { status: 'canceled', cancelAtPeriodEnd: true };        // 기간 말까지 유지
    case 'payment.failed':
      return { status: 'past_due' };                                  // 7일 유예 후 free
    case 'refund.issued':
      return prev?.plan === 'lifetime'
        ? { plan: 'free', status: 'expired', features: FREE_FEATURES }
        : { status: 'canceled', cancelAtPeriodEnd: true };
    case 'dispute.opened':
      return { status: 'past_due' };
    default:
      return {};
  }
}
```

| 상황 | 사용자 화면 | 기능 |
| --- | --- | --- |
| `past_due` 0~7일 | 빨간 띠 "결제가 실패했어요. 카드를 갱신해 주세요" | Pro 유지 |
| `past_due` 7일 초과 | 배너 + 이메일 | free로 강등, 데이터는 읽기 전용 |
| `canceled` (기간 말 전) | "12월 31일까지 Pro" | Pro 유지 |
| `canceled` 후 | free | 초과 문서 읽기 전용 |
| `refund.issued`(평생권) | 즉시 free | — |

**강등 시 데이터 규칙**: 문서·클라이언트를 삭제하지 않는다. 무료 한도(3건)를 넘는 문서는 **읽기·복사만 가능**하고 재공유는 막는다. 이게 재구독의 이유가 된다.

### 10-6. 서버 API 계약

| 엔드포인트 | 인증 | 요청 | 응답 |
| --- | --- | --- | --- |
| `POST /api/billing/checkout` | Supabase JWT | `{provider, plan, email?, locale?, successUrl?}` | `{url}` 또는 `{id, url}` |
| `POST /api/billing/portal` | Supabase JWT | `{provider}` | `{url}` |
| `POST /api/billing/restore` | Supabase JWT | `{email?}` | `{plan, status}` 또는 `{error:'not_found'}` |
| `POST /api/billing/webhook` | 서명 | 원시 본문 | `200 {ok:true}` / `400 invalid_signature` |
| `GET /api/health` | 없음 | — | `{ok:true, db:'up'}` |
| `POST /api/billing/mock-grant` | JWT + 개발환경만 | `{plan}` | `{ok:true}` |

- `/webhook`은 **DB upsert가 성공한 뒤에만 200**을 준다. 실패하면 500 → 제공자가 재시도(멱등 키가 중복을 막는다).
- `restore`는 이메일로 `entitlements.provider_customer_id`를 찾고, 없으면 제공자 API로 조회한다(`PADDLE_API_KEY` 사용).

### 10-7. 환경변수

```ini
# 공개(브라우저 노출 OK)
VITE_APP_ORIGIN=https://studio.example.com
VITE_SUPABASE_URL=https://xxxx.supabase.co
VITE_SUPABASE_ANON_KEY=eyJ...
VITE_BILLING_PROVIDER=paddle            # paddle|polar|stripe|mock
VITE_PADDLE_CLIENT_TOKEN=test_...       # Paddle client-side token (공개값)
VITE_PADDLE_ENV=sandbox                 # sandbox|production
VITE_PADDLE_PRICE_MONTHLY=pri_...
VITE_PADDLE_PRICE_YEARLY=pri_...
VITE_PADDLE_PRICE_LIFETIME=pri_...
VITE_GA4_ID=G-XXXXXXXXXX

# 서버 전용 (Cloudflare Pages 환경변수, 리포지토리에 절대 커밋 금지)
SUPABASE_SERVICE_ROLE_KEY=...
PADDLE_WEBHOOK_SECRET=pdl_ntfset_...
PADDLE_API_KEY=pdl_live_...             # 포털 세션·구매 복구용
POLAR_ACCESS_TOKEN=...
POLAR_WEBHOOK_SECRET=polar_whs_...
STRIPE_SECRET_KEY=...
STRIPE_WEBHOOK_SECRET=...
RESEND_API_KEY=...
```

### 10-8. 결제 테스트 매트릭스 (QA 필수)

| # | 시나리오 | 기대 |
| --- | --- | --- |
| P1 | 신규 월간 구독(샌드박스 카드) | 웹훅 1회 → `active` → Pro 배지, 한도 무제한 |
| P2 | 같은 웹훅 2회 전송 | `billing_events` 중복 무시, 상태 동일 |
| P3 | 순서 뒤바뀐 웹훅(updated → created) | 최종 상태 `active`, period_end 정확 |
| P4 | 갱신 | `current_period_end` +1개월 |
| P5 | 기간 말 해지 | `canceled`, 기간 말까지 Pro |
| P6 | 결제 실패 | `past_due` 배너, 7일 뒤 free |
| P7 | 실패 후 카드 갱신 | `active` 복귀, 배너 사라짐 |
| P8 | 환불(구독) | `canceled`, 기간 말까지 |
| P9 | 환불(평생권) | 즉시 free |
| P10 | 평생권 구매 | `lifetime`, `current_period_end = null` |
| P11 | 무료 사용자 4번째 공유 | `quota_exceeded` → 업그레이드 안내, 데이터 손실 0 |
| P12 | 웹훅 지연 60초 | 성공 화면 "확인 중" → 폴링으로 반영 |
| P13 | 다른 사용자의 문서 ID로 조회 | RLS 차단(빈 결과/403) |
| P14 | 서명 위조 웹훅 | 400, DB 변경 0 |

---

## 11. 결제 제공자 선택 — 2026-12-13 검증 결과

### 11-1. 검증된 사실 (공식 문서 기준)

| 제공자 | 한국 판매자 | 세금(MoR) | 수수료 | 정산 | 근거 |
| --- | --- | --- | --- | --- | --- |
| **Stripe** | ❌ **가입 불가** | (MoR 아님) | 2.9%+30¢ | — | stripe.com/global 지원 국가에 KR 없음. Managed Payments 자격 37개국에도 KR 없음 |
| **Lemon Squeezy** | ❌ **신규 가입 불가** | ✅ | 5%+50¢ (+1.5% 해외·+0.5% 구독) | 종료 | 2026-11-16 신규 스토어 중단, **2027-03-31 결제 처리 종료**(공식 블로그) |
| **Paddle** | ✅ 가능 | ✅ | 5%+50¢ | 월 1회, 최소 $100, 계좌이체/Payoneer | 도움말: "소프트웨어 사업자라면 제재국 제외 전 세계". Business verification **개인·개인사업자 면제** |
| **Polar** | ✅ 가능 | ✅ | Starter 5%+50¢, 미국 외 카드 +1.5% | 수동 출금, KRW 최소 $40 상당 | 정산 국가 목록에 South Korea 포함(Stripe Connect Express). 개인 계좌 가능 |
| **토스페이먼츠** | ✅(사업자등록 필수) | ❌ | 카드 3.4%+VAT | 5일 내 | 가입비 22만원·연관리비 11만원. 국내 결제 전용 |

**추론(확인 필요)**: Paddle의 한국 계좌 정산은 "해외송금 또는 Payoneer" 경로이고, 첫 정산 전 계좌 확인 절차가 있다. Polar의 한국 개인 정산은 Stripe Connect Express `recipient` 약관 조합이며, 실제 온보딩 화면에서 요구 서류가 달라질 수 있다. → **가입 화면에서 직접 확인해야 한다(§17-3).**

### 11-2. 권장

1. **Paddle** — 이유: ① 개인 신분으로 사업자 확인 없이 가입 가능(도메인 심사 + 신원확인만) ② 한국 구매자에게 KRW·네이버페이·카카오페이 제공 ③ 결제 화면·영수증·VAT을 전부 대신 처리 ④ 2027년 이후에도 유지되는 안정된 MoR.
2. **Polar** — 대안: ① 정산이 Stripe Connect라 한국 개인 계좌로 받기 쉽다 ② 개발자 도구 판매에 익숙 ③ 수동 출금으로 현금 흐름을 조절. 단, 미국 외 카드 1.5% 추가와 7일 정산 보류를 감안해야 한다.
3. **Stripe** — Carpe.diem 님이 미국 법인(LLC)을 갖고 있거나 앞으로 만들 계획이 있을 때만. 그 경우에도 세금은 직접 책임이다.

**결론**: `VITE_BILLING_PROVIDER=paddle`로 시작하고, 어댑터에 `polar`를 같은 날 함께 구현해 두면 가입 심사 지연 시 1시간 안에 갈아끼울 수 있다. **어느 쪽이든 계정 개설·심사·정산 계좌·세무 판단은 Carpe.diem 님 몫이다.**

### 11-3. 가입 준비물 (Carpe.diem 체크리스트)

- [ ] 판매자 정보: 이름(여권 표기), 주소, 생년월일, 연락처
- [ ] 신분증 + 얼굴 확인(Sumsub, 1~3영업일)
- [ ] **제품 도메인**: 로그인 뒤에만 보이는 앱이면 심사용 테스트 계정 제공
- [ ] 제품 설명에 "SaaS 소프트웨어"로 기재(컨설팅·용역은 제외 대상)
- [ ] 정산 계좌(국내 은행 또는 Payoneer)
- [ ] 세무: 반복 판매 시 사업자등록·통신판매업 신고 의무 검토(세무사 확인)
- [ ] 환불 정책 페이지 공개(14일)

## 12. 법무 · 세금 · 개인정보

### 12-1. 페이지 3종

| 페이지 | 반드시 들어갈 것 |
| --- | --- |
| `privacy` | 수집 항목(이메일, 클라이언트 이름·이메일, 문서 내용), 목적, 보관 기간, 처리 위탁(Supabase·Cloudflare·Paddle·Resend·Google Analytics), 국외 이전, 삭제 요청 방법, 쿠키(GA4·결제) |
| `terms` | 서비스 정의, 계정 책임, 금지 행위, **지식재산(사용자가 만든 문서는 사용자 것, 앱 코드·템플릿은 우리 것)**, 가용성 노력 조항, 책임 제한, 준거법 |
| `refund` | 14일 무조건 환불(평생권 포함), 처리 경로(이메일 → 제공자), 구독 해지 시 기간 말까지 이용 |
| `dpa`(선택) | EU B2B 고객이 요청할 때만 안내 문구 |

- 결제 화면·푸터에 판매자 표시: MoR이 판매자이므로 영수증에는 제공자명이 뜬다. 우리 사이트 푸터에는 사업자 정보가 **등록된 경우에만** 기재한다(미등록 상태에서 번호를 지어내지 않는다).
- "세금 계산을 보장하지 않는다" 고정 문구: `This tool helps you prepare documents. It is not tax, legal, or accounting advice.`

### 12-2. 세금 (사용자 몫 vs 우리 몫)

- **우리 매출의 부가세·해외 판매세**: MoR이 징수·신고(Paddle/Polar). 우리는 정산금만 받는다.
- **우리 소득세·사업자등록**: MoR 사용 여부와 무관하게 한국 세법상 의무는 별개다 → **세무사 확인 필수**(§17-4).
- **사용자의 인보이스 세금**: 앱은 요율을 입력받아 곱하기만 한다. 자동 판정·신고 없음.
- 클라이언트가 EU B2B면 `Reverse charge` 모드를 제공하고, 사용자가 자기 VAT 번호를 직접 적는다.

### 12-3. 개인정보 최소화

| 데이터 | 저장 | 비고 |
| --- | --- | --- |
| 이메일 | Supabase Auth | 로그인·영수증 |
| 클라이언트 이름·이메일 | 사용자 DB(RLS) | 사용자가 입력한 제3자 정보 → 처리방침에 명시 |
| 문서 내용 | 사용자 DB | 공개 링크는 slug를 아는 사람만 |
| 카드 정보 | **우리 서버에 없음** | 제공자 호스팅 결제 |
| IP·UA | views에 해시만 | 원문 저장 금지 |
| GA4 | 이벤트명만 | 이메일·이름·금액 파라미터 금지 |

- 계정 삭제 = `profiles`·`clients`·`engagements`·`documents`·`entitlements` cascade 삭제 + Storage 로고 삭제. 30일 내 완료, 이메일 회신.
- GA4는 **동의 후 로드**(EU). 1KB짜리 자체 배너: `Accept` / `Essential only`. 선택 전에는 `gtag` 스크립트를 넣지 않는다.

## 13. 분석 · SEO · 그로스

### 13-1. GA4 이벤트 (파라미터에 개인정보 금지)

| 이벤트 | 시점 | 파라미터 |
| --- | --- | --- |
| `studio_visit` | 랜딩 | `ref` |
| `tool_start` | 무료 계산기 첫 입력 | `entry` |
| `tool_result` | 판정 표시 | `verdict` |
| `signup` | 계정 생성 | `method` |
| `doc_create` | 문서 생성 | `kind` |
| `share_create` | 공유 링크 | `kind` |
| `export_pdf` | 인쇄 | `kind` |
| `paywall_hit` | 한도 도달 | `gate` |
| `upgrade_click` | 업그레이드 버튼 | `plan` |
| `checkout_start` / `checkout_success` | 결제 | `plan`, `provider` |
| `prompt_copy` | 프롬프트 복사 | `pack` |
| `doc_viewed` (서버 집계) | 클라이언트 열람 | — |

### 13-2. SEO — 10편 고정

| # | 슬러그 | 타깃 검색 의도 | 임베드 도구 |
| --- | --- | --- | --- |
| 1 | `scope-creep-calculator` | how much to charge for extra work | 계산기 |
| 2 | `change-order-template-freelance` | free change order template | 변경지시서 |
| 3 | `freelance-proposal-template` | one page proposal template | 제안서 |
| 4 | `how-to-say-no-to-scope-creep` | email templates | 회신 문구 |
| 5 | `freelance-invoice-template-payment-terms` | invoice with net 30 | 인보이스 |
| 6 | `late-payment-reminder-email` | reminder templates | 리마인더 |
| 7 | `revision-limit-clause` | how many revisions | 제안서 |
| 8 | `hourly-vs-project-pricing` | pricing calculator | 계산기 |
| 9 | `scope-of-work-example` | SOW example | 제안서 |
| 10 | `how-to-raise-your-rates` | rate increase email | 프롬프트 |

각 글: 1,200단어 이상 영어, H2 5~7개, 표 1개, FAQ 6문항 + `FAQPage` JSON-LD, 하단 도구 CTA. 한국어판은 v1.1(같은 URL `?lang=ko`가 아니라 `/ko/...` 별도 경로 — 색인 분리).

### 13-3. 그로스 루프

```
무료 계산기(검색 유입) → 결과 복사/공유 → 클라이언트가 카드 하단 "Made with MonoMint Studio"를 봄
   → 그중 프리랜서·에이전시가 다시 방문 → 3건 한도 → Pro
```

- 공유 카드의 워터마크는 **링크가 아니라 텍스트 + 로고**(역링크 스팸 아님). Pro는 제거.
- Product Hunt 런치: `Founding Lifetime $29 · 100 seats`로 초기 리뷰 확보 → 이후 $49.
- 배포 채널: Product Hunt, Indie Hackers, r/freelance(자기홍보 규칙 확인), X build-in-public, AlternativeTo/SaaSHub/Uneed 등록.
- **하지 않을 것**: 콜드 메일 대량 발송, 유료 광고(초기), 가짜 후기.

### 13-4. 지표 목표 (첫 60일)

| 지표 | 목표 | 판단 |
| --- | --- | --- |
| 방문 → 계산기 사용 | ≥ 35% | 랜딩 카피 문제 |
| 계산기 → 계정 | ≥ 8% | 가치 전달 문제 |
| 무료 → Pro | 2~4% | 가격·벽 위치 문제 |
| 첫 공유까지 걸리는 시간 | 중앙값 < 10분 | 온보딩 마찰 |
| 월 이탈률 | < 6% | 가치 부족 |
| 결제 실패율 | < 8% | 카드·지역 문제 |

## 14. 품질 게이트 (배포 전 필수)

### 14-1. 자동 검증

| 검사 | 도구 | 통과 기준 |
| --- | --- | --- |
| 단위 | `vitest` | `resolveEntitlement`·스코프 판정·금액 계산·날짜 계산 100% |
| E2E | `playwright` | 5개 플로우(무료 계산기 → 공유, 결제 성공, 한도 도달, 공개 문서 열람, 로그인) |
| RLS | SQL 테스트 스크립트 | 사용자 A가 B의 행을 못 읽는다(테이블별 1케이스) |
| 웹훅 | 서명 픽스처 | P1~P14 중 자동화 가능한 10건 |
| 접근성 | axe | 위반 0(치명·심각) |
| 성능 | Lighthouse | 마케팅 LCP < 2.0s(모바일), CLS < 0.05, 초기 JS < 180KB gzip |
| 콘솔 | Playwright | 에러 0 |
| 반응형 | 390·768·1280 | 가로 스크롤 0, 터치 타깃 44px |
| 링크 | `scripts/check-links.mjs` | 내부 404 0, 외부 200(경고 허용) |

### 14-2. 수동 확인 (Sophie가 스크린샷과 함께 보고)

1. 390px에서 제안서 작성 3스텝이 스크롤 없이 끝나는가
2. 공개 문서가 **로그아웃 상태**에서 열리는가(시크릿 창)
3. 무료 사용자가 4번째 공유에서 막히고, 데이터가 남아 있는가
4. 결제 성공 후 30초 안에 Pro 배지가 뜨는가(샌드박스)
5. 라이트 모드에서 민트 버튼 대비가 4.5:1 이상인가
6. 인쇄 미리보기에서 워터마크·페이지 나눔이 깨지지 않는가

## 15. 마일스톤 — 소피 투입 단위

전제: 소피 1명, 하루 $75 상한, 1/9 마감. 각 마일스톤은 **반나절~1일** 단위로 끝나고, 끝날 때마다 PR + 스크린샷 + 노션 1줄.

| M | 내용 | 산출물 | 완료 판정 |
| --- | --- | --- | --- |
| **M0** (2h) | 리포지토리 골격·배포 | Vite+React+Tailwind, 라우터, `billing.ts`(mock), `/api/health`, CF Pages 배포 | 라이브 URL에서 랜딩 200 |
| **M1** (D1) | 인증·엔타이틀먼트·가격·결제(Mock→Paddle) | Supabase 스키마, `useEntitlement`, `/pricing`, 체크아웃·웹훅·포털, P1~P3 통과 | 샌드박스 결제로 Pro 전환 |
| **M2** (D2~D3) | Proposal | 작성 3스텝, `/p/{slug}`, 수락, 인쇄 PDF | 클라이언트가 링크로 수락 |
| **M3** (D4~D5) | Scope Guard + 무료 계산기 | 판정 엔진, `/c/{slug}`, 회신 3종, `/tools/scope-creep-calculator` | 계산기 → 문서 승격 |
| **M4** (D6~D7) | Invoice + CSV + 리마인더 | 라인 자동 합산, 세금 모드, CSV, 상태 | 인보이스 → CSV |
| **M5** (D8~) | 브랜딩·읽음확인·프롬프트 팩·가이드 10편 | Storage 로고, views, prompts.json, SSG 가이드 | Lighthouse·axe 통과 |

### 15-1. D0 — 소피에게 그대로 보내는 1줄

```txt
Monomint-Lab/Monomint.Studio 새 저장소에 Vite+React+TS+Tailwind v4로 Monomint.Studio를 시작해줘.
첫 PR 범위: (1) 라우터(/, /pricing, /app, /p/:slug, /api/health) (2) src/lib/billing.ts — 타입·PLANS·mock 제공자·resolveEntitlement (3) Cloudflare Pages 배포 설정(wrangler.toml, functions/api/health.ts) (4) docs/specs의 PRD §10 계약대로. 디자인은 다크 #060809 + 민트 #38f2c7, 시스템 폰트, 외부 CDN 금지. 결제는 mock으로만. 라이브 URL과 스크린샷 390/1280을 PR에 첨부해.
```

### 15-2. D1 — 결제 코드를 받은 날

```txt
PRD §10-3에 따라 src/lib/billing.ts와 src/lib/billing.server.ts에 {제공자} 구현을 채워줘. 제품/가격 ID는 {pri_...} 3개. 웹훅 /api/billing/webhook에서 서명검증→정규화→entitlements upsert, billing_events 멱등. §10-8 P1~P14를 샌드박스로 돌리고 결과표를 PR에 붙여. 앱 코드(호출부)는 건드리지 마.
```

### 15-3. Sophie가 지켜야 할 경계

- `main` 직접 푸시 금지, `feat/m{n}-{slug}` 브랜치 + PR.
- 새 라이브러리 추가는 PR 본문에 이유 1줄 + 번들 크기 영향. 허용 목록: react-router, @supabase/supabase-js, zod, clsx. 그 외는 꼬망 승인.
- 새 이미지 파일 금지(브랜드 마크 SVG 재사용). 스크린샷은 `docs/qa/`에.
- 비밀키 커밋 금지. `.env.example`만.
- 손댄 범위 밖 파일 포맷팅 금지(Surgical Changes).

## 16. 리스크와 대응

| # | 리스크 | 확률·영향 | 대응 |
| --- | --- | --- | --- |
| R1 | Supabase 무료 프로젝트 7일 무활동 정지 | 중·치명(서비스 중단) | `/api/health` 일일 크론 + Supabase 경고 메일 수신 확인 |
| R2 | 결제 제공자 심사 지연(Paddle 1~3영업일, 도메인 심사) | 높음·중 | M1을 mock으로 완성 → 심사 통과 즉시 env만 교체. Polar를 2순위로 동시 구현 |
| R3 | 한국 세무·사업자등록 의무 | 확실·중 | 세무사 확인 전에는 **한국어 결제 유도 최소화**(영어 우선), 매출 발생 시 즉시 상담 |
| R4 | MoR 신규 판매자 정산 보류 | 중·중 | 첫 정산까지 2~4주 여유. 광고비 선지출 금지 |
| R5 | 무료 한도 우회(새 계정 생성) | 높음·낮음 | 워터마크·편의성으로 전환. DRM에 투자하지 않는다 |
| R6 | 범위 폭발(3모듈 → 6모듈) | 높음·높음 | v1 금지 목록(§1 D10)을 PR 리뷰에서 강제 |
| R7 | 이름 충돌(상표) | 낮음·중 | `MonoMint Studio`는 기존 브랜드. 별도 제품명 채택 시 KIPRIS·USPTO 검색 후 |
| R8 | 이메일 매직링크 스팸 분류 | 중·중 | Resend 도메인 인증(SPF/DKIM) + Google 로그인 우선 노출 |
| R9 | 결제 웹훅 누락 | 낮음·높음 | `restore` 버튼 + 성공 화면 5초 폴링 + 주 1회 `billing_events` 대사 |
| R10 | GA4·쿠키 동의(EU) | 확실·중 | 동의 전 스크립트 미로드, 필수만 선택 가능 |

## 17. Carpe.diem 결정이 필요한 것 (이 문서로는 못 정함)

| # | 결정 | 선택지 | 권장 |
| --- | --- | --- | --- |
| 17-1 | 제품 공개명 | ① `MonoMint Studio`(현행) ② `ScopeKit` ③ `Clientline` | ① — 브랜드 비용 0. 별도명은 상표·도메인 조사 후 |
| 17-2 | 결제 제공자 계정 개설 | Paddle / Polar / (미국 법인 있으면 Stripe) | **Paddle**. 제가 대신 가입하지 않습니다 |
| 17-3 | 정산 수단 | 국내 계좌 / Payoneer / Wise | 가입 화면에서 가능한 것 확인 후 결정 |
| 17-4 | 사업자등록·통신판매업 | 지금 / 매출 발생 후 | 세무사 1회 상담 권장 |
| 17-5 | 평생권 가격·수량 | $29×100 / $39×100 / 없음 | $29×100 (리뷰·현금 확보) |
| 17-6 | 도메인 | `*.pages.dev` / `monomint.studio` 등 구매 | 초기엔 pages.dev, 런치 전 구매 검토(연 $10~25) |
| 17-7 | 한국어 지원 범위 | 영어만 / 영·한 UI / 영·한 UI+가이드 | **영·한 UI**, 가이드는 영어 먼저 |

---

## 부록 A. 파일 트리 (M0 기준)

```
Monomint.Studio/
├─ index.html
├─ package.json          # vite, react, react-router, @supabase/supabase-js, zod, clsx
├─ wrangler.toml         # pages_build_output_dir=dist, [triggers] crons
├─ .env.example
├─ functions/api/
│  ├─ health.ts
│  └─ billing/{checkout,portal,restore,webhook,mock-grant}.ts
├─ public/{favicon.svg,robots.txt,sitemap.xml,_headers}
├─ supabase/migrations/0001_init.sql
├─ src/
│  ├─ main.tsx · App.tsx · routes.tsx
│  ├─ lib/{billing.ts,billing.server.ts,supabase.ts,entitlement.ts,scope.ts,money.ts}
│  ├─ styles/{tokens.css,app.css,print.css}
│  ├─ components/{Button,Card,Field,Table,Meter,Sheet,Toast,Watermark,BrandMark}.tsx
│  ├─ features/proposal/ · scope/ · invoice/ · prompts/
│  ├─ pages/{Landing,Pricing,Calculator,Guides,Auth,App,PublicDoc,Legal,Billing}.tsx
│  └─ content/{guides/*.mdx, prompts.json}
├─ tests/{unit,e2e,rls}/
└─ docs/{qa/, benchmark-*.md, specs/}
```

## 부록 B. 참고 소스 사용법 (rea · sources-index)

- `sources-index.md`의 규칙: **공개 화면·요청만 관찰 → `docs/benchmark-<서비스>.md`에 관찰/추론/불명으로 기록. 남의 코드·문구 복사 금지.**
- `morluto/rea`는 웹 UI 레퍼런스를 **뜯어보는 도구**다(공개 페이지의 동작·요청·구성을 관찰). Sophie는 아래 4개만 본다:
  1. Canva Docs 공유 화면 — 공유 문서의 권한·뷰어 경험
  2. Notion 공개 페이지 — 읽기 전용 문서의 타이포·여백
  3. Paddle/Polar 체크아웃 — 가격 표시·세금 문구·성공 화면
  4. Linear 또는 Framer 가격 페이지 — 연/월 토글·비교표 밀도
- 기록 형식: `관찰: … / 추론: … / 불명: …`. **문구·색·코드를 그대로 옮기지 않는다.**
- rea가 없는 환경이면 수동 관찰 + 스크린샷으로 대체하고 그 사실을 `docs/benchmark-*.md`에 적는다.

## 부록 C. 완료 정의 (Definition of Done)

1. 무료 사용자가 **로그인 없이** 계산기로 가치를 본다.
2. 계정 사용자가 제안서를 만들고 **링크 하나로** 클라이언트에게 보낸다.
3. 클라이언트가 로그인 없이 열고, Pro면 **수락 버튼**으로 기록된다.
4. 무료 4번째 공유에서 벽을 만나고, Pro 결제 후 **30초 안에** 풀린다.
5. 결제·해지·환불·실패가 §10-8 표대로 동작한다.
6. 새벽에 아무도 손대지 않아도 Supabase가 살아 있다(크론 확인).
7. Lighthouse·axe·E2E·RLS 테스트가 CI에서 통과한다.
8. 법적 3페이지와 환불 정책이 공개되어 있다.
9. 비밀키가 리포지토리에 0건이다.
10. 이 문서의 §17 결정 항목이 채워져 있다.

