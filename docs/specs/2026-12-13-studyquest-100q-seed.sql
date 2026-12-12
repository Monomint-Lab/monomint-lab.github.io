-- =============================================================================
-- StudyQuest · 100문항 퀴즈 시드 팩 (5과목 × 20문항)
--   작성: 2026-12-13 · 꼬망(피클)
--   배치: supabase/migrations/ 의 다음 빈 번호 (main이 0005까지 사용 중 → 0006_seed_100q.sql)
--   실행 순서: 0001_init.sql → 0002_seed_curriculum.sql → 이 파일
--   스키마 근거: 0001_init.sql
--     · quiz_questions.answer_index 는 0부터 시작(0~3 사용) · options 4개 고정
--     · quizzes.lecture_id UNIQUE → 강의 1개에 퀴즈 1개(문항 4개)
--     · lectures.source = 'local' (영상 없는 자료형 강의, youtube_id = null)
--   기존 0002 시드(48문항)는 건드리지 않고 100문항을 더한다. 재실행해도 중복되지 않는다.
--   문항은 교육과정 핵심 개념을 바탕으로 새로 쓴 창작 4지선다이며, 외부 교재·기출을 옮기지 않았다.
-- =============================================================================

begin;

-- 0. 과목 (0002에서 이미 생성됨 — 단독 실행 대비 보강, 기존 값은 유지)
insert into public.subjects (id, name, emoji, sort) values ('math', '수학', '📐', 0)
  on conflict (id) do nothing;
insert into public.subjects (id, name, emoji, sort) values ('science', '과학', '🔬', 1)
  on conflict (id) do nothing;
insert into public.subjects (id, name, emoji, sort) values ('korean', '국어', '📖', 2)
  on conflict (id) do nothing;
insert into public.subjects (id, name, emoji, sort) values ('english', '영어', '🌍', 3)
  on conflict (id) do nothing;
insert into public.subjects (id, name, emoji, sort) values ('social', '사회', '🧭', 4)
  on conflict (id) do nothing;

-- 1. 단원 (15개)
insert into public.units (id, subject_id, name, grade_band, sort) values ('10000000-0000-4000-8000-000000000101', 'math', '분수와 소수', '초4–5', 200)
  on conflict (id) do update set name = excluded.name, subject_id = excluded.subject_id,
    grade_band = excluded.grade_band, sort = excluded.sort;
insert into public.units (id, subject_id, name, grade_band, sort) values ('10000000-0000-4000-8000-000000000102', 'math', '규칙과 비율', '초5–6', 201)
  on conflict (id) do update set name = excluded.name, subject_id = excluded.subject_id,
    grade_band = excluded.grade_band, sort = excluded.sort;
insert into public.units (id, subject_id, name, grade_band, sort) values ('10000000-0000-4000-8000-000000000103', 'math', '정수와 일차방정식', '중1–2', 202)
  on conflict (id) do update set name = excluded.name, subject_id = excluded.subject_id,
    grade_band = excluded.grade_band, sort = excluded.sort;
insert into public.units (id, subject_id, name, grade_band, sort) values ('10000000-0000-4000-8000-000000000104', 'korean', '낱말과 문장', '초4–5', 210)
  on conflict (id) do update set name = excluded.name, subject_id = excluded.subject_id,
    grade_band = excluded.grade_band, sort = excluded.sort;
insert into public.units (id, subject_id, name, grade_band, sort) values ('10000000-0000-4000-8000-000000000105', 'korean', '읽기와 요약', '초5–6', 211)
  on conflict (id) do update set name = excluded.name, subject_id = excluded.subject_id,
    grade_band = excluded.grade_band, sort = excluded.sort;
insert into public.units (id, subject_id, name, grade_band, sort) values ('10000000-0000-4000-8000-000000000106', 'korean', '주장과 근거', '중1–2', 212)
  on conflict (id) do update set name = excluded.name, subject_id = excluded.subject_id,
    grade_band = excluded.grade_band, sort = excluded.sort;
insert into public.units (id, subject_id, name, grade_band, sort) values ('10000000-0000-4000-8000-000000000107', 'english', '소리와 문장', '초4–5', 220)
  on conflict (id) do update set name = excluded.name, subject_id = excluded.subject_id,
    grade_band = excluded.grade_band, sort = excluded.sort;
insert into public.units (id, subject_id, name, grade_band, sort) values ('10000000-0000-4000-8000-000000000108', 'english', '의문문과 시제', '초5–6', 221)
  on conflict (id) do update set name = excluded.name, subject_id = excluded.subject_id,
    grade_band = excluded.grade_band, sort = excluded.sort;
insert into public.units (id, subject_id, name, grade_band, sort) values ('10000000-0000-4000-8000-000000000109', 'english', '짧은 글 읽기', '중1–2', 222)
  on conflict (id) do update set name = excluded.name, subject_id = excluded.subject_id,
    grade_band = excluded.grade_band, sort = excluded.sort;
insert into public.units (id, subject_id, name, grade_band, sort) values ('10000000-0000-4000-8000-000000000110', 'science', '물질과 생명', '초4–5', 230)
  on conflict (id) do update set name = excluded.name, subject_id = excluded.subject_id,
    grade_band = excluded.grade_band, sort = excluded.sort;
insert into public.units (id, subject_id, name, grade_band, sort) values ('10000000-0000-4000-8000-000000000111', 'science', '빛과 소리', '초5–6', 231)
  on conflict (id) do update set name = excluded.name, subject_id = excluded.subject_id,
    grade_band = excluded.grade_band, sort = excluded.sort;
insert into public.units (id, subject_id, name, grade_band, sort) values ('10000000-0000-4000-8000-000000000112', 'science', '힘과 에너지', '중1–2', 232)
  on conflict (id) do update set name = excluded.name, subject_id = excluded.subject_id,
    grade_band = excluded.grade_band, sort = excluded.sort;
insert into public.units (id, subject_id, name, grade_band, sort) values ('10000000-0000-4000-8000-000000000113', 'social', '지도와 지역', '초4–5', 240)
  on conflict (id) do update set name = excluded.name, subject_id = excluded.subject_id,
    grade_band = excluded.grade_band, sort = excluded.sort;
insert into public.units (id, subject_id, name, grade_band, sort) values ('10000000-0000-4000-8000-000000000114', 'social', '역사와 민주주의', '초5–6', 241)
  on conflict (id) do update set name = excluded.name, subject_id = excluded.subject_id,
    grade_band = excluded.grade_band, sort = excluded.sort;
insert into public.units (id, subject_id, name, grade_band, sort) values ('10000000-0000-4000-8000-000000000115', 'social', '경제와 세계', '중1–2', 242)
  on conflict (id) do update set name = excluded.name, subject_id = excluded.subject_id,
    grade_band = excluded.grade_band, sort = excluded.sort;

-- 2. 개념 (단원별 2개)
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000101', '10000000-0000-4000-8000-000000000101', '분수의 크기 비교', 0)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000102', '10000000-0000-4000-8000-000000000101', '분모가 다른 분수의 계산', 1)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000103', '10000000-0000-4000-8000-000000000102', '약수와 배수', 0)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000104', '10000000-0000-4000-8000-000000000102', '비와 백분율', 1)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000105', '10000000-0000-4000-8000-000000000103', '정수의 사칙연산', 0)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000106', '10000000-0000-4000-8000-000000000103', '등식의 성질', 1)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000107', '10000000-0000-4000-8000-000000000104', '낱말의 뜻과 관계', 0)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000108', '10000000-0000-4000-8000-000000000104', '문장 성분', 1)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000109', '10000000-0000-4000-8000-000000000105', '이야기의 구조', 0)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000110', '10000000-0000-4000-8000-000000000105', '요약과 중심 생각', 1)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000111', '10000000-0000-4000-8000-000000000106', '주장과 근거', 0)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000112', '10000000-0000-4000-8000-000000000106', '설명 방법', 1)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000113', '10000000-0000-4000-8000-000000000107', '파닉스 규칙', 0)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000114', '10000000-0000-4000-8000-000000000107', 'be동사와 일반동사', 1)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000115', '10000000-0000-4000-8000-000000000108', '의문문과 부정문', 0)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000116', '10000000-0000-4000-8000-000000000108', '과거시제', 1)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000117', '10000000-0000-4000-8000-000000000109', '주제 찾기', 0)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000118', '10000000-0000-4000-8000-000000000109', '문맥 속 어휘 추론', 1)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000119', '10000000-0000-4000-8000-000000000110', '물질의 상태와 혼합물', 0)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000120', '10000000-0000-4000-8000-000000000110', '식물의 구조와 광합성', 1)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000121', '10000000-0000-4000-8000-000000000111', '소리의 전달', 0)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000122', '10000000-0000-4000-8000-000000000111', '빛의 성질', 1)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000123', '10000000-0000-4000-8000-000000000112', '힘과 운동', 0)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000124', '10000000-0000-4000-8000-000000000112', '전기 회로', 1)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000125', '10000000-0000-4000-8000-000000000113', '지도의 축척과 방위', 0)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000126', '10000000-0000-4000-8000-000000000113', '지역의 변화', 1)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000127', '10000000-0000-4000-8000-000000000114', '우리나라의 역사', 0)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000128', '10000000-0000-4000-8000-000000000114', '민주주의의 원리', 1)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000129', '10000000-0000-4000-8000-000000000115', '시장과 가격', 0)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;
insert into public.concepts (id, unit_id, name, sort) values ('20000000-0000-4000-8000-000000000130', '10000000-0000-4000-8000-000000000115', '세계 시민', 1)
  on conflict (id) do update set name = excluded.name, unit_id = excluded.unit_id, sort = excluded.sort;

-- 3. 강의 (25개 · 자료형 강의, 영상 없음)
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000101', '10000000-0000-4000-8000-000000000101', null, 'local', '분수와 소수의 크기 비교', 'StudyQuest 자료실', 300, 1, '[자료형 강의] 분수 막대와 수직선을 겹쳐 놓고 3/4과 0.7 중 어느 것이 큰지 눈으로 확인하는 읽기 자료예요. 약분과 가분수 바꾸기도 함께 익혀요.', '{"logic":3,"focus":2}'::jsonb, 2, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000101', '20000000-0000-4000-8000-000000000101')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000102', '10000000-0000-4000-8000-000000000101', null, 'local', '분모가 다른 분수의 덧셈과 뺄셈', 'StudyQuest 자료실', 360, 2, '[자료형 강의] 분모를 통분해 계산하는 순서를 예제 네 개로 따라가는 읽기 자료예요. 실생활 문장제로 확인해요.', '{"logic":3,"grit":1}'::jsonb, 3, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000102', '20000000-0000-4000-8000-000000000102')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000103', '10000000-0000-4000-8000-000000000102', null, 'local', '약수·배수로 규칙 찾기', 'StudyQuest 자료실', 360, 2, '[자료형 강의] 수를 나누어 떨어지게 하는 약수와, 몇 배씩 커지는 배수의 규칙을 표로 정리한 자료예요. 최대공약수·최소공배수 찾기를 연습해요.', '{"logic":4,"focus":1}'::jsonb, 3, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000103', '20000000-0000-4000-8000-000000000103')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000104', '10000000-0000-4000-8000-000000000102', null, 'local', '비와 백분율, 생활 속 비율', 'StudyQuest 자료실', 420, 2, '[자료형 강의] 3:5 같은 비를 같은 크기로 늘리고 줄이는 방법과, 비율을 백분율로 바꾸는 계산을 장보기 상황에 적용한 자료예요.', '{"logic":2,"wisdom":2}'::jsonb, 3, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000104', '20000000-0000-4000-8000-000000000104')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000105', '10000000-0000-4000-8000-000000000103', null, 'local', '정수와 일차방정식', 'StudyQuest 자료실', 480, 3, '[자료형 강의] 수직선에서 음수의 위치와 부호 규칙을 잡고, 등식의 성질로 일차방정식을 푸는 순서를 정리한 자료예요.', '{"logic":4,"grit":2}'::jsonb, 4, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000105', '20000000-0000-4000-8000-000000000105')
  on conflict do nothing;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000105', '20000000-0000-4000-8000-000000000106')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000106', '10000000-0000-4000-8000-000000000104', null, 'local', '문맥으로 낱말 뜻 알기', 'StudyQuest 자료실', 300, 1, '[자료형 강의] 모르는 낱말을 앞뒤 문장의 단서로 짐작하는 방법을 예문으로 익히는 읽기 자료예요. 반의어·고유어 구분도 함께 봐요.', '{"wisdom":3,"focus":2}'::jsonb, 2, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000106', '20000000-0000-4000-8000-000000000107')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000107', '10000000-0000-4000-8000-000000000104', null, 'local', '문장 성분과 띄어쓰기', 'StudyQuest 자료실', 360, 2, '[자료형 강의] 주어·서술어·목적어를 표시하며 문장을 뜯어 보는 자료예요. 띄어쓰기가 뜻을 어떻게 바꾸는지도 비교해요.', '{"logic":3,"focus":2}'::jsonb, 3, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000107', '20000000-0000-4000-8000-000000000108')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000108', '10000000-0000-4000-8000-000000000105', null, 'local', '이야기의 구조와 인물', 'StudyQuest 자료실', 360, 2, '[자료형 강의] 처음-중간-끝, 갈등과 절정이라는 이야기의 뼈대를 짧은 옛이야기에 대입해 보는 자료예요.', '{"wisdom":3,"logic":1}'::jsonb, 3, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000108', '20000000-0000-4000-8000-000000000109')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000109', '10000000-0000-4000-8000-000000000105', null, 'local', '요약하고 중심 생각 찾기', 'StudyQuest 자료실', 420, 2, '[자료형 강의] 긴 글에서 되풀이되는 중요한 내용을 골라 두세 문장으로 줄이는 연습을 하는 자료예요. 사실과 의견 구분도 다뤄요.', '{"logic":3,"wisdom":2}'::jsonb, 3, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000109', '20000000-0000-4000-8000-000000000110')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000110', '10000000-0000-4000-8000-000000000106', null, 'local', '주장과 근거 구분하기', 'StudyQuest 자료실', 480, 3, '[자료형 강의] 한 편의 짧은 논설문을 놓고 주장 문장에 밑줄을 긋고, 어떤 자료가 근거로 알맞은지 판단하는 자료예요.', '{"logic":4,"wisdom":1}'::jsonb, 4, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000110', '20000000-0000-4000-8000-000000000111')
  on conflict do nothing;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000110', '20000000-0000-4000-8000-000000000112')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000111', '10000000-0000-4000-8000-000000000107', null, 'local', '소리와 철자의 규칙', 'StudyQuest 자료실', 300, 1, '[자료형 강의] 마지막 e가 앞 모음을 바꾸는 규칙과 -s 발음을 소리 내어 비교하는 자료예요. 이름을 붙여 읽는 연습을 해요.', '{"wisdom":2,"focus":2}'::jsonb, 2, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000111', '20000000-0000-4000-8000-000000000113')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000112', '10000000-0000-4000-8000-000000000107', null, 'local', 'be동사와 일반동사 현재형', 'StudyQuest 자료실', 360, 1, '[자료형 강의] 주어에 따라 am·is·are를 고르고, 3인칭 단수에서 동사에 -s를 붙이는 규칙을 표로 정리한 자료예요.', '{"logic":3,"focus":2}'::jsonb, 3, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000112', '20000000-0000-4000-8000-000000000114')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000113', '10000000-0000-4000-8000-000000000108', null, 'local', '의문문과 부정문 만들기', 'StudyQuest 자료실', 360, 2, '[자료형 강의] Do·Does로 묻고 답하는 틀과 be동사 부정문을 짧은 대화로 익히는 자료예요.', '{"logic":3,"grit":1}'::jsonb, 3, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000113', '20000000-0000-4000-8000-000000000115')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000114', '10000000-0000-4000-8000-000000000108', null, 'local', '과거시제로 말하기', 'StudyQuest 자료실', 420, 2, '[자료형 강의] 규칙 동사의 -ed 붙이기와 went·saw 같은 불규칙 동사를 어제 한 일 이야기로 익히는 자료예요.', '{"logic":2,"grit":2}'::jsonb, 3, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000114', '20000000-0000-4000-8000-000000000116')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000115', '10000000-0000-4000-8000-000000000109', null, 'local', '짧은 글에서 주제와 어휘 찾기', 'StudyQuest 자료실', 480, 3, '[자료형 강의] 3~4문장짜리 짧은 글에서 주제문을 찾고, 모르는 단어의 뜻을 앞뒤 문장으로 추론하는 자료예요.', '{"wisdom":3,"logic":2}'::jsonb, 4, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000115', '20000000-0000-4000-8000-000000000117')
  on conflict do nothing;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000115', '20000000-0000-4000-8000-000000000118')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000116', '10000000-0000-4000-8000-000000000110', null, 'local', '물질의 상태와 혼합물', 'StudyQuest 자료실', 300, 1, '[자료형 강의] 얼음·물·수증기의 모양과 부피가 어떻게 다른지, 용액과 흙탕물이 어떻게 다른지 비교하는 자료예요.', '{"wisdom":2,"logic":2}'::jsonb, 2, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000116', '20000000-0000-4000-8000-000000000119')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000117', '10000000-0000-4000-8000-000000000110', null, 'local', '식물의 구조와 광합성', 'StudyQuest 자료실', 360, 2, '[자료형 강의] 뿌리·줄기·잎의 하는 일과, 잎에서 이산화탄소와 물로 양분을 만드는 과정을 그림으로 정리한 자료예요.', '{"wisdom":3,"grit":1}'::jsonb, 3, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000117', '20000000-0000-4000-8000-000000000120')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000118', '10000000-0000-4000-8000-000000000111', null, 'local', '소리와 빛의 성질', 'StudyQuest 자료실', 420, 2, '[자료형 강의] 소리가 물질을 진동시켜 전달되는 과정과, 빛이 곧게 나아가 거울에 반사되는 성질을 실험으로 확인하는 자료예요.', '{"logic":3,"focus":1}'::jsonb, 3, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000118', '20000000-0000-4000-8000-000000000121')
  on conflict do nothing;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000118', '20000000-0000-4000-8000-000000000122')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000119', '10000000-0000-4000-8000-000000000112', null, 'local', '힘과 운동', 'StudyQuest 자료실', 420, 2, '[자료형 강의] 힘의 단위와 방향, 질량에 따른 가속도의 차이, 마찰과 관성을 일상 예로 정리한 자료예요.', '{"logic":4,"grit":1}'::jsonb, 3, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000119', '20000000-0000-4000-8000-000000000123')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000120', '10000000-0000-4000-8000-000000000112', null, 'local', '전기 회로와 에너지', 'StudyQuest 자료실', 480, 3, '[자료형 강의] 직렬·병렬 연결에서 전구 밝기가 달라지는 이유와, 전기 에너지가 열·빛·운동으로 바뀌는 예를 정리한 자료예요.', '{"logic":3,"wisdom":2}'::jsonb, 4, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000120', '20000000-0000-4000-8000-000000000124')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000121', '10000000-0000-4000-8000-000000000113', null, 'local', '지도와 우리 지역', 'StudyQuest 자료실', 300, 1, '[자료형 강의] 축척·방위·기호를 읽고, 우리 지역의 인구와 시설 변화를 통계로 살펴보는 자료예요.', '{"wisdom":2,"focus":2}'::jsonb, 2, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000121', '20000000-0000-4000-8000-000000000125')
  on conflict do nothing;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000121', '20000000-0000-4000-8000-000000000126')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000122', '10000000-0000-4000-8000-000000000114', null, 'local', '우리나라의 역사', 'StudyQuest 자료실', 360, 2, '[자료형 강의] 고조선부터 조선까지 시대 순서를 잡고, 인물과 사건을 짝지어 보는 자료예요.', '{"wisdom":3,"grit":1}'::jsonb, 3, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000122', '20000000-0000-4000-8000-000000000127')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000123', '10000000-0000-4000-8000-000000000114', null, 'local', '민주주의와 주권', 'StudyQuest 자료실', 420, 2, '[자료형 강의] 주권재민과 삼권분립, 선거의 뜻을 우리 생활의 예로 풀어 보는 자료예요.', '{"wisdom":3,"logic":1}'::jsonb, 3, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000123', '20000000-0000-4000-8000-000000000128')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000124', '10000000-0000-4000-8000-000000000115', null, 'local', '경제와 시장', 'StudyQuest 자료실', 420, 2, '[자료형 강의] 수요·공급에 따라 가격이 움직이는 원리와 기회비용, 합리적 소비를 생활 사례로 익히는 자료예요.', '{"logic":3,"wisdom":2}'::jsonb, 3, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000124', '20000000-0000-4000-8000-000000000129')
  on conflict do nothing;
insert into public.lectures (id, unit_id, youtube_id, source, title, channel_title, duration_sec,
  difficulty, summary, stat_rewards, game_minutes, active)
values ('30000000-0000-4000-8000-000000000125', '10000000-0000-4000-8000-000000000115', null, 'local', '세계 여러 나라와 문화', 'StudyQuest 자료실', 480, 3, '[자료형 강의] 대륙과 기후의 큰 틀을 잡고, 서로 다른 문화를 대하는 태도를 사례 토론으로 익히는 자료예요.', '{"wisdom":4,"focus":1}'::jsonb, 4, true)
  on conflict (id) do update set unit_id = excluded.unit_id, title = excluded.title,
    summary = excluded.summary, duration_sec = excluded.duration_sec, difficulty = excluded.difficulty,
    stat_rewards = excluded.stat_rewards, game_minutes = excluded.game_minutes, active = true;
insert into public.lecture_concepts (lecture_id, concept_id) values ('30000000-0000-4000-8000-000000000125', '20000000-0000-4000-8000-000000000130')
  on conflict do nothing;

-- 4. 퀴즈 (강의 1개당 1개, 통과 기준 100%)
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000101', '30000000-0000-4000-8000-000000000101', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000102', '30000000-0000-4000-8000-000000000102', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000103', '30000000-0000-4000-8000-000000000103', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000104', '30000000-0000-4000-8000-000000000104', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000105', '30000000-0000-4000-8000-000000000105', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000106', '30000000-0000-4000-8000-000000000106', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000107', '30000000-0000-4000-8000-000000000107', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000108', '30000000-0000-4000-8000-000000000108', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000109', '30000000-0000-4000-8000-000000000109', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000110', '30000000-0000-4000-8000-000000000110', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000111', '30000000-0000-4000-8000-000000000111', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000112', '30000000-0000-4000-8000-000000000112', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000113', '30000000-0000-4000-8000-000000000113', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000114', '30000000-0000-4000-8000-000000000114', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000115', '30000000-0000-4000-8000-000000000115', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000116', '30000000-0000-4000-8000-000000000116', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000117', '30000000-0000-4000-8000-000000000117', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000118', '30000000-0000-4000-8000-000000000118', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000119', '30000000-0000-4000-8000-000000000119', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000120', '30000000-0000-4000-8000-000000000120', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000121', '30000000-0000-4000-8000-000000000121', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000122', '30000000-0000-4000-8000-000000000122', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000123', '30000000-0000-4000-8000-000000000123', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000124', '30000000-0000-4000-8000-000000000124', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;
insert into public.quizzes (id, lecture_id, pass_ratio, version) values ('40000000-0000-4000-8000-000000000125', '30000000-0000-4000-8000-000000000125', 1.00, 1)
  on conflict (lecture_id) do update set pass_ratio = excluded.pass_ratio;

-- 5. 문항 (100개 · 4지선다 · answer_index 0-based)
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000101', '40000000-0000-4000-8000-000000000101', '3/4과 크기가 같은 분수는?', '["3/8","6/8","4/3","5/8"]'::jsonb, 1, '분자와 분모에 같은 수 2를 곱해도 분수의 크기는 같아서 6/8입니다.', 0, 101)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000102', '40000000-0000-4000-8000-000000000101', '0.6을 분수로 바르게 나타낸 것은?', '["1/6","3/50","6/1","3/5"]'::jsonb, 3, '0.6은 6/10이고, 분자와 분모를 2로 나누면 3/5가 됩니다.', 0, 102)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000103', '40000000-0000-4000-8000-000000000101', '다음 중 가장 큰 수는?', '["2/3","3/5","0.7","0.65"]'::jsonb, 2, '2/3은 약 0.67, 3/5는 0.6이므로 0.7이 가장 큽니다.', 0, 103)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000104', '40000000-0000-4000-8000-000000000101', '1과 3/5을 가분수로 나타내면?', '["8/5","5/8","4/5","15/5"]'::jsonb, 0, '1은 5/5이므로 5/5 + 3/5 = 8/5입니다.', 0, 104)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000105', '40000000-0000-4000-8000-000000000102', '1/2 + 1/4의 값은?', '["2/6","1/6","3/4","2/4"]'::jsonb, 2, '분모를 4로 맞추면 2/4 + 1/4 = 3/4입니다.', 0, 105)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000106', '40000000-0000-4000-8000-000000000102', '5/6 − 1/3의 값은?', '["4/3","1/2","2/3","1/6"]'::jsonb, 1, '1/3은 2/6이므로 5/6 − 2/6 = 3/6, 약분하면 1/2입니다.', 0, 106)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000107', '40000000-0000-4000-8000-000000000102', '계산 결과가 1보다 큰 것은?', '["3/5 + 1/5","7/8 + 1/8","2/3 + 1/3","5/8 + 5/8"]'::jsonb, 3, '5/8 + 5/8 = 10/8 = 1과 2/8이므로 1보다 큽니다.', 0, 107)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000108', '40000000-0000-4000-8000-000000000102', '우유 3/4 L 중에서 1/2 L를 마셨다. 남은 양은?', '["1/4 L","1/2 L","5/4 L","1/8 L"]'::jsonb, 0, '1/2를 2/4로 바꾸어 3/4 − 2/4 = 1/4 L입니다.', 0, 108)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000109', '40000000-0000-4000-8000-000000000103', '12의 약수가 아닌 것은?', '["1","4","6","8"]'::jsonb, 3, '12의 약수는 1, 2, 3, 4, 6, 12입니다. 12 ÷ 8 = 1.5라서 8은 약수가 아닙니다.', 0, 109)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000110', '40000000-0000-4000-8000-000000000103', '6과 8의 최소공배수는?', '["12","24","16","48"]'::jsonb, 1, '6의 배수와 8의 배수가 처음 만나는 수는 24입니다.', 0, 110)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000111', '40000000-0000-4000-8000-000000000103', '18과 24의 최대공약수는?', '["2","3","6","9"]'::jsonb, 2, '18 = 2×3×3, 24 = 2×2×2×3이므로 공통인 2×3 = 6입니다.', 0, 111)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000112', '40000000-0000-4000-8000-000000000103', '규칙 3, 6, 12, 24, □에서 □에 올 수는?', '["48","27","30","36"]'::jsonb, 0, '앞의 수에 2를 곱하는 규칙이므로 24 × 2 = 48입니다.', 0, 112)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000113', '40000000-0000-4000-8000-000000000104', '3 : 5에서 3을 6으로 만들면 5는 얼마로 해야 비율이 같을까?', '["8","10","11","15"]'::jsonb, 1, '3이 2배가 되었으므로 5도 2배인 10으로 해야 비율이 같습니다.', 0, 113)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000114', '40000000-0000-4000-8000-000000000104', '20명 중 5명이 안경을 쓴다. 안경 쓴 학생의 비율을 백분율로 나타내면?', '["5%","20%","25%","50%"]'::jsonb, 2, '5/20 = 1/4 = 0.25이므로 25%입니다.', 0, 114)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000115', '40000000-0000-4000-8000-000000000104', '40의 30%는?', '["12","10","13.3","120"]'::jsonb, 0, '40 × 0.3 = 12입니다.', 0, 115)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000116', '40000000-0000-4000-8000-000000000104', '2 : 3 비율로 사탕 30개를 나눌 때 더 많이 받는 쪽의 개수는?', '["12","15","20","18"]'::jsonb, 3, '전체 5묶음 중 3묶음을 가지므로 30 ÷ 5 × 3 = 18개입니다.', 0, 116)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000117', '40000000-0000-4000-8000-000000000105', '(−7) + 4의 값은?', '["−11","−3","3","11"]'::jsonb, 1, '부호가 다르면 절댓값의 차 3에 큰 수의 부호를 붙여 −3입니다.', 0, 117)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000118', '40000000-0000-4000-8000-000000000105', '(−3) × (−5)의 값은?', '["−15","−8","8","15"]'::jsonb, 3, '음수 × 음수는 양수이므로 15입니다.', 0, 118)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000119', '40000000-0000-4000-8000-000000000105', '3x − 2 = 10에서 x의 값은?', '["2","3","4","6"]'::jsonb, 2, '양변에 2를 더해 3x = 12, 양변을 3으로 나누면 x = 4입니다.', 0, 119)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000120', '40000000-0000-4000-8000-000000000105', '수직선에서 −4와 2 사이에 있는 정수는 모두 몇 개일까?', '["5개","4개","6개","7개"]'::jsonb, 0, '−3, −2, −1, 0, 1의 5개입니다. −4와 2는 사이에 넣지 않습니다.', 0, 120)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000121', '40000000-0000-4000-8000-000000000106', '“동생은 눈이 동그래졌다”에서 ‘눈이 동그래지다’가 나타내는 것은?', '["졸리다","놀라거나 신기해하다","화가 나다","눈이 아프다"]'::jsonb, 1, '눈을 크게 뜨는 모습에서 놀람이나 신기함을 나타냅니다.', 0, 121)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000122', '40000000-0000-4000-8000-000000000106', '다음 중 뜻이 서로 반대인 낱말끼리 짝지어진 것은?', '["크다 – 거대하다","빠르다 – 신속하다","넓다 – 좁다","밝다 – 환하다"]'::jsonb, 2, '‘넓다’와 ‘좁다’만 서로 반대 뜻(반의어)이고 나머지는 비슷한 뜻입니다.', 0, 122)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000123', '40000000-0000-4000-8000-000000000106', '“비가 와서 소풍을 ( ).” 빈칸에 가장 알맞은 말은?', '["취소했다","준비했다","기념했다","확인했다"]'::jsonb, 0, '비가 왔다는 앞 내용 때문에 소풍을 그만두었다는 ‘취소했다’가 알맞습니다.', 0, 123)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000124', '40000000-0000-4000-8000-000000000106', '다음 중 우리말 고유어인 것은?', '["학교","문화","도서관","하늘"]'::jsonb, 3, '‘하늘’은 고유어이고, 학교·문화·도서관은 한자어입니다.', 0, 124)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000125', '40000000-0000-4000-8000-000000000107', '“고양이가 생선을 먹는다”에서 주어는?', '["생선을","고양이가","먹는다","없다"]'::jsonb, 1, '‘무엇이’에 해당하는 ‘고양이가’가 주어입니다.', 0, 125)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000126', '40000000-0000-4000-8000-000000000107', '다음 중 서술어가 상태를 나타내는 형용사인 문장은?', '["동생이 밖에서 논다","철수가 학교에 간다","날씨가 매우 춥다","꽃이 활짝 피었다"]'::jsonb, 2, '‘춥다’는 움직임이 아니라 상태를 나타내는 형용사입니다.', 0, 126)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000127', '40000000-0000-4000-8000-000000000107', '‘나는 학교에 간다’를 바르게 띄어 쓴 것은?', '["나는학교에간다","나는 학교에간다","나는학교에 간다","나는 학교에 간다"]'::jsonb, 3, '주어·부사어·서술어는 각각 띄어 쓰므로 ‘나는 학교에 간다’가 맞습니다.', 0, 127)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000128', '40000000-0000-4000-8000-000000000107', '“책을 읽었다”에 주어를 넣을 때 가장 어색한 것은?', '["비가","내가","동생이","할머니가"]'::jsonb, 0, '‘비’는 책을 읽는 주체가 될 수 없어 문장이 어색해집니다.', 0, 128)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000129', '40000000-0000-4000-8000-000000000108', '이야기에서 사건이 일어나는 장소와 시간을 무엇이라고 하나요?', '["배경","주제","결말","갈등"]'::jsonb, 0, '인물이 움직이는 장소와 시간을 배경이라고 합니다.', 0, 129)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000130', '40000000-0000-4000-8000-000000000108', '인물이 겪는 문제나 어려움을 무엇이라고 하나요?', '["배경","갈등","복선","요약"]'::jsonb, 1, '이야기를 끌고 가는 문제 상황을 갈등이라고 합니다.', 0, 130)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000131', '40000000-0000-4000-8000-000000000108', '이야기의 ‘절정’에 해당하는 것은?', '["인물과 배경을 소개하는 부분","모든 일이 끝난 뒤","문제가 가장 크게 드러나는 순간","제목이 나오는 곳"]'::jsonb, 2, '갈등이 가장 팽팽해지는 순간이 절정입니다.', 0, 131)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000132', '40000000-0000-4000-8000-000000000108', '인물의 성격을 짐작하게 하는 단서로 가장 알맞은 것은?', '["책의 두께","글쓴이의 나이","출판사 이름","인물의 말과 행동"]'::jsonb, 3, '인물이 하는 말과 행동을 모으면 성격을 짐작할 수 있습니다.', 0, 132)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000133', '40000000-0000-4000-8000-000000000109', '글을 요약할 때 가장 알맞은 방법은?', '["문장을 그대로 모두 옮긴다","중요한 내용을 짧게 줄인다","내 생각을 길게 쓴다","어려운 낱말만 모은다"]'::jsonb, 1, '요약은 글쓴이의 중요한 내용만 골라 짧게 줄이는 일입니다.', 0, 133)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000134', '40000000-0000-4000-8000-000000000109', '중심 생각을 찾을 때 가장 도움이 되는 것은?', '["글의 첫 인사말","글자 수","되풀이해서 나오는 중요한 내용","글쓴이의 취미"]'::jsonb, 2, '여러 문단에서 되풀이되는 내용이 글 전체의 중심 생각입니다.', 0, 134)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000135', '40000000-0000-4000-8000-000000000109', '사실과 의견을 바르게 구분한 것은?', '["“오늘 비가 왔다”는 사실이다","“오늘 비가 왔다”는 의견이다","“이 책은 재미있다”는 사실이다","“이 책이 최고다”는 사실이다"]'::jsonb, 0, '누구나 확인할 수 있는 일이 일어난 것은 사실, 느낌과 판단은 의견입니다.', 0, 135)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000136', '40000000-0000-4000-8000-000000000109', '설명하는 글에 주로 쓰이는 방법이 아닌 것은?', '["예를 들어 설명하기","비교하여 설명하기","정의하여 설명하기","감정을 호소하며 주장하기"]'::jsonb, 3, '감정을 호소하는 것은 주장하는 글의 방법이고, 설명하는 글은 예시·비교·정의를 씁니다.', 0, 136)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000137', '40000000-0000-4000-8000-000000000110', '주장하는 글에서 근거로 쓰기에 알맞지 않은 것은?', '["조사 결과","근거 없는 소문","전문가의 의견","직접 경험한 사실"]'::jsonb, 1, '확인할 수 없는 소문은 주장을 뒷받침하지 못합니다.', 0, 137)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000138', '40000000-0000-4000-8000-000000000110', '“우리 학교에도 분리배출함이 필요하다”는 글에서 주장에 해당하는 문장은?', '["작년 우리 학교 쓰레기 양은 2배가 되었다","학생 80%가 분리배출함 설치에 찬성했다","옆 학교는 이미 분리배출함을 설치했다","우리 학교에도 분리배출함이 필요하다"]'::jsonb, 3, '글쓴이가 내세우는 생각이 곧 주장이고, 나머지는 주장을 받쳐 주는 근거입니다.', 0, 138)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000139', '40000000-0000-4000-8000-000000000110', '주장을 뒷받침하는 자료로 가장 믿을 만한 것은?', '["친구의 추측","인터넷 익명 글","공공기관의 통계","광고 문구"]'::jsonb, 2, '누가 조사했는지 밝혀진 공공기관 통계가 가장 믿을 만합니다.', 0, 139)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000140', '40000000-0000-4000-8000-000000000110', '반대 의견을 미리 예상하며 글을 쓰는 까닭으로 알맞은 것은?', '["주장을 더 탄탄하게 하려고","글자 수를 늘리려고","재미를 주려고","글을 빨리 끝내려고"]'::jsonb, 0, '반대 의견에 답하는 과정에서 주장의 약점을 보완할 수 있습니다.', 0, 140)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000141', '40000000-0000-4000-8000-000000000111', '‘cake’의 a와 같은 소리가 나는 단어는?', '["cat","cap","name","bike"]'::jsonb, 2, 'cake와 name은 마지막 e 때문에 a를 알파벳 이름 소리 /eɪ/로 읽습니다.', 0, 141)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000142', '40000000-0000-4000-8000-000000000111', '‘ship’과 ‘sheep’의 소리를 가르는 것은?', '["첫 자음","모음의 길이","강세의 위치","끝 자음"]'::jsonb, 1, '두 단어는 모음 소리의 길이만 다릅니다.', 0, 142)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000143', '40000000-0000-4000-8000-000000000111', '첫소리가 /f/인 단어는?', '["very","three","zoo","fish"]'::jsonb, 3, 'fish의 f는 입술과 이로 내는 /f/ 소리입니다.', 0, 143)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000144', '40000000-0000-4000-8000-000000000111', '‘books’의 마지막 소리는?', '["/s/","/z/","/iz/","/t/"]'::jsonb, 0, 'k처럼 성대가 울리지 않는 소리 뒤의 -s는 /s/로 발음합니다.', 0, 144)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000145', '40000000-0000-4000-8000-000000000112', '“I ___ a student.” 빈칸에 알맞은 것은?', '["am","is","are","be"]'::jsonb, 0, '주어 I 뒤의 be동사는 am입니다.', 0, 145)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000146', '40000000-0000-4000-8000-000000000112', '“They ___ soccer every Saturday.” 빈칸에 알맞은 것은?', '["plays","play","playing","is play"]'::jsonb, 1, 'They는 복수 주어이므로 동사원형 play를 씁니다.', 0, 146)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000147', '40000000-0000-4000-8000-000000000112', '“He ___ TV in the evening.” 빈칸에 알맞은 것은?', '["watch","watching","watches","are watch"]'::jsonb, 2, '3인칭 단수 주어 He 뒤에서는 watch에 -es를 붙여 watches를 씁니다.', 0, 147)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000148', '40000000-0000-4000-8000-000000000112', '문법에 맞는 문장은?', '["She don’t like milk.","She doesn’t likes milk.","She not like milk.","She doesn’t like milk."]'::jsonb, 3, 'doesn’t 뒤에는 동사원형이 오므로 ‘She doesn’t like milk.’가 맞습니다.', 0, 148)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000149', '40000000-0000-4000-8000-000000000113', '“___ you like apples?” 빈칸에 알맞은 것은?', '["Does","Do","Is","Are"]'::jsonb, 1, '주어 you와 일반동사 like이므로 Do로 묻습니다.', 0, 149)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000150', '40000000-0000-4000-8000-000000000113', '“Does he play the piano?”에 알맞은 대답은?', '["Yes, he is.","Yes, he do.","Yes, he does.","Yes, he plays."]'::jsonb, 2, 'Does로 물었으므로 ‘Yes, he does.’로 답합니다.', 0, 150)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000151', '40000000-0000-4000-8000-000000000113', '“I am not hungry.”를 바르게 줄인 것은?', '["I not’m hungry.","I don’t hungry.","I amn’t hungry.","I’m not hungry."]'::jsonb, 3, 'I am은 I’m으로 줄이고 not은 그대로 두어 ‘I’m not hungry.’입니다.', 0, 151)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000152', '40000000-0000-4000-8000-000000000113', '의문사가 바르게 쓰인 문장은?', '["Where do you live?","Where do you live in?","What do you live?","Who do you live?"]'::jsonb, 0, '장소를 묻는 Where 뒤에 전치사를 겹쳐 쓰지 않습니다.', 0, 152)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000153', '40000000-0000-4000-8000-000000000114', '“I ___ to the park yesterday.” 빈칸에 알맞은 것은?', '["go","went","goes","going"]'::jsonb, 1, 'yesterday가 있으므로 go의 과거형 went를 씁니다.', 0, 153)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000154', '40000000-0000-4000-8000-000000000114', '‘play’의 과거형은?', '["plaied","playd","played","play"]'::jsonb, 2, '모음+y로 끝나면 y를 그대로 두고 -ed를 붙여 played입니다.', 0, 154)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000155', '40000000-0000-4000-8000-000000000114', '불규칙 동사의 과거형이 바르게 짝지어진 것은?', '["go – goed","eat – eated","run – runned","see – saw"]'::jsonb, 3, 'see의 과거형은 saw입니다. 나머지는 모두 틀린 형태입니다.', 0, 155)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000156', '40000000-0000-4000-8000-000000000114', '“She didn’t ___ breakfast.” 빈칸에 알맞은 것은?', '["eat","ate","eats","eating"]'::jsonb, 0, 'didn’t 뒤에는 항상 동사원형이 옵니다.', 0, 156)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000157', '40000000-0000-4000-8000-000000000115', '“Many students bring their own water bottles to school. They refill them at the fountain instead of buying plastic bottles. This helps reduce plastic waste.” 글의 주제로 알맞은 것은?', '["Water bottles are expensive.","Fountains at school are broken.","Students should drink less water.","Using refillable bottles reduces plastic waste."]'::jsonb, 3, '마지막 문장이 앞의 두 문장을 묶어 주는 주제문입니다.', 0, 157)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000158', '40000000-0000-4000-8000-000000000115', '위 글에서 ‘reduce’의 뜻과 가장 가까운 것은?', '["increase","make less","collect","throw away"]'::jsonb, 1, '플라스틱 쓰레기를 ‘줄인다’는 문맥이므로 make less입니다.', 0, 158)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000159', '40000000-0000-4000-8000-000000000115', '“It was raining, ___ we stayed inside.” 빈칸에 알맞은 것은?', '["so","but","although","or"]'::jsonb, 0, '비가 와서 안에 있었다는 인과 관계이므로 so가 알맞습니다.', 0, 159)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000160', '40000000-0000-4000-8000-000000000115', '“Please return library books by Friday. Late books cannot be borrowed again.” 글을 쓴 목적으로 알맞은 것은?', '["to sell used books","to introduce a new library","to ask students to return library books on time","to thank students for donating books"]'::jsonb, 2, '금요일까지 반납해 달라는 요청이 글의 목적입니다.', 0, 160)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000161', '40000000-0000-4000-8000-000000000116', '물이 얼음이 될 때 부피는 어떻게 되나요?', '["작아진다","커진다","그대로다","0이 된다"]'::jsonb, 1, '물은 얼면 부피가 약 9% 늘어나 얼음이 물 위에 뜹니다.', 0, 161)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000162', '40000000-0000-4000-8000-000000000116', '혼합물과 분리 방법이 바르게 짝지어진 것은?', '["흙과 물 – 자석으로 분리","쌀과 돌 – 거름종이로 분리","소금과 물 – 증발시켜 분리","철가루와 모래 – 증발시켜 분리"]'::jsonb, 2, '소금물은 물을 증발시키면 소금이 남아 분리됩니다.', 0, 162)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000163', '40000000-0000-4000-8000-000000000116', '다음 중 용액이 아닌 것은?', '["소금물","설탕물","식초","흙탕물"]'::jsonb, 3, '흙탕물은 흙이 녹지 않고 떠 있는 혼합물이라 용액이 아닙니다.', 0, 163)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000164', '40000000-0000-4000-8000-000000000116', '기체의 특징으로 알맞은 것은?', '["모양과 부피가 모두 변한다","모양과 부피가 모두 일정하다","모양은 일정하고 부피는 변한다","부피만 일정하다"]'::jsonb, 0, '기체는 담는 그릇에 따라 모양과 부피가 모두 달라집니다.', 0, 164)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000165', '40000000-0000-4000-8000-000000000117', '광합성에 필요한 기체는?', '["산소","이산화탄소","질소","수소"]'::jsonb, 1, '식물은 빛 에너지를 이용해 이산화탄소와 물을 양분으로 바꿉니다.', 0, 165)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000166', '40000000-0000-4000-8000-000000000117', '광합성으로 만들어져 밖으로 나가는 기체는?', '["산소","이산화탄소","질소","수증기"]'::jsonb, 0, '광합성 결과 생긴 산소가 잎 밖으로 나갑니다.', 0, 166)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000167', '40000000-0000-4000-8000-000000000117', '뿌리가 주로 하는 일은?', '["광합성을 한다","꽃을 피운다","물과 양분을 흡수한다","씨를 만든다"]'::jsonb, 2, '뿌리는 땅속의 물과 무기 양분을 빨아들여 줄기로 보냅니다.', 0, 167)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000168', '40000000-0000-4000-8000-000000000117', '잎에서 물이 수증기로 빠져나가는 작용은?', '["호흡","발효","삼투","증산"]'::jsonb, 3, '잎의 기공으로 물이 수증기가 되어 빠져나가는 것을 증산이라고 합니다.', 0, 168)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000169', '40000000-0000-4000-8000-000000000118', '소리는 무엇이 진동하여 생기나요?', '["빛","공기 등 물질","자석","열"]'::jsonb, 1, '소리는 공기·물·철 같은 물질이 진동할 때 생깁니다.', 0, 169)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000170', '40000000-0000-4000-8000-000000000118', '소리가 가장 빠르게 전달되는 곳은?', '["진공","공기","물","철"]'::jsonb, 3, '입자가 촘촘한 고체인 철에서 소리가 가장 빠르게 전달됩니다.', 0, 170)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000171', '40000000-0000-4000-8000-000000000118', '평면 거울에 비친 모습은 어떻게 보이나요?', '["실제보다 작다","항상 거꾸로 서 있다","좌우가 바뀌어 보인다","보이지 않는다"]'::jsonb, 2, '평면 거울에서는 상하가 아니라 좌우가 바뀌어 보입니다.', 0, 171)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000172', '40000000-0000-4000-8000-000000000118', '빛이 나아가는 성질로 알맞은 것은?', '["곧게 나아간다","구부러져서만 간다","멈춘다","항상 원을 그린다"]'::jsonb, 0, '빛은 같은 물질 속에서 곧게 나아가며, 물체를 만나면 반사되거나 굴절됩니다.', 0, 172)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000173', '40000000-0000-4000-8000-000000000119', '힘의 크기를 나타내는 단위는?', '["kg","N","m","s"]'::jsonb, 1, '힘의 단위는 뉴턴(N)이고 kg은 질량의 단위입니다.', 0, 173)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000174', '40000000-0000-4000-8000-000000000119', '같은 크기의 힘을 가할 때 더 빨리 움직이는 것은?', '["무거운 물체","질량과 상관없다","가벼운 물체","모두 같다"]'::jsonb, 2, 'F = ma이므로 질량이 작을수록 가속도가 큽니다.', 0, 174)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000175', '40000000-0000-4000-8000-000000000119', '마찰력에 대한 설명으로 옳은 것은?', '["운동을 돕기만 한다","무게와 관계없다","항상 0이다","두 물체가 접촉할 때 운동을 방해하는 방향으로 작용한다"]'::jsonb, 3, '마찰력은 접촉한 두 물체의 운동을 방해하는 방향으로 작용합니다.', 0, 175)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000176', '40000000-0000-4000-8000-000000000119', '정지한 물체가 계속 정지해 있으려는 성질은?', '["관성","마찰","탄성","부력"]'::jsonb, 0, '물체가 현재 운동 상태를 유지하려는 성질이 관성입니다.', 0, 176)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000177', '40000000-0000-4000-8000-000000000120', '전구 두 개를 직렬로 연결하면 병렬보다 밝기가 어떻습니까?', '["더 밝아진다","어두워진다","같다","꺼진다"]'::jsonb, 1, '직렬은 전류가 한 줄로 지나 저항이 커져 전구가 어두워집니다.', 0, 177)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000178', '40000000-0000-4000-8000-000000000120', '전기를 잘 통하게 하는 물질은?', '["고무","유리","구리","나무"]'::jsonb, 2, '구리는 자유 전자가 많아 전기를 잘 통하는 도체입니다.', 0, 178)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000179', '40000000-0000-4000-8000-000000000120', '전지의 (+)극과 (−)극을 전선으로 이으면?', '["전류가 흐른다","전류가 멈춘다","전지가 커진다","아무 일도 없다"]'::jsonb, 0, '회로가 닫히면 전자가 이동해 전류가 흐릅니다.', 0, 179)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000180', '40000000-0000-4000-8000-000000000120', '에너지 전환의 예로 옳은 것은?', '["손전등: 빛 → 전기","발전기: 소리 → 전기","선풍기: 열 → 운동","전기난로: 전기 → 열"]'::jsonb, 3, '전기난로는 전기 에너지를 열 에너지로 바꿉니다.', 0, 180)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000181', '40000000-0000-4000-8000-000000000121', '지도에서 실제 거리를 줄인 정도를 나타내는 것은?', '["축척","방위","등고선","기호"]'::jsonb, 0, '축척은 실제 거리를 지도에 줄여 그린 비율입니다.', 0, 181)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000182', '40000000-0000-4000-8000-000000000121', '일반적인 지도에서 위쪽이 가리키는 방향은?', '["동","서","남","북"]'::jsonb, 3, '지도는 따로 표시가 없으면 위쪽이 북쪽입니다.', 0, 182)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000183', '40000000-0000-4000-8000-000000000121', '같은 크기의 종이라면 축척이 큰 지도는?', '["더 넓은 지역을 자세히","더 좁은 지역을 자세히","내용이 없다","색이 다르다"]'::jsonb, 1, '축척이 클수록 좁은 지역을 자세히 그린 지도입니다.', 0, 183)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000184', '40000000-0000-4000-8000-000000000121', '우리 지역의 인구 변화를 조사할 때 가장 알맞은 자료는?', '["오늘의 날씨","친구의 취미","주민센터의 인구 통계","지하철 노선도"]'::jsonb, 2, '주민센터가 공개하는 인구 통계가 가장 알맞은 근거 자료입니다.', 0, 184)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000185', '40000000-0000-4000-8000-000000000122', '고조선의 건국 이야기에 나오는 인물은?', '["주몽","단군","박혁거세","김수로"]'::jsonb, 1, '‘단군왕검’이 고조선을 세웠다는 이야기가 전해집니다.', 0, 185)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000186', '40000000-0000-4000-8000-000000000122', '조선을 세운 사람은?', '["왕건","세종","이성계","정약용"]'::jsonb, 2, '이성계가 1392년에 조선을 세웠습니다.', 0, 186)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000187', '40000000-0000-4000-8000-000000000122', '한글을 창제한 왕은?', '["태조","태종","정조","세종"]'::jsonb, 3, '세종대왕이 백성이 쉽게 글을 읽도록 훈민정음을 창제했습니다.', 0, 187)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000188', '40000000-0000-4000-8000-000000000122', '임진왜란 때 수군을 이끌고 활약한 장군은?', '["이순신","김유신","을지문덕","강감찬"]'::jsonb, 0, '이순신 장군은 한산도 대첩 등에서 왜군을 물리쳤습니다.', 0, 188)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000189', '40000000-0000-4000-8000-000000000123', '국민이 나라의 주인이라는 뜻을 담은 말은?', '["주권재민","삼권분립","입법부","지방자치"]'::jsonb, 0, '주권이 국민에게 있다는 뜻이 주권재민입니다.', 0, 189)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000190', '40000000-0000-4000-8000-000000000123', '국민이 직접 대표를 뽑는 권리를 무엇이라고 하나요?', '["재판권","행정권","선거권","외교권"]'::jsonb, 2, '대표를 뽑는 국민의 권리가 선거권입니다.', 0, 190)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000191', '40000000-0000-4000-8000-000000000123', '법을 만드는 기관은?', '["정부","법원","경찰","국회"]'::jsonb, 3, '국회가 법을 만들고, 정부는 집행하며, 법원은 재판합니다.', 0, 191)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000192', '40000000-0000-4000-8000-000000000123', '민주주의의 기본 원리로 알맞지 않은 것은?', '["권력 분립","한 사람의 영구 통치","국민 주권","기본권 보장"]'::jsonb, 1, '한 사람이 권력을 영구히 가지는 것은 민주주의와 정반대입니다.', 0, 192)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000193', '40000000-0000-4000-8000-000000000124', '물건을 사려는 사람과 팔려는 사람이 만나 거래하는 곳은?', '["시장","박물관","도서관","체육관"]'::jsonb, 0, '수요자와 공급자가 만나는 곳이 시장입니다.', 0, 193)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000194', '40000000-0000-4000-8000-000000000124', '수요와 공급에 대한 설명으로 옳은 것은?', '["공급이 늘면 가격이 오른다","수요가 늘면 가격이 오르는 경향이 있다","가격은 수요와 관계없다","공급이 사라지면 가격이 내린다"]'::jsonb, 1, '사려는 사람이 늘면 가격이 오르는 경향이 있습니다.', 0, 194)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000195', '40000000-0000-4000-8000-000000000124', '기회비용이란?', '["무조건 싼 물건","세금의 종류","선택할 때 포기한 것 중 가장 가치 있는 것","물건의 값"]'::jsonb, 2, '무언가를 고르면서 포기한 대안 중 가장 가치 있는 것이 기회비용입니다.', 0, 195)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000196', '40000000-0000-4000-8000-000000000124', '합리적인 소비 습관은?', '["광고만 보고 산다","친구가 사면 무조건 산다","충동적으로 산다","필요와 예산을 먼저 생각하고 산다"]'::jsonb, 3, '무엇이 필요한지와 예산을 먼저 따지는 것이 합리적 소비입니다.', 0, 196)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000197', '40000000-0000-4000-8000-000000000125', '세계에서 가장 넓은 대륙은?', '["아시아","아프리카","유럽","남아메리카"]'::jsonb, 0, '아시아는 세계 육지 면적의 약 3분의 1을 차지하는 가장 넓은 대륙입니다.', 0, 197)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000198', '40000000-0000-4000-8000-000000000125', '적도 근처 지역에서 주로 나타나는 기후는?', '["사막","열대","한대","건조"]'::jsonb, 1, '일 년 내내 덥고 비가 많은 열대 기후가 나타납니다.', 0, 198)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000199', '40000000-0000-4000-8000-000000000125', '문화가 다른 나라 사람과 소통할 때 바람직한 태도는?', '["우리 문화가 최고라고 말한다","상대의 말을 무시한다","다른 문화를 존중하고 차이를 이해한다","모두 같다고 생각한다"]'::jsonb, 2, '차이를 틀림이 아니라 다름으로 이해하는 태도가 필요합니다.', 0, 199)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;
insert into public.quiz_questions (id, quiz_id, prompt, options, answer_index, explain, rewatch_at_sec, sort)
values ('50000000-0000-4000-8000-000000000200', '40000000-0000-4000-8000-000000000125', '세계 시민으로서 실천할 수 있는 일은?', '["쓰레기를 아무 곳에 버린다","에너지를 많이 쓴다","친구에게만 나눈다","물을 아껴 쓰고 재활용한다"]'::jsonb, 3, '자원을 아끼고 재활용하는 작은 실천이 지구를 함께 지키는 일입니다.', 0, 200)
  on conflict (id) do update set quiz_id = excluded.quiz_id, prompt = excluded.prompt,
    options = excluded.options, answer_index = excluded.answer_index, explain = excluded.explain,
    rewatch_at_sec = excluded.rewatch_at_sec, sort = excluded.sort;

-- 6. 이력
insert into public.schema_migrations (version, note)
values ('seed_100q', '퀴즈 100문항 · 단원 15 · 강의 25 (5과목 × 20문항, 초4–6·중1–2)')
  on conflict (version) do nothing;

commit;
