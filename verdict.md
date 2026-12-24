Design review: approve c057a1ae2dd065ecfae8c311ef8b10149866ffa2

Round 3. A delta review of `63737f2668..c057a1ae2d` against the one open item, dr2-1. The parts approved in round 2 were not read again and their figures were not rerun.

## dr2-1, the outage gap: closed

- **Owner and shape.** Section D has the row: the limit is `longest_sample_hours` with a 90 min floor, passed by `_detect_outage` from its own config; the default argument is the constant. No new write path and no new stored state.
- **Enumeration.** Run on #4845's merged head `453644b587`, the second search now finds `legionella.py:328` and the third finds `OUTAGE_GAP_MINUTES` at `const.py:642` and `coordinator.py:895`. Round 2's searches found neither. The legionella cap and the snow store's 6 h cap each have an out-of-scope reason, and both reasons hold.
- **Own wider search**, every comparison with a named hour, minute or second constant: no further limit on one cycle's length. Two came close. `MODE_LAST_GOOD_MAX_AGE_MINUTES` is 180 and admits the longest cycle, 150. `SWEEP_GAP_MIN` is 30, but it spaces arbiter passes, which are a minute apart.
- **Measured**, `proto/outage_gap.py`, a real coordinator with a stored heartbeat, recovery on, stack `453644b587` against the spike:

| interval | last save, min ago | stack | spike | null: 240 min ago, both |
|---|---|---|---|---|
| 30 | 25, 35, 90 / 91 | none / outage | the same | outage |
| 60 | 55, 65, 90 / 91 | none / outage | the same | outage |
| 72 | 90 / 91 | none / outage | the same | outage |
| 90 | 95, 112 / 113 | outage / outage | none / outage | outage |
| 120 | 115, 125, 150 / 151 | outage / outage | none / outage | outage |
| 120, recovery off | 115, 125, 240 | none | none | none |

- **Costs stated.** At 120 min a real cut that leaves the save 90 to 150 min old no longer reads as one; after lowering the interval from 120 to 30, the first reload can still open the window, as today. The second is measured: 115 min old reads as an outage at both ends. Both are acceptable: recovery is off by default and the window is a 2 h stagger.
- **Test, matrix, text.** The failing test is the one asked for, with its nulls; three matrix rows; the mutation target; the ledger records that quote the edited lines; the documentation sentence with the pin `tests/doc_claims.py` holds.
- **Nothing else moved.** The delta touches `design.md`, the new probe and `proto/shape.patch`; in the patch only `_outage_reading` and `_detect_outage` are new, the rest is shifted line numbers. The patch applies to `453644b587` without a reject.

Carry: dismissed: closed by section D (item dr2-1)

Not run: `tests/features.py`, `tests/guard_pins.py`, the goldens, the finders' harnesses. `tests/dst_checks.py` was started on both ends and stopped after 55 s without a result.

## Decisions, unchanged and still open

No fixer starts on these parts before the ruling is quoted here or in its brief.

- `decision: orchestrator` -- F, the probe window. Recommended: keep. Carry: R12-SEAM-learners-sysid-F (item dr-5)
- `decision: orchestrator` -- G, the weight cap on unmetered nights. Recommended: the cap. Carry: #4752
- `decision: orchestrator` -- the outdoor-sensor void, outside the shape until ruled. Carry: #4732
- `decision: orchestrator` -- the joint fit on 0.1 degC quantised readings in calm weather. Recommended: accept, both rows in the body. Carry: #4750

## Notes for the fixer

- D14-s2-07, judged after this note was written: a charging sample above 75 K is stored by `ChargeOffset.observe` and then empties the whole window at the next restart (21 held, 0 restored). Drop a sample outside [0, `FLOW_SUPPLY_MAX_C`] in `observe`, the limits `restore` and `_CHARGE_SAMPLE` already use; test: 21 samples with one above, saved and restored, 20 left, with 60 over 45 degC as the null. The design does not contradict it. Section B edits `restore` in the same class and keeps "one bad sample refuses the window"; that rule stands, and the bound in `observe` keeps the learner from writing such a sample. Carry: R12-SEAM-learners-sysid-F (item D14-s2-07)
- Start from the present heads: #4843 `197f4dc99b`, and #4845 at `453644b587`, which contains it and main. Carry: R12-SEAM-learners-sysid-F (item dr2-2)
- Joining #4845 and #4859 in `tests/features_model.py` is already done at `453644b587`. Carry: dismissed: overtaken by the merged head (item dr2-3)

No seat token count is reported by this harness.
