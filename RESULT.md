INCOMPLETE
R13-MESSAGE-PATH, live review against the design da1a06c1d6. Newest head run: 71509efd5d. The builder has not frozen a head, so there is no verdict.
Sent while it was built: 5 blocking findings and 2 notes, M1 to M7. All seven are corrected, each closed by my own run (FOUND.tsv). No blocking finding is unsent; the notes N1 to N4 in FOUND.tsv are not sent.
Healthy house, no alarm: 21 houses with an unheated zone 0 alarms; a failed price read a day for a month 0 messages. The comfort message still comes where the plan dips 0.04 K under the minimum (N1). No whole year was run.
Each fault once, in time: a house at 15.0 without prices, real core: one alarm within the first failed refreshes. A dead pump over a winter was not run by me.
Quiet hours over a restart: 17 cases and 4 long stops all reach the phone; real core too, at 0a45ec7175.
A cold alarm never from a predicted room: read in cold_watch and pump_schedule, only this cycle's readings go in. By reading, not run.
Old blueprints: the five older events are the same as main's over 5084 random payloads in 160 runs with restarts.
Phone service gone or renamed: Home Assistant's own repair, real core; a name without its domain now works.
Six languages: the alarm, event and button texts are complete in all six; notice titles read in en and sv, in de and nb in part.
Notifications off: the integration only raises an event and sends nothing itself. By reading; no update from a stored v12.0.0 home was run.
Probes: PYTHONPATH=tests:tests/hastub python3 p_*.py from the root of a checkout; core_*.py <case> <empty dir> <port> in a real Home Assistant core.
Left: the verdict on a frozen head; 0a45ec7175..71509efd5d is run through the probes but not read; a healthy winter and a dead pump (36 h stall rule, weekday absences, holiday dates, mold floor); an update from v12.0.0; what a message carries beyond the home's own page; titles in da and fi and the rest of de and nb; an indoor sensor that is unavailable from the start; my own mutants of step, due and Outbox.
