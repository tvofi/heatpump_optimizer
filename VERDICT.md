Fix review: blocked 22e34a8a6be641447278d393af11df094dd1ad3b bug: hybrid settlement still poisons the month on DHW/short/unavailable ticks and the refill cap still leaves the start gap uncapped and clips DHW with the space boiler price

bus-nonce: fd94265f9b7dc59c4bc633704330bad5

Round: 2 (delta over reviewed head 72302d372700a08ab742bba535c8a99bc85d4f76)

## Block

The delta 72302d37..22e34a8a is two `ci: merge main` commits (6c87e6ea, 22e34a8a) and no branch-own commit; `review_carry.py` prints CARRY and the PR's own `custom_components/` diff (three-dot against each merge base) is byte-identical at both heads (ev/meta.txt). Neither blocking defect of round 1 is addressed, and both reproduce at this head with the round-1 probe (ev/repro_probes.py, driving the real `Coordinator._update_current_state()` and `_record_accuracy()`), output in ev/repro_probes_22e34a8a.log:

1. Monthly hybrid settlement (`custom_components/heatpump_optimizer/coordinator.py`, `custom_components/heatpump_optimizer/hybrid_source.py`): one interval with no observed hybrid interval (DHW, 5-min refresh, disable between t0/t1, before first solve, cooling start, boiler turned on, power sensor unavailable) writes `unpriced_hrs` and locks the month at `savings_sek=None`, `saving_hybrid_cost=not_counted`, still after 4 clean space intervals (`[A3_after_4_clean_intervals_still_poisoned] ... fuel_sek={'hybrid': 13.6} savings_sek=None saving_hybrid_cost=not_counted unpriced_hrs={'sum': 0.25, 'count': 1}`).
2. Terminal refill cap (`custom_components/heatpump_optimizer/optimizer.py`): `_start_gap_cost` is left uncapped, so `predicted_savings` exceeds `baseline_cost` (`[cold_start_18C]` baseline 99.7145, predicted_savings 152.9923; `[matched_start_21C]` 109.9223); and the `include_dhw=True` call clips a 10 K DHW deficit from 3.1273 SEK to 0.1160 SEK at the space boiler's 0.05 SEK/kWh.

## Evidence

- ev/probe_diff_vs_72302d37.txt: 3 of 15 probe lines differ from round 1, only in the `obs_interval` second component of the clean-interval baselines (A1, B1_before, C1_before: 2.7521 -> 2.6062), from main's merged code; every poisoned/locked outcome and every optimizer figure is identical.
- CI: `merge_train.py classify 22e34a8a6be641447278d393af11df094dd1ad3b --pr 4295` -> `GREEN 22e34a8a6be641447278d393af11df094dd1ad3b pending: none red: none` (rc 0, ev/classify.log). CI green does not detect either defect.
- `git merge-tree --write-tree origin/main 22e34a8a6be641447278d393af11df094dd1ad3b` rc 0: merges cleanly.
- Not re-run this round: mutation proof, harness at both ends, claim files, VERSION check; the PR's own diff is unchanged since round 1 and the block stands on the reproduced defects.
- RESULT verdict=blocked head=22e34a8a6be641447278d393af11df094dd1ad3b round=2 defects_reproduced=2 delta=main-merges-only
