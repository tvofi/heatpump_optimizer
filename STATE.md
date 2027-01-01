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
