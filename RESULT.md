INCOMPLETE

Live review of R13-NUMBER-DOOR, state at head a9043acc9d0f, merge base 4989674191b5. The head is not frozen.

Findings: three sent, all blocking, all settled by the fixer and closed by my own runs (FOUND.tsv). None open.

How the old and the new reading were compared
- number_door_diff.py BASE HEAD (needs gitpkg.py and NUMBER_DOOR_REPO): 348 places, each asked for a comma, a unit, unknown, unavailable, empty, None, True, False, a list, a dict, nan, both infinities, minus zero, a huge number, 10**400, text with spaces, numpy numbers. Sensors: every key in every unit (degrees C, F, K; W, kW; Wh, kWh, MWh and others) through each of the three sensor readers.
- Every sensor reading answers the same at both ends for every text a Home Assistant state can hold. They differ only for True, False, 10**400 and Decimal, which no state is.
- Other differences outside the group's text are in stored fields and only for values no writer of this integration leaves (numeric text inside a stored list, a count with a fraction).
