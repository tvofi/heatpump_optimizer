Fix review: merge a0fcecb386756d1ebf08e13d0d79550722095b0c

bus-nonce: 163556a27162d398427e2b1771f603bc

pending-ci: gate

The delta from 324ee832aae8, reviewed at `probe/pre-batch-a-324ee832-local` (b0e039fd8260): one merge of main 4230235afbe0. That verdict carries, its notes included.

- The head's tree is byte for byte git's automatic merge of its two parents (0a5955766255), recomputed here.
- 34 files move against 324ee832aae8, none under `custom_components/`, no test script but `tests/closure.py`. In 32 of them the head holds main's own file, and `tests/closure.py` gains exactly the three lines #4899 added to it on main. They are #4899's tooling and its delivery row.
- The last is `tests/closures.json`. Each of its 44 scripts lists exactly the union of both sides. `tests/class_ratchet.py` and `tests/entities.py` gain `tools/audit/seat/content_guard.py`, as on main.
- `review_carry.py` prints FRESH-REVIEW, not CARRY. The reviewed head had several merge bases with main, and #4908 and #4911 have reached main since, so the diffs it compares against main differ. The comparison above was made by hand for that reason.

## Notes

- Note: the body still calls #4908, now on main, and #4914, which is in this head, pull requests that land first. Carry: dismissed: paperwork
