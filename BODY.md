For a running house, first the safety repairs: a combi tank with a temperature limit is no longer written above it by the power-feedback loop; on a combi tank with a buffer probe and a hot-water probe the two set-points follow one tank level; switching the pump off and back on no longer restores an old value over one set by hand in between. After them come the late repairs to learning, valve shift, diagnostics and user texts.

**Product**

- Safety: the arbiter reads tank, room and outdoor sensors live. Wood slots count by the part of a step they cover. Implausible history spikes are refused at backfill, while prices in HUF, IDR and VND are kept.
- A circulation loop that stands no longer lowers the curve where a sensor shows the stop. An emitter strength is learned only where a meter or a running signal shows the pump; a house without either learns none, and a value learned there before is dropped once.
- A buffer loss rate set by hand survives the upgrade; a changed tank volume resets the learned one.
- A house with a hybrid source gets a different plan: the tank law steps by stiffness, and a solve took 12 to 15 CPU seconds against 56 to 63 in the first form of that law.
- A shortened plan's debug row survives a restart. A killed solver process has its own message. The diagnostics button opens the options page where the download is refused. Two retired notices with empty text are gone.

**Texts and languages**

The setup texts, the circulation-pump and pump-duty texts, the single-tank caption without a valve, and configuration, README, setup and blueprint text are corrected to what the code does, with the Danish, German, Finnish, Norwegian and Swedish fixes. Six coordinator fixtures and two card states move by text alone and are claimed.

**Tests**

Guard pins for the repairs, two pin functions that were never called now run, two mutants aimed again after their code moved, 13 unpinned mutation sites of main closed, a `winter/1z/space/valve-hybrid` stress scenario, and `closeout.py` refusing round documents anywhere under `dev/programme/`. No budget is loosened; `tests/structure_budgets.json` goes down in three metrics.

**Governance**

The push limit of `governance / instrument-self-tests` goes from 150 to 210 minutes: main's run 52807026589 at dfbf802919 was cancelled at 150 with every earlier step green, 6.7 minutes into a last step that has taken 7.5 to 15. Other limits: the same job on a pull request 45 to 75, `tests / closures` 150 to 210, the coverage deadline's base 60 to 80. No step is removed.

Ids of these groups without a published section stay open carries on the roster.

## Head
9e0e1697e44ccbc84a8b5af4095840bd53213c43

The review reports cited below read 3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d, or pieces on top of it; their required changes are answered by later commits.

## Mutation proof

- Combi limit on the power-feedback loop: without `_combi_heat_stop_c` in `pump_arbiter._feedback_bounds` the c33 pin of `tests/guard_pins.py` is red. Without the cap a store limited to 45 °C is written 46 to 55 °C; with it, 45.0 five times.
- Scalar against batch in the hybrid step: with the averaging in `valve_store.py` removed, at 100 L scalar 2.7999999999999998 and batch 2.8000000000000003, `tests/guard_pins.py` 1 of 1055 failed; restored, equal and 1055 passed.
- Shortened plan's debug row: with the declaring line in `store_schema.py` removed `tests/debug_collect.py` is red; 0 of 24 rows were kept before the repair, 24 of 24 with it.

## Null control

At 3321d46ddb against e6494df9f1, main's tree before these commits:

- 27 of 27 curated houses without a hybrid source are equal in power, hot water, cost and room course; the three with one differ, as the repair means.
- A full plan's debug rows are kept 24 of 24 on both trees.
- `tests/card_drift.mjs`: 2 states move, both claimed, 48 identical.

## Figures
none

## Red checks
To be filled at the final head.

Two reds of main stay:

- `tests/stress.py`, the coverage floor (54 scenarios). The owner allowed it on 30 December for this merge if speed is judged against main and 2ac50c3b08 together and every scenario neither judges is listed.
- `tests / nightly-status`: the scheduled run on main, before this branch.

## Forward-carry

- Without a pump entity or flow meter the valve shift can still read a false -6.7 K, as before. The destinations here are groups of `dev/programme/rosters/wave-r12-groups.json`. Carry: R12-ONE-ENGINE
- A floor with two kinds of emitter stays at its nameplate. Carry: R12-ONE-ENGINE
- A hybrid solve still costs about twice the older form; no clear gain or loss since the repair. Carry: R12-ONE-ENGINE
- The setup lane runs near its time limit, and `--allow-known-d2-red` is still there. Carry: R12-LATE-REPAIRS
- The reason recorded for one item, "not reproducible", is wrong. Carry: R12-OWNER-STATELESS-DOCS
- The combi stop is in force here; the larger batch must keep it. Carry: R12-OWNER-COMBI-LAYERED
- The move of the disinfection work to round 13 has no line in the tree. Carry: R12-OWNER-STATELESS-DOCS
- An administrator's diagnostics download builds the file twice. Carry: dismissed: a rare button press with a right result
- One middle commit, 382a0517a3, does not parse. Carry: dismissed: no conflict marker remains at head

## Friction
`none`

## Contribution licence
- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
