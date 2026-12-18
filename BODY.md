Control-mode disinfection never completed on a pump that honours its disinfection switch only in a hot-water mode. Three defects, each verified in the code:

1. **Mode gate.** The guard's ON gate read `PumpSignals.dhw_blocked`, the planner's limit, which `pump_arbiter.own` clears for an arbiter-written Heating mode. Under duty control the switch was written while the pump's mode made no hot water, which the options text says control mode never does. The device refused or reverted the write, and the guard re-wrote it on every cycle. The gate now reads the new `PumpSignals.makes_no_dhw` (live mode, owned or not). `DisinfectionSwitch` counts ON writes per boost (`ON_ATTEMPTS_PER_BOOST`) and stops after the bound. `observe()` detects a device that reverts an ON it accepted (`reverted`), and the new repair `dhw_disinfection_reverted` names the cause.
2. **Fragmented cycle.** `classify_dhw_steps` gave `REASON_LEGIONELLA` to the solver's one step only, so the commanded boost (and the switch) lasted 15 min while the run-up heating was labelled preheat. The whole powered run holding the cycle step now carries the reason (`_legionella_block`). Once the pump's own program holds ON (control mode, switch on, tank probe), the guard keeps the boost open until the observer credits the cycle or `DHW_LEGIONELLA_BOOST_MAX_HOURS` closes it (`LegionellaGuard._program_held`). Before this, it closed as soon as the plan moved on.
3. **Judge.** A boost whose controlled switch did not hold ON at the close was judged a hardware shortfall, which raised `dhw_legionella_unreachable` ("reached only 47.0 °C against 55 °C"). It now records the attempt (spacing kept) and leaves that notice to a cycle whose switch held.

The setpoint margin the brief proposes (write above target) is not taken. The observer credits at `target - CREDIT_INSTANT_MARGIN_K` (1.0 K), or `target - CREDIT_HOLD_MARGIN_K` held, so a write equal to the target is creditable. A write the entity's step leaves below the credit threshold is already `OffStepNotice`'s repair.

Alternatives considered:
- Re-labelling the planner's block was not enough by itself. The plan's cycle reason ends when the plan moves on, and that is what closed the pump's program early, so the hold sits in the guard, the module that owns the cycle's state.
- A hold for every setup was tried first. It changed when a no-switch install records its attempt (about 20 pinned checks), with no switch program to wait for. It was narrowed to the case that has one.

## Head

f996798c5f174436373d2c90a7872e7e5bd34268 on base 99d5cea938fce3eb7836ee9f6c272274def7d642 (origin/main at measurement, 2026-12-17).

## Mutation proof

Each fix line is reverted to its base text, with `tests/features_dhw.py` as the killing check (`mutant_run.py --probe --diff 99d5cea938...HEAD --mutant '<file:line> LINE_REVERT' --cmd 'python3 tests/features_dhw.py'`):

    PROOF custom_components/heatpump_optimizer/optimizer.py:2578 LINE_REVERT: killed by tests/features_dhw.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/legionella.py:387 LINE_REVERT: killed by tests/features_dhw.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/legionella.py:527 LINE_REVERT: killed by tests/features_dhw.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/coordinator.py:3890 LINE_REVERT: killed by tests/features_dhw.py, which the diff changed; green on the head and on an inert edit

## Null control

At the base, `tests/features_dhw.py`'s checks cannot run: the first one raises `AttributeError: module 'heatpump_optimizer.disinfection' has no attribute 'ON_ATTEMPTS_PER_BOOST'`. With each fix line reverted alone, the table above names the check that goes red. Each defect check has a null control in the same script:
- A device that keeps the switch on is written once.
- Observe mode writes nothing.
- An owned Heating + DHW mode is written.
- An unobserved mode blocks nothing.
- With the switch held and the tank short, the cycle is still judged unreachable.
- A boost closes at the first idle follow as before in each of these cases: no probe; observe mode; control mode whose switch did not hold.

Goldens: `GOLDEN_MODE=drift python3 tests/golden.py` moves only `legionella_due` and `legionella_due_low_setpoint`, one leaf each (`dhw_reasons[0]` `dhw_preheat` -> `legionella`), both claimed. Every other fixture is byte-identical or a may-drift that did not move, except `everything_on` (may-drift, plan only).

D12 combination matrix (axes this change reaches: DHW, the disinfection switch and its mode, the pump-mode entity and its ownership, the tank probe; checks are in `tests/features_dhw.py` unless named):

| row | behaviour | check |
|---|---|---|
| DHW off / no legionella cycle | guard idle, unchanged | golden `legionella_off` byte-identical |
| DHW, no switch | no write; close and attempt as before | no-probe and observe-mode close checks |
| switch, observe mode | nothing written | observe-mode null control |
| control, mode entity absent or unrecognised | `makes_no_dhw` False, ON written | unobserved-mode null control |
| control, unowned Heating | refused, as before (`dhw_blocked` too) | `makes_no_dhw` check |
| control, arbiter-owned Heating (duty control) | refused, no write | coordinator-path gate check |
| control, owned Heating + DHW | written | its null control |
| control, device accepts | one write | keeps-on null control |
| control, device reverts | 2 writes, repair raised | revert check |
| control, device raises | 2 writes | raise check |
| control + probe, switch held | boost held until credit or bound | held, credit-close and bound checks |
| control + probe, switch not held | closes at first idle follow | its null control |
| control, no probe | closes as before | no-probe check |
| cooling mode | not in `OWN_MODES`, already `dhw_blocked`; refused as before | `makes_no_dhw` reads `mode.dhw`, unchanged for unowned modes |

Buffer, secondary heat, mixing valve, emitters, zones: not reached (the diff touches the DHW cycle only); their goldens are byte-identical (`golden.py` above).

## Figures

- `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`: `ALL 29 FEATURE CHECKS (DHW SEAM) PASSED` at head.
- `PYTHONPATH=tests/hastub python3 tests/features.py`: `ALL 6489 FEATURE CHECKS PASSED` (the R11 checks moved to the seam script; the five G5 close checks now credit the cycle before the close through `_g5_tick(..., credit=True)`).
- `python3 tests/structure.py`: no `FAIL` line; three rows re-recorded down (class_excess_loc, module_excess_loc, methods_over_150; commit f996798c5f). Lines are paid by cutting history prose next to the change, in `legionella.py` (`LegionellaGuard`) and in `optimizer.py` (`classify_space_steps`, `classify_dhw_steps` and the DHW reason-list docstrings).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`; `wc -l tests/features.py`: 106242 (the manifest's `lines`).
- `python3 tools/audit/archscore/score.py --diff 99d5cea938fce3eb7836ee9f6c272274def7d642`: `Architecture score: dS +0.0000 NULL`.
- Seam enumeration (fixer step 8): `git grep -n "\.dhw_blocked\b\|\.space_blocked\b\|makes_no_dhw" -- custom_components`. Every reader, with its disposition:
  - legionella ON gate (`coordinator.py`, `_init_dhw_learning`): live mode, closed in this diff.
  - The rest are planner-limit readers, correct to ignore an owned mode because the arbiter writes the mode the step's duty needs:
    - solve limits (`coordinator.py` `_solve_record` and `_whatif_solve`; `optimizer.py` limits, `blocked=h.dhw_blocked`);
    - the mode-block log and `check_mode_block`;
    - the fuse advisor's evidence skip;
    - `supply_hold.py`'s both-channels OFF skip;
    - `sysid.py`'s experiment refusal;
    - `pump_signals.as_dict` diagnostics.
- `tests/manual_plan.py`: four checks read the cycle as its labelled run (the placed step is the run's last; the run is contiguous; no step in an Off window); `ALL 144 manual plan checks PASSED` at head and with the single-step labelling restored.
- Every script `closure.py select` names (`scope.run`, 36 scripts), stress excluded, run at head: each prints its all-passed line.
- `PYTHONPATH=tests/hastub GOLDEN_MODE=drift python3 tests/golden.py`: 2 claimed drifts, 0 unclaimed.

## Red checks

- tests / mutation: the diff's 25 sites above are killed but not yet pinned in the ledger; mutation-autofix pins them (ci-autofix.md). The cheaper detector already ran here: `mutant_run.py --report-only` over the diff (about 1 min), whose survivors are the two triaged equivalents. No standing cost is added.
- budget-raise-gate: red by design until the raise below is approved at the head (mandate 7761231887, scope all: `## Raise justification`). No cheaper detector exists: this gate is the detector of a cap that went up.

## Unpinned sites

- custom_components/heatpump_optimizer/disinfection.py:162 CMP_BOUND: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/disinfection.py:162 GUARD_OFF: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/disinfection.py:175 RETURN_DEL: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/disinfection.py:188 BOOLOP: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/disinfection.py:188 CMP_BOUND: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/disinfection.py:188 RETURN_DEL: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/disinfection.py:284 GUARD_OFF: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/disinfection.py:287 GUARD_OFF: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/legionella.py:387 GUARD_OFF: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/legionella.py:425 BOOLOP: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/legionella.py:436 GUARD_OFF: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/legionella.py:486 GUARD_OFF: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/legionella.py:547 BOOLOP: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/legionella.py:548 BOOLOP: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/legionella.py:548 GUARD_OFF: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/legionella.py:595 BOOLOP: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/legionella.py:599 CMP_BOUND: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/legionella.py:599 RETURN_DEL: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/optimizer.py:2550 CMP_BOUND*2: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/optimizer.py:2550 GUARD_OFF: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/optimizer.py:2553 RETURN_DEL: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/optimizer.py:2573 CMP_BOUND: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/optimizer.py:2578 GUARD_OFF: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/pump_signals.py:358 BOOLOP: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)
- custom_components/heatpump_optimizer/pump_signals.py:358 RETURN_DEL: pinned by mutation-autofix; killed by tests/features_dhw.py (mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py' leaves it off its survivor list)

`mutant_run.py --report-only --diff 99d5cea938...HEAD --cmd 'python3 tests/features_dhw.py'` at 1e6c44935d leaves two survivors, both equivalent:
- `optimizer.py` `_legionella_block` CMP_BOUND `off < step` -> `off <= step`: `powered[step]` is true, so `step` is never in `off`. Its record is `tests/mutation_ledger/survivor_triage/optimizer.py/_legionella_block.CMP_BOUND.f0f20376.json`.
- `payload.py` `DisinfectionSwitch` STMT_DEL of the `reverted: bool` TypedDict annotation: no runtime effect. The inventory generates no site for an annotation, so it has no ledger record.

## Raise justification

`tests/ci_budgets.json`: `script_runs_per_push` 72 -> 74 and `script_runs_full_case_pr` 84 -> 86. `tests/features.py` is frozen at 106242 lines (`features_frozen_budgets.json`), and the new checks are 29 checks of the `dhw` seam, which had no script. The freeze design (`dev/audit/harnesses/features_freeze.py`) has the first PR that needs a seam script create it and add 2 to each key.

Payments tried: netting the checks into `tests/features.py` (refused by the freeze cap); placing them in an existing seam script (refused by the freeze's home rule, which homes them to `dhw`); dropping checks (each one pins a fix line in the mutation proof, or is its null control).

Architecture score: dS +0.0000 NULL

## Root cause

- **Cause 1 (gate):** the switch gate reused `PumpSignals.dhw_blocked`, whose meaning changed underneath it when `pump_arbiter.own` made arbiter-written modes non-blocking for the planner. Process state **(d)**, a precondition change. Countermeasure: the two meanings are now separate properties, and the coordinator-path check drives an owned Heating mode through the production wiring.
- **Cause 2 (fragment):** the cycle reason was keyed to the solver's step index alone, so nothing tied the switch to the heating that does the work. State **(a)**, no process.
- **Cause 3 (judge):** no record told an actuation refusal from a thermal shortfall. State **(a)**.
- **Cost test:** the countermeasures are the checks in `tests/features_dhw.py`. Their standing cost is one script run per push, priced in the raise above, against a release defect that left a tank undisinfected for months. No cheaper detector exists for a device that reverts a write: the stub that models it is this script.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
