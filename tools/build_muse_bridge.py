#!/usr/bin/env python3
"""Builds muse-bridge.html — the public brief Meta Muse reads.

    python3 tools/build_muse_bridge.py            # writes ../muse-bridge.html
    python3 tools/build_muse_bridge.py --check     # fails if the file is stale

One source of truth for the thirteen services: the cards and the machine-readable
fact sheet are generated from SERVICES below, so a copy edit cannot leave the
human page and the JSON disagreeing. Verify with tools/qa_muse_bridge.py.
"""

import argparse
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "muse-bridge.html")
BASE = "https://monomint-lab.github.io"
UPDATED = "2026-12-23"

# Facts below are the studio's own published copy (hub cards + each page).
# Nothing here should be a number we cannot point at on the live page.
SERVICES = [
    {
        "no": "01",
        "key": "01-orbit-merge",
        "name": "별수없다",
        "kind": "합성 퍼즐 게임",
        "url": BASE + "/Monomint.Web-Arcade/apps/01-orbit-merge/",
        "hook": "같은 코어를 붙여 한 단계 위로. 5×8 판에서 3분이면 손이 먼저 배우는 합성 퍼즐.",
        "target": "출퇴근·점심시간에 1~3분씩 짧게 손맛을 원하는 20~40대 직장인, 2048류 퍼즐을 좋아하는 사람, 설치 없이 게임을 하고 싶은 사람.",
        "hashtags": ["#합성퍼즐", "#웹게임", "#무료게임", "#출퇴근게임", "#점심시간게임", "#캐주얼게임", "#MonoMint"],
        "ban": ["앱스토어·플레이스토어 다운로드 안내 (웹 게임이라 설치가 없음)", "상금·현금 보상·환전 암시", "\"중독\", \"도박\" 같은 사행성 단어"],
        "tip": "릴스는 첫 3초에 실제 합체 장면을 먼저 보여 주고, 마지막에 일일 챌린지 화면을 1초 붙인다.",
    },
    {
        "no": "02",
        "key": "03-five-sec",
        "name": "5초 감각 챌린지",
        "kind": "타이밍 게임",
        "url": BASE + "/Monomint.Web-Arcade/apps/03-five-sec/",
        "hook": "2초 뒤 숫자가 사라진다. 눈 감고 5.000초에 멈출 수 있나?",
        "target": "잠깐 머리를 식히려는 직장인·학생, 반응속도·타이밍 게임을 좋아하는 사람, 짧은 챌린지에 참여하는 SNS 이용자.",
        "hashtags": ["#5초챌린지", "#타이밍게임", "#순발력", "#집중력", "#웹게임", "#무료게임", "#MonoMint"],
        "ban": ["집중력·기억력 향상 보장, 두뇌 훈련 효과 입증", "치매 예방 같은 건강 효능", "1등·랭킹 보상 약속 (기록은 본인 기기에만 저장)"],
        "tip": "결과 화면의 오차(예: +0.04초)를 그대로 보여 주고, \"오늘 5.000에 가장 가까운 기록\"을 한 줄로 강조한다.",
    },
    {
        "no": "03",
        "key": "07-sequence-memory",
        "name": "순서 기억",
        "kind": "기억 게임",
        "url": BASE + "/Monomint.Web-Arcade/apps/07-sequence-memory/",
        "hook": "3×3 타일이 켜진 순서를 그대로. 단계마다 한 칸씩 길어지고, 두 번 틀리면 끝. 한 판 40초.",
        "target": "잠깐 머리를 쓰고 싶은 직장인·학생, 기억력·집중력 게임을 좋아하는 사람, 친구와 최고 단계를 겨루는 SNS 이용자.",
        "hashtags": ["#순서기억", "#기억력게임", "#두뇌게임", "#웹게임", "#무료게임", "#점심시간게임", "#MonoMint"],
        "ban": ["기억력·집중력 향상 보장, 치매 예방 같은 건강 효능", "아이큐·인지능력 검사처럼 보이는 표현", "랭킹 보상·상금 약속 (기록은 본인 기기에만 저장)"],
        "tip": "타일이 켜지는 4~6단계 장면을 빠르게 돌리지 말고 그대로. 마지막에 '도달 5단계' 결과 카드 한 장.",
    },
    {
        "no": "04",
        "key": "08-dodge-rush",
        "name": "닷지 러시",
        "kind": "회피 게임",
        "url": BASE + "/Monomint.Web-Arcade/apps/08-dodge-rush/",
        "hook": "세 차선, 한 손. 탭한 차선으로 즉시 이동해 떨어지는 장벽을 피합니다. 버틴 20초가 200점.",
        "target": "출퇴근·대기 시간에 30초씩 손을 푸는 사람, 반사신경 게임을 좋아하는 10~30대, 짧은 기록 경쟁을 즐기는 SNS 이용자.",
        "hashtags": ["#닷지러시", "#회피게임", "#반사신경", "#한손게임", "#웹게임", "#무료게임", "#MonoMint"],
        "ban": ["반응속도·집중력 검사나 측정이라는 표현 (재미로 하는 게임)", "상금·현금 보상 암시", "앱스토어 다운로드 안내 (설치 없는 웹 게임)"],
        "tip": "탭 한 번에 차선이 바뀌는 첫 3초, 이어서 실드로 장벽이 부서지는 장면. 마지막은 점수·버틴 시간 결과 화면.",
    },
    {
        "no": "13",
        "key": "09-mint-runner",
        "name": "민트 러너",
        "kind": "횡스크롤 러너 게임",
        "url": BASE + "/Monomint.Web-Arcade/apps/09-mint-runner/",
        "hook": "민트 젤리 캐릭터가 네온 밤거리를 달립니다. 탭하면 점프, 공중에서 한 번 더 탭하면 2단 점프, 꾹 누르면 슬라이드. 코인 30개면 6초 FEVER.",
        "target": "출퇴근·대기 시간에 한 판씩 손을 푸는 사람, 러너·아케이드 게임을 좋아하는 10~30대, 설치 없이 바로 하는 게임을 찾는 사람.",
        "hashtags": ["#민트러너", "#러너게임", "#횡스크롤", "#웹게임", "#무료게임", "#캐주얼게임", "#MonoMint"],
        "ban": ["앱스토어·플레이스토어 다운로드 안내 (설치 없는 웹 게임)", "상금·현금 보상·환전 암시", "랭킹 보상 약속 (기록은 본인 기기에만 저장)"],
        "tip": "2단 점프로 2단 가시를 넘는 장면을 첫 3초에, 이어서 코인 30개로 FEVER가 켜지는 장면. 마지막은 점수·거리 결과 화면.",
    },
    {
        "no": "05",
        "key": "02-salary-2027",
        "name": "2026 vs 2027 월급 실수령 비교기",
        "kind": "계산기",
        "url": BASE + "/Monomint.Services/apps/02-salary-2027/",
        "hook": "2027년 내 월급, 지금보다 얼마나 줄까? 연봉과 부양가족만 넣으면 2026년과 2027년 실수령액이 항목별로 나란히.",
        "target": "연봉 협상과 내년 급여를 앞둔 직장인, 사회초년생, 인사·급여 담당자, 4대보험 인상 뉴스를 본 사람.",
        "hashtags": ["#2027월급", "#실수령액", "#연봉계산기", "#4대보험", "#국민연금", "#직장인", "#연봉협상", "#MonoMint"],
        "ban": ["요율을 확정된 법으로 단정 (정부안 기준이고 국회 확정 시 달라질 수 있음)", "세금 환급·연봉 인상 보장", "\"국세청 공식\"처럼 보이게 쓰는 표현"],
        "tip": "본인 연봉을 넣은 결과 화면을 캡처하고, 항목별 차액 한 줄만 크게 강조한다.",
    },
    {
        "no": "06",
        "key": "04-quick-decision",
        "name": "1초 결정기",
        "kind": "결정 도구",
        "url": BASE + "/Monomint.Web-Arcade/apps/04-quick-decision/",
        "hook": "고르지 못할 때 1초. 메뉴도, 순서도, 당번도 룰렛 한 번에.",
        "target": "점심 메뉴와 주말 계획을 못 정하는 사람, 회의 안건·발표 순서를 정하는 팀, 모임 총무.",
        "hashtags": ["#점심메뉴", "#결정장애", "#룰렛", "#제비뽑기", "#회의진행", "#모임", "#무료도구", "#MonoMint"],
        "ban": ["운세·로또 번호 예측처럼 쓰이게 하는 표현", "현금을 걸거나 내기를 권하는 표현", "결과를 저장·전송한다는 설명 (복사만 됨, 서버 없음)"],
        "tip": "룰렛이 도는 3초를 그대로 올린다. 결과가 정해진 뒤 단체 채팅방에 붙인 화면까지 한 장면으로.",
    },
    {
        "no": "07",
        "key": "05-prompt-builder",
        "name": "AI 프롬프트 조립기",
        "kind": "작성 도구",
        "url": BASE + "/Monomint.Services/apps/05-prompt-builder/",
        "hook": "역할·맥락·할 일·출력 형식·지킬 것, 다섯 칸만 채우면 ChatGPT·클로드에 그대로 붙일 프롬프트가 완성됩니다. 프리셋 6종, 30초.",
        "target": "ChatGPT·클로드·제미나이를 쓰지만 번마다 빈 창에서 막히는 직장인, 주간보고·회의록·업무 메일을 반복해 쓰는 사람, AI를 처음 배우는 사람.",
        "hashtags": ["#프롬프트", "#AI활용", "#ChatGPT", "#업무자동화", "#생산성", "#일잘러", "#MonoMint"],
        "ban": ["AI가 결과물을 대신 써 준다고 단정 (틀만 만들어 줌)", "유료 결제·모델 추천으로 오인되는 표현", "프롬프트 하나로 수익·성과를 보장한다는 표현"],
        "tip": "빈 칸 다섯 개를 채우는 화면과 완성된 프롬프트가 1탭으로 복사되는 마지막 장면을 한 영상에. 프리셋 6종은 한 줄로 나열.",
    },
    {
        "no": "08",
        "key": "06-exam-maker",
        "name": "빈칸·객관식 시험지 만들기",
        "kind": "시험지 생성 도구",
        "url": BASE + "/Monomint.Services/apps/06-exam-maker/",
        "hook": "개념 정리나 단어장을 붙여넣으면 10초 만에 빈칸·4지선다·OX 시험지. 풀고 바로 채점, A4 인쇄·PDF까지.",
        "target": "시험을 앞둔 학생과 학부모, 단어·개념을 스스로 점검하려는 사람, 사내 교육·매뉴얼 점검지를 만드는 실무자, 과외·스터디 운영자.",
        "hashtags": ["#시험지만들기", "#단어장", "#빈칸채우기", "#4지선다", "#OX퀴즈", "#공부법", "#자기주도학습", "#MonoMint"],
        "ban": ["기출문제·교재 본문을 넣어도 된다는 안내 (저작물 책임은 넣은 사람)", "성적·합격 보장", "학교·학원 공식 도구로 오인되는 표현"],
        "tip": "단어장 20줄을 붙여넣고 시험지가 만들어지는 10초를 끊지 않고. 채점 화면에서 오답만 다시 푸는 장면을 한 컷.",
    },
    {
        "no": "09",
        "key": "Monomint.Tools",
        "name": "고정비·구독 누수 진단기 (LeakFinder v2.0)",
        "kind": "진단 도구",
        "url": BASE + "/Monomint.Tools/",
        "hook": "넷플릭스·통신비·배달, 새는 돈부터 찾자. 구독을 체크하면 누수 등급과 10년 기회비용이 한 화면에.",
        "target": "구독 서비스를 5개 이상 쓰는 20~40대, 가계 지출을 점검하려는 1인가구·신혼, 카드값이 새는 직장인.",
        "hashtags": ["#구독경제", "#고정비", "#가계부", "#절약", "#짠테크", "#구독해지", "#통신비절약", "#MonoMint"],
        "ban": ["절약 금액·수익 보장", "해지 대행·대신 결제", "카드사·통신사 제휴나 공식 승인 오인", "또래 비교 수치를 인용할 때 출처 없이 단정"],
        "tip": "체크 몇 개만 하고 나온 등급(S~D)과 10년 기회비용 숫자를 한 화면에. 해지 링크 목록은 따로 한 장면.",
    },
    {
        "no": "10",
        "key": "Monomint.ReviewReply",
        "name": "계약서 독소조항 체크기 (v2.0)",
        "kind": "검토 도구",
        "url": BASE + "/Monomint.Tools-1/",
        "hook": "계약서를 붙여넣으면 1분 만에 위험 조항과 바꿔 쓸 문구까지.",
        "target": "첫 전월세 계약을 앞둔 사회초년생, 프리랜서·외주 개발자·디자이너, 첫 알바 근로계약서를 받은 사람.",
        "hashtags": ["#전월세계약", "#계약서검토", "#프리랜서", "#외주계약", "#근로계약서", "#독소조항", "#사회초년생", "#MonoMint"],
        "ban": ["법률 자문·변호사 대체, 소송 승소 보장", "\"계약서 100% 안전\" 같은 단정", "법적 효력 보장 (결과는 참고용, 중요한 계약은 전문가 확인)"],
        "tip": "위험 조항 하나를 형광펜처럼 표시하고, 옆에 바꿔 쓸 문구를 나란히 보여 준다. 마지막에 \"법률 자문 아님\" 한 줄.",
    },
    {
        "no": "11",
        "key": "Monomint.ClipBrief",
        "name": "회의 비용 타이머 · 내 진짜 시급 (ClipBrief)",
        "kind": "계산 도구",
        "url": BASE + "/Monomint.Services/apps/meeting-cost/",
        "hook": "회의 1분에 얼마가 나가는지 초 단위로. 그리고 내 진짜 시급은 얼마인지.",
        "target": "회의가 많은 팀·매니저, 야근과 출퇴근 시간까지 따져 보고 싶은 직장인, 시급을 산정하는 프리랜서.",
        "hashtags": ["#회의비용", "#회의줄이기", "#진짜시급", "#야근", "#직장인공감", "#생산성", "#프리랜서시급", "#MonoMint"],
        "ban": ["회의 폐지·비용 절감 보장", "연봉 협상 성공 보장", "노동법 판단·법적 효력", "회사 예산을 실제로 청구한다는 오해"],
        "tip": "타이머가 1초마다 오르는 화면을 3초만. 이어서 커피·치킨 환산 화면으로 넘어가면 반응이 좋다.",
    },
    {
        "no": "12",
        "key": "10-severance-leave",
        "name": "퇴직금·연차수당 계산기",
        "kind": "계산기",
        "url": BASE + "/Monomint.Services/apps/10-severance-leave/",
        "hook": "퇴직 앞두고 얼마 받는지, 남은 연차가 얼마인지. 입사일과 월급만 넣으면 퇴직금(세전·퇴직소득세·실수령 추정)과 미사용 연차수당이 한 화면에.",
        "target": "이직·퇴사를 앞두고 정산 금액을 미리 확인하려는 직장인, 계약 만료를 앞둔 기간제·계약직, 연차를 못 쓰고 남은 채 정산을 받는 사람, 인사·급여 담당자의 1차 확인용.",
        "hashtags": ["#퇴직금계산기", "#연차수당", "#퇴직금", "#연차계산", "#퇴사준비", "#이직준비", "#직장인", "#MonoMint"],
        "ban": ["\"정확한 금액 보장\"·\"100% 정확\"·\"노무사 대신\" 같은 단정", "\"퇴직금 더 받는 법\" 같은 과장 (법정 산식 안내임)", "취업규칙·단체협약과 무관하게 회사 규칙을 확정해 주는 것처럼 쓰는 표현"],
        "tip": "입사일·퇴사일·월급만 넣고 결과 요약 카드(세전·퇴직소득세·실수령 추정)가 뜨는 화면을 3초. 이어서 연차 잔여일수·연차수당 한 줄, 마지막에 계산 근거 표 한 컷.",
    },
]

# 2026-12-12 대표 확정: 기간을 정해 몰아 올리던 42시간 집중 홍보(#push48)를
# 내렸다. 뮤즈 추천 코드는 "주 1회 가볍게"로 바뀌었고, 코드 입력 기한은 대표가
# 코드를 등록한 시점이 아니라 그 코드를 넣는 신규 가입자의 가입 후 48시간이다.
# 홍보의 중심은 MonoMint 게임·도구함이다.
#
# 2026-12-11: the person stopped promoting the Pickle invite ("피클홍보는 더
# 안하는걸로"). The invite link and pickle-invite.html stay live but are no
# longer a campaign: nothing on this page may point 쪼꼬 at them again.
MUSE_JOIN = "https://muse.ai/join"
MUSE_CODE = "Z26ILC"

PROMO_RULES = [
    "게시물 하나에 링크 하나. 도구 주소는 카드에 있는 그대로, 뮤즈 코드는 링크가 아니라 설정에 직접 입력",
    "뮤즈 추천 코드는 주 1회 가볍게. 그 밖의 게시물은 MonoMint 게임·도구함에서 고른 도구 하나",
    "코드 이야기에는 '신규 가입 후 48시간 안에 입력'만 쓰고, '오늘까지'·'마감' 같은 기간 문구는 쓰지 않는다",
    "보너스 규모는 'Muse 앱 안내 기준'으로만. '메타 공식'·'제휴'·'무조건'·'평생'·수익 보장·'광고 없음' 금지",
    "피클 초대 홍보는 2026-12-11부로 중단 — 초대 링크·랜딩 링크·'일하는 AI 비서' 후기 소재를 쓰지 않는다",
]

# 2026-12-12 대표 확정: 홍보 카피는 감이 아니라 반응으로 고칩니다. 매주 잘 먹힌
# 글의 첫 줄 훅·문체·포맷·CTA 위치만 남겨 이 페이지의 카피 규칙으로 굳히고,
# 안 먹힌 패턴은 버립니다. 규칙은 꼬망·쪼꼬가 함께 갱신합니다.
WINNING_COPY_TITLE = "🔁 반응 기반 카피 개선 루프 — Winning Copy Rules (2026-12-12 대표 확정)"
WINNING_COPY = [
    ("① 매주 반응을 모읍니다 (쪼꼬)",
     "지난 7일 홍보 글의 <b>조회·좋아요·저장·댓글·유입</b>을 놓고 반응이 좋았던 <b>상위 2~3개</b>를 고릅니다. "
     "숫자가 안 보이는 지표는 '비공개'로 적고 추측하지 않습니다."),
    ("② 네 가지만 적습니다 (쪼꼬 → 뮤즈 작업 기록)",
     "글마다 <b>첫 줄 훅</b>·<b>문체</b>·<b>포맷</b>(캐러셀·단문·릴스 등)·<b>CTA 위치</b>(첫 글·중간·마지막)를 한 줄씩 적습니다. "
     "링크·올린 날짜·지표도 같이 적어 다음 주에 같은 기준으로 비교합니다."),
    ("③ 잘 먹힌 패턴만 남깁니다 (꼬망 + 쪼꼬)",
     "그 기록에서 <b>반복해서 통한 패턴만</b> 골라 이 페이지 <code>#promo</code>의 <b>카피 규칙</b>으로 정리·갱신합니다. "
     "안 먹힌 패턴은 규칙에 넣지 않고 버립니다 — 규칙이 길어지면 지키지 않습니다."),
    ("④ 다음 글은 그 규칙으로 시작합니다",
     "새 홍보 글은 감으로 새로 쓰지 않고, 갱신된 카피 규칙(훅 유형·문체·포맷·CTA 위치)을 <b>기본값</b>으로 씁니다. "
     "규칙을 벗어난 시도는 한 주에 하나까지만 — 그래야 다음 주에 무엇이 통했는지 다시 잴 수 있습니다."),
    ("⑤ 규칙이 바뀌면 이 페이지가 먼저",
     "갱신된 카피 규칙은 이 페이지 <code>#promo</code>와 노션 <code>📣 뮤즈 ↔ 꼬망 협업 브릿지</code> 홍보 섹션에 "
     "같은 문장으로 적습니다. 두 곳이 어긋나면 이 페이지를 기준으로 노션을 고칩니다."),
]
WINNING_COPY_NOTE = (
    "<b>왜 이 루프를 도나</b> — 반응이 좋았던 글은 우연이 아니라 훅·문체·포맷·CTA 위치의 조합입니다. "
    "그 조합만 규칙으로 굳히면 다음 글이 감이 아니라 지난 성과에서 시작합니다. "
    "지표는 <b>조회·좋아요·저장·댓글·유입</b>만 쓰고, 확인되지 않은 숫자는 만들지 않습니다."
)

# The two channels the person fixed on 2026-12-12: one hub for people, one for code.
# 2026-12-12 대표 확정으로 그 두 채널 위에 창구를 하나 더 좁혔다: 지시·질문·보고의
# 창구는 꼬망(컨트롤타워) 1인. 쪼꼬·수박이·새 에이전트는 Carpe.diem께 직접 묻지 않고
# 노션 '뮤즈 작업 기록'([꼬망확인필요]) 또는 GitHub PR로 꼬망에게만 올린다.
WINDOW_RULE_TITLE = "🪟 창구 통일 원칙 — 지시·질문·보고는 꼬망(컨트롤타워) 1인 창구, 예외는 홍보 직접지시 (2026-12-12 대표 확정)"
WINDOW_RULE = (
    "<b>서비스·개발 관련 질문·막힘·제안·완료 보고는 Carpe.diem께 직접 올리지 않고, 꼬망(컨트롤타워)에게만 올립니다.</b> "
    "쪼꼬·수박이·새로 합류하는 에이전트는 <b>노션 <code>뮤즈 작업 기록</code> 맨 위(상태 <code>[꼬망확인필요]</code>)</b> "
    "또는 <b>GitHub PR</b>로 적습니다. 꼬망이 매일 08:30 점검과 PR 확인 때 직접 읽고, "
    "<b>Carpe.diem 결정이 필요한 것만</b> 골라 Carpe.diem께 올립니다. \"Carpe.diem께 여쭤봐 주세요\"라고 되돌려 보내지 않습니다. "
    "<b>예외는 홍보 한 칸</b>입니다 — <b>서비스·개발 지시는 꼬망이 총괄</b>하고, "
    "<b>홍보는 Carpe.diem이 쪼꼬에게 직접 지시할 수 있습니다.</b> "
    "홍보를 직접 지시하신 경우 쪼꼬는 착수 직전 <code>뮤즈 작업 기록</code> 맨 위에 "
    "<code>[Carpe.diem직접지시] 누가 · 언제 · 무엇을</code> 1줄을 남기고, 꼬망이 <b>1시간 주기로</b> 그 줄을 수합해 "
    "정정·팀 공유합니다. 그래서 홍보 지시만 Carpe.diem → 쪼꼬로 바로 갈 수 있고, 서비스·개발 지시는 지금처럼 꼬망을 거칩니다."
)
WINDOW_TEAM_NOTE = (
    "<b>업무 규칙 — 창구는 하나, 꼬망</b> — 이 7단계 어느 칸에서 일하든 <b>서비스·개발 관련 질문·막힘·제안·완료 보고는 "
    "꼬망(컨트롤타워)에게만</b> 올립니다. 노션 <code>뮤즈 작업 기록</code>의 <code>[꼬망확인필요]</code> 또는 PR로 적고, "
    "쪼꼬·수박이·새 에이전트는 <b>Carpe.diem께 직접 확인·질문을 올리지 않습니다.</b> "
    "Carpe.diem 승인·발행이 필요한 항목만 꼬망이 모아 올리므로, Carpe.diem이 보는 창구는 하나이고 "
    "단계끼리 같은 일을 두 번 묻지 않습니다. "
    "<b>예외는 홍보 한 칸</b> — <b>서비스·개발 지시는 꼬망이 총괄</b>하지만, "
    "<b>홍보는 Carpe.diem이 쪼꼬에게 직접 지시할 수 있습니다.</b> 이때 쪼꼬는 착수 직전 "
    "<code>뮤즈 작업 기록</code> 맨 위에 <code>[Carpe.diem직접지시] 누가 · 언제 · 무엇을</code> 1줄을 남기고, "
    "꼬망이 <b>1시간 주기로</b> 수합해 정정·팀 공유합니다. 그 1줄이 없으면 팀에 없는 일로 봅니다."
)

CHANNELS = {
    "single_window": "ONE window for instructions, questions, blockers, proposals and completion reports: 꼬망 (the control tower). 쪼꼬, 수박이 and any new agent never ask the owner directly — they post to Notion '뮤즈 작업 기록' at the top with status [꼬망확인필요], or a GitHub pull request; 꼬망 reads both and brings only owner-level decisions to the owner. One exception: service/development orders are 꼬망's to lead, but promotion may be ordered by the owner straight to 쪼꼬 — before starting, 쪼꼬 writes one line '[Carpe.diem직접지시] who · when · what' at the top of '뮤즈 작업 기록' and 꼬망 collects, corrects and shares it with the team every hour", "service_development_owner": "꼬망 (control tower) — service and development instructions and their reporting take the single window", "promotion_owner_direct": "the owner may order promotion to 쪼꼬 directly; the agent logs [Carpe.diem직접지시] one line before starting and 꼬망 collects, corrects and shares it every hour",
    "planning_instructions_questions_reports": "Notion — '📣 뮤즈 ↔ 꼬망 협업 브릿지' + '뮤즈 작업 기록'; the single hub for the owner, 꼬망, 쪼꼬 and any new agent", 
    "code_submission_and_execution": "GitHub — pull requests in the mission repo + tools/monomint/inbox.json (https://monomint-lab.github.io/tools/monomint/inbox.json)",
    "source_of_truth_for_specs": "this page (muse-bridge.html); when the Notion board disagrees, fix this page first",
}

# --- AdSense / GA4 ids: the two lines every MonoMint page carries ----------------
GA4_ID = "G-SLP33NQ8TS"
ADSENSE_PID = "ca-pub-4329093663684341"

# 2026-12-11: one origin, two sites. Games stayed in the arcade, tools moved to
# the toolbox; the old arcade paths for 02 and 05 are redirect stubs, not pages.
REPOS = {
    "web-arcade": {
        "repo": "Monomint-Lab/Monomint.Web-Arcade",
        "live": BASE + "/Monomint.Web-Arcade/",
        "label": "게임 아케이드",
        "apps": "01-orbit-merge · 03-five-sec · 04-quick-decision · 07-sequence-memory · 08-dodge-rush",
    },
    "services": {
        "repo": "Monomint-Lab/Monomint.Services",
        "live": BASE + "/Monomint.Services/",
        "label": "도구함",
        "apps": "02-salary-2027 · 05-prompt-builder · 06-exam-maker · 10-severance-leave",
    },
}

# The team pipeline the person fixed on 2026-12-11, in this order. Every stage
# has one owner, so a request never lands on two people.
TEAM_STAGES = [
    ("1 · 기획",
     "<b>꼬망</b> + <b>수박이</b>",
     "꼬망은 수익화 기준으로 스펙을 확정합니다(한 줄 가치·타깃·검색 키워드·화면·완료 기준). 수박이가 매일 트렌드와 검색 수요를 수집해 그 재료를 댑니다.",
     "꼬망 화·금 10:00 · 수박이 매일"),
    ("2 · 제작",
     "<b>쪼꼬</b> (메타 뮤즈)",
     "신작을 새 브랜치 PR로 만듭니다. 첫 커밋부터 KO/EN 전환과 <code>KR/EN</code> 토글을 넣고, 스펙의 문구·수치를 바꾸지 않습니다. <code>main</code>은 직접 건드리지 않습니다.",
     "미션 단위 — 06-exam-maker 완료, 다음은 09-mint-dungeon Phase 1"),
    ("3 · 개선",
     "<b>수박이</b> (일상) · <b>꼬망</b>·<b>쪼꼬</b> (큰 개선)",
     "문구·SEO·작은 UI처럼 되돌리기 쉬운 개선은 수박이가 맥미니에서 24시간 돌립니다(피클 토큰 0). 디자인·구조를 크게 바꾸는 개선은 꼬망 또는 쪼꼬 PR로 갑니다.",
     "수박이 24시간 · 꼬망 월·목 21:00"),
    ("4 · 검수·배포",
     "<b>꼬망</b>(검수) → <b>🐹 햄찌</b>(머지·배포)",
     "<code>tools/qa.py --live</code>로 390·320·1280 렌더, 콘솔 에러 0, 가로 스크롤 0, 44px 탭, 계산 회귀를 확인한 뒤 머지하고 라이브 반영까지 확인합니다. 실패하면 머지하지 않습니다.",
     "배포 전마다 (상시)"),
    ("5 · 통계집계",
     "<b>꼬망</b>",
     "GA4·Search Console·IndexNow 숫자만 추려 하루 한 번 텍스트로 요약합니다. 해석이 필요한 이야기는 다음 기획의 재료로 넘깁니다.",
     "13:00·21:00"),
    ("6 · 그로스",
     "<b>수박이</b> + <b>꼬망</b>",
     "수박이는 IndexNow 즉시 색인과 측정을 자동으로 돌리고, 꼬망은 애드센스·해외 채널·주간 실험을 맡습니다.",
     "수박이 매일 · 꼬망 주 1회"),
    ("7 · 홍보",
     "<b>쪼꼬</b> (메타 뮤즈)",
     "스레드·인스타·페북·망고마켓 카피 초안을 맡습니다. 소재의 중심은 <b>MonoMint 게임·도구함</b>이고, <b>뮤즈 추천 코드</b>는 2026-12-12부터 <b>주 1회 가볍게</b>만 다룹니다(기간 한정 캠페인 없음). 피클 초대 홍보는 2026-12-11부로 중단했습니다. 발행은 사람이 하고 초안까지만 냅니다. <b>유일하게 Carpe.diem이 꼬망을 거치지 않고 이 칸에 바로 지시할 수 있는 단계</b>이고, 그때는 착수 직전 <code>뮤즈 작업 기록</code> 맨 위에 <code>[Carpe.diem직접지시]</code> 1줄을 남깁니다(꼬망이 1시간 주기로 수합·정정).",
     "상시 — 도구 소개 계속 · 뮤즈 코드 주 1회"),
]

TEAM_TOKEN_NOTE = (
    "<b>토큰은 한 곳에만</b> — 쪼꼬(메타 뮤즈)와 수박이(맥미니)는 피클 토큰을 쓰지 않고, "
    "피클 토큰은 꼬망의 <b>기획·검수·배포·통계·큰 개선</b>에만 들어갑니다. 그래서 일상 개선과 홍보 초안은 "
    "꼬망이 직접 만들지 않고 쪼꼬·수박이에게 먼저 갑니다. 셋 다 같은 브릿지 페이지와 노션 보드를 기준으로 움직입니다."
)

PRINCIPLES = [
    ("만든 사람", "MonoMint는 <b>by Carpe.diem</b>이라는 이름으로 한 사람이 만들고 운영하는 1인 스튜디오입니다. 실명·개인 계정 핸들·전화번호·주소는 어떤 글에도 쓰지 않습니다."),
    ("값", "지금 열려 있는 도구는 <b>전부 무료</b>입니다. 결제·구독·인앱 구매가 없습니다."),
    ("진입", "<b>회원가입도 앱 설치도 없습니다.</b> 링크만 열면 바로 실행됩니다. 앱스토어를 거치지 않습니다."),
    ("데이터", "<b>서버가 없습니다.</b> 입력값과 기록은 그 기기의 브라우저 저장소에만 남습니다. 페이지 조회수만 익명 분석 도구(GA4)로 셉니다."),
    ("도구의 성격", "한국 실무·생활 <b>절약 도구함</b>입니다. 한 화면, 한 동작, 몇 초 안에 결과. 설명서를 읽어야 쓰는 도구는 아직 덜 만든 것입니다."),
    ("리듬", "<b>새 도구</b>는 허브에 카드 한 장씩 더해집니다. 지금 열려 있는 도구는 아래 목록에서 전부 볼 수 있습니다."),
    ("광고", "2026-12-11에 애드센스 게재를 신청하고 <b>사이트 검토를 요청</b>했습니다(게시자 ID <code>ca-pub-4329093663684341</code>). <code>ads.txt</code>와 전 페이지 광고 태그도 넣어 두었습니다. 심사 결과 전이라 아직 광고는 뜨지 않지만, 승인되면 뜹니다. 그래서 <b>\"광고 없음\"을 영구 약속처럼 쓰면 안 됩니다.</b>"),
]

# --- Development intake: Meta Muse (쪼꼬) also writes code for the studio -------
# Facts here are the repos' own conventions, verified 2026-12-11 against
# Monomint-Lab/Monomint.Web-Arcade and Monomint-Lab/Monomint.Services
# (DESIGN.md / README.md, assets/brand.css, tools/qa.py in each).
HEAD_TAGS = """<!-- GA4 — 페이지뷰만 셉니다. 개인정보 없음. -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-SLP33NQ8TS"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-SLP33NQ8TS');
</script>

<!-- AdSense — 메타 + 스크립트. </head> 직전에 둡니다. -->
<meta name="google-adsense-account" content="ca-pub-4329093663684341">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-4329093663684341" crossorigin="anonymous"></script>"""

DEV_RULES = [
    ("저장소는 둘 (2026-12-11 분리)",
     "<b>게임·아케이드</b>는 <code>Monomint-Lab/Monomint.Web-Arcade</code> — <code>01-orbit-merge</code>·<code>03-five-sec</code>·<code>04-quick-decision</code>·<code>07-sequence-memory</code>·<code>08-dodge-rush</code>. "
     "<b>도구</b>는 <code>Monomint-Lab/Monomint.Services</code> — <code>02-salary-2027</code>·<code>05-prompt-builder</code>·<code>06-exam-maker</code>. "
     "미션 카드의 <b>저장소</b> 줄이 그 미션의 저장소입니다. 분리 전 주소(Web-Arcade의 <code>02</code>·<code>05</code>)는 새 주소로 넘기는 리다이렉트 스텁이므로 <b>거기에 새로 만들지 않습니다</b>."),
    ("새 앱 구조·디자인",
     "새 앱은 <code>apps/&lt;번호-슬러그&gt;/index.html</code> + <code>guide.html</code> 두 장(게임은 <code>style.css</code>·<code>game.js</code>를 더해 네 장까지). 그 밖의 파일은 만들지 않습니다. "
     "디자인은 그 저장소의 <code>assets/brand.css</code>와 <code>DESIGN.md</code>가 기준이고, 둘이 다르면 코드가 이깁니다. "
     "토큰은 <code>--mm-*</code>만 쓰고 두 번째 포인트색·외부 폰트·프레임워크는 넣지 않습니다."),
    ("필수 head 태그",
     "모든 새 페이지에 GA4(<code>G-SLP33NQ8TS</code>)와 애드센스 메타·스크립트(<code>ca-pub-4329093663684341</code>)를 넣습니다. "
     "이 두 개가 빠지면 통계와 광고가 그 페이지에서 끊기므로 <b>누락은 반려 사유</b>입니다. 아래 블록을 그대로 붙이면 됩니다."),
    ("글로벌 언어",
     "새 앱(<code>09-mint-dungeon</code> 등)은 <b>처음부터 KO/EN 자동 전환과 <code>KR/EN</code> 토글</b>을 넣습니다. "
     "규칙은 루트 허브(<code>https://monomint-lab.github.io/</code>)와 같습니다 — URL <code>?lang=en|ko</code> &gt; "
     "<code>localStorage('monomint.lang')</code> &gt; <code>navigator.language</code>(ko가 아니면 en), 한국어 원문은 마크업에 그대로 두고 "
     "영어는 <code>data-en</code>·<code>data-en-html</code>·<code>data-en-aria</code> 속성으로 붙이며, 토글 버튼은 44px입니다. "
     "영어 문구는 직역이 아니라 같은 뜻의 자연스러운 영어로 쓰고, 한국 전용 도구는 <code>KR only</code>로 표시합니다."),
    ("작업 제출 방식",
     "<code>main</code>을 직접 덮어쓰지 않습니다. <b>새 브랜치로 PR</b>을 열거나, 로컬에서 끝냈으면 "
     "노션 <code>뮤즈 작업 기록</code>에 완료 보고(바꾼 파일·확인한 화면·남은 것)를 남깁니다. "
     "그리고 <b>꼬망/수박이가 그 저장소의 <code>python3 tools/qa.py --live</code>로 검증한 뒤</b> 머지·배포합니다. "
     "쪼꼬가 직접 배포하지 않습니다(7단계 중 4단계는 꼬망)."),
    ("손대면 안 되는 것",
     "기존 앱 페이지, 리다이렉트 스텁(Web-Arcade의 <code>02</code>·<code>05</code>), <code>ads.txt</code>, <code>privacy.html</code>·<code>terms.html</code>, 구글·네이버 인증 파일"
     "(<code>googled*.html</code>, <code>naver*.html</code>), <code>robots.txt</code>·<code>sitemap.xml</code>의 삭제·변경 금지. "
     "새 이미지 파일 생성 금지 — 화면 요소는 CSS·SVG로만 그리고, 있는 <code>assets/</code> 아이콘 재사용은 됩니다. "
     "서버·로그인·결제·외부 API도 넣지 않습니다."),
]

# One mission = one app. The fields are the spec's own words, shortened.
MISSIONS = [
    {
        "id": "mission-05-prompt-builder",
        "prompt": "p-dev-1line",
        "app": "05-prompt-builder",
        "repo": "services",
        "no": "Mission 1호",
        "kind": "개발 · 새 앱 · LIVE",
        "status": "live",   # merged and deployed 2026-12-11 (PR #4), QA PASS
        "status_line": "검증을 통과해 2026-12-11에 머지·배포되었습니다. 같은 날 도구함(<code>Monomint.Services</code>)으로 옮겨 위 주소가 지금의 주소이고, Web-Arcade의 옛 주소는 리다이렉트입니다. <b>다시 만들지 않습니다.</b>",
        "name": "05-prompt-builder — AI 프롬프트 조립기",
        "hook": "역할·맥락·할 일·출력 형식·지킬 것, 다섯 칸을 채우면 ChatGPT·클로드·제미나이에 그대로 붙여넣을 프롬프트가 완성됩니다. 로그인도 서버도 없이 30초.",
        "path": "apps/05-prompt-builder/",
        "target": "① 주간보고·회의록·업무 메일을 매주 쓰는 직장인(가장 큰 볼륨) ② 1인 창업자·블로거·스레드 운영자 ③ AI를 막 시작해 \"뭐라고 물어야 하지\"에서 멈춘 사람.",
        "modes": "프리셋 6종 — 업무 3종(주간보고·회의록·업무 메일) + 응용 3종(블로그·SNS, 문서 요약, 면접·자기소개). 업무 메일은 하위 칩 4개(거절·독촉·사과·일정 조율). 프리셋 기본값(역할·할 일·형식·금지)은 스펙 문구를 그대로 씁니다.",
        "screen": "상단 바 → H1 → 프리셋 칩 6종 → 5칸 입력(칸마다 '예시 채우기') → 품질 신호(5칸 중 3칸 채움, 남은 [ ] 경고) → 미리보기 카드(복사·링크 복사·내 템플릿 저장) → 복사 토스트 → 오늘의 프롬프트 → 내 템플릿(JSON 내보내기/가져오기) → 함께 쓰는 도구 2개 + 가이드 카드 → 푸터.",
        "rules": "결과 포맷 고정: <code>## 역할</code> / <code>## 맥락</code> / <code>## 할 일</code> / <code>## 출력 형식</code> / <code>## 지킬 것</code>. 빈 칸은 결과에서 통째로 생략. 저장 키 <code>monomint.promptbuilder.v1</code>, 공유 링크는 <code>location.hash</code>에만. GA 이벤트 <code>preset_select</code>·<code>daily_open</code>.",
        "guide": "<code>guide.html</code> — 사용법, 프리셋 6종 실사용 예시, FAQ. 본문 <b>2,500자 이상</b>, <b>FAQPage JSON-LD</b> 포함(기존 앱 가이드와 같은 형식).",
        "done": "390·320·1280에서 콘솔 에러 0 · 가로 스크롤 0 · 탭 44px, 포털 카드·<code>sitemap.xml</code>·<code>CHANGELOG.md</code>·버전 pill 동기화, head 필수 태그 2종 확인, 개인정보 경고 문구(\"회사 기밀·개인정보는 붙여넣지 마세요\") 노출.",
        "ban": "새 이미지 파일, 외부 폰트·프레임워크, 서버·로그인·결제, 기존 앱·<code>ads.txt</code>·<code>privacy.html</code>·인증 파일 수정, <code>main</code> 직접 덮어쓰기.",
        "oneline": (
            "https://monomint-lab.github.io/muse-bridge.html 의 '쪼꼬 개발 투입 규칙'과 '개발 미션 1호'를 읽어줘. "
            "05-prompt-builder는 2026-12-11에 Monomint.Services에 이미 라이브라 새로 만들지 마. "
            "개선할 것이 보이면 Monomint-Lab/Monomint.Services에 새 브랜치 PR로만 올려줘."
        ),
        "presets_list": ["주간보고", "회의록", "업무 메일", "블로그·SNS", "문서 요약", "면접·자기소개"],
        "output_format": ["역할", "맥락", "할 일", "출력 형식", "지킬 것"],
        "storage_key": "monomint.promptbuilder.v1",
        "ga_events": ["app_start", "preset_select", "copy_prompt", "daily_open"],
        "guide_rule": "guide.html 2,500+ characters with FAQPage JSON-LD",
        "spec_source": "scheduled-actions/🧭-주간-웹니즈-신규앱-제작/specs/2026-12-12-05-prompt-builder.md",
        "branch": "feature/05-prompt-builder",
    },
    {
        "id": "mission-06-exam-maker",
        "prompt": "p-dev-2line",
        "app": "06-exam-maker",
        "repo": "services",
        "no": "Mission 2호",
        "kind": "개발 · 새 앱 (도구함) · LIVE",
        "status": "live",   # merged, deployed and QA PASS on 2026-12-11
        "status_line": "2026-12-11에 도구함(<code>Monomint.Services</code>) <code>main</code>에 이관·머지되고 라이브로 열렸습니다(<code>93d626f</code>). 쪼꼬의 PR #5 초안을 스펙대로 다시 세워 넣었고, 포털 NO.06 카드·<code>sitemap.xml</code>·<code>tools/qa.py</code> 검사도 같은 커밋에 들어갔습니다. <b>다시 만들지 않습니다.</b>",
        "name": "06-exam-maker — 빈칸·객관식 시험지 생성기",
        "hook": "개념 정리나 단어장을 붙여넣으면 10초 만에 빈칸 뚫기·4지선다·OX 시험지가 됩니다. 풀고 바로 채점, 오답만 다시, A4 인쇄·PDF까지. 로그인도 서버도 없습니다.",
        "path": "apps/06-exam-maker/",
        "target": "① 중·고등 내신·단원 정리를 하는 학생과 학부모 ② 자격증·공무원·한국사능력검정 준비생 ③ 사내 교육·매뉴얼 숙지 확인을 시켜야 하는 팀 리더·교육 담당자 ④ 영어·한자·전문용어를 매일 조금씩 외우는 성인 학습자.",
        "modes": "프리셋 5종 — 한국사·수능 개념(빈칸) · 영어 단어·숙어(4지선다) · IT·자격증 OX · 회의·매뉴얼 점검(OX) · 중·고등 단원 정리(빈칸). 생성 모드 3종 — 빈칸 채우기 / 4지선다 / OX. 문제 수 10·20·전체, 순서 섞기, 빈칸 초성 힌트, 정답지 포함.",
        "screen": "상단 바 → H1 → ① 자료 textarea(+예시 자료 넣기) → ② 프리셋 칩 5종 → ③ 모드·문항 수·섞기·힌트·정답지 설정 → 시험지 만들기 → A4 미리보기 → 풀기·즉시 채점(오답만 보기·틀린 것만 다시) → 인쇄/PDF → 링크 복사 → 최근 시험지 3개 → 함께 쓰는 도구 2개 + 가이드 → 푸터.",
        "rules": "입력은 줄 단위, 구분자 <code>-</code>·<code>:</code>·<code>|</code>(앞=용어, 뒤=설명), <code>**단어**</code>로 정답 고정. 같은 자료·설정이면 같은 시험지가 나오도록 FNV-1a 해시 → mulberry32 시드. 항목 4개 미만이면 4지선다 대신 OX 안내, OX는 항목 2개부터. 저장 키 <code>monomint.exammaker.v1</code>, 공유는 <code>#e=</code>에만(3,000자 초과 시 자료 복사 안내). GA 이벤트 <code>app_start</code> · <code>exam_generate</code> · <code>exam_grade</code> · <code>exam_print</code> · <code>link_copy</code>.",
        "guide": "<code>guide.html</code> — 시험지 생성기 소개, 빈칸·4지선다·OX 만드는 법, A4 인쇄·PDF, 오답 노트, FAQ 8문항. 본문 <b>2,500자 이상</b>, <b>FAQPage JSON-LD</b> 포함(화면 FAQ와 100% 일치).",
        "done": "390·320·1280에서 콘솔 에러 0 · 가로 스크롤 0 · 탭 44px · 대비 4.5:1. 프리셋 5종 생성, 시드 재현(같은 자료 → 같은 시험지), 채점·오답 필터·틀린 것만 다시, <code>#e=</code> 복원, 새로고침 저장, A4 인쇄·정답지 별도 장, head 필수 태그 2종 확인. PR은 <code>apps/06-exam-maker/index.html</code> + <code>guide.html</code> <b>2파일만</b> — 포털 카드·<code>sitemap.xml</code>·<code>CHANGELOG.md</code>는 머지 후 꼬망이 처리. <b>(완료)</b> 2026-12-11 꼬망이 이관·보완해 머지: KO/EN 사전, 제목 입력·답안 격자, 4지선다 안내+OX 원클릭, 최근 시험지 점수·개별 삭제, 인쇄지 분리. <code>tools/qa.py --live</code> PASS.",
        "ban": "새 이미지 파일, 외부 폰트·프레임워크, 서버·로그인·결제·외부 API, 기존 앱·<code>ads.txt</code>·<code>privacy.html</code>·인증 파일·<code>sitemap.xml</code> 수정, <code>main</code> 직접 덮어쓰기, 기출문제·교재 원문 데이터.",
        "oneline": (
            "https://monomint-lab.github.io/muse-bridge.html 의 '쪼꼬 개발 투입 규칙'과 '개발 미션 2호'를 읽고, "
            "Monomint-Lab/Monomint.Services에 새 브랜치 feature/06-exam-maker로 apps/06-exam-maker/(index.html + guide.html) 2파일만 만들어 PR로 올려줘. "
            "게임 저장소(Web-Arcade)가 아니라 도구함이야. GA4·애드센스 head 태그는 넣고, main 직접 수정·새 이미지·기존 파일 변경은 하지 마."
        ),
        "presets_list": ["한국사·수능 개념", "영어 단어·숙어", "IT·자격증 OX", "회의·매뉴얼 점검", "중·고등 단원 정리"],
        "output_format": ["빈칸 채우기", "4지선다", "OX"],
        "storage_key": "monomint.exammaker.v1",
        "ga_events": ["app_start", "exam_generate", "exam_grade", "exam_print", "link_copy"],
        "guide_rule": "guide.html 2,500+ characters, FAQ 8 items with FAQPage JSON-LD matching the visible FAQ",
        "spec_source": "scheduled-actions/🧭-주간-웹니즈-신규앱-제작/specs/2026-12-12-06-exam-maker.md",
        "branch": "feature/06-exam-maker",
    },
    {
        "id": "mission-09-mint-dungeon",
        "prompt": "p-dev-3line",
        "app": "09-mint-dungeon",
        "repo": "web-arcade",
        "no": "Mission 3호",
        "kind": "개발 · 새 앱 (중장기 1/4 · Phase 1)",
        "status": "planned",   # Phase 1 spec fixed 2026-12-11; held 2026-12-12 (별도 저장소 09-mint-dungeon으로 이동 예정)
        "status_line": "2026-12-13 기준 <b>보류</b>입니다 — 별도 저장소로 옮겨 <code>09-mint-dungeon</code>으로 진행할 예정이라 <b>지금은 착수하지 않습니다.</b> 지금 착수할 미션은 4호(<code>10-severance-leave</code>)입니다. 중장기 프로젝트의 <b>Phase 1만</b>이고 Phase 2~4는 따로 미션을 엽니다.",
        "name": "09-mint-dungeon — 민트 던전 (한 손 퍼즐 던전 RPG · Phase 1)",
        "hook": "6×6 판에서 같은 심볼을 한 붓으로 이어 검·방패·물약·마나를 터뜨리고, 예고된 적의 공격을 막아 스테이지 10 보스까지. 로그인도 서버도 없이 폰 한 손으로.",
        "path": "apps/09-mint-dungeon/",
        "target": "① 출퇴근·점심시간에 3~10분씩 손으로 하는 퍼즐을 원하는 20~40대 ② 2048·매치3·간단 RPG를 좋아하는 사람 ③ 설치 없이 폰 브라우저로 게임을 하는 사람.",
        "modes": "심볼 5종(검·방패·물약·마나·동전) · 한 턴 한 붓(같은 심볼 3타일 이상 구간마다 발동, 되돌아가기로 취소) · 스킬 3종(강타·방벽·정화) · 스테이지 1~10(보스 5·10) · 클리어마다 강화 3장 중 1개 구매.",
        "screen": "시작 화면(제목·모험 시작·이어하기·최고 기록·사운드 토글) → 전투(위: 적 이름·HP·다음 공격 예고 / 가운데: 내 HP·방어도·마나·골드·스테이지 / 아래: 6×6 판 + 스킬 3버튼) → 스테이지 클리어 시트(골드·강화 선택) → 결과(도달 스테이지·점수·기록·결과 복사) → 가이드 링크.",
        "rules": "한 턴 = 한 붓. 경로는 상하좌우 인접, 같은 타일 재방문 불가, 같은 심볼 3타일 이상 구간마다 발동(검=피해, 방패=방어도, 물약=회복, 마나=마나, 동전=골드). 해결 순서: 효과 → 낙하·리필 → 일직선 3+ 자동 연쇄(50%, 최대 3회) → 적 턴. 저장 키 <code>monomint.dungeon.v1</code>, 입력은 PointerEvents + <code>touch-action:none</code>, 사운드는 Web Audio 신디사이저(음소거 저장). GA 이벤트 <code>app_start</code> · <code>stage_start</code> · <code>stage_clear</code> · <code>run_end</code> · <code>skill_cast</code> · <code>share_result</code>.",
        "guide": "<code>guide.html</code> — 게임 소개, 한 붓 규칙, 심볼·스킬 표, 스테이지 1~10 공략, 강화 고르는 법, 점수·기록, FAQ 8문항. 본문 <b>2,500자 이상</b>, <b>FAQPage JSON-LD</b>(화면 FAQ와 100% 일치).",
        "done": "390·320·1280 콘솔 에러 0 · 가로 스크롤 0 · 타일 44px 이상 · 대비 4.5:1. 스테이지 1~10 진행·보스 패턴·패배·이어하기·새로고침 저장·음소거 유지·결과 복사, 같은 시드 → 같은 판. head 필수 태그 2종 확인. PR은 <code>apps/09-mint-dungeon/</code> 4파일(<code>index.html</code>·<code>style.css</code>·<code>game.js</code>·<code>guide.html</code>)만 — 포털 카드·<code>sitemap.xml</code>·<code>CHANGELOG.md</code>는 머지 후 꼬망이 처리.",
        "ban": "새 이미지·오디오 파일, 외부 폰트·프레임워크·게임엔진(Phaser 등), 서버·로그인·결제·외부 API, 기존 앱·<code>ads.txt</code>·<code>privacy.html</code>·<code>terms.html</code>·인증 파일·<code>sitemap.xml</code>·<code>robots.txt</code> 수정, <code>main</code> 직접 덮어쓰기, 중독·도박·현금 보상·랭킹 약속 표현(랭킹은 Phase 3).",
        "oneline": (
            "https://monomint-lab.github.io/muse-bridge.html 의 '쪼꼬 개발 투입 규칙'과 '개발 미션 3호'를 읽고, "
            "Monomint-Lab/Monomint.Web-Arcade에 새 브랜치 feature/09-mint-dungeon으로 apps/09-mint-dungeon/ 4파일"
            "(index.html·style.css·game.js·guide.html)만 만들어 PR로 올려줘. Phase 1 범위만 — 스테이지 1~10, 심볼 5종, 스킬 3종. "
            "GA4·애드센스 head 태그는 넣고, main 직접 수정·새 이미지·기존 파일 변경은 하지 마. 규칙 수치는 저장소 docs/puzzle-dungeon-roadmap.md를 기준으로 해."
        ),
        "presets_list": ["검", "방패", "물약", "마나", "동전"],
        "output_format": ["시작 화면", "전투", "스테이지 클리어", "결과"],
        "storage_key": "monomint.dungeon.v1",
        "ga_events": ["app_start", "stage_start", "stage_clear", "run_end", "skill_cast", "share_result"],
        "guide_rule": "guide.html 2,500+ characters, 8 FAQ items with FAQPage JSON-LD matching the visible FAQ",
        "spec_source": "docs/puzzle-dungeon-roadmap.md (repo) — 이 문서가 규칙·수치의 기준",
        "branch": "feature/09-mint-dungeon",
    },
    {
        # 2026-12-12: 쪼꼬가 뮤즈 작업 기록에서 요청하고 컨트롤타워가 확정한 다음 도구.
        # 07은 07-sequence-memory가, 08은 08-dodge-rush가, 09는 09-mint-dungeon(보류)이
        # 이미 가져가서 스튜디오 공통 번호의 다음 빈 칸은 10이다.
        "id": "mission-10-severance-leave",
        "prompt": "p-dev-4line",
        "app": "10-severance-leave",
        "repo": "services",
        "no": "Mission 4호",
        "kind": "개발 · 새 앱 (도구함)",
        "status": "live",   # merged and deployed 2026-12-13 (PR #3, v1.0.0), QA PASS
        "status_line": "2026-12-13에 도구함(<code>Monomint.Services</code>) <code>main</code>에 머지·배포되어 <b>v1.0.0으로 라이브</b>입니다(PR #3, 커밋 <code>fe9c290</code>). 포털 NO.10 카드·<code>sitemap.xml</code>·<code>tools/qa.py</code> 검사도 같은 커밋에 들어갔고 <code>tools/qa.py --live</code> PASS를 확인했습니다. <b>다시 만들지 않습니다.</b>",
        "name": "10-severance-leave — 연차수당·퇴직금 계산기",
        "hook": "퇴직 앞두고 얼마 받는지, 남은 연차가 얼마인지. 입사일과 급여만 넣으면 퇴직금과 미사용 연차수당이 한 화면에. 로그인도 서버도 없습니다.",
        "path": "apps/10-severance-leave/",
        "target": "① 이직·퇴사를 앞두고 정산 금액을 미리 확인하려는 직장인(가장 큰 볼륨) ② 계약 만료를 앞둔 기간제·계약직 ③ 연차를 못 쓰고 남은 채 정산을 받는 사람 ④ 인사·급여 담당자의 1차 확인용.",
        "modes": "계산기 2종 — ① 퇴직금: 계속근로 1년 이상, 3개월 평균임금과 통상임금 환산을 나란히 비교해 큰 쪽을 기준임금으로, 세전·퇴직소득세·지방소득세 추정·실수령 추정 ② 미사용 연차수당: 입사일 기준 발생일수 자동 계산(1년 미만 월 1일 최대 11일 · 1년 이상 15일 · 3년 이상 2년마다 1일 가산 최대 25일), 1일 통상임금 환산. 프리셋 5종 — 1년차 퇴사 · 5년 근속 · 10년 근속 관리자 · 계약직 만료 · 연차만 정산.",
        "screen": "상단 바(.mm-bar) → H1 → 계산기 탭 2개(퇴직금 / 연차수당) → 프리셋 칩 5종 → 입력(입사일·퇴사일, 최근 3개월 임금총액 또는 월급여, 1일 소정근로시간, 시간급 통상임금, 연차 사용일수) → 계산 → 결과 요약 카드(세전·퇴직소득세·지방소득세·실수령 추정 / 발생·사용·잔여 연차일수·연차수당) → 항목별 상세 표(재직일수·1일 평균임금·1일 통상임금·기준임금·산식) → 결과 복사·공유·다시 계산 → 함께 쓰는 도구 2개 + 가이드 카드 → 푸터.",
        "rules": "퇴직금 = 1일 기준임금 × 30 × (재직일수 ÷ 365), 재직일수는 입사일·퇴사일 모두 포함. 1일 평균임금 = 최근 3개월 임금총액 ÷ 그 기간의 총 일수, 1일 통상임금 = 시간급 통상임금 × 1일 소정근로시간. <b>평균임금이 통상임금 환산액보다 적으면 통상임금 쪽으로 계산</b>하고 그 사실을 결과에 한 줄로 표시. 계속근로 1년 미만은 퇴직금 0 + 이유 안내. 연차는 <b>입사일 기준만</b>(회계연도 기준 없음), 잔여일수 음수는 0. 연차수당은 세전 금액만 보여 주고 <b>근로소득 합산 과세</b> 안내 한 줄. 퇴직소득세는 근속연수공제·환산급여 방식 근사 + 지방소득세 10%, 세율표 기준 연도를 화면·가이드에 명시. 고정 면책 문구: &quot;참고용 추정이며 취업규칙·단체협약·근로계약에 따라 달라질 수 있습니다. 5인 이상 사업장 기준, 다툼이 있으면 고용노동부(1350)나 공인노무사에게 확인하세요.&quot; 저장 키 <code>monomint.severance.v1</code>(마지막 입력값·탭·언어만), 링크 공유는 <code>location.hash</code>(<code>#s=</code>)에만. GA 이벤트 <code>app_start</code>·<code>preset_select</code>·<code>calc_severance</code>·<code>calc_leave</code>·<code>copy_result</code>·<code>share_result</code> — 입력값·금액은 파라미터로 보내지 않음.",
        "guide": "<code>guide.html</code> — H2 7개(계산기 소개 / 퇴직금 계산법 / 평균임금과 통상임금 차이 / 연차 발생 규칙(입사일 기준) / 연차수당 계산 / 세금과 실수령 / FAQ), 표 1개 이상. <b>한국어 본문 2,500자 이상 + 영어 본문 2,500자 이상</b>, <b>FAQ 8문항 + FAQPage JSON-LD</b>(화면 FAQ와 100% 일치).",
        "done": "390·320·1280에서 콘솔 에러 0 · 가로 스크롤 0 · 탭 44px · 대비 4.5:1, 포털 카드 폭 균등(Δ≤1px). KO/EN 자동 전환·<code>?lang=en</code>·토글 상태 저장. 계산 회귀: 1년 미만(퇴직금 0 안내)·1년 이상·3년 이상 가산·11일/25일 상한·잔여일수 음수 0·퇴사일 &lt; 입사일 방어. 프리셋 5종, 결과 복사·공유, head 필수 태그 2종, 면책 문구 노출. PR은 <code>apps/10-severance-leave/</code> <b>3파일만</b>(<code>index.html</code>·<code>guide.html</code>·<code>i18n.js</code>) — 포털 카드·<code>sitemap.xml</code>·<code>CHANGELOG.md</code>·<code>tools/qa.py</code> 등록은 머지 후 꼬망이 처리.",
        "ban": "새 이미지·오디오 파일, 외부 CDN·폰트·프레임워크(아이콘 폰트·차트 라이브러리 포함), 서버·로그인·결제·외부 API, 기존 앱·<code>ads.txt</code>·<code>privacy.html</code>·<code>terms.html</code>·인증 파일·<code>robots.txt</code>·<code>sitemap.xml</code> 수정, <code>main</code> 직접 덮어쓰기, \"정확한 금액 보장\"·\"100% 정확\"·\"노무사 대신\"·\"퇴직금 더 받는 법\" 같은 단정·과장, 회계연도 기준 연차(v1.1 후보).",
        "oneline": (
            "https://monomint-lab.github.io/muse-bridge.html 의 '쪼꼬 개발 투입 규칙'과 '개발 미션 4호'를 읽고, "
            "Monomint-Lab/Monomint.Services에 새 브랜치 feature/10-severance-leave로 apps/10-severance-leave/"
            "(index.html·guide.html·i18n.js) 3파일만 만들어 PR로 올려줘. 퇴직금(3개월 평균임금·통상임금 비교, 세전/실수령 추정)과 "
            "미사용 연차수당(입사일 기준) 계산기야. KO/EN 자동 전환(?lang=en)·KR/EN 토글, 다크 민트 테마, 외부 CDN 없이, "
            "가이드 2,500자 이상(한국어·영어)+FAQ 8문항. GA4·애드센스 head 태그는 넣고, main 직접 수정·새 이미지·기존 파일 변경은 하지 마."
        ),
        "presets_list": ["1년차 퇴사", "5년 근속", "10년 근속 관리자", "계약직 만료", "연차만 정산"],
        "output_format": ["퇴직금", "미사용 연차수당", "결과 요약 카드"],
        "storage_key": "monomint.severance.v1",
        "ga_events": ["app_start", "preset_select", "calc_severance", "calc_leave", "copy_result", "share_result"],
        "guide_rule": "guide.html 2,500+ Korean and 2,500+ English characters, FAQ 8 items with FAQPage JSON-LD matching the visible FAQ",
        "spec_source": "docs/specs/2026-12-12-10-severance-leave.md (꼬망 작업 공간) — 이 문서가 규칙·수치의 기준",
        "branch": "feature/10-severance-leave",
    },
]

# 2026-12-12: the person picked the severance/leave calculator as the next tool
# (쪼꼬 asked for its spec in 뮤즈 작업 기록). Mission 3 (09-mint-dungeon) is on
# hold — it moves to its own repo as 09-mint-dungeon — so the brief the page
# leads with is mission 4.
NEXT_MISSION = next(m for m in MISSIONS if m["app"] == "10-severance-leave")
DEV_ONELINE = NEXT_MISSION["oneline"]

VOICE = [
    "짧고 담백한 한국어. 한 문장에 하나만.",
    "과장·최상급을 쓰지 않는다. \"역대급\", \"미쳤다\", \"인생 바뀐다\" 금지.",
    "이모지는 0~1개. 문장마다 붙이지 않는다.",
    "숫자는 이 브리프에 있는 것만 쓴다. 없는 수치·사용자 수를 만들지 않는다.",
    "결과는 사실로 말하고, 기대를 약속하지 않는다.",
]

BANS_GLOBAL = [
    ("수익·당첨·보상 보장", "\"이걸로 돈 벌기\", \"월 100만원\", \"무조건\", \"평생 무료\""),
    ("광고 관련 단정", "\"광고 없음\", \"광고 없는 무료\" — 지금은 사실이지만 도입 예정이라 약속으로 쓰지 않는다"),
    ("안전·정확 단정", "\"100% 안전\", \"100% 정확\", \"완벽\", \"틀림없음\""),
    ("법률·세무·의료 단정", "\"소송 이김\", \"세금 환급\", \"치매 예방\", \"전문가 대신\""),
    ("설치·가입 오인", "\"앱 다운로드\", \"앱스토어\", \"회원가입하고\" — 모두 해당 없음"),
    ("가짜 신뢰", "허위 후기, 가짜 사용자 수, \"1만 명이 쓰는\" 같은 근거 없는 숫자"),
    ("개인정보", "실명, 개인 계정 핸들, 전화번호, 주소, 개인 메일"),
    ("비방·사행성", "다른 서비스 깎아내리기, 내기·현금 보상 권유"),
]


def esc(t):
    return html.escape(t, quote=True)


def hashtag_html(tags):
    return "".join('<span class="tag">%s</span>' % esc(t) for t in tags)


def service_card(s, i):
    bans = "".join("<li>%s</li>" % esc(b) for b in s["ban"])
    return f"""
      <article class="svc" id="{esc(s['key'])}">
        <div class="svc-top">
          <span class="no">No.{s['no']}</span>
          <span class="kind">{esc(s['kind'])}</span>
        </div>
        <h3>{esc(s['name'])}</h3>
        <p class="hook">{esc(s['hook'])}</p>

        <div class="url-row">
          <code id="url-{s['no']}">{esc(s['url'])}</code>
          <button class="copy" type="button" data-copy="url-{s['no']}" aria-label="No.{s['no']} 주소 복사">주소 복사</button>
        </div>

        <dl class="fields">
          <div><dt>타깃</dt><dd>{esc(s['target'])}</dd></div>
          <div><dt>해시태그</dt><dd class="tags">{hashtag_html(s['hashtags'])}</dd></div>
          <div><dt>금지</dt><dd><ul class="bans">{bans}</ul></dd></div>
          <div><dt>소재 팁</dt><dd>{esc(s['tip'])}</dd></div>
        </dl>
      </article>"""


def dev_rules_html():
    return "".join(
        '<li><b>%s</b><span>%s</span></li>' % (esc(k), v) for k, v in DEV_RULES
    )


def winning_copy_html():
    return "".join(
        '<li><b>%s</b><span>%s</span></li>' % (esc(k), v) for k, v in WINNING_COPY
    )


def mission_card(m):
    live = m.get("status") == "live"
    kind = esc(m["kind"]) + ("" if "LIVE" in m["kind"] else (" · LIVE" if live else " · 제작 예정"))
    url_id = "url-" + m["id"]
    repo = REPOS[m["repo"]]
    return f"""
      <article class="camp" id="{esc(m['id'])}">
        <div class="camp-top">
          <span class="no">{esc(m['no'])}</span>
          <span class="kind">{kind}</span>
        </div>
        <h3>{esc(m['name'])}</h3>
        <p class="hook">{esc(m['hook'])}</p>

        <div class="url-row">
          <code id="{url_id}">{esc(repo['live'] + m['path'])}</code>
          <button class="copy" type="button" data-copy="{url_id}" aria-label="{esc(m['no'])} 주소 복사">주소 복사</button>
        </div>
        <p class="sub" style="margin:0">{m['status_line']}</p>

        <dl class="fields">
          <div><dt>저장소</dt><dd><code>{esc(repo['repo'])}</code> — {esc(repo['label'])}</dd></div>
          <div><dt>타깃</dt><dd>{esc(m['target'])}</dd></div>
          <div><dt>모드</dt><dd>{esc(m['modes'])}</dd></div>
          <div><dt>화면</dt><dd>{esc(m['screen'])}</dd></div>
          <div><dt>규칙</dt><dd>{m['rules']}</dd></div>
          <div><dt>가이드</dt><dd>{m['guide']}</dd></div>
          <div><dt>완료</dt><dd>{m['done']}</dd></div>
          <div><dt>금지</dt><dd>{m['ban']}</dd></div>
        </dl>
      </article>"""


def oneline_block(m):
    return f"""
    <div class="prompt" style="margin:0 0 18px">
      <div class="prompt-head">
        <div><b>{esc(m['no'])} 1줄 개발 지시문</b><span>{esc(m['app'])} — 사용자가 쪼꼬에게 그대로 보내는 문장</span></div>
        <button class="copy" type="button" data-copy="{esc(m['prompt'])}" aria-label="{esc(m['no'])} 1줄 개발 지시문 복사">복사</button>
      </div>
      <pre id="{esc(m['prompt'])}">{esc(m['oneline'])}</pre>
    </div>"""


def fact_sheet():
    data = {
        "page": BASE + "/muse-bridge.html",
        "brand": "MonoMint",
        "credit": "by Carpe.diem",
        "updated": UPDATED,
        "language": "ko-KR",
        "team_pipeline": "기획 → 제작 → 검수 → 배포 → 통계집계 → 그로스 → 홍보",
        "promise": {
            "price": "free",
            "signup": False,
            "install": False,
            "server": False,
            "data": "browser localStorage only",
            "ads": "AdSense applied 2026-12-11 and site review requested; ads.txt and site-wide tags live; no ad is served until Google approves",
        },
        "ops": {
            "adsense": {
                "publisher": ADSENSE_PID,
                "status": "application submitted and site review requested 2026-12-11",
                "ads_txt": BASE + "/ads.txt",
                "tags": "GA4 and AdSense meta + script on every public page",
                "ads_live": False,
                "review_note": "results take days to two weeks; the account's payment details are still being filled in",
            },
            "ga4": GA4_ID,
        },
        "development": {
            "team": {
                "pipeline": [
                    {"step": i + 1, "stage": s[0],
                     "owner": re.sub(r"<[^>]+>", "", s[1]),
                     "what": re.sub(r"<[^>]+>", "", s[2]),
                     "rhythm": s[3]}
                    for i, s in enumerate(TEAM_STAGES)
                ],
                "stages": "기획 → 제작 → 검수 → 배포 → 통계집계 → 그로스 → 홍보",
                "repos": {k: {"repo": v["repo"], "live": v["live"], "apps": v["apps"]}
                          for k, v in REPOS.items()},
                "token_rule": "Muse and the Mac mini bot do not spend Pickle tokens; Pickle tokens go to 기획·검수·배포·통계·큰 개선 only",
                "reporting_window": "single window — 꼬망 (control tower): all service/development questions, blockers, proposals and completion reports go to Notion '뮤즈 작업 기록' [꼬망확인필요] or a GitHub PR; 쪼꼬·수박이·new agents never ask the owner directly, and 꼬망 brings only owner-level decisions to the owner",
                "role_split": "service and development = 꼬망 leads (single window). promotion = the owner may order 쪼꼬 directly",
                "owner_direct_order": "when the owner gives 쪼꼬 a promotion order without 꼬망, the agent writes one line '[Carpe.diem직접지시] who · when · what' at the top of '뮤즈 작업 기록' before starting; 꼬망 collects, corrects and shares those lines with the team every hour (1시간 주기 수합·정정·공유)",
                "publishing": "the person publishes and approves; Muse drafts and opens pull requests, 꼬망 merges and deploys",
            },
            "repo": REPOS["web-arcade"]["repo"],
            "live": REPOS["web-arcade"]["live"],
            "repos": {k: v["repo"] for k, v in REPOS.items()},
            "design": ["assets/brand.css", "DESIGN.md (when they disagree, the code wins)"],
            "required_head": {
                "ga4": GA4_ID,
                "adsense_meta": ADSENSE_PID,
                "adsense_script": "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=" + ADSENSE_PID,
                "snippet": HEAD_TAGS,
            },
            "submit": "new branch + pull request in the mission's own repo, or a completion report in Notion '뮤즈 작업 기록'; never overwrite main; 꼬망 or 수박이 runs that repo's tools/qa.py --live and merges",
            "never_touch": ["existing app pages", "redirect stubs (Web-Arcade 02 / 05)", "ads.txt", "privacy.html / terms.html", "google*.html / naver*.html verification files", "robots.txt / sitemap.xml"],
            "never_add": ["new image files (CSS/SVG only)", "external fonts, frameworks", "server, login, payment"],
            "one_line_brief": DEV_ONELINE,
            "one_line_brief_for": NEXT_MISSION["app"],
            "one_line_brief_note": "05-prompt-builder, 06-exam-maker and 10-severance-leave are live (10-severance-leave merged 2026-12-13, QA PASS) — do not rebuild them. 10-severance-leave's 1-line brief (`p-dev-4line`) stays on the page as the reference for mission 4. No new mission is open until 꼬망 posts the next spec. 09-mint-dungeon Phase 1 (mission 3) is on hold: it moves to its own repo as 09-mint-dungeon, so do not start it.",
            "language": {
                "rule": "every new app ships KO/EN from the start: ?lang=en|ko > localStorage('monomint.lang') > navigator.language (anything but ko renders English), Korean stays as written in the markup, English in data-en / data-en-html / data-en-aria, 44px KR/EN toggle in the header",
                "reference": "https://monomint-lab.github.io/?lang=en",
                "qa": "qa_root.py on the hub checks both languages at 390/320/1280 and the switch's localStorage persistence",
                "korean_only_tools": ["02-salary-2027", "Monomint.ReviewReply"],
            },
            "missions": [
                {
                    "id": m["id"],
                    "no": m["no"],
                    "app": m["app"],
                    "repo": REPOS[m["repo"]]["repo"],
                    "status": m.get("status", "planned"),
                    "name": m["name"],
                    "path": REPOS[m["repo"]]["live"] + m["path"],
                    "guide": REPOS[m["repo"]]["live"] + m["path"] + "guide.html",
                    "hook": m["hook"],
                    "presets": m.get("presets_list", []),
                    "output_format": m.get("output_format", []),
                    "storage_key": m.get("storage_key"),
                    "ga_events": m.get("ga_events", []),
                    "guide_rule": m.get("guide_rule"),
                    "spec_source": m.get("spec_source"),
                    "branch": m.get("branch"),
                    "one_line_brief": m["oneline"],
                }
                for m in MISSIONS
            ],
        },
        "voice": VOICE,
        "banned_global": ["수익·당첨·보상 보장", "광고 없음 단정", "100% 안전·정확", "법률·세무·의료 단정",
                          "앱 설치·회원가입 오인", "허위 후기·근거 없는 사용자 수", "실명·개인 연락처", "비방·사행성"],
        "services": [
            {
                "no": s["no"],
                "id": s["key"],
                "name": s["name"],
                "kind": s["kind"],
                "url": s["url"],
                "hook": s["hook"],
                "target": s["target"],
                "hashtags": s["hashtags"],
                "banned": s["ban"],
                "content_tip": s["tip"],
            }
            for s in SERVICES
        ],
        "promotion": {
            "decided": "2026-12-12",
            "focus": "MonoMint games (Monomint.Web-Arcade) and tools (Monomint.Services) — most posts",
            "removed_campaign": "the 42-hour push campaign (#push48) was taken down 2026-12-12: no end time, no countdown, no '오늘까지' / '마감' wording",
            "muse_code": {
                "join": MUSE_JOIN,
                "code": MUSE_CODE,
                "condition": "the code must be entered within 48 hours of the NEW user signing up — it is not 48 hours from the owner's registration, and there is no campaign window",
                "where": "Muse app: Settings > General > Redeem invite code (web: Settings > General > Usage). One code per account; the entry screen disappears 48 hours after sign-up.",
                "cadence": "once a week, light touch — not a daily campaign",
            },
            "items": {
                "games": BASE + "/Monomint.Web-Arcade/",
                "tools": BASE + "/Monomint.Services/",
            },
            "stopped": "Pickle (꼬망) invite promotion stopped 2026-12-11 by the owner's instruction — no invite link, no landing link, no testimonial angle; do not revive this campaign.",
            "rules": PROMO_RULES,
            "winning_copy_rules": {
                "decided": "2026-12-12",
                "name": "Winning Copy Rules — 반응 기반 카피 개선 루프",
                "cadence": "weekly",
                "signals": ["조회", "좋아요", "저장", "댓글", "유입"],
                "pick": "top 2-3 posts of the last 7 days by those signals; an unseen number is written as 비공개, never guessed",
                "record": {
                    "who": "쪼꼬",
                    "where": "Notion '뮤즈 작업 기록'",
                    "fields": ["first-line hook", "문체 (tone)", "format (carousel / single post / reel)", "CTA position (first / middle / last)"],
                    "also": "link, post date and the signal numbers, for a like-for-like comparison the next week",
                },
                "curate": {
                    "who": "꼬망 + 쪼꼬",
                    "rule": "keep only the patterns that worked, write them into the 카피 규칙 of this page (#promo), drop the patterns that did not",
                },
                "reuse": "every new post starts from the updated 카피 규칙 (hook type, tone, format, CTA position) as its default; at most one rule-breaking experiment a week, so the next week can still measure what worked",
                "sync": "the updated rules are written the same way on this page (#promo) and in the Notion '📣 뮤즈 ↔ 꼬망 협업 브릿지' promotion section; when they disagree, this page wins",
            },
            "channels": CHANNELS,
        },
    }
    return json.dumps(data, ensure_ascii=False, indent=2)


def json_ld():
    items = []
    for i, s in enumerate(SERVICES, 1):
        items.append({
            "@type": "ListItem",
            "position": i,
            "item": {
                "@type": "WebApplication",
                "name": s["name"],
                "url": s["url"],
                "applicationCategory": "UtilitiesApplication",
                "operatingSystem": "Any (web browser)",
                "inLanguage": "ko-KR",
                "description": s["hook"],
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"},
            },
        })
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": BASE + "/#studio",
                "name": "MonoMint",
                "alternateName": "MonoMint by Carpe.diem",
                "url": BASE + "/",
                "email": "monomint.lab@gmail.com",
                "description": "한 사람이 만들고 운영하는 무료 웹 도구 스튜디오. 회원가입·설치 없이 쓰는 한국 실무·생활 도구.",
            },
            {
                "@type": "ItemList",
                "name": "MonoMint 도구 목록 (Meta Muse brief)",
                "url": BASE + "/muse-bridge.html",
                "numberOfItems": len(items),
                "itemListElement": items,
            },
        ],
    }
    return json.dumps(graph, ensure_ascii=False, indent=2)


def team_stages_html():
    return "".join(
        '<li><b>%s</b><span>%s — %s<br><b>리듬</b> %s</span></li>'
        % (esc(no), who, what, esc(rhythm))
        for no, who, what, rhythm in TEAM_STAGES
    )


def team_repos_html():
    cards = []
    for key, r in REPOS.items():
        cards.append(
            '<li><b>%s</b><span><b>%s</b> — %s<br><code>%s</code></span></li>'
            % (esc(r["repo"]), esc(r["label"]), esc(r["apps"]), esc(r["live"]))
        )
    cards.append(
        '<li><b>단일 도구 저장소</b><span>고정비 진단기(<code>Monomint.Tools</code>)·계약서 체크기(<code>Monomint.ReviewReply</code>)·회의 비용(<code>Monomint.ClipBrief</code>)는 '
        '각자 저장소를 그대로 씁니다. 이번 미션 대상이 아닙니다.</span></li>'
    )
    return "".join(cards)


def build():
    cards = "".join(service_card(s, i) for i, s in enumerate(SERVICES))
    dev_rules = dev_rules_html()
    team_stages = team_stages_html()
    team_repos = team_repos_html()
    missions = "".join(mission_card(m) for m in MISSIONS)
    onelines = "".join(oneline_block(m) for m in MISSIONS)
    head_tags = esc(HEAD_TAGS)
    one_line = esc(DEV_ONELINE)
    principles = "".join(
        '<li><b>%s</b><span>%s</span></li>' % (esc(k), v) for k, v in PRINCIPLES
    )
    voice = "".join("<li>%s</li>" % esc(v) for v in VOICE)
    bans = "".join('<li><b>%s</b><span>%s</span></li>' % (esc(k), esc(v)) for k, v in BANS_GLOBAL)
    sheet = esc(fact_sheet())
    ld = json_ld()
    winning = winning_copy_html()

    with open(os.path.join(ROOT, "muse-bridge.html.tpl"), encoding="utf-8") as f:
        tpl = f.read()

    out = (tpl
           .replace("<!--NTOOLS-->", str(len(SERVICES)))
           .replace("<!--PUSH_MUSE_JOIN-->", esc(MUSE_JOIN))
           .replace("<!--PUSH_MUSE_CODE-->", esc(MUSE_CODE))
           .replace("<!--CARDS-->", cards)
           .replace("<!--TEAM_STAGES-->", team_stages)
           .replace("<!--TEAM_NOTE-->", TEAM_TOKEN_NOTE)
           .replace("<!--WINDOW_TITLE-->", WINDOW_RULE_TITLE)
           .replace("<!--WINDOW_RULE-->", WINDOW_RULE)
           .replace("<!--WINDOW_TEAM_NOTE-->", WINDOW_TEAM_NOTE)
           .replace("<!--TEAM_REPOS-->", team_repos)
           .replace("<!--DEV_RULES-->", dev_rules)
           .replace("<!--DEV_MISSIONS-->", missions)
           .replace("<!--DEV_ONELINES-->", onelines)
           .replace("<!--HEAD_SNIPPET-->", head_tags)
           .replace("<!--DEV_ONELINE-->", one_line)
           .replace("<!--PRINCIPLES-->", principles)
           .replace("<!--WINNING_TITLE-->", WINNING_COPY_TITLE)
           .replace("<!--WINNING_RULES-->", winning)
           .replace("<!--WINNING_NOTE-->", WINNING_COPY_NOTE)
           .replace("<!--VOICE-->", voice)
           .replace("<!--BANS-->", bans)
           .replace("<!--FACTSHEET-->", sheet)
           .replace("<!--JSONLD-->", ld)
           .replace("<!--UPDATED-->", UPDATED))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="exit 1 if muse-bridge.html is out of date")
    args = ap.parse_args()
    html_out = build()
    if args.check:
        cur = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if cur != html_out:
            print("STALE: run python3 tools/build_muse_bridge.py")
            return 1
        print("OK: muse-bridge.html matches the generator")
        return 0
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html_out)
    print("wrote %s (%d bytes)" % (OUT, len(html_out.encode("utf-8"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
