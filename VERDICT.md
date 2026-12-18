Fix review: merge 12a286251537cb5cf8a4b6f607768eec2ad61a3f

bus-nonce: a12e590adc0c8414b27859bbe103341e

## Scope

Round 1, full review (no earlier verdict). Head 12a286251537cb5cf8a4b6f607768eec2ad61a3f, merge base 88f91c73b84722dd7296e08ee3b7695c35e15279 (origin/main's tip). The body's head is the head measured. Group R11-OUTSIDE-HYBRID-SOURCE-P6, both carries of carry-4001.json.

## Evidence

- Merge: `git merge-tree --write-tree origin/main 12a28625` exits 0, so there is no conflict.
- CI: `merge_train.py classify 12a28625 --pr 4348` printed `GREEN 12a286251537cb5cf8a4b6f607768eec2ad61a3f pending: none red: none` (rc 0, ev/classify.txt). The cloud CI ref ciproxy/4348-12a28625 RESULT.md reads `VERDICT: PASS` at this head: `MODE: FULL -- every test script runs ... ALL TEST SCRIPTS PASSED`, with structure, policy_lint, brief_lint and closure-no-copies at rc 0. The heavy runs are cited from there, not re-run (features.py, entities.py and the mutation table). My local features.py run did not finish inside the wait bound and is not relied on.
- Red checks: `tests / nightly-status` is the only red on the packet digest. It is not in `merge_train.py owed-reds` (ev/owed-reds.txt), so nothing is owed. The body answers the earlier-head reds (closures, closures-autofix, fast 2/4 and 3/4, instrument-self-tests), each with its cheaper detector or a recorded refusal.
- Mutation proof (step 1), my own targeted mutants at the head, run against features_model.py and wood_advisor.py (ev/mutants.txt):
  - M1: the chart's hot-water price at the bare dhw_cop (carry 2 reverted). KILLED: features_model 2 failed.
  - M2: wood cops not derated (partload_at None). KILLED: features_model 1 failed, wood_advisor 3 failed.
  - M3: hot water derated at the space draw. KILLED: features_model 2 failed.
  - M4: hot water derated at the total draw (the old plan_partload shape). KILLED: features_model 2 failed.
  - M5: the `_heat_cops` partload guard off. KILLED: both files rc 1.
  - M7: `finite_float(p, 1.0)` for a non-finite draw. KILLED: features_model 1 failed.
  - M8: wood priced at dhw_heat_cops. KILLED: features_model 2 failed, wood_advisor rc 1.
  - M6: `derated_cops` dropping the tail past the partload list. SURVIVED; see Findings. It also survives at the merge base.
- Whole-production revert (base custom_components, head tests; ev/revert.txt): features_model fails the two carry checks (wood `[[0, 0]]` where `[1, 0]` is wanted; hot water bare at derate 0.2). This matches the body's account.
- vacuous_probe (round note): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (2 line revert(s), 0 hand-owed)` (ev/vacuous.txt).
- Kernels: `cloud-setup.sh --kernels python3 tests/features_model.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt).
- Finder's harness (step 2): the packet names none. Carry 1's control is the carry's verbatim command, which reads two unchanged model COP laws, so the body states it is flat at both ends. Its companion, the wood check, is `[0, 0]` at base production and `[1, 0]` at the head, and I reproduced the base side above. The R10 harness `dev/audit/harnesses/r10_partload_residue.py` is adapted to route through `heat_price.space_heat_cops` once `wood_fuel._cops` is gone. That is a builder's edit to a finder's instrument, and it is disclosed in the diff.
- Null control (step 3): valve mode `none` gives a wood count of 0, and derate 0 gives bare hot-water prices. Both are pinned in features_model.py, and the M2 and M1 kills above show the checks read the fix. Goldens: `GOLDEN_MODE=drift tests/golden.py` and `env_drift.py --all` print `NO UNCLAIMED DRIFT: 57 scenario(s)` and `NO STALE FIXTURE`. No claim file is touched, so every claim matches the drift.
- Step 5: VERSION, the manifest version and RELEASE_NOTES.md are not in the diff.
- Step 6 (D12): the body's matrix covers valve mode (4) x DHW x wood (secondary heat) x derate, 32 rows. My attack added buffer absent (0 l) and a 200 l buffer over the same 32 rows. That is 64 rows, 0 bad (ev/attack_buffer.txt). Cooling: `heat_prices` returns None on every step while cooling, and the wood COP route under cooling has the same shape as at the base, so cooling is unchanged by the diff. Zones, emitters and the optional sensors are not read by the changed code, which prices solve outputs only. Class: `space_cop` has exactly one production producer (optimizer.py, the single `OptimizationResult(` construction, `space_cop=heat_price.space_cops(...)`). So the wood view's new `[]` path (no COP published) is reached only by a hand-built result, and the edge check pins it.
- Step 14: `tests/features_frozen_budgets.json` lines go from 106242 to 106226 (-16). That is earned by deleting the `_cops` check block in tests/features.py (+5 -21 lines). `tests/closures.json` drops the deleted carry file only. The mutation-ledger renames follow functions that moved from wood_fuel to heat_price. Structure: `STRUCTURE RATCHET PASSED` (ev/ratchet_golden.txt). There is no raise.
- Step 15: `derated_cops` moves into heat_price, which owns COP pricing, and removes the heat_price -> wood_fuel import (no cycle). The coordinator gains no computation. Sound.
- Step 16: no actuator write is touched.
- Step 10: the PR builds both carries of carry-4001.json and deletes it. The body's Friction item has a valid `Carry: dismissed:`, and the packet's carry_audit shows `1 routed, 0 unrouted`.
- Not re-derived: the body's `ALL 3222 ENTITY CHECKS PASSED`, `features.py ALL 6488`, `doc_claims 475` and `dS +0.0000 NULL` figures. I cite them through the cloud CI full PASS at this head instead.

## Findings

- Residual: mutant `heat_price.derated_cops` with `+ cops[len(partload):]` dropped (the tail past the plan's schedules loses its COP) survives features_model.py, wood_advisor.py and plan_view.py at this head, and equally at the merge base on `wood_fuel.derated_cops`. It is pre-existing and moved unchanged, not a mutation-table operator, and wood_advisor's tail edge prices the tail above wood either way, so its count cannot tell the readings apart. Carry: dismissed: pre-existing at merge base 88f91c73b8, moved verbatim by this diff, and not drawn by CI's mutation operators

## Friction

none
