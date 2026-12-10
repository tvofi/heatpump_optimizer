Fix review: merge 88ede45050929a3fb73052fbc01b2bd112baed45

bus-nonce: 9b0d4cd99a1638af3f66aaccf7a28d77
pending-ci: gate

## Evidence

Round 1, first-round full review of the three-dot diff `3fe682eb28...88ede45050` (merge base 3fe682eb283976047bcb9c9900f2a87886bb389a; the body measured against a5dbe3d3a0, which also differs from the head only by this diff). Role contract current: `git diff <mb>...origin/main -- dev/governance/roles/` is empty.

- Step 1, mutation proof (reviewer's own spec `ev/mutants.json`, command `ev/kill.sh` = features_block over `#1067 W1067-G4`..`#1910 SW-1`, `tools/audit/seat/mutant_run.py --spec`): at the head `SURVIVED NULL`, `KILLED` CMP_BOUND_frac, CMP_BOUND_pmax, CMP_BOUND_nsteps, GUARD_OFF (`ev/mut_head.txt`); at a5dbe3d3a0 `SURVIVED NULL` and all four `SURVIVED` (`ev/mut_base.txt`). Each mutant applied by hand at the head fails exactly the new check `on each bound of the first guard caps returns None before building the step grid`, on its own boundary case (`grids built 1` on fraction 1.0, nameplate 0.0, 0-step horizon respectively; GUARD_OFF: three grids built and `ValueError` on the -1 horizon), so each kill is the reason the body states. No survivor.
- Kernels: `cloud-setup.sh --kernels bash kill.sh`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none` (`ev/kernels.txt`).
- Vacuous probe (`proto/vacuous-probe`): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vp.txt`): the production delta is one comment line, so no line revert is owed.
- Step 2: no finder's harness is named. The finding is the mutation table's UNPINNED list, re-derived with the body's own enumerator: 4 lines at a5dbe3d3a0 (`ev/unpinned_base.txt`), 0 at the head (`ev/unpinned_head.txt`).
- Step 3 / null control: the table null control needs a whole-line comment in the pool file. `mutation_table.null_control(p) is None` over the 117 `custom_components/heatpump_optimizer/**/*.py` returns `flow_limit.py` and `silent_mode.py` at a5dbe3d3a0 and only `flow_limit.py` at the head, as the body states. `flow_limit.py` has 0 unpinned sites over the seven kinds at the head (`ev/cheap_checks.txt`), so the body's dismissal holds. The comment's statements check out against `caps`: at fraction 1.0 the cap equals nameplate, at nameplate 0 nothing is below it, an empty horizon gives an empty array (all return None), and `np.full` raises on a negative horizon.
- Step 4: `env_drift.py --all` rc 0, `NO STALE FIXTURE: 56 committed fixture(s)` (`ev/env_drift_tail.txt`); the diff leaves `tests/golden/` untouched.
- Step 5: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched.
- Step 6 / D12: the production delta is a comment and reaches no D12 axis; the goldens are unchanged (step 4) and serve as the null control. Class enumeration as in step 3: one remaining seam, `flow_limit.py`, which the body dispositions. No `class-open`.
- Step 7: PR head per REST is `88ede45050929a3fb73052fbc01b2bd112baed45`, the head measured here. Code head 3807b7be, then a main merge 45d59a40, then the delivery row only.
- Step 8: the body's figures re-derived: unpinned 4 to 0; kill 4/4; `closure.py select --diff <mb>` `MODE: SCOPED -- 26 script(s) run, 15 scoped out`; `STRUCTURE RATCHET PASSED`; doc_claims `ALL 462 checks PASSED`; archscore `dS +0.0000 NULL`. The two `tests/mutation_ledger/killed_by` pins are hand-written; the kills behind them are verified above.
- Step 10: the one Forward-carry item is dismissed (no gap row written); the packet's carry_audit reports `1 routed, 0 unrouted`.
- Step 13: `git merge-tree --write-tree origin/main 88ede45050` exit 0, no conflict.
- Step 14: the moved numbers (unpinned count, two ledger pins) are earned by the new check: without it, at the base, all four mutants survive. The comment line that places the null control carries a true fact about the guard, and the table's refusal is unchanged.
- Steps 15–16: the test adds a spy using the #1384 pattern, restored in `finally`; no actuator path is touched.
- Step 11 / CI: `merge_train.py classify 88ede45050 --pr 4232` printed `WAIT 88ede45050929a3fb73052fbc01b2bd112baed45 pending: gate red: none` on every poll from 21:24Z (`ev/classify.log`); no red has been seen. The heavy gate and mutation lanes were not re-run, as the contract requires.
- Review packet: rendered with `head-ready` refused, because classify's live-head read used GraphQL (HTTP 403 from this session); the live head was read over REST instead.
