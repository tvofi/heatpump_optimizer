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

`1544200448fafc9c75dc696a8d7a6e95b108106a` (this pass's head) adds one commit to `27876fec6b450e7e2d315907ada6e538b5b92228`: it deletes the second `import inspect as _hsr_inspect  # noqa: E402` in the R11-OUTSIDE-HONEST-STARTS-RUNS span of `tests/features.py`, a module-level rebinding of the same module to the same name inside one span (`case_select.split` puts both lines in that span). The freeze cap stays at the branch's 106256. Cause of the red: the cap was re-recorded at `6d9089c8` against 106256 lines; the merge `7c6c3b2e4e` brought main's `7b0a0f3189` and `4e63e3b677`, which take the script from 106382 to 106383 lines at the branch's base, so the head read 106257 against 106256. The delta reviewer reviews from `27876fec`.

`27876fec6b450e7e2d315907ada6e538b5b92228` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4208.md`. The authored code head is `6d9089c8fdd54c43c0ab528500217ff11ae791a6`.

`7c6c3b2e4e8e7980a4915fd1ea5962f78b206780` merges origin/main `84b68dc994` into the authored code head `6d9089c8fdd54c43c0ab528500217ff11ae791a6` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`6d9089c8fdd54c43c0ab528500217ff11ae791a6` (the code head this body measured). The base is origin/main `53a7d0b2c4377239a35341e4a17fb4f36a944d29`, which was origin/main's tip at 2026-12-09 (`date -u`). Every kernel figure was taken under `tools/audit/seat/cloud-setup.sh --kernels` (SkylakeX, Haswell, Sandybridge, Nehalem).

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
- The scoped gate: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` printed `MODE: SCOPED -- 4 script(s) run`, naming doc_claims, entities, features and features_model. The results are listed under `## Red checks`.
- The freeze's laundering null control: `python3 tests/entities.py` was run at 42285b9c, before the re-record, and printed `1 of 2926 ENTITY CHECKS FAILED`, naming that check. Its result at the head is given in the scoped-gate line.
- The structure ratchet: `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`.
- The CI predictor: `python3 tools/pr/ci_predict.py --apply-inert` printed `no closures, fast, governance or instrument red predicted`.

- This pass, at the head named first under `## Head`, merge base `84b68dc994`: `wc -l < tests/features.py` prints 106256 (106257 at `27876fec`, the refused count); `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 4 script(s) run, 36 scoped out`; `PYTHONPATH=tests/hastub python3 tests/case_select.py run tests/entities.py --sample --base 84b68dc994` prints `ALL 2926 ENTITY CHECKS PASSED`, its line "tests/features.py keeps the freeze" `ok`; `case_select.py run tests/features.py --sample` prints `ALL 6460 FEATURE CHECKS PASSED`; `tests/features_model.py` `ALL 99 FEATURE CHECKS (MODEL SEAM) PASSED`; `tests/doc_claims.py` `ALL 462 checks PASSED`; `tests/structure.py` `STRUCTURE RATCHET PASSED`; `python3 tests/mutation_table.py --pin-killed --base origin/main` prints `PIN KILLED: nothing to pin`.

## Red checks

- tests / fast (3.14, 2/4), run 48421408547 at `27876fec`: `python3 tests/case_select.py run tests/entities.py --sample` refused "tests/features.py keeps the freeze" (106257 lines against the 106256 the manifest records), and the three freeze null controls (seam home, copy, copy aliases) on the same `lines` refusal. Repaired at `1544200448fafc9c75dc696a8d7a6e95b108106a` by the deleted duplicate import; the figure is under `## Figures`. Cheaper detector: `python3 dev/audit/harnesses/features_freeze.py --check` runs in seconds and catches it, but only when re-run after the merge; the merge was the orchestrator's automatic one, whose script runs no freeze check. Its standing cost is one freeze check per automatic merge touching `tests/features.py`; recorded, not built here. Carry: dismissed: an automatic-merge check is the merge script owner's, outside this test-only group's seam
- tests / fast (3.14, 4/4), if this head inherits it: main's `tests/guard_pins.py` KeyError 'Buffer tank: 35 L', a stale pin after #4196 at main `84b68dc994`, this head's merge base; a hotfix on main repairs it. This diff touches no `tests/guard_pins.py` line. Carry: dismissed: main's red, repaired by main's hotfix
- The `AttributeError: 'FakeCoordinator' object has no attribute 'entry'` lines in that job's log ("Could not persist boost state") are not this PR's: `git diff $(git merge-base origin/main HEAD)...HEAD | grep -cE 'FakeCoordinator|boost|persist'` prints 0.

## Carries

- Carry 0 (the confidence_margins golden DRIFT): not in P1's diff. P1 changes tests and one INERT driver only, and no golden fixture moves (`tests/golden/` and `tests/golden/claimed_drift.txt` are untouched). The drift comes from #4183's ranking change, so it is measured and claimed or built in P2, on #4183's branch after P1 merges. That is a planned part of design eba2f64b, under the split ruling in Carry 2.
- Carry 1 (the re-cut of the design): done before this fixer. Design eba2f64b is the re-cut note, approved by design-verdict 880b7877. P1 builds its P1 steps.
- Carry 2 (the orchestrator's split ruling): this pull request is P1, the minimal shape that unblocks #4183. P2 runs after P1 merges, on #4183's branch (fix/r11-nightly-slow-lane), whose handoff ref this P1 leaves untouched.

- Carry 3 (item edbf7e07, the design's three red rows of P1's site table): this pull request's own forward-carry, listed under `## Forward-carry`. P1 pins the rows as refusals (R3, R4), and P2 receives the rest on #4183's branch.
- Carry 4 (item 820ca56a, `home()` names tests/features_model.py, not tests/features_plan.py): this pull request's own forward-carry. P1 already lands its block in tests/features_model.py, and P2's step 2 test goes to the file `home()` names.
- Carry 5 (item 703fc370, P2 step 6's forced run of coil_wood_pairing.py): this pull request's own forward-carry, owed by P2 at #4183's rebased head.

## Forward-carry

- The design's three red rows of P1's site table can no longer pass unseen. They are a published entry at the :4171 and :4189 paths, and a published `_avoid_priced_switches` build. R3 and R4 pin them as refusals. No fixture reaches them at main on any kernel (the site column above). P2 step 6 stops on them in the all-off arm. Carry: R11-NIGHTLY-COLD-RANK
- The design expected the receiving script to be `tests/features_plan.py`, but `home()` names `tests/features_model.py` (the control is in `## Figures`). P2 step 2's failing natural test belongs in the file `home()` names for its own span, not the one the design names. P2's fixer re-runs `features_freeze.py --check` and reads it. Carry: R11-NIGHTLY-COLD-RANK
- P2 step 6 should run its forced case with `dev/audit/harnesses/coil_wood_pairing.py forced` at #4183's rebased head, after editing the `_better_objective` lambda in `FORCED` to return the all-off arm. Carry: R11-NIGHTLY-COLD-RANK

## Friction

- features_freeze.py: stale: `python3 dev/audit/harnesses/features_freeze.py --record` at the head also drops the span id "R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on". That id is in the manifest but no span of `tests/features.py` carries it at origin/main 53a7d0b2 (`git show 53a7d0b2:tests/features.py | grep -c` prints 0). budget-raise-gate reads a dropped `spans` id as a raise, so this diff edits `lines` alone, by hand, and leaves the id in place. Carry: dismissed: a manifest residue that blocks no check today; dropping it is a frozen-list change for the manifest's owner, not this group's

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

