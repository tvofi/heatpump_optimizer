<!-- `pr-contract` requires every heading below; each but the licence is content
or an explicit `n/a: <reason>`. Run `tools/pr/prepr.sh <this body>` first. -->

Policy change; merges only on the owner's approving review.

**A. `dev/governance/rules/finding-propagation.md`, "Where it goes".** The fallback "else the producer" is replaced by RCA-CARRIES-STRANDED-ON-DONE-GROUPS section 9's wording: a group whose pull request is open or merged is no carry destination, because its fixer is frozen at handoff; the carry goes to the seam's live owner that has not handed off, else a new group (`roster_edit.py append-group`), else the stage's carry file; a `carries-open` group's pending carries are routed the same way, never built by a further part of that group. Process state **(c)**: the rule was followed and sent carries to the one group guaranteed frozen (RCA section 2a, 5). The line "A carry routes to another stage or seam's owner, never the fixer's own" is deleted: the new sentence subsumes it. `roster_sync.py` and `roster_edit.py` repeat the old fallback in refusal text and are not changed here (tooling freeze); proposal P-R11-CARRIES-STRANDED carries them.

**B. `dev/governance/roles/designer.md` step 5, `dev/governance/roles/design-review.md` step 3.** Owner ruling (tvofi 2026-12-04): "Verify that this design should account for al possible combination of setups, as always" and "Remember that all features should always consider all setups under the generalization rule". A feature's sibling sites are the D12 setups it touches (`enumerate.py d12-cells`): the note states behaviour per matrix row and the null control, unconfigured keys behaving exactly as before; a feature note missing the matrix or a D12 row it touches is `revise` (`class-open`). `dev/governance/roles/fixer.md` step 17 gains one bullet: a feature with no design note (below L, or design-exempt) covers `designer.md` step 5's setup matrix in its body, a design trace `fix-review.md` step 9 blocks on (owner's choice, tvofi 2026-12-04). The bullet sits immediately before the architect-note bullet, which with its continuation (the step-14 exception and the convex-solve sentence) is byte-identical to main; at 71c1cc42 it split that bullet from its continuation (fix review, comment 7413826979). A designed feature needs no fixer line: `fix-review.md` step 9 already blocks a design requirement the fix neither tests nor has waived (`design-trace-missing`).

Every per-file cap holds without a raise. Paid in the same files: `fixer.md`'s hand-off sentence on naming the carry destination in the body (stated in `finding-propagation.md`'s Enforcement), `design-review.md`'s orchestrator read-back sentence (stated in `orchestrator.md`'s design bullet), `designer.md`'s intro sentence (moved into step 8's citation), the "Notes for the fixer" pointer (stated in `design-review.md`), and in `finding-propagation.md` sentences restating their own bold lead.

## Approval

Awaiting the owner's approving review at the head (decision 0009 step 6): the diff changes `dev/governance/rules/finding-propagation.md` and its generated copies, `dev/governance/roles/designer.md`, `dev/governance/roles/design-review.md` and `dev/governance/roles/fixer.md`. Opening was approved by the owner on 2026-12-04; merging is not.

## Head

64c5476ecfc65a0dc8ef4ef487f139a4bf6a5439

## Mutation proof

n/a: prose-only policy change; no code path or check changes.

## Null control

n/a: no instrument or test changes; `node tools/policy/policy_lint.mjs` and `--budgets` pass on the unmodified tree and on this head.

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
