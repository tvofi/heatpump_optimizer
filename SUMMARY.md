STATUS: FINAL

# R12 pre-intake verifier: D15, lens 1 of 3 (V1 reproduce)

Baseline: `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree.

## Input
| slice | ref head | findings.jsonl lines |
|---|---|---|
| k1 | `c974552601bcc55865430f89381cd47b87532e68` | 0 |
| k2 | `c56ebb12ae34875829068a41f5e2484a43ad8983` | 0 |
| k3 | `061599d7d3b2397a2e4d52477e9ac916065df71f` | 0 |

Findings received: 0. Verdicts: 0 confirm, 0 refute, 0 void. `verdicts.jsonl` is empty.
Security/privacy findings dropped: 0.

## Check on the empty universe
The three finders all report `universe=1 examined=0` because there is no real bundle. I re-ran the
enumerator at baseline: `python3 tools/audit/enumerate.py d15-installs` printed
`install-1 2026-10-14 round=10 steps=M1,M2,M3,M4,M6,M7`, rc=0. `/mnt/attach` and
`/mnt/user-data/uploads` are empty on this box, and the task names no bundle path. That matches the
finders' `not_reached=install-1`. D15.md says that a round with no real bundle reports no finding,
so the empty slices are consistent with the brief.

## Not verified
Finder leads are synthetic-only. They carry no harness and are not findings, so lens 1 does not
reproduce them: k1 L1–L2, k2 cost_error lead, k3 L1–L3.

## Coverage gap
D15 on install-1 needs to be dispatched again with the real diagnostics bundle path, for both the
finders and this verifier.
