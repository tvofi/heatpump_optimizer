VERDICT: INCOMPLETE
head=d7753c6b71e2365f233a0b8056a31c061f4afcef
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
tree=eaa26ad1e912467e0a1e00f810d5fb26a1cae977
record rc=NOT RUN seconds=0
not-in-closure=NOT COMPUTED

Planned commands, with rc:
1. unshallow fetch, origin/main and handoff-wip fetch, detached checkout of the head: rc 0
2. bash tests/derive_closures.sh --single tests/entities.py --record-only: NOT RUN (stopped by orchestrator STOP: the head under test was replaced; the recording was killed before it wrote any output)
3. list of recorded reads not in tests/closures.json closure for tests/entities.py: NOT RUN

Setup note: the checkout's python3 was 3.14 with numpy present; the strace binary was present; no pip install was run.
The body-lint line was not read here (boxlint in place).
