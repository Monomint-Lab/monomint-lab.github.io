#!/bin/bash
# =============================================================================
# 🍉 subaki_relay.sh — 노션 지시 → 수박이(@monomint_bot) 큐 중계 (햄찌 전용)
# -----------------------------------------------------------------------------
# 수박이는 노션 토큰·노션 코드가 없어 노션을 직접 읽거나 쓰지 못한다.
# 그래서 햄찌가 매시 10분마다 노션 '지금 진행 중'에서 수박이 배정 지시를 읽어
# 이 스크립트로 수박이 큐(Monomint.Web-Arcade/tools/monomint/inbox.json)에 넣고,
# 다음 회차에 결과를 읽어 노션 최상단에 [완료]/[보고]를 대신 남긴다.
#
#   subaki_relay.sh enqueue "/improve 01-orbit-merge 지시문"   # 큐에 넣고 id 출력
#   subaki_relay.sh status <id> [<id> ...]                       # id별 상태·결과 1줄
#
# 수박이 명령 형식: /improve <앱|저장소> <지시> · /build <지시> · /qa · /indexnow · /psi · /collect
# 자연어만 넣으면 수박이는 대화로만 받고 실행하지 않는다 — 반드시 / 명령으로 바꿔 넣는다.
# =============================================================================
set -uo pipefail
WA="${SUBAKI_REPO:-$HOME/Monomint/Monomint.Web-Arcade}"
PY="$WA/.venv/bin/python3"
[ -x "$PY" ] || PY="python3"
cd "$WA" || { echo "수박이 저장소 없음: $WA" >&2; exit 2; }

case "${1:-}" in
  enqueue)
    shift
    cmd="${*:-}"
    case "$cmd" in
      /*) ;;
      *) echo "거부: 수박이 명령은 /로 시작해야 한다 (/improve·/build·/qa·/indexnow·/psi·/collect)" >&2; exit 2 ;;
    esac
    "$PY" -m tools.monomint.cli enqueue "$cmd" --push
    ;;
  status)
    shift
    [ "$#" -gt 0 ] || { echo "형식: subaki_relay.sh status <id> ..." >&2; exit 2; }
    "$PY" - "$@" <<'EOF'
import json, sys
try:
    items = json.load(open("tools/monomint/inbox.json", encoding="utf-8"))
except Exception as e:
    print("inbox.json 읽기 실패: %s" % e); sys.exit(1)
by = {str(i.get("id")): i for i in items if isinstance(i, dict)}
for key in sys.argv[1:]:
    it = by.get(key)
    if not it:
        print("%s · 없음" % key); continue
    res = " ".join(str(it.get("result") or "").split())[:200]
    print("%s · %s · %s · %s" % (key, it.get("status"), it.get("done_at") or "-", res or "-"))
EOF
    ;;
  *)
    sed -n '2,16p' "$0" | sed 's/^# \{0,1\}//'
    exit 2
    ;;
esac
