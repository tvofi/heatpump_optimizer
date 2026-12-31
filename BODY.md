Since pull request 5033 every simulated step compared all house parameters with `==` to find its prepared house. `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` then costs more than half its processor bound on slow runners, and `tests/harness_headers.py` goes red there, on main and on every pull request.

A prepared house is now found by a stamp on the parameters. Assigning a field renews the stamp; lists and tables that can be edited in place are compared on their own; the whole comparison runs only after an assignment or a replacement. A lone step copies its state without `copy.copy`. One mechanism for every kind of house; no plan changes.

**The slowest runner may still end above the 240 s limit**: see Figures.

## Head

d80588f0e958218565f31c69e6af301c52c4386d

## Mutation proof

Each on a copy of the head, against `tests/guard_pins.py`:

- Stamp taken after the deep copy: "a field assigned while the plant is made is seen at the next step" goes red, alone.
- Stamp removed instead of renewed: "an assignment does not resize the parameters' dict under another thread's copy" goes red, alone.
- Stamp not renewed at all: both "no step runs on a stale prepared plant" and "remade after each edit" go red.
- Stamp written where none exists: the script ends in a TypeError where it rebuilds parameters from their `__dict__`.
- The twelve sites in `tests/mutation_ledger/killed_by/zone_physics.py` that this branch records are all killed; the unmutated copy is clean.

## Null control

- 600 random cases on 10 houses of one to three zones (no valve, valve, direct slab, two tanks with wood, combi tank, separate hot water): every step and batch is bit-identical at this head, at v12.0.0, at the base 6d1eb7ec38 and joined with main 718a1296a7.
- `tests/golden.py` in strict mode exits 1 on the base too, in the same environment; the two outputs are byte-identical. In drift mode against main the joined tree has no unclaimed drift and no stale fixture. No claim file is touched.
- With assignments blinded to the stamp, the staleness harness reports 760 stale houses of 12,921 comparisons. At this head: 0, apart from 16 where the harness writes past `__setattr__`, which no production code does.

## Figures

- `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py`, processor seconds, one BLAS thread, both trees at the same time on pinned cores, three rounds with the cores rotated: base 208.4, 225.8, 237.8; this head 163.6, 172.9, 188.3. Ratio 0.77 to 0.79, same RESULT lines at both. The absolute seconds are those of one cloud box.
- One `simulate_step`, best of 7 loops, microseconds, median of three alternating rounds, base then this head: one zone 17.4 / 10.6; two zones 31.7 / 26.0; three zones 34.9 / 25.0; one zone with a valve 106.5 / 101.2; three with a valve 111.4 / 104.1. On a faster box the review of the previous head read 13.7 / 8.3 for one zone; the goal of 9 is met there and not here.
- Slow runners, scaled and not measured: with the ratio 0.79 a reading of 262 s becomes about 206 s, and the slowest seen, 342 s, about 269 s. `tests/harness_headers.py` reddens above 240 s. The slowest runner may therefore still end red.

## Architecture score

`Architecture score: dS +0.0000` against 6d1eb7ec38; two counters rise.

- reflective_writes: 13 to 15. `assign_dropping_stamp` in `zone_physics.py` is the parameters' own `__setattr__`: it must store the field through `object.__setattr__`, and it writes the stamp into `__dict__` so that this write does not call itself.
- computed_attr_access: 26 to 27. `_PreparedPlant.__init__` reads each field by name to find those that can be edited in place, so that a new list-valued field is watched without being listed by hand.

## Red checks

`none`: no pull request existed before this one, so no check has run on this head. The red history of the range was not read here.

## Forward-carry

- The fit makes about 118,000 prepared houses in the frontier script, each with a deep copy. Copying only the fields that can be edited, and skipping scalar types in the scan, is estimated, not measured, at about 10 % of that script. Precondition: bit identity over the 600 cases above, and no stale house. Lands in the group's brief in `dev/programme/rosters/wave-r13-groups.json`, to be written there by the merge. Carry: R12-ONE-ENGINE-CPU
- The first step on new parameters adds the stamp's key to their `__dict__`; a deep copy running in another thread at that moment raises RuntimeError. v12.0.0 has the same window in 7 of 10 houses through its own cache keys; here it is all 10. Every hand-over to a thread that was traced copies the parameters first. Carry: dismissed: no shared caller found

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
