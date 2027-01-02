INCOMPLETE

Group R13-HELP-PAGE. Live review at head c226d3c9c0c14913df58b544f203c3144fc1ae93 (group base 953233033), which is step 1 of 4: 13 of 28 rows.
No verdict: the head is not frozen, and steps 2 to 4 are not written. At this head the answer would be request_changes.
Docs: docs/configuration.md and the action's description promise the pump's fault text to administrators; true only when point 6 is mended.

Each point has file and line, house, numbers and command in FOUND.tsv (this ref). Run `HELP_TREE=<checkout of the head> python3 probe.py <case>`; OUTPUT.txt is its whole output.

Blocking
1. "Lowest allowed" and "wanted" are the configured everyday figures, not those in force: away, holiday, economy, weekend, mould guard.
2. Comfort and Boost: "Not now: the plan is too old to follow." for good, while the program commands the pump.
3. A dead heating set-point: Fine "Yes, through pump_control.", and nothing on the page names it.
4. "The pump starts heating water by itself only below 48.0 °C" where the pump's own set-point gives 23 or 38.
5. A shortfall without a known cause: "No: up to 1.13 °C below it, because of -."
6. The pump's fault text reaches nobody, though action, docs and design promise it to administrators.
7. The options page always asks symptom a: Fine "Its mode allows it." for a pump whose mode has hot water off.
8. Program codes stand in the sentences in all six languages.
9. The combi advice names two settings by names that do not exist in sv, de and fi.
10. Away in Danish, "extra heat", "pump control" and "the download" are not the names the person finds.
11. "No limit holds the pump back in this plan." with quiet Off hours in the plan.
12. "The house sensor does not answer" in a house without one.
13. A dead room or zone thermometer is told nowhere, and the other rooms are renumbered.
14. A tank at 30 °C: "about 16.7 min of shower".
15. Sentences with holes: the first row of a house that only plans, and every "Not in 3 of 5 steps" without a start hysteresis.
Notes: 16 to 21 in FOUND.tsv.

What held
- Keys and placeholders are the same in six languages; the menu entry is there in all six.
- A member's page holds no entity id, room name or fault text; an administrator's names the sensor.
- A house where all is well, seen with a switch and a tank only and with every sensor set up: no row says Look here.
- The known-weakness text says what the release notes of version 12 say, and only for two zones on one store.
- Off mode; two zones with a dead lower sensor; pump offline; a dead pump switch; peak tariff without a counted peak; fuse; frost at -12 °C; entry not running.

Left: steps 2 to 4 (15 rows, the report, the card tab) do not exist yet and are unread; whole suites, mutation table, plan-identity null control and closures were not run here; none of the 21 points is settled, the head has not moved.
