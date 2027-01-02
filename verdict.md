Design review: approve 93c0c40511ccb078b4b4c4313657ef9f2d61b205


# R13-INPUT-RANKING, second reading: the delta from 9d9f0261843a and the nine points

Read: 93c0c40511 (01.42 UTC). The -wip twin a647879b82 (01.23) is older. The fixer may start. The shape holds: one ordered table, one function, three rankings gone. Notes 1 to 3 change what a home is told and are not optional; each is a line.
Runs: the prototype on b98e37619a, with the table rows the note adds after the first review, on twelve homes (`runs/as-written.txt`; with my changes `runs/with-notes.txt`). "Read" marks a point without a run.

**The nine points.** 1 the meter's place in the first setup: met. 2 the frequency sensor: met, but for note 2. 3 `needed`: met, but for note 3. 4 zone groups: the indoor row is met; the zones' own row cannot be built, note 4. 5 no switch: met. 6 event loop: met; every save that changes a setting reloads the home, so "once at load" cannot go stale (read). 7 the placeholder: met. 8 headings and the sentence on the basis: met. 9 the zone editor's stars: met, all four lines are there (read).
Of the later points, 10 to 14, the note answers none: notes 1, 5, 7, 8 and 9.
**One source of truth.** After this group no second list stands in the card or the entity; the typed "recommended" is the one left, note 5.

## Notes for the builder

1. COP sensor, or heat and electricity counters: the home is still told "The pump's efficiency is not learned", though it is measured (run, both). Where `probe_install(config).cop_measured(False)` is true the row says only "No saving can be measured." A COP sensor marked as the maker's estimate keeps the whole sentence (run).
   Carry: R13-INPUT-RANKING (point 10)
2. A pump declared on/off is told that a frequency sensor is enough; with one added it still learns nothing (run). The frequency row's gate must ask whether `learner_unmetered` is None once the sensor is there, and the meter says "either one" only where that row stands too.
   Carry: R13-INPUT-RANKING (point 2)
3. Wood furnace and a buffer used as a store: the buffer probe stands twice, under Needed and under Helps (run). `missing` keeps the first row of a key. The entity's count depends on it. Test it.
   Carry: R13-INPUT-RANKING (point 3)
4. A zone's own thermometer (`sensor_entity`) has no field: `zone_flow.py` asks for the zone's rooms, and `build_groups` keeps the sensor "as stored" (read, also in the newest zone branch). Such a row would send people to a page where they cannot do it. Line 75 says it is ranked, line 87 that it is not: follow 87, so a key stays one setting, and change only the indoor row's gate. The row comes with the field.
   Carry: R13-NZONE-FORM
5. The typed "recommended" goes from all three texts, as the plan orders: hot water tank, pump online, and the name of the frequency sensor. Online keeps its reason, not its rank.
   Carry: R13-INPUT-RANKING (point 12)
6. First setup: hot water, floors and store are asked after the sensors page. Write the condition into the sentence for good ("If the pump heats your hot water, ..."), and let `page` show a row whose question is still open. Otherwise test 1, same sentence on both pages, contradicts the shape. Without it the tank sensor, one of the three that help most, is missing there (run).
   Carry: R13-INPUT-RANKING (point 1)
7. Floor return: `little`, after the meter. Its eight runs give -83 to 2,331, three of them below zero; the meter now under it gives 336 and 524.
   Carry: R13-INPUT-RANKING (point 14)
8. "Optional.": the first review counts 88 of 120 empty rows without it, the note 42 of 72. Count again before commit 3 and say which rows the rule is for.
   Carry: R13-INPUT-RANKING (point 11)
9. R13-ALL-WELL comes first in `sensor.py` and moves the helpers deleted here to `topology.py`: look for them there.
   Carry: R13-INPUT-RANKING (point 13)
10. Keep the rows at load, word them when shown, so a change of language needs no restart. The card reads one copy: `setup_topology.sensor_gaps`, since the entity can be switched off.
   Carry: R13-INPUT-RANKING (point 6)

## Decided in the owner's place (ruling `clear-first-setup`, 31 December, and one source of truth)

No sum of money beside a sensor; the meter stays out of the first setup; a star only where a field is empty and must be filled; the entity counts sensors. All four as the note recommends. The step-input group may plan on `missing` as the note gives it.
Not done: card, translations, fixtures, `worth.py`: taken from the note.
