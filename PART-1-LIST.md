# R12-SEAM-actuation-feedback: the cut into part 1 and part 2

Working list on a wip ref. It is not part of the change: drop this file before the handoff.

Base of this commit: `cec965c537d72da62e00bca29a798b4ada07674e`, plus the hot-water repair (`duty_switch.forget_closed`, called in `pump_arbiter._effective`) and its check in `tests/features_actuation.py`. Compare production with batch B, `ae0c5f19093cd65c19e4887262a3099140c87f99`: the power-feedback loop goes back to the rule there.

The cut is from reading the diff. It has not been built or run.

## Part 1: stands on batch B's loop rule

1. A hot-water run the pump would not start is not served as one. Closes #4404.
   - `dhw_start.py`, `duty_switch.py`: whole diff.
   - `pump_arbiter.py`: `_effective`, `served_kw`, `_disinfection_step`, `_step_kw` on the served plan, `_observe`'s `dropped`.
   - `coordinator.py`: the frequency target and its watchdog on the served level.
2. The frequency map interpolates between evidenced mids. Closes #4405 and #4728.
   - `freq_control.py` and its pins.
3. The level of a heating step with two legs. Closes #4654.
   - `duty_legs.leg_level`, called in `pump_arbiter._level_kw`.
   - Batch B's loop reads that level too, so its draws can change on such steps. It needs its own replay there before it counts as proven.

## Part 2: travels with the loop

- `arbiter_record.py`: whole diff (loop, the sampled rule, the meter's pace, change at standstill, dropouts, unread meter, stop gap). `store.py`'s comment follows `note_sent`.
- `pump_arbiter.py`: from `_feedback_on` to `_feedback_bounds`, and `feedback_off` in the diagnostics. `flow_anchor.py`: `settling`.
- The option text and its translations, the loop's paragraphs in `docs/configuration.md`, the `m4_*` harnesses.
- Finding D6-s10-01 (no start target below the controller's lower limit).
- Refs #4402, #4403 and #4747. Part 1 closes none of them.

## Made anew for part 1

- `tests/features_actuation.py`, `tests/features.py`, `tests/features_plan.py`: both parts' checks are mixed.
- Mutation ledger: `tests/mutation_ledger` entries this branch deletes for `_feedback`, `_sampled`, `_nudged`, `_kept`, `_note_sent`, `_note_stop` and `_feedback_bounds` belong to code that stays in part 1's tree, so they come back.
- `tests/structure_budgets.json` (`seam_cut_total`), `tests/closures.json`, `tests/closure.py`, `tests/doc_claims.py`.
- The body: which issues close, the figures, the mutation proof.

## State of this commit

- `features_actuation.py` passed 343 of 343 with the repair, written as an `if` with the same effect. Not run at this exact commit.
- `structure.py` was one line over (`module_excess_loc` 21169, budget 21168) with the repair in its `if` form. Not run at this exact commit.
