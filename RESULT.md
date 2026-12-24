VERDICT: NOT RUN

head=a80c29303fbabb30bfe6126d49ff932e263b72a4
target=a80c29303fbabb30bfe6126d49ff932e263b72a4
main=9f4fa043ef2479bdf117be9265ed451635d18163
tree=91cc83388c3620bdee904f71a5eaa787597572cd
merged=c682cca07e2c1bc1109dfed67e3aeaa6932ee0f5

Planned commands and results:
- detached checkout of head a80c2930: rc 0
- merge-driver install (env_drift.py --install-merge-driver): rc 0
- git merge --no-edit origin/main: rc 0 (clean, 9 files; closures.json auto-merged)
- PYTHONPATH=tests/hastub:custom_components:tests python3 tests/stress.py on merged head: STOPPED before completion (NOT RUN in full)
- same command on plain origin/main worktree: STOPPED before completion (NOT RUN in full)

Stop: the orchestrator's STOP command (CMD 1) states that #4859's head is now c8e0dd05 (r5) and that a result at a80c2930 counts for nothing. Both stress runs were terminated by PID at that point; no FAIL line was produced by a completed run, and no comparison figure is reported.
