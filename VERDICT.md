Fix review: merge 154026b63cfe2795b81b5131906cec0a9520f1ba

bus-nonce: 24699c10d975b8efa0af32edd3cd4d3a
pending-ci: gate

## Round

Second round, a delta review over the reviewed head 351b16ea4775c4a66ffdb5f00bc0426d74ba75c7 (fix-review.md step 12). I reviewed from a detached worktree at 154026b63cfe2795b81b5131906cec0a9520f1ba. `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the contract I read is current.

## Scope

The delta (`git diff 351b16ea47 154026b63c`) contains only the merge of origin/main c037279b0b, which is #3989. That merge adds `dev/programme/delivery/3989.md` and renames, in `tests/ha_contract.py`, this branch's `_release_key` to main's `_release_order`. No file under `custom_components/` is in the delta, so the review does not widen. The previous verdict had no findings, so none is owed a resolution.

## Evidence

- Merge resolution: `review_carry.py 351b16ea47 154026b63c` printed `FRESH-REVIEW`, because 417821329 is not the automatic merge of its parents (ev/review-carry.txt). `git show --remerge-diff 417821329` shows one conflict, in `tests/ha_contract.py`, at four hunks. Each hunk was resolved wholly to main's side (`_release_order`) (ev/remerge-diff-417821329.txt). `git diff origin/main 154026b63c -- tests/ha_contract.py dev/programme/delivery/3989.md` is empty (ev/ha_contract-vs-main.txt).
- Own diff: `git diff 19a1d2835f...351b16ea47`, minus `tests/ha_contract.py`, is byte-identical to `git diff c037279b0b...154026b63c` (index lines ignored). The PR's own change now has 10 files: F.json, run.sh, guard_pins.py, the delivery row and the six ledger rows. It no longer touches `tests/ha_contract.py`.
- Merge with main: `git merge-tree --write-tree origin/main 154026b63c` exited 0 with tree 2654f9eaa3 (ev/merge-tree.txt).
- Step 1, mutation proof at the head: `bash dev/audit/rounds/round11/D3/pins-solver/run.sh F` printed `SURVIVED NULL`, then `KILLED` for ef7b85a510c47950, 3067ff76235329e4, 9aa50bd32847b4dd, 1e3d68358832d695, b53efc6448b724e4 and 92e6a72a53dd339f (ev/run-F.txt). Afterwards the worktree was clean.
- Null control: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` printed `ALL 257 GUARD PIN CHECKS PASSED` (ev/cheap-checks.txt).
- No-copies: `tests/closure.py no-copies` printed `closure: no test file defines a symbol production also defines` and returned rc 0 (ev/closure.txt).
- Scope: `closure.py select --diff <merge-base>` printed `MODE: SCOPED -- 3 script(s) run, 33 scoped out`, which is doc_claims, entities and guard_pins. ha_contract dropped out because the PR no longer touches it (ev/closure.txt). With `PYTHONPATH=tests/hastub`, ha_contract printed `ALL 107 contracts PASSED` and `ALL 4 convention checks PASSED`, `structure.py` printed `STRUCTURE RATCHET PASSED`, entities printed `ALL 2825 ENTITY CHECKS PASSED` and doc_claims printed `ALL 447 checks PASSED` (ev/cheap-checks.txt).
- Steps 4, 5, 14 and 16 are unchanged from the previous round: the delta touches no golden or claim file, no VERSION or manifest, no budget and no actuator path.
- CI: `merge_train.py classify 154026b63c --pr 3992` printed `WAIT 154026b63cfe2795b81b5131906cec0a9520f1ba pending: gate red: none` on every one of the polls between 04:58 and 05:34 UTC (ev/classify-log.txt), so the verdict carries `pending-ci: gate`. No red is in the owed-reds set (ev/owed-reds.txt).

## Notes

- Note: body-stale: The body's paragraph "One commit outside the pins: `tests/ha_contract.py`'s HA release-order helper is renamed `_release` -> `_release_key`" no longer describes the head. Main's #3989 renamed it to `_release_order`, and the merge 417821329 took main's side, so the PR's diff no longer touches that file. The `## Head` line also calls the merge "an automatic merge by the orchestrator's script", but 417821329 resolved a conflict, and the body describes no resolution. The gate-scope line still lists ha_contract among the scoped scripts, while the head selects three. Carry: dismissed: paperwork on a tests-only PR, settled by the next body refresh

## Findings

None.
