Fix review: merge 8e4118e363e83214240c326bc2410628c09b3c14

bus-nonce: 631c95efb57a8cd612a54e58a0af71da
pending-ci: gate

Round 1, a full review at the head, from a detached worktree.

## Findings

- Non-blocking: `tools/audit/seat/review_packet.py:369` (`unread_state`) joins the raw stdout of `git rev-parse --git-common-dir`, newline included, so every `render` writes `hpo-unread.json` into a stray directory named `.git` plus a newline at the repository root. The tally is not in the real git directory and `git status` shows an untracked path. Not in this diff. Carry: R12-GOV-ci-hazards
- Non-blocking: `debugger._dumps` now passes `allow_nan=False`, and `_finite` maps values only, so a mapping whose KEY is a non-finite float raises ValueError where it used to serialise. Carry: dismissed: no such key was seen; the finder's 24 diagnostics cells crash 0 times at the head
- Non-blocking: `score.py --diff origin/main` at this head now prints dS -1.1871 (duplication_copies 8 -> 9), not the body's +0.1699, because main has since lowered that count. Against the merge base, and for the head merged with current main, it prints +0.1699 with duplication_copies unmoved. Carry: dismissed: the base moved and the change did not; the body's figure holds at its own merge base

## Evidence

Mutation proof (fix-review step 1), in copies of the head, with unedited suites green: `features_surface.py` 855 checks, `debug_collect.py` 201, `doc_claims.py` 478, `card.mjs`, `typing_ruler.py`.
- 17 targeted mutants, 17 killed: `ev/mutants.txt`, with `card_layout` from `ev/mutants_card.txt`. The `card_layout` line in `ev/mutants.txt` is void: my plan-data override stopped that suite before it tested anything. Its rerun fails "a tank toggle names no layout, so the stored one is kept".
- `features_actuation.py` had no unedited run here; its one mutant fails by the name of the #4467 button check.
- The 17 sites of the red `tests / mutation` lane are exactly the 17 under the body's `## Unpinned sites`. I ran each one: 17 killed, `ev/mutants_unpinned.txt`.

Finder's harnesses, at merge base c2f41ca8 and at the head; the sha1 of each matches the body:

| issue | metric | merge base | head |
|---|---|---|---|
| #4467 | log_and_raise | 2 | 0 |
| #4468 | warn_logs_per_not_ready_retry | 1.00 | 0.00 |
| #4468 | warn_logs_before_auth_failed | 2 | 0 |
| #4468 | unbridged price, loss and recovery lines | 2, 2 | 1, 1 |
| #4468 | Tibber HTTP, loss and recovery lines | 2, 2 | 1, 1 |
| #4468 | bridged price, loss and recovery lines (control) | 1, 1 | 1, 1 |
| #4453 | mismatches (`--perturb` at the base: 0) | 3 | 0 |
| #4466 | nonfinite_cells of 24 | 6 | 0 |
| #4470 | no_action_keys_raised | 1 | 0 |
| #4476 | entry_any (unconfirmed_entry_params 110 at both) | 16 | 0 |
| #4694 | literal_clone_copies (duplication 9, shape 29 at both) | 107 | 95 |

Class: the body names no rule under that word; its harness metrics enumerate the populations (40 action handlers, 24 diagnostics cells, every entry parameter). My own AST sweep over the package for a WARNING-or-higher log followed by a raise in the same block returns no exception site; its two hits, in `legionella.py`, call `raise_*_issue`, which files a repair. The sweep does not follow a raise made by a caller.

Other configurations of `apply_topology` (`ev/probe.txt`): positions only, an empty call, hot water on with and without a volume, both tanks off, a stored layout that is not currently valid, and an exchanger answer with hot water off. Each stores or refuses as documented.

Cost of `_finite` (reviewer's probe): 100,000 floats serialise in 0.075 s against 0.015 s without it, on this machine.

Budgets, claims and versions: `structure.py` passes and every moved budget moves down. `VERSION`, the manifest, the release notes, the goldens and claim files, and the closures are untouched. `env_drift.py --all` was not run here; I rest on no claim or golden file being in the diff and on CI's own drift run, which is still pending. No new card view or SVG is in the diff, so no screenshots are owed.

Merge: `git merge-tree --write-tree origin/main <head>` exits 0. The head adds only `dev/programme/delivery/4860.md` to 347318b4.

Self-audit: `carry_audit.py --roster-ref origin/handoff/audit-r12-roster check` exits 0 with 3 items routed. Without that ref the tool reads main's roster and round 11's, and refuses `R12-GOV-ci-hazards` as unknown.

CI: 25 `merge_train.py classify` runs from 05:01 to 05:30 UTC all read WAIT, pending `gate`, red none (`ev/classify.txt`). The test, typing and pins lanes were still queued at 05:31, so nothing here rests on their result.
