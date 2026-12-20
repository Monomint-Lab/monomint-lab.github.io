#!/usr/bin/env python3
"""스킬 설명 길이 검사 — `.claude/skills/*/SKILL.md` 머리말(frontmatter)의 `description`.

규칙(1221-5, 대표님 승인 1220-142 후보): description은 **60자 이내 1문장**, 사실만 적는다
(마케팅 수식어 금지). 에이전트는 매 세션 스킬 목록의 description을 모두 읽으므로,
길어지면 스킬이 늘수록 기본 토큰이 불어난다. 본문은 검사하지 않는다.

    python3 tools/qa_skills.py            # 이 저장소 .claude/skills — exit 0 통과 / 1 위반
    python3 tools/qa_skills.py <폴더>      # 다른 skills 폴더(시험용)
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

LIMIT = 60
ROOT = Path(__file__).resolve().parent.parent
SENTENCE_END = re.compile(r"[.!?。](?=\s|$)")


def description(text: str):
    """머리말의 description 한 줄. 머리말이나 description이 없으면 None."""
    m = re.match(r"^---\s*\n(.*?)\n---\s*(\n|$)", text, re.S)
    if not m:
        return None
    lines = m.group(1).splitlines()
    for i, line in enumerate(lines):
        d = re.match(r"^description\s*:\s*(.*)$", line)
        if not d:
            continue
        value = d.group(1).strip()
        if value in ("", "|", ">", "|-", ">-") or (i + 1 < len(lines) and lines[i + 1].startswith((" ", "\t"))):
            return "\n"  # 여러 줄 값 — 1줄 규칙 위반으로 센다
        return value.strip("'\"")
    return None


def check(skills_dir: Path):
    problems, seen = [], 0
    for path in sorted(skills_dir.glob("*/SKILL.md")):
        seen += 1
        rel = path.relative_to(ROOT) if ROOT in path.parents else path
        desc = description(path.read_text(encoding="utf-8"))
        if desc is None:
            problems.append((rel, "머리말에 description이 없음"))
        elif "\n" in desc:
            problems.append((rel, "description은 한 줄이어야 함"))
        elif len(desc) > LIMIT:
            problems.append((rel, "description %d자 — %d자 이내로" % (len(desc), LIMIT)))
        elif len(SENTENCE_END.findall(desc)) > 1:
            problems.append((rel, "description은 1문장이어야 함"))
    return seen, problems


def main(argv):
    skills_dir = Path(argv[1]) if len(argv) > 1 else ROOT / ".claude" / "skills"
    seen, problems = check(skills_dir)
    gh = os.environ.get("GITHUB_ACTIONS") == "true"
    for rel, why in problems:
        print(("::error file=%s::" % rel if gh else "FAIL  ") + "%s: %s" % (rel, why))
    print("RESULT  %s · 스킬 %d개 · 위반 %d개 (description %d자 이내 1문장)" % (
        "FAIL" if problems else "PASS", seen, len(problems), LIMIT))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
