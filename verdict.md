Fix review: blocked 7fea239749bc2b3acd7d4579bcef0a92d89a1679 tests-red: tests/doc_claims.py comment ratchet refuses a new over-40-word sentence in tests/guard_pins.py

bus-nonce: 488c85a0e96b38f89bdc5862a39dd6b1

## Block

The required lane `tests / fast (3.14)` is red at this head and at the live head ab8b395eac, because of a test-code defect that this pull request adds. In `tests/doc_claims.py`, the check "no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)" fails with `REFUSE tests/guard_pins.py: long units 2 -> 3; new: "Each pin drives the finding's own entry point on a live coordinator ..."; REFUSE scope total: long units 2292 -> 2293`. The sentence is in the new `# --- R11-D3-PINS-fabric` header comment, `tests/guard_pins.py:1737`.

- Reproduced locally at 7fea239749: `env PYTHONPATH=tests/hastub python3 tests/doc_claims.py` returns rc=1, with 1 of 447 checks failing (ev/doc_claims-at-head.log).
- Null control: I changed only the `; the key` to `. The key` in that comment, in a separate worktree. The ratchet line then reads `ok` and the run exits rc=0 (ev/null-control-split-sentence.diff, ev/doc_claims-split-null.log). So one comment sentence fully explains the red.
- CI shows the same failure: `tests / fast (3.14, 3/3)` at 7fea239749 (job 142270482909) and `tests / fast (3.14, 4/4)` at ab8b395eac (job 142289100951), both `FAILED python3 tests/doc_claims.py` (ev/ci-fast-*.log). `tests / fast (3.14)` is in the `merge_train.py owed-reds` set. The bot's closures autofix commit does not touch `tests/guard_pins.py`, so the red carries to the live head.

Repair: split or shorten that comment sentence, then re-run `tests/doc_claims.py`. Nothing else in the review blocks.

## Findings

- Note: root-cause-detectable: tests / fast (3.14): the body's `## Red checks` says `none`, but the red is on the head itself. The scoped gate the body cites (`python3 tests/closure.py select --diff origin/main`, 3 scripts) selects `tests/doc_claims.py`, which is the script CI ran and failed (`MODE: SCOPED -- 3 script(s) run`). Running the local gate before the handoff would have shown this red in about 30 s. Carry: #3916

## Evidence

- RESULT mutation proof (`bash dev/audit/rounds/round11/D3/pins-fabric/run.sh guard_pins features_surface ledger_features_plan`, at 7fea239749, rc=0, ev/mutation-proof-run.log):
  - guard_pins: `SURVIVED NULL`, and all 34 part-C patches read `KILLED`, matching the body's kill table.
  - features_surface: `SURVIVED NULL`, 12 of 13 `KILLED`, `SURVIVED 74dbcc2e`, and `CTRL_eqconst`/`CTRL_comment` read `SURVIVED`, as the body states.
  - ledger_features_plan: 2 of 2 `KILLED`.
- Not re-run by me: `ledger_guard_pins` (38 sites) and `ledger_features_surface` (41 sites). Those figures are the fixer's and are not verified here. CI's `tests / mutation` reads success at 7fea239749 and ab8b395eac.
- RESULT merge-tree: `git merge-tree --write-tree origin/main 7fea239749` exits 0, and the same holds for ab8b395eac. No conflict (ev/merge-tree.txt).
- RESULT untouched: the merge-base three-dot diff touches nothing under `custom_components/`, `VERSION`, `RELEASE_NOTES.md`, `tests/golden/` or any `*budgets.json`.
- RESULT head: the PR head moved to ab8b395eac, one `github-actions[bot]` commit `ci: re-record closures` that changes `tests/closures.json` only (the UNDER-SCOPED autofix). `review_carry.py 7fea239749 ab8b395eac` prints `CARRY`. The block holds at both heads.
- RESULT CI: `merge_train.py classify 7fea239749 --pr 3988` printed `WAIT ... pending: gate red: none` on every poll (ev/classify.log). I did not wait longer, because the block is a reproduced test defect, independent of CI. The packet's red digest at 7fea239749 is `gate`, `tests / closures` (UNDER-SCOPED, autofixed by ab8b395eac), `tests / fast (3.14, 3/3)` (this block) and `tests / nightly-status` (not in owed-reds, so owed no answer).
- Round: first review of this PR.
