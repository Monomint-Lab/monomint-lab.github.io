# 📰 자체 `/blog/` 정적 SEO 아키텍처 & 발행 스펙

- 작성: 2026-12-13 · 꼬망(피클) · **v1.0 / 구현 착수용**
- 대상: `Monomint-Lab/monomint-lab.github.io` (루트 허브 저장소)
- 읽는 사람: 🍫 쪼꼬(메타 뮤즈, 콘텐츠·발행) · 🐹 햄찌(Claude Code, 구현·QA) · 꼬망(검수) · Carpe.diem(결정)
- 근거 문서: `docs/promo/2026-12-13-launch-promo-pack.md`(글 5편 원고) · `CLAUDE.md`(저장소 규칙) · `Monomint.Web-Arcade/DESIGN.md`(디자인 토큰)
- 이 문서의 지위: **표시 없는 서술은 이 문서가 정한 사양**이다. 확인이 필요한 것은 "확인 필요"로 표시했다.
- **참조 구현은 실제로 검증했다**: `docs/specs/blog-ref/`의 파일로 글 3편짜리 블로그를 조립해 `build_blog.py --check`·`qa_blog.py`(P0·P1 0건)·Playwright(390/320/1280)까지 통과했고, 일부러 깨뜨린 5가지가 모두 P0로 잡히는 것도 확인했다(부록 C).

---

## 0. 30초 요약

지금 `https://monomint-lab.github.io/blog/`는 **404**다. 그래서 런칭 프로모 팩의 한글 3편은 갈 곳이 없고, 영문 2편은 `Monomint.Global`(G1)이 비공개라 더더욱 못 나간다. 이 스펙은 **루트 저장소 안에 `/blog/`를 정적 HTML로 세우고, 글 5편을 그대로 꽂는 절차**를 정한다. 빌드 도구는 없다 — 파이썬 표준 라이브러리 생성기 하나(`tools/build_blog.py`)가 **목록 카드와 sitemap 블록만** 다시 그린다.

| 항목 | 결정 |
|---|---|
| 위치 | 이 저장소의 `blog/` 폴더 → `https://monomint-lab.github.io/blog/` (새 저장소 없음) |
| URL | 목록 `/blog/` · 글 `/blog/{slug}/` (디렉터리형, 항상 슬래시 포함) |
| 빌드 | **0개**. `tools/build_blog.py`(stdlib)가 `blog/posts.json`에서 목록 HTML·sitemap 블록을 생성. 사이트는 정적 파일 그대로 |
| 이미지 | **0개**. 목록 썸네일은 인라인 SVG 4종(카테고리), `og:image`는 기존 `icon-512.png` 재사용. 본문은 표·목록 중심, 스크린샷은 선택 |
| 언어 | 글은 단일 언어(`ko`/`en`), 목록은 KO/EN 토글 + 언어 필터 |
| 카테고리 | `finance`(재테크) · `contract`(계약) · `life`(생활) · `global`(글로벌) |
| 도구 CTA | 모든 글에 **상단·하단 CTA 카드 2개**, 각각 `posts.json`이 지정한 도구로 직행 |
| 스키마 | `BlogPosting` + `BreadcrumbList` + `FAQPage` (FAQ는 화면에 보이는 질문과 **문자열 동일**) |
| 검증 | `python3 tools/build_blog.py --check` + `python3 tools/qa_blog.py` (+ 배포 후 `--live`) |
| 지금 할 일 | **Phase 1(골격) + Phase 2(한글 3편)를 한 PR로** → 배포. 영문 2편은 G1·PR#2 뒤 Phase 3 |

**한 줄:** `docs/specs/blog-ref/`의 파일 6개를 `blog/`·`tools/`에 복사하고, 프로모 팩 원고 3편을 `post-template.html`에 붙여 `posts.json`에 3줄 넣은 뒤 `build_blog.py` → `qa_blog.py`를 돌리면 오늘 배포할 수 있다.

---

## 1. 루트 허브 점검 결과 (2026-12-13 01:4x 실측)

`projects/monomint-root`에서 `git fetch` 후 확인한 값이다. 원격 `main` = 로컬 HEAD = `4bac992` (working tree clean).

| 점검 항목 | 실측값 | 판정 |
|---|---|---|
| `tools/qa_root.py` (로컬) | 11/11 카드, HTTP 29건 전부 200, 콘솔 오류 0, 390/320/1280 가로 스크롤 없음, KO/EN 전환·저장 정상 — **RESULT: PASS** | ✅ |
| `tools/build_muse_bridge.py --check` | `OK: muse-bridge.html matches the generator` | ✅ |
| `sitemap.xml` | URL 2개(`/`, `/pickle-invite.html`), lastmod 2026-12-12·2026-12-11 (각 페이지 최종 커밋과 일치) | ✅ / 블로그 항목 없음(오늘은 정상) |
| `robots.txt` | `User-agent: *` / `Allow: /` / `Disallow: /muse-bridge.html.tpl` + **Sitemap 6줄**(루트 + 5개 사이트) | ✅ |
| 동생 저장소 sitemap 5개 | `.../Monomint.{Services,Web-Arcade,Tools,ReviewReply,ClipBrief}/sitemap.xml` 모두 **200** | ✅ |
| `index.html` 메타 | title 31자, description **222자**, canonical `https://monomint-lab.github.io/`, og/twitter 8종, og:image = `Monomint.Web-Arcade/assets/icon-512.png` | ⚠️ description 김 |
| `index.html` JSON-LD | `@graph`: `WebSite` + `Organization`(monomint.lab@gmail.com, 로고 favicon.svg) + `ItemList`(도구 11개, position 1~11) — 파싱 정상 | ✅ |
| GA4 / AdSense | `G-SLP33NQ8TS` 로더+config, `ca-pub-4329093663684341` 메타+로더, `ads.txt`, Google 소유확인 파일 | ✅ |
| `/blog/` | **404** (라이브 curl) | ❌ G3 — 이 스펙이 해결 |
| `hreflang` | 0개 | ✅ (아래 F5) |
| 블로그 참조 | `index.html` 안 `/blog` 문자열 **0건** | — 진입점 없음(F4) |

### 발견과 처리

| # | 발견 | 처리 |
|---|---|---|
| **F1** | 루트 description이 222자 — 구글 SERP는 약 155~160자에서 잘린다 | **이번에 고치지 않는다**(허브 카피는 다른 작업과 겹침). 별도 1줄 커밋 권장: 도구 열거를 3~4개 + "총 11종"으로 줄여 160자 이하 |
| **F2** | `sitemap.xml`에 블로그 항목 없음 | `build_blog.py`가 넣는다(§9). 지금 넣지 않는다 — 404를 사이트맵에 넣으면 색인 손해 |
| **F3** | `robots.txt`에 블로그용 `Sitemap:` 줄이 필요할까 | **불필요.** `/blog/`는 이 저장소의 페이지라서 루트 `sitemap.xml`이 이미 선언되어 있다. 7번째 줄을 추가하면 같은 사이트맵을 두 번 선언하게 된다 |
| **F4** | 허브 어디에도 블로그 진입점이 없다 | `blog/index.html`과 **같은 커밋**에서 허브 nav에 `블로그`(`data-en="Blog"`) 링크를 넣는다. 미리 넣으면 죽은 링크다 |
| **F5** | `?lang=en`에 `hreflang` 없음 | **문제 아님.** 같은 URL의 파라미터版이고 canonical이 `/`로 통일되어 중복 색인 위험이 낮다. 블로그 글은 언어별로 URL이 다르므로, 나중에 같은 글의 번역 쌍이 생기면 그때 `hreflang`을 쌍으로 넣는다(§8-4) |
| **F6** | `ItemList`에 `numberOfItems` 없음 | 선택 사항. 이번 범위 밖 |

---

## 2. 결정과 근거

| # | 결정 | 근거 |
|---|---|---|
| **D1** | 블로그는 **루트 저장소의 `blog/`**에 둔다 (새 저장소·서브도메인 없음) | 도메인 권위를 도구 사이트와 공유하고, 내부 링크가 `/Monomint.*`·`/blog/`로 통일된다. 쪼꼬가 PR 하나로 발행할 수 있고 robots·sitemap 관리 지점이 하나다 |
| **D2** | URL은 `/blog/{slug}/` **디렉터리형** (`.html` 아님) | 기존 사이트의 폴더 관례와 같고, 확장자 없는 URL은 나중에 구조를 바꿔도 주소가 유지된다. GitHub Pages가 `/blog/x` → `/blog/x/`로 301 처리하므로 **내부 링크는 항상 슬래시 포함** |
| **D3** | **빌드 도구 0개**. 생성기는 `tools/build_blog.py` 하나, 표준 라이브러리만 | npm·11ty·Jekyll은 저장소 규칙(정적 HTML/CSS/JS + Python 검증) 위반이고, 의존성 없는 생성기 하나면 목록·sitemap 동기화 문제가 사라진다. `build_muse_bridge.py`와 같은 패턴이다 |
| **D4** | 이미지 파일 0개. 썸네일은 **인라인 SVG 4종**, `og:image`는 기존 `icon-512.png` | "새 이미지 생성 금지" 규칙. og:image는 허브·도구 페이지가 이미 같은 파일을 쓰고 있어 브랜드 일관성도 맞다 |
| **D5** | 글은 **단일 언어**. 목록만 KO/EN 토글 + 언어 필터 | 글 5편은 한글 3·영문 2로 서로 번역 쌍이 아니다. 억지 번역 5편을 만드는 것보다 원문 품질이 낫다. 언어 토글은 목록 UI에만 필요하다 |
| **D6** | 필터 상태를 **URL에 남기지 않는다**(`?c=`·`?l=` 없음) | 필터 URL이 색인되면 같은 목록이 여러 주소로 중복된다. 상태는 `localStorage`에만 저장한다(`monomint.blog.filter`). JS가 없으면 전체 글이 그대로 보인다 |
| **D7** | 모든 글에 **도구 CTA 카드 2개**(상단은 첫 문단 뒤, 하단은 글 끝) | 네이버 스팸 기준의 "본문에 링크 흩뿌리기"와 충돌하지 않게 **문장 속 링크가 아니라 카드**로 만든다. 상단 카드는 읽던 사람이 이미 결론을 본 직후, 하단 카드는 글을 끝낸 직후가 클릭이 가장 높은 두 지점이다 |
| **D8** | 스키마는 `BlogPosting` + `BreadcrumbList` + `FAQPage` 3종, FAQ는 **화면에 보이는 텍스트** | FAQ 리치 결과는 보이는 Q&A만 인정된다. `<details>` 접기는 색인·리치 결과에서 불리하므로 본문에 그대로 노출한다 |
| **D9** | sitemap 항목은 **`posts.json`에서만** 생성하고 손으로 넣지 않는다 | 글이 지워졌는데 sitemap에 남으면 404를 광고하는 셈이다. `posts.json`에서 빼면 sitemap에서도 자동으로 사라진다 |
| **D10** | 검증은 `build_blog.py --check` + `qa_blog.py`, 배포 후 `qa_blog.py --live` | `qa_root.py`와 같은 exit code 규약(0 통과 / 1 P0 / 2 관측 실패)과 출력 형식을 맞춘다 |
| **D11** | 발행 순서: **한글 3편 동시(한 PR) → 영문 2편은 G1 후** | 한글 3편은 서로를 링크하는 구조라 한 편만 먼저 올리면 내부 링크가 하루 동안 404다. 영문편은 `Monomint.Global`이 공개되기 전에는 CTA가 404다 |
| **D12** | slug·URL은 발행 후 **불변** | GitHub Pages는 서버 리다이렉트를 못 한다. 주소를 바꾸려면 이전 폴더에 리다이렉트 HTML을 남겨야 하므로, 처음에 확정한다 |

---

## 3. 파일 구조

```
monomint-lab.github.io/
├── blog/
│   ├── index.html                  목록 (필터·KO/EN) — 템플릿에서 복사
│   ├── posts.json                  글 대장(唯一 소스) — build_blog.py의 입력
│   ├── blog.js                     목록 필터·언어 토글·CTA 이벤트 (약 4KB)
│   ├── assets/
│   │   └── blog.css                글·목록 스타일 (약 10KB, 외부 요청 0)
│   ├── 2027-salary-take-home/
│   │   └── index.html              글 ① (한글·재테크)
│   ├── contract-red-flags/
│   │   └── index.html              글 ② (한글·계약)
│   ├── subscription-leak-30s/
│   │   └── index.html              글 ③ (한글·생활)
│   ├── 1099-quarterly-tax-hourly-rate/
│   │   └── index.html              글 ④ (영문·글로벌) — G1 후
│   └── w2-vs-1099-2026/
│       └── index.html              글 ⑤ (영문·글로벌) — G1 + PR#2 후
├── tools/
│   ├── build_blog.py               목록·sitemap 생성기 (--check)
│   └── qa_blog.py                  블로그 검증 (--live, --json)
└── sitemap.xml                     BLOG:START~END 블록만 생성기가 소유
```

- `blog/index.html`·`blog/{slug}/index.html`·`blog/posts.json`·`blog/blog.js`·`blog/assets/blog.css` **5종 외에 새 파일을 만들지 않는다.** (RSS·태그 페이지·검색 페이지 없음 — 지금 필요한 건 색인되는 글 URL뿐이다.)

---

## 4. 글 페이지 규격

기준 파일: `docs/specs/blog-ref/post-template.html` (한글① 완성 예시, 이 파일 자체가 `qa_blog.py`를 통과한다).

### 4-1. head — 빠지면 P0

| 요소 | 값 |
|---|---|
| `<html lang>` | 글 언어와 같게 (`ko` / `en`) |
| `meta robots` | `index,follow,max-image-preview:large` |
| `<title>` | **한글 40자 이내 / 영문 65자 이내**, 앞쪽에 대표 키워드. 30자 안팎이 가장 안전 |
| `meta description` | **권장 80~120자(한글) / 120~160자(영문)**, 검사 범위 55~170자. 결론+숫자+대상. "광고 없음" 금지 |
| `link canonical` | `https://monomint-lab.github.io/blog/{slug}/` (자기 자신, 슬래시 포함) |
| og / twitter | `og:type=article`, `og:locale`(ko_KR/en_US), `article:published_time`·`article:modified_time`·`article:section`, `og:image`=기존 `icon-512.png` |
| GA4 | `googletagmanager.com/gtag/js?id=G-SLP33NQ8TS` + `gtag('config','G-SLP33NQ8TS')` |
| AdSense | `meta name="google-adsense-account" content="ca-pub-4329093663684341"` + `adsbygoogle.js?client=…` |
| 스타일 | `/blog/assets/blog.css?v=1` **하나만**. 외부 폰트·CDN 금지 |
| 스크립트 | `blog.js`(defer) 외에는 GA4·AdSense만 |
| JSON-LD | `BlogPosting` + `BreadcrumbList` + `FAQPage` (§8) |

### 4-2. 본문 순서 (그대로)

```
top bar(브랜드 · 글 목록 · 도구) → crumbs: MonoMint / 블로그 / 카테고리
→ post-head: 카테고리 태그 + 날짜 + 읽는 시간 / H1 / lede(결론 한 문장) / byline
→ post-body
   ① 첫 단락: 결론·숫자·날짜로 시작 (인사·근로 금지)
   ② 상단 CTA 카드 (data-pos="top")
   ③ H2 3~5개, 각 H2 아래 표 또는 목록 1개 이상
   ④ h2 "자주 묻는 질문" + .faq (h3 질문 + p 답 — 보이는 텍스트)
   ⑤ 하단 CTA 카드 (data-pos="bottom") + 보조 링크 1~2개
   ⑥ .note 면책 + "최종 수정: YYYY-MM-DD"
→ related(이어서 읽기, 이미 발행된 글 1개)
→ footer
```

- 표는 `<div class="tbl-scroll"><table>…</table></div>`로 감싼다(320px에서 가로 스크롤이 표 안에만 생긴다).
- 체크리스트는 `<ul class="check"><li>…</li></ul>`.
- H2는 민트 세로 막대가 붙는다(`.post-body h2`) — 별도 클래스 불필요.

### 4-3. 금지 (P0)

1. **중첩 `<a>`** — 하단 CTA 카드는 `<div class="cta cta-bottom">` 안에 링크 1개(`.cta-hit`)와 보조 링크(`.cta-sub`)를 **형제**로 둔다. `<a>` 안에 `<a>`를 넣으면 브라우저가 카드를 쪼갠다.
2. **`<details>` FAQ** — 리치 결과에서 보이지 않는 텍스트로 취급될 수 있다.
3. **외부 이미지·폰트·스타일시트** — 새 래스터 이미지 금지 규칙.
4. **"광고 없음 / ad-free / no ads"** — 애드센스 심사 중이다. "가입 없음·설치 없음·입력값은 기기 안"만 쓴다.
5. **최상급·과장** — `revolutionary`, `세계 최고`, `완벽한 해결`, `업계 1위`.
6. **FAQ 스키마와 화면 질문의 불일치** (§8-3).
7. **`/blog/` 안의 죽은 링크** — 아직 발행하지 않은 글을 링크하지 않는다.

---

## 5. `blog/posts.json` — 글 대장

형식 예시: `docs/specs/blog-ref/posts.example.json`. **글이 실제로 존재하는 항목만 넣는다.** 넣는 순간 목록·sitemap이 그 글을 가리키고, `qa_blog.py`가 페이지 존재를 요구한다.

| 필드 | 형식 | 규칙 |
|---|---|---|
| `slug` | 문자열 | `^[a-z0-9]+(-[a-z0-9]+)*$`, 발행 후 불변, 전 글에서 유일 |
| `lang` | `ko` \| `en` | 글 언어. `<html lang>`·`inLanguage`와 같아야 한다 |
| `category` | `finance` \| `contract` \| `life` \| `global` | 재테크·계약·생활·글로벌 |
| `title` | 문자열 | `<title>`·`BlogPosting.headline`과 **완전히 같게** |
| `description` | 문자열 | `meta description`과 같게(다르면 P1 경고) |
| `datePublished` | `YYYY-MM-DD` | 처음 발행일 |
| `dateModified` | `YYYY-MM-DD` | 마지막 수정일. sitemap `lastmod`가 이 값이다 |
| `readMin` | 정수 1~60 | 읽는 시간(분). 본문 글자수 ÷ 500 올림 정도 |
| `tool.key` | 문자열 | 도구 식별자(`02-salary-2027`, `leakfinder`, `ReviewReply`, `freelance-tax`, `w2-vs-1099`) — CTA의 `data-tool`과 같게 |
| `tool.name` | 문자열 | CTA 카드 제목 |
| `tool.url` | 절대 URL | `https://monomint-lab.github.io/...` — CTA `href`와 같게 |
| `related` | slug 배열 | 이미 발행된 글만. 각 글에서 실제로 링크해야 한다(자동 검사) |

```json
{
  "posts": [
    {
      "slug": "2027-salary-take-home",
      "lang": "ko",
      "category": "finance",
      "title": "2027 연봉 실수령액, 4대보험 오르면 얼마 빠지나",
      "description": "2027년 국민연금 5.0%·장기요양 13.90% 인상으로 …",
      "datePublished": "2026-12-13",
      "dateModified": "2026-12-13",
      "readMin": 9,
      "tool": { "key": "02-salary-2027", "name": "2026 vs 2027 월급 실수령 비교기",
                "url": "https://monomint-lab.github.io/Monomint.Services/apps/02-salary-2027/" },
      "related": ["subscription-leak-30s"]
    }
  ]
}
```

> 골격만 먼저 세울 때는 `{"posts": []}`로 두면 된다. 생성기는 빈 블록을 쓰고 `qa_blog.py`는 P1("아직 글이 없다")만 남긴다. **빈 목록 상태로 배포하지 않는다.**

---

## 6. 목록 페이지 `/blog/`

기준 파일: `docs/specs/blog-ref/index-template.html`.

| 요소 | 규격 |
|---|---|
| H1 | `MonoMint 블로그` (영문 `MonoMint blog`). 목록 페이지의 유일한 H1 |
| 리드 | 한 문장 — "숫자는 도구가 계산한 값, 언제까지 확실한지 함께 적는다" |
| 카테고리 칩 | 전체·재테크·계약·생활·글로벌 (`data-filter="cat"`) |
| 언어 칩 | 전체·한국어·English (`data-filter="lang"`) |
| KO/EN 토글 | 헤더의 `data-setlang="ko|en"`, 44px. `monomint.blog.lang`에 저장 |
| 카드 | 썸네일(SVG) · 카테고리/언어 배지 · 날짜 · 읽는 시간 · 제목 · 설명 1~2줄 |
| 개수 | `#post-count` — "3편" / "3 posts" |
| 빈 상태 | `#post-empty` — "이 조건에 맞는 글이 아직 없습니다" |
| 카드 묶음 | `#post-list` 안 `<!-- BLOG:LIST:START … -->` ~ `<!-- BLOG:LIST:END -->` — **생성기가 소유** |
| 필터 동작 | 칩 클릭 → `hidden` 토글 + `localStorage('monomint.blog.filter')`. URL 불변(§D6) |
| JS 없이 | 전체 카드가 HTML에 있으므로 그대로 보인다 (필터만 동작 안 함) |

- **언어 필터와 페이지 언어는 별개다.** 페이지 언어(ko/en)는 UI 문구를 바꾸고, 언어 필터는 글을 거른다. 영문 글은 한국어 목록에서도 보인다(영어 제목 그대로).
- 12편을 넘으면 "더 보기"를 넣는다(그 전에는 넣지 않는다 — 지금은 불필요한 코드).

---

## 7. 도구 CTA 카드

### 7-1. 마크업 계약

| 요소 | 값 |
|---|---|
| 상단 카드 | `<a class="cta cta-top" … data-cta="tool" data-tool="{key}" data-slug="{slug}" data-pos="top">` — 첫 문단 바로 뒤 |
| 하단 카드 | `<div class="cta cta-bottom">` 안에 `<a class="cta-hit" … data-pos="bottom">` + `<span class="cta-sub">` 보조 링크 |
| `href` | `posts.json`의 `tool.url`과 **완전히 같게** |
| 문구 | 상단: `cta-k`(한 줄 상황) + `cta-t`(도구 이름) + `cta-d`(한 줄 이득) + `cta-go`(버튼) / 하단: 같은 구조 + 보조 링크 1~2개(가이드·관련 글) |
| GA4 이벤트 | 클릭 시 `blog_cta_click` `{tool, slug, pos}` (`blog.js`가 자동 전송) |

### 7-2. 5편 매핑 (프로모 팩 §2 기준)

| # | 글 | slug | 카테고리 | 언어 | 도구(key) | 도구 URL | related |
|---|---|---|---|---|---|---|---|
| ① | 2027 연봉 실수령액 | `2027-salary-take-home` | finance | ko | `02-salary-2027` | `…/Monomint.Services/apps/02-salary-2027/` | ③ |
| ② | 계약서 독소조항 5가지 | `contract-red-flags` | contract | ko | `ReviewReply` | `…/Monomint.ReviewReply/` | ① |
| ③ | 구독료·고정비 누수 30초 | `subscription-leak-30s` | life | ko | `leakfinder` | `…/Monomint.Tools/` | ① |
| ④ | 1099 quarterly tax | `1099-quarterly-tax-hourly-rate` | global | en | `freelance-tax` | `…/Monomint.Global/apps/freelance-tax/` **(G1)** | ⑤ |
| ⑤ | W-2 vs 1099 | `w2-vs-1099-2026` | global | en | `w2-vs-1099` | `…/Monomint.Global/apps/w2-vs-1099/` **(G1+PR#2)** | ④ |

- ②의 하단 보조 링크는 ①(연봉)로, ③의 보조 링크는 ①로 — 프로모 팩의 내부 링크 맵 그대로.
- 영문편 ④·⑤는 서로를 순환 링크한다.
- 보조 링크에 **아직 발행하지 않은 글**을 넣지 않는다(Phase 2에서 ①②③을 함께 올리는 이유).

---

## 8. 구조화 데이터

### 8-1. `BlogPosting`

| 필드 | 값 |
|---|---|
| `@id` | `{글 URL}#article` |
| `headline` | `posts.json.title`과 **완전히 같게** |
| `description` | `meta description`과 같게 |
| `inLanguage` | `ko-KR` / `en` |
| `datePublished`·`dateModified` | `posts.json` 값 |
| `articleSection` | 카테고리 한글 라벨(`재테크`·`계약`·`생활`·`글로벌`) |
| `keywords` | 대표·보조 키워드 쉼표 구분 (프로모 팩 §2 각 글의 키워드) |
| `image` | `https://monomint-lab.github.io/Monomint.Web-Arcade/assets/icon-512.png` |
| `author`·`publisher` | `Organization` MonoMint, publisher는 `@id: https://monomint-lab.github.io/#studio` (허브와 같은 엔티티) |
| `mainEntityOfPage` | `{글 URL}` |

### 8-2. `BreadcrumbList`

정확히 3개: `MonoMint`(홈) → `블로그`(`/blog/`) → 글 제목(글 URL). **카테고리는 URL이 없으므로 넣지 않는다**(존재하지 않는 주소를 크롤러에 주면 안 된다).

### 8-3. `FAQPage` — 여기서 실제로 사고가 난다

> **프로모 팩 원고 3편은 본문 FAQ와 FAQ JSON-LD의 질문 문구가 서로 다르다.** 그대로 붙이면 화면에 없는 질문이 스키마에 들어가고, 구글은 그 FAQ를 무시하거나 수동 조치 대상으로 본다.

| 글 | 원고 본문 FAQ | 원고 JSON-LD | 조치 |
|---|---|---|---|
| ① 연봉 | "계산기 결과를 그대로 믿어도 되나요?" / "2027년 실수령액은 왜 줄어드나요?" / "건강보험료는 왜 그대로인가요?" / "고용보험 1.0%는 확정인가요?" | "2027년 실수령액은 왜 줄어드나요?" / "2027년 고용보험 1.0%는 확정인가요?" / "건강보험료는 2027년에 오르지 않나요?" / "부양가족 공제는 어떻게 달라지나요?" | **JSON-LD 4문항을 기준**으로 화면 질문·답을 맞춘다. "계산기 결과를 믿어도 되나요?"는 5번째 문항으로 **양쪽에 함께** 추가 |
| ② 계약서 | 알바 위약금 / 프리랜서 위약금 / 서명 후 되돌리기 | 알바 위약금 / 프라이랜서 위약금 / 지재권 / 사진 OCR | 4문항을 합집합으로 정리해 **양쪽에 같은 문자열**로 |
| ③ 누수 | 금액 없이 결과 / 금액 저장 / 등급 낮음 | 30초 진단 방법 / 10년 865만 / 해지 링크 | JSON-LD 3문항 기준으로 화면을 맞추고, 원고의 3문항은 **추가 문항**으로 양쪽에 |
| ④·⑤ 영문 | 본문 FAQ(유효세율·W-2 병행·세금 조언 등) | 그와 다른 5문항 | 같은 방식 |

**규칙:** ① 화면에 `<h3>Q. …</h3><p>…</p>`로 보이는 질문 문자열이 `FAQPage.mainEntity[].name`과 **정확히 같아야** 한다. ② 답변도 화면에 보여야 한다. ③ 문항은 3~6개. `qa_blog.py`가 ①을 자동 검사한다(정규화 후 부분 문자열 비교).

### 8-4. 번역 쌍이 생기면

같은 글의 `ko`·`en` 두 판을 만들 때만 `/blog/{slug}-en/`처럼 별도 slug를 주고, 두 페이지 head에 `hreflang="ko"`·`hreflang="en"`·`hreflang="x-default"`를 **쌍으로** 넣는다. 지금 5편은 쌍이 아니므로 넣지 않는다.

---

## 9. `sitemap.xml` 자동 추가 규칙

`posts.json` → `tools/build_blog.py` → `sitemap.xml`의 **BLOG 블록**. 사람은 마커 밖만 고친다.

```xml
  <!-- BLOG:START — generated by tools/build_blog.py from blog/posts.json; do not hand-edit -->
  <url>
    <loc>https://monomint-lab.github.io/blog/</loc>
    <lastmod>2026-12-13</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.9</priority>
  </url>
  <url>
    <loc>https://monomint-lab.github.io/blog/2027-salary-take-home/</loc>
    <lastmod>2026-12-13</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
  </url>
  <!-- BLOG:END -->
```

| 규칙 | 내용 |
|---|---|
| 마커 | `<!-- BLOG:START` … `<!-- BLOG:END -->` 두 줄을 `</urlset>` **앞에 한 번** 넣는다. 이후 생성기가 그 사이만 다시 쓴다 |
| 순서 | 발행일 내림차순. 같은 날짜는 `posts.json`에 적은 순서(편집 순서) |
| `/blog/` lastmod | 발행된 글의 `dateModified` 최댓값 |
| 글 lastmod | 그 글의 `dateModified` |
| 삭제 | `posts.json`에서 빼면 다음 `build_blog.py` 실행에서 sitemap·목록에서 함께 사라진다 |
| 금지 | 손으로 `<url>` 추가, 404 페이지 수록, `muse-bridge.html` 수록(내부 브리프) |
| robots.txt | **변경 없음**(§F3) |
| 배포 후 | 네이버 서치어드바이저·구글 서치콘솔에서 `/blog/`와 글 URL 색인 요청 1회. sitemap 재제출은 루트 그대로 |

---

## 10. 생성기와 검증기 규격

### 10-1. `tools/build_blog.py`

```
python3 tools/build_blog.py            # 목록·sitemap 블록을 다시 쓴다
python3 tools/build_blog.py --check     # 낡았으면 exit 1 (푸시 전 필수)
```

- 입력 `blog/posts.json`, 출력 `blog/index.html`의 LIST 블록 + `sitemap.xml`의 BLOG 블록.
- `posts.json` 구조 오류(필수 키·slug 형식·중복·카테고리·언어·날짜·readMin·tool·related 존재)는 **exit 1**과 함께 전부 출력한다.
- 출력은 결정적이다(타임스탬프 없음) → 같은 입력이면 항상 같은 바이트.
- 참조 구현: `docs/specs/blog-ref/build_blog.py` (약 250줄, stdlib).

### 10-2. `tools/qa_blog.py`

```
python3 tools/qa_blog.py              # 로컬 파일 검사 (네트워크 없음)
python3 tools/qa_blog.py --live        # 배포 후: 페이지 URL·CTA 도구 URL 200 확인
python3 tools/qa_blog.py --json
```

**exit code**: `0` 통과, `1` P0 위반, `2` 관측 실패(`qa_root.py`와 동일).

| 구분 | 검사 |
|---|---|
| P0 head | canonical = 자기 URL / `<html lang>` = `lang` / title 12–70자(한글 45자·영문 65자 초과는 P1) / description 55–170 / robots meta / GA4 로더+config / AdSense 메타+로더 / Blog(목록) 또는 BlogPosting(글) JSON-LD |
| P0 스키마 | `headline == posts.json.title`, `datePublished`·`dateModified` 일치, `inLanguage`, `articleSection`, 절대 `image`, `author`·`publisher`, `mainEntityOfPage` |
| P0 FAQ | `FAQPage`에 질문 3개 이상, **각 질문이 화면 본문에 보임** |
| P0 브레드크럼 | 정확히 3항목, 마지막이 글 URL |
| P0 CTA | `data-cta="tool"` 카드 ≥2, `top`·`bottom` 둘 다, `href == tool.url`, `data-tool == tool.key`, `data-slug == slug` |
| P0 링크 | `/blog/...` 링크가 실제 파일로 존재, `href=""`·`#` 없음, `/Monomint…` 프래그먼트 링크 없음, `related` 글이 링크됨 |
| P0 자산 | 외부 이미지 0, `/blog/` 밖 스타일시트 0, 허용 스크립트(gtag·adsbygoogle·blog.js) 외 0, CSS에 `@import`·외부 `url()` 없음 |
| P0 색인 | `meta robots`에 `noindex` 없음·`index` 포함 (목록·글 모두) |
| P0 문구 | 금지어("광고 없음", `ad-free`, `no ads`, `revolutionary`, `세계 최고` …) 없음 |
| P0 목록 | 칩 4카테고리+3언어, KO/EN 스위치, `blog.js`, 글마다 카드 1개 |
| P0 sitemap | BLOG 블록이 생성기 출력과 **문자열 동일**, 중복 `<loc>` 없음, 글마다 1개 |
| P0 robots | 루트 `Sitemap:` 유지, `Disallow: /blog` 없음 |
| P1 | 제목·설명 권장 길이 초과, H2 2개 이하, CSS 20KB 초과, `posts.json`이 비었음, `dateModified` 미래 |
| `--live` | `/blog/`·각 글 URL·CTA 도구 URL 200 |

**출력 예 (통과):**
```
MonoMint /blog/ QA (local) — 4 page(s)
RESULT: PASS
```
**출력 예 (위반):**
```
MonoMint /blog/ QA (local) — 4 page(s)
  P0  subscription-leak-30s: FAQ question not visible in the body: '해지 링크는 어떻게 찾나요?'
  P0  sitemap.xml: BLOG block differs from tools/build_blog.py output (run it)
RESULT: FAIL
```

---

## 11. 발행 절차 — 5편을 그대로 꽂는 순서

### Phase 0 — 준비 (5분)

```bash
cd ~/Monomint/monomint-lab.github.io      # 또는 이 작업 폴더의 projects/monomint-root
git pull --rebase origin main
git switch -c feat/blog-launch
```

### Phase 1 — 골격 (20분, 같은 PR)

```bash
mkdir -p blog/assets blog/2027-salary-take-home
cp docs/specs/blog-ref/blog.css        blog/assets/blog.css
cp docs/specs/blog-ref/blog.js         blog/blog.js
cp docs/specs/blog-ref/index-template.html blog/index.html
cp docs/specs/blog-ref/build_blog.py   tools/build_blog.py
cp docs/specs/blog-ref/qa_blog.py      tools/qa_blog.py
python3 - <<'PY'                          # sitemap 마커 1회 삽입
p='sitemap.xml'; s=open(p,encoding='utf-8').read()
s=s.replace('</urlset>', '  <!-- BLOG:START — generated by tools/build_blog.py from blog/posts.json; do not hand-edit -->\n  <!-- BLOG:END -->\n</urlset>')
open(p,'w',encoding='utf-8').write(s)
PY
printf '{"posts": []}\n' > blog/posts.json
python3 tools/build_blog.py --check && python3 tools/qa_blog.py
```

**같은 커밋에서 고칠 것 (허브 진입점):**

1. `index.html` — nav에 블로그 링크 추가(모바일에서는 `.nav`가 숨겨지므로 푸터에도 1개):
   ```html
   <a href="/blog/" data-en="Blog">블로그</a>
   ```
2. `tools/qa_root.py` — 새 링크가 200인지 검사하도록 `targets` 목록에 한 줄:
   ```python
   targets += ["/blog/"]
   ```
3. `CLAUDE.md` — 파일 지도와 규칙 갱신: `blog/`·`tools/build_blog.py`·`tools/qa_blog.py` 추가, "루트 sitemap은 `/`, `/pickle-invite.html`, 그리고 BLOG 생성 블록을 담는다"로 수정, 푸시 전 검증 목록에 `build_blog.py --check`·`qa_blog.py` 추가.
4. `robots.txt`·`muse-bridge`는 **건드리지 않는다**.

검증: `python3 tools/qa_root.py` (11카드 유지 + 새 링크 200) · `build_muse_bridge.py --check` · `qa_blog.py`.

### Phase 2 — 한글 3편 (한 커밋, 1~2시간)

각 글마다:

1. `blog/{slug}/index.html` — `post-template.html`을 복사하고 `✏️` 표시를 채운다.
   - `<title>`·`meta description`·`canonical`·`og:*`·`article:*`·`<html lang>`을 프로모 팩 §2-1~2-3 값으로
   - `BlogPosting`(headline·description·날짜·category·keywords) + `BreadcrumbList` + `FAQPage`
   - 본문: 팩의 "본문 (그대로 붙여넣기)"를 붙이고, H2·표·체크리스트를 HTML로
   - **FAQ는 화면 질문과 스키마 질문을 같은 문자열로**(§8-3 표)
   - 상단·하단 CTA의 `href`·`data-tool`·`data-slug`를 §7-2 값으로
2. `blog/posts.json`에 항목 1개 추가.
3. `python3 tools/build_blog.py && python3 tools/qa_blog.py` — 통과할 때까지.

세 편을 다 넣은 뒤:

```bash
python3 tools/build_blog.py --check
python3 tools/qa_blog.py
python3 tools/qa_root.py
python3 tools/build_muse_bridge.py --check
git add -A && git commit -m "feat(blog): /blog/ 정적 아키텍처 + 한글 3편 발행"
```

PR 본문에 `qa_blog.py`·`qa_root.py` 출력을 붙인다. 머지·배포 뒤:

```bash
python3 tools/qa_blog.py --live
```

### Phase 3 — 영문 2편 (G1·PR#2 뒤)

전제: `Monomint.Global` 공개 + Pages(G1), `apps/w2-vs-1099` PR #2 머지. 둘 다 200이 된 것을 확인한 뒤에만.

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://monomint-lab.github.io/Monomint.Global/apps/freelance-tax/
curl -s -o /dev/null -w "%{http_code}\n" https://monomint-lab.github.io/Monomint.Global/apps/w2-vs-1099/
```

둘 다 200이면 ④`1099-quarterly-tax-hourly-rate` → ⑤`w2-vs-1099-2026` 순서로 Phase 2와 같은 방식. `<html lang="en">`, `og:locale=en_US`, `inLanguage="en"`, 목록 카드의 카테고리 라벨은 `글로벌` 그대로(영문 목록에서는 `Global`로 표시된다).

### Phase 4 — 발행 후 (30분)

| 할 일 | 방법 |
|---|---|
| 색인 요청 | 네이버 서치어드바이저·구글 서치콘솔에 `/blog/` + 3편 URL |
| 측정 | GA4에서 `page_view`(글) · `blog_cta_click`(도구별·pos별) 확인 |
| 7·14일 뒤 | 제목·첫 줄만 수정, `dateModified` 갱신 → `build_blog.py` 재실행(본문 숫자는 그대로) |
| 스레드·인스타 | 프로모 팩 §4 카피. 링크는 글 URL + UTM(§5-2) |

---

## 12. 네이버·티스토리와의 관계 (중복 발행)

프로모 팩 §0의 G3 처리 방침(네이버·티스토리 선발행 → 나중에 `/blog/`로 이전)은 **`/blog/`가 생기는 순간 바뀐다.**

| 상황 | 규칙 |
|---|---|
| `/blog/`가 생기기 전에 이미 올린 글이 있다 | 그 글은 **지우지 않는다**. `/blog/` 판을 원본으로 두고, 네이버·티스토리 글 끝에 "원문: /blog/…" 링크 한 줄을 넣는다. 검색 색인·유입을 보존한다 |
| 아직 안 올렸다 | **`/blog/` 먼저.** 네이버·티스토리는 3일 뒤 요약(300~500자) + 원문 링크 버전으로 올린다(같은 전문 복사 금지) |
| canonical | 네이버·티스토리는 canonical을 지정할 수 없으므로, `/blog/` 판이 canonical을 자기 자신으로 갖고 먼저 색인되는 것이 최선이다 |

---

## 13. 남은 결정 · 주의

| # | 결정할 것 | 왜 여기 없는가 |
|---|---|---|
| 1 | `Monomint.Global` 공개 + Pages(G1) | 저장소 가시성 변경 — Carpe.diem 결정 |
| 2 | `apps/w2-vs-1099` PR #2 머지 | 소피 작업분 검수 — 꼬망 판단 |
| 3 | 애드센스 승인 | 심사 중. 승인되면 자동 광고가 글에도 뜬다(코드는 이미 들어감) |
| 4 | 허브 description 222자 축약(F1) | 허브 카피는 다른 작업과 겹칠 수 있어 별도 1줄 커밋 권장 |

**주의 3가지**

1. **"광고 없음" 금지** — 애드센스 심사 중이다. `qa_blog.py`가 금지어로 잡는다.
2. **숫자는 발행일 기준 재확인** — 2027년 국민연금·장기요양은 확정, **고용보험 1.0%는 정부안**. 영문은 2027 IRS·SSA 수치.
3. **링크는 발행 직전에 200** — 영문편 CTA는 G1 전에는 404다. `qa_blog.py --live`가 이걸 잡는다.

---

## 부록 A — 참조 파일 (`docs/specs/blog-ref/`)

| 파일 | 복사 위치 | 크기 | 역할 |
|---|---|---|---|
| `index-template.html` | `blog/index.html` | 10KB | 목록 (LIST 마커 비어 있음) |
| `post-template.html` | `blog/{slug}/index.html` | 16KB | 글 완성 예시(한글①). `✏️`만 바꾼다 |
| `blog.css` | `blog/assets/blog.css` | 10KB | 글·목록 스타일. 토큰은 `brand.css`와 동일 |
| `blog.js` | `blog/blog.js` | 4KB | 필터·언어 토글·CTA 이벤트 |
| `build_blog.py` | `tools/build_blog.py` | 11KB | 목록·sitemap 생성기 |
| `qa_blog.py` | `tools/qa_blog.py` | 23KB | 검증기 |
| `posts.example.json` | `blog/posts.json`(형식 참고) | 2KB | 대장 형식 예시 2항목 |

```bash
R=docs/specs/blog-ref
cp $R/blog.css blog/assets/blog.css
cp $R/blog.js blog/blog.js
cp $R/index-template.html blog/index.html
cp $R/build_blog.py tools/build_blog.py
cp $R/qa_blog.py tools/qa_blog.py
```

> 템플릿의 예시 본문은 ③(누수 글)을 related·보조 링크로 가리킨다. **①③을 함께 올릴 때** 그대로 쓰고, 한 편만 올릴 때는 그 두 링크를 `/blog/`로 바꾼다(죽은 링크 P0).

---

## 부록 B — 5편 입력값 (프로모 팩 §2 → posts.json)

| 항목 | ① 연봉 | ② 계약서 | ③ 누수 | ④ 1099 | ⑤ W-2 vs 1099 |
|---|---|---|---|---|---|
| slug | `2027-salary-take-home` | `contract-red-flags` | `subscription-leak-30s` | `1099-quarterly-tax-hourly-rate` | `w2-vs-1099-2026` |
| lang | ko | ko | ko | en | en |
| category | finance | contract | life | global | global |
| title | 2027 연봉 실수령액, 4대보험 오르면 얼마 빠지나 | 프리랜서·알바 계약서 독소조항 5가지, 사인 전 확인 | 구독료·고정비 누수 30초 진단, 10년 865만 원 | 2026 US 1099 Freelancer Quarterly Tax & Hourly Rate Guide | W-2 vs 1099: How Much More Should a Contractor Charge in 2026? |
| readMin | 9 | 8 | 6 | 8 | 8 |
| tool.key | `02-salary-2027` | `ReviewReply` | `leakfinder` | `freelance-tax` | `w2-vs-1099` |
| related | ③ | ① | ① | ⑤ | ④ |
| datePublished | 2026-12-13 | 2026-12-13 | 2026-12-13 | G1 후 | G1+PR#2 후 |
| CTA 보조 링크 | 요율 가이드 + ③ | ① | 진단 가이드 + ① | 허브 도구 목록 | ④ |

- `title`은 각 글의 **SEO 제목**이다(팩 §2의 표). 본문 H1은 영문편에서 달라도 된다(예: ④의 H1 "US 1099 freelancer guide: …"). `qa_blog.py`는 `headline == title`만 본다.
- `readMin`은 초안 글자수에서 뽑은 추정치다. 발행 전 본문을 붙인 뒤 실제로 세어 고친다(500자/분).

---

## 부록 C — 검증 로그 (2026-12-13, 이 스펙 작성 시)

| 검증 | 명령 | 결과 |
|---|---|---|
| 루트 허브 | `python3 tools/qa_root.py` | **PASS** — 11/11 카드, HTTP 29건 200, 콘솔 0, 390/320/1280 스크롤 없음, KO/EN 전환·저장 정상 |
| 브리지 | `python3 tools/build_muse_bridge.py --check` | **OK** |
| 블로그 골격(빈 대장) | 템플릿 복사 → `build_blog.py --check` → `qa_blog.py` | OK — 첫 `--check`가 바로 통과, P1("글이 없다")만 |
| 블로그 3편 조립 | 위 참조 템플릿 1편 + 같은 규격으로 쓴 글 2편 | **`qa_blog.py` PASS** (P0·P1 0건), `build_blog.py --check` OK |
| 브라우저 | Playwright Chromium 390·320·1280 | 칩 최소 높이 44px, 가로 스크롤 없음(390/320/1280), 콘솔 오류 0, 카테고리 필터(계약→0편, 빈 상태 표시), 언어 필터(English→1편), KO/EN 토글→새로고침 뒤 유지, 글 페이지 탭 타깃 44px 미만 0건 |
| 부정 테스트 | canonical 오타·하단 CTA 삭제·FAQ 문구 불일치·sitemap lastmod 변조·잘못된 카테고리·`noindex` | **전부 P0로 검출**(exit 1) — 검사기가 실제로 잡는다는 증거 |
| 디자인 | 스크린샷 확인 | 다크+민트 토큰 일치, 상단/하단 CTA 카드·표·체크리스트·FAQ 렌더 정상 |

> 검증에 쓴 조립본은 저장소에 넣지 않았다(원고는 프로모 팩이 원본). 참조 파일만 `docs/specs/blog-ref/`에 둔다.

---

*이 문서는 2026-12-13 작성. 링크·상태는 작성 시점 기준이며, 발행 전 프로모 팩 §0 링크 상태표를 다시 확인한다.*
