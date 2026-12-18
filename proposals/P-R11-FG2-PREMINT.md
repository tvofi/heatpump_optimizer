# P-R11-FG2-PREMINT: run one pre-mint chain before a reviewer is minted

Flow card FG-2, which the owner approved on 2026-11-26. It is a local overlay plus this proposal, under the tooling freeze. No tracked file changed. The tracked form below is for round-end triage.

## Defect

The reviewer-mint path (`r11/mint/revwait.sh` -> `rev.sh` -> `mkrev.sh`, which `rev<PR>d.sh` wraps) spends a reviewer on heads that a read of a few seconds already answers. This is cause 3 in `r11/flow-green-cards.md`:

- 9 of the 22 blocks in 24 h name a CI red or a conflict with main (tests-red 5, test-red 2, ci-red, conflict).
- 4 delta reviews went to code that had not changed (the patch-id was equal after a merge verdict).
- Mints went to heads that had moved.

Four prototypes already answer these reads: a merge read, `unit_reds.py`, `vacuous_probe.py` and the carry. Nothing chains them, and the ledger names three of them 0 times. `revwait.sh` already calls `unit_reds.py`, but it does so before `tests / fast` concludes, so it reads CLEAR on a pending head.

## Prototype

`r11/proto/premint/`:

- `mergeread.sh <checkout> <main-ref> <head>` runs `git -c attr.tree=<main> merge-tree --write-tree --name-only`.
  - It installs the claimnotes and ledgermerge drivers when they are missing, and reads attributes from main's tree.
  - The drivers print chatter on merge-tree's stdout. A conflict name counts only if the result tree holds it, which filters that chatter out.
  - It prints `CLEAN`, `CONFLICT <files>` or `UNREAD`.
- `premint.sh <PR> <head>` runs the chain in order and stops at the first red. Steps 1 and 2 take about 5 s; step 3 (vacuous_probe) took 8-19 s in the live runs below.
  - A stale head prints `PREMINT-STALE`, rc 7.
  - Step 1, the merge read: `PREMINT-CONFLICT <files>`, rc 1.
  - Step 2 waits for `tests / fast*` to conclude (poll every 180 s, up to 90 min), then runs `unit_reds.py`: `PREMINT-RED <checks>`, rc 4.
  - Step 3, `vacuous_probe.py`: rules A and B stop it (`PREMINT-VACUOUS`, rc 5). Over the 7-day merged first-pass set their null control fires 0 times. Rule C is printed as advisory only, because it fires on most clean PRs.
  - Step 4 runs `app_approve.sh --carry` against the newest `Fix review:` line, only when that line is `merge`: `PREMINT-CARRY`, rc 6.
  - When every step passes it prints `PREMINT-OK`, rc 0.
  - `PREMINT-WAIT` is rc 3 and `PREMINT-UNREAD` is rc 2. An unread step is never taken as clear.
- `revpre.sh` has the same interface as `revwait.sh`. It execs `revwait.sh` only after `PREMINT-OK`. On any other result it exits with 10 plus premint's rc and prints no `tip=`.
- `revd.sh <PR> <head> [extra]` is the generic `rev<PR>d.sh` that goes through `revpre.sh`.
  - `BUILT` prints only after PREMINT-OK and a minted tip.
  - It writes the JSON through a temp file, so a failed mint writes nothing.
  - The old `revwait.sh` and `rev<PR>d.sh` files are unchanged and still work.

## Measured

- `premint.sh --self-test` (`selftest.out`) builds a fixture repo. The repo's checkout commit lacks `.gitattributes`, and its driver prints chatter.
  - Clean fixture, where `notes.txt` conflicts in the text and the union driver resolves it: `PREMINT-OK`, rc 0.
  - Conflicting fixture: `PREMINT-CONFLICT #9002 ... a.txt`, rc 1.
  - Null control, the clean fixture with its driver removed: `CONFLICT notes.txt`, rc 1.
  - Stubbed red at fast: `PREMINT-RED`, rc 4.
  - Result: PASSED.
- Live read-only runs (`live.out`, `live-earlier.out`):
  - #3882: `PREMINT-CONFLICT` on claims.md, claims.py, architecture.md and deployment_shape.py. These are the FG-1 merge-magnet files.
  - #3907 and #3874: `PREMINT-RED`.
  - #3835: `PREMINT-WAIT`, because fast had not concluded.
  - #3869 and #3870: `PREMINT-OK`. On #3870 the carry was read and refused: the merge was not git's automatic merge.
  - `revd.sh 3882` printed no BUILT and wrote no JSON.
  - The merge read alone took 3.4-4.3 s.

## Tracked form (round-end triage)

1. Add `tools/audit/seat/premint.py`, or a `premint` subcommand of `merge_train.py`, built on `classify` and `review_carry.py`. It would carry the four steps above and the same line grammar.
2. `bus.sh dispatch` for a fix-review would call it before a nonce is minted. Any non-OK result routes the head to the owning fixer, with the PREMINT line.
3. Self-test fixtures: one clean head and one conflicting head, plus the driverless null control.
4. Instrument page `tools/audit/seat/instruments/premint.md`. Classify the new file in `tests/closure.py`.
5. Promote `vacuous_probe.py` rules A and B together with it, or drop step 3 if P-R11-MUTATION-VACUOUS is not taken.
- 2026-11-26 rule A false positive on #3897: sentence 'is gone'/'sit in on_entity_grid' read as a deletion in a function that still has sites; tighten to the named symbol only.
