Fix review: blocked 71c1cc423f37422ba397533f7eb27a0d39de9324 policy-text-broken: fixer.md step 17's new bullet splits the architect-note sentence from its step-14 exception

bus-nonce: b214337ca38530db9c0bd285edef4263

Round 1 (first review, full scope).

## Block

- `dev/governance/roles/fixer.md` step 17: the new bullet ("a feature with no design note covers `designer.md` step 5's setup matrix ...") is inserted between line 240 ("- a group's architect note (`orchestrator.md` section 5) followed; a departure is raised, not made;") and that bullet's own continuation line ("one step 14 forces is made, then raised. A test or acceptance ordering two solves' scores ... measure the order before building."). At main the continuation attaches to the architect-note bullet: a departure is raised and not made, but one that step 14 forces is made and then raised. At the head it attaches to the new bullet, so it reads "... a design trace `fix-review.md` step 9 blocks on (tvofi 2026-12-04); one step 14 forces is made, then raised", where "one" no longer refers to a departure. The architect-note bullet loses its step-14 exception, and the solve-ordering sentence moves under the feature-matrix bullet. The body does not describe this change, and it changes what a fixer must do. Fix: put the new bullet after the continuation (after "... measure the order before building."), or before the architect-note bullet. Evidence: ev/fixer-main-240-243.txt, ev/fixer-head-240-245.txt, ev/fixer-diff.txt. I am blocking on this rather than writing a Note because in a policy-only PR the policy text is what is being delivered. This is not paperwork about the PR.

## Findings

- Follow-up: the body says `roster_sync.py` and `roster_edit.py` still repeat the old "else the producer" fallback in their refusal text and are left unchanged because of the tooling freeze, and it carries them to proposal P-R11-CARRIES-STRANDED. Once this merges, that refusal text contradicts the rule until the proposal lands. Carry: dismissed: the body routes it to proposal P-R11-CARRIES-STRANDED, which this PR does not settle and which owns it

## Evidence

- RESULT: head reviewed 71c1cc423f37422ba397533f7eb27a0d39de9324 (ev/HEAD.txt). The PR API head matches. The body's `## Head` line names this SHA.
- RESULT: `git merge-tree --write-tree origin/main <head>` rc=0, no conflict (ev/merge-tree.txt).
- RESULT: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- RESULT: classify `GREEN 71c1cc423f37422ba397533f7eb27a0d39de9324 pending: none red: none` rc=0 (ev/classify-1.txt). `tests / nightly-status` is red, but it is not in the `merge_train.py owed-reds` set (ev/owed-reds.txt), so it is not owed an answer.
- RESULT: `policy_lint.mjs` 0 errors across 58 policy files. `policy_lint.mjs --budgets` rc=0; role policy ~9996 tokens at the head against ~9989 at the base, cap 9958 + band 500. Every per-file cap holds (ev/budgets.txt, ev/lints.txt). `rules_sync.mjs --check` RULES-SYNC ok.
- RESULT: VERSION, the manifest, RELEASE_NOTES.md and tests/golden are untouched in the three-dot diff (ev/version-untouched.txt is empty).
- RESULT: the symbols the new text cites resolve at the head: `tools/audit/enumerate.py` and its `d12-cells` subcommand, `roster_edit append-group`, and the `carries-open` stage.
- Mutation proof, finder's harness and null control are n/a: the diff is prose-only policy and changes no code path, test or instrument. The packet names no finder's harness. carry_audit at the head: 0 items. figure_lint: 0 figures.
- Note: approval: this changes policy and merges only on the owner's approving review at the head (decision 0009 step 6). This verdict is not that approval. Carry: dismissed: evidence, not a finding
