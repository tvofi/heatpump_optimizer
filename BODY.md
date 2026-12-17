R11-CLOSEOUT-BRANCH-CLEANUP, preparation phase only (owner order 2026-12-17, plan deviation (af)): the branch-pruning check, run as a dry run. No branch or ref on origin was deleted.

`tools/audit/seat/prune_refs.py` already held the closure pruning (R9-CLOSURE-BRANCHES, R10-CLOSEOUT-CLEANUP), so this extends it rather than adding a second instrument (fixer.md step 17, the existing mechanism). Its default plan archives and deletes the residue (refs with no PR or only a closed one), so it could delete an unmerged commit. The group brief allows a deletion only once nothing unmerged would be lost. Three changes:

- `--lossless` deletes a ref only on one of two proofs: its tip is reachable from main, or a PR from it merged or closed and `merge_adds_nothing` holds (`git merge-tree --write-tree main <tip>` returns main's own tree). Every other ref becomes `keep-unproven-unmerged`, whatever its family or age, and `--lossless` refuses to run without `--roster-file`.
- In every mode, `named_refs` keeps any ref an open PR names (its head, its base, or a whole token in its body) and any ref a live roster group names (`branch_of`, or a token anywhere in its record). It sits under `main`, the tools ref and the open-PR head keep in `classify`'s order.
- `--dry-run` is now a real flag, exclusive with `--apply`. The instrument page already documented it, but argparse had no such flag. The text output ends with one line per family.

Alternatives considered. A new standalone script was rejected because it would duplicate `classify`/`plan` and the push arm, two owners of one concern. Changing the default plan to lossless was rejected because it would silently reverse the 2026-10-14 archive-the-residue ruling that the R9/R10 closures ran under. A flag keeps both behaviours explicit.

## Head

3c1ef702f4762efcf1f2b9b0399e12371e1b09e7 (`handoff/r11-closeout-branch-cleanup-prep`), one commit on base `173db73555bcffc771bffa235a073468fe63deec` (origin/main at 2026-12-17 07:22:49 UTC; the dry run read it then).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 173db73555bcffc771bffa235a073468fe63deec...HEAD --mutant 'tools/audit/seat/prune_refs.py:168 LINE_REVERT' --cmd 'python3 tools/audit/seat/prune_refs.py --self-test'`:

    PROOF tools/audit/seat/prune_refs.py:168 LINE_REVERT: killed by tools/audit/seat/prune_refs.py, which the diff changed; green on the head and on an inert edit

Line 168 is `_DELETE_RULES`. Reverting it drops `DELETE_CONTENT_ON_MAIN`, so a proved ref is kept. The self-test arm "lossless keeps the unmerged-commit branch and deletes the one on main" goes red on that mutant. `python3 tests/mutation_table.py --pin-killed --base origin/main` prints `PIN KILLED: nothing to pin` (0 new unpinned sites).

## Unpinned sites

none: `--pin-killed` reports 0 new unpinned sites, and the diff is under `tools/`, where the self-test is the killing check.

## Null control

- Self-test, against a throwaway git repo: `merge_adds_nothing` is false on the fixture branch `t-plus`, which holds an unmerged commit. Under `--lossless` with a closed PR, that branch is `keep-unproven-unmerged`. Without `--lossless`, the same branch is `archive-delete`. The sibling `t-ok` (its change already on main) is deleted. Pure arms cover the same thing: an unmerged `handoff/*` of a merged PR and a `ci-probe/*` ref are kept under `--lossless` and deleted by the default plan. Content on main with no PR is kept. A named ref is kept and the same ref unnamed is deleted. `names_in` never matches a prefix (`handoff/xt`, `handoff/x-r22`).
- Dry run: on the same inputs, the default plan would delete 4230 refs and `--lossless` deletes 213 (figures below).

## Figures

- `python3 tools/audit/seat/prune_refs.py --self-test`: `SELF-TEST PASS (122 checks)`. The new arms are in `_self_test_lossless` and at the end of `_self_test_git`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tests/closure.py select --diff 173db735...`: `MODE: SCOPED -- 0 script(s) run, 42 scoped out` (3 changed files, all in `tools/audit/seat/`).

## Dry run (2026-12-17, not applied)

Command: `python3 tools/audit/seat/prune_refs.py --lossless --dry-run --roster-file <roster> --prs-file <prs.json> --json`. Live refs came from `git ls-remote --heads origin` at 07:22:49 UTC, with every tip fetched locally so ages and merge proofs could be read. The roster is `dev/programme/rosters/wave-r11-groups.json` at `handoff/audit-r11-roster` (351 groups). The PR file has every PR from the REST `pulls?state=all` pages: 3225 PRs (6 open, 3047 merged, 172 closed), mapped to `state`/`headRefName`/`baseRefName`/`body`.

- Branches now: 4450.
- Would delete: 213. Of these, 201 are `delete-merged-into-main` and 12 are `delete-pr-closed-content-on-main`. 213 tags would be written first.
- Kept: 4237. By rule: 4017 `keep-unproven-unmerged`, 181 `keep-young-tip`, 27 `keep-named-by-open-pr-or-group`, 4 `keep-live-session` (`claude/*`), and 8 `keep` (main, `toolchain/stable`, 6 open-PR heads).
- Independent re-check of each deletion's proof. For all 201 tip-in-main refs, `git merge-base --is-ancestor <sha> origin/main` passed (0 failures printed). For all 12 content-proof refs, `git merge-tree --write-tree origin/main <sha>` returned the tree of `origin/main^{tree}`: 12 `SAME`, 0 `DIFF`.
- Never selected: `main` is `keep`. No ref with an open PR or a named ref is in the delete set, because `classify` returns those keeps before any delete rule.

By prefix (refs / would delete / kept by rule):

| prefix | refs | delete | kept |
|---|---|---|---|
| handoff-wip | 1153 | 68 | unproven 1021, young 64 |
| dispatch | 593 | 0 | unproven 540, young 52, named 1 |
| verdict | 527 | 0 | unproven 523, young 3, named 1 |
| handoff-body | 491 | 0 | unproven 480, young 10, named 1 |
| probe | 390 | 0 | unproven 385, young 2, named 3 |
| ciproxy | 294 | 0 | unproven 282, young 11, named 1 |
| handoff | 221 | 132 | unproven 72, young 11, named 6 |
| review | 144 | 0 | unproven 140, young 4 |
| inbox | 131 | 0 | unproven 131 |
| tokens | 129 | 0 | unproven 117, young 12 |
| design-verdict | 108 | 0 | unproven 104, named 4 |
| design | 106 | 0 | unproven 98, named 8 |
| wip-sync | 75 | 0 | unproven 65, young 10 |
| fix | 29 | 13 | unproven 10, open PR 6 |
| batch | 23 | 0 | unproven 23 |
| archive | 10 | 0 | unproven 10 |
| claude | 4 | 0 | live session 4 |
| plan-verdict | 4 | 0 | unproven 4 |
| eval-review | 3 | 0 | unproven 3 |
| proto, reference, survey | 2 each | 0 | proto: unproven 1, named 1; reference, survey: unproven 2 |
| main, toolchain | 1 each | 0 | keep |
| dependabot, mm, rca, scratch | 1 each | 0 | unproven 1 |
| heartbeat, plan | 1 each | 0 | young 1 |
| study | 1 | 0 | named 1 |

## Red checks

none

## Forward-carry

- The lossless rule cannot reach the "at most 4 branches" end state. After every round-11 PR merges, about 4000 refs will still be `keep-unproven-unmerged`. Most are orphan-commit families (`handoff-body`, `dispatch`, `verdict`, `tokens`, `inbox`, `probe`, `review`), whose tips share no history with main, so `merge_adds_nothing` can never prove them. The deletion seat needs an owner ruling on whether an archive tag at the tip counts as "nothing unmerged is lost", as the 2026-10-14 ruling held for R9. Without that ruling, the seat stops at roughly the kept count above. Re-measure the figure at the deletion seat's own head with the dry-run command above (null control: the same run without `--lossless`). Carry: R11-CLOSEOUT-BRANCH-CLEANUP
- `prune_refs.py`'s live PR read is `gh pr list`, which is GraphQL and refused in cloud seats. The dry run used `--prs-file`, built from REST `pulls?state=all` pages with `body` and `baseRefName`. The deletion seat builds the same file. Carry: R11-CLOSEOUT-BRANCH-CLEANUP

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
