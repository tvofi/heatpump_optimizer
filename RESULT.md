repair-later

# review-late-5021: #5021 (merged head 0fc2ec3d8475, merge 36b9541907), judged on main 5f85c2f1743fcf3e5db7ce83e10010721040c5d1

Nothing found has to be repaired before v12.0.0. No heating plan, setting or upgrade was found worse. Four small repairs, then notes.

## Findings, worst first

1. **A worker killed for lack of memory is reported as a 30 minute timeout.**
   Where: `custom_components/heatpump_optimizer/coordinator.py:1651` (`_await_optimize`), fed by `worker_pipe.py` `broken()`.
   What happens: `broken()` turns a SIGKILL into `ProcessWorkerTimeout`; `_await_optimize` raises every such error under the key `process_worker_timeout`.
   Home Assistant then shows "gave no answer within 30 minutes and was restarted". Only the log names memory.
   Before #5021 such a cycle was solved again inside Home Assistant; now it keeps the last plan (the design asks for that). So the message is the user's one clue, and it is wrong.
   Which houses: any on a computer short of memory. The number: the worker died after 0.00 s and the text says 30 minutes.
   See it: `harness/oom_message.py`, RESULT claims_deadline=1. Repair: small, one message key of its own and its translations.
   Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

2. **The harness behind "a shortened plan is no worse than the pump alone" does not run.**
   Where: `dev/audit/harnesses/r12_slow_device_cycles.py`, part `play` (class House, and the plant it loads from commit 853350e6).
   What happens: it reads `ThermalParameters.one_store` and `valve_store.two_zone_uas`, which exist neither on main, nor at the merge, nor on main before it.
   All six rows/arms tried end in AttributeError, at the merge and on main. The pull request's text cites only `--self-test` and `pace`, which use no house.
   Which houses: none directly; the claim had no running evidence on the merged tree. With a shim it runs, and the claim holds in my sample (below).
   See it: `play crossed OUT 1/1 18750,alone --every 60` in the tree, then the same through `harness/play_shim.py`. Repair: small, two names.
   Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

3. **The three work figures the approved design sends to diagnostics and the debugger are in neither.**
   Where: `diagnostics.py`, `debugger.py` (design.md:191 at 93784b8e92). `work_budget`, `work_spent` and `work_dropped` stop at `optimizer.py:5037`.
   What happens: a report from a slow house does not say what budget a plan had or what it left out. The debug bundle does read the
   `solve_pace` store (kills, speed, need), which is written only after a first kill.
   Which houses: slow computers, when somebody has to help. See it: `harness/readme_and_figures.py`, figures all empty. Repair: small.
   Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

4. **A merge undid the README sentence split of issue #4379 in one paragraph.**
   Where: `README.md:496`. Commit 9ac0e30a6b split it; merge 8c57dae542 (Batch E 385c07a030 into 971983c660) took the other side, and #5021 carried that to main.
   The number: sentences over 40 words, 0 before #5021, 3 at the merge and on main; the longest has 81. The new count, eight conditional entities,
   is right: keep it when splitting again. See it: `harness/readme_and_figures.py`. Repair: small, text only.
   Carry: #4379

## Notes

- `work.budget(..., refused)`: the only product caller passes `""` (`solve_gate.py:309`), so that branch never runs in the product. Removing it fails none of
  the 19 slow-computer checks, and the harness's `refused_weeks_moved=0` tests that branch and not the product's route. The product's route (`solve_gate.paced`)
  is tested: my mutant there fails 2 checks.
  Carry: dismissed: no effect on behaviour
- In 8 rows (those printed are three-zone houses with a valve and no hot water) the raised floor of a shortened plan passes the comfort target, by 0.12 to 0.16 K in those printed. The refusal compares the
  house's own target and floor, not each zone's. The four group rows played still beat the pump alone.
  Carry: dismissed: small and harmless in the plant
- The text says "Red checks: None". At the merged head nearly every check was cancelled and `tests / nightly-status` had failed. The push run of the merge
  failed `tests / fast` 1, 3 and 4 of 4, `browser`, `policy-docs` and `slow`. #5022 to #5025 followed. I did not work out which failures were #5021's own.
  One was visible: `tests/entities.py:4144` still named `coordinator.py::_reap_killed`, which #5021 had moved. Main names the new owner.
  Carry: dismissed: repaired on main since
- The text's `guard_pins 1037/1037` is true at the merge; main has 1029. By name 27 are gone and 19 new. None of the 27 is a slow-computer pin; most are
  Batch E's (`batch-e-36`, `v13`). They went after #5021. I did not judge whether they were meant to go.
  Carry: dismissed: outside this pull request

## What was checked and held

- Merges: none of the 716 product lines the branch had added at 971983c660 is missing at the merged head. No line main had added since the branch point is
  missing (blank lines apart) and none it had removed is back. No definition is doubled. Against the reviewed head 019f403f only `dhw_charges.py`
  differs: two helpers renamed, and `tank_exo_kw` no longer passed to the clamp. That flux is zero off combi stores, and combi stores are refused.
- After the merge: main changed `solve_gate.end_solve` (split into `take_rerun`) and the slab mass in `work._day_refusal`. Both keep the behaviour asked for.
- The rule that admits a house: 7608 questions (2536 rows at 10, 30 and 120 minutes) on main, 0 exceptions, 501 of 2536 rows admitted at each interval. `harness/refusal_matrix.py`.
- Plans at the least budget against the pump alone, a day at half-hour solves, on main through the shim: 33 admitted houses, 33 better, 0 worse
  (rows 8, extra 9, crossed 7, silent 5, groups 4). Control: a refused house played anyway comes out worse, 23.91 against 16.88, as the harness says it must.
  A sample, not the full sets. `data/`.
- The coordinator's route: 19 of 19 checks on main; 5 of my 6 mutants are caught, the sixth is the first note, the unchanged null passes.
  `harness/slow_checks.py`, `harness/mutants.py`.
- `tests/guard_pins.py` 1029, `tests/finite_boundary.py`, `tests/entities.py` and `tests/features_cycle.py` (105) pass on main; the harness's `--self-test` and `pace` too.
- Tests: no check deleted. One changed value (`worker_deadlines.py`, the timeout's class) is a stricter subclass; one expected payload gained the two new keys.
- Upgrade: `work_budget` is a keyword-only field, the pace store is new, and a missing or partial one starts at the defaults. No setting changed.
- Against the group's request: budget in counted work, stated in the status sensor, notice after 48. Finding 3 is the gap.

## Not covered

- No real slow computer and no real Home Assistant. Slow means a small budget here, as in the design.
- The plant's `caps` and `fast` sets, a colder day than forecast (COLD=2) and other house seeds.
- The hand-resolved hunks of the card's JavaScript inside the merge commits: #5021 brought no net change to the card.
- `tests/features.py`, `features_plan.py`, `stress.py`, `doc_claims.py`, `features_model.py` in full, and the mutation table.
- The body lint and the red history were not read here.

The harnesses in `harness/` are the reviewer's, but for `slow_checks.py` and the final `mutants.py`, which a helper of this seat wrote.
Run each from the root of the tree under test with `PYTHONPATH=tests/hastub`.
