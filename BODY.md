R11-SEAM-learners part 1 of 4: carries 0-4, built to design/R11-SEAM-learners revision 3 (`c47e10a137`, `Design review: approve c47e10a137151956d9df989f7e77488587251afc` on design-verdict/R11-SEAM-learners). The previous part-1 seat's BLOCKED.md (`8dea5bb8e5`) is withdrawn by the first commit, because revision 3 answers it. That seat's carry-3 instrument commit (`95df731b72`, the `gate_off_*` arms of `cop_dither_fabric.py`) is in this branch's history.

By carry:
- Carry 0 and Carry 1 (items 0116e1a6, dcd51e15): built at `c68621bb70` (#3835): the defrost inference asks the delivered-ratio kind with `ASK_IGNORED`. They are re-measured here and not rebuilt. The pending arm still learns below 1.000, and I left it there rather than widening it to pending (design note 9b3d1e03, ADR-008 T8).
- Carry 4 (#3767), section 3.3:
  - The regressor-noise term (D2-s3-10) is built as the attenuation bias alone. `sysid._reading_noise_attenuation` takes the larger of two variances (the residual's, or a quantised sensor's `d**2/12`) and divides it by the room series' variance. `slab_ua_adoption_halfwidth` adds the result to the quadrature sum through a new fourth argument, at weight `READING_NOISE_WEIGHT` 1. `SysIdResult.ua_noise_halfwidth` carries the result into the gate.
  - The intercept width, the autocorrelation factor and the told COP and outdoor members are not built (section 3.3 records the refusal and the tables). The told widths are 0/0 by the orchestrator's ruling under mandate 6893738184; recording that ruling in `dev/programme/RULINGS.md` is the orchestrator's job.
  - `dev/audit/harnesses/sysid_told_keep.py` is restored under its old path and patches only symbols the head has. Its arms are the base, the noise term off, and `SLAB_INTERCEPT_PRIOR_SD_KW` at 0.10/0.12/0.15/0.3. It is classified inert to `tests/harness_headers.py`'s reads in `tests/closures.json` (`ci_predict.py --apply-inert`).
  - `m5_sysid.py` now reads the gate's own interval, with the fourth argument where the tree has it (note 9b3d1e31).
- Carry 2 (item c25b53cc), section 9: option C is built.
  - `cop_duty_floor.py` gains `ClosedLoop`. Each tick's ask is the first step of a production `HeatPumpOptimizer.optimize` plan, solved on the coordinator's own thermal model at its current, possibly dithered, scale. The fixture is a 3-hour, flat-price horizon at -5 degC outdoor. The plant receives the plan's heat and is re-planned every 15 minutes.
  - The closed twins are `closed_h3_true_0.8_x672`, `closed_h3_true_1.0_x672` and `closed_h3_selfset_2.2_x672`, each with its CPU time.
  - Option A is not built. It is the recorded ruling **pending owner confirmation**: `dev/programme/RULINGS.md` at this base still holds no entry for it, and section 9 dispatches A's pull request only once that ruling is recorded. C's measurement bears on A (see `## Forward-carry`).
- Carry 3 (item 4a5e147b), section 3.5: measured and routed to A's stage, not built. The `gate_off_*` arms are its control, re-measured below.

Packaging departure: section 7 lays out the noise term and C as separate pull requests. The dispatch put both into part 1. C touches only a harness, so it has no production overlap with the noise term, and each sits in its own commit. A second departure concerns where the tests live. The new checks go in `tests/guard_pins.py`, which is not frozen (`features_freeze.py` covers `tests/features.py` and `tests/features_*.py` only). Section 7's seam script for a sysid span would be `tests/features_model.py`, which does not exist. Creating it would raise `script_runs_per_push` and `script_runs_full_case_pr` by 2 each, and that raise buys no code improvement.

## Head

`72afb59f7842fd7747ae36f5c0a7ba1317187261`, merge base `e7c66fb4a447acfc5a30405da855cdcd5f467611` (origin/main at measurement, 2026-12-02T06:42Z). Linux, venv-ci python3, `OPENBLAS_CORETYPE=Haswell`.

## Mutation proof

Each mutant was applied to `custom_components/heatpump_optimizer/sysid.py` on its own, then `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` was run and the file restored:
- the add deleted (`return spread + (noise_halfwidth or 0.0)` -> `return spread`): exit 1, `FAIL R11-SEAM-learners D2-s3-10 a 0.1 degC quantised night whose UA misses its own interval is refused`, `FAIL ... the term adds to the quadrature sum, it does not join it`.
- the `d**2/12` floor deleted (`read_var = max(float(np.var(error)), quantum_var)` -> `read_var = float(np.var(error))`): exit 1, `FAIL ... a flat residual reads the quantum's d^2/12 over the room variance`. The quantised-night check alone does not kill this mutant. On that night the residual variance already exceeds the quantum's, so the floor is pinned by the unit check.
- the publication deleted (`ua_noise_halfwidth=_reading_noise_attenuation(rooms, error),` removed): exit 1, `FAIL ... a 0.1 degC quantised night whose UA misses its own interval is refused`.

## Null control

- The term's null is the check `the same night with the term's weight at 0 is admitted`. It uses the same quantised night with `READING_NOISE_WEIGHT` patched to 0, and that night is admitted. The noise-free twin of the plant is admitted with the term on.
- The keep harness's `noise_off` arm prints the same profile, prior and told components on every liveness night as its run at the merge base, and the same `adopts`.
- m5_sysid's noise-free arm: 6 of 6 admitted at both ends.
- Carry 2: `null_dither0_heatled_true_0.8` (dither collapsed, open loop) and a scratch run of the closed loop under the same collapse both learn nothing.
- Carry 3: the `gate_off_null_dither0_*` arms equal the `null_dither0_*` arms.

## Figures

- `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round11/D2/s3/m5_sysid.py` (40 seeds, the gate's own interval at both ends; run at the base from an export of `e7c66fb4a4` with this branch's copy of the file):
  - base: `white_0.005_admitted=166` (misses 1), `white_0.02_admitted=28` (6), `white_0.05_admitted=4` (4), `quantised_0.1C_admitted=11` (9).
  - head: 126 (0), 0, 0, 0.
  - noise-free `admitted=1/1` in all 6 cells at both ends.
  - The cost is the 40 honest `white_0.005` nights the term refuses, section 3.3's stated price.
- `PYTHONPATH=tests/hastub:tests python3 dev/audit/harnesses/sysid_told_keep.py` (the liveness nights of `_r9p5_derived_night`; the check needs at least 6 of 8):
  - head: `keep_base=7/8`. The only refused night is timber slab 1960-80 (told 0.1075, above the bar on its own), as at the base.
  - The `noise` component is 0.0002 on every liveness night.
  - The width rows reproduce section 3.3's intercept table (`keep_width*`).
  - At the merge base (no `READING_NOISE_WEIGHT`) the same file prints `keep_base=7/8`.
- `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round11/D7/s2/m2_sysid_plant.py`: `biased_admitted=3` at both ends. D7-s2-02's width is not built (section 3.3).
- `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/cop_duty_floor.py` at the head:
  - open loop `repriced_heat1.2_true_0.8_x672=0/672_scale=1.000 ... verdict=pending`.
  - closed twin `closed_h3_true_0.8_x672=624/672_scale=0.800 ... verdict=pending`.
  - `closed_h3_true_1.0_x672=70/672_scale=1.000 ... verdict=pending`.
  - `closed_h3_selfset_2.2_x672=2/672_scale=1.002 ... verdict=pending`.
  - Runtime: 15 to 16 CPU s per closed row.
  - Carries 0-1: `defrost_inferred_selfset_2.2_2C_ignored=factor=1.000_count=0` and control `defrost_inferred_matched_2C_ignored=factor=1.000_count=0`. The pending arm `defrost_inferred_selfset_2.2_2C=factor=0.684_count=96` is reported, not widened.
- `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/cop_dither_fabric.py` at the head (carry 3, section 3.5's acceptance, unmet until A):
  - `dither_true0.8_2C` 578 house samples against `gate_off_dither_true0.8_2C` 671.
  - `dither_true0.8_9C` 646 against 671.
  - Every `null_dither0_*` and `gate_off_*` row reads 671.
  - `house_scale=1.1000` on every row.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 384 GUARD PIN CHECKS PASSED`.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir $D` printed `MODE: SCOPED -- 25 script(s) run, 11 scoped out`. `GATE_SCOPE=auto PYTHONPATH=tests/hastub bash tests/run.sh` ran them at the head.
- `python3 tests/structure.py`: every row at or under its budget. `module_excess_loc` is paid by deleting `_slab_outcome`'s comments that restated `SysIdResult`'s field comments, and by joining the calls this diff touches. Both gains are re-recorded with `--record` (`class_excess_loc` 17074 -> 17053, `module_excess_loc` 21809 -> 21808, the reason in the commit).
- `GATE_SCOPE=auto PYTHONPATH=tests/hastub bash tests/run.sh` at `250e39867a` (the head less the re-record commit):
  - `tests/structure.py` failed only on the two unrecorded gains, which the re-record commit answers; it exits 0 at the head.
  - `tests/golden.py` in its default mode exited 1.
  - Every other script `scope.run` names exited 0.
  - `tests/entities.py`'s `a3:`/`a4:` FAIL lines are its own negative arms.
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py` at the head: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE`. Both claim files are byte-identical to main.

## Architecture score

`python3 tools/audit/archscore/score.py --diff e7c66fb4a447`: `Architecture score: dS +0.0000 NULL`.

## Red checks

- `tests / mutation`: predicted red by construction on the 6 sites under `## Unpinned sites`. `mutation-autofix` pins the killed sites after the push, and none of the diff's first 40 mutants survived `tests/guard_pins.py` (`prepr.sh`'s diff-mutants step). Cheaper detector: `ci_predict.py` inside `prepr.sh`, which listed every site before the handoff.

## Unpinned sites

Each is a `custom_components/` site the diff adds and sits in `mutation-autofix`'s lane: `mutation-autofix` pins it after the push.

- `custom_components/heatpump_optimizer/sysid.py:603 CONST`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1191 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1193 CLAMP_DROP`: mutation-autofix (killed by the d^2/12 check above)
- `custom_components/heatpump_optimizer/sysid.py:1195 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1195 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1227 RETURN_DEL`: mutation-autofix

## Forward-carry

- Carry 2's option C acceptance is met on the verdict only. The open-loop `repriced_heat1.2_true_0.8_x672` and its closed twin both read `verdict=pending`. They differ on what is learned: the open loop folds 0 of 672 and holds 1.000, while the closed twin folds 624 and learns the true 0.800. With the dither collapsed, the closed loop learns nothing, so the dither's levels alone carry the closed twin's identification. One mechanism stays unmeasured: the closed fixture opens on a start-up transient (0 kW asks, then 3.6 kW) that the open loop has no counterpart for. A must take two steps before it moves the ask. First, re-take this pair with the transient removed (warm ticks before counting). Second, state whether the closed loop still needs the ask moved at all, because under C the re-priced install already identifies. This finding is A's precondition, and A is this group's own later pull request, pending owner confirmation. The orchestrator folds it into A's dispatch brief (`tools/audit/carry_audit.py` cannot read this group's mixed-case name as a `Carry:` destination; see `## Friction`). Carry: dismissed: no other stage owns option A; the relay folds it into this group's A dispatch
- Carry 3: routed to A's stage (section 3.5), acceptance unchanged. The `dither_true0.8_*` rows read their `gate_off_dither_*` twins' `house_samples`, and the `gate_off_*` arms are the control. Carry: dismissed: already landed in design/R11-SEAM-learners section 3.5 (revision 3, approved), A's own brief
- Carry 0 and Carry 1: built by #3835 and re-measured above. Carry: dismissed: built at c68621bb70; the pending arm's 0.684 is reported per ADR-008 T8, not widened
- #3767 stays open, narrowed to "not priceable by a width on one night". The noise term is built. The intercept width, autocorrelation factor and told widths are not built, and section 3.3's tables plus `sysid_told_keep.py` are the control. Carry: dismissed: design revision 3 section 3.3 prices and refuses each term; no later stage builds them

## Friction

- `features-freeze-seam`: cost: section 7 routes a sysid span to the `model` seam script, which does not exist, and creating it costs +2/+2 in `tests/ci_budgets.json` under the owner's or a mandate's raise. This PR's checks went to the unfrozen `tests/guard_pins.py` instead. Carry: dismissed: whether a sysid span may live outside the seam scripts is the freeze rule's owner's call, and this PR needs no raise
- `carry-audit-group-token`: unenforced: `carry_audit.py`'s `GROUP_TOK` (`\A[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+\Z`) does not match a roster group spelled in mixed case, such as `R11-SEAM-learners`. A `Carry:` naming such a live group therefore reads as unrouted. Carry: dismissed: audit tooling is outside this group; reported to the orchestrator in this body
