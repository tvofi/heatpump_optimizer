R11-NIGHTLY-COLD-RANK P1 (design eba2f64b5f0a, revision 4, P1; after: none). The two coil-wood checks now find the build that priced the published hot-water schedule by object identity instead of by value and recording order. Main's pairing took the last build whose schedule equals the published one (`[-1]`) and kept only solved-space forecasts. It therefore paired the wrong arm's build whenever arms publish equal schedules, and it skipped any published schedule priced at zero space power. Tests only: no production line changes. P2 (#4183's fix, the all-off plan as a no-descent arm) runs after this merges, on the same seam.

Orchestrator ruling, quoted from the design: "split it. P1 is the minimal shape that unblocks #4183 (critical path). P2 runs after P1 merges, on the same seam, one after the other."

What moved:
- The block leaves `tests/features.py`, whose freeze rule (tests/entities.py, "tests/features.py is frozen in place") forbids growth there, and lands in `tests/features_model.py`. That is the seam `dev/audit/harnesses/features_freeze.py`'s `home()` names for it: the design expected `tests/features_plan.py`, but `home()` refuses that file, measured below.
- `_wf_pair` takes three records. The published walk is the one whose output `is shipped.walk`, where shipped is the return of `_lowest_arm`, spied at the module global. B is the build whose `plan.schedule` `is` the `dhw` input of the `_realize_joint` call whose output `is shipped.dhw`. Q is the build whose requirement `is shipped.kept[1]`. P is Q when `np.allclose(Q.schedule, B.schedule, atol=1e-4)`, which is `_co_optimize`'s own adoption test, else B. Several matches refuse the pairing ("ambiguous"), and so does none ("ran on nothing").
- A build's credited draws are its single `_dhw_planner_draws` call between the build's start and its return. A build with none, or several, has none.
- The solved-space filter is dropped. Only "P's wood is not None" remains: a schedule with no wood forecast reaches check 1 as `m = 0` and fails.
- Hand-built records R1, R2, R2b, R3 and R4 run through the same function, one check each.
- `tests/features_frozen_budgets.json`'s `lines` cap is re-recorded down, from 106383 to 106256, the count `wc -l < tests/features.py` prints at the head. That is the routine direction. tests/entities.py's freeze null control ("null control (laundering)") builds its appended-span case from the live script, and it needs the cap at the live count: with the cap left at 106383 it went red, because an appended span no longer reads as a `lines` raise. `spans` and `seam_pins` are byte-identical.
- `dev/audit/harnesses/coil_wood_pairing.py` is the driver (`live`, `forced`, `mutants`). It runs the span as landed, cut by its section title, behind the script's own import header. tests/harness_headers.py reads it as INERT, written by `ci_predict.py --apply-inert`.

## Head

6d9089c8fd (the code head this body measured). The base is origin/main `53a7d0b2c4377239a35341e4a17fb4f36a944d29`, which was origin/main's tip at 2026-12-09 (`date -u`). Every kernel figure was taken under `tools/audit/seat/cloud-setup.sh --kernels` (SkylakeX, Haswell, Sandybridge, Nehalem).

## Mutation proof

No production line changes, so `mutant_run.py`'s draw is empty. The design's five mutation targets were applied by hand to the landed span with `python3 dev/audit/harnesses/coil_wood_pairing.py mutants`. Each one is killed by the record the design names, failing for that reason:
- B matched by value (`is` to `np.array_equal`): KILLED by R1, "2 published builds (ran on nothing / ambiguous)".
- Step 4 deleted (P = B always): KILLED by R2 and R2b. P becomes the entry, 3.5 K off the walk.
- The adoption tolerance always true: KILLED by R3. The replan outside 1e-4 is priced, and the 3.5 K entry passes.
- The build's draws window taken as the last call (`[-1]`): KILLED by R2b. The replan inherits the entry's call.
- The published walk taken as the last walk: KILLED by R1. The second arm's walk is 1 K off the shipped build's wood.

`tests / mutation` draws nothing under `tests/`, so these mutants are hand-owed and their reds are pasted above. A reviewer reproduces them with the same command.

## Null control

Main's pairing was run on all four kernels from the merge base. Its block, lines 17646-17760 of `tests/features.py` at 53a7d0b2, ran behind that script's imports and printed `_wf_gap` and `_wf_dgap`. The re-paired checks were run on the same four kernels with `python3 dev/audit/harnesses/coil_wood_pairing.py live`. Both read the same `_co_optimize` replan build and print equal gaps on every kernel:
- SkylakeX: wood 0.0000 K, draws 0.000000 kW.
- Haswell: 0.0164 K, 0.000084 kW.
- Sandybridge: 0.0002 K, 0.000002 kW.
- Nehalem: 0.0430 K, 0.000067 kW.

These equal the design's spike. The site column reads `P=_co_optimize B=_co_optimize Q=_co_optimize` on every kernel, and the builds made are `['_optimize_with_dhw', '_co_optimize']`. No `_avoid_priced_switches` build is made. Nehalem leaves 0.007 K of the 0.05 K cap.

R3 is the detector shown failing on the defect: a published entry priced 3.5 K off the walk is refused (`(False, True, ...)`). Main's solved-space filter cannot see that row's site. The 5888 entry build is priced through `_dhw_coil_wood_forecast(h)` with `space_power` None, which the filter drops.

## Figures

- The live pairing per kernel, the four lines under `## Null control`: `bash tools/audit/seat/cloud-setup.sh --kernels python3 dev/audit/harnesses/coil_wood_pairing.py live`. Its last line was `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- The forced multi-arm case: `bash tools/audit/seat/cloud-setup.sh --kernels python3 dev/audit/harnesses/coil_wood_pairing.py forced`. It runs `_lowest_arm` with `branch=True` and `_better_objective` returning its left argument, so the both arm ships and `_UNPRICED` runs last. It made 7 walks and the builds `['_optimize_with_dhw', '_co_optimize', '_co_optimize', '_co_optimize']`. On every kernel both re-paired checks pass, with the same gaps as the live case. Main's old pairing finds 3 matching builds and takes the last, `is P: False`, with the same wood gap. The three arms' schedules are equal, so their woods are equal, as the design measured. This case discriminates nothing, and R1 carries the control.
- The hand mutants, KILLED 5 of 5: `python3 dev/audit/harnesses/coil_wood_pairing.py mutants`.
- `tests/features_model.py` passed all 99 checks on all four kernels: `bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_model.py`. Main's script has 92, and this span adds 7.
- The freeze: `python3 dev/audit/harnesses/features_freeze.py --check` printed `FEATURES FREEZE: HOLDS (0 refusal(s))`. As the control, the same span placed in `tests/features_plan.py` printed `REFUSED (1 refusal(s))`, `whose home is tests/features_model.py`.
- The scoped gate: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` printed `MODE: SCOPED -- 4 script(s) run`, naming doc_claims, entities, features and features_model. Results at the head, each run with `PYTHONPATH=tests/hastub python3 <script>`: `tests/doc_claims.py` printed `ALL 461 checks PASSED`, `tests/entities.py` printed `ALL 2926 ENTITY CHECKS PASSED`, and `tests/features_model.py` passed all 99 checks. `tests/features.py` was stopped by this container's 30-minute background limit before it finished, so CI is its authority. Its only change is the deleted block. No `_wf_` name the block bound is read after it: the next `_wf_` binding, `_wf_params`, rebinds its own.
- The freeze's laundering null control: `python3 tests/entities.py` was run at 42285b9c, before the re-record, and printed `1 of 2926 ENTITY CHECKS FAILED`, naming that check. At the head the same check passes (`ALL 2926 ENTITY CHECKS PASSED`).
- The structure ratchet: `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`.
- The CI predictor: `python3 tools/pr/ci_predict.py --apply-inert` printed `no closures, fast, governance or instrument red predicted`.

## Red checks

none

## Forward-carry

- The design's three red rows of P1's site table can no longer pass unseen. They are a published entry at the :4171 and :4189 paths, and a published `_avoid_priced_switches` build. R3 and R4 pin them as refusals. No fixture reaches them at main on any kernel (the site column above). P2 step 6 stops on them in the all-off arm. Carry: R11-NIGHTLY-COLD-RANK
- The design expected the receiving script to be `tests/features_plan.py`, but `home()` names `tests/features_model.py` (the control is in `## Figures`). P2 step 2's failing natural test belongs in the file `home()` names for its own span, not the one the design names. P2's fixer re-runs `features_freeze.py --check` and reads it. Carry: R11-NIGHTLY-COLD-RANK
- P2 step 6 should run its forced case with `dev/audit/harnesses/coil_wood_pairing.py forced` at #4183's rebased head, after editing the `_better_objective` lambda in `FORCED` to return the all-off arm. Carry: R11-NIGHTLY-COLD-RANK

## Friction

- features_freeze.py: stale: `python3 dev/audit/harnesses/features_freeze.py --record` at the head also drops the span id "R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on". That id is in the manifest but no span of `tests/features.py` carries it at origin/main 53a7d0b2 (`git show 53a7d0b2:tests/features.py | grep -c` prints 0). budget-raise-gate reads a dropped `spans` id as a raise, so this diff edits `lines` alone, by hand, and leaves the id in place. Carry: dismissed: a manifest residue that blocks no check today; dropping it is a frozen-list change for the manifest's owner, not this group's

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
