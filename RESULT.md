INCOMPLETE

Live review of R13-NUMBER-DOOR, state at head d68f8e976882, merge base 4989674191b5. The head is not frozen.

Findings: four sent, three blocking and one note, all settled by the fixer and closed by my own runs (FOUND.tsv). None open.

How the old and the new reading were compared
- number_door_diff.py BASE HEAD (needs gitpkg.py and NUMBER_DOOR_REPO): 348 places, each asked for a comma, a unit, unknown, unavailable, empty, None, True, False, a list, a dict, nan, both infinities, minus zero, a huge number, 10**400, text with spaces, numpy numbers. Sensors: every key in every unit (degrees C, F, K; W, kW; Wh, kWh, MWh and others) through each of the three sensor readers.
- Every sensor reading answers the same at both ends for every text a Home Assistant state can hold. They differ only for True, False, 10**400 and Decimal, which no state is.
- Other differences outside the group's text are in stored fields and only for values no writer of this integration leaves (numeric text inside a stored list, a count with a fraction).
- One difference a person can meet, and it is the better answer: unreadable text in a weather row ("1,23", "unavailable", "") now reads as no value when the forecast is fetched. Before, the row was kept, and with no outdoor sensor the page showed 5.0 degrees for that hour; now it shows no value, and the humidity comes from the nearest row that has one. The plan's own series are the same.
- life.py TREE HOUSE CYCLES OUT lives a whole house for days with 6 per cent of its sensor readings misspoken, and compares every published value, call and stored file of the two trees; life_feeds.py does the same with the price, weather, sun and solar-power sources misspeaking too. The plain house: 288 quarter-hours from new and 64 more from the files v12.0.0 left, no difference in either.

What holds the change
- putback.py puts the old body of each changed function back, one at a time: 97 of 107 turn the new check red. The ten others are old reads the check never counted, or a bare float() under another name, which its text says it cannot see.
- without_fix.py runs the change's own rows over the old code: 35 of 35 and 18 of 85 fail there, all pass here. The other 67 hold what is the same at both ends.
- tests/finite_boundary.py 167 of 167 and tests/guard_pins.py pass at a9043acc9d0f, tests/class_ratchet.py at d68f8e976882.
- The reason given for each listed site was read against its code and holds.

Left: the other houses, and at the freeze the mutation table, the closures and the scoped gate.
