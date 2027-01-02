Fix done: 2d8ffb9ff2c1f202ef2e0ab7780321d4407c10b1

Code: refs/heads/handoff-wip/r13-owner-setup-tests (its `-wip` twin is the same commit), fast-forward from 1ade50c94c; solve record 393ba9020c (its review says merge) and main 8e8e37da24 merged in. Tests and CI only; no production file differs from that merge. BODY.md and TITLE.txt here.
| asked | state |
|---|---|
| B3 | every room is held to its stored minimum, in the plan and on the lived day; excused only where the pump gave all it may. The plan's last hour is not looked at |
| B4 | plain settings, comfort band, hot-water hours, price and grid fee are expected from the stored value, by tables and readings written in the test |
| B5 | nine houses in zones with an offset (Stockholm, Helsinki, Berlin, St John's), two over the change to and from summer time; each step's band, hot water and price are checked by the local clock |
| B1 | the feature day turns over all 36 features, special days included; a switch no followed house has on is lent to it. Each has its turn within 12 weeks. Five are for something other than money and only lived with, three state what stands in the house; the night names both and whose turn it was not |
| B2 | NOT COVERED starts from the settings the integration has: 231 that no house stores, and the ECL110 topics, the disinfection switch and the GCHV night registers that no house commands |
| faults 1 to 6 | all found, each on 1 to 3 houses of its kind; 3 and 4 on the lived day too. 6 is found every night, by comparing the plan with the one made without the tariff, by the house's own bill |
| faults of my own | four: hot-water windows 3 h late, highest temperature +3 °C, grid-fee hours 6 h off, weekend hours never used (found in the one house with weekend figures). All found |
| false alarms | none: 39 of 39 hand-made houses, 165 of 165 generated ones (88 and 73 of these ran a few commits earlier; what changed after only loosened or renamed checks) |
| time | required gate +0. Longest day 4140 CPU s, 80 min on a crowded box, limit 180 (one arm of each of the 25 followed houses ran, 20013 CPU s). A whole night in shards was not run |
At the head: entities 3529, doc_claims 493, structure, class_ratchet, each rc 0; setup self-test 130 of 130; prepr scoped rc 0, code steps skipped as ordered. `check scopes` refused D5 s9 at first; paid by cutting 41 texts, no scope edit.
- Found in the tests: a cycle can end on a what-if solve (price tiles), and the tests had judged that one instead of the published plan. Repaired. Carry: dismissed: done in this head
- Still red one night in seven: `stv_store_combi_tank_in_tank`, hot water missed for 0.63 h on its day, the known finding about the program; it needs its issue number in `KNOWN_RED`. Carry: R13-HOT-WATER-STEP
- A price a millionth higher moves a day's cost by up to 22 % (134.2 to 163.6 in one house), so a smaller harm stays unseen. Carry: R13-SEAM-SOLVE-RECORD
- On a house with nothing stored a learning switch changes nothing in one day; its turn shows no harm, not a benefit. 28 features were lived on one house and two on a second: none red, once a lent power meter that always read zero read what the pump draws. Carry: dismissed: the night says so when it happens
