INCOMPLETE

R13-HELP-PAGE: step 1 of 4, with the review findings on it repaired. Code: refs/heads/handoff-wip/r13-help-page at 643491dcc44e5e6e5fe68ae3ac912c37fa74631f.
Merged (not rebased): handoff-wip/r13-assistant-removal at 0b422d248b, then main at 33fe6194.

## Repaired (failing checks first, in tests/features_surface.py: 14 failed before, 1457 pass now)
- Floor and wanted temperature in force come from the plan's own steps (away, holiday, economy, weekend, mould guard, clock change): A1, B8, note on the page clock, B11.
- Stale only in a solving mode (A2); age and staleness measured when asked; a failed update is said first and nothing is Fine then (B1); not Fine before the first plan (B7).
- Every pump-control setting asked (A3, B6); next hot-water start from the pump's own set-point, silent where none is known (A4); fault text reaches an administrator (point 6).
- A shortfall with no known cause names none (A5, B3); a blocked pump mode is named on any symptom (A7); no program codes or holes in sentences, six languages (A8, A15); names of settings and switches (A9, A10).
- A plan under its lowest is said so, and no limit is no longer claimed absent (A11); lower floor judged too (B2); no house sensor not called silent (A12); dead room thermometers named, numbers kept (A13); no shower minutes under 40 C (A14); no need from a mode with no plan (B4).
- Heat-pump-only meter (B9), after a reload "not read" (B10), 2 of 96 steps not Fine, set-up power sensor not advised, translation differences, the comment's owner.
- tests/config_flow_steps.py passes (1448): help_page named in the nightly resubmit and in the pages without a registry row (D2).
- probe.py and mine.py were run at this head's code (last refactors after; surface checks re-run). mine.py case dst2 no longer runs: it calls the private _lowest_point with its old signature; the probe.py clock_change case covers the day.

## Open findings
- B5 in part: with zone groups no sensor is judged against the house's lowest, but a group's own lowest is not judged, and the sensors row counts only the configured input sensors.
- While updates fail, the reason, water and plan rows still show the old values as Shown; the choice row repeats "not read" four times.
- Sibling of B1, not changed: notifier.py takes plan_stale from the payload.
- C1 (cold alarm and page judge two floors): needs message-path on main; carried to it. C2, C3: step 3 and 4. C4: not done. C5: help_page.paths unchanged as the one owner.
- D1: coordinator._reading_ok stays moved to plan_start.reading_ok; message-path's side follows at the later merge.

## Roster carry of 2 January (handoff/audit-r13-roster 9336ab8f8b)
- Smaller points: fixed here (weekend, pump meter, reload sensors, clock change, comment owner).
- Two floors for one reading, and FIRST-HOUR reading help_page.paths without an after edge: carried to message-path and to the roster's owner; this seat writes no roster.
- A sentence above the sensor list that nothing steers the pump: not in this change (step 1 has no such list); carried to the input-ranking group.

## Not built
Step 2 (9 rows and the report, setup history), step 3 (prices, forecast, notices), step 4 (commands, refusals), versions row, card tab, the design's two carries, the AI box. No kind-of-house null control for the plan was run; coordinator.py is unchanged by this seat.

## Checks
- structure.py FAILS two rows: class_excess_loc 13926 > 13920, module_excess_loc 16588 > 16556. The recorded figures are the merge driver's sum of both sides; the removal base measures and records 13930 and 16588, main 13936 and 16625. NOT re-recorded: a command that did so was stopped by the session's permission check, and a raise is not the seat's to take. Needs the lead's or owner's ruling, or a payment.
- Architecture score against the removal base: dS -0.0283 WORSENS, inadmissible (coord_footprint 2070->2111). Not paid.
- closure.py no-copies passes. doc_claims.py exit 0.
- entities.py: against the base, 3 new failures, all closure classification of help_checks.py, help_page.py, plan_start.py, store_probes.py.
- NOT run: closures recording, mutation pins, scoped gate, golden/env drift (tests/golden/config_flow.json moves and needs its claim), comment ratchet, prepr.
