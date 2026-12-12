# StudyQuest 100문항 퀴즈 시드 팩 — 5과목 × 20문항

- 작성: 2026-12-13 · 꼬망(피클) · **적용 준비 완료(Ready)**
- 대상 저장소: `Monomint-Lab/StudyQuest` (`projects/study-quest`)
- 실행 파일: **`docs/specs/2026-12-13-studyquest-100q-seed.sql`** (이 문서와 같은 폴더)
- 읽는 사람: 🌸 소피1(적용) · 꼬망(총괄) · Carpe.diem(결정)
- 근거 스키마: `study-quest/supabase/migrations/0001_init.sql` · 형식 참고: `0002_seed_curriculum.sql`
- 이 문서의 지위: 표시 없는 서술은 검증된 사실이다. **확인 필요**로 표시한 항목만 사람이 정한다.

---

## 0. 30초 요약

초4~6·중1~2 핵심 5과목(국어·영어·수학·과학·사회) **창작 4지선다 100문항**(과목당 20문항)을
StudyQuest 스키마에 그대로 꽂을 수 있는 **멱등 SQL 한 파일**로 만들었다.

| 항목 | 값 |
| --- | --- |
| 문항 | **100** (5과목 × 20) |
| 강의 | 25 (과목당 5, 영상 없는 `source='local'` 자료형) |
| 퀴즈 | 25 (강의 1 : 퀴즈 1 : 문항 4) |
| 단원 | 15 (과목당 3, 학년 구간 초4–5 / 초5–6 / 중1–2) |
| 개념 | 30 (단원당 2, 전부 강의에 연결) |
| 적용 후 합계 | 문항 148 · 강의 44 · 퀴즈 44 · 단원 29 · 개념 57 |
| 기존 0002 시드 | **건드리지 않음**(48문항 그대로, ID·문항·제목·sort 충돌 0) |
| 재실행 | `on conflict` 231개로 전부 멱등 — 두 번 돌려도 행이 늘지 않음 |
| 문법 검증 | PostgreSQL 파서(libpg_query / pglast 8.9)로 3개 파일 전부 파싱 성공 |
| 자체 검사 | 15개 항목 전부 통과 (수량·참조·제약·정답 인덱스·정답 균형) |

---

## 1. 무엇이 들어가는가

### 1-1. 과목별 구성

| 과목 | 단원(학년) | 강의 | 문항 |
| --- | --- | --- | --- |
| 수학 📐 | 분수와 소수(초4–5) | 분수와 소수의 크기 비교 / 분모가 다른 분수의 덧셈과 뺄셈 | 8 |
| | 규칙과 비율(초5–6) | 약수·배수로 규칙 찾기 / 비와 백분율, 생활 속 비율 | 8 |
| | 정수와 일차방정식(중1–2) | 정수와 일차방정식 | 4 |
| 국어 📖 | 낱말과 문장(초4–5) | 문맥으로 낱말 뜻 알기 / 문장 성분과 띄어쓰기 | 8 |
| | 읽기와 요약(초5–6) | 이야기의 구조와 인물 / 요약하고 중심 생각 찾기 | 8 |
| | 주장과 근거(중1–2) | 주장과 근거 구분하기 | 4 |
| 영어 🌍 | 소리와 문장(초4–5) | 소리와 철자의 규칙 / be동사와 일반동사 현재형 | 8 |
| | 의문문과 시제(초5–6) | 의문문과 부정문 만들기 / 과거시제로 말하기 | 8 |
| | 짧은 글 읽기(중1–2) | 짧은 글에서 주제와 어휘 찾기 | 4 |
| 과학 🔬 | 물질과 생명(초4–5) | 물질의 상태와 혼합물 / 식물의 구조와 광합성 | 8 |
| | 빛과 소리(초5–6) | 소리와 빛의 성질 | 4 |
| | 힘과 에너지(중1–2) | 힘과 운동 / 전기 회로와 에너지 | 8 |
| 사회 🧭 | 지도와 지역(초4–5) | 지도와 우리 지역 | 4 |
| | 역사와 민주주의(초5–6) | 우리나라의 역사 / 민주주의와 주권 | 8 |
| | 경제와 세계(중1–2) | 경제와 시장 / 세계 여러 나라와 문화 | 8 |

### 1-2. 문항 설계 원칙

1. **교육과정 핵심 개념 기반 창작**: 교과서·문제집·기출 문장을 옮기지 않고 개념만 참조해 새로 썼다. 영어 지문 2편(물병 재사용, 도서관 반납)도 창작이다.
2. **오답이 그럴듯하게**: 계산 실수(1/2+1/4→2/6), 헷갈리는 개념(직렬=더 밝다), 순서 뒤집기(손전등: 빛→전기), 부분만 맞는 말(공급이 늘면 가격이 오른다)으로 설계했다.
3. **해설 1줄**: 왜 그 답인지 한 문장으로 끝낸다(5~120자, 전수 검사).
4. **정답 위치 균형**: `answer_index` 0·1·2·3이 각각 **25개**. 찍기 편향이 없다.
5. **학년 눈높이**: 초4–5는 생활 예시, 초5–6은 용어 도입, 중1–2는 정의·공식(F=ma, 등식의 성질).
6. **난이도·보상**: 강의 `difficulty` 1~3, `game_minutes` 2~4분(4문항 기준 3분 내외), 능력치 `stat_rewards`는 0002 시드와 같은 상한(값 0~5, 합 6 이하).

### 1-3. UUID 블록 (기존 시드와 겹치지 않게 고정)

| 테이블 | 범위 | 개수 |
| --- | --- | --- |
| `units` | `10000000-0000-4000-8000-000000000101` ~ `…115` | 15 |
| `concepts` | `20000000-0000-4000-8000-000000000101` ~ `…130` | 30 |
| `lectures` | `30000000-0000-4000-8000-000000000101` ~ `…125` | 25 |
| `quizzes` | `40000000-0000-4000-8000-000000000101` ~ `…125` | 25 |
| `quiz_questions` | `50000000-0000-4000-8000-000000000101` ~ `…200` | 100 |

`units.sort`는 200~299 구간(과목별 200·210·220·230·240부터), `quiz_questions.sort`는 101~200을 쓴다. 기존 0002의 sort(단원 0~107, 문항 1~48)와 겹치지 않는다.

---

## 2. 스키마 정합 (0001_init.sql 계약)

| 계약 | 이 팩의 처리 |
| --- | --- |
| `quizzes.lecture_id` **UNIQUE** | 강의 25개 = 퀴즈 25개. 강의당 문항 4개 |
| `quiz_questions.answer_index` **0부터**(check 0~4) | **0~3만 사용**. 보기 배열 인덱스와 1:1 |
| `options` jsonb 2~5개 | **4개 고정**, 문항 내 중복 보기 0 |
| `quiz_questions.id` PK | 고정 UUID + `on conflict (id) do update` |
| `quizzes` upsert 키 | `on conflict (lecture_id) do update` |
| `lectures.source` | `'local'` (영상 없음) + `youtube_id = null` → `check (source <> 'youtube' or youtube_id is not null)` 통과 |
| `lectures.duration_sec` 30~7200 | 300·360·420·480 |
| `lectures.difficulty` 1~3 | 1~3 |
| `lectures.game_minutes` 0~10 | 2~4 |
| `units.grade_band` | `초4–5`·`초5–6`·`중1–2` (기존 시드와 같은 표기, en dash) |
| `concepts` unique(unit_id, name) | 단원 안에서 이름 중복 없음 |
| `schema_migrations` | `0003_seed_100q` 1행 기록 |
| RLS | 새 정책 없음. `quiz_questions`는 여전히 클라이언트 직접 조회 불가, `app.quiz_for_lecture`로만 노출(정답 제외) |

---

## 3. 소피1 적용 절차

```bash
# 1) StudyQuest 저장소에서 최신 main
cd StudyQuest && git pull --rebase origin main

# 2) 이 파일을 마이그레이션으로 복사 (이름만 0003으로)
cp ../monomint-lab.github.io/docs/specs/2026-12-13-studyquest-100q-seed.sql \
   supabase/migrations/0003_seed_100q.sql

# 3) 적용 — Supabase CLI 또는 SQL Editor
supabase db push          # 0001 → 0002 → 0003 순서로 적용됨
#   (SQL Editor를 쓴다면 0001 → 0002 → 0003 파일을 순서대로 붙여넣기)
```

- **PR #8~#11과 충돌하지 않는 이유**: 이 파일은 `StudyQuest` 저장소에 직접 커밋하지 않고 `monomint-lab.github.io`(루트 허브) `docs/specs/`에만 있다. 파일명이 `0003_`이 아니라 `2026-12-13-…`이라 소피1이 복사할 때만 마이그레이션 번호를 붙인다. PR들이 `0003`을 이미 쓰고 있으면 **다음 빈 번호**로 붙이면 되고, SQL 내용은 번호와 무관하다.
- 적용 후 앱에서 확인: 새 강의 25개가 목록에 뜨고, 각 강의 퀴즈가 4문항이며, 정답을 골랐을 때 해설이 1줄 나오면 정상이다.

### 3-1. 적용 후 검증 쿼리 (Supabase SQL Editor)

```sql
-- ① 수량: 문항 148(=48+100) · 강의 44 · 퀴즈 44 · 단원 29 · 개념 57
select (select count(*) from public.quiz_questions) as questions,
       (select count(*) from public.lectures)        as lectures,
       (select count(*) from public.quizzes)         as quizzes,
       (select count(*) from public.units)           as units,
       (select count(*) from public.concepts)        as concepts;

-- ② 신규 팩만: 문항 100 · 과목별 20
select u.subject_id, count(*) as q
  from public.quiz_questions qq
  join public.quizzes z   on z.id = qq.quiz_id
  join public.lectures l  on l.id = z.lecture_id
  join public.units u     on u.id = l.unit_id
 where qq.id::text between '50000000-0000-4000-8000-000000000101'
                       and '50000000-0000-4000-8000-000000000200'
 group by 1 order by 1;

-- ③ 정답 인덱스가 보기 범위 안 (0건이어야 정상)
select count(*) from public.quiz_questions qq
 where qq.id::text between '50000000-0000-4000-8000-000000000101'
                       and '50000000-0000-4000-8000-000000000200'
   and (qq.answer_index >= jsonb_array_length(qq.options) or qq.answer_index < 0);

-- ④ 강의 1 : 퀴즈 1 : 문항 4 (25행 모두 n=4)
select l.id, count(qq.id) as n
  from public.lectures l
  join public.quizzes z on z.lecture_id = l.id
  left join public.quiz_questions qq on qq.quiz_id = z.id
 where l.id::text between '30000000-0000-4000-8000-000000000101'
                      and '30000000-0000-4000-8000-000000000125'
 group by l.id order by l.id;
```

---

## 4. 검증 결과 (2026-12-13, 이 작업에서 실제로 돌린 것)

### 4-1. 방법

- **문법**: PostgreSQL 17 파서(libpg_query, `pglast 8.9`)로 `0001_init.sql`(148구문) · `0002_seed_curriculum.sql`(180구문) · 신규 팩(233구문)을 전부 파싱. 문법 오류 0.
- **의미**: 신규 팩 INSERT를 AST에서 직접 꺼내 수량·참조 무결성·열 제약·정답 인덱스·기존 시드 충돌을 검사. 100문항 전수.
- **실행 검증은 하지 못했다**: 이 작업 환경에는 PostgreSQL 서버가 없고 Node 런타임도 없어 저장소의 `scripts/verify-migrations.mjs`(PGlite)를 돌릴 수 없었다. 실제 적용 확인은 3-1의 쿼리로 Supabase에서 한다.

### 4-2. 통과 항목 (15/15)

| # | 검사 | 결과 |
| --- | --- | --- |
| 1 | 세 파일 PostgreSQL 파싱 | 통과 |
| 2 | `begin … commit` + INSERT 231개 전부 `on conflict` | 통과 |
| 3 | INSERT 컬럼 41개가 0001 스키마에 존재 | 통과 |
| 4 | 단원 15 · 개념 30 · 강의 25 · 퀴즈 25 · 문항 100 | 통과 |
| 5 | 과목→단원→개념→강의→퀴즈→문항 체인 연결(고아 0) | 통과 |
| 6 | 강의 1 : 퀴즈 1 : 문항 4 | 통과 |
| 7 | 강의 열 제약(길이·난이도·게임 분·능력치) | 통과 |
| 8 | 보기 4개·중복 없음·정답 0~3·해설 1줄(100문항 전수) | 통과 |
| 9 | 정답 인덱스 분포 0~3 각 25개 | 통과 |
| 10 | 문항 sort 101~200 연속·중복 없음 | 통과 |
| 11 | 5과목 × (강의 5 · 문항 20) | 통과 |
| 12 | 학년 구간이 초4~중2 안 | 통과 |
| 13 | 0002 시드와 ID·문항·제목·sort 충돌 0 | 통과 |
| 14 | 적용 후 합계 산출(148/44/44/29/57) | 통과 |
| 15 | 모든 신규 강의에 개념 1개 이상 연결 | 통과 |

---

## 5. 확인 필요 · 남긴 판단

1. **더하기인가, 바꾸기인가** — 이 팩은 **추가**다. 기존 0002의 48문항(캘빈 회로·트랜지스터 등 영상 연계 문항)은 그대로 두었다. 적용 후 총 148문항이 된다. 만약 "정확히 100문항만" 원하면 기존 19개 강의의 퀴즈를 지워야 하는데, **삭제는 되돌리기 어려우므로 이 파일에 넣지 않았다**. 총량을 100으로 맞출지는 Carpe.diem 결정.
2. **마이그레이션 번호** — 소피1의 PR #8~#11이 `0003`을 쓰고 있으면 그다음 빈 번호로 붙인다(내용은 무관). 이 작업에서는 `StudyQuest`에 push하지 않았다(지시대로).
3. **영상 연결 없음** — 25개 강의는 전부 자료형(`local`)이다. 나중에 각 강의에 YouTube 영상을 붙이려면 `youtube_id`만 채우고 `source='youtube'`로 바꾸면 된다(현재는 `null`).
4. **앱 노출 확인** — 강의 목록 정렬은 `units.sort`(200번대)를 따르므로 기존 단원 뒤에 붙는다. 홈에서 "새 강의가 먼저" 보이길 원하면 정렬 규칙을 따로 정해야 한다(**확인 필요**).
