VERDICT: INCOMPLETE

head=e540d13d5d9fa5a1593565dce98add951037d180
target=e540d13d5d9fa5a1593565dce98add951037d180
main=d46b45d398089621ed95b75472d37d67034498f9
tree=d26c197cc42437396eb0a97aaf503444e4dde821
merged-head=300bbc64b8902419b7b487c9ec98ea800e689015 (e540d13d merged with origin/main, no conflicts)

Environment: PYTHONPATH=tests/hastub:custom_components:tests; python3 3.14; merge driver already installed.

Planned commands (every one ran):
1. python3 tests/stress.py on merged head (e540d13d + origin/main): rc=1. 135 ok, 2 FAIL lines (one check failed: "1 of 136 STRESS CHECKS FAILED").
2. python3 tests/stress.py on plain origin/main in a second worktree: rc=1. 120 ok, 7 of 127 STRESS CHECKS FAILED.

Command rc summary:
- stress.py, merged head: rc=1
- stress.py, origin/main worktree: rc=1

FAIL lines, merged head:
- line 89: no scenario exceeds its own recorded cost by the budget factor [light_new/winter at 58.5x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 56.1x over 3 re-solves (min 54.4x, max 60.5x)]
- line 229: 1 of 136 STRESS CHECKS FAILED

FAIL lines, origin/main worktree:
- line 73: a real per-call regression read once inside the kernel doubt band is re-solved on both trees and confirmed (round-5 D9-07) [no worktree to re-solve; origin/main IS this commit; GOLDEN_REF=HEAD^1 needed]
- line 74: ...and one whose single reading is over the factor (#1947) [same cause]
- line 150: this tree's solver work has a baseline to be judged against [no baseline captured]
- line 151: the baseline capture carries simulate counts, kernel seconds and solve CPU [no baseline captured]
- line 156: the whole-solve CPU channel judged every covered scenario (R10 D9-s3-01) [0 of 0 judged]
- line 158: production calls were captured on this tree and the baseline [no capture]
- line 159: the solver-work check still covers most of the sweep [0 of 54 judged, floor 40]
- line 271: 7 of 127 STRESS CHECKS FAILED

Reading of the results:
- The merged-head failure is a real cost check: light_new/winter ran 56.1x its reference at median, above its 55.0x budget. It is not a missing-baseline artefact. It is the only failing check on the merged head.
- The origin/main run cannot compare against a baseline: the worktree is origin/main itself, so the baseline is self-against-self. Its seven FAIL lines are all this artefact. The brief's second run therefore proves nothing about drift. The stress script's own message says GOLDEN_REF=HEAD^1 is needed; that was not set, because the brief names the command with no env.
- Nothing ran NOT RUN. No Traceback, ModuleNotFoundError or other crash appeared in either log.

Not verified by this run: whether the light_new/winter over-budget result also occurs on plain origin/main with a real baseline (requires GOLDEN_REF=HEAD^1 or a re-run with a non-self baseline).

VERDICT: INCOMPLETE (rc=1 on both runs; not PASS)
