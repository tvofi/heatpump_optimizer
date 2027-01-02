INCOMPLETE

Live review of R13-SEAM-FEEDS. Newest head read: c2e4dd36ed1af036a7c4f733990edfe2d1ebce13, base c30f79a4c5. No verdict: the head is not frozen.
Every finding with its numbers is in FOUND.tsv, the probes and mutants.tsv are beside it. Run one with HPO_TREE=<checkout> python3 <probe>.

Blocking: none open. F1 and F2, sent at e560bb5d76, are settled by my own runs at 9e7bf466d9 and c2e4dd36ed.
Notes open: F3 (sent) and F4 to F9 (in FOUND.tsv only, not sent to the builder).

## The main questions, base against head
- 5 degrees: with the weather entity, a forecast, a thermometer or a stored reading of the last seven days, no plan, state or sample stands on 5.0 any more (pA, pR, pW: 30 kinds of case). Left: the house where nothing was ever known (F6).
- Prices: 10 entity cases over midnight and 19 kinds of Tibber reply over 36 h (pQ, pP) give the same rows as the base but for the repairs: a cent unit reads 0.1612 instead of 16.12, and a refused token in an HTTP 200 or 400 asks for a new one at once. An hour or a day missing inside a list is still filled from the row before without a word, as at the base.
- Clock changes: 440 cases of weather rows through both (pX) give the same steps as the base.
- Weather dead for two days (pW, hour 1 to 70): one warning, a notice from hour 7 to the first good forecast. Without a thermometer and with the entity alive the plan is 0.4 K off at 49 h (base 7.6); with the entity silent 7.6 K at both ends (F5).
- Detectors after a restart (pD): 1200 random lives with broken stored values and clock steps, no difference from the base. I have not counted how often each latch was on.
- What a person is told: F7 is the one gap found. Two entries with dead weather share one notice here, which names the last one read and ends when both answer.

## Read to the end
The package's diff up to c2e4dd36ed with callers and readers, and the group's own checks up to 9e7bf466d9. The finders' harnesses for the cent unit, the negative sigma, ECL110, Open-Meteo, the Tibber shapes, the token, the cycle faults and the weather fallback show the fault at the base and not at the head.

Left: a frozen head with the scoped gate, mutation table and closures; the survivors of F9 against the other suites; the harnesses for the doubled last stamp and the held part of weather_unusable (they name functions that are gone), static_seams, bronze_silver_checks and open_meteo_scan; the join with R13-SEAM-NOTICES (F7); a count of active latches in pD; unread: debugger.py's configuration path, the parsers of open_meteo.py outside the diff, the changes of tests/features.py, features_plan.py, guard_pins.py and entities.py, and the checks added to features_cycle.py after 9e7bf466d9.
