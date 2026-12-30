# RESULT: ciproxy-safety-d7fe903f-entities

head=d7fe903fc087d162dc9927d5af9984a2512a72cc
target=d7fe903fc087d162dc9927d5af9984a2512a72cc
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=002bb47b4e831879d690a9c5aa29db0a2cc39e2d

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/entities.py: NOT RUN to its end yet: running for 21 min, last line: ok   null control (lines): one line added inside an existing span is refused on `lines` alone; one line removed passes, so the freeze never refuses a move down

NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
VERDICT: INCOMPLETE
