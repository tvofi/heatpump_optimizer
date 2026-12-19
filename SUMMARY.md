STATUS: FINAL

# R12 pre-intake judge: D15

Baseline: `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` (detached worktree).

## Input
| ref | head | records |
|---|---|---|
| find/D15-k1 | c974552601bcc55865430f89381cd47b87532e68 | 0 findings |
| find/D15-k2 | c56ebb12ae34875829068a41f5e2484a43ad8983 | 0 findings |
| find/D15-k3 | 061599d7d3b2397a2e4d52477e9ac916065df71f | 0 findings |
| verify/D15-L1 | 878a24f9489eaf205318d3e2dec814e17035726c | 0 verdicts |
| verify/D15-L2 | c7b25a5bc9d50bc9857358d2ea6aba4b20a1af25 | 0 verdicts |
| verify/D15-L3 | a31fe9ffbbb2bfc07109d0ed459d8ef9c360ec19 | 0 verdicts |

No `refs/heads/r12pre/judge/*` existed when this ran, so there was nothing to check against for cross-dimension duplicates.

## Rulings
Received 0. Real 0, void 0, duplicate 0. Security or privacy findings dropped: 0. Issues to file: 0, and `issues.jsonl` is empty.

## Re-measurement of the empty input
- `python3 tools/audit/enumerate.py d15-installs` at baseline prints `install-1 2026-10-14 round=10 steps=M1,M2,M3,M4,M6,M7` with rc 0. That is universe=1.
- No real diagnostics bundle is on this box: `/mnt/attach` and `/mnt/user-data/uploads` are empty, and a filesystem search outside the tree finds no download. D15.md says: "A round with no real bundle reports 0 of those lines, no finding." Every finder reports examined=0, which agrees.
- With no finding, no harness, perturbation or null control could be re-run. The void rule has nothing to apply to.

## Leads not ruled (synthetic-only, no harness)
- k1: generator bundle fails `export.py:violations` (137); `debug_ingest.py` stages `trace-arbiter`/`sweep-levels` unfinished on synthetic; stage-4 tail repeats one sample.
- k2: synthetic `cost_error_percent=330.77`.
- k3: 3/48 synthetic `solve_wall_ms` > 3x median; replay seeds slab state ahead of the clock; the same two unfinished ingest stages as k1.

## Coverage gap
For D15 to examine install-1, finders, verifiers and judge all have to be dispatched again with the real bundle's path.
