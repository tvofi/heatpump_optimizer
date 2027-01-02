# fix-r13-sysid-one-fit: state

Done
- sysid.py: one-state fit, `_one_state_ua_halfwidth`, `_slab_fit_used`, `sensor_drift_c_per_h` removed; wind and rain reach the candidate and sizing plants; one zone group sized on its group mass.
- Tests moved or retired (features, features_model, guard_pins, dst_checks, replay, entities, mutation ledger).
- Finder m2 preset sweep at both ends: wind 5 m/s admitted over 10 % goes 104 -> 0; calm arm identical on 360 presets.
- Carries 0 and 1 (long interval sweep/probe) do not reproduce.

Next
- coordinator.py one-line weather argument is NOT committed yet (last commit of its own): `house=HousePlant.of_params(params, self._current_weather())`.
- features.py / features_model.py full runs, harnesses m5/m6, structure, no-copies, doc_claims, gate, closures, pins, BODY/TITLE/RESULT.

Ruled out
- Pricing the COP in the told half-width: refuses unmetered installs; the plan divides by the same COP.
- Merging step-kernel-wip again: it has not moved since branching (10023b669a).

## Update (head 0042f862fe772b8d4b7620a2df2eb1b77896e7da on handoff-wip/r13-sysid-one-fit)
- coordinator.py's one-line change is committed (`fix: hand the experiment the wind and rain now`), a commit of its own.
- step-kernel-wip merged twice (696222f63b, 4f22da566f). Measurements run again after the first merge: structure, no-copies, archscore, comment ratchet. After the second: structure (re-recorded), comment ratchet. The gate is running on this head.
- Live review F1 (sizing on default sensitivity), F3 (one-group radiators given a slab), F2 (told weather now priced) answered, with failing checks first.
- Left: gate, pins (mutation_table), archscore on this head, BODY/RESULT, Fix done.

## 01:49Z
- Work in progress is handoff-wip/r13-sysid-one-fit at 0042f862. Open: live review note 5 (rain priced at nothing above 2 mm/h; a windy night must wait, not abort). Fixing now, failing checks first.
- Then: gate (`GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=<merge-base> ./tests/run.sh`), `mutation_table.py --scope changed --pin-killed`, `--max 0`, archscore, BODY/RESULT, `Fix done:`.

## 07:50Z
- Head a07f650a2cf5a2355c7736de62bbbfa74754a383 on handoff-wip/r13-sysid-one-fit (pushed). features.py (6417), features_model (1240), structure, no-copies, comment ratchet, doc_claims pass on it or its last edits.
- entities.py: one red (replay sysid night windy) fixed in tests/replay.py; not rerun alone, the gate covers it.
- Running: the scoped gate. Then: mutation pins (`--scripts` without features.py first: features.py exceeds the pool bound and makes the run INCONCLUSIVE), archscore, BODY figures, `Fix done:`.

## Done
Fix done and published; nothing runs.
