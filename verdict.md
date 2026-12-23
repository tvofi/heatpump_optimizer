Fix review: merge 0bcedc392066695cedca491dd193c196b5345ff7

bus-nonce: 4c9f80acc633cee8554d1fb95706aedb
pending-ci: gate

Round 2 of #4811, scope `delta` over 221809091e1037ea0ab4f58f7a372d3a6dd6fa21. Merge base c6dc0116eab50cd39e96cf3ff0bc601df9ee8d00.

## Findings

- Residual: `wood_fuel_ready` (`wood_fuel.py`) still reads the configured wood price with a raw `float()` and no finiteness test; the options form bounds the price, and the what-if path this PR fixes no longer admits one. Carry: dismissed: already recorded in open issue #4710, which names this reader
- Residual: `scenario_offer.py` multiplies a finite recorded price by `scale_p` or `scale_r` without re-testing the product. Carry: dismissed: overflow needs a recorded price near the float ceiling, which no price source delivers

## Notes

Note: body: the `## Unpinned sites` section says the sites are left for `mutation-autofix`; 0bcedc392066695cedca491dd193c196b5345ff7, the bot commit after the body's head 2cf5b7ea95, pins them. Carry: dismissed: superseded by the bot commit
Note: body: the body no longer states the `normalize_*` enumeration rule round 1 re-ran. I re-ran that grep at this head; see Evidence. Carry: dismissed: rule re-run here, no open seam

## Evidence

- Prior block resolved. The `kw_overflow` arm now has a finite `wood_sek` and an infinite `kw` step. Dropping either half of the `simulate_wood_slots` finiteness guard fails `tests/features_inputs.py`.
- Mutants, mine, each in a full copy of the head against `tests/features_inputs.py` (`ev/mutants.txt`, driver `ev/mut.py`): 13 of 13 killed, null (inert comment) green. `overflow_except` and `parsed_guard` die by traceback, the others by a named check.
- Production own-diff of `inputs.py` and `wood_fuel.py` is identical, added and removed lines, to the one reviewed in round 1, and neither file differs between the two heads. The main merge's Python delta outside the card adds or removes no line naming the changed functions, so the review was not widened.
- Finder harnesses, from `origin/r12pre/find/D1-k3`, sha1 equal to the body's: `wood_nonfinite.py` base 2 non-finite answers, 1 raised, 8 NaN steps; head 0, 0, 0; null arm 0 at both. `energy_unit_overflow.py` base 1, head 0; control 0 at both.
- Not re-run in this round: the #4720, #4723 and #4691 finder harnesses (round 1 ran them on identical production files). My `step_ge` and `no_record` mutants cover #4720 and the #4691 record call at this head.
- Enumeration: every `normalize_*` caller in `inputs.py` that multiplies up tests the result; `temperature_c` only scales down or offsets; `price_model.py` was dispositioned in round 1, as was `external_heat.py`; `scenario_offer.py` is under Findings.
- `tests/features_inputs.py`: 174 checks pass. `tests/closure.py no-copies` clean. `tests/features.py`, `VERSION`, the manifest, `RELEASE_NOTES.md` and `tests/golden/` equal the merge base.
- `duplication_copies` is 3 at the merge base and 2 at the head, so the lowered budget is earned by `_begin_recorded`. `score.py --diff` against the merge base: dS +1.3570 IMPROVES. No budget raised.
- `env_drift.py --all`: NO UNCLAIMED DRIFT and NO STALE FIXTURE over 57 scenarios against origin/main (`ev/env_drift.txt`); no claim or golden file is in the diff.
- `git merge-tree --write-tree origin/main 0bcedc392066695cedca491dd193c196b5345ff7` reported no conflict.
- `tests/deployment_shape.py` and `tests/features_model.py` figures in the body: not re-run by me; CI's `fast` shards are green at this head.
- The head commits after the body's code head add this PR's delivery row and nine mutation-ledger pins only.
- `review_packet.py` printed a `head-ready` refusal because GraphQL is unavailable to this seat; the packet was written and CI state was read with `classify`.
- `carry_audit.py check` on this verdict exits 0 with both findings dismissed (#4710 has no roster owner or carry file, so the audit refuses it as a destination). It counts a bullet under Findings in a merge verdict only on a lead word or one of its trigger words: the same two bullets without a lead word counted 0 items, with or without the marker.
- CI at return, after 30 minutes of polling: `classify` prints `WAIT 0bcedc392066695cedca491dd193c196b5345ff7 pending: gate red: none`. `pr-contract` was queued when I listed the check runs; every other job had succeeded or been skipped, apart from the cancelled `cancel-superseded`.
