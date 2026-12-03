Fix review: merge adb30f265c7040b93c4d5e0d17a885e9aef98277

bus-nonce: 347d4e7b3b642c725c92987fc3278086

## Summary

Round 1 review of PR #4061 (R11-INSTR-prepr-once) at head adb30f265c7040b93c4d5e0d17a885e9aef98277, from a detached worktree at that head. Merge base 346e83fa5551. `git merge-tree --write-tree origin/main <head>` exits 0 (ev/merge_tree.txt). No role-contract drift between the merge base and origin/main.

Note: figure-moved: `python3 tools/audit/seat/prune_refs.py --self-test` prints `SELF-TEST PASS (103 checks)` at this head, where the body says 97 (ev/st_prune.txt).
Note: figure-moved: `git ls-remote origin 'refs/prepr-receipts/*' | wc -l` reads 568 now, where the body says 540. The live listing grew. The shape claim holds at 568: 0 names parse as three-part names and 568 match the two-part pattern (ev/receipts_ls.txt).
Note: figure-moved: on the `mut:covered` mutant I measured `579 passed, 1 failed`, where the body says 558/22. My mutant was uncommitted, so the fixture rows that clone the committed diff stayed green. The one failure is the named row, with the same got 150, wanted 101.

## Evidence

- RESULT: `python3 tools/pr/prepr_receipt.py --self-test`: 49 checks, 0 failed, rc=0 (ev/st_receipt.txt).
- RESULT: `bash tools/pr/app_push.sh --self-test`: 220 checks, 0 failed (ev/st_app_push.txt).
- RESULT: `bash tools/audit/seat/body_push.sh --self-test`: 63 checks, 0 failed (ev/st_body_push.txt).
- RESULT: `bash tools/audit/seat/pr_args.sh --self-test`: 291 checks, 0 failed. Its in-tree MUTANT rows for opown, ownpr, reopen, updhandoff, updusage, updmerged and mdinstall each pass, which means each mutant turns its arm red (ev/st_pr_args.txt).
- RESULT: `bash tools/audit/seat/handoff_push.sh --self-test`: 9 checks, 0 failed (ev/st_handoff.txt).
- RESULT: `python3 -I dev/audit/rca/open_prepr_receipts.py --self-test`: PASS, 0 failed (ev/st_rca.txt).
- Mutation proof, prepr.sh `mut:covered`: I replaced the line with `:` and ran `bash tools/pr/prepr.sh --self-test`. It went `579 passed, 1 failed`, rc=2, and the failing row was `FAIL (a, receipt) a receipt ref at HEAD's tree covers the code lane ... (got 150, wanted 101)` (ev/st_prepr_mut_covered.txt). The mutant is killed.
- Targeted mutants on `tools/pr/prepr_receipt.py`, the reviewer's own, under its self-test (ev/mutants_receipt.txt):
  - always-covered (`u = []`): killed by rows (e), (d) and (c).
  - drop the main term of U: killed by (b) and (h2).
  - any lane covers: killed by (f), (a) and (p1).
  - no Prepr-key check on local refs: killed.
  - the row exemption swallowing a code path: killed by (e).
  - `mut:listed` removed: killed by (p3).
  - publish's `hit[3] != "local"` relaxed: survives, and is equivalent. An origin hit always has a code-lane receipt listed at its tree, so the next guard returns "" anyway.
  - The main-off-chain guard in `cover` removed: survives (see Findings).
- Null control, the brief's: row (e) is uncovered with `src/y.py` named when one byte of code is past T, and covered without that byte. My always-covered mutant turns (e) red, so the arm moves only in the covered case.
- `mut:bare`: row (p4) is present at this head. I did not mutate it separately. The body's claim stands on the row's existence and on the 49/0 run.
- Design check: a hotfix- or caller-scoped run sets `PREPR_SKIP_CODE` in-shell. `receipt_skips` (compgen over `PREPR_SKIP_*` other than CLOSURES) then refuses to write a receipt. A covered run also writes none, so a scoped run's receipt never covers a full run. A `PREPR_SKIP_CLOSURES` run writes lanes `code` only.
- VERSION, the manifest version, `RELEASE_NOTES.md`, `tests/golden/` and `tests/structure_budgets.json` are untouched in the merge-base...head diff. The diff has no `custom_components/` path.
- Body head: the body measured 2350098680. This head adds only a merge of origin/main (2d2f81b0e2) and the delivery row (adb30f265c). I measured at adb30f265c directly.
- CI and the heavy lanes (gate, mutation table) are cited from CI, not re-run. The classify line is below.

- RESULT: CI: `merge_train.py classify adb30f265c7040b93c4d5e0d17a885e9aef98277 --pr 4061` -> `GREEN adb30f265c7040b93c4d5e0d17a885e9aef98277 pending: none red: none` (rc 0, ev/classify.txt). The PR head was re-read before return and is unchanged. Nothing is red, so no Red checks answer is owed.

## Findings

- Follow-up: surviving mutant: in `tools/pr/prepr_receipt.py` `cover`, the guard `if base not in git(cwd, "rev-list", "--first-parent", main ...)`, which returns `RECEIPT: none: main-off-chain`, can be deleted and every self-test row still passes. No row drives a merge base that sits off main's first-parent chain. The guard is conservative: without it, the code lane may be skipped at such a base rather than re-run. It is not in the body's Unpinned sites, whose driver drew at most 40 mutants per file. Carry: dismissed: conservative-direction guard reached only when a branch forks from a side-branch commit later merged into main; its absence widens coverage only to content CI measured on that side branch, and a row pinning it is a test-only follow-up with no wrong skip at any first-parent base
- Residual: the share of first pushes whose CI is green, which the brief asks for before and after, is not measured. It needs first pushes opened under the receipt, which only exist after the merge. Carry: dismissed: no population exists before merge; the Prepr-wall-s trailer each new receipt carries is the post-merge instrument
