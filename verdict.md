Fix review: merge 4ee4a2742331a54a1eee583a95e9be4dca898d77

bus-nonce: a00e6fbb99be8c0d85a3940acb86a8c3

## Evidence

Round one; full review (no prior reviewed head). Prose-only policy PR over `dev/governance/roles/fixer.md`, `dev/governance/roles/fix-review.md` and the delivery row `dev/programme/delivery/4109.md`; no `custom_components/` or `www/` line, so the D12 matrix and the kernel run do not apply to this diff.

- RESULT head: live PR head is 4ee4a2742331a54a1eee583a95e9be4dca898d77, the head measured (ev/HEAD.txt).
- RESULT roles-current: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the contract read is current.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` exits 0 at origin/main 7eec6bb935f0f5dc56f15f63b86de564611cc82d (ev/merge-tree.txt).
- RESULT CI: `merge_train.py classify ... --pr 4109` prints `GREEN 4ee4a2742331a54a1eee583a95e9be4dca898d77 pending: none red: none`, rc 0, twice (ev/classify1.txt, ev/classify2.txt). No red, so no `## Red checks` answer is owed.
- RESULT budgets: `node tools/policy/policy_lint.mjs --budgets` re-run in worktrees at the merge base a181b4980a and at the head, rc 0 at both; every figure in the body's Null control re-derives exactly: fixer.md 312->312 lines of 315, 5214->5211 tokens of 5216; fix-review.md 131->132 lines of 140, 2774->2775 tokens of 2775; corpus ~72320->~72318 (ev/budgets-a181b498.txt, ev/budgets-4ee4a274.txt). No budget file moves.
- RESULT mutation (step 1): no production or check line in the diff; the one mechanised consumer of the new step-6 block grammar is `tools/audit/seat/bus.sh`:736's second-block regex, which matches a `class-open: axis d12 unenumerated (e.g. buffer=absent)` verdict line (ev/bus-regex-check.txt prints 1), confirming the body's "no tooling change" claim.
- RESULT cut prose (step 14, metric earned): each cut the body names as paid is either stated elsewhere or a citation kept: the `DIRTY` explanation is in `dev/governance/rules/claim-files.md` lines 22-25; #714 kept at fixer.md:187; `|| true; exit 0` / #2709 kept at fixer.md:22-23. A grep over tests/, tools/, .claude/, .cursor/, .github/ and dev/governance/ finds no pin of any removed phrase.
- RESULT D12 axis reach of the new text: `python3 tools/audit/enumerate.py d12-cells --repo .` at the head prints 207 cells, including the owner order's axes the designer.md step-5 parenthetical does not list (two_zone_mode, emitter, climate=summer_cool, pump_duty_mode=control, surfaces), so the matrix the new fixer bullet cites through `designer.md` step 5 reaches every axis the owner order names (ev/d12-cells-head.txt).
- RESULT version: VERSION, manifest and RELEASE_NOTES.md are untouched in the three-dot diff.
- RESULT claims (step 4): no golden or claim file in the diff.
- Approval: policy change; merges only on the owner's approving review at the head (body's `## Approval`), which this verdict does not replace.
