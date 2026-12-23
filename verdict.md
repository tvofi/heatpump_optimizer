Fix review: merge 6d8afe23f78859e89011e4e11da8613870478373

pending-ci: gate

Carries this reviewer's merge verdict at 465a35b94dad (`probe/pre-4897-465a35b9-local`) to the live head, which merges that repair into the pull request. `review_carry.py` reads CARRY (`ev/carry.txt`): the merge is git's automatic one, and production code, `tests/finite_boundary.py`, `tests/features.py` and the mutation ledger are identical at both heads. What the head adds is the pull request's earlier merge of main and its delivery row. It merges with main 1f27f2b0 without conflict.

The review itself is a delta review of caae4689662d..465a35b94dad, the repair of the block in `probe/pre-seam-store-caae4689`. That verdict was another reviewer's; its findings on everything outside this delta are carried. The runs below were made at 465a35b94dad.

## The block is resolved

The fuse advisor's read could lift the block a failed owner's read had set, and the next save replaced the stored ledger. The first reviewer's own harness, through the real entry setup and the coordinator's save (`ev/race_and_mutants.txt`):

| arm | caae4689 | 465a35b9 |
|---|---|---|
| late: the owner's read fails beside the advisor's | months_kept=0, blocked=0 | **months_kept=1, blocked=1** |
| early: it fails before any solve (control) | 1, blocked=1 | 1, blocked=1 |
| ok: the read lands (control) | 1, blocked=0 | 1, blocked=0 |

The store-level harness keeps the document in the shared and the separate form, and its healthy control still saves.

## What was read and holds

- **One writer of the verdict.** `async_load`, the owner's read, alone sets and clears the unread and the newer-release marks. `async_peek` returns the document and writes neither. Both callers that install nothing use it.
- **The wait cannot spin.** `async_peek` waits on the future of the read in flight, and nothing runs between that future's end and its own mark.
- **A cancelled owner's read now blocks saves** until one lands. That errs on keeping the stored file.
- **Mutants.** Seven of this reviewer's eight are killed by `tests/finite_boundary.py`, among them a peek that does not wait, one that lifts the block, one that drops the newer-release mark, and an owner's cancelled or failed read that sets no block.
- **The 8 dropped rows** under `tests/mutation_ledger/` are all of lines this delta rewrote. The body lists 12 new unpinned sites, so `tests / mutation` is red at this head until they are pinned. A pins commit moves the head again; if it holds ledger rows only, this verdict needs only that reading.
- `tests/structure.py`: rc 0 at 465a35b94dad. No budget, golden, `VERSION`, manifest, notes or claim file is in the delta.

## Findings

- Note: test-gap: taking the in-flight mark off `async_peek` leaves all 28 checks green. By reading, the mark matters when a peek migrates an old document while the owner's read starts: the migration's own save would then wait on a read that is parked on the peek. The owner's read is started first at boot, so no route to it was found. `ev/peek_migration_arm.py` is a working check for it: green at 465a35b94dad, red without the mark. It is the reviewer's text, so whoever takes it owes it another reader. Carry: R12-SEAM-store
- Note: silent-block: an owner's read that is cancelled blocks later saves with no WARNING, only a debug line at each refused save; the body's "with one WARNING" holds for a failed read. Carry: R12-SEAM-store

## Not run

- `tests/finite_boundary.py` as a whole (only its four arms above and its module-level checks), `tests/features*.py`, `tests/entities.py`, `tests/doc_claims.py`, the solver scripts and the full gate. pending-ci: gate
