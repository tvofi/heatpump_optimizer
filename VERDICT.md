Fix review: merge 1980f384d2774f21b81b87b938a87a6f9cc024c3

bus-nonce: 97662abf232b7bdd26208a09edbb7a85

Round: second (delta review, tvofi 2026-11-09): `git diff e2a25025a041b3cf662b4db176c35ca76f48ab38 1980f384d2774f21b81b87b938a87a6f9cc024c3`; authored delta e2a25025..7ddd2a53 (one commit 722572e78b), 1980f384 a clean merge of origin/main 82fd691f.

## Findings

- Prior block resolved. `class-open: axis every mode unenumerated` (closeout.py plan_refs): `plan()` now takes `named` and `lossless` with no default, so an omitting caller raises TypeError; `closeout.plan_refs` passes `named_refs(refs, prs, c.roster)`, `lossless=True`, `on_main=merge_adds_nothing`; `plan_topic` takes a required `named` and refuses a named topic, and `main()` passes it. The body's "Every planner of ref deletion" table enumerates the five modes (default, --lossless, --topic, --prepr-receipts, closeout step 2) with the rule that returns them. I re-ran both rules: rule 1 returns only closeout.py (ev/rule1.txt); rule 2 returns the 10 files the body names (ev/rule2.txt). A broader grep of mine (update-ref -d, -XDELETE, push ":ref", ev/broad_grep.txt) turns up only self-test fixtures, local refs and worktree_gc.sh's local branch delete, none of which plans over the remote branch list. So no mode is left un-dispositioned. Each mode has a null control: the closeout arm "null: uncited and off the base ... delete", the CLI arms "null: the uncited residue ref is archive-deleted" and "null: uncited, the same --topic plans the ref", plus the existing lossless nulls. Carry: dismissed: resolved at this head
- Prior survivors M9, M10, M11, M15, M16 are closed. I re-ran M9, M11 and M16 (= R6) myself and all three are KILLED. M10 and M15 are killed per the body; I did not re-run them. Carry: dismissed: resolved at this head
- Note: stale-figure: the body's older `## Figures` section (122 checks) and `## Dry run` are labelled as the pre-merge head's. `## Repair figures` (137 / 57) match this head. Paperwork, not a block. Carry: dismissed: labelled historical figures, current ones re-derived
- Note: non-required red: `tests / nightly-status` concluded failure at this head. classify reads it as not owed (GREEN, red: none); it is the nightly status mirror, not this diff. Carry: dismissed: non-required check, not owed (tvofi 11-07)

## Evidence

- Head `1980f384d2774f21b81b87b938a87a6f9cc024c3` (ev/HEAD.txt), equal to the PR's live headRefOid read before posting. Reviewed in a detached worktree at that SHA. dev/governance/roles/ is unchanged against main (the three-dot diff is empty).
- `prune_refs.py --self-test`: `SELF-TEST PASS (137 checks)`; `closeout.py --self-test`: `closeout self-test: 57 checks, 0 failed` (ev/selftests.txt). Both equal the body's repair figures.
- My mutants on the changed code (ev/mutants.txt, driver ev/mutant_driver.sh): 9 run, 9 KILLED, 0 survivors. The 9 are R1 closeout named=frozenset(), R2 closeout lossless=False, R3 closeout on_main always-true, R4 plan_topic named refusal off, R5 main() passes named=frozenset() to plan_topic, R6/M16 named=frozenset() in main, R7 main lossless forced False, M11 and M9.
- `git merge-tree --write-tree origin/main 1980f384...`: rc 0, tree 7cb067216c5a (ev/mergetree.txt).
- CI: ciproxy/4327-7ddd2a53 RESULT.md shows run.sh rc=0, 50 selftest steps rc=0, structure rc=0 and lints rc=0 (ev/ciproxy.txt). GitHub `merge_train.py classify 1980f384... --pr 4327` read WAIT from 13:36Z and `GREEN ... pending: none red: none` at 13:50:46Z (ev/classify.txt). The only non-success check run is nightly-status (ev/checks_open.txt).
- No custom_components/ or www/ change, so no D12 matrix applies. VERSION, the manifest and RELEASE_NOTES.md are untouched by the delta.
