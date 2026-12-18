R11-CLOSEOUT-BRANCH-CLEANUP, preparation phase only (owner order 2026-12-17, plan deviation (af)): the branch-pruning check, run as a dry run. No branch or ref on origin was deleted.

`tools/audit/seat/prune_refs.py` already held the closure pruning (R9-CLOSURE-BRANCHES, R10-CLOSEOUT-CLEANUP), so this extends it rather than adding a second instrument (fixer.md step 17, the existing mechanism). Its default plan archives and deletes the residue (refs with no PR or only a closed one), so it could delete an unmerged commit. The group brief allows a deletion only once nothing unmerged would be lost. Three changes:

- `--lossless` deletes a ref only on one of two proofs: its tip is reachable from main, or a PR from it merged or closed and `merge_adds_nothing` holds (`git merge-tree --write-tree main <tip>` returns main's own tree). Every other ref becomes `keep-unproven-unmerged`, whatever its family or age, and `--lossless` refuses to run without `--roster-file`.
- Every planner keeps any ref an open PR names (its head, its base, or a whole token in its body) and any ref a live roster group names (`branch_of`, or a token anywhere in its record), as `keep-named-by-open-pr-or-group` (`named_refs`), under `main`, the tools ref and the open-PR head keep in `classify`'s order. `plan()` takes `named` and `lossless` as keywords with no default, so a caller that omits either raises `TypeError` rather than planning without them; the planners are enumerated in the Head section below.
- `--dry-run` is now a real flag, exclusive with `--apply`. The instrument page already documented it, but argparse had no such flag. The text output ends with one line per family.

Alternatives considered. A new standalone script was rejected because it would duplicate `classify`/`plan` and the push arm, two owners of one concern. Changing the default plan to lossless was rejected because it would silently reverse the 2026-10-14 archive-the-residue ruling that the R9/R10 closures ran under. A flag keeps both behaviours explicit.

## Head

The repair head is `722572e78b7cf23549bb83b75455b0708fba985f` on `handoff/r11-closeout-branch-cleanup-4327-modes`, one commit on `e2a25025a041b3cf662b4db176c35ca76f48ab38` (the reviewed head; `git merge-tree --write-tree origin/main HEAD` at `origin/main` `99d5cea938fc`, read 2026-12-18 UTC: no conflict, so no re-merge). It answers the `Fix review: blocked e2a25025 class-open: axis every mode unenumerated` verdict (`probe/rev-4327-f2d8e703`):

- **Root fix.** `prune_refs.plan()` now requires `named=` and `lossless=` (keyword-only, no default). `closeout.plan_refs` (the round closeout's ref step, which `step_refs` writes under `closeout.py --apply`) passes `named=prune_refs.named_refs(refs, prs, c.roster)`, `lossless=True` and `on_main=merge_adds_nothing(c.main, sha, git=c.run_git)`. Closeout always reads the round roster, so `--lossless`'s precondition holds. `plan_topic` takes a required `named=` and refuses the whole topic when one of its refs is named, and `main()` passes it. Rejected alternative: computing `named` inside `plan()`. That would move the PR-list and roster reads into the pure planner, which today takes only the indexed `prs` map, and `index_prs` drops the `body` and `baseRefName` fields the keep reads.
- **Why closeout is lossless, not archive-delete.** The group brief allows a deletion only "after verifying nothing unmerged is lost", and closeout is the instrument the round-11 closure runs. The default `prune_refs.py` arm stays archive-the-residue, as the PR's alternatives paragraph states. That leaves the "at most 4 branches" tension, carried under `## Forward-carry`.
- **Closeout fixture.** The `--apply` fixture's `handoff/old-topic` now has a MERGED PR, and its content lands on main as a distinct squash commit. Under lossless it is deleted by the content proof, and the orphan `handoff-body/old-topic` (no PR, tip not in main) is kept, with a new check. A first attempt wrote the squash with `commit()`, which produced a commit byte-identical to `side` (same parent, tree, message and fixed dates), so `side` became reachable from main. The squash now carries its own message.
- **Surviving mutants closed** (`_self_test_cli` drives `main()` over `--refs-file`, `--prs-file` and `--roster-file`, with `refs_reachable_from_main` stubbed so it reads no checkout): M16 by the named keep of a body-cited ref through `main()`, M11 by the `--lossless` refusal without `--roster-file` (rc 2), M9/M10 by a live group whose `branch_of` is composed from its id and whose brief cites a different ref (the two arms apart), and M15 by the exact per-family summary lines.

### Every planner of ref deletion (the axis the block names)

Rule 1, the callers of prune_refs' planners: `git grep -nE "import prune_refs|from prune_refs"` returns only `tools/audit/seat/closeout.py`. Inside `prune_refs.py`, the production calls of `plan`, `plan_topic` and `prune_receipts` are in `main()` and in `plan_topic`.

| mode / caller | named keep | lossless | pinned by |
|---|---|---|---|
| `prune_refs.py` default (`main` → `plan`) | `named_refs` | `lossless=False` (archive-the-residue ruling) | `_self_test_cli` "a ref an open PR's body cites is kept by main()'s named keep" |
| `prune_refs.py --lossless` (`main` → `plan`) | `named_refs` | `--lossless`, refused without `--roster-file` | `_self_test_cli` refusal + null; `_self_test_git` lossless arms |
| `prune_refs.py --topic` (`main` → `plan_topic` → `plan`) | refused whole when a topic ref is named | open-PR refusal + `cherry_plus` proof on code refs, then all archive-delete | `_self_test_git` "a topic with a ref ... names is refused"; `_self_test_cli` `--topic` + null |
| `prune_refs.py --prepr-receipts` (`prune_receipts`) | n/a: deletes only `refs/prepr-receipts/*`, never a branch; a named ref is a branch name | dead-tree, >24 h receipts only | existing `_self_test_receipts` |
| `closeout.py` step 2 (`plan_refs` → `plan`) | `named_refs(refs, prs, c.roster)` | `lossless=True`, `on_main=merge_adds_nothing` | closeout self-test "step 2 keeps ..." arms + null |

Rule 2, any other deleter of remote branches: `git grep -lE 'push.*(--delete|[" ]:refs/heads)|-X DELETE.*git/refs|"DELETE".*git/refs' -- tools .github`. It returns 10 files: the two above, the instrument page, and `body_push.sh`, `bus.sh`, `ci_probe.py`, `cloud_dispatch.py`, `merge_train.py`, `ref_privacy.py` and `app_approve.sh`. Each delete line in those seven was read. Each deletes only a ref the same run created or a single fixed ref: `body_push.sh:269` the kept refused-body ref it wrote, `merge_train.py` its own `train-hold` and the proof branches the run pushed, and the rest are self-test fixtures, or for `ref_privacy.py:1190` a detector's string fixture. None plans over the remote's branch list, so none is a mode of this axis.

## Earlier heads

`e2a25025a041b3cf662b4db176c35ca76f48ab38` merges the authored code head `650c2cc0589b093dead13e29acdbb66fd584149e` and then merges origin/main `99d5cea938` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`650c2cc0589b093dead13e29acdbb66fd584149e` is a merge of origin/main `99d5cea938fce3eb7836ee9f6c272274def7d642` (read 2026-12-17 20:39 UTC) into the previous head `6ad45972eb23be3283ad8476554019adee57aa85`, plus one test commit. Resolution only, no new behaviour:

- `tools/audit/seat/prune_refs.py`, the one conflict (`live_prs`): #4326's REST reader (`_gh_run`, `gh_read.read_pages` paging, refuse-not-truncate past `--prs-limit`, OPEN/MERGED/CLOSED mapping) is kept whole, and it now also maps `base.ref` and `body` to `baseRefName`/`body`, the two fields this branch's `named_refs` reads; the GraphQL `gh pr list` side is dropped. Every other hunk of both sides merged clean. Read back in the merged file: `_gh_run`, `live_prs`, `_self_test_live_prs` (and its call in `self_test`), `--prs-limit` default 10000 from #4326; `names_in`, `named_refs`, `merge_adds_nothing`, `proven_rule`, `family_summary`, `_self_test_lossless` (and its call), `KEEP_NAMED`, `KEEP_UNPROVEN`, `DELETE_CONTENT_ON_MAIN`, `--lossless`, `--dry-run`, `named=named, lossless=args.lossless` in `main` from this branch (`grep -c` of each name: every one at least 1).
- `_self_test_live_prs` asserts the mapped `baseRefName`/`body` and a new arm feeds `live_prs`'s rows into `named_refs` (an open PR's head, REST base and body cite). Null control: with the two mapping lines removed, `--self-test` prints `SELF-TEST FAIL (126 checks)`, failing exactly those two arms; restored, `SELF-TEST PASS (128 checks)`.
- `tools/audit/seat/closeout.py`'s self-test arm `open_prs reads REST in the gh pr list shape` pins the merged row shape (`baseRefName: None`, `body: ""`); before that edit the merged tree printed `closeout self-test: 53 checks, 1 failed` on exactly that arm, after it `53 checks, 0 failed`.

The pre-merge authored code head was `3c1ef702f4762efcf1f2b9b0399e12371e1b09e7` on base `173db73555bcffc771bffa235a073468fe63deec`; the figures below the merge note are from that head and the dry run is not re-taken (the merge changes no classification rule).

## Repair figures (at `722572e78b7cf23549bb83b75455b0708fba985f`, merge base `99d5cea938fce3eb7836ee9f6c272274def7d642`, 2026-12-18 UTC)

- Failing test first: with the closeout arm added and `plan_refs` unchanged, `python3 -I tools/audit/seat/closeout.py --self-test` printed `FAIL  step 2 keeps a ref an open PR's body cites, and its base (named keep)`, `FAIL  step 2 keeps a closed PR's ref whose content is not on main (lossless)`, `closeout self-test: 56 checks, 2 failed`, while its null arm ("uncited and off the base, the same two refs (tips in main) delete") passed. At the tip it prints `closeout self-test: 57 checks, 0 failed`.
- `python3 -I tools/audit/seat/prune_refs.py --self-test`: `SELF-TEST PASS (137 checks)` (128 at `e2a25025`).
- Mutants, each applied as a text replacement to the tip and run under both self-tests. rc is (prune_refs, closeout); clean rc (0, 0); a mutant counts as killed when either rc is non-zero:
  - M16 `named = named_refs(...)` to `named = frozenset()`: KILLED (1, 0)
  - M11 `if args.lossless and not args.roster_file:` to `if False:`: KILLED (1, 0)
  - M9 `out |= names_in(json.dumps(g), names)` deleted: KILLED (1, 0)
  - M10 `if b in names: out.add(b)` deleted: KILLED (1, 0)
  - M15 `f["delete"] += 1` deleted: KILLED (1, 0)
  - F1 closeout `named=frozenset()`: KILLED (0, 1)
  - F2 closeout `lossless=False`: KILLED (0, 1)
  - F3 closeout `on_main=None`: KILLED (0, 1)
  - F4 `plan_topic`'s named refusal to `if False:`: KILLED (1, 0)
  - F5 `main()` passing `named=frozenset()` to `plan_topic`: KILLED (1, 0); survived before the `--topic` CLI arm was added.
- `python3 tests/closure.py select --diff 99d5cea938fc`: `MODE: SCOPED -- 0 script(s) run, 42 scoped out`.
- `python3 -I tools/ci/selftest_scope.py select --base 99d5cea938fc --head HEAD`: `MODE: SCOPED -- 50 step(s) run`. Of those, the two steps whose instrument this repair changes, `ref-pruner` and `round-closeout`, were replayed from their `governance.yml` `run:` blocks through `bash tools/ci/selftest_step.sh`: both rc 0. The other 48 are left to CI.
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 3135 ENTITY CHECKS PASSED`. `python3 tests/doc_claims.py`: `ALL 473 checks PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`.
- `vacuous_probe.py --head HEAD --base 99d5cea938fc`: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

## Merge figures (at `650c2cc0589b093dead13e29acdbb66fd584149e`)

- `python3 tools/audit/seat/prune_refs.py --self-test`: `SELF-TEST PASS (128 checks)`.
- `python3 tools/audit/seat/closeout.py --self-test`: `closeout self-test: 53 checks, 0 failed`.
- `python3 dev/audit/harnesses/r10_seat_selftests_mutants.py closeout-1 closeout-2 prune_refs-1 prune_refs-2 prune_refs-3 prune_refs-4 S17`: prune_refs-1..4 KILLED by the self-test; closeout-1/2 KILLED, but by `REFUSE: --orch-root is required`, the same line at `6ad45972` and at origin/main (the driver's invocation predates `--orch-root`, not this merge); S17 `NOT RUN ... PATTERN FOUND 2 TIMES`, the same at `6ad45972` (KILLED at origin/main: this branch's added text made S17's anchor ambiguous before the merge).
- `python3 dev/audit/harnesses/r11_toolchain_mutants.py`: M0 `null-ok` on prune_refs.py and its siblings, `M-absent-behind` killed, then `ABORT M-paths: pattern occurs 0 times` at this head, at `6ad45972` and at origin/main alike.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 0 script(s) run, 42 scoped out`.
- `python3 -I tools/ci/selftest_scope.py select --base $(git merge-base origin/main HEAD) --head HEAD`: `MODE: SCOPED -- 50 step(s) run`; each selected step replayed from its `governance.yml` `run:` block through `tools/ci/selftest_step.sh` (after `launch`): 50 exit 0, 0 non-zero (`ref-pruner` and `round-closeout` among them). Not run: the unselected steps and the traced `drift` read-set check.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md`: `rc=0`, `PR-BODY: 0 error(s)`, merged structure `STRUCTURE RATCHET PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`; `python3 tests/doc_claims.py`: `ALL 473 checks PASSED`.

## Mutation proof

This repair: `python3 tools/audit/seat/mutant_run.py --probe --diff 99d5cea938fce3eb7836ee9f6c272274def7d642...HEAD --mutant 'tools/audit/seat/closeout.py:267 CONST_SWAP' --cmd 'python3 -I tools/audit/seat/closeout.py --self-test'` (the line passing `lossless=True`; added, so its `--list` offers no `LINE_REVERT`):

    PROOF tools/audit/seat/closeout.py:267 CONST_SWAP: killed by tools/audit/seat/closeout.py, which the diff changed; green on the head and on an inert edit

The other added lines were mutated by hand (M16, M11, M9, M10, M15, F1 to F5 under `## Repair figures`).

The original change:

`python3 tools/audit/seat/mutant_run.py --probe --diff 173db73555bcffc771bffa235a073468fe63deec...HEAD --mutant 'tools/audit/seat/prune_refs.py:168 LINE_REVERT' --cmd 'python3 tools/audit/seat/prune_refs.py --self-test'`:

    PROOF tools/audit/seat/prune_refs.py:168 LINE_REVERT: killed by tools/audit/seat/prune_refs.py, which the diff changed; green on the head and on an inert edit

Line 168 is `_DELETE_RULES`. Reverting it drops `DELETE_CONTENT_ON_MAIN`, so a proved ref is kept. The self-test arm "lossless keeps the unmerged-commit branch and deletes the one on main" goes red on that mutant. `python3 tests/mutation_table.py --pin-killed --base origin/main` prints `PIN KILLED: nothing to pin` (0 new unpinned sites).

## Unpinned sites

none: `--pin-killed` reports 0 new unpinned sites at the repair tip. The diff is under `tools/`, where the self-tests are the killing checks, and the reviewer's five survivors (M9, M10, M11, M15, M16) are killed above.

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

- `code-scanning alert 78 (py/redos)`, `code-scanning alert 80 (py/redos)`, `code-scanning alert 81 (py/redos)` and `code-scanning alert 82 (py/redos)` are open on `refs/heads/main`, raised 2026-12-15 (78) and 2026-12-16 (80-82), at `tools/audit/seat/seat_gen.py:36`, `tests/entities.py:33313`, `tests/entities.py:40633` and `dev/audit/rounds/round4/D11/standards_scorecard.py:114`. This pull request's diff touches none of those files, so they are not its finding; they are main's, owned by the code-scanning triage. Cheaper detector: none owed by this pull request.
- `governance / policy-docs` (run 50160788929, head `e2a25025a041`): the step `Refuse a window of merges past the machinery caps` failed with `FAIL target nonproduction_merges 419 <= 406 + band 5 (296 merge(s) past anchor 95e30c6d40ec, 48 down per 290)` and `machinery_ratchet: refused; pay by landing production work, record an exemption the change earns (ratchet-budgets.md), or ask the owner for a raise`. This PR did not cause it: the check grades the candidate merge on its base (`#4327 as the candidate on 99d5cea938fc`), counts merges across the whole 580-merge window (161 production, 369 machinery, 50 record), and this PR adds one non-production merge to a window already past the target trajectory; the same step printed `ok   nonproduction_merges 419 <= 454 + band 5` against the standing cap. The cheaper detector exists and is the same check: `python3 -I tools/audit/machinery_ratchet.py --check-event` is offline, reads git history only and runs in seconds, so it could run before the push; its standing cost is one local command per push that this seat did not run, and nothing about a single non-production PR changes the window except by landing. The remedy is the ratchet's own (land production work, an exemption, or an owner raise), not a change to this diff.
- `gate` (head `e2a25025a041`): this check only aggregates the red above; it printed `FAIL governance / policy-docs: failure (run 50160788929)` and no other check failed. This PR did not cause it and no other check contributed: the cause is the `governance / policy-docs` machinery_ratchet `nonproduction_merges` window answered above. The cheaper detector is the same as the policy-docs entry: `python3 -I tools/audit/machinery_ratchet.py --check-event`, offline, seconds, one local command per push. The remedy is the ratchet's own, not a change to this diff.
- `tests / nightly-status` is red and is not in the `merge_train.py owed-reds` set, so it blocks nothing (defect-root-cause.md).

## Forward-carry

- The lossless rule cannot reach the "at most 4 branches" end state. After every round-11 PR merges, about 4000 refs will still be `keep-unproven-unmerged`. Most are orphan-commit families (`handoff-body`, `dispatch`, `verdict`, `tokens`, `inbox`, `probe`, `review`), whose tips share no history with main, so `merge_adds_nothing` can never prove them. The deletion seat needs an owner ruling on whether an archive tag at the tip counts as "nothing unmerged is lost", as the 2026-10-14 ruling held for R9. Without that ruling, the seat stops at roughly the kept count above. Re-measure the figure at the deletion seat's own head with the dry-run command above (null control: the same run without `--lossless`). Carry: R11-CLOSEOUT-BRANCH-CLEANUP
- Corrected at the merge head: `prune_refs.py`'s live PR read is now #4326's REST `pulls?state=all` pages and maps `baseRefName` and `body`, so the deletion seat no longer needs a hand-built `--prs-file` (the dry run above used one, built the same way). Carry: dismissed: resolved by the merge of #4326 at this head

## Friction

- fixer.md: cost: `python3 tests/closure.py check` needs `--in-dir`, a traced closure directory only CI's trace produces, so step 5's closure check cannot run in a cloud seat; the scoped gate selects 0 scripts and closures-autofix covers the pull request. Carry: dismissed: CI's traced closure check is the authority
- fixer.md: contradiction: the brief's per-PR task names the hand-off topic `r11-closeout-branch-cleanup-prep`, while this seat's stop channel names `r11-closeout-branch-cleanup-4327-modes` as its only writable return refs; the return went to the second. Carry: dismissed: the relay updates the PR from the topic it dispatched

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


