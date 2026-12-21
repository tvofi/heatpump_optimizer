Policy pull request (owner approval required before merge per `CLAUDE.md`) implementing the secondary countermeasure `(a)` from `dev/audit/rca/r11-process-flow-shipped-defect.md`:

- `dev/governance/roles/design-review.md` step 4: require rendered previews (light/dark, desktop/mobile) for every supported setup combination before `Design review: approve` when a design adds or reshapes a card view or SVG diagram. Restored the fixer dispatch gate in "Decisions are routed, not revised." (`One still open at approve is named on the verdict, and no fixer is dispatched before its ruling is quoted there.`). File size: `50` lines (cap `53`), `755` ~tokens (cap `778`).
- `dev/governance/roles/fix-review.md` step 17: require inspecting rendered Chromium screenshots/contact sheets (light/dark, desktop/mobile, every supported setup combination) vs the mockup/design, captured at head by the reviewer (or head CI artifacts) and attached in `evidence/` (`ev/` for cloud/fork commits), blocking as `blocked <sha> harness: visual-check <artifact or mismatch>` when missing or mismatched. Restored all four step 6 constraints (seam definition and stopping bound, axis-block quantifier precondition and stated residue category carve-out, `class-rule-missing` issue source, and empty-output anti-false-pass guard), and updated the standing absorb bullet from `steps 1 to 16` to `steps 1 to 17`. File size: `134` lines (cap `140`), `2769` ~tokens (cap `2775`).

## Head

`4681df893e983a2cc17e80230ddbb544a946c029`

## Mutation proof

n/a: role-contract prose change; `node tools/policy/check-wave-script.mjs` (`304 passed, 0 failed`), `node tools/policy/policy_lint.mjs --budgets`, `node tools/policy/rules_sync.mjs --check`, and `node tools/policy/policy_lint.mjs` (`0 error(s) across 58 policy file(s)`) verify verdict-grammar negative controls, sync, and caps.

## Null control

n/a: no production code or test script changed; existing non-UI/SVG designs and PRs are unaffected.

## Figures

none

## Red checks

- `governance / wave-script` (`node tools/policy/check-wave-script.mjs`): failed on earlier commit `a39da34c30` because wrapping `root-cause-detectable` in backticks in `dev/governance/roles/fix-review.md` step 11 caused `contractTeaches` to still match it after stripping `` `blocked <sha> root-cause-detectable: ...` ``. Cause: ran budgets check without `node tools/policy/check-wave-script.mjs` before handoff (~2 s local detector). Countermeasure: removed the backticks around prose `root-cause-detectable` in `e28b419a26` and re-ran `node tools/policy/check-wave-script.mjs` at head (`304 passed, 0 failed`).
- `tests / nightly-status` (non-required check, unrelated to this policy-only diff): job `157015067930` reported dispatched run `50715060230` (head `924c213`) failed on three jobs: `mutation-ledger-plan`, `mutation-nightly`, and `nightly-ha (floor)`.

## Forward-carry

none

## Friction

none

## Approval

Pending owner approving review on GitHub before merge (`CLAUDE.md`, policy change touching `dev/governance/roles/design-review.md` and `dev/governance/roles/fix-review.md`; requested by owner on 2026-12-21).

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
