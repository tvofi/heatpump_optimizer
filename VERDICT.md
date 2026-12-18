Fix review: blocked e2a25025a041b3cf662b4db176c35ca76f48ab38 class-open: axis every mode unenumerated (e.g. tools/audit/seat/closeout.py:257 plan_refs)

bus-nonce: f2d8e703d0cd2ca9a8dba2656a7db7d3

Round: first (full review, no earlier verdict).

## Block

The body states the named keep holds "In every mode" (and the instrument page: "In every mode a ref an open pull request names ... is kept"). The set of modes that plan and delete refs through `prune_refs.plan` has a second caller the body neither changes nor dispositions: `tools/audit/seat/closeout.py:257-262` (`plan_refs`, the round closeout's ref step, written to the remote by `step_refs` under `closeout.py --apply`). It calls `prune_refs.plan(...)` with no `named=`, no `lossless=` and no `on_main=`, so on the closeout path an open PR's base or body-cited ref and an unmerged residue ref are still `archive-delete`. This PR edits `closeout.py` (it pins `open_prs` now returning `baseRefName`/`body`) yet `plan_refs` discards those fields. Measured (`ev/closeout_seam_demo.txt`, pure call at this head): `dispatch/a` cited in an open PR body is `delete-merged-into-main archive-delete` under closeout's argument shape and `keep-named-by-open-pr-or-group keep` under `prune_refs.py main`'s; `handoff/u` (closed PR, content not on main) is `residue-closed-pr archive-delete` vs `keep-unproven-unmerged keep`. For a group named R11-CLOSEOUT-BRANCH-CLEANUP whose brief allows a deletion only once nothing unmerged is lost, the closeout instrument remains the unguarded route. Remedy owed: route `closeout.plan_refs` through `named_refs` (and `--lossless`, or a recorded reason it must not), with a self-test arm that fails when it is removed; or disposition that seam in the body with its rule.

## Findings

- Surviving mutant M16 (`tools/audit/seat/prune_refs.py:1666` `named = named_refs(refs, prs_list, roster)` -> `named = frozenset()`): `--self-test` stays PASS, so the CLI wiring of the named keep the body claims for every mode is unpinned; a regression there silently deletes refs open PRs cite. Owed: a self-test arm driving `main()` (refs-file/prs-file) that keeps a body-cited ref. Carry: R11-CLOSEOUT-BRANCH-CLEANUP
- Surviving mutant M11 (`prune_refs.py:1658` `if args.lossless and not args.roster_file:` -> `if False:`): the body's "`--lossless` refuses to run without `--roster-file`" has no killing check. Carry: R11-CLOSEOUT-BRANCH-CLEANUP
- Surviving mutant M9 (`prune_refs.py:338`, `out |= names_in(json.dumps(g), names)` deleted): the "token anywhere in its record" half of the live-group keep is unpinned, because the only fixture group's cited ref is also its `branch_of` (M10, deleting the `branch_of` add, survives for the same reason; the two arms are not separated). Owed: a live group whose brief cites a ref other than its own branch. Carry: R11-CLOSEOUT-BRANCH-CLEANUP
- Surviving mutant M15 (`prune_refs.py:380` family delete count): the per-family summary line the body adds is unchecked; output-only. Carry: R11-CLOSEOUT-BRANCH-CLEANUP

## Evidence

- Head reviewed: `e2a25025a041b3cf662b4db176c35ca76f48ab38` (`ev/HEAD.txt`), equal to the PR's live head read over REST; base `99d5cea938fce3eb7836ee9f6c272274def7d642`. Detached worktree at the head.
- Diff touches only `tools/audit/seat/` and `dev/programme/delivery/4327.md`; `VERSION`, the manifest and `RELEASE_NOTES.md` untouched (three-dot diff over them: 0 lines). No `custom_components/` or `www/` change, so no D12 matrix is reached and no kernel run is owed.
- `git merge-tree --write-tree origin/main HEAD`: exit 0, tree `5060daba51884f1fc4fa56d091f4252b70686da2` (merges clean).
- `prune_refs.py --self-test`: `SELF-TEST PASS (128 checks)`; `closeout.py --self-test`: `closeout self-test: 53 checks, 0 failed` (both re-derived, `ev/selftests_mergetree.txt`). The body's `## Figures` 122 is the pre-merge head's, labelled so.
- Named mutant (body: line 168 `_DELETE_RULES` revert) is killed; my 18 targeted mutants (`ev/mutants.txt`): 13 KILLED, 5 SURVIVED (M9, M10, M11, M15, M16 listed above; M10 redundant with M9 as stated).
- `vacuous_probe.py` (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s)`.
- Finder's harness: none named (tooling change); not re-derived: the dry-run figures (4450 refs, 213 deletions) need the live ref set and a fetched object store at 07:22 UTC; not re-taken.
- CI: `merge_train.py classify ... --pr 4327` exits 1, `RED ... none red: gate` (`ev/classify.txt`); `gate` aggregates `governance / policy-docs` (machinery_ratchet window `nonproduction_merges`), both in the owed-reds set and both answered in the body's `## Red checks`. Locally `machinery_ratchet.py --check-event` without the PR event context prints `ok nonproduction_merges 422 <= 454 + band 5` (`ev/machinery_ratchet.txt`), so the red is the event-window target, not this diff's code. Cloud CI ref `ciproxy/4327-e2a25025` RESULT.md: `VERDICT: PASS`. This verdict blocks on code, not on the red.
- carry_audit at the head (packet): 2 items, 2 routed.
