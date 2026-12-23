# HANDOFF · monomint-lab.github.io (루트 허브)

1. **인계**: 소피 초안 → 쪼꼬(저장소 주인)·햄찌 · 2026-12-21 (소피는 2027-01-08부터 빠짐)
2. **지금 상태**: main `d46f52d` · 허브 버전 `sw.js` VERSION 2.0.3 · 카드 28장 · 블로그 글 15편 · 공개·Pages 켜짐
3. **끝낸 것**: No.28 시그널 경매전 카드(#61), 공용 스킬 경량판 2종(#62), 참고 소스 색인 2줄(#63·#64), 스킬 description 60자 검사(#65)
4. **하다 만 것**: 없음 (열린 PR 0건, 남은 `claude/*` 브랜치는 옛 작업 기록용)
5. **다음 할 일**: ① `CLAUDE.md` §6의 "카드 11장" 낡은 문구를 지금 기준(28장, `tools/qa_root.py`의 `EXPECT_CARDS`)으로 맞추기 ② 새 카드를 걸 때는 `CLAUDE.md` §6 "새 도구를 허브에 걸 때" 순서 그대로
6. **주의**: `muse-bridge.html`·`llms.txt`는 생성물이라 손으로 고치지 않고, 허브 파일을 바꾸면 `sw.js`의 `VERSION`과 `index.html`의 `hub.js?v=`를 함께 올립니다.
7. **검증**: `python3 tools/qa_skills.py` · `python3 tools/build_muse_bridge.py --check` · `python3 tools/build_blog.py --check` · `python3 tools/build_llms.py --check` · `python3 tools/qa_root.py` · `python3 tools/qa_blog.py` · `python3 tools/qa_muse_bridge.py` · `python3 tools/qa_pickle_invite.py` · `python3 tools/qa_pwa.py` · `python3 tools/qa_hub_flow.py` (CI와 같은 순서. 마지막은 밝은·다크×한·영×320/390/1280 허브 첫 화면과 3종 도전 링크 왕복, 도전 링크는 경고만)
8. **노션 인계서**: 「운영 규칙 (협업 브릿지)」 아래 「소피 인수인계 · 12-20」
