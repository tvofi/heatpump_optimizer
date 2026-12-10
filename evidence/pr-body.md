P797's policy half (`dev/programme/triage/r11-fold-in.md#P797`, accepted under mandate 6893738184, scope all): this changes what a seat must do. A fixer's body answers each line the scoped prepr prints from the D12 matrix check or a changed instrument's bare self-test (`fixer.md` step 5); a fix reviewer confirms those lines are answered (`fix-review.md` step 11). The two steps are R11-INSTR-PREHANDOFF-CHECKS's and are not on main: neither sentence names a line, so each binds once prepr prints one and reads nothing before. An unanswered line is classed by `fix-review.md`'s existing C5 rule (paperwork a `Note:`, one on `custom_components/` a block); this pull request adds no verdict class. Owner approval: the orchestrator's under the mandate, at the verdicted head.

Every cap is kept; no budget file is touched. The sentences are paid inside each file's token cap by deleting prose another always-loaded file or a tool already carries:
- `fixer.md` step 4 `claims-for:` stays at the live `VERSION`: `CLAUDE.md` rule 3, refused by `env_drift.py`.
- `fixer.md` step 5 "Key on the mode line, never the count": `CLAUDE.md` rule 1, verbatim in bold.
- `fixer.md` budget section "A raise is the owner's, confirmed before the push": `CLAUDE.md` rule 2.
- `fix-review.md` "It posts as `hpo-approver` (0013), never the author App or the owner's review": a description of what `bus.sh post` does, stated in `CLAUDE.md`'s Identity section.
- `fix-review.md` "You check that the numbers are real, not that the code looks right": a summary of steps 1-3 and 8, and contradicted by step 15, which judges the code.

Alternatives not taken: a raise of either file's cap (refused by the brief, and payable); a new verdict class for an unanswered line (C5 already classes it, and a class names a line that does not exist yet).

## Approval

Pending: the owner's approving review at the verdicted head, given under mandate 6893738184 (scope all) by the orchestrator; this changes what a fixer and a fix reviewer must do.

## Head

`565086d6329810d92f5a98017cc145d00aa6947b` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4217.md`. The authored code head is `d70154791961669d1ee01cb5a519ea965f0bdd5f`.

d70154791961669d1ee01cb5a519ea965f0bdd5f, merge base 44bcd608243a2333aecde2f6be61460c67f2bc58 (origin/main's tip at measurement).

## Mutation proof

n/a: a prose-only diff under `dev/governance/roles/`; no executable line to revert. The control that the text lands where a seat reads it: `python3 -I tools/policy/role_pack.py render fixer --out <f>` carries the new step-5 sentence at the head and not at the merge base.

## Null control

At the merge base, `node tools/policy/policy_lint.mjs --budgets` reads `fixer.md` 312 lines / 5211 tokens against caps 315 / 5216 and `fix-review.md` 132 / 2775 against 140 / 2775: either sentence added without a payment exceeds its token cap, which is what the deletions above pay.

## Figures

- `node tools/policy/policy_lint.mjs --budgets`, row `dev/governance/roles/fixer.md`, merge base: 312 lines (cap 315), 5211 tokens (cap 5216); head: 312 lines, 5192 tokens.
- `node tools/policy/policy_lint.mjs --budgets`, row `dev/governance/roles/fix-review.md`, merge base: 132 lines (cap 140), 2775 tokens (cap 2775); head: 134 lines, 2775 tokens.
- `node tools/policy/policy_lint.mjs --budgets`, corpus: merge base 72318 tokens, head 72299 (cap 72206 + band 500); roles fixer 6269, record 7237, policy 9996 at both ends.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
