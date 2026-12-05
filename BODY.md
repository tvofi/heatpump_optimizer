<!-- `pr-contract` requires every heading below; each but the licence is content
or an explicit `n/a: <reason>`. Run `tools/pr/prepr.sh <this body>` first. -->

Policy change; merges only on the owner's approving review.

Owner order (tvofi 2026-12-05): every ongoing group makes sure its feature is generalised (D12); standing ruling (tvofi 2026-12-04): "all features should always consider all setups under the generalization rule". #4090 put the D12 setup matrix into `dev/governance/roles/designer.md` step 5 and `dev/governance/roles/design-review.md` step 3, and one `dev/governance/roles/fixer.md` step 17 bullet binding only "a feature with no design note" to `designer.md` step 5's matrix, with `dev/governance/roles/fix-review.md` step 9 named as the blocker. Step 9 blocks only a judge design's requirement, so for an S or M group with no design the bullet named no path scope, no `D12.md`, no tested rows and no byte-identical null control, and the reviewer had no check that names the matrix.

**A. `dev/governance/roles/fixer.md` step 17.** The bullet now binds every diff to `custom_components/` or `www/`: it carries `D12.md`'s combination matrix over the axes it reaches (`designer.md` step 5's; where an approved design has one, that matrix), each row's behaviour tested, and the null control: goldens of installs not setting its keys byte-identical. The matrix rule itself is cited, not restated.

**B. `dev/governance/roles/fix-review.md` step 6.** The reviewer attacks the fix over that matrix, against `D12.md`, with the finder's harness (step 6 is the configurations that harness accepts). A reached axis's row absent or untested is `blocked <sha> class-open: axis d12 unenumerated (e.g. <row>)`: a code/tests block under C5, not a `Note:`, in the existing grammar `bus.sh` already compares, so a second block on the axis is the narrow-or-split signal with no tooling change.

Root-cause state (`defect-root-cause.md`): **(a) the process did not exist** for S/M groups: no contract line made a fixer below L test D12 rows, and none gave its reviewer a block for a missing one. Countermeasure: this change.

Every per-file cap holds without a raise. Paid in the same files by cutting spent prose: `fixer.md` step 2's "a vacuous mutation reads like a passing check" (motivation), step 14's #714 narrative (rule and issue citation kept); `fix-review.md` step 13's `DIRTY` explanation, which `claim-files.md` states, plus shorter phrasings of the preamble's frozen-copy sentence and step 13's `MERGE-CLAIM` sentence. No meaning removed.

## Approval

Awaiting the owner's approving review at the head (decision 0009 step 6): the diff changes `dev/governance/roles/fixer.md` and `dev/governance/roles/fix-review.md`. Merging is not approved.

## Head

2823e7b802de0f63f7d3f83a0fff3d5413cd0c67

## Mutation proof

n/a: prose-only policy change; no code path or check changes.

## Null control

n/a: no instrument or test changes; `node tools/policy/policy_lint.mjs --budgets` reads every per-file and aggregate cap within its limit at the merge base and at this head (fixer.md 5214 -> 5211 tokens of 5216, 312 -> 312 lines of 315; fix-review.md 2774 -> 2775 of 2775, 131 -> 132 lines of 140; corpus 72320 -> 72318).

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
