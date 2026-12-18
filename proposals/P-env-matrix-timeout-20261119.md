# governance / env-matrix hits its 10-minute timeout at completion

Observed 2026-11-19 by the fix-review seat on #3808 (head a94deddd62).

- `.github/workflows/governance.yml` env-matrix: `timeout-minutes: 10`.
- Job 135590878563 (run 44519757133): ran 13:24:30Z-13:34:47Z, printed
  `16 declared outcome(s) held, 0 did not, across 6 environment shape(s)`
  and was cancelled 0.01 s later (`The operation was canceled.`).
- Two other recent CI runs: one success in 9m46s, one cancelled at 10m15s.
- `tools/ci/gate.py` reads a cancelled member as unread, never green, so every
  such cancel holds `gate` until a manual job re-run.

Proposal: raise env-matrix `timeout-minutes` to 15 (or split the shapes), and
have the merge seat's sweep re-run a cancelled env-matrix once the run ends.
Overlay meanwhile: re-run the cancelled job by hand
(`gh run rerun 44519757133 --job 135590878563` after the run completes).
