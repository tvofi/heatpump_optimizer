Fix review: request-changes 03f78fe6c094bc634310a764eee63642e752718a
Seat: 605d943d3d6f
R13-SEAM-LEARN-EVIDENCE, delta over 8efefaa3be32. The code holds; one new sentence in the guide is false, and the repair is words only (`contract: docs-false docs/configuration.md`).

## Blocking
**1. "Adding or removing a meter resets nothing by itself" (docs/configuration.md:2195, new in this delta) is false for the house circuit flow sensor**, which the same guide counts among its "four flow-meter fields" (:791). It is a row of the radiator learner and not in `fabric_learning._METERS`, so added or removed alone it restarts that learner. Run on the delivered coordinator (`flow_meter_reset.py`; save, change one slot, load): radiator samples 40 to 0 both ways, main's merge base 40 to 40; nulls 40 to 40 (nothing changed; the pump's power meter added).
Remedy: "Adding or removing a power, heat or electricity meter or a COP sensor resets nothing by itself; the house circuit flow sensor counts as a temperature sensor does." docs/how-it-works.md:1287 on: name that sensor in the list, added or removed too. No code change is asked. Carry: R13-SEAM-LEARN-EVIDENCE

## The brief's points
- Finding 1: fixed. `frost_floor.py`, mine: lowering 2 K, room 0.3 K under its floor, one day; steps 15, 30, 60 min; defrosts every 0 and 10 to 60 min, 3, 6 or 10 min long, 8 phases each. Head and v12.0.0 print the same in all 57 cells, hours and share of set-point changes heard. Before the fix (8efefaa3be32) every cell with defrosts differs: never in all 8 at 30 min step and defrosts every 30. Ten cells hold a "never" at the head and in v12.0.0 alike: the defrost stands at every read. Carry: dismissed: fixed and measured
- Null, no defrost, 9 houses, 8 days (one 24 days, lowering learned to -1.4 K): head and 8efefaa3be32 equal to the last digit. Against main's merge base the loss scale differs (1.2645 for 1.2705) with the window detector's level, only through the group's limit of 0.3 an hour: limit off, every value is equal and two new solar fields remain. Carry: dismissed: the limit was reviewed and kept
- `or m.unplanned_charge(split)`: the builder is right, the earlier review was wrong. Tank +4 K under a plan of 3.0 kW space: `ran_hot_water` False (by tank, not observed); as shipped no figure, without the condition 3.0 kW. Null, no rise: 3.0 both ways. Carry: dismissed: the condition decides
- Mutants of this delta's line: COMFORT put back among the instant kinds, and COMFORT dropped from the standing kinds: 2 checks of features_model.py fail for each. Carry: dismissed: both killed
- 117 unpinned sites: a note, as briefed; not re-counted. Carry: dismissed: autofix pins them on the request
- Join with R13-LEARNER-LAWS (7103de04b50f): right as he describes it; rebuilt, one conflict, features_model.py all 1332 pass, structure.py passes. The same conflict stands against main at 463533c559bf and has the same answer; the head cannot merge before it. Carry: R13-SEAM-LEARN-EVIDENCE

Docs: what a changed sensor or meter resets; days to follow a changed loss; a cold room after a defrost | replac, adding, removing, meter, flow meter, defrost, one to two weeks | docs/configuration.md:2195
## Runs here at the exact head, whole, each exit code 0
features.py 6453 checks; features_model.py 1326; entities.py 3535; doc_claims.py 493; structure.py STRUCTURE RATCHET PASSED. The pull request's checks and the red history were not read: no request exists yet.
