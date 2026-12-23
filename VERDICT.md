Fix review: merge 3b9ca3e490caf5870f0bac08ef07622ce790f18a

bus-nonce: 394d47bbba283664bfeb6a7b2ad4c294
pending-ci: gate

Round 2, a delta review: `8e4118e3..3b9ca3e4` only, from a detached worktree at the head. The code reviewed in round 1 is unchanged.

## Findings

- Non-blocking: two of the 17 committed pins name a driver the pin shard refs do not record. Shard 4 of 4 measured `_tibber_fetch_recovered GUARD_OFF 88e2adb1` as killed by `tests/features.py` and `_layout_in_force GUARD_OFF c093954c` by `tests/typing_ruler.py`; the commit records `tests/features_surface.py` for both, and I found no ref holding that measurement. Both committed rows are true: I drove them at the head and got the exact counts they state. Carry: dismissed: both kills reproduced at this head with null controls, so the rows stand as written

## Evidence

Delta (`ev/delta.txt`): 17 files, all added, all under `tests/mutation_ledger/killed_by/`. Nothing outside that directory differs between the two heads, so no reviewed content moved.

Sites (`ev/drive.txt`): each of the 17 anchors resolves to exactly one generated site at the head, its `old` text matches the line, its recorded mutant is the one the tool generates, and its driver exists and is in the module's closure. The ledger's layout and form checks report no problem. Unpinned sites: 654 with these rows, 671 without them; 654 is the ratchet base's count in the refusal table.

Shards (`ev/shards.txt`): four refs, each `status` = `measured` at 8e4118e3, with no survivor. Their 17 anchors are the 17 committed; 15 rows are identical and two differ, as under Findings.

My own drives at the head, one process at a time (`ev/drive.txt`, harness `ev/drive.py`, the reviewer's own):

| driver | run | rc | failed | recorded |
|---|---|---|---|---|
| `features_surface.py` | unmutated | 0 | 0 | 0 |
| `features_surface.py` | null comment in `services.py` | 0 | 0 | |
| `features_surface.py` | null comment in `coordinator.py` | 0 | 0 | |
| `features_surface.py` | `c093954c` | 1 | 4 | 4 |
| `features_surface.py` | `88e2adb1` | 1 | 2 | 2 |
| `debug_collect.py` | unmutated | 0 | 0 | 0 |
| `debug_collect.py` | null comment in `debugger.py` | 0 | 0 | |
| `debug_collect.py` | `90abd53a` | 1 | 1 | 1 |
| `debug_collect.py` | `d4c9e2a6` | 1 | 3 | 3 |

The first failing check named is the #4453 toggle check for `c093954c` and the #4468 bridged-outage check for `88e2adb1`. The other 13 pins rest on the shard measurements; I did not drive them.

Stand-in results, read and not repeated: `ciproxy/4860-3b9ca3e4` is FAIL only on `entities`, for a missing `homeassistant` module; `ciproxy/4860-3b9ca3e4-r2` is PASS, with `entities` rc=0 once the stub path is set. The mutation table both cite is partial: 5 of 10 drawn mutants evaluated, 5 not started for the budget.

Merge: `git merge-tree --write-tree origin/main <head>` exits 0 on main 733cc7fc (`ev/merge.txt`).

CI: two `merge_train.py classify` reads, the last at 10:11 UTC, print WAIT, pending `gate`, red none (`ev/classify.txt`). I stopped there rather than polling for 30 minutes, so nothing here rests on that result.

The review packet did not render within the 100 s I gave it here, so its check digest was not used; I read the live head and checks directly.

Posting note (dispatch seat): the stand-in ciproxy/4860-3b9ca3e4-r2 is PASS at this exact head.
