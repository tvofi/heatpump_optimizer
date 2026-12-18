# P-R11-FG5-TRAINADD: read the merge with main before a train add

Flow card FG-5 (the owner said yes on 2026-11-26). This is a local overlay with this proposal, under the tooling freeze. No tracked file changed. The tracked form below is for round-end triage.

## Defect

Train skip-share was 50% (3 of 6, in batches 20261125-164932 and 20261126-015821). All three skips were `recarry: main does not merge without a resolution`, and each conflict was knowable before the PR was queued. #3870 and #3869 were queued at 16:45Z, skipped, and queued again at 16:49Z while the conflict still stood.

`queue_pre_flight.py` and `merge_train.py add` do no merge read. The SKIP line names no file, so a seat has to be spent to learn what conflicted. `w_green_add.sh` has a bare `merge-tree` check, but it neither names the files nor reads main's attributes, and the sweep and direct adds bypass it.

## Prototype

`r11/proto/trainadd/trainadd.sh <PR> <verdict-head> [add flags...]` does the following:

1. It fetches main and `pull/<PR>/head` into the merge seat's worktree, the same one `w_green_add.sh` uses, and creates that worktree if it is missing.
2. It runs `r11/proto/premint/mergeread.sh`, the same merge read as FG-2. That read installs the drivers, takes `attr.tree` from main, and filters driver chatter.
3. On a conflict it prints `PARK <PR> <files>` and exits 1 **without** calling the add.
4. On a clean merge it prints `MERGE-READ CLEAN` and runs `train.sh add <PR> <head> --repo .. --state-dir ~/.local/state/hpo/merge_train [flags]`. `TRAINADD_DIRECT=1` runs `merge_train.py add` instead.
5. If the merge cannot be read it prints `PARK-UNREAD` and exits 2 without adding.

## Measured

`trainadd.sh --self-test` (`selftest.out`) uses a fixture repo with a chattering union driver, and the add is stubbed:

- Clean fixture: `MERGE-READ CLEAN`, add called once, rc 0.
- Conflicting fixture: `PARK 9102 a.txt`, add called 0 times, rc 1.
- Result: PASSED.

Live, with a stubbed add against the rev-tools checkout:

- #3882 read `PARK` on the four files that FG-1 removes the counts from.
- #3869 read clean and the add was called.

The merge read takes 3.4-4.3 s.

## Tracked form (round-end triage)

1. Add a PARK arm to `queue_pre_flight.py`. Before a PR enters the queue, it runs `git -c attr.tree=origin/main merge-tree --write-tree --name-only` with the drivers installed. A conflict parks the PR with its file list and routes it to the owning fixer.
2. Make `merge_train.py add` and `sweep` call the same read and refuse with `PARK`.
3. Put the conflicted file names on the train's SKIP line.
4. Self-tests: one clean fixture and one conflicting fixture, plus the null control where the driver is removed. Classify the change in `tests/closure.py` and add a section to the instrument page.
