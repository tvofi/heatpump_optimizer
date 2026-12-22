# `R12V-D11-1` Round 12 Intake Re-verification

- Seat: `R12V-D11-1`
- Baseline: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Issues checked: `26` (`#4595`-`#4620`)
- Counts: `STILL_OPEN=26` / `FIXED=0` / `HARNESS_BROKEN=0`

Baseline drifts observed while still reproducing:
- `#4599` (`F1`): `fix-review.md:52-55` regex miss (`copies_present=2/3 duplicated=1 diverging=0 :: steward, drc`); substantive `steward` vs `defect-root-cause.md` contradiction and `F3` (`4/4`, `redundant_copies=5`) remain open.
- `#4606`: `keys_without_rca=3` (`seat-identity`, `frugal-routing`, `prepr-closures`), down from `4` due to literal `fixer-identity` in `dev/audit/rca/R11-FRICTION-FIXER-MD.md:11`.
- `#4595`: `G1_1.sh` internal clone reported `structure_py_green_grow_plus_clamp=0`; direct clean detached worktree run with the identical GROW+CLAMP edit returned `struct_rc=0` (`seam_cut_total 416 <= 416`).

Full report: `REVERIFY-REPORT.json` and `REVERIFY-REPORT.md` on `refs/heads/handoff/audit-r12-reverify-r12v-d11-1`.
