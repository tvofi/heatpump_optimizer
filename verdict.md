Fix review: merge f5ccf0cabb84cf02319a316caf3841e2c1a8c041

bus-nonce: 0373bf73878b574a34180da6dc521b44

Round 2 (later round over the reviewed head a222427e96def9d341757cef6ba168338bb22326; scope: delta). The previous verdict at a222427e96 was `merge` and recorded no finding, so no prior finding is open.

## Evidence

- RESULT roles-current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- RESULT delta: `git diff a222427e96 f5ccf0cabb` is the merge of origin/main `37004716ad` (#3978, R11-D3-PINS-sysid, and #3997, selftest-absorb) into a222427e96. It touches no file under `custom_components/` (empty `--stat`), so step 12's widening does not apply.
- RESULT review_carry: `review_carry.py a222427e96 f5ccf0cabb` prints `FRESH-REVIEW`, because f5ccf0cabb is not the automatic merge of its parents. `git merge-tree --write-tree a222427e96 37004716ad` conflicts in `dev/audit/config/scopes.json` and `tests/guard_pins.py`, and `tests/closures.json` resolves through LEDGER-MERGE (`ev/review_carry.txt`, `ev/resolution_vs_auto.txt`).
- RESULT own-diff unchanged: the PR's own diff before the merge (`aa8f3a2fe3..a222427e96`) and after it (`37004716ad..f5ccf0cabb`) differ only at the two resolved conflicts and in hunk offsets (`ev/own_diff_interdiff.txt`).
- RESULT scopes.json resolution: this PR moves `tools/policy/**` from s8 to s10, and main moves `tests/g*` from s8 to s10. The resolution keeps both moves: s8 = `tests/{a,b,c,d,fi,fr}*`, `tests/features_*`, and s10 adds `tools/policy/**` and `tests/g*`. `python3 -I tools/audit/check_scopes.py --repo .` at the head exits 0, with D5 s8 at 2905 units and s10 at 3865 units, both under `ledger.max_units` 4500 (`ev/check_scopes.txt`).
- RESULT guard_pins.py resolution: the lines this PR adds to `tests/guard_pins.py` relative to main are the same 510 at a222427e96 as at f5ccf0cabb, plus two blank separator lines (`ev/guard_pins_added_lines_interdiff.txt`). Main's sysid block and both `main()` loops are kept. `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at the head prints `ALL 379 GUARD PIN CHECKS PASSED` (rc 0), with 23 `R11-SEAM-cycle-reporting-p2`, 34 `R11-D3-PINS-fabric` and 61 `R11-D3-PINS-sysid` lines. 379 = the previous round's 318 + main's 61 sysid pins (`ev/guard_pins.txt`).
- RESULT structure: `python3 tests/structure.py` at the head prints `STRUCTURE RATCHET PASSED` (`ev/structure.txt`).
- RESULT merge-tree: `git merge-tree --write-tree origin/main f5ccf0cabb` exits 0 at origin/main `37004716ad`, which is the head's own merge base (`ev/merge_tree.txt`).
- RESULT versions: `VERSION`, the manifest, `RELEASE_NOTES.md` and both claim files are absent from the three-dot diff.
- RESULT ci: `merge_train.py classify f5ccf0cabb --pr 3984` exits 4 and prints `APPROVAL-OWED f5ccf0cabb84cf02319a316caf3841e2c1a8c041 1 budget raise(s), first .claude/workflows/policy_budgets.json: files_tokens.dev/governance/dimensions/D15.md: 824 -> 832 (a cap went up): a raise is the owner's (0013): tvofi's approval is on a222427e96de, not this head f5ccf0cabb84: an approval covers only the commit it was given on`. Per the brief, the head is judged GREEN; the owner's approval of the raise at this head follows the verdict (`ev/classify.txt`).
- RESULT red checks: the live failing check runs at the head are `budget-raise-gate / budget-raise-gate` and `gate` (`ev/live_reds.txt`), and both are in the owed-reds set (`ev/owed_reds.txt`). The body's `## Red checks` answers `budget-raise-gate`. `gate` fails at the head only because that approval is owed (the packet's `approval-owed` advisory, `merge_train.approval_owed`), so it is the same red, answered by the same line.
- RESULT head: the PR's head when this verdict was written is `f5ccf0cabb84cf02319a316caf3841e2c1a8c041`, the head measured, and the body's `## Head` describes it.

## Findings

- Note: stale-figure: the body's `## Red checks` gives the D5 re-cut as s8 3379 and s10 3234 units. At this head, after main's `tests/g*` move, `check_scopes.py` reads s8 2905 and s10 3865, still both under 4500. This is paperwork and blocks nothing. Carry: dismissed: a body figure superseded by a later main merge; no later stage is constrained
