Four small repairs from round 13, joined for v12.0.1. Each was built and reviewed on its own branch; this join adds no production line. The roster groups are R13-FIX-TIBBER-HOME, R13-FIX-STORE-SAVE, R13-FIX-BLOCK-FLOOR and R13-FIX-LOOP-READING. The frequency-split repair (#5209) is not part of it.

Closes #5188
Closes #5143
Closes #5108
Closes #5176

| item | reviewed sha | merged by | its body | its verdict |
|---|---|---|---|---|
| R13-FIX-TIBBER-HOME | `156367a436ca8655c59cc10465909b1976879319` | `9d226d3f97` | `probe/pre-t-hotfix-r13-tibber-home` | merge, `probe/pre-t-review-hotfix-r13-tibber-home` at `51dee27a8874` |
| R13-FIX-STORE-SAVE | `f18e685fe34e39622ea273a71079d103f9166a6f` | `21838a4ef6` | `probe/pre-t-hotfix-r13-store-save` | request_changes (two test repairs, made in the join), `probe/pre-t-review-hotfix-r13-store-save` at `de2795b38865` |
| R13-FIX-LOOP-READING | `c626824436f5d5c9c7278bab654d79bab4a16707` | `9ba78f7c3a` | none, RESULT.md only | merge, `probe/pre-t-review-hotfix-r13-loop-reading` at `e380961fa109` |
| R13-FIX-BLOCK-FLOOR | `c4e55564b1c1e83287bf94a0c545944baed72bdc` | `54415d33b4` | `probe/pre-t-hotfix-r13-block-floor` | merge, `probe/pre-t-review-hotfix-r13-block-floor-2` at `a71697b46ea9` |

`tools/audit/seat/batch_build.py check` does not print this table here: it refuses all four members with "no verdict names this head", because it reads verdicts from refs named `probe/pre-<item>-<sha8>` and these verdict refs carry no such suffix. The table is written by hand from the refs named in it.

The join's own changes are tests and ledger rows (`e82e1c4075`, `f296f21b37`, `5a84ca0d97`): the saver checks moved from `tests/features_cycle.py` to `tests/features_surface.py` under their own section; the fake stores in `tests/features.py` were compacted and two comment lines and one expression shortened so the file stays under its frozen line count; stale rows of the mutation ledger were deleted (one for `tank_memory.py`, two for `price_model.py`). No check's condition changed in these three commits.

## The repairs

### A Tibber account whose first home has no subscription (#5188, D12-s2-03)

- Finding: the parser read only the first home and answered an empty series when it had no subscription, though another home had prices.
- Rule: the first home if it has a subscription, as before; otherwise the only home that has one; if several others have one, none is chosen and setup names their positions, with no name or address.
- Failing test: the #5188 checks of `tests/features.py`; on the base they raise.
- Null control: the builder's comparison over 399 answers gives 254 identical, and none with a subscribed first home differs; the reviewer's own, 1419 cases, none of the 705 with a subscribed first home differs.
- Changed behaviour: such an account now plans on the home that has a subscription. A running account whose first home loses its subscription goes over to the only other subscribed home with no notice.

### A save during startup could replace stored data (#5143, D1-s2-71)

- Finding: a save made while the startup read was in flight built its document from defaults and wrote them over what was stored.
- Rule: `QuarantiningStore.async_save` takes a function and calls it after the wait; the savers pass one, and the boost and room-source savers also wait for the session restore.
- Failing test: the checks now in `tests/features_surface.py`; on the base's production code the reviewer reads exactly two failing.
- Null control: the third new check passes on the base; the reviewer reads equal documents and published values on an update from v12.0.0.
- Changed behaviour: a save asked for during startup is written after the read. Not covered: an unload whose session restore never reached the room-source read.

### Block Space Heating ignored the comfort floor (#5108, D17-s3-02)

- Finding: a blocked house could cool to about 15 degrees whatever the comfort floor.
- Rule: the release line is the floor in force for the first zone less 1.5 degrees plus the 0.3 margin, never under 15.3.
- Failing test: the D17-s3-02 check and the zone checks of `tests/features_actuation.py`.
- Changed checks of old behaviour: two checks in `tests/features_actuation.py` expected the old floor and now expect the new one; two cold-lease checks in `tests/block_duty.py` pass the file's stand-in coordinator.
- Null control: the builder reads 0 differing cells of 11200 against the earlier head for houses without a zone floor of their own; the reviewer reads no write or action changed when no block is pressed.
- Changed behaviour: with a comfort floor above 16.5 a pressed space block lets go at the floor less 1.2 degrees. A zone with its own target in the options is now judged at its own floor, also by the space pump rail, the peak power guard and fixed plans. The `block_release` text of the switch asks the same line while the switch is off. `night_min_offset` is not applied.

### A radiator-loop return read as the upstairs slab (#5176)

- Finding: with radiators below and floor heating above, the loop return sensor in the radiator loop was read as the upper floor's slab, and the plan held no hot water at 38 degrees.
- Rule: the sensor names the lower floor's slab or a one-zone house's, never the upper floor's.
- Failing test: `tests/features_model.py` and `tests/guard_pins.py`; 3 of 1228 fail in `features_model.py` on the base's code.
- Changed checks of old behaviour: three checks that took the house's only slab for the sensor's are reversed (`tests/features_model.py`, and two in `tests/guard_pins.py`).
- Null control: the reviewer reads 0 of 96 houses without the sensor differing.
- Changed behaviour: such a house is planned as without the sensor, and its Slab Temperature (Estimated) sensor is unavailable. In the first hours after the update the plan can hold too little and then too much heat while the stored slab value and loss scale are taken back.

## Head

c30f79a4c5020cd7af2eb1f7c7b33f1435351133, with `origin/main` at 33fe6194ce. Its last commit, `ci: pin killed mutants`, adds nine ledger rows on 5a84ca0d97c8a9a8ca8dc6d6e253eee7f96f5965 and nothing else; the other figures were read at that parent.

## Mutation proof

- #5188: the reviewer put the old parser under the new tests, `tests/features.py` and `tests/features_plan.py` end red; of 21 mutants 20 are killed and one is equivalent.
- #5143: the reviewer drew 17 mutants, 16 killed by the saver checks; the survivor changes no reachable path.
- #5108: `PROOF`, the release line put back at the constant 15, killed by `tests/features_actuation.py`, green on the head and on an inert edit.
- #5176: the reviewer's 11 mutants of the three changed lines are all killed by `tests/features_model.py` or `tests/guard_pins.py`.
- The joined diff: `tests/mutation_table.py --scope changed --base origin/main --max 0` at this head passes, 0 unpinned; `--pin-killed` recorded nine sites in `price_model.py` and `tank_memory.py`, each killed by `tests/features.py` or `tests/features_dhw.py`.

## Null control

Per repair above. On the joined tree, no claim file is moved.

## Figures

- `FEATURES FREEZE: HOLDS (0 refusal(s))`: `python3 dev/audit/harnesses/features_freeze.py --check`.
- `STRUCTURE RATCHET PASSED`: `python3 tests/structure.py`.

## Red checks

none. There is no pull request yet, so no CI run exists, and the red history of main was not read here. The orchestrator reports the whole suite passing at 5a84ca0d97c8; this seat did not run it at that head.

## Forward-carry

The one open finding, #5144, stands in the round's roster, `dev/programme/rosters/wave-r13-groups.json`; the rest are dismissed below with their reason. This pull request changes no brief. Carry: #5144

- Tibber: an account where no home has a subscription still reads "Price feed covers no step at now". Carry: dismissed: the ordered rule asks no more
- Tibber: a first home that loses its subscription is replaced with no notice. Carry: dismissed: the ordered rule decides it
- Store saves: two overlapping loads of one key let a save through early. Carry: #5144
- Store saves: an unload whose session restore never reached the room-source read writes what the cycles hold. Carry: dismissed: unchanged from the base
- Block floor: away with no outdoor reading lets the block go at the home floor. Carry: dismissed: the reader's stated rule
- Loop reading: the first hours after the update plan too little, then too much; said in the release note. Carry: dismissed: said in the release note
- Loop reading: the "no limit" answer for a radiator loop below now moves no slab. Carry: dismissed: no behaviour depends on it
- Loop reading: Slab Temperature (Estimated) is on by default and unavailable in such a house. Carry: dismissed: as without the sensor

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
