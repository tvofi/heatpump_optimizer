Fix review: blocked e28b419a26c03b56be5760ebfb3b7d077ec8671c product-tradeoff-regression: unintended rule weakening in design-review.md line 45 and fix-review.md step 6

Round: 1 (independent cloud fix-review at `e28b419a26c03b56be5760ebfb3b7d077ec8671c`, merge base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, `origin/main` `6a1fe3af14d0c81c58bdd56efb20f7ace009b00e`).

## Blocking findings (unintended rule weakening)

1. `dev/governance/roles/design-review.md:45` ("Decisions are routed, not revised."):
   - Base (`8178ae9f36`): `One still open at approve is named on the verdict, and no fixer is dispatched before its ruling is quoted there.`
   - Head (`e28b419a26`): `if still open at approve, name it there before dispatch.`
   - Effect: removes the sole copy in the repository (`rg -n "no fixer is dispatched|ruling is quoted" dev/governance/ tools/ .claude/` returns zero matches) of the rule prohibiting fixer dispatch until the orchestrator/owner ruling is quoted on the verdict, weakening a dispatch gate into a naming note.
   - Budget headroom: `design-review.md` is `49/53` lines and `741/778` tokens (`37` tokens free per `policy_lint.mjs --budgets`). Restoring `and no fixer is dispatched before its ruling is quoted there.` adds ~`12` tokens (`45` chars) and fits without raising any cap.

2. `dev/governance/roles/fix-review.md:24-31` (step 6):
   - Dropped `nor stated residue category holds` and quantifier scope (`of a set the claim quantifies over that no named rule reads nor stated residue category holds`) when rewriting to `An unenumerated set member blocks as class-open: axis <set> unenumerated (e.g. <seam>)`, changing the normative trigger condition for `class-open: axis <set> unenumerated`.
   - Dropped `a site or a predicate's unguarded domain: every one found, no hunt past it owed`, removing both the definition of a seam and the stopping bound.
   - Dropped `say so, never read the absence as compliance` from `A rule returning nothing means a one-seam class: say so, never read the absence as compliance.` (rewritten to `; empty output means one seam.`).
   - Dropped `whose issue states` from `A body whose issue states more than one seam and names no rule is blocked <sha> harness: class-rule-missing.` (rewritten to `Multiple seams with no named rule`).
   - Budget headroom: `fix-review.md` is `126/140` lines and `2651/2775` tokens (`124` tokens free). Restoring those clauses adds ~`55` tokens (`220` chars) and fits without raising any cap.

## Verified passing

- Scope: edits only `dev/governance/roles/design-review.md` and `dev/governance/roles/fix-review.md`. `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are untouched. `git diff 8178ae9f36...origin/main -- dev/governance/roles/` is empty.
- Merge check: `git merge-tree --write-tree origin/main HEAD` exited `0` (`3107e3761e7dcb65cbf4e7f16d485b085f14310b`).
- Synced rules: `node tools/policy/rules_sync.mjs --check` returned `RULES-SYNC ok: every generated rule is the generated form of its source`. `.cursor/rules/*.mdc` and `.claude/rules/` contain no generated copies of role contracts.
- Negative control (`tools/policy/check-wave-script.mjs:674-678`):
  - `8178ae9f36`: `hasFull=true hasStripped=false negControlPass=true extraMatches=[]`
  - `a39da34c30`: `hasFull=true hasStripped=true negControlPass=false extraMatches=["\`root-cause-detectable\`"]` (matches CI run `50851739177`, `301 passed, 1 failed`)
  - `e28b419a26`: `hasFull=true hasStripped=false negControlPass=true extraMatches=[]` (`302 passed, 0 failed` locally and in CI job `157015067887`)
- Caps and self-tests (all exit `0`): `node tools/policy/policy_lint.mjs --budgets` (`design-review.md` `49/53` lines, `741/778` tokens; `fix-review.md` `126/140` lines, `2651/2775` tokens; all 5 aggregate caps pass within band); `carry_audit.py --self-test` (`462 checks, 0 failed`); `review_packet.py --self-test` (`147 checks, 0 failed`); `review_strength.py --self-test` (`146 checks, 0 failed`); `role_pack.py --self-test` (`35 passed, 0 failed`).
- Required CI checks (ruleset `23698884` `main-protect-checks` requires `gate`): `gate` is `success` on both run `50870024339` (job `157044679859`) and run `50870025517` (job `157047783014`); `governance / policy-docs`, `governance / wave-script`, `governance / env-matrix`, `governance / instrument-self-tests`, `pr-contract / pr-contract`, `arch-score / arch-score`, `budget-raise-gate / budget-raise-gate`, and all `tests / *` except non-required `tests / nightly-status` are `success` or `skipped`.
- New UI/SVG screenshot clauses (`design-review.md` step 4, `fix-review.md` step 17) align with countermeasure 2 of `origin/main:dev/audit/rca/r11-process-flow-shipped-defect.md` (`#4797`).
- Owner approval remains required before merge per `CLAUDE.md` (policy paths).

## Non-blocking notes

Note: paperwork: `## Red checks` lists `tests / nightly-status` as `(nightly mutation survivor #4795)`, whereas job `157015067930` reports dispatched run `50715060230` (head `924c213`) failed on three jobs: `mutation-ledger-plan`, `mutation-nightly`, and `nightly-ha (floor)` (non-required check).
Note: contract-clarity: `dev/governance/roles/fix-review.md:125` (standing absorb bullet) still reads `steps 1 to 16` while line `124` (outside reviewer bullet) was updated to `steps 1 to 17`.
Note: contract-clarity: `dev/governance/roles/fix-review.md:117` (step 17) says `attached in evidence/`, while lines `7` and `124` name `ev/` for `cloud_relay.sh`/fork verdict commits; step 17 also names no `VERDICT_CLASSES` class word for a block (an untaught word routes to `other` in `parseVerdict`).
Note: contract-clarity: `dev/governance/roles/design-review.md:39` dropped `of two or more words` and `colon required` from `Carry: dismissed: <reason> (item <id>)` (still enforced mechanically by `tools/audit/carry_audit.py`).
Note: contract-clarity: `dev/governance/roles/fix-review.md:48-49` (step 11) dropped `never a block` (backed by line 8 C5), `before the handoff` on `root-cause-detectable`, and `if you cannot tell` on `root-cause-unanswered` (both remain in `.claude/workflows/web-fix-wave.js:384`).
Note: red-history: `pr-contract` logged `record red-history` for both commits (`governance / wave-script` at `a39da34c30`, fixed at `e28b419a26`; `tests / nightly-status`, non-required). Cheaper detector `node tools/policy/check-wave-script.mjs` is also run by `tools/pr/prepr.sh:5020` when `PREPR_SKIP_CODE` is unset.

## RESULT

RESULT design-review-step4 pass: rendered previews (light/dark, desktop/mobile) for every supported setup combination added per RCA #4797
RESULT fix-review-step17 pass: Chromium screenshots/contact sheets requirement added per RCA #4797
RESULT check-wave-script-neg-control pass: a39da34c30 failed (301/1), e28b419a26 passes (302/0)
RESULT rules-sync pass: RULES-SYNC ok; generated .cursor/rules/*.mdc unaffected
RESULT policy-budgets pass: design-review 49/53 lines 741/778 tokens; fix-review 126/140 lines 2651/2775 tokens
RESULT required-checks pass: gate success on runs 50870024339 and 50870025517
RESULT unintended-rule-weakening fail: design-review.md:45 dropped dispatch gate; fix-review.md:24-31 dropped residue carve-out, seam definition/bound, and empty-output rule

## Evidence

- `evidence/diff-base-to-head.patch`
- `evidence/check-runs-head.txt`
- `evidence/check-runs-a39da34c.txt`
- `evidence/negative-control.txt`
- `evidence/policy-checks.txt`
- `evidence/nightly-status-log.txt`
