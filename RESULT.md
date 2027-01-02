Design done: 1597c59d6340c1b3d0609e72dbee5e6aa82e6364

Group R13-NZONE-VALVE-HOUSES. The note is dev/audit/rounds/round13/DESIGN/r13-nzone-valve-houses/design.md on design/r13-nzone-valve-houses, with its harness and every output under spike/.

**Result: the gate does not open yet.** Lifting it on main's readings costs 19 more than today in two of the five houses, in every weather. With three readings repaired and each plan also starting from the last one's ceilings, all five houses are cheaper on average (by 0.3 to 18, nine weathers), but one weather of 45 is worse than today (equal rooms, +4.8). Until that is gone every house behind a valve keeps today's plan and reads `throttled_valve`.

**Found on the way:** an outlet sensor 2 K low makes main's plan stop heating the tank. It has its own hotfix (handoff-wip/r13-outlet-offset). The rule in the note is the third form; the first two each found a wrong offset once. Newest code: class Scale in spike/valve_houses.py.

## Decided in the owner's place
1. The gate stays shut although the average is better in all five houses: no kind of heating system may be worse off.
2. A home that does not use room control keeps today's plan exactly. The better readings alone would make some homes cheaper and some dearer (up to +10 in one weather), so that is a separate question.
3. During the trial days the better readings go to a fresh copy of the same learner, and the pump follows today's plan. The copy takes over at the first write. I count that as one learner, not two.
4. While one house type fails, all houses behind a valve wait: nothing a house can measure tells it that it is the one that loses.
5. "The full weather set" is the nine weathers the room law's design used.

## Weak points
- In all five houses only the first room gives the learner days of its own. The product would admit that room alone; the runs control all four. This is the heaviest gap.
- Exact sensors but for the outlet, 500 l, one valve mode, the spike's own loss learner, no on/off thermostats. Few of the 84 rows.
- Not built, and not run on the base with R13-EMITTER-KNOWN. The note is about 2200 words, over the two pages asked for.

## Needs
- R13-NZONE-ROOM-LAW: start each plan also from the standing ceilings. Its text says so, its spike does not.
- The roster's line for valve_store.py lacks this group; it comes after the hotfix, R13-EMITTER-KNOWN and R13-SEAM-LEARN-EVIDENCE.
