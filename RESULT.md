INCOMPLETE

Group R13-HELP-PAGE. Live review at head c226d3c9c0c14913df58b544f203c3144fc1ae93 (group base 953233033), which is step 1 of 4: 13 of 28 rows.
No verdict: the head is not frozen, and steps 2 to 4 are not written. At this head the answer would be request_changes.

Points, each with file and line, house, numbers and command in FOUND.tsv (this ref). Run `HELP_TREE=<checkout of the head> python3 probe.py <case>`; OUTPUT.txt is its whole output.

Blocking
1. Rooms are judged against the configured lowest temperature, not the one in force (away, holiday, economy).
2. Comfort and Boost: "Not now: the plan is too old to follow." for good, while the program commands the pump.
3. The pump's fault text reaches nobody, though action, docs and design promise it to administrators.
4. The options page always asks symptom a: Fine "Its mode allows it." for a pump whose mode has hot water off.
5. Program codes stand in the sentences in all six languages.
6. The combi advice names two settings by names that do not exist in sv, de and fi.
7. Danish name of Away; "extra heat" reads as the Second Heat Source in sv, nb and da.
8. "No limit holds the pump back in this plan." with quiet Off hours in the plan.
9. "The house sensor does not answer" in a house without one.
10. A dead room thermometer is told nowhere, and the other rooms are renumbered.
11. Sentences with holes, among them the first row of a house that only plans.
Notes: 12 to 15 in FOUND.tsv.

What held
- Keys and placeholders are the same in six languages; the menu entry is there in all six.
- A member's page holds no entity id, room name or fault text; an administrator's names the sensor.
- Off mode; two zones with a dead lower sensor; zone groups; pump offline; peak tariff without a counted peak; fuse; frost at -12 °C; entry not running.
