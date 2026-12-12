# 🔥 MonoMint 런칭 프로모 팩 — 2026-12-13

> 작성: 꼬망(피클) · 2026-12-13
> 쓰는 사람: 쪼꼬(메타 뮤즈) · 올라마(로컬 보조) · 필요하면 햄찌(Claude Code)
> 목적: **12-14부터 바로 발행·유통**할 수 있는 블로그 5편 + 해외 런칭 카피 + 국내 스레드 카피를 한 파일에 담는다.
> 이 파일은 **초안 모음**이다. 발행·업로드·저장소 공개 전환은 대표님(또는 지시받은 에이전트)이 한다.

읽는 순서: **§0 게이트 → §1 벤치마킹 → §2 블로그 5편 → §3 해외 카피 → §4 스레드 카피 → §5 발행 계획**

---

## §0. 발행 전에 반드시 풀어야 할 것 (게이트)

작성 시점(2026-12-13)에 직접 확인한 상태다. **아래 4개가 풀리기 전에 링크를 걸면 404로 트래픽이 죽는다.**

| # | 게이트 | 현재 상태 (확인 방법) | 풀리는 순간 열리는 것 |
|---|---|---|---|
| G1 | `Monomint.Global` 공개 + GitHub Pages | 저장소 **PRIVATE**, `https://monomint-lab.github.io/Monomint.Global/` → **404** (`curl` 확인). 1호 freelance-tax는 PR #1 MERGED, 2호 w2-vs-1099는 **PR #2 OPEN** | 영문 블로그 2편의 CTA, Product Hunt, r/SideProject 링크 |
| G2 | `MintDungeon` 배포 경로 | 저장소 **PRIVATE**, Pages 미사용 → **404**. CLAUDE.md에 "공개 전환·Pages·itch.io 제출은 Carpe.diem 결정"으로 못 박혀 있음 | itch.io 페이지의 "Play in browser" 버튼 |
| G3 | `/blog/` 자체 블로그 | `https://monomint-lab.github.io/blog/` → **404**. 저장소에 blog 디렉터리 없음 | 한글 5편의 정식 URL·canonical |
| G4 | 애드센스 | `ca-pub-4329093663684341`, 2026-12-11 검토 요청 상태 | 모든 글·카피의 "광고 없음" 문구는 **쓰지 않는다** (승인되면 광고가 뜬다) |

**G3 처리 방침(권고)**: `/blog/`가 없으므로 한글 3편은 ① 네이버 블로그(Technomics Talks)·티스토리에 먼저 발행하고, ② `/blog/`가 생기면 그쪽을 원본으로 옮기며 canonical을 `/blog/`로 잡는다. 이미 발행한 글은 지우지 않고 "원문 보기" 링크만 건다(검색 색인 보존). **영문은 G1이 풀리기 전 발행 금지** — 404로 들어온 방문자는 다시 오지 않는다.

### 링크 상태표 (2026-12-13 실측)

| 대상 | URL | 상태 |
|---|---|---|
| 루트 허브 | `https://monomint-lab.github.io/` | 200 |
| 02-salary-2027 | `.../Monomint.Services/apps/02-salary-2027/` | 200 |
| 고정비 누수 진단기 | `.../Monomint.Tools/` | 200 |
| 계약서 체크기(ClauseGuard) | `.../Monomint.ReviewReply/` | 200 |
| 회의 비용 타이머 | `.../Monomint.ClipBrief/` | 200 |
| 게임 03·04·07·08 | `.../Monomint.Web-Arcade/apps/{03-five-sec,04-quick-decision,07-sequence-memory,08-dodge-rush}/` | 전부 200 |
| Global 1호·2호 | `.../Monomint.Global/apps/{freelance-tax,w2-vs-1099}/` | **404** |
| MintDungeon | `.../Monomint.MintDungeon/` | **404** |
| /blog/ | `.../blog/` | **404** |

---

## §0-1. 사실 확인표 (초안에 쓴 숫자의 출처)

숫자는 **도구 코드와 저장소 문서에서 확인한 값**만 썼다. 확인되지 않은 통계는 쓰지 않았다.

| 사실 | 값 | 출처(저장소) |
|---|---|---|
| 2027 국민연금 근로자 부담 | 4.75% → **5.00%** (부칙 확정) | `Monomint.Services/apps/02-salary-2027/app.js`, `guide.html` |
| 2027 건강보험료율 | 7.19% 동결(근로자 3.595%) | 같은 곳 |
| 2027 장기요양보험료율 | 건강보험료의 13.14% → **13.90%** | 같은 곳 |
| 2027 고용보험 | 0.9% 유지, 1.0%는 **정부안(입법예고)** — 계산기 토글 | 같은 곳 |
| 연금 기준소득월액 | 41만~659만 원 | `calc.js` `PENSION_FLOOR/CAP` |
| 부양가족 기본공제 요건 | 소득 100만→300만, 총급여 500만→750만 (2026-12-02 국회 통과) | `guide.html` |
| 월급 300만 예시 | 2026 2,611,530 → 2027 2,604,590 (**월 −6,940 / 연 −83,280**) | `guide.html` |
| 연봉 구간 예시(식대 20만·부양 1) | 3,000만 −6,190 / 4,500만 −8,230 / 6,000만 −11,110 / 8,000만 −13,200 / 1억 −13,770 (월) | `guide.html` |
| US 2027 표준공제 | $16,600(단독) / $33,200(부부공동) | `Monomint.Global/apps/freelance-tax/calc.js` (IRS Rev. Proc. 2026-35) |
| US 2027 SS 과세상한 | $192,300 | 같은 곳(SSA 2027 fact sheet) |
| SE tax | 15.3% × 순이익의 92.35%, 절반 소득공제 | 같은 곳 |
| Additional Medicare | 0.9% (>$200k 단독 / $250k 부부) | 같은 곳 |
| 2027 분기 납부일 | 4/15, 6/15, 9/15, **2028-01-18** | 같은 곳 `quarterlyDue` |
| W-2 vs 1099 손익분기 | 예시에서 **$64.30/시간 = 연봉 시간당의 1.49배** (주 30시간이면 1.98배) | `w2-vs-1099/guide.html` (PR #2) |
| ClauseGuard 5축 | 위약금·손해배상 / 자동 갱신 / 일방 해지 / 지재권 일괄 양도 / 관할·비용 전가 | `Monomint.ReviewReply/README.md` |
| ClauseGuard 규칙 수 | 35개 + 카테고리별 필수 보호조항 6개, 점수식 100−(위험14×n)−(주의7×n)−(보호누락3×n) | 같은 곳 |
| LeakFinder | 30초 퀵 진단(버튼 5개), 등급 S~D, 100점, 3% vs 7% 복리, .ics/CSV | `Monomint.Tools/README.md` |
| MintDungeon | 6×6 한붓 연결, 20스테이지(보스 5·10·15·20), 적 14종, 난이도 3단, v1.2.0 | `Monomint.MintDungeon/README.md` |

계산 예시(이 문서에서 새로 계산): `$120,000 매출·$3,000 경비·단독·주세 5%` → SE tax $16,532, 연방 $10,757, 주 $5,437, **세후 $84,275(실효 28.0%)**, 분기 $8,181, **$1,000 인보이스당 $280 적립**. 세후 $75,000 목표·주 25시간×46주 → **$91.91/시간**. 모두 도구의 `calc.js`와 같은 식으로 계산했다.

---

## §1. 🔥 터지는 카피 패턴 (벤치마킹)

대표님 지시: "블로그나 스레드 등도 웹에서 잘 터지는 애들 거 참고해서 만들어라."
아래는 **실제 데이터가 있는 자료만** 골라 정리한 것이고, 각 항목 끝에 "→ 우리가 쓰는 방식"을 붙였다. §2~§4의 모든 카피는 이 표를 근거로 썼다.

### 1-1. 한국 스레드(Threads) — 첫 줄이 아니라 '읽을 이유'와 이미지

**실측 ①** Throk, 한국어 스레드 공개 게시물 2026년 6~7월 집계 (2026-07-31 발행)
<https://www.throk.ai/ko/blog/threads-opening-hooks-base-rate-analysis>

| 도입부 | 6주 게시물 | 1,000좋아요/100개 | 200댓글/100개 |
|---|---|---|---|
| 평균 | — | 0.51 | 0.30 |
| 「오늘은」 | 46,194 | **0.1** | 0.1 |
| 「오늘도」 | 41,312 | 0.2 | 0.1 |
| 「다들」 | 31,024 | 0.3 | 1.0 |
| 「혹시」 | 25,232 | 0.3 | 0.7 |
| 「안녕하세요」 | 22,927 | 0.7 | 0.6 |
| 「살면서」 | 2,416 | 1.4 | **1.5** |
| 「얼마나」 | 3,196 | 1.7 | 0.5 |
| 「소신발언」 | 1,486 | **2.1** | **1.5** |
| 「실시간」 | 2,916 | **4.7** | 0.8 |
| 「<속보>」 | 137 | **12.4** | 0.0 |
| 「후기」「내돈내산」 | 898 | **0.0** (1,000좋아요 0건) | 0.0 |

- 좋아요 중앙값은 **6개**, 1,000좋아요 도달은 100개당 0.51개, 5.5만 좋아요는 43만 개 중 1개. 즉 **바닥은 높고 천장은 낮다**.
- 댓글이 붙는 건 「소신발언」「살면서」「궁금한데」형 — **독자가 자기 이야기를 얹을 자리**를 남긴 글.
- 「실시간·속보」는 그 시기 정치 이슈와 겹쳐 있어 **효과를 분리할 수 없다**(원문도 그렇게 밝힘). 일상 글에 [속보]를 붙이면 역효과.

**실측 ②** Promptslove, 12,045개 스레드 게시물 분석 (2026-10-06)
<https://promptslove.com/blog/i-scraped-threads-posts-to-find-what-went-viral-research/>
- **작성자를 고정하면 첫 줄 패턴의 차이는 거의 사라진다**(질문형 0.95, 콜론형 1.30, 명령형 0.60 — 신뢰구간이 1을 포함).
- 유일하게 견고한 요소는 **미디어**: 소싱된 훅 상위 62개 중 48개가 이미지·캐러셀·영상.

> **→ 우리가 쓰는 방식**
> 1. 첫 줄에 **숫자·상황·결과**를 넣는다. 인사·근황("오늘은", "다들", "혹시")으로 시작하지 않는다.
> 2. 리뷰·후기라는 **형식 이름을 첫 줄에 쓰지 않는다**(터진 사례 0건). 대신 결과 숫자를 쓴다.
> 3. **이미지 1장 필수** — 도구 결과 화면 캡처(민트 숫자) 또는 게임 플레이 장면. 텍스트만 올리지 않는다.
> 4. 댓글을 원하면 **한 줄 질문**으로 끝낸다("여러분은 몇 초 나오나요?"). 링크만 던지고 끝내지 않는다.
> 5. 링크는 본문 맨 끝 1회. 해시태그는 0~2개.

### 1-2. 네이버·티스토리 블로그 — 제목 30자, 첫 문단 결론, 표 1개

2026년 네이버 공식 가이드(콘텐츠 작성 가이드 5원칙, 실전편 셀프체크)를 정리한 자료들에서 공통으로 나온 것:
<https://locaposting.com/blog/naver-seo-checklist> · <https://customprogram.co.kr/blog/naver-blog-ranking-basics> · <https://blnk.kr/blog-top-exposure> · <https://blocksnap.net/blog/naver-blog-seo-checklist>

| 요소 | 벤치마킹된 규칙 | 근거 |
|---|---|---|
| 제목 | 핵심 키워드를 **앞쪽**에, 모바일에서 잘리지 않게 **30자 이내**, 특수문자·지역명 나열·낚시 금지 | 네이버 2016 공지·2026 스팸 사례 |
| 첫 문단 | 검색한 사람이 원하는 답을 **2~3문장**으로 먼저. "결론부터 말하면" 허용 | 실전편 TPO 체크 |
| 구조 | H2 3~5개(질문형·행동형), 섹션마다 **표 또는 목록 1개** | 2026 가이드 "읽기 쉬운 구조" |
| 내용 | 직접 겪은 순서·팁, **대안 비교와 선택 이유**, 실제 결과·객관적 근거 | 2026 실전편 5·6·7번 |
| 금지 | 같은 키워드 반복, 제목과 본문 불일치, 복사·짜깁기, AI 글을 검토 없이 발행 | 2026 가이드·스팸 사례 |
| 사후 | 7일·14일에 제목·소제목만 미세 리라이트, 바뀐 정보는 본문 수정 | 실전 운영 자료 |

- 글자 수·사진 수·키워드 횟수는 **네이버가 공식 기준으로 밝힌 적이 없다**. "1,500자·사진 5장"은 업계 통설이므로 목표로만 쓴다.
- **제목 끝에 행동 단어**를 붙이면 클릭 이유가 제목만으로 생긴다 — 조회·신청·비교·계산기·조건. 제목은 30~35자(한글), 앞 20~25자에 핵심 키워드. 상위 1면을 정부·대기업이 독점한 키워드는 피하고 개인 블로그가 섞인 틈을 노린다. <https://lifeup.kr/evergreen-knowhow-seo-traffic-compare/> (2026-11-22)
- **AI 요약 시대의 클릭**: Pew Research(2025-07-22, 미국 성인 900명·검색 68,879건) — 결과 페이지에 AI 요약이 있을 때 일반 결과 클릭률 **8%**, 없을 때 **15%**. 클릭이 줄수록 "블로그 → 도구"로 바로 보내는 링크의 값이 커진다. <https://www.sorank.com/ko/blog-geo-seo/headline-formulas> (2026-11-19)

> **→ 우리가 쓰는 방식**
> 제목은 `[키워드] + [숫자/비교] + [연도]` 30자 이내. 첫 문단은 **결론·금액·날짜**로 시작. 모든 글에 **표 1개 + 체크리스트 1개**. "만들면서 확인한 것" 문단을 넣어 경험을 더한다(§2 각 글에 포함). 키워드는 제목 1회·첫 문단 1회·H2 1회면 충분하고, 본문에서 같은 단어를 기계적으로 반복하지 않는다.

### 1-3. Product Hunt — 12위 유리천장, 이득 중심 태그라인, 솔직한 한계

실사례 3건(2026):
- **#15에서 끝난 런치**: 계산기형 무료 웹툴. PH는 홈 9개+프로모션 3개 뒤 "See all" 버튼 → **13위 이하는 사실상 노출 0**. 4월 67위(21 upvote) → 5월 15위(25 upvote). 런치일 방문 67명, 그중 `?ref=producthunt` 43명. **Reddit(r/ProductHunters·r/SideProject)에서 온 upvote가 품질이 가장 높았다**는 결론. <https://habitdoom.com/blog/product-hunt-glass-ceiling-at-12>
- **253 upvote·46댓글(무예산·무팬덤)**: 런치 당일의 댓글 응대가 어떤 게시물보다 반응을 만들었다. <https://dev.to/rahil_pirani_c48446facc8c/i-launched-an-open-source-tool-on-product-hunt-with-no-budget-no-team-and-no-audience-heres-57c3>
- **#195·2 upvote(팔로워 0)**: 그래도 남은 것은 **제품 페이지 자체의 품질** — 이득 중심 태그라인, 실제 화면, 8초 데모 GIF, "무엇을 안 하는지"를 적은 설명. <https://gauchogrid.hashnode.dev/lessons-from-launching-on-product-hunt-as-a-solo-dev-with-zero-audience>

> **→ 우리가 쓰는 방식**
> 태그라인은 기능이 아니라 **얻는 것**("Find the rate you need after tax"), 60자 이내. 갤러리는 결과 화면 3장 + 8초 GIF(계산 입력→결과). 첫 댓글에 **만든 이유·안 되는 것·무료/가입 없음**을 적는다. 런치 전 주에 다른 런치 10~15개에 진짜 피드백 댓글을 남긴다(거래성 요청 금지). 13위 이하는 없다고 보고, 첫 2시간에 응대를 몰아준다.

### 1-4. Reddit — 제목은 "I built X because Y", 본문에 '안 되는 것', 마지막 한 줄 질문

| 서브레딧 | 통하는 형식 | 실측 근거 |
|---|---|---|
| r/SideProject | 제목 `I built X because Y`(문제 먼저) · 본문 4~5단락(계기 → 평문 기능 → **아직 안 되는 것** → 링크+무료·가입없음 → 한 줄 질문) | 텍스트 상위 글 중간 **274단어**(186~393), 상위 97개 중 **63%가 영상**, 26% 이미지. 이모지·감탄부호·해시태그 없는 제목 |
| r/freelance | **자기홍보·링크 금지**(규칙 2: 앱·SaaS·내 블로그·내 저장소 전부 / 규칙 5: 추천·단축 링크 금지). 링크 없는 **순수 텍스트 경험담**만 남는다 | 규칙 원문·요약 <https://www.tryhubbub.com/reddit/r/freelance> |

r/SideProject 상위 글 제목 예: *"I built free browser games where phones pushed together become one big game board"*(2.4K), *"made a stickman fps you can play in a browser tab"*(1.2K), *"I built a free tool that turned my 15 PTO days into 56 days off"*(1.5K). 공통점: **만든 것 + 대상/결과**, 감탄부호 없음, 브라우저에서 바로 된다는 사실.
<https://subtrends.io/r/sideproject> · <https://trymy.app/blog/sideproject-subreddit-launch-post> · <https://www.upvotecast.app/r/sideproject>

> **→ 우리가 쓰는 방식**
> r/SideProject에는 §3-3 원문 그대로. **r/freelance에는 링크를 넣지 않는다** — §3-4의 링크 없는 버전만 올리고, 제품명은 본문에 한 번도 쓰지 않거나 "a small calculator I built" 수준으로만 언급한다(규칙 위반 시 영구 밴). 같은 글을 복붙하지 않는다(규칙 9 중복 금지).

### 1-5. itch.io — 브라우저 플레이는 다운로드보다 3~4배 잘 열린다

- itch.io 공식: 검색은 **제목 검색** 중심, 태그는 **브라우즈 페이지**용. 태그를 부정확하게 채우면 **페이지 자체가 색인에서 빠질 수 있다**. 메타데이터(언어·접근성·입력)까지 채울수록 노출 면적이 늘어난다. <https://itch.io/docs/creators/getting-indexed>
- 개발자 공개 데이터: 다운로드형 15% vs **브라우저형 58%·50%** 전환. "브라우저에서 바로 플레이"가 가장 큰 마찰 제거. <https://itch.io/t/7376199/my-games-have-265k-views-and-135k-browser-plays-heres-what-got-them-seen>
- 페이지 구성: **커버 이미지 필수**, 숏 디스크립션은 슬로건이 아니라 **한 문장 설명**, 조작법은 **플레이 버튼 근처**. <https://foundplay.io/promote/itch-io-game>

> **→ 우리가 쓰는 방식**
> 태그는 정직하게 15~20개(장르 → 시점 → 모드 → 테마 → 분위기 순), `Play in browser` 전제로 zip 없이 업로드, 조작법을 플레이 버튼 바로 아래에 둔다. 커버는 **실제 플레이 화면**(민트 6×6 판)에서 잘라 쓴다 — 새 이미지 생성 금지 규칙에 따라 기존 화면 캡처만 사용.

### 1-6. 그래서 우리가 지키는 10가지 (모든 카피 공통)

1. **첫 줄에 정보**: 숫자·날짜·금액·결과. 인사·근황·"리뷰입니다" 금지.
2. **결론 먼저 2~3문장**: 읽는 사람이 스크롤을 멈추는 이유를 첫 화면에 준다.
3. **표 1개 + 체크리스트 1개**: 블로그·랜딩 공통. 훑어 읽는 사람을 붙잡는 유일한 장치.
4. **숫자는 도구가 실제로 계산한 값만**: §0-1에 없는 숫자는 쓰지 않는다. 새 통계를 만들지 않는다.
5. **한계·면책을 먼저**: "정부안이라 바뀔 수 있다", "법률 자문 아님", "추정치" — 신뢰가 클릭을 만든다.
6. **미디어 1장 이상**: 결과 화면 캡처. 새 이미지 생성 없이 기존 화면만.
7. **CTA는 한 번, 끝에**: 본문 중간에 링크를 흩뿌리지 않는다(네이버 스팸 유형).
8. **채널 규칙이 링크를 금하면 링크를 뺀다**: r/freelance는 제품명도 최소화.
9. **한 소재를 3각도로 재활용**: 블로그(정보) → 스레드(숫자 훅) → 레딧(만든 이야기).
10. **발행 7일·14일 뒤 제목·첫 줄만 고쳐 다시 측정**: 도달은 첫 줄보다 반복과 미디어가 만든다(1-1 실측 ②).

**금지선**: ① 없는 기능·수치·가격 ② 최상급·과장(revolutionary, best, 완벽한) ③ "광고 없음" 약속(애드센스 심사 중) ④ 이모지 도배 ⑤ 해시태그 5개 이상 ⑥ 다른 사람 글 복사·짜깁기.

---

## §2. 자체 블로그 5편 — 완성형 초안

### 2-0. 공통 규격

| 항목 | 규칙 |
|---|---|
| URL | `https://monomint-lab.github.io/blog/{slug}/` (G3 해결 전에는 네이버/티스토리 선발행) |
| 제목 | 핵심 키워드 앞쪽, **30자 이내**, 숫자·연도 포함, 특수문자 없음 |
| 메타 설명 | 80~120자, 결론+숫자+대상. "무료·가입 없음"은 넣어도 되고 "광고 없음"은 금지 |
| 첫 문단 | 결론 2~3문장. 인사·서론 금지 |
| 구조 | H2 3~5개, 각 H2 아래 표 또는 목록 1개 이상 |
| 내부 링크 | 도구 1개(본문 끝 CTA) + 관련 가이드 1개 + 다른 글 1개 = 3개 |
| 이미지 | 결과 화면 캡처 2~3장. 새 이미지 생성 금지. alt는 맥락 문장 |
| 스키마 | `Article` + `FAQPage` JSON-LD (각 글에 첨부) |
| 발행 후 | 7일·14일 뒤 제목·첫 줄만 수정, 본문 수치는 그대로 두고 각주로 날짜 표기 |

> **읽는 법**: 각 글의 `#### 본문 (그대로 붙여넣기)` 아래에 나오는 `##` 제목은 **발행할 글의 제목**이다(이 문서의 목차와 같은 레벨이라 헷갈릴 수 있다). 복사할 때는 `#### 본문` 다음 줄부터 다음 `####`(FAQ JSON-LD·발행 체크) 전까지를 통째로 가져간다.

**내부 링크 맵(5편이 서로를 받쳐 주는 구조)**

```
한글① 연봉 실수령 ←→ 한글③ 고정비 누수 ("줄어든 월급, 새는 돈부터 막기")
   │                      │
   └→ 도구 02-salary        └→ 도구 Tools
한글② 계약서 독소조항 ──→ 한글① 연봉 실수령 ("계약 정리 후 내 통장")
   └→ 도구 ReviewReply
영문① 1099 분기세금 ←→ 영문② W-2 vs 1099 (서로 순환)
   └→ 도구 Global 1호        └→ 도구 Global 2호
```

> 본문 안의 `/blog/...` 상대 링크는 `/blog/`가 생긴 뒤에 동작한다. 네이버·티스토리에 먼저 올릴 때는 `https://monomint-lab.github.io/blog/...` 절대 주소로 바꾸거나, 그 줄을 빼고 발행한다(죽은 내부 링크는 검색 평가에 손해).

---

### 2-1. 한글 ① — 2027 연봉 실수령액 계산법 & 4대보험 절세 포인트

| 항목 | 값 |
|---|---|
| 슬러그 | `/blog/2027-salary-take-home/` |
| SEO 제목 | **2027 연봉 실수령액, 4대보험 오르면 얼마 빠지나** (29자) |
| 메타 설명 | 2027년 국민연금 5.0%·장기요양 13.90% 인상으로 월급이 얼마나 줄어드는지, 월급 300만 원과 연봉 구간별 예시로 계산법과 절세 포인트까지 정리했습니다. |
| 대표 키워드 | 2027 연봉 실수령액, 2027 4대보험 요율 |
| 보조 키워드 | 국민연금 5.0%, 장기요양 13.90%, 실수령액 계산법, 부양가족 공제 완화, 비과세 식대 |
| 검색 의도 | 정보형(방법) + 비교형(2026 vs 2027) |
| 독자 TPO | 12월 급여명세서를 보거나 연봉협상·이직을 앞둔 직장인 |
| CTA | 2026 vs 2027 월급 실수령 비교기 + 2027 요율 가이드 |
| 이미지 | ① 결과 화면 항목별 표 ② 2026/2027 막대 비교 ③ 요율 표 캡처 |

#### 본문 (그대로 붙여넣기)

# 2027 연봉 실수령액, 4대보험 오르면 얼마 빠지나

결론부터 말하면, 2027년 월급은 **국민연금과 장기요양보험료가 더 빠지고 건강보험료는 그대로**입니다. 월급 300만 원 기준으로 2026년 2,611,530원에서 2027년 2,604,590원으로 **월 6,940원, 연 83,280원**이 줄어듭니다. 금액은 작아 보이지만 연봉이 높아질수록 커지고, 부양가족 공제 요건이 넓어져 되돌려 받는 쪽도 생깁니다.

이 글에서는 ① 2027년에 무엇이 바뀌는지, ② 내 실수령액을 계산하는 순서, ③ 연봉 구간별로 얼마가 달라지는지, ④ 실제로 줄일 수 있는 절세 포인트를 순서대로 정리합니다. 마지막에 계산기를 붙여 두었으니 내 숫자는 거기서 바로 확인할 수 있습니다.

## 2027년에 바뀌는 것: 국민연금 +0.25%p, 장기요양 +0.76%p

근로자가 부담하는 4대보험 중 2027년에 달라지는 것은 두 가지입니다.

| 항목 | 2026 | 2027 | 근로자 부담 변화 |
|---|---|---|---|
| 국민연금 | 4.75% | **5.00%** | +0.25%p (부칙 확정) |
| 건강보험 | 3.595% (총 7.19%) | 3.595% (총 7.19%) | 동결 |
| 장기요양 | 건강보험료의 13.14% | **13.90%** | 건강보험료가 같아도 증가 |
| 고용보험 | 0.9% | 0.9% (1.0%는 정부안) | 확정 전 |

국민연금은 2026년 4.75%에서 2027년 5.00%로 오릅니다. 사업주 부담까지 합치면 9.5%에서 10.0%가 됩니다. 장기요양보험료는 건강보험료에 곱하는 비율이 13.14%에서 13.90%로 올라, 건강보험료가 그대로여도 금액은 늘어납니다.

**주의할 것 하나** — 고용보험 1.0%는 아직 **정부안(입법예고)**입니다. 확정된 요율이 아니므로 계산기 기본값은 현행 0.9%이고, 1.0%가 될 경우를 따로 토글해서 볼 수 있게 만들었습니다. 월급 300만 원이면 고용보험이 27,000원에서 30,000원으로 3,000원 더 빠집니다.

## 내 실수령액 계산하는 순서 4단계

1. **비과세액을 뺀다** — 월급에서 식대 등 비과세 항목을 먼저 제외합니다. 비과세 식대는 월 20만 원까지가 일반적입니다.
2. **4대보험을 계산한다** — 국민연금은 기준소득월액(천 원 미만 절사, 41만~659만 원)에 요율을 곱하고, 건강보험·장기요양·고용보험은 과세월급에 요율을 곱합니다. 10원 미만은 절사합니다.
3. **과세표준과 소득세를 구한다** — 연간 총급여에서 근로소득공제·인적공제·연금보험료 공제·특별소득공제를 빼고 기본세율(6~45%)을 적용한 뒤, 근로소득세액공제와 자녀세액공제를 뺍니다. 지방소득세는 소득세의 10%입니다.
4. **12로 나눈다** — 여기까지가 월 실수령액입니다.

이 순서를 손으로 하면 20분, 계산기로는 30초입니다. 중요한 건 3단계에서 **국민연금이 늘면 소득세는 조금 줄어든다**는 점입니다. 연금보험료는 전액 소득공제 대상이라, 보험료가 오른 만큼 과세표준이 작아지기 때문입니다.

## 월급 300만 원이면 얼마나 달라지나

비과세 식대가 없고 부양가족이 본인 1명인 경우입니다.

| 항목(월) | 2026 | 2027 | 증감 |
|---|---|---|---|
| 급여(세전) | 3,000,000 | 3,000,000 | — |
| 국민연금 | 142,500 | 150,000 | +7,500 |
| 건강보험 | 107,850 | 107,850 | — |
| 장기요양 | 14,170 | 14,990 | +820 |
| 고용보험 | 27,000 | 27,000 | — |
| 소득세+지방세 | 96,950 | 95,570 | −1,380 |
| **실수령액** | **2,611,530** | **2,604,590** | **−6,940** |

보험료가 8,320원 늘고 세금이 1,380원 줄어, 합쳐서 월 6,940원입니다. 연 83,280원.

## 연봉이 높을수록 더 빠진다: 구간별 예시

부양가족 1명(본인), 비과세 식대 월 20만 원, 2027년 고용보험 0.9% 기준입니다.

| 연봉 | 2026 월 | 2027 월 | 월 차액 | 연 차액 |
|---|---|---|---|---|
| 3,000만 | 2,243,040 | 2,236,850 | −6,190 | −74,280 |
| 4,500만 | 3,239,780 | 3,231,550 | −8,230 | −98,760 |
| 6,000만 | 4,188,820 | 4,177,710 | −11,110 | −133,320 |
| 8,000만 | 5,403,707 | 5,390,507 | −13,200 | −158,400 |
| 1억 | 6,587,113 | 6,573,343 | −13,770 | −165,240 |

연봉이 높아지면 국민연금이 **기준소득월액 상한(659만 원)**에 먼저 닿아 증가 폭이 둔해지고, 장기요양 인상분은 계속 커집니다. 그래서 1억 구간의 차액이 8,000만 구간과 크게 다르지 않습니다.

## 실제로 줄일 수 있는 절세 포인트 5가지

**① 비과세 식대를 챙긴다.** 월 20만 원을 비과세로 받으면 4대보험과 소득세 기준이 그만큼 줄어듭니다. 급여명세서에서 식대가 과세로 들어가 있지 않은지 확인하세요.

**② 부양가족 공제 요건이 넓어졌다.** 2026년 12월 2일 국회를 통과한 개정으로 2027년부터 기본공제 소득요건이 연 소득 100만→300만 원, 총급여 500만→750만 원으로 완화됩니다. 그동안 소득이 조금 있다는 이유로 빠졌던 배우자·부모님이 다시 대상이 될 수 있습니다. 공제대상자가 한 명 늘면 과세표준이 150만 원 줄어, 15% 구간 기준 연 22만 5천 원 정도 가벼워집니다.

**③ 연금저축·IRP를 채운다.** 연금저축 600만 원(IRP 합산 900만 원)까지 세액공제가 됩니다. 총급여에 따라 공제율이 달라지므로 한도와 공제율은 해마다 신고 전에 확인하세요.

**④ 의료비·월세·기부처럼 빠뜨리기 쉬운 공제를 모은다.** 연말정산 때 국세청 홈택스의 '미리보기'로 빠진 항목을 먼저 확인하면 30분 안에 끝납니다.

**⑤ 부양가족 수에 본인을 포함한다.** 계산기와 서류 모두 본인을 포함한 수를 씁니다. 자녀는 8~20세만 자녀세액공제 대상입니다.

## 자주 묻는 질문

**Q. 계산기 결과를 그대로 믿어도 되나요?**
2027년 요율은 공개된 확정·정부안을 반영한 추정치입니다. 국회에서 법이 바뀌면 숫자도 바뀝니다. 급여 이체나 계약처럼 중요한 판단에는 회사 급여 담당자와 국민건강보험공단 안내를 함께 확인하세요.

**Q. 2027년 실수령액은 왜 줄어드나요?**
국민연금 근로자 부담이 4.75%에서 5.00%로 오르고 장기요양보험료율이 13.14%에서 13.90%로 인상되기 때문입니다. 연금 공제가 늘어 소득세는 소폭 줄지만 보험료 증가분을 모두 상쇄하지는 못합니다.

**Q. 건강보험료는 왜 그대로인가요?**
2026년과 2027년 건강보험료율을 7.19%(근로자 3.595%)로 동결로 반영했기 때문입니다. 다만 장기요양은 건강보험료에 곱하는 비율이 올라 함께 늘어납니다.

**Q. 고용보험 1.0%는 확정인가요?**
아닙니다. 정부안으로 입법예고 단계입니다. 계산기의 '2027 고용보험 1.0% 정부안 반영' 토글을 켜면 1.0% 결과를 바로 비교할 수 있습니다.

## 내 숫자는 30초면 나옵니다

연봉·부양가족 수·비과세 식대만 넣으면 2027년 월 실수령액을 2026년과 항목별로 나란히 보여 줍니다. 입력한 값은 서버로 가지 않고 이 브라우저에만 남습니다.

→ **[2026 vs 2027 월급 실수령 비교기](https://monomint-lab.github.io/Monomint.Services/apps/02-salary-2027/)**
→ 요율과 계산 근거를 더 자세히: [2027 요율 가이드](https://monomint-lab.github.io/Monomint.Services/apps/02-salary-2027/guide.html)
→ 월급이 줄어든 해, 새는 돈부터 막기: [구독료·고정비 누수 30초 진단](/blog/subscription-leak-30s/)

## 만들면서 확인한 것

이 계산기를 만들 때 가장 오래 걸린 부분은 계산이 아니라 **'확정'과 '정부안'을 구분하는 일**이었습니다. 국민연금 5.0%는 부칙으로 확정되어 있지만 고용보험 1.0%는 입법예고 단계라, 둘을 같은 표에 섞으면 사용자가 확정된 것으로 오해합니다. 그래서 확정 요율은 기본값으로, 정부안은 토글로 분리하고 화면에 그 사실을 적었습니다. 숫자가 틀리는 것보다, 숫자가 어디까지 확실한지를 말하지 않는 것이 더 위험하기 때문입니다.

*이 글은 일반 정보이며 세무 자문이 아닙니다. 요율·공제는 국회 의결과 고시에 따라 달라질 수 있습니다. 최종 수정: 2026-12-13.*

#### FAQ JSON-LD

```json
{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
{"@type":"Question","name":"2027년 실수령액은 왜 줄어드나요?","acceptedAnswer":{"@type":"Answer","text":"국민연금 근로자 부담이 4.75%에서 5.00%로 오르고 장기요양보험료율이 건강보험료의 13.14%에서 13.90%로 인상되기 때문입니다. 연금 공제가 늘어 소득세는 소폭 줄지만 보험료 증가분을 모두 상쇄하지는 못합니다. 월급 300만 원 기준 월 6,940원, 연 83,280원 줄어듭니다."}},
{"@type":"Question","name":"2027년 고용보험 1.0%는 확정인가요?","acceptedAnswer":{"@type":"Answer","text":"아닙니다. 2027년 고용보험료율 1.0%는 정부안으로 입법예고 단계입니다. 계산기 기본값은 현행 0.9%이고, 토글로 1.0% 결과를 비교할 수 있습니다."}},
{"@type":"Question","name":"건강보험료는 2027년에 오르지 않나요?","acceptedAnswer":{"@type":"Answer","text":"건강보험료율은 7.19%(근로자 3.595%)로 동결로 반영했습니다. 다만 장기요양보험료는 건강보험료에 곱하는 비율이 13.14%에서 13.90%로 올라 함께 증가합니다."}},
{"@type":"Question","name":"부양가족 공제는 어떻게 달라지나요?","acceptedAnswer":{"@type":"Answer","text":"2026년 12월 2일 통과한 세법 개정으로 2027년부터 기본공제 소득요건이 연 소득 100만 원에서 300만 원, 총급여 500만 원에서 750만 원으로 완화됩니다. 공제대상자가 한 명 늘면 과세표준이 150만 원 줄어듭니다."}}]}
```

#### 발행 체크
- [ ] 제목 30자 이내, '2027 연봉 실수령액'이 앞쪽
- [ ] 첫 문단에 금액(6,940원)·날짜(2027) 있음
- [ ] 표 3개, 체크리스트 성격의 절세 포인트 5개
- [ ] "확정/정부안" 구분 문단 유지 (신뢰 핵심)
- [ ] CTA 1회 + 가이드 링크 1회 + 다른 글(한글③) 링크 1회
- [ ] 면책·최종 수정일 표기

---

### 2-2. 한글 ② — 프리랜서·알바 계약서 사인 전 꼭 봐야 할 독소조항 5가지

| 항목 | 값 |
|---|---|
| 슬러그 | `/blog/contract-red-flags/` |
| SEO 제목 | **프리랜서·알바 계약서 독소조항 5가지, 사인 전 확인** (29자) |
| 메타 설명 | 위약금·자동 갱신·일방 해지·지재권 양도·관할 조항. 계약서에서 실제로 문제가 되는 5가지 문구와 바꿔 쓸 문장, 근거 법령을 정리했습니다. |
| 대표 키워드 | 계약서 독소조항, 알바 근로계약서 위약금 |
| 보조 키워드 | 프리랜서 외주 계약서, 지재권 양도, 자동 갱신, 관할 법원, 근로기준법 제20조 |
| 검색 의도 | 정보형(체크리스트) + 위험 회피형 |
| 독자 TPO | 외주 계약서를 받은 프리랜서, 첫 알바 계약을 앞둔 사람, 전월세 특약을 쓰는 세입자 |
| CTA | 계약서 독소조항 체크기(ClauseGuard) |
| 이미지 | ① 안전 점수 게이지 결과 화면 ② 조항 카드(위험·근거·안전 문구) ③ 사진 OCR 화면 |

#### 본문 (그대로 붙여넣기)

# 프리랜서·알바 계약서 독소조항 5가지, 사인 전 확인

계약서에 **'위약금'** 세 글자가 보이면 일단 멈추세요. 근로계약(알바·정규직)에서 근로계약 불이행에 대한 위약금을 미리 정하는 조항은 **효력이 없습니다**(근로기준법 제20조). 그런데도 이런 문구는 지금도 계약서에 버젓이 들어옵니다. 서명하고 나면 다투는 데 시간과 돈이 들기 때문에, 사인 전 5분이 훨씬 싸게 끝납니다.

아래 5가지는 계약서 검사 도구를 만들면서 실제로 가장 자주 걸러지는 유형입니다. 각 항목에서 **① 실제로 들어오는 문구 ② 왜 위험한지 ③ 바꿔 쓸 문장 ④ 근거**를 함께 적었습니다.

## 1. 위약금·손해배상 예정 조항

**들어오는 문구**: "계약 기간 중 중도 포기 시 총 계약금의 30%를 위약금으로 지급한다." "업무 중 발생한 손해는 근로자가 전액 배상한다."

**왜 위험한가**: 알바·근로계약이라면 위약금 예정 자체가 금지됩니다. 프리랜서 계약이라도 실제 손해보다 과한 예정액은 법원이 감액할 수 있지만(민법 제398조), 다투기 전까지 돈이 묶이고 관계가 상합니다. "손해 전액 배상"은 고의·중과실이 아닌 실수까지 뒤집어쓰는 구조입니다.

**바꿔 쓸 문장**: "귀책사유로 계약을 중도 해지하는 경우, 상대방이 입은 실제 손해를 기준으로 배상한다."

**근거**: 근로기준법 제20조(위약 예정의 금지), 민법 제398조(손해배상액의 예정과 감액)

## 2. 자동 갱신·묵시적 연장 조항

**들어오는 문구**: "계약 만료 30일 전까지 별도 의사 표시가 없으면 동일 조건으로 1년 자동 연장한다."

**왜 위험한가**: 프리랜서·전월세 모두에서 발목을 잡습니다. 통지 기한을 놓치면 원하지 않는 계약이 1년 더 붙고, 그 사이 단가나 보증금을 올릴 협상력이 사라집니다. 특히 전월세는 갱신거절 사유가 법으로 제한되어 있어(주택임대차보호법), 자동 갱신 문구와 갱신거절 통지 기한을 함께 봐야 합니다.

**바꿔 쓸 문장**: "계약 만료 시 당사자 간 별도 서면 합의가 있는 경우에만 갱신하며, 갱신하지 않을 경우 보증금·잔금은 종료일로부터 7일 내 반환한다."

**근거**: 주택임대차보호법 제6조·제6조의3(계약갱신요구권), 민법 제618조 이하

## 3. 일방 해지·중도 해지 조항

**들어오는 문구**: "발주처는 언제든지 본 계약을 해지할 수 있으며, 이 경우 수급인은 이의를 제기하지 않는다."

**왜 위험한가**: 한쪽만 해지할 수 있으면 남는 쪽은 이미 투입한 시간과 비용을 보전받기 어렵습니다. 도급 계약은 일이 완성되기 전에 발주처가 해지할 수 있지만, 그때는 **수급인의 손해를 배상**해야 합니다(민법 제673조). '이의를 제기하지 않는다'는 문구가 그 권리를 미리 포기시키는 구조입니다.

**바꿔 쓸 문장**: "발주처가 작업 완성 전 계약을 해지하는 경우, 착수금은 반환하지 않고 진행된 작업에 대한 대금과 실제 손해를 정산한다."

**근거**: 민법 제673조(도급인의 해제), 민법 제393조(손해배상의 범위)

## 4. 지재권 일괄 양도 조항

**들어오는 문구**: "본 계약과 관련하여 발생한 모든 결과물과 지식재산권은 발주처에 귀속된다."

**왜 위험한가**: '모든' 결과물에는 계약 범위 밖 작업물, 이전에 만들어 둔 템플릿, 재사용 라이브러리까지 들어갈 수 있습니다. 프로그램은 특히 조심해야 합니다. 저작재산권을 전부 양도할 때 특약이 없으면 **프로그램은 2차적저작물작성권까지 함께 양도된 것으로 추정**됩니다(저작권법 제45조 제2항 단서). 내가 만든 코드를 다른 클라이언트에 재사용하려던 계획이 여기서 막힙니다.

**바꿔 쓸 문장**: "이번 계약에서 새로 작성한 최종 결과물에 한해 발주처에 이용권을 부여한다. 수급인이 기존에 보유한 템플릿·라이브러리와 포트폴리오 게시 권리는 수급인에게 유보한다."

**근거**: 저작권법 제9조(업무상저작물), 제45조(저작재산권의 양도)

## 5. 관할 법원·비용 전가 조항

**들어오는 문구**: "분쟁은 발주처 소재지 법원을 전속 관할로 하며, 소송·변호사 비용은 수급인이 부담한다."

**왜 위험한가**: 금액이 작은 분쟁에서 상대 지역까지 가야 하면 **가는 것 자체가 포기**가 됩니다. 변호사 비용 전가 조항은 이기고도 손해 보는 구조를 만듭니다. 합의로 관할을 정할 수는 있지만, 근로자·소비자처럼 약한 쪽에 일방적으로 불리한 전속 관할은 제한될 수 있습니다.

**바꿔 쓸 문장**: "분쟁은 대한민국 법원을 관할로 하며, 비용은 패소한 당사자가 부담한다."

**근거**: 민사소송법상 합의관할 규정, 민법 제2조(신의성실)

## 알바 계약서라면 여기에 하나 더

근로계약을 맺을 때 사용자는 **임금, 소정근로시간, 휴일, 연차 유급휴가**를 명시한 서면을 근로자에게 교부해야 합니다(근로기준법 제17조). 구두로 "주 15시간 넘으면 주휴수당 준다"고 했다면 그 내용이 계약서에 있어야 합니다. 최저임금보다 낮은 시급은 그 자체로 효력이 없고, 차액을 청구할 수 있습니다.

| 확인 항목 | 계약서에 있어야 하는 문구 |
|---|---|
| 임금 | 시급·월급, 계산 방법, 지급일 |
| 근로시간 | 소정근로시간, 휴게시간 |
| 휴일·휴가 | 주휴일, 연차 유급휴가 |
| 업무 | 담당 업무, 근무 장소 |
| 수당 | 연장·야간·휴일 근로 수당 계산법 |

## 사인 전 5분 체크리스트

- [ ] 위약금·손해배상 "전액" 문구가 있는가
- [ ] 자동 갱신과 통지 기한(30일? 60일?)이 적혀 있는가
- [ ] 해지 권한이 한쪽에만 있는가
- [ ] 지재권 양도 범위가 "이번 결과물"로 한정되는가
- [ ] 관할 법원이 내가 갈 수 있는 곳인가
- [ ] 알바라면 임금·근로시간·휴일이 서면으로 있는가
- [ ] 최저임금 이상인가
- [ ] 특약이 본문과 모순되지 않는가

## 계약서 사진 한 장이면 됩니다

종이 계약서밖에 없다면 사진을 찍어 올리세요. 브라우저 안에서 글자를 읽어(한글·영문 OCR) 위험 조항을 찾아 주고, **100점 만점 안전 점수**와 리스크 분포, 조항별 법적 근거, 바꿔 쓸 안전 문구까지 보여 줍니다. 사진과 문구는 서버로 전송되지 않습니다.

→ **[계약서 독소조항 체크기 열기](https://monomint-lab.github.io/Monomint.ReviewReply/)**
→ 계약을 정리했다면 내 통장도: [2027 연봉 실수령액, 4대보험 오르면 얼마 빠지나](/blog/2027-salary-take-home/)

## 자주 묻는 질문

**Q. 알바 계약서의 위약금 조항은 정말 무효인가요?**
근로계약 불이행에 대한 위약금이나 손해배상액을 미리 정하는 계약은 근로기준법 제20조가 금지합니다. 다만 실제로 다투려면 노동청 진정이나 법률 상담이 필요할 수 있습니다.

**Q. 프리랜서인데 위약금 조항이 있으면 무조건 무효인가요?**
아닙니다. 프리랜서는 근로기준법이 아니라 민법이 적용되어 위약금 약정 자체는 가능합니다. 다만 실제 손해보다 부당하게 과다하면 법원이 감액할 수 있습니다.

**Q. 계약서를 이미 서명했는데 되돌릴 수 있나요?**
조항의 효력을 다투거나 수정 합의를 요청할 수는 있지만, 분쟁이 되면 시간과 비용이 듭니다. 그래서 사인 전에 확인하는 것이 가장 싸게 끝나는 방법입니다.

*이 글은 일반적인 계약 리스크 1차 체크용이며 법률 자문이 아닙니다. 개별 사안은 노무사·변호사와 상담하세요. 최종 수정: 2026-12-13.*

#### FAQ JSON-LD

```json
{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
{"@type":"Question","name":"알바 근로계약서의 위약금 조항은 무효인가요?","acceptedAnswer":{"@type":"Answer","text":"근로계약 불이행에 대한 위약금이나 손해배상액을 미리 정하는 계약은 근로기준법 제20조가 금지합니다. 실제 분쟁에서는 노동청 진정이나 법률 상담이 필요할 수 있습니다."}},
{"@type":"Question","name":"프리랜서 계약서의 위약금 조항도 무효인가요?","acceptedAnswer":{"@type":"Answer","text":"프리랜서는 근로기준법이 아니라 민법이 적용되어 위약금 약정 자체는 가능합니다. 다만 실제 손해보다 부당하게 과다하면 법원이 감액할 수 있습니다(민법 제398조)."}},
{"@type":"Question","name":"계약서에 지재권 일괄 양도 조항이 있으면 무엇이 문제인가요?","acceptedAnswer":{"@type":"Answer","text":"계약 범위 밖 작업물, 기존 템플릿, 재사용 라이브러리까지 양도될 수 있습니다. 특히 저작재산권을 전부 양도할 때 특약이 없으면 프로그램은 2차적저작물작성권까지 양도된 것으로 추정됩니다(저작권법 제45조 제2항 단서)."}},
{"@type":"Question","name":"계약서 사진만 있어도 검사할 수 있나요?","acceptedAnswer":{"@type":"Answer","text":"사진·캡처를 올리면 브라우저 안에서 한글·영문 OCR로 글자를 읽어 검사합니다. 사진과 문구는 서버로 전송되지 않습니다."}}]}
```

#### 발행 체크
- [ ] '위약금' 첫 줄 훅 유지 (숫자 대신 즉시 행동 유도)
- [ ] 5개 항목 모두 문구 예시·이유·대체 문장·근거 4종 세트
- [ ] 알바/프리랜서 구분 명시 (독자 오해 방지)
- [ ] 법률 자문 아님 면책 + 최종 수정일
- [ ] CTA 1회, 체크리스트 8개

---

### 2-3. 한글 ③ — 매달 나가는 고정비·구독료 누수 30초 만에 잡는 법

| 항목 | 값 |
|---|---|
| 슬러그 | `/blog/subscription-leak-30s/` |
| SEO 제목 | **구독료·고정비 누수 30초 진단, 10년 865만 원** (29자) |
| 메타 설명 | 월 5만 원 새는 돈은 10년이면 865만 원입니다. 금액 입력 없이 버튼 5개로 30초에 누수 등급과 1순위 절감 액션을 찾는 방법을 정리했습니다. |
| 대표 키워드 | 구독료 정리, 고정비 줄이는 법 |
| 보조 키워드 | 안 쓰는 구독 해지, 카드 연회비, 통신비 절감, 구독 누수, 30초 진단 |
| 검색 의도 | 정보형(방법) + 실행형 |
| 독자 TPO | 월급날 카드 명세서를 보고 "이게 뭐지" 싶은 순간, 이직·독립 후 고정비가 늘었을 때 |
| CTA | 고정비·구독 누수 진단기(LeakFinder) |
| 이미지 | ① 30초 퀵 진단 첫 화면 ② 등급 카드(S~D) ③ 10년 복리 비교 차트 |

#### 본문 (그대로 붙여넣기)

# 구독료·고정비 누수 30초 진단, 10년 865만 원

**월 5만 원**이 새고 있으면 10년 뒤 통장에서 사라지는 돈은 600만 원입니다. 그 돈을 연 7%로 굴렸다면 **865만 원**입니다. 안 쓰는 구독 하나, 잊고 있던 연회비 하나가 이 정도입니다. 그런데 대부분은 "얼마인지"를 몰라서 손을 못 댑니다. 그래서 금액 입력부터 없앴습니다.

## 30초면 끝나는 이유: 금액을 묻지 않는다

정확한 금액을 적으라고 하면 사람은 여기서 멈춥니다. 카드 명세서를 열어야 하고, 구독료가 몇 개인지 세야 하고, 통신비 약정이 언제 끝나는지 찾아야 합니다. 그래서 첫 화면은 **버튼 5개**만 묻습니다.

| 질문 | 고르는 것 |
|---|---|
| ① 월 고정비 구간 | 30만 미만 / 30~60 / 60~100 / 100만 이상 |
| ② 구독 개수 | 0~2 / 3~5 / 6~9 / 10개 이상 |
| ③ 안 쓰는 구독 | 없음 / 1개 / 2개 / 3개 이상 |
| ④ 통신·보험 점검 시기 | 최근 1년 / 1~2년 전 / 3년 이상 모름 |
| ⑤ 커피·배달 빈도 | 거의 안 함 / 주 1~2회 / 거의 매일 |

다섯 번 누르면 **누수 등급(S~D)·100점 스코어·예상 월 누수·1순위 절감 액션**이 바로 나옵니다. 금액이 정확한 사람만을 위한 도구가 아니라, 아직 모르는 사람이 첫발을 떼는 도구입니다. 정확히 계산하고 싶으면 같은 화면의 '정밀 계산하기'를 펼쳐 청구서 금액을 넣으면 됩니다.

## 새는 돈은 다섯 군데에서 나온다

| 유형 | 흔한 신호 | 첫 행동 |
|---|---|---|
| 방치 구독 | 작년에 쓴 앱이 아직 결제 중 | 해지 링크 열고 오늘 1개 정리 |
| 카드 연회비 | 혜택을 못 쓰는데 매년 결제 | 실적 조건 확인 후 해지·전환 |
| 통신비 | 약정 끝난 걸 모르고 계속 같은 요금 | 약정 종료일 확인 후 요금제 변경 |
| 배달·카페 | 주 3회 이상, 건당 1만 원 안팎 | 주 1회로 줄이는 것만으로 월 8~10만 |
| 보험·멤버십 | 중복 보장, 안 가는 gym | 보장 중복 확인, 월 단위 결제로 전환 검토 |

## 10년으로 보면 크기가 달라진다

매달 새는 금액을 10년 굴렸을 때입니다(월 복리, 세전 단순 가정).

| 월 누수 | 10년 단순 합 | 연 3% | 연 7% |
|---|---|---|---|
| 3만 원 | 360만 | 419만 | 519만 |
| 5만 원 | 600만 | 699만 | **865만** |
| 10만 원 | 1,200만 | 1,397만 | 1,731만 |

"5만 원이 뭐 대수냐"가 865만 원이 되는 구조입니다. 반대로 말하면, 지금 5만 원을 정리하는 것이 10년 뒤 865만 원을 만드는 일과 같습니다.

## 해지가 안 되는 이유는 '귀찮음'이다

구독을 정리하지 못하는 진짜 이유는 돈이 아깝지 않아서가 아니라, **어디서 해지하는지 찾는 데 시간이 들기 때문**입니다. 그래서 진단 결과에 서비스별 **공식 해지 링크**를 붙였습니다. 검색해서 블로그를 세 개 거치는 대신, 링크를 열고 끝냅니다.

- **결제일 캘린더** — 구독별 결제일을 한 화면에 모아 보여 줍니다. 해지 전에 결제일을 피할 수 있습니다.
- **.ics 리마인더** — 통신 약정 종료일, 연회비 결제일을 캘린더에 넣어 두면 그날 알림이 옵니다.
- **CSV 내보내기** — 정리한 목록을 엑셀로 넘겨 가계부와 맞춰 볼 수 있습니다.

## 오늘 할 일 3가지

1. 30초 진단을 하고 **등급과 1순위 액션**만 확인한다.
2. 1순위 하나만 **오늘 해지한다**. 5개를 한 번에 하려다 0개가 되는 것이 가장 흔한 실패입니다.
3. 해지한 금액을 **다른 계좌로 자동이체**한다. 안 그러면 그 돈은 다른 구독으로 다시 샙니다.

## 자주 묻는 질문

**Q. 금액을 몰라도 결과가 나오나요?**
네. 첫 화면은 구간과 개수만 묻고 예상 누수를 보여 줍니다. 정확한 금액은 '정밀 계산하기'에서 넣으면 됩니다.

**Q. 입력한 금액이 저장되나요?**
이 브라우저에만 남습니다. 서버로 보내지 않고, 공유 링크를 쓰면 주소에만 담깁니다.

**Q. 등급이 낮게 나오면 돈을 못 아끼나요?**
등급은 또래 대비 위치를 보여 주는 참고 지표입니다. 등급이 좋아도 1순위 액션이 남아 있으면 그건 아직 새는 돈입니다.

## 30초 진단 시작하기

→ **[고정비·구독 누수 진단기 열기](https://monomint-lab.github.io/Monomint.Tools/)**
→ 등급 기준과 사례 3건: [누수 진단 가이드](https://monomint-lab.github.io/Monomint.Tools/guide.html)
→ 줄어든 월급, 미리 알고 대비하려면: [2027 연봉 실수령액](/blog/2027-salary-take-home/)

## 만들면서 확인한 것

처음 버전은 20개 항목에 금액을 넣는 정밀 계산기였습니다. 그런데 테스트에서 사람들이 두 번째 항목에서 멈췄습니다. "넷플릭스 얼마더라"를 확인하러 다른 앱을 여는 순간 이탈합니다. 그래서 기본 화면을 **금액 없는 퀵 진단**으로 바꾸고 정밀 계산은 접어 두었습니다. 결과를 보여 준 뒤에야 사람은 금액을 넣을 마음이 생깁니다. 순서를 바꾼 것만으로 첫 진단 완료율이 달라졌습니다.

*금액 예시는 이해를 돕기 위한 가정이며 투자 수익을 보장하지 않습니다. 최종 수정: 2026-12-13.*

#### FAQ JSON-LD

```json
{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
{"@type":"Question","name":"구독료 누수는 어떻게 30초에 진단하나요?","acceptedAnswer":{"@type":"Answer","text":"월 고정비 구간, 구독 개수, 안 쓰는 구독, 통신·보험 점검 시기, 커피·배달 빈도 다섯 가지만 고르면 예상 월 누수와 등급(S~D), 1순위 절감 액션이 바로 나옵니다. 금액 입력은 선택입니다."}},
{"@type":"Question","name":"월 5만 원을 10년 모으면 얼마인가요?","acceptedAnswer":{"@type":"Answer","text":"단순 합이면 600만 원, 연 3% 복리면 약 699만 원, 연 7% 복리면 약 865만 원입니다. 세전 가정이며 수익을 보장하지 않습니다."}},
{"@type":"Question","name":"해지 링크는 어떻게 찾나요?","acceptedAnswer":{"@type":"Answer","text":"진단 결과의 해지 실행 플랜에 서비스별 공식 해지 링크와 해지 마법사가 있습니다. 결제일 캘린더와 .ics 리마인더, CSV 내보내기도 같은 화면에서 제공합니다."}}]}
```

#### 발행 체크
- [ ] 첫 줄 숫자 훅(5만 원 → 865만 원) 유지, 계산 가정 명시
- [ ] 표 3개(5문항·누수 5종·복리)
- [ ] '오늘 할 일 3가지'로 실행 연결
- [ ] 같은 내용을 스레드 카피(§4-E)로 재활용

---

### 2-4. 영문 ① — 2026 US 1099 Freelancer Quarterly Tax & Hourly Rate Guide

> **발행 전 조건**: Monomint.Global 공개 + Pages(G1). 지금 링크는 404다.

| 항목 | 값 |
|---|---|
| 슬러그 | `/blog/1099-quarterly-tax-hourly-rate/` |
| SEO title (57) | **2026 US 1099 Freelancer Quarterly Tax & Hourly Rate Guide** |
| H1 | US 1099 freelancer guide: quarterly taxes and the rate you actually need |
| Meta description (152) | Self-employment tax, 2027 brackets, four quarterly dates and the hourly rate behind a take-home goal — worked out with real numbers. Free calculator, no sign-up. |
| Primary keywords | 1099 tax calculator, freelance hourly rate calculator, quarterly estimated tax 2027 |
| Secondary | self-employment tax 15.3%, set aside for taxes 1099, how much to charge freelance |
| Intent | Informational + tool-seeking (high commercial value: tax/accounting ads) |
| Reader | US freelancers/contractors paid on 1099, first-year independents, people who just quit a W-2 |
| CTA | Freelance Rate & Quarterly Tax Calculator (Global #1) |
| Images | ① result card with quarterly schedule ② bracket table ③ "set aside per $1,000" row |

#### 본문 (그대로 붙여넣기)

# US 1099 freelancer guide: quarterly taxes and the rate you actually need

**Your last 2026 estimated payment is due January 15, 2027.** If the money is not set aside yet, the problem is usually not discipline — it is that nobody told you which number to watch. This guide gives you that number, then turns it into an hourly rate you can quote.

Everything below uses **tax year 2027 figures** (the numbers the calculator runs on): the IRS inflation adjustments in Rev. Proc. 2026-35 and the SSA 2027 wage base. If you are closing out 2026, the January 15 payment settles that year; the four dates further down are the 2027 schedule you plan with.

## The four numbers that decide your tax

1. **Net profit** — what you invoice minus business expenses. Not gross revenue.
2. **Self-employment tax** — 15.3% of 92.35% of net profit (12.4% Social Security up to the wage base, 2.9% Medicare with no cap).
3. **Taxable income** — net profit minus half of the SE tax, minus the standard deduction, minus a simplified 20% QBI deduction.
4. **Total tax** — SE tax + federal income tax + state estimate. Divide by four for the quarterly payment.

That is the whole machine. The mistakes happen in step 1 and step 3.

## What the 2027 numbers actually are

| Item | 2027 figure |
|---|---|
| Standard deduction | $16,600 single / $33,200 married filing jointly |
| Social Security wage base | **$192,300** |
| Additional Medicare | 0.9% above $200,000 single / $250,000 MFJ |
| QBI deduction | up to 20% of qualified business income (simplified here) |
| Estimated tax due dates | Apr 15, Jun 15, Sep 15, 2027 · **Jan 18, 2028** |

Single-filer brackets for 2027:

| Taxable income | Rate |
|---|---|
| $0 – $12,800 | 10% |
| $12,800 – $52,025 | 12% |
| $52,025 – $109,125 | 22% |
| $109,125 – $208,325 | 24% |
| $208,325 – $264,550 | 32% |
| $264,550 – $661,375 | 35% |
| over $661,375 | 37% |

## A worked example you can copy

Single filer, 5% state income tax, **$120,000 invoiced**, **$3,000** of business expenses, no health insurance premium in this example.

| Line | Amount |
|---|---|
| Net profit | $117,000 |
| Self-employment tax | **−$16,532** |
| Half SE deduction | $8,266 (already reflected below) |
| AGI | $108,734 |
| Taxable income after $16,600 standard deduction and QBI | $73,707 |
| Federal income tax | −$10,757 |
| State income tax (5%) | −$5,437 |
| **Take-home** | **$84,275** |
| **Effective rate on net profit** | **28.0%** |
| **Each quarterly payment** | **$8,181** |
| **Set aside per $1,000 invoiced** | **$280** |

*Rounded to the nearest dollar; the rounded lines can add up to $1 off the total.*

Notice the shape of it. The SE tax alone is $16,532 — more than the federal income tax. That is the line new freelancers miss, because a W-2 paycheck only shows their own 7.65%.

## The set-aside rule that survives a bad month

Take the **$280 per $1,000** number and move it the day the invoice is paid, not the day the tax is due. On a $4,500 invoice that is $1,260 into a separate account. If your effective rate is lower, you keep the difference at tax time. If it is higher — a good year, a big state rate — you will be glad you rounded up.

Two practical notes:

- **Estimated payments have a safe harbor.** You are generally penalty-free if you pay at least 90% of this year's tax or 100% of last year's (110% if your prior-year AGI was above $150,000). If income is lumpy, pay the prior-year amount in four equal parts and settle in April.
- **The January payment is the one people forget.** December invoices arrive, the money feels like income, and 30% of it is already the IRS's.

## From take-home goal to hourly rate

This is the question the calculator was built for: *what do I have to charge?*

Take a **$75,000 take-home goal**, **25 billable hours a week**, **46 working weeks**, $3,000 expenses, 5% state.

| Step | Number |
|---|---|
| Billable hours per year | 1,150 |
| Gross revenue needed | **$105,702** |
| Hourly rate | **$91.91** |
| 8-hour day rate | **$735** |
| Set aside per $1,000 invoiced | $270 |

The billable-hours input matters more than any other. A salary pays for 2,080 hours including vacation and holidays; a contract pays only for the hours you bill. Drop from 25 to 20 billable hours and the same take-home needs a rate 25% higher — with no change in your skill, your market, or your client.

## Five things that quietly raise your bill

| Mistake | What it costs |
|---|---|
| Quoting from gross revenue instead of net profit | You under-price by your expense ratio |
| Assuming 40 billable hours | Admin, sales and learning are unpaid |
| Forgetting the 7.65% the employer used to pay | About $7,650 on $100,000 |
| Ignoring state tax | 0–13% depending on where you live |
| Treating the QBI deduction as guaranteed | It phases out for some service businesses at higher income |

## A pre-invoice checklist

- [ ] Is this invoice's set-aside already moved to the tax account?
- [ ] Are expenses for this month recorded (software, hardware, coworking, fees)?
- [ ] Is the next quarterly date on the calendar (Apr 15 / Jun 15 / Sep 15 / Jan 18)?
- [ ] Did the state rate change this year?
- [ ] If income jumped, does the safe-harbor payment still cover you?
- [ ] Is the hourly rate still above the break-even you calculated?
- [ ] Health insurance premium counted as a deduction, not just an expense?

## Frequently asked questions

**Do I owe self-employment tax on gross revenue?**
No. It is calculated on net profit (revenue minus ordinary business expenses), and then on 92.35% of that figure. Gross revenue is only the starting point.

**Why is my effective rate lower than my bracket?**
Because the standard deduction, half of the SE tax, business expenses and the QBI deduction all come off before the bracket applies. A 22% bracket often lands at an 18–20% federal effective rate.

**What if I also have a W-2 job?**
The wage base and the additional Medicare threshold are shared between the two. The calculator assumes the 1099 work is your only income, so treat the result as an upper bound and ask a tax preparer about withholding on the W-2 side.

**Is this tax advice?**
No. It is a planning estimate built on published 2027 figures, with simplifications listed on the page (no credits, itemized deductions, other income or state brackets). For a return you sign, use a preparer.

**Does the calculator send my numbers anywhere?**
No. It runs in your browser; the last inputs stay in local storage and a share link carries them only in the link itself.

## Run your own numbers

→ **[Freelance Rate & Quarterly Tax Calculator (2027)](https://monomint-lab.github.io/Monomint.Global/apps/freelance-tax/)** — free, no sign-up, nothing uploaded.
→ Comparing a contract offer with a salary? Read **[W-2 vs 1099: how much more should a contractor charge](/blog/w2-vs-1099-2026/)**.

## Why this exists

I built this after watching a friend quote $65 an hour against a $90,000 salary and call it a raise. On paper it was $29,600 more. After self-employment tax, health insurance and the lost 401(k) match it was $846 — for a year of unpaid vacation, admin and client hunting. The calculator exists so that comparison takes 30 seconds instead of an argument, and so the number you quote starts from what you keep rather than what you invoice.

*Sources: IRS inflation adjustments for tax year 2027 (Rev. Proc. 2026-35); SSA 2027 wage base fact sheet. Figures are estimates for planning, not tax advice. Last updated 2026-12-13.*

#### FAQ JSON-LD

```json
{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
{"@type":"Question","name":"Do I owe self-employment tax on gross revenue?","acceptedAnswer":{"@type":"Answer","text":"No. Self-employment tax is 15.3% of 92.35% of net profit — revenue minus ordinary business expenses. Gross revenue is only the starting point."}},
{"@type":"Question","name":"When are 2027 quarterly estimated taxes due?","acceptedAnswer":{"@type":"Answer","text":"For tax year 2027 the federal dates are April 15, June 15 and September 15, 2027, and January 18, 2028. The payment due January 15, 2027 settles tax year 2026."}},
{"@type":"Question","name":"How much should I set aside from each invoice?","acceptedAnswer":{"@type":"Answer","text":"In the guide's example ($120,000 invoiced, $3,000 expenses, single filer, 5% state) the total tax is $32,725 on $117,000 of net profit — about $280 for every $1,000 invoiced."}},
{"@type":"Question","name":"How do I turn a take-home goal into an hourly rate?","acceptedAnswer":{"@type":"Answer","text":"Divide by the hours you can actually bill, not 2,080. A $75,000 take-home goal at 25 billable hours a week for 46 weeks (1,150 hours) needs about $105,702 of revenue, or $91.91 an hour."}},
{"@type":"Question","name":"Is the QBI deduction included?","acceptedAnswer":{"@type":"Answer","text":"A simplified 20% QBI deduction is included and can be switched off. The full limits and phase-outs for specified service businesses at higher incomes are not modelled."}}]}
```

#### 발행 체크
- [ ] G1 해결 후 링크 200 확인
- [ ] 제목에 연도(2026)·1099·quarterly·hourly 전부 포함
- [ ] 2026/2027 구분 문단 유지 (신뢰)
- [ ] 표 5개, 금액은 도구 계산값과 일치
- [ ] 면책·출처·수정일

---

### 2-5. 영문 ② — W-2 vs 1099: How Much More Should a Contractor Charge in 2026?

> **발행 전 조건**: G1 + PR #2(`apps/w2-vs-1099`) 머지. 링크: `.../Monomint.Global/apps/w2-vs-1099/`

| 항목 | 값 |
|---|---|
| 슬러그 | `/blog/w2-vs-1099-2026/` |
| SEO title (62) | **W-2 vs 1099: How Much More Should a Contractor Charge in 2026?** |
| H1 | W-2 vs 1099: how much more should a contractor charge? |
| Meta description (149) | A $90,000 salary and a $65/hour contract are closer than they look. Here is the break-even rate, the four things that move it, and how to negotiate with it. |
| Primary keywords | W-2 vs 1099, contractor rate vs salary, 1099 vs salary calculator |
| Secondary | break-even contract rate, self-employment tax vs payroll tax, contract rate multiplier |
| Intent | Comparison / decision (people holding two offers) |
| Reader | Someone choosing between a salaried offer and a contract, or asked to "go 1099" by a current client |
| CTA | W-2 vs 1099 Calculator (Global #2) + Global #1 |
| Images | ① side-by-side table ② break-even meter ③ sensitivity table |

#### 본문 (그대로 붙여넣기)

# W-2 vs 1099: how much more should a contractor charge?

A **$90,000 salary** and a **$65/hour contract** sound like different leagues. Work the numbers and the contract is worth **$846 a year more** — for giving up paid vacation, a 401(k) match and half your payroll tax. The break-even rate in that comparison is **$64.30 an hour**, which is **1.49 times** the salary's hourly figure. Below that, the job pays better.

This is the comparison most people get wrong, because they multiply the salary by hours and compare two numbers that mean different things. Here is how to compare what you actually keep.

## Compare value, not rate

On the **W-2 side**, value is take-home pay **plus** what the employer spends on you: their share of health insurance, the 401(k) match, and paid time off.

On the **1099 side**, value is take-home pay **after** self-employment tax, business expenses and the health insurance you now buy yourself — earned only in the hours you can bill.

The rate where those two totals meet is your **break-even contract rate**. Ask above it and the contract wins; accept below it and you have taken a pay cut with extra paperwork.

## The worked example

Single filer, 5% state income tax, same work both ways.

- **W-2:** $90,000 salary. Employer pays $7,000 toward health insurance and matches 4% of salary ($3,600) in a 401(k).
- **1099:** $65/hour, 40 billable hours a week for 46 weeks (1,840 hours), $3,000 business expenses, $6,000 for your own health insurance.

| | W-2 | 1099 |
|---|---|---|
| Pay | $90,000 | $119,600 |
| Business expenses | — | −$3,000 |
| Payroll / self-employment tax | −$6,885 | −$16,475 |
| Federal income tax | −$10,690 | −$9,636 |
| State income tax (5%) | −$4,500 | −$5,118 |
| Health insurance you pay | — | −$6,000 |
| **Take-home cash** | **$67,926** | **$79,371** |
| Employer health + 401(k) match | +$10,600 | — |
| **Total value** | **$78,526** | **$79,371** |

$29,600 more in gross pay, $846 more in value. The gap is made of three things: **$9,590 more payroll tax**, **$6,000 of health insurance** moved to you, and a **$3,600 match** that disappeared. Federal income tax actually went *down* on the 1099 side, thanks to the half-SE and QBI deductions — just not enough.

The employer's full cost is worth knowing too: about **$107,485** a year before overhead. That is the number to put in front of a client who says a contractor is expensive.

## What moves the answer

| Change from the example | Break-even rate | × salary per hour |
|---|---|---|
| None (40 h × 46 weeks) | $64.30 | 1.49× |
| Bill 32 hours a week | $80.37 | 1.86× |
| Bill 30 hours a week | $85.73 | 1.98× |
| Bill 50 weeks a year | $59.15 | 1.37× |
| QBI deduction off | $67.62 | 1.56× |
| No health insurance on either side | $54.54 | 1.26× |

**Billable hours dominate.** Going from 40 to 30 billable hours a week adds more than $21 an hour to the break-even. If you are honest that sales, admin and learning eat 10 hours a week, the "generous" contract rate is often 2× the salary's hourly figure or nothing.

## How to use the number in a negotiation

1. **Set the floor at break-even, ask above it.** The margin is the price of unpaid gaps, admin and risk.
2. **Talk in the client's units.** They compare your invoice to the fully loaded cost of an employee — salary plus payroll tax plus benefits. In the example that is $107,485 a year.
3. **Price the revision rounds.** "Three rounds included, $X per additional round" converts scope creep into a line item instead of a favour.
4. **Put the rate in writing with the hours.** "$65/hour, 40 billable hours a week, 46 weeks" is a different offer from "$65/hour" alone.

## Three things the calculator leaves out

- **Your own retirement contributions** — both sides can lower taxable income; the calculator compares before them.
- **Other income, credits and itemized deductions** — it assumes the job is your only income and the standard deduction.
- **Security and optionality** — unemployment insurance, workers' comp, and the freedom to choose clients have value no calculator prices.

## A checklist before you sign

- [ ] Break-even rate calculated with realistic billable hours
- [ ] Health insurance quote for the plan you would actually buy
- [ ] Employer's health share and 401(k) match confirmed in writing
- [ ] State and local tax rate checked
- [ ] Contract termination and notice terms read
- [ ] Classification checked (who controls how and when you work)
- [ ] Quarterly tax dates on the calendar

## Frequently asked questions

**Is there a standard multiple for 1099 vs W-2?**
No. In this example it is 1.49× at 40 billable hours and 1.98× at 30. Hours, benefits and health insurance move it more than any rule of thumb.

**Do I pay more tax on a 1099?**
You pay more payroll tax: 15.3% self-employment tax instead of 7.65%, because you cover both halves. Federal income tax can be lower due to the half-SE, health insurance and QBI deductions.

**Can I deduct health insurance?**
Generally yes, for income tax, if you are not eligible for an employer-subsidized plan that month. It does not reduce self-employment tax.

**Can a company just decide I am a 1099?**
Not freely. Classification depends on how the work is done — control, tools, other clients, financial risk. If you think you are misclassified, the IRS has a determination process.

## Compare your two offers

→ **[W-2 vs 1099 Calculator](https://monomint-lab.github.io/Monomint.Global/apps/w2-vs-1099/)** — enter both sides, get the break-even rate and the yearly gap.
→ Then check what to set aside each quarter with the **[Freelance Rate & Quarterly Tax Calculator](https://monomint-lab.github.io/Monomint.Global/apps/freelance-tax/)**.

## Why this exists

The number that convinced me was $846. A friend had "negotiated up" from a salary to a contract and gained less than a week's groceries for a year of extra risk. He had done the arithmetic in his head, with the wrong denominator. The calculator does the tedious part — payroll tax both ways, benefits, billable hours — so the argument is about the rate, not about the math.

*Estimates use 2027 tax figures (Rev. Proc. 2026-35, SSA 2027 wage base) and are for planning, not tax or legal advice. Last updated 2026-12-13.*

#### FAQ JSON-LD

```json
{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
{"@type":"Question","name":"How much more should a 1099 contract pay than a W-2 salary?","acceptedAnswer":{"@type":"Answer","text":"There is no single multiple. In the guide's example the break-even contract rate is $64.30 an hour — 1.49 times the salary's hourly rate at 40 billable hours a week, and almost twice at 30 hours."}},
{"@type":"Question","name":"Do I pay more tax on a 1099 than on a W-2?","acceptedAnswer":{"@type":"Answer","text":"You pay more payroll tax: 15.3% self-employment tax on 92.35% of profit instead of 7.65%. Federal income tax can be lower because half the SE tax, business expenses, self-employed health insurance and the QBI deduction reduce taxable income."}},
{"@type":"Question","name":"What is the Social Security wage base for 2027?","acceptedAnswer":{"@type":"Answer","text":"$192,300. Social Security tax stops above that amount for wages and self-employment profit. Medicare has no cap, with an extra 0.9% above $200,000 single or $250,000 married filing jointly."}},
{"@type":"Question","name":"Why do billable hours change the answer so much?","acceptedAnswer":{"@type":"Answer","text":"A salary pays for about 2,080 hours including vacation and holidays; a contract pays only billed hours. Dropping from 40 to 30 billable hours a week raises the break-even rate by more than $21 an hour in the example."}}]}
```

#### 발행 체크
- [ ] PR #2 머지·배포 후 링크 200
- [ ] 영문①과 상호 링크(순환)
- [ ] 분류(classification) 문단 유지 — 법적 민감
- [ ] 금액 표가 도구 결과와 일치

---

## §3. 해외 런칭 카피

### 3-1. `MintDungeon` — itch.io 페이지 (영문)

> 업로드 전: G2. itch.io는 **HTML(zip) 업로드 + `Play in browser`** 로 올린다. 저장소 공개 여부와 무관하게 itch가 호스팅하므로, G2는 "itch 업로드 승인"만 받으면 풀린다.

**Title**
```
Mint Dungeon
```

**Short description (browse 페이지에 노출 · itch 한도 120자 안전)**
```
Link symbols in one stroke to attack, block and heal — a turn-based puzzle dungeon in one hand.
```
> 긴 버전(다른 채널용, 121자 · itch 숏디스크립션 한도를 넘을 수 있어 쓰지 않는다):
> "Link the same symbols in one stroke to attack, block and heal — a turn-based puzzle roguelite you can finish in one hand."

**Classification / metadata**
| 항목 | 값 |
|---|---|
| Project kind | HTML (playable in browser) |
| Price | Free (No payments) |
| Genre | Puzzle, Roguelike |
| Tags (앞 5개가 중요) | `puzzle` `roguelike` `turn-based` `dungeon crawler` `grid-based` `singleplayer` `2D` `top-down` `procedural generation` `daily challenge` `difficulty levels` `score attack` `short` `minimalist` `dark` `fantasy` `browser` `touch` `keyboard` `mobile` |
| Input | Mouse, Keyboard, Touch |
| Languages | English, Korean |
| Players | Singleplayer |
| Accessibility | One-hand play, adjustable difficulty, sound toggle |
| Cover | 실제 플레이 화면(6×6 민트 판 + 적 카드) 캡처. 새 이미지 생성 없이 기존 화면만 |

**Description (그대로 붙여넣기)**

```text
Six by six tiles. Five symbols. One stroke.

Mint Dungeon is a turn-based puzzle roguelite. On each turn you draw a single line through adjacent tiles, and only runs of three or more identical symbols fire: swords attack, shields block, potions heal, mana fills your skills, coins buy upgrades. The trick is that one line can fire two or three of them at once — a 1.1x bonus at two runs, 1.2x at three — so the best move is rarely the longest sword.

Enemies tell you what they are about to do. A bat hits harder on even turns. A golem raises its guard every third turn. A boss locks two tiles at 66% and 33% health. You can see the damage coming, which means every loss is a decision you can replay in your head.

WHAT'S IN IT
- 20 floors, 5 bosses, 14 enemy types, 3 difficulty levels
- One hand on a phone (drag or tap), or arrows + Enter on a keyboard
- 12 relics, a vault with 6 permanent upgrades, and a monster codex
- A daily dungeon: five floors from a date seed, three attempts a day
- Score = floors cleared x100 + HP x2 + gold x2 + 500 per boss

WHAT IT IS NOT
No accounts, no ads inside battle, no timers to wait out, no payment. Progress is saved in this browser only, so switching devices starts over. The guide is in Korean; the game itself is English and Korean.

HOW TO PLAY
Drag from a tile in any of the four directions and release to fire the line. Or tap tile by tile and tap the last tile again to commit. Skills: 1 heavy strike (6 MP), 2 barrier (6 MP), 3 cleanse (8 MP) — one per turn, free action. Esc cancels the whole line.

Built with no engine, no external images and no server: the board, the enemies and the sound are all drawn and synthesised in the browser.
```

**5 play points (itch devlog·SNS용 짧은 문장)**
1. **One line, three effects.** A three-sword run, then a three-shield run in the same stroke: you attack and block in one turn.
2. **The enemy shows its next move.** You are never surprised — only outplayed.
3. **Twenty floors, four bosses.** Floors get tougher, and bosses at 5, 10, 15 and 20 lock your board.
4. **Every clear is a build choice.** Three random upgrades, pick one, or take a free 30% heal.
5. **One hand, ten minutes.** Drag on a phone or arrows on a keyboard; a full run fits in a coffee break.

**Devlog #1 (업로드 직후 1편 — itch가 메일 다이제스트로 배포)**
```text
Devlog 1 — why a puzzle game where the board fights back

Most match games ask one question: can you find the longest line? Mint Dungeon asks a second one: is the longest line the right line?

Swords, shields, potions, mana and coins sit on the same board. A five-sword line does 26 damage at base stats. A three-sword + three-shield line does 13 damage and 9 block — often better, because the enemy's next hit is already visible.

v1.2.0 adds two things: twenty floors with four bosses (5/10/15/20), and three difficulty levels — Mild Mint, Normal and Strong Mint. If you play it, the thing I most want to know is where your first run ended — floor 4 and floor 5 tell me different things about the curve.
```

---

### 3-2. Product Hunt

#### A안 — Mint Dungeon (게임)

**Name**: Mint Dungeon
**Tagline (54/60)**:
```
A one-stroke puzzle dungeon you can finish in one hand
```
**Description (242/260)**:
```
Draw one line through a 6x6 board of swords, shields and potions. Runs of three fire: attack, block, heal. Enemies show their next move, so the puzzle is choosing which three effects fire at once. 20 floors, a daily dungeon. Free, no sign-up.
```
**Topics**: Games · Puzzle Games · Browser Games · Indie
**Gallery**: ① 6×6 board with a long trail drawn ② boss card + locked tiles ③ clear sheet with 3 upgrades ④ 8초 GIF: 드래그 → 연쇄 → 클리어
**First comment (maker)**
```text
Maker here. I wanted a puzzle game where the board is the weapon, not a slot machine — no gems falling from nowhere, no waiting for energy.

What it does: one stroke per turn, runs of three fire, enemies telegraph their next hit.
What it doesn't do yet: no cloud save (progress is per browser), no controller support, and the strategy guide is Korean-only.

It is free, runs in the browser, no account. If you try it, tell me which floor your first run died on — that is the number I tune against.
```

#### B안 — 1099 계산기 (도구·세금 시즌 대비)

**Name**: Freelance Rate & Quarterly Tax Calculator
**Tagline (59/60)**:
```
Set a take-home goal, get the rate and the tax to set aside
```
**Description (259/260)**:
```
Enter the take-home pay you want and how many hours you can bill. It returns the hourly rate you need, 2027 self-employment and federal tax, four quarterly due dates, and how much to set aside per $1,000 invoiced. Free, no sign-up, nothing leaves the browser.
```
**Topics**: Productivity · Fintech · Freelance · Web App
**First comment (maker)**
```text
Maker here. A friend quoted $65/hour against a $90,000 salary and called it a raise. After self-employment tax, health insurance and the lost 401(k) match it was $846 more — for a year of unpaid vacation.

The calculator does that comparison in 30 seconds. It is an estimate for planning, not tax advice; it leaves out credits, itemized deductions and state brackets (there is a flat state rate you set yourself).

If you freelance: what number do you actually set aside per invoice? I keep hearing 25% and 30%, and I want to know which one survives a bad quarter.
```

---

### 3-3. Reddit — r/SideProject

#### A안 — 1099 계산기 (본문 274단어 기준에 맞춤)

**Title**
```
I built a freelance rate calculator because a $65/hour contract was worth $846 more than a $90k salary
```

**Body**
```text
I'm the developer. A friend moved from a $90,000 salary to a $65/hour contract and called it a raise. On paper it was $29,600 more. After self-employment tax, $6,000 of health insurance and a lost 401(k) match, the two offers were $846 apart for the year.

So I wrote a calculator. You enter either side: a take-home goal and billable hours, or an hourly rate. It returns the rate you need, self-employment and federal tax for 2027, the four quarterly due dates, and a set-aside amount per $1,000 invoiced.

What it does not do: no credits, no itemized deductions, no state brackets (there is one flat state rate you set yourself), no health insurance in the rate calculator (the W-2 vs 1099 mode has it), and no saved accounts. It is a planning estimate, not tax advice.

It runs entirely in the browser. No sign-up, nothing uploaded, inputs stay in local storage.

Link: https://monomint-lab.github.io/Monomint.Global/apps/freelance-tax/

I'd like one thing from this sub: if you freelance, what percentage of each invoice do you move to a tax account? I have 25% and 30% in my head and I want to know which one survives a slow quarter.
```
> 게시 직후 자기 댓글에 링크를 한 번 더 두지 않는다(중복·스팸 신호). 첫 댓글은 질문에 답하는 용도로만.

#### B안 — Mint Dungeon (짧은 버전, 160단어)

**Title**
```
I built a puzzle roguelite where one stroke attacks, blocks and heals at the same time
```

**Body**
```text
I'm the developer. Most match games ask for the longest line. I wanted one where the right line is a decision, not a reflex.

On a 6x6 board of swords, shields and potions, you draw one line per turn and only runs of three fire. A three-sword run then a three-shield run in the same stroke attacks and blocks together, with a 1.1x bonus. Enemies telegraph their next hit, so you can plan against it.

What it doesn't do: no cloud save (browser only), no controller, and the strategy guide is Korean-only. Dialogue and UI are EN/KO.

It's free, plays in the browser in about 10 minutes per run, no account.

[itch link]

Where did your first run end? Floor 4 and floor 5 tell me different things about the difficulty curve.
```

---

### 3-4. Reddit — r/freelance (링크 없는 버전)

> **규칙 확인 결과(2026-12)**: r/freelance는 **자기홍보 전면 금지**(규칙 2: 앱·SaaS·내 블로그·내 저장소 전부) + **추천·단축 링크 금지**(규칙 5). 링크를 넣으면 삭제되고 영구 밴될 수 있다. 그래서 이 버전은 **링크 없이, 제품명 없이** 지식만 공유하는 글이다.

**Title**
```text
A $65/hour contract was worth $846 more than a $90k salary — the math I wish I had done first
```

**Body**
```text
Posting this because I see the salary-vs-rate question here every week, and I got it wrong myself.

A friend went from $90,000 salaried to $65/hour, 40 billable hours, 46 weeks. Gross difference: +$29,600. He called it a raise. Here is what the year actually looked like:

- Payroll tax went from $6,885 to $16,475 (he now pays both halves: 15.3% self-employment tax on 92.35% of profit)
- Health insurance went from employer-paid to $6,000 out of his pocket
- A 4% 401(k) match worth $3,600 disappeared
- Federal income tax actually dropped about $1,000 (half-SE deduction, health insurance, QBI)

Net: $78,526 of total value on the salary side, $79,371 on the contract side. $846, before counting unpaid vacation, admin time and gaps between clients.

The break-even rate was $64.30/hour — 1.49x the salary's hourly figure. At 30 billable hours instead of 40 it would have been $85.73 (1.98x).

The lesson that changed how I quote: compare what you keep plus what the employer spends, not the salary against the rate. And do the billable-hours number honestly — sales, admin and learning are not billable.

Happy to share the spreadsheet structure if useful (four columns: pay, payroll tax, income tax, benefits).
```
> r/freelance에는 "spreadsheet" 요청이 오면 **댓글에서도 링크를 주지 않는다**. 구조만 글로 설명한다.

---

### 3-5. X / 짧은 영문 (보조 채널, 2종)

```text
Your last 2026 estimated tax payment is due January 15, 2027.

On $120k invoiced with $3k expenses: SE tax $16,532, federal $10,757, state $5,437.
Take-home $84,275. Set aside $280 per $1,000 invoiced.

Calculator (free, no sign-up): [link]
```

```text
A $90,000 salary and a $65/hour contract are $846 apart for the year, not $29,600.

Break-even: $64.30/hour = 1.49x the salary's hourly rate.
At 30 billable hours a week: 1.98x.

The multiple nobody quotes you: [link]
```

---

## §4. 한국 스레드·인스타 카피 6종

요청 5종(03·04·07·08 게임 + 누수진단기 + 계약서 OCR)을 **6편**으로 나눴다. 게임 4종은 각각 다른 훅으로 쓴다.
**공통 규칙**: ① 첫 줄에 숫자·상황 ② 인사·근황 금지 ③ 5~7줄 ④ 링크는 맨 끝 1회 ⑤ 해시태그 0~2개 ⑥ **이미지 필수**(결과 화면 캡처) ⑦ 마지막에 한 줄 질문(댓글용).

### A. 5초 감각 챌린지 (03) — "2초 뒤 숫자가 사라집니다"

> 스레드
```
5.000초에 멈추면 됩니다. 2초 뒤에 숫자가 사라지는 것만 빼면요.

시작하면 3-2-1 카운트다운 뒤 타이머가 돌고, 2.0초에 숫자가 흐려지면서 사라집니다. 그다음부터는 감각만. 한 판 5초라 점심에 10판 해도 1분입니다.

기록은 한 줄로 복사됩니다.

https://monomint-lab.github.io/Monomint.Web-Arcade/apps/03-five-sec/

여러분은 몇 초 나오나요? 저는 0.2초대에서 못 내려옵니다.
```
> 인스타 캡션: 같은 문장 + `#타이밍게임 #무료게임 #점심시간` / 카드 1장: "5.000 / ?.?" 화면 캡처 + 큰 숫자 `5초`

### B. 1초 결정기 (04) — "12분 vs 3초"

> 스레드
```
점심 메뉴 정하는 데 12분 썼다면, 이건 3초입니다.

룰렛·동전·주사위·제비뽑기 중에 고르면 됩니다. 동전은 앞면·뒷면에 넣을 메뉴를 직접 새길 수 있고, 주사위는 3D 큐브가 실제로 구릅니다. 제비뽑기는 이름을 1~10개까지 넣고 뽑습니다.

결과는 한 줄로 복사해서 단톡방에 붙이면 끝.

https://monomint-lab.github.io/Monomint.Web-Arcade/apps/04-quick-decision/

오늘 점심, 뭘로 정하셨나요?
```
> 인스타: 카드 2장(동전 회전 중 / 결과 카드) + `#점심메뉴 #결정장애 #무료도구`

### C. 순서 기억 (07) — "3×3은 쉽습니다"

> 스레드
```
3×3 순서 외우기는 쉽습니다. 문제는 10단계부터입니다.

1~4단계는 3×3(9칸), 5~9단계는 4×4(16칸), 10단계부터는 5×5(25칸)로 판이 넓어집니다. 단계마다 한 칸씩 길어지고, 한 단계에 두 번 틀리면 끝. 한 판 40초입니다.

숫자로 세지 말고 모양으로 묶으세요. 그게 5×5에서 살아남는 방법입니다.

https://monomint-lab.github.io/Monomint.Web-Arcade/apps/07-sequence-memory/

몇 단계까지 가셨나요?
```
> 인스타: 5×5 판 캡처 1장 + `#기억력게임 #두뇌게임 #무료게임`

### D. 닷지 러시 (08) — "20초마다 차선이 늘어납니다"

> 스레드
```
20초마다 차선이 하나씩 늘어납니다. 3 → 4 → 5.

3차선에서 시작해 20초마다 판이 넓어지고, 스테이지가 바뀔 때마다 장벽이 빨라지고 간격이 좁아집니다. 버틴 시간이 점수가 되고, 구슬을 모으면 장벽 하나를 부수는 실드를 얻습니다. 죽으면 바로 다시.

20초를 버티면 200점 안팎입니다.

https://monomint-lab.github.io/Monomint.Web-Arcade/apps/08-dodge-rush/

5차선까지 가 보신 분 있나요?
```
> 인스타: 5차선 플레이 캡처 + `#한손게임 #캐주얼게임 #무료게임`

### E. 고정비·구독 누수 진단기 — "월 5만 원 = 10년 865만 원"

> 스레드
```
월 5만 원이 새고 있으면 10년에 600만 원, 연 7%로 굴렸다면 865만 원입니다.

안 쓰는 구독 하나가 이 정도입니다. 그런데 금액을 모르면 손을 못 댑니다. 그래서 첫 화면에서 금액은 묻지도 않습니다.

월 고정비 구간·구독 개수·안 쓰는 구독·통신비 점검 시기·배달 빈도, 버튼 5개만 누르면 30초에 누수 등급(S~D)과 1순위 절감 액션이 나옵니다. 해지 링크와 결제일 캘린더까지 한 화면입니다.

https://monomint-lab.github.io/Monomint.Tools/

지금 안 쓰는데 결제 중인 구독, 몇 개 있으세요?
```
> 인스타: 카드 3장(퀵 진단 화면 / 등급 카드 / 10년 복리 차트) + `#구독정리 #고정비절감 #가계부`

### F. 계약서 독소조항 체크기(사진 OCR) — "계약서 사진 한 장"

> 스레드
```
계약서에 '위약금' 세 글자가 보이면 일단 멈추세요.

알바 근로계약에서 근로계약 불이행 위약금을 미리 정하는 조항은 효력이 없습니다(근로기준법 제20조). 프리랜서 계약은 다릅니다 — 위약금 자체는 가능하지만, 실제 손해보다 과하면 법원이 감액합니다.

종이 계약서뿐이면 사진을 찍어 올리세요. 브라우저 안에서 한글 OCR로 읽어 100점 만점 안전 점수와 위험 조항, 바꿔 쓸 문구까지 보여 줍니다. 사진은 서버로 안 갑니다.

https://monomint-lab.github.io/Monomint.ReviewReply/

계약서에서 가장 걸리는 조항은 뭐였나요?
```
> 인스타: 결과 게이지 캡처 + `#계약서검토 #프리랜서 #알바`

---

## §5. 발행 순서·시간·측정

### 5-1. 주간 순서 (12/14~12/20)

| 날 | 무엇 | 담당 | 전제 |
|---|---|---|---|
| 12/14(월) | G1 신청(Global 공개+Pages) · G2 승인 요청(itch 업로드) | 대표님/꼬망 | — |
| 12/14 | 한글① 연봉 실수령 발행(네이버 or 티스토리) + 스레드 A | 쪼꼬 | 없음 |
| 12/15 | 한글③ 누수 진단 발행 + 스레드 E | 쪼꼬 | 없음 |
| 12/16 | 한글② 계약서 발행 + 스레드 F | 쪼꼬 | 없음 |
| 12/17 | itch 페이지 업로드 + devlog #1 + r/SideProject B | 쪼꼬 | G2 |
| 12/18 | 영문① 발행 + X 1편 | 쪼꼬/올라마 | G1 |
| 12/19 | 영문② 발행 + r/SideProject A + r/freelance | 쪼꼬 | G1 + PR#2 |
| 12/20 | Product Hunt 예약(화요일 00:01 PST 권장) + 스레드 C·D | 꼬망 검수 | G1·G2 |

- **PH 런치 요일**: 화·수는 상위 제품이 1,000+ upvote까지 가고, **월·주말은 400~500** 수준이라 12위 안에 들 확률이 높다(§1-3 근거). 첫 런치라면 **월요일** 권장.
- **스레드 시간**: 평일 12:00~13:00, 19:00~21:00. 같은 글을 3일 뒤 다른 첫 줄로 다시 올리지 않는다(같은 계정 도배 신호).
- **블로그 시간**: 네이버는 오전 7~9시·점심 12~13시가 무난.

### 5-2. UTM 규칙 (GA4 `G-SLP33NQ8TS`에서 구분되게)

| 채널 | 링크 뒤에 붙일 것 |
|---|---|
| 스레드 | `?utm_source=threads&utm_medium=social&utm_campaign=launch-202612` |
| 인스타(프로필 링크) | `?utm_source=instagram&utm_medium=social&utm_campaign=launch-202612` |
| Product Hunt | `?utm_source=producthunt&utm_medium=launch&utm_campaign=launch-202612` |
| Reddit | `?utm_source=reddit&utm_medium=social&utm_campaign=launch-202612` |
| itch | `?utm_source=itch&utm_medium=store&utm_campaign=launch-202612` |

> `ref=`가 아니라 `utm_`을 쓴다(GA4 기본 보고서에 바로 잡힘). r/freelance는 링크 자체를 넣지 않으므로 UTM 없음.

### 5-3. 무엇을 보고 고칠 것인가

| 단계 | 지표 | 목표(첫 2주) |
|---|---|---|
| 블로그 | 노출→클릭률, 평균 체류 | CTR 3% 이상, 체류 60초 이상 |
| 블로그→도구 | 도구 링크 클릭 수 | 글당 20클릭 |
| 도구 | `view_tool`→`calc_rate`/`clause_check` 등 완료 이벤트 | 30% 이상 |
| 스레드 | 링크 클릭, 답글 수 | 답글 5개 이상 |
| Reddit | upvote, 댓글 품질 | 댓글 10개(피드백성) |
| itch | 페이지뷰→플레이 | 30% 이상 |

- **7일·14일 뒤 제목과 첫 줄만 고친다.** 본문 수치는 그대로 두고 "최종 수정" 날짜만 바꾼다(네이버 가이드: 바뀐 정보는 수정, 키워드 반복은 금지).
- 도구 이벤트 이름은 각 저장소 README에 적힌 GA4 이벤트를 그대로 쓴다(임의 이름을 만들면 측정이 갈라진다).

---

## §6. 남은 결정 · 주의

| # | 결정할 것 | 왜 저에게 없는가 |
|---|---|---|
| 1 | `Monomint.Global` 공개 전환 + Pages(G1) | 저장소 가시성 변경은 되돌리기 어려운 일 — 대표님 결정 |
| 2 | `MintDungeon` itch 업로드(G2) | 외부 계정 업로드·공개 — 대표님 결정 (CLAUDE.md에도 명시) |
| 3 | `/blog/` 신설 여부(G3) | 새 페이지·새 저장소 = 구조 결정. 안 만들면 네이버/티스토리 선발행으로 대체 |
| 4 | r/freelance 게시 여부 | 계정 노출·밴 위험. 링크 없는 버전만 준비했고, 게시는 판단 후 |
| 5 | PH 헌터/계정 | PH 계정 상태를 제가 확인할 수 없음 |
| 6 | 카피의 "만든 사람" 서술 | 1인 스튜디오(MonoMint/Carpe.diem) 1인칭으로 썼다. 실명·프로필 노출 수준은 대표님 결정 |

**주의 3가지**
1. **"광고 없음"을 쓰지 않는다** — 애드센스 심사 중이다. 대신 "가입 없음·설치 없음·입력값은 기기 안"만 쓴다.
2. **금액·요율은 발행일 기준으로 재확인** — 2027년 국민연금·장기요양은 확정, **고용보험 1.0%는 정부안**이다. 영문은 2027년 IRS·SSA 수치다.
3. **링크는 발행 직전에 200을 확인** — G1·G2가 풀리기 전에 영문 글·PH·Reddit을 올리면 404로 끝난다(§0 링크 상태표).

---

*이 문서는 2026-12-13 작성. 수치·링크 상태는 작성 시점 기준이며, 발행 전 §0 표를 다시 확인한다.*
