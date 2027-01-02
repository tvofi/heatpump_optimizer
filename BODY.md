What the house learners take as evidence, decided in one place each. An interval now has one answer: seen by the duty reading, shown by the tank's own rise, asked by the plan alone, or missed. A missed interval teaches nothing. The plan's word stays the weakest evidence where no sensor can see.

- **Between two reads (#5347).** A fault, an offline pump, cooling, a stove or a defrost that came and went between two updates refuses the sample around it when it stood for over a twentieth of that sample. One listener on those slots replaces the coordinator's defrost listener. An online signal that drops out at least every three hours, for over three hours, counts only by what each update reads, and so does another state that passes at least once an hour, so a poor connection does not stop learning. Where the pump names its duty, the words it says between two updates are heard as well, so a rest or a defrost is seen and is no gap.
- **Defrosts.** What replays an interval keeps it: the learned defrost loss carries what it cost. What reads the water, the draw or the room at the instant refuses one that stands or ended at most 30 minutes ago. Metered heat refuses only one that stands. The heat curve's supply figure and a COP without metered heat were asked as replays and are now asked as instant readings.
- **Hot water the plan never asked for (#5175, #5132).** A charge under an idle plan is booked as hot water. A counter that reports late is split over the time since its last step.
- **Sensors (#5120, #5374, #5375, #5372).** One row per learner names its keys and sensors. Another temperature sensor voids what was learned on it. A replaced meter voids what this install learns on it, the heat loss and the pump efficiency together where both rest on the same heat; an added or removed meter voids nothing by itself, as before. The kW per Hz map goes with its power meter. The guide says what to press after a sensor was moved.
- **Settled losses (#5373).** One sample pulls a settled heat loss by at most three tenths of its value per hour it spans, a zone's ratio likewise once it has travelled 99 % of its way. The approved design said two tenths; at two tenths the boost replay's settled level moved from 1.048 to 1.0615 and left its bound, at three it stays.
- **The count rule.** A stored value whose own count is 0 is no evidence: `fabric_learning.taught` answers for every counted scalar, from the store and from a snapshot.
- **Small.** Snapshot days stay healthy through defrosts, boosts, cooling and stoves (#5412). An on/off compressor no longer claims a frequency write (#5098). Hot-water promises are dropped on leaving and on coming home (#5349). Humidity is read from a forecast row at most an hour and a half away. An idle interval at the pump's learned resting draw teaches the house learner.

**On updating.** No store version moves and nothing is voided by the update. A heat loss or zone ratio stored with count 0 returns to the configured value; that includes a refit accepted before this release in a house whose learner had no sample yet. A settled heat loss follows a real change of 30 % in at most five days.

Closes #4749
Closes #4750
Closes #5098
Closes #5120
Closes #5132
Closes #5175
Closes #5347
Closes #5349
Closes #5372
Closes #5373
Closes #5374
Closes #5375
Closes #5412

## Head

@HEAD@ , on `handoff-wip/r13-learner-laws-wip` at 44c950a210, over `main` at 4989674191b5.

## Mutation proof

@PROOF@

## Null control

`dev/audit/harnesses/r13_learn_evidence.py houses`, no event, 200 half hours, 15 kinds of house (one and two zones, with and without hot water, buffer probe, mode, power meter and heat meter, a dead lower probe, manual valve, radiators, combi store): folds are equal on the base and here in all 15, learned scales in 13. In the two houses without a power meter the scale is still on its way after 200 samples and stands 0.0002 apart.

## Figures

@FIGURES@

## Red checks

none

## Forward-carry

@CARRY@

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
