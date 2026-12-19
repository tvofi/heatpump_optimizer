STATUS: FINAL

# R12 pre-intake: D17 verifier, lens 2 of 3 (V2 independent measurement, verifier.md steps 2 and 4)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, in detached worktrees with each finder branch's harness files overlaid. Input: every finding in r12pre/find/D17-k1 (16), -k2 (7) and -k3 (11), 34 in all.

For each finding: the finder's harness was re-run as its header states, and its perturbation and null control were run, with the readings quoted in verdicts.jsonl. An independent harness was then written from the documented promise (README.md, docs/, strings.json) with its own metric definition, and run. Six opus sub-seats did the work in parallel on a 4-core box (load1 between 0.75 and 2.7). Every reading is a count or a model value, so none depends on contention. No production file was left modified.

## Result

| verdict | count |
|---|---|
| confirm | 34 |
| refute | 0 |
| void | 0 |
| dropped (security/privacy) | 0 |

Every finder harness moved under its own perturbation. D17-k3-8 does so only at a time of day whose current step is a space step: frozen at 10:07 UTC it reads 1 and 0 perturbed; unfrozen at 16:53 UTC it read 0 in both arms. Spot re-run by this seat: harnesses/G2/D17-k1-D1.py gave refused=24/48 and misfee=24/48 for a second line starting with a digit, and 0/120 otherwise, matching the sub-seat's reading.

Independent harnesses are under harnesses/G<n>/<finding-id>.py. Run each from the export root of the baseline with the finder files overlaid: `PYTHONPATH=tests/hastub python3 <path>/harnesses/G<n>/<id>.py`. Helpers sit beside them: G2/own_rig.py, G3/_l2_reset.py and G5/_k33_check.py. Some reuse the finder's rig (for example k2 c_rig.py) only to build the coordinator; their metrics and scenarios are their own. The G6 harnesses for k3-10 and k3-11 need jinja2 on sys.path; this seat used a scratch library at ../../jlib relative to the harness.

## Notes for the judge (severity, scope, partial clauses)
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
- D17-k1-C1 (confirm): planned energy at away 5 °C goes from 0.79 to 67.50 kWh. COMMON.md's "wrong money silently" could support critical.
- D17-k1-D3 (confirm): a wrong published value (the label idle_fuse, which also reaches the comfort_at_risk event's cause) is high by COMMON.md's letter; filed medium.
- D17-k1-C2 (confirm): the finder's home null arm runs outside the perturbation patch, so it gives scale only, not a perturbed null.
- D17-k1-C3 (confirm): the weekday control moved from 9.25 h to 11.25 h under the perturbation. That is the day/night half of the claim.
