INCOMPLETE

R13-HELP-PAGE, step 1 of 4 only. Code: refs/heads/handoff-wip/r13-help-page at c226d3c9c0c14913df58b544f203c3144fc1ae93.
Base: handoff-wip/r13-assistant-removal-wip at 953233033 (merged, not rebased). main (33fe6194) not merged here.

## Built (step 1)
- plan_start.py: what was read when a plan was made, kept by HubWriteBuffer.commit (PlanStart).
- help_checks.py: 13 rows (run_pump, plan, sensors, why_heat, why_water, obeyed, pump, holds, your_choice, rooms, hot_water, plan_cold, plan_dhw).
- help_page.py, options page "help_page", action troubleshoot (members read; where only for administrators).
- Texts in strings.json and six translations; README and docs counts and sections.
- store_probes.py: the probe mapping moved out of tank_memory.py so plan_start imports no Home Assistant.
- Checks in tests/features_surface.py (1443 pass): a table of evidence trees, every Fine loses Fine without a proof, texts in all languages, plan start with a silent sensor, audience, action, options page.

## Not built (named, not dropped)
- Step 2 (9 rows and the report, setup_history), step 3 (prices, forecast, notices; link_log, open_meteo), step 4 (commands, refused; command_log, refusals), the versions row and the card tab. So R is empty and no "since" time is shown.
- The two carries on this group: the card tab's own note, and tying the known-weakness sentence to the season (unchanged: it shows in any season).
- The AI box (ADR: only if its test passes): not built.

## Deviations from the design
- The away text says no "set by {kind}": no fact for the kind was available.
- "No plan since the start" shows no start time (no record keeps one yet).
- The checks live in features_surface.py (brief: features_* files), not tests/help_checks.py.
- tests/doc_claims.py and entities.py anchors moved for a fourth read-only page; one P2 disposition added (help_page.py::paths lists the switch, reads no state).

## Checks, and what is not run
- structure.py: pass; four improved rows recorded. closure.py no-copies: pass. comment ratchet: pass (before the last merge).
- Architecture score against the base: dS -0.0146, WORSENS, inadmissible: coord_footprint 2070->2091 (help_page's functions that take the coordinator). NOT paid. It needs a payment or the owner's ruling before a pull request.
- entities.py: compared with the same script on the base at 8e596873 (39 failures there). New here and still open: the closure classification of help_checks.py, help_page.py, plan_start.py, store_probes.py (3 checks). The options-sweep fix was made after the last full run and was not re-run.
- doc_claims.py: last run was cut at 200 s; not run to the end. Its new anchors are unverified.
- NOT run: scoped gate, closures recording, mutation pins (mutation_table.py), golden/env drift (tests/golden/config_flow.json moves and needs its claim), the plan-identity null control, prepr.sh.
- Hand mutants against features_surface.py: proof check, start_read, today's reading as the start, commit keeps nothing, audience, result order, tank key: each turns it red (tank key after an added check).
