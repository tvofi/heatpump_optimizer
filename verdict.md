Fix review: merge 886198c5464a03db229c35125645f9efb13f5865

pending-ci: gate

Round 2, delta only. PR #4845, reviewed head ad1ea5dc9aa9ef8a6fb6d5d612b25447dd576d97, handoff refs/heads/handoff/r12-fix-4845. The production delta is `pump_signals.py` (a simplification) and a docstring in `draw_range.py`; neither widens the review.

## The live head's later commit

The handoff keeps it. 24a62a5fe6aa93eb293ffffbe083e2474261df0b ("ci: pin killed mutants") is an ancestor of the handoff through merge 98ce99f4c7, so nothing has to be merged in and the push fast-forwards the PR. Its one row (`coordinator.py:_interval_measured_heat_kw` RETURN_DEL) is present, naming tests/features_model.py as the driver where the bot named tests/features.py; the bot's row was superseded by the fixer's own recording of the same mutant.

## Prior blocking findings

1. mutation-vacuous: resolved. I drove all 28 candidate mutants on the blocked sites that still exist, the sites the review left to a pin, the fix's own lines draw_range.py:521 and :964, and the lines the repair changed, each in its own copy of the head (`ev/mut_delta.txt`). 26 are killed by the first driver and 2 by a second, below. A comment-only edit leaves tests/features_inputs.py green.
   - dhw_learning.py:124, :125 and the four comparisons at :168: killed by the new edge checks in tests/features_model.py.
   - draw_range.py:985 (:979 before), both comparisons: killed by tests/features_dhw.py; the `> CEILING_OVERDRAWS` one by the new domain check alone.
   - pump_signals.py:682 (:688 before): killed by the new missed-off-event arm in tests/features_inputs.py.
   - pump_signals.py:644 and :690 before: deleted, not triaged. `ev/probe_equiv.txt`: over 30 raw values `parse_bool` reads the same as `_booster_flag`, and 900 edge pairs agree. `claim_cycle_booster_edge` differs only for booster False with started True, which `PumpElectricHeat` cannot hold: `started` requires the booster to read True.
   - heat_energy.py:381 and :629, and pump_signals.py:673: killed by new checks.
   - pump_signals.py:652 and :680 survive tests/features_inputs.py; their ledger rows name tests/features.py. Driven there (`ev/mut_rows.txt`) both turn it red: :652 (watch_booster) with two named checks failing, :680 (claim_cycle_booster_edge) with the TypeError the removed `slot is None` guard prevents. My unmutated control of tests/features.py did not finish inside my 900 s limit, so its green baseline is not measured here and rests on the pending gate. Round 1's recheck held both pins too, and neither site was in the block.
   Carry: dismissed: resolved at this head
2. class-open, #4670: resolved by the second repair the block offered. `ev/probe_ceiling.txt` reads as before: a full store with none or one sample at the top still learns the low draw (1.50 and 1.80 kW). The handoff body now states that residue with its release, the check's title is narrowed, and the `ceiling_contradicted` docstring says it is silent on fewer such samples. The stated release is what the code does (`DrawRange._overdrawn` counts two overdraws and clears the store) and a new check drives it from 1.5 kW to none. Carry: dismissed: residue stated in the body with its release

## Evidence

RESULT suites at head: features_dhw 34/34, features_model 338/338, features_inputs 184/184, doc_claims 478/478, structure rc=0, class_ratchet rc=0.
RESULT ci_predict --only mutation against origin/main: no red predicted.
RESULT merges: the main merge 5e0a28206b equals git's own resolution; 98ce99f4c7 has the tree of its first parent.
RESULT merge-tree against origin/main d92805c868dc0cd558f0b95c643a9781fc9f41a7: clean.
RESULT claims-only ok. The repair touches no budget, golden, claim, VERSION, manifest or notes file.
RESULT finder harnesses: not re-run. Their figures at ad1ea5dc stand, since the production delta is shown equivalent above.

## Notes

- Note: the earlier `tests / fast (3.14, 4/4)` red (N-swallowed-failure) is gone: tests/class_ratchet.py exits 0 at this head. Carry: dismissed: repaired on main and merged here
- Note: docstring: `DrawRange.learned_max_kw` lists when it returns None and omits the contradicted store. It predates this delta and round 1 did not raise it. Carry: dismissed: the neighbouring function documents the case
- Note: the drivers and probes in ev/ are the reviewer's, not the finder's. Carry: dismissed: disclosure only, nothing owed
