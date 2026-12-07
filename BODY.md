R11-OUTSIDE-RUNS-RESIDUE answers the three carries R11-OUTSIDE-START-APPROACH (#3907) left unbuilt, from the outside contributor Bankaifan's start and run work (pull request 3529). Carry 0, a cheaper commit stage: built as far as the shipped plan stays bitwise the same. `optimizer._resolved_runs` no longer re-solves a candidate whose runs box fixes every level, and each re-solve's evaluation memo now serves its polish. Every cut past that changes the shipped plan, and each one measured makes it worse. Carry 1, the `median_off_s` headroom cut, is already on main and is re-measured here. Carry 2, the minute-resolution series, needs field data the repository does not hold. This body names what would supply it.

### The brief's carries

- **Carry 0** (item c1504514, `_resolved_runs`' re-solves): re-measured at the merge base with `dev/audit/harnesses/r11_outside_runs_residue.py matrix`. Over 30 D12 cells the stage takes 7.00 of 49.45 solve CPU-s (14 %). That is not the "about 40 %" the carry quotes. That figure was #3725's, the stage beside the relaxed descent alone on the owner replay, not a share of the whole solve. Two plan-preserving cuts are built:
  - A candidate whose `_run_bounds` box has no free variable (`lb < ub`, the rule `_fd_steps` reads) is already scored, so it is not re-solved. When no candidate has a level to move, the stage returns `None`, and `_best_runs` ships its lowest-scoring candidate as before. On a fixed-speed install that is every candidate: the stage's runs go from 3 to 0 per call.
  - Each re-solve's evaluation memo (`_memoized_value_and_gradient`) is passed to its polish (`_lbfgsb_restart`). The polish starts at the point the run stopped on, so its first value-and-gradient batch is a memo hit instead of a re-evaluation.
  - Result: stage CPU 7.00 -> 5.88 s (-16 %) over the 30 cells, with every shipped plan bitwise unchanged.
  - The cuts that remain all change the plan, and each one loses objective. Measured by `parts`, which re-drives the base's form inside each call:
    - Dropping the second candidate would save 2.61 of the stage's 7.14 run-and-polish CPU-s. The second candidate wins 3 of 96 two-candidate calls, each by 0.0105 objective units. On the `r11_honest_starts_runs.py` `DAYS` (-4 and 6 degC, the same houses) it won 4 of 104, one of them by 3.37 units (27.39 against 24.01).
    - Dropping the polish would save 1.55 CPU-s. The polish gains in 5 of 101 calls, by up to 0.0113.
  - Neither is taken: a solve that ships a worse plan to save CPU does not improve the code (`fixer.md` step 17).
- **Carry 1** (item 88a92ec6, the `median_off_s` headroom cut after a duty change): already built on main by R10-DUTY-SWITCH-PLANNER-PRICE (4a8115bc10), as #3720 found. This diff does not touch it. Re-measured end to end from the learner with `r11_outside_runs_residue.py headroom`:
  - A `DutySwitchLearner` latched hot water to heating, with off times 480, 501 and 520 s, publishes pairs `((1.0, 0.0), (501.0, 0.0))`.
  - `duty_legs.lost_share` is 1.0 x 501 / 900 = 0.5567.
  - `optimizer._stop_availability` charges step 4 alone, the step after the hot-water block, at 0.4433.
  - `duty_legs.space_headroom` bounds that step at 0.4433 x 5.5 - 0 = 2.4383 kW. Every other step keeps 5.5 kW, and the block's own step keeps 5.5 - 4.0 = 1.5 kW.
  - The pin already in the tree is `tests/features.py`'s `on the duty-cycle install the solved heating in every charged step is at most avail x p_max - dhw, and a charged step exists`.
  - Nothing is built for this carry.
- **Carry 2** (item 2b1802d5, design notes d3 and d6 of the hot-water short-charge group need a supply, tank and power series at 1 min or finer, through a charge from a stop and through a charge entered from running heating): not built. The repository holds no such series:
  - The one recorded install, `tests/replay/owner-2026-10-30-away.json`, samples `sensor.heat_pump_supply_temp`, `sensor.dhw_temp` and `sensor.heat_pump_power` at median gaps of 886, 905 and 1029 s in its window. Enumerator: the median gap between consecutive state rows inside `window`, per entity.
  - `tests/replay/synthetic-dhw-only.json` is synthetic.
  - The contributor's series D and H (comment 6944433306 on #3670) are 5-minute means.
  - What would supply it: a `tools/replay/export.py` export from an install whose supply-temperature, tank-temperature and electrical-power sensors report every 60 s or faster. Its window must hold a hot-water charge started with the compressor stopped and one entered while space heating runs (the rule "space" case, 28.11. 15:00). The contributor's install is the one the notes were written from; the owner's install would need those three sensors polled at 1 min.
  - See `## Forward-carry`.

### D12 combination matrix

Axes the commit stage reaches: the compressor (duty-cycle unclamped, modulating clamped, fixed-speed clamped), hot water (on with a priced duty switch, on with none, off), and the start price (0.3, and 0). Each row was solved at the merge base and the head by `r11_outside_runs_residue.py matrix`. Buffer, valve, zones, emitters, cooling and optional sensors are not read by `_resolved_runs` or `_best_runs`; the stage reads only the candidates' boxes and scores.

| compressor | hot water | start price | shipped plan, base vs head | re-solves per cell, base -> head |
|---|---|---|---|---|
| duty-cycle | priced switch | 0.3 | identical (2 phases) | 24 -> 24 |
| duty-cycle | none priced | 0.3 | identical (2 phases) | 6 -> 6 |
| duty-cycle | off | 0.3 | identical | 5 -> 3 |
| duty-cycle | any | 0 | identical (5 cells): the null, the stage is never entered | 0 -> 0 |
| modulating clamped | priced switch | 0.3 and 0 | identical (4 cells) | unchanged (15 or 24) |
| modulating clamped | none priced | 0.3 and 0 | identical (4 cells) | unchanged (3 or 6) |
| modulating clamped | off | 0.3 and 0 | identical (2 cells) | 5 -> 3 |
| fixed-speed | priced switch | 0.3 and 0 | identical (4 cells) | 24 -> 0 |
| fixed-speed | none priced | 0.3 and 0 | identical (4 cells) | 3 -> 0 |
| fixed-speed | off | 0.3 and 0 | identical (2 cells) | 5 -> 0 |

A clamped install prices a start at a configured 0 too (the clamped default start price, #3697), so its price-0 rows enter the stage.

Tested behaviour per row:
- Fixed-speed rows: `an engaged fixed-speed solve commits through the stage with nothing to re-solve` (`tests/features_plan.py`) and the matrix's zero runs.
- Modulating and duty-cycle rows: `a modulating install's candidates are each re-solved once, inside their own runs box, and the winner's polish values no point its run already valued`. The matrix's `repeated_points` column falls in every engaged cell (for example 229 -> 213, 217 -> 157, 4 -> 0).
- Every row: the shipped-plan sha1 compared base against head.

## Head

`5d6b97fe796a47f15e49c8c5fe3fb1ddac71d0ff`, written 2026-12-07T09:52Z (UTC). It merges `origin/main` `7c3931e760` into `7962de8f1d` (never a rebase or re-cut), because the PR read `DIRTY`: GitHub's driverless merge conflicts in `tests/structure_budgets.json` and `tests/closures.json`, which `git merge-tree --write-tree origin/main 7962de8f1d` resolves with no content conflict through the LEDGER-MERGE driver. The PR's own code is unchanged. Delta for review: `git show --remerge-diff 5d6b97fe79`.

Ledgers read back against both parents and the merge base `3deb75ef54` (each budget key compared across all four trees): `module_excess_loc` base 21669, main 21663, PR 21667, merged 21661 (both deltas kept); `class_excess_loc` 16983 and `max_class_loc` 7619 take main's lower values, the PR not moving them; every other key equal on all sides. `tests/closures.json`: `inert_reads.tests/harness_headers.py` merged as a set (1686 entries), one line over main.

Main's side touches `coordinator.py`, `external_heat.py` and `inputs.py` under `custom_components/`, not `optimizer.py` (`git diff --stat 3deb75ef54 7c3931e760 -- custom_components/heatpump_optimizer/optimizer.py` prints nothing), so the optimizer figures below still describe this PR's production delta. Re-run at `5d6b97fe79`:
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, rc 0.
- `python3 tests/closure.py canonical`: `closures.json is in the layout`, rc 0.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` (its closure reads both merged ledgers): `ALL 2899 ENTITY CHECKS PASSED`, rc 0.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` (its closure reads `tests/closures.json`): `ALL 460 checks PASSED`, rc 0.
- `tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 34 script(s) run, 6 scoped out`; the rest left to CI, which re-proves the head.

Earlier head notes, kept for the delta they describe: `d22d28a0ed` set this body without a push; `7962de8f1d` added the bot's killed-mutant pins.

`daf94989785f07f41fdc80d299c493285ad9c0bf`, written 2026-12-07T06:05Z (UTC). It merges `origin/main` `3deb75ef54` into `7a2c55121f`, because `git merge-tree --write-tree origin/main 7a2c55121f` reported a content conflict in `tests/features_plan.py`. Main's R11-MUTPIN-battery block and this branch's block were both appended before the script's close; both are kept, main's first. The ledger driver resolved `tests/closures.json`. Delta for review: `git show --remerge-diff daf9498978`.

Main's side changes no file under `custom_components/` (`git diff --stat 578ebe43c3 3deb75ef54 -- custom_components` prints nothing). So the production figures below, taken against the merge base `578ebe43c3ae3fdf1151e2404b1c6bec9457598f`, describe the merged tree's production code. Re-run on the merge:
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ALL 162 FEATURE CHECKS (PLAN SEAM) PASSED`.
- `features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 tests/structure.py`: rc 0.
- `tools/pr/ci_predict.py --base origin/main`: `no closures, fast, governance or instrument red predicted against 3deb75ef5484`.
- `git merge-tree --write-tree origin/main HEAD`: clean.

## Mutation proof

The killing check is `env PYTHONPATH=tests/hastub:custom_components:tests OPENBLAS_NUM_THREADS=1 python3 tests/features_plan.py`. Each mutant is run with `python3 tools/audit/seat/mutant_run.py --probe --diff 578ebe43c3ae3fdf1151e2404b1c6bec9457598f...HEAD --mutant '<m>' --cmd '<that check>'`:

Run at `bd849d6a5e`, whose production lines match the head's except line 661's memo spelling (`{}`, now `dict[bytes, Any]()`).
- `optimizer.py:701 LINE_REVERT`: `_best_runs` back to `min((...), resolved, key=...)`. `PROOF ... killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`. On a `None` from the re-solve it raises, and `an engaged fixed-speed solve commits through the stage` goes red.
- `optimizer.py:662 GUARD_OFF`: the no-free-variable skip off. `PROOF ... killed by tests/features_plan.py`.
- `optimizer.py:669 STMT_DEL`: the polish deleted. `PROOF ... killed by tests/features_plan.py`.
- Spec mutants (`--spec`, each a one-line edit), both `PROOF ... killed by tests/features_plan.py`:
  - `POLISH_NO_MEMO`: `_lbfgsb_restart(run, scope[1], box, args, maxiter, scope[2], memo)` -> `..., scope[2])`.
  - `RUN_NO_MEMO`: `_lbfgsb_run(scope[1], scope[2], plan, box, args, maxiter, memo)` -> `..., maxiter)`.
  - Each goes red on `the winner's polish values no point its run already valued`.
- `optimizer.py:652 LINE_REVERT` (the return annotation back to `tuple[float, np.ndarray, _Scope]`), at `89d6e43f66` with `--cmd '/home/user/wt/.venv-typing/bin/python tests/typing_ruler.py --mypy'`:
  - Result: `VACUOUS ... rule A: killed by .venv-typing/bin/python, tests/typing_ruler.py, none of which the diff added or changed`.
  - The line is an annotation, read only by mypy. The kill is the `typing` job's ratchet, recorded at 0 errors, moving to 1 (`return-value`). Rule A flags it only because the ratchet script is unchanged, which is where an annotation's check lives. No runtime check can read the line.

Failing first: at the merge base with the block added, `ALL` reads `2 of 2 ... FAILED`:
- `result (7.25, array([5., 0., 5.]), ...)`, with three L-BFGS-B runs on fixed boxes.
- `repeated points 1`.

## Null control

- An install the change does not reach plans identically. The unpriced duty-cycle cells never enter the stage, at the base and at the head (`matrix`: `unpriced duty-cycle cells that entered the stage 0`), and ship the same sha1 at both.
- Every engaged cell ships the same sha1 at both ends too, because the change removes only work whose result was already known.
- Carry 1's null: the same learner with no off time recorded publishes `(0.0, 0.0)` off seconds. `_stop_availability` then returns `None`, and the bound is `p_max - dhw` at every step (`headroom`: `cells off their rule 0`).

## Figures

- D12 matrix and stage CPU: `OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub:custom_components:tests:dev/audit/harnesses python3 dev/audit/harnesses/r11_outside_runs_residue.py matrix`, run at the merge base (the harness copied in) and at the head.
  - Sha1 columns: `diff` of the two outputs with the CPU columns cut differs only in the `resolved_s total` line.
  - Base: `resolved_s total 7.00`, solve CPU summed over the cells 49.45 s.
  - Head: 5.88 and 48.08 s.
  - Single runs on one 4-core cloud host: the CPU figures are one draw each, with no repeat.
- Plan-changing cuts: `... r11_outside_runs_residue.py parts` at the head: `first candidate run_s 2.98, second 2.61, polish_s 1.55`, `second candidate wins 3 of 96 two-candidate calls, by [0.0105, 0.0105, 0.0105]`, `polish gains in 5 of 101 calls, max 0.01134`.
- Carry 1: `... r11_outside_runs_residue.py headroom` at the head: the lines quoted above, `cells off their rule 0`, rc 0.
- Kernels: `bash tools/audit/seat/cloud-setup.sh --kernels <the block's checks>`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none`.
- Scope: `python3 tests/closure.py select --diff 578ebe43c3`: `MODE: SCOPED -- 34 script(s) run, 6 scoped out`. `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=578ebe43c3 PYTHONPATH=tests/hastub tests/run.sh` at `7f045efa85`: 32 of 34 scripts ok. Among them, `tests/features.py`, `tests/optimality.py`, `tests/stress.py`, `tests/harness_headers.py`, and `tests/env_drift.py --all`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against 578ebe43c3...` and `NO STALE FIXTURE: 56`. Two failed, and both are repaired:
  - `tests/entities.py` refused the new block in `tests/features_plan.py` as homed in `features_model.py` (a tie between `optimizer` and `thermal_model` imports). The block now builds through `optimizer`'s names, and `features_freeze.py --check` reads `FEATURES FREEZE: HOLDS (0 refusal(s))`.
  - `tests/doc_claims.py` refused one comment sentence over 40 words; it is split.
  - Re-run at `7a2c55121f`: `tests/doc_claims.py` `ALL 449 checks PASSED`, `tests/features_plan.py` `ALL 155 FEATURE CHECKS (PLAN SEAM) PASSED` (162 on the merge), `tests/entities.py` `ALL 2898 ENTITY CHECKS PASSED`.
  - Typing: `.venv-typing/bin/python tests/typing_ruler.py --mypy` read `errors` 0 -> 1 (`var-annotated`, the memo's `{}`) at `bd849d6a5e`, and `ALL 9 typing-ruler checks PASSED` at `89d6e43f66`.
  - `tools/pr/ci_predict.py --base 578ebe43c3` at `7a2c55121f`: `no closures, fast, governance or instrument red predicted`, after `--apply-inert` and the deletion of the two stale `_best_runs` pins.
- Structure: `python3 tests/structure.py`: every budget held, with `module_excess_loc` re-recorded 21669 -> 21667. The payment: `_lbfgsb_run`'s docstring paragraph that restated `_bounds_supported_by_batch`'s history and figures is cut to the rule it states. The commit message names the row.
- Architecture score: `python3 tools/audit/archscore/score.py --diff 578ebe43c3`: `Architecture score: dS +0.0000 NULL`.
- Claim files: byte-identical to the merge base. `git diff --quiet 578ebe43c3 HEAD -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt && echo IDENTICAL` prints `IDENTICAL`.

## Unpinned sites

Rule: every `ADDED UNPINNED` site `tools/pr/ci_predict.py --base origin/main` prints at the head (4). Each is a production site under `custom_components/`, so `mutation-autofix` pins it. The hand runs above already kill the lines that carry the behaviour.
- `custom_components/heatpump_optimizer/optimizer.py:662 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/optimizer.py:662 GUARD_OFF`: mutation-autofix (killed above)
- `custom_components/heatpump_optimizer/optimizer.py:666 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/optimizer.py:701 RETURN_DEL`: mutation-autofix

## Red checks

- `tests / mutation`: predicted red on the four added unpinned sites listed under `## Unpinned sites` (`ci_predict.py`'s `ADDED UNPINNED` arm). It is not a defect: `mutation-autofix` pins a site the suite kills (`ci-autofix.md`), and the hand runs under `## Mutation proof` kill the lines that carry the behaviour. Cheaper detector: `ci_predict.py`, which `prepr.sh` already runs before the push (about 6 s per run) and which predicted this red. No further detector is owed.
- `gate`: job 146458960646 failed at 07:07Z with `run(s) [47765690614] at this head are still being judged; their gate decides`, before `tests / closures` and `tests / mutation-pins (1)` (pending) reported; it is the gate reading an unfinished head, not a code failure, and a re-run decides.

## Forward-carry

- Carry 2: design notes d3 and d6 of the hot-water short-charge group need a supply, tank and power series at 60 s or finer. The series must run through a charge from a stop and through one entered from running heating. No fixture holds one: the owner replay's median gaps are 886, 905 and 1029 s. The supplier is a `tools/replay/export.py` export from an install sampling those three sensors at 60 s or faster, the contributor's or the owner's. A field recording is the owner's or the contributor's to provide, not a seat's. Carry: R11-OUTSIDE-RUNS-RESIDUE (pending owner ruling: which install records the series)

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


