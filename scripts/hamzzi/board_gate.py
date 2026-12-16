#!/usr/bin/env python3
"""노션을 열기 전에 공개 현황판(board.json)으로 이번 회차에 할 일이 있는지 본다.
첫 줄에 판정(STOP 전원 중단 / IDLE 할 일 없음 / WORK 실행 / UNKNOWN 판단 불가→실행), 다음 줄부터 상단 로그를 출력한다."""
import datetime as dt
import json
import re
import sys
import urllib.request

URL = "https://monomint-lab.github.io/Monomint.CommandCenter/board.json"
MAX_AGE_MIN = 120
MINE = re.compile(r"햄찌|수박|전원")
NUM = re.compile(r"(?<![\d-])(?!20\d\d-)\d{4}-\d{1,3}(?![\d-])")  # 일 번호(예: 1216-8). 2026-12 같은 날짜는 뺀다


def open_for_me(num, lines):
    """같은 번호의 줄을 최신부터 읽어 내가 지금 할 일이 남았는지 본다(배정 변경·취소·넘김 포함)."""
    started = handed = False
    for i, t in enumerate(lines):
        m = re.match(r"\W*\[([^\]]*)\]", t)
        if not m or num not in NUM.findall(t):
            continue
        tag = m.group(1)
        if re.search(r"완료|취소|막힘", tag):
            return False
        if "넘김" in tag:
            handed = True
        elif "착수" in tag and MINE.search(t):
            started = True
        elif "변경" in tag:
            old, _, new = t.partition("→")
            if MINE.search(new.split("·")[0]):
                return not started
            # 남에게 넘어갔다. 내가 이미 시작했고 아직 넘기지 않았으면 [넘김]을 쓰러 한 번 깬다
            mine_before = any(re.match(r"\W*\[착수", x) and MINE.search(x) and num in NUM.findall(x) for x in lines[i + 1:])
            return bool(MINE.search(old)) and mine_before and not handed
        elif re.search(r"배정|지시|긴급", tag):
            return not started and ("→" not in tag or bool(MINE.search(tag.split("→", 1)[1])))
    return False


def judge(lines):
    for t in lines:  # 최신이 맨 위 — 중단과 재개 중 먼저 나오는 쪽이 유효
        if re.match(r"\W*\[[^\]]*중단", t) or re.search(r"전체 업무 중단|전면 중단", t):
            return "STOP"
        if re.match(r"\W*\[[^\]]*재개", t):
            break
    for t in lines:
        m = re.match(r"\W*\[([^\]]*)\]", t)
        tag = m.group(1) if m else ""
        num = NUM.search(t)
        if num and re.search(r"배정|지시|긴급|변경", tag):
            if open_for_me(num.group(0), lines):
                return "WORK"
            continue
        if "중단" in tag or "재개" in tag:  # 상태 줄은 할 일이 아니다(재개 뒤 남은 옛 중단 줄)
            continue
        if re.search(r"배정|지시|긴급", tag):
            # 받는 사람이 적혀 있으면 햄찌·수박이·전원만, 없으면 하위 줄에 있을 수 있으니 실행
            if "→" not in tag or MINE.search(tag.split("→", 1)[1]):
                return "WORK"
        if "착수" in tag and "수박" in t:  # 중계한 일의 결과 회수
            return "WORK"
    return "IDLE"


def main():
    try:
        if len(sys.argv) > 1:
            d = json.load(open(sys.argv[1], encoding="utf-8"))
        else:
            with urllib.request.urlopen(URL, timeout=20) as r:
                d = json.load(r)
        age = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(d["generated_at"])).total_seconds() / 60
        live = d["live"]
        lines = [str(x.get("text") or "") for x in live["notion"]]
        if age > MAX_AGE_MIN or live.get("notion_source") != "live" or not lines:
            raise ValueError("낡았거나 비어 있음")
    except Exception as e:
        print("UNKNOWN")
        print(f"(현황판을 쓸 수 없음: {type(e).__name__})")
        return
    print(judge(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
