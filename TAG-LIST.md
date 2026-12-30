# The order from the last product merge to the closed round

Minutes are from this box (4 cores, shared) unless marked. `R` is `dev/programme/rosters/wave-r12-groups.json`. Nothing here was run outside a copy.

## A. After the two product merges, before the records merge

| # | What | Command | Minutes | Tried |
|---|---|---|---|---|
| 1 | Take main in | `git merge origin/main` on `handoff/r12-m4-joined` | 1 | clean at dfbf802919 |
| 2 | Delivery rows of the new merges | list them in `merges.json` as `[{number, merge_sha, title, head_ref, state}]`, then `python3 tools/audit/seat/record_row.py --plan --merges-file merges.json --roster-file R > plan.json` and `python3 tools/audit/seat/record_row.py --apply --plan-file plan.json --root .` | 1 | yes, #5030 |
| 3 | Figures: regret, operation, generality, product_green, first_pass, lead_time | `git show f573b95b99:objective_r12.py > ../objective_r12.py`, then `python3 ../objective_r12.py --repo . --out ../objective --jobs 2` in a checkout of main; copy `OBJECTIVE.json` to `dev/audit/yardstick/round12/` and `operation.tsv` to `dev/audit/rounds/round12/product-reads/` | 8 alone, 17 beside other runs | yes |
| 4 | Roster edits: section C, then `bash retarget.sh` last | see C | 2 | retarget.sh on copies of both rosters |
| 5 | The four state documents, from the final roster | `gh api 'repos/tvofi/heatpump_optimizer/pulls?state=open&per_page=100' --jq '[.[]\|{number,head:.head.ref,state:"OPEN"}]' > pr.json`, then `python3 tools/audit/seat/state_docs.py --roster-file R --pr-state pr.json --mirror dev/archive/rounds/round12/state` | 1, and 5 by hand | yes |
| 6 | Lints | `node tools/policy/brief_lint.mjs`, `node tools/policy/policy_lint.mjs`, `python3 tests/entities.py`, `python3 tests/doc_claims.py`, side by side | about 30 (entities.py alone 29 beside other runs) | yes |

Step 5, by hand: the generator writes open pull requests and seat worktrees into the documents again. The branch holds an edited version that replaced them with pointers; read `git diff` before the commit and keep the pointers.

## B. The tag, after the records merge

| # | What | Command | Minutes | Tried |
|---|---|---|---|---|
| 7 | The 7 confirmed causes | `python3 -I tools/audit/seat/roster_edit.py set-bugs ALL @set-bugs-confirmed.json --checkout . --worktree <empty dir> --roster-ref handoff/audit-r12-roster --branch handoff/audit-r12-roster --lint-cwd <clean checkout of main> --push` | 2 (estimate) | by the seat that confirmed them, without `--push` |
| 8 | The ledger | `python3 -I tools/audit/seat/loop_ledger.py --require-recorded --round 12 --roster-ref origin/handoff/audit-r12-roster` | 1 (estimate) | by that seat |
| 9 | The full run of main is green | `gh api repos/tvofi/heatpump_optimizer/commits/<sha>/check-runs` | about 105 (the time to `gate` that the hotfix record gives) | no |
| 10 | Release notes | put `NOTES-v12.md` of `probe/pre-t-release-notes-v12-draft` at the top of `RELEASE_NOTES.md`, uncommitted; fill `[FIGURE]`, `[PR-BATCH]`, `[PR-LATE]`; name the records pull request too | 10 by hand | yes |
| 11 | Trial | `python3 tools/release/stamp.py --round-close 12 --title "Round 12" --dry-run` | 1 | yes, below |
| 12 | Stamp | the same without `--dry-run`, with `--push --push-key <key>` | 5 (estimate) | no |

**The stamp does not see the placeholders.** Its trial accepted the draft with `[FIGURE]`, `[PR-BATCH]` and `[PR-LATE]` still in it.

## C. Roster edits this job found, for the roster seat

`roster_edit.py` refuses these outside the roster seat's lane, so they were not tried to the end. The texts are in `carries/`.

1. `append-carry R12-TEXT-verify-docs @carries/4379.txt` and `wire-issue R12-TEXT-verify-docs 4379`: the issue is open and only a finished group names it.
2. `append-carry R12-TEXT-verify-dev @carries/playbook.txt` and `@carries/round-numbers.txt`.
3. #3800: `R12-LEDGERED-SURVIVORS` holds the issue but is `carries-open`, which takes no carry. Put `carries/3800.txt` in its brief with `edit-brief`, or name another group.
4. Homes for #4978, #4979, #4980; close #4942; #4932 closes with its repair.

## D. The closeout, after the tag

| # | What | Command | Minutes | Tried |
|---|---|---|---|---|
| 13 | Dry plan | `python3 tools/audit/seat/closeout.py --roster-file R --orch-root <orchestrator folder> --successor 3394` | 4 to 10 | yes |
| 14 | Apply | the same with `--apply` | not known; 792 tags and as many deletes | no |
