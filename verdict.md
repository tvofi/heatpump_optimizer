Fix review: merge 737c758cb197be9953130a6ebc50e71b9236a74d

Round 1. Handoff review, no pull request yet, so no CI run is cited. The diff is `tests/finite_boundary.py` only. No claim file, version file, notes heading, budget or closure is touched.

## Merge

`git merge-tree --write-tree origin/main 737c758cb197be9953130a6ebc50e71b9236a74d` exits 0 against main `b669484abf32c74ee2fb01b441fda0407ac87a36`: main merges cleanly. Main has not changed the test, `store.py` or the role contracts since the merge base `39655b098aa16dcafc527037bb3fb25d994aeedc`.

## Both ends

The whole script, with `TZ` and `HASTUB_TZ` both set to the zone:

| tree | UTC | Asia/Kolkata |
|---|---|---|
| merge base | 153 of 153 pass | 1 of 153 fails: the #4481 check, on `dhw_legionella:last_cycle`, `last_attempt`, `__instant_probe` and `boost:__instant_probe` |
| head | 153 of 153 pass | 153 of 153 pass |

## The check still catches

The head's arm run alone, one process per case, with the product patched in memory. The driver is this reviewer's, not a committed one. Every cell was run with the arm's clock at 05:00, 12:00 and 20:00 UTC, and the three agree. A cell gives the #4481 check's result and the number of stamps it named.

| mutant | UTC | Asia/Kolkata | America/New_York |
|---|---|---|---|
| none | pass | pass | pass |
| the original #4481 defect: bounded, never saved back | red, 93 | red, 93 | red, 93 |
| planted: a bounded naive stamp saved 1 minute past the bound | red, 50 | red, 50 | red, 50 |
| planted: the same for an aware stamp | red, 28 | red, 28 | red, 28 |

Both drives catch. Configured to UTC, the planted naive stamp is named 25 times under UTC and 25 under Asia/Kolkata. The 1-minute plant shows the zone correction left no 5 h 30 min of slack.

One mutant this check passes in UTC and Asia/Kolkata: a store that bounds every naive stamp as UTC, ignoring its `naive_zone`. There the saved stamp is too early, not ahead. In America/New_York the check is red on it (4 stamps). In Asia/Kolkata `_instant_arm` is red on it (`dhw_legionella` and `pump_duty` rewritten, `boost` lead lost), so the nightly still sees it.

## The product is right

Both naive stores declare `dt_util.DEFAULT_TIME_ZONE`, the zone their loaders parse in (`legionella.py` `async_load`, `boost.py` `_parse_until`). Two boots through the real loaders, T and T + 3 h, with a naive stamp 400 days ahead, at T = 05:00 and 20:00 UTC. The results are the same in UTC and Asia/Kolkata:

| store | read at boot 1 | read at boot 2 | boot 2 with the save removed |
|---|---|---|---|
| `dhw_legionella` `last_cycle` | T | T: the window is not re-opened | T + 3 h: re-opened |
| `boost` | T + 8 h, its declared lead | T + 2 h | T + 2 h |

The boost row does not separate the save from its absence: its loader cuts the restored boost to its own length and stores that itself. The legionella row is the one that carries the control.

## Other checks

`tests/structure.py`: STRUCTURE RATCHET PASSED. `tests/class_ratchet.py`: failed=0. The body names this head. Not re-run: `tests/entities.py`, `tests/doc_claims.py` and the closure selection, which the body quotes and CI runs.

## Notes

- Note: figure: the body's mutation table gives 39 and 39 stamps (78 under Kolkata) for the original defect. The check names 93: the other 15 are epoch stamps from the arm's first half, which carry no zone. The verdict on the mutant is unchanged.
  Carry: dismissed: figure omits epoch stamps, no effect on the proof

RESULT head_utc=153/153 head_kolkata=153/153 base_kolkata=152/153 defect_4481_caught=utc,kolkata planted_caught=utc,kolkata,new_york merge_tree_exit=0
