STATUS: FINAL
# D15 verifier, lens 3 of 3 (V3 reach and class), R12 pre-intake

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` (detached worktree).
Input: `r12pre/find/D15-k1` (c974552), `-k2` (c56ebb1), `-k3` (061599d). Each
`findings.jsonl` is 0 bytes, so all three slices together hold **0 findings**.

## Verdicts
0 confirm, 0 refute, 0 void. `verdicts.jsonl` is empty. With no finding there is
no harness, perturbation or null control to re-run, and no reach, severity,
`seam_rule` or class to rule under V3.

## Input-state check
At the baseline, `python3 tools/audit/enumerate.py d15-installs` prints
`install-1 2026-10-14 round=10 steps=M1,M2,M3,M4,M6,M7`. That is a universe of 1,
the same one all three finders report. Each finder ran its steps on the synthetic
bundle only (examined=0), because no real diagnostics bundle was available to it.
D15.md allows no finding without a real bundle, so an empty input matches the brief.

The finders' synthetic-only leads are leads, not findings. None carries a harness,
so this seat does not rule on them.

Security/privacy findings dropped: 0.
