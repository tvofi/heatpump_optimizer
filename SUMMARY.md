STATUS: PARTIAL

Checkpoint: 32 of 34 verdicts written; D17-k1-D2 and D17-k1-D3 pending.

## Notes so far
- D17-k2-1 (confirm): strings.json (expected sun comes from the irradiance source, not this sensor) and docs/configuration.md:87 (the sensor stands in for the whole horizon when no forecast is held) contradict each other; the measured behaviour matches configuration.md:87. The judge may rule it a documentation conflict (D5/D6). It is reached only with the forecast missing and the weather entity as the irradiance source.
- D17-k1-E2 (confirm): the proposed fix is incomplete for the combi tank. The reset also returns the buffer tank volume to 35 L, so the combi store stays inactive even with the combi flag in `_WIRING`.
- D17-k2-2 (confirm): narrower than claimed on the questionnaire branch (only dhw_setpoint and heat_pump_max_power are lost); wider on the raw-values branch (5 of 6 questionnaire-derived fields revert).
- D17-k1-E1 (confirm), out of scope: changing any answer on Quick setup rewrote a stored 800 L wood tank volume to the 500 L default.
- D17-k1-E4 (confirm), fix caveat: thermal_model.py:1155-1158 makes the presence of these keys the trigger for two-zone under "auto", so a fix must keep preset-derived single-zone writes from flipping houses to two-zone.
- D17-k2-5 (confirm): severity low to medium; at defaults with realistic negative prices the overshoot is under about 0.13 K.
- D17-k2-7 (confirm): the open-window relax path shows the same defect (14.41 °C planned), which the finder did not run.
- D17-k3-8 (confirm): the finder harness depends on the wall clock. Unfrozen at 16:53 UTC it read 0 in both arms because the current step was not a space step. Frozen at 10:07 UTC, the unedited harness reads 1 at baseline and 0 perturbed, so it is not void. Across 12 times of day, 13 of 13 space steps under Block Space Heating left the pump in Heating with its supply switch on while published power was 0. The finding cites README line 786; the row is at 787.
- D17-k3-9 (confirm): severity closer to low-medium. The only attribute that changes between solves is released_space, whose step indices shift at every solve.
- D17-k3-11 (confirm, partial): the secondary clause that no notification follows for the whole episode does not hold. Once the clock passes the stamp the input reads fresh, and a later age-out fires a second event (age 190) that renders. The loss is permanent only while the device keeps reporting stamps ahead of the clock.
- D17-k3-10 and D17-k3-11 own harnesses need jinja2 (the seat installed it into a scratch library path, not into the repository).
- D17-k1-B4 (confirm): both harnesses (finder's and own) hold the tank sensor at a fixed temperature, so the stretch lengths are upper bounds. The mechanism does not depend on that: the lease is keyed on the plan step's duty in `_leased`, before `_share` splits the step. COMMON.md's "wrong comfort silently" could support critical.
- D17-k1-A2 (confirm): only docs/configuration.md:1666 makes the promise; strings.json help does not.
- D17-k1-A1 / D17-k1-B1 (confirm): the severity scale could support higher (A1 is wrong money silently); the finders' ratings are kept.
- G1 own harnesses run from the worktree as `PYTHONPATH=tests/hastub python3 <path>/harnesses/<id>.py`.
- D17-k3-3 (confirm, low, band only): the solver's band is 14.5 °C on 36 of 96 night steps (15.0 with the fix), but the planned room temperature shows no measurable consequence (minimum 14.99 °C either way). The same mechanism as D17-k2-7, which found 14.50/14.41 °C planned in its own scenarios; the judge may merge the two.
- D17-k3-4 (confirm, low): the enforced threshold is 1 published step, not 4. The README documents a learned price prior for unpublished hours, which makes "available" arguable.
- D17-k3-5 (confirm, low/hygiene): with entry_id omitted on a mixed install, neither entry gets the call.
- D17-k3-6 (confirm): own grading low (the press can be re-armed; the extra fit stays inside comfort limits); filed medium.
