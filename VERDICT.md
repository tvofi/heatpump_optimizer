Fix review: blocked e28b419a26c03b56be5760ebfb3b7d077ec8671c other: unintended rule weakening in design-review.md:45 and fix-review.md step 6, plus missing refusal/class in fix-review.md step 17

Round 1 (independent fix-review from a detached worktree at `e28b419a26c03b56be5760ebfb3b7d077ec8671c`; merge-base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`).

## RESULT

- RESULT scope: `dev/governance/roles/design-review.md`, `dev/governance/roles/fix-review.md` only; `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, claim files, and `dev/governance/config/policy_budgets.json` untouched; `git diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...origin/main -- dev/governance/roles/` empty (current).
- RESULT merge-tree: clean (`git merge-tree --write-tree origin/main HEAD` exits 0, tree `3107e3761e7dcb65cbf4e7f16d485b085f14310b`).
- RESULT checks: all 22 checks in `merge_train.py owed-reds` are `success` at `e28b419a26c03b56be5760ebfb3b7d077ec8671c` (plus `governance / instrument-self-tests` `success`); `tests / mutation` passed with empty scope (no production code line modified). `tests / nightly-status` is `failure` (not in `owed-reds`; inherited from main nightly dispatch `50715060230`).
- RESULT grammar-sync: `node tools/policy/rules_sync.mjs --check` exits 0 (`RULES-SYNC ok`); `node tools/policy/check-wave-script.mjs` exits 0 (`302 passed, 0 failed`); `node tools/policy/policy_lint.mjs --budgets` passes within per-file and aggregate caps (`design-review.md`: `49/53` lines, `741/778` ~tokens; `fix-review.md`: `126/140` lines, `2651/2775` ~tokens; both base files sat at 0 token headroom: `3111` bytes = `778` ~tok and `11099` bytes = `2775` ~tok).
- RESULT pr-body: `node tools/policy/policy_lint.mjs --pr-body` exits 0 (`PR-BODY: 0 error(s)`, `record red-history: governance / wave-script, tests / nightly-status`).
- RESULT red-history: commit `a39da34c30` failed `governance / wave-script` on the `check-wave-script.mjs:678` negative control; commit `e28b419a26` restored un-backticked prose `root-cause-detectable` (matching base `8178ae9f36`), fixing the failure without weakening the control.
- RESULT verdict: `blocked` — unintended rule weakening during cap-compression edits plus an incomplete refusal contract in the new step 17.

## Blocking findings

1. **Unintended rule weakening — `dev/governance/roles/design-review.md:45` (Decisions are routed, not revised):**
   - Base (`8178ae9f36`): `One still open at \`approve\` is named on the verdict, and no fixer is dispatched before its ruling is quoted there.`
   - Head (`e28b419a26`): `if still open at \`approve\`, name it there before dispatch.`
   - Impact: drops the hard gate forbidding fixer dispatch until the owner/orchestrator ruling is quoted on the verdict. Restore that prohibition (or get explicit owner approval to change it as policy beyond screenshot review).

2. **Unintended rule weakening — `dev/governance/roles/fix-review.md:24-31` (step 6):**
   Four substantive constraints were dropped while compressing to stay under the `2775`-token cap:
   - Seam definition and stopping rule dropped: `a site or a predicate's unguarded domain: every one found, no hunt past it owed`.
   - Axis-block precondition dropped: `of a set the claim quantifies over that no named rule reads nor stated residue category holds` -> `An unenumerated set member blocks as ...`, changing the trigger predicate (no longer scoped to sets the claim quantifies over or exempting stated residue categories).
   - `class-rule-missing` source dropped: `A body whose issue states more than one seam and names no rule` -> `Multiple seams with no named rule`, leaving ambiguous whether multiple seams refers to the issue, the body, or the diff.
   - Anti-false-pass guard dropped: `A rule returning nothing means a one-seam class: say so, never read the absence as compliance.` -> `; empty output means one seam.`, dropping both the requirement to state it and the guard against treating empty output as compliance.

3. **Incomplete refusal contract — `dev/governance/roles/fix-review.md:115-117` (step 17):**
   - Step 17 requires inspecting Chromium screenshots/contact sheets (`light/dark`, `desktop/mobile`) of every supported setup combination vs the mockup/design, attached in `evidence/`, but omits both a refusal condition (`blocked <sha> <class>: ...`) and who produces the artifacts (fixer vs reviewer).
   - Every other blocking step in `fix-review.md` (steps 1, 6, 9, 10, 12, 14, 15, 16) defines its blocking condition and class (`VERDICT_CLASSES` / `VERDICT_CLAUSES`), and line 10 (C5) restricts blocks to code, tests, and harness. Without an explicit `blocked` clause and class, enforcement is ambiguous — and `dev/audit/rca/r11-process-flow-shipped-defect.md` section 5 (on `origin/main` at `ea0227a431`) specifically justifies step 17 as a new refusal naming the missing artifact.

## Non-blocking notes

- Note: body: PR body `## Red checks` attributes `tests / nightly-status` to `(nightly mutation survivor #4795)`, whereas job `157015067930` reports dispatch `50715060230` (`924c213`) failed on three jobs: `mutation-ledger-plan`, `mutation-nightly`, and `nightly-ha (floor)`. Carry: dismissed: non-required check already attributed to main
- Note: body: `dev/governance/roles/fix-review.md:124` bumped the outside-reviewer bullet from `steps 1 to 16` to `steps 1 to 17`, while line `125` (standing absorb PR) still says `steps 1 to 16`; align or explicitly exclude step 17 for `selftest_closures.json`. Carry: dismissed: polish for next revision of this blocked PR
- Note: body: `dev/governance/roles/fix-review.md:52-53` (step 11) shifted passive description (`Each line the head's scoped prepr prints ... is answered in the body`) to imperative (`Answer scoped prepr D12-matrix and bare instrument self-test lines in the body`), which reads as directed at the reviewer rather than checking the fixer's body. Carry: dismissed: polish for next revision of this blocked PR
- Note: body: `dev/governance/roles/design-review.md:37-39` dropped `of two or more words`, `colon required`, and `the fixer and fix review own it from there` from "Notes for the fixer" (syntax remains enforced by `tools/audit/carry_audit.py:442`, but the ownership statement was removed). Carry: dismissed: syntax still enforced by carry_audit.py
- Note: body: `dev/governance/roles/fix-review.md:117` writes `attached in evidence/`, matching `bus.sh push-verdict` (`evidence/`); cloud/outside reviewers commit `ev/` (translated by `cloud_relay.sh`). Carry: dismissed: translated automatically by cloud_relay.sh
- Note: carry-missing: `dev/governance/roles/design-review.md:20-23` requires rendered previews at design time (while line 5 states `Rerun nothing; there is no code`), and neither `dev/governance/roles/designer.md` nor `dev/governance/roles/fixer.md` was updated (or carried) to instruct designers/fixers to generate those artifacts. Carry: dismissed: revisit with owner when fixing step 17 producer
- Note: body: `dev/audit/rca/r11-process-flow-shipped-defect.md` cited by the PR body was absent at merge-base `8178ae9f36` and landed later on `origin/main` in `ea0227a431` (`#4797`). Carry: dismissed: already landed on origin/main

## Verification of commit e28b419a26 (`root-cause-detectable`)

- Base `8178ae9f36` already had prose `root-cause-detectable` un-backticked in `fix-review.md` step 11.
- Commit `a39da34c30` wrapped it in backticks, causing `tools/policy/check-wave-script.mjs:678` (`contract.replace(/\`blocked <sha> root-cause-detectable:[^\`]*\`/g, '')`) to keep matching the prose token and fail its negative control (`FAIL ...and a contract without the detectable example is refused (negative control) the predicate cannot fail`).
- Commit `e28b419a26` reverted those backticks only; no test or negative control was weakened.

## Evidence

- `evidence/pr-diff.txt` — commit list and full three-dot diff (`8178ae9f363ace2c6a66a59ee2322d0c08012cb7...e28b419a26c03b56be5760ebfb3b7d077ec8671c`)
- `evidence/checks-summary.txt` — live `check-runs` API readout at head and `a39da34c30`, `owed-reds`, `wave-script` failure line, `tests / mutation` empty-scope output, `tests / nightly-status` failure details
- `evidence/policy-checks.txt` — `rules_sync.mjs --check`, `check-wave-script.mjs`, `policy_lint.mjs --budgets`, base vs head byte/line/token counts, `policy_lint.mjs --pr-body`, `git merge-tree --write-tree`, role drift and protected-file diffs
- `evidence/rca-section5-excerpt.txt` — `origin/main` `ea0227a431` excerpt of `dev/audit/rca/r11-process-flow-shipped-defect.md` section 5

bus-nonce: dcea392d
