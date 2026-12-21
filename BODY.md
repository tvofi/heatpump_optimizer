Policy pull request (owner approval required before merge per `CLAUDE.md`) implementing the secondary countermeasure `(a)` from `dev/audit/rca/r11-process-flow-shipped-defect.md`:

- `dev/governance/roles/design-review.md` step 4: require rendered previews (light/dark, desktop/mobile) for every supported setup combination before `Design review: approve` when a design adds or reshapes a card view or SVG diagram. Tightened wording elsewhere keeps the file under its line and token caps (`49` lines, `741` tokens).
- `dev/governance/roles/fix-review.md` step 17: require inspecting rendered Chromium screenshots/contact sheets (light/dark, desktop/mobile) of every supported setup combination vs the mockup/design, attached in `evidence/`, before `Fix review: merge` when a PR adds or reshapes a card view or SVG diagram (`126` lines, `2651` tokens).

## Head

`e28b419a26c03b56be5760ebfb3b7d077ec8671c`

## Mutation proof

n/a: role-contract prose change; `node tools/policy/check-wave-script.mjs` (302 passed, 0 failed) and `node tools/policy/policy_lint.mjs --budgets` verify grammar negative controls and caps.

## Null control

n/a: no production code or test script changed; existing non-UI/SVG designs and PRs are unaffected.

## Figures

none

## Red checks

- `wave-script` (`node tools/policy/check-wave-script.mjs`): failed on `a39da34c30` because wrapping `root-cause-detectable` in backticks in `dev/governance/roles/fix-review.md` step 11 caused `contractTeaches` to still match it after stripping `` `blocked <sha> root-cause-detectable: ...` ``. Cause: ran budgets check without `node tools/policy/check-wave-script.mjs` before handoff (~2 s local detector). Countermeasure: removed the backticks around prose `root-cause-detectable` and re-ran `node tools/policy/check-wave-script.mjs` (302 passed, 0 failed).

## Forward-carry

none

## Friction

none

## Approval

Pending owner approving review on GitHub before merge (`CLAUDE.md`, policy change touching `dev/governance/roles/design-review.md` and `dev/governance/roles/fix-review.md`; requested by owner on 2026-12-21).

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
