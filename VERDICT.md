Fix review: merge 4681df893e983a2cc17e80230ddbb544a946c029

Round: 3 (independent fix-review at `4681df893e983a2cc17e80230ddbb544a946c029`, base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, `origin/main` `89df4c1b29d87e25e92ff3b0a435cff51c461535`).

## Summary

All Round 2 blocking findings are resolved with no new regressions, no unrelated edits, and all policy/sync/grammar checks passing within budget caps.

1. **`dev/governance/roles/design-review.md:45-46` (Decisions are routed, not revised):**
   - Restored byte-identically to base `8178ae9f36`: `One still open at \`approve\` is named on the verdict, and no fixer is dispatched before its ruling is quoted there.`
   - Size: `50/53` lines, `755/778` ~tokens (`3020` bytes; base `52` lines, `3111` bytes, `778` ~tokens).

2. **`dev/governance/roles/fix-review.md:24-36` (step 6):**
   - All four R2-dropped clauses are restored verbatim:
     - Seam definition and stopping bound: `a site or a predicate's unguarded domain: every one found, no hunt past it owed`.
     - Axis-block quantifier scope and residue carve-out: `A seam of a set the claim quantifies over that no named rule reads nor stated residue category holds blocks the set: \`class-open: axis <set> unenumerated (e.g. <seam>)\`, \`<set>\` repeated verbatim (\`bus.sh\` compares).`
     - `class-rule-missing` source: `A body whose issue states more than one seam and names no rule is \`blocked <sha> harness: class-rule-missing\`.`
     - Anti-false-pass guard: `A rule returning nothing means a one-seam class: say so, never read the absence as compliance.`
   - Size: `134/140` lines, `2769/2775` ~tokens (`11075` bytes; base `134` lines, `11099` bytes, `2775` ~tokens).

3. **`dev/governance/roles/fix-review.md:120-125` (step 17) and line 133:**
   - Complete refusal contract: names artifact producer (`captured at head by the reviewer (or head CI artifacts)`), artifact path (`in evidence/ (ev/ for cloud/fork)` matching lines 7 and 132), and refusal grammar using taught `VERDICT_CLASSES` class word `harness`: `` `blocked <sha> harness: visual-check <artifact or mismatch>` ``.
   - `check-wave-script.mjs` parses the example cleanly; `visual-check` is not in `VERDICT_CLASSES` (`step17ReasonShadowsTaughtWord=false`).
   - Both the outside-reviewer bullet (line 132) and the standing absorb bullet (line 133) align at `steps 1 to 17`.

## Verification

- Scope: three-dot diff `8178ae9f36...4681df893e` modifies only `dev/governance/roles/design-review.md` and `dev/governance/roles/fix-review.md` (`37 insertions(+), 39 deletions(-)`).
- Protected and generated files: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `.cursor/rules/*.mdc`, `.claude/rules/*`, and `dev/governance/rules/*` have `0` diff lines.
- Role drift on `origin/main`: `git diff 8178ae9f36...89df4c1b29 -- dev/governance/roles/` is empty.
- Merge check: `git merge-tree --write-tree 89df4c1b29d87e25e92ff3b0a435cff51c461535 4681df893e983a2cc17e80230ddbb544a946c029` exits `0` (`1c453b33e4ca129e14a2daf26741537757fabd1f`).
- Local checks (all exit `0`):
  - `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok: every generated rule is the generated form of its source`
  - `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)` (`FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes`)
  - `node tools/policy/policy_lint.mjs --budgets`: per-file and all 5 aggregate caps pass within band
  - `node tools/policy/check-wave-script.mjs`: `304 passed, 0 failed` (including `root-cause-detectable` negative control: `beforeStripHasDetectable=true`, `afterStripHasDetectable=false`, and step 17 `visual-check` example parse + shadow check)
  - `node tools/policy/policy_lint.mjs --pr-body`: `PR-BODY: 0 error(s)` (`red-history` skipped locally without `GITHUB_TOKEN`/`GH_TOKEN`)
  - `node tools/policy/brief_lint.mjs`: exit `0`
  - `python3 -I tools/policy/role_pack.py check fix-review design-review`: `ok fix-review: 33196 chars, 6 blocks`, `ok design-review: 23846 chars, 6 blocks`
  - Self-tests: `carry_audit.py` (`462 checks, 0 failed`), `review_packet.py` (`147 checks, 0 failed`), `review_strength.py` (`146 checks, 0 failed`), `review_carry.py` (`35 checks, 0 failed`), `verdict_audit.py` (`20 checks, 0 failed`), `role_pack.py` (`35 passed, 0 failed`).
- Live checks snapshot (`2026-12-21T21:27:12Z` at `4681df893e983a2cc17e80230ddbb544a946c029`):
  - Concluded `success`: `arch-score / arch-score`, `budget-raise-gate / budget-raise-gate`, `CodeQL`, `codeql / Analyze (actions, javascript-typescript, python)`, `governance / policy-docs`, `governance / wave-script`, `hassfest / hassfest`, `tests / arch-instrument`, `tests / briefs`, `tests / browser`, `tests / closure-scope`, `tests / coverage`, `tests / mutation`, `tests / typing`, `validate / validate-hacs`.
  - Still running / queued in run `50900312571`: `governance / env-matrix`, `governance / instrument-self-tests`, `tests / closures`, `tests / coverage-ratchet`, `tests / fast (3.14, 1-3/3)`, `tests / graders-head-copy` (and run `50900312571`'s `gate` has not run yet).
  - `gate` job `157126355872` (edit run `50900316128`) exited `1` with `FAIL run(s) [50900312571] at this head are still being judged; their gate decides`.
  - `tests / nightly-status` (`157120244584`) failed on inherited main dispatch `50715060230` (head `924c213`: `mutation-ledger-plan`, `mutation-nightly`, `nightly-ha (floor)`); not in `owed-reds` / not required.

## Non-blocking notes

Note: body: pending-ci: confirm run `50900312571`'s `gate` and remaining jobs (`governance / env-matrix`, `governance / instrument-self-tests`, `tests / closures`, `tests / coverage-ratchet`, `tests / fast (3.14, 1-3/3)`, `tests / graders-head-copy`) conclude `success` before merge; edit run `50900316128` `gate` (`157126355872`) failed only while awaiting run `50900312571`.
Note: body: owner approving GitHub review is required before merge per `CLAUDE.md` (policy paths: `dev/governance/roles/design-review.md`, `dev/governance/roles/fix-review.md`).
Note: body: PR body `## Red checks` cites R2 `tests / nightly-status` job `157015067930` (R3 job is `157120244584`; same dispatched run `50715060230` and three failing jobs), and commit `4681df893e` message references line `124` (now line `132` after step 6 expansion).
Note: contract-clarity: `design-review.md:37-40` omits `of two or more words`, `colon required`, and `the fixer and fix review own it from there` (syntax enforced mechanically by `tools/audit/carry_audit.py`); `fix-review.md:33` shortens the void-harness sentence to a direct pointer to `judge.md` (`A void harness (judge.md) voids the item.`); `fix-review.md:56-58` shifts step 11's last sentence to imperative (`Answer scoped prepr...`) and omits `never a block` (backed by C5 on line 8), `before the handoff`, and `if you cannot tell` (retained in `.claude/workflows/web-fix-wave.js:384`).
Note: carry-missing: `design-review.md:20-23` requires rendered previews at design time for new/reshaped card views or SVG diagrams, while `designer.md` and `fixer.md` do not yet instruct designers/fixers to generate them (follow-up policy scope).

## RESULT

RESULT r2-design-review-gate pass: design-review.md:45-46 restored byte-identically to base
RESULT r2-fix-review-step6 pass: all four dropped step 6 constraints restored verbatim
RESULT r2-fix-review-step17 pass: producer, evidence/ev path, harness visual-check refusal, and absorb bullet steps 1 to 17 complete
RESULT rules-sync pass: RULES-SYNC ok; zero diff under .cursor/rules/*.mdc and .claude/rules/
RESULT policy-lint pass: 0 error(s) across 58 policy file(s); fixtures 97/285 ok
RESULT policy-budgets pass: design-review 50/53 lines 755/778 ~tok; fix-review 134/140 lines 2769/2775 ~tok
RESULT wave-script pass: 304 passed, 0 failed; root-cause-detectable negative control and step 17 shadow check pass
RESULT scope-hygiene pass: only design-review.md and fix-review.md modified; VERSION, manifest.json, RELEASE_NOTES.md untouched; merge-tree clean
RESULT live-checks pending: run 50900312571 gate and 8 jobs still running/queued at 2026-12-21T21:27:12Z; no required check failed

## Evidence

- `evidence/diff-base-to-head.patch` — full three-dot diff (`8178ae9f363ace2c6a66a59ee2322d0c08012cb7...4681df893e983a2cc17e80230ddbb544a946c029`)
- `evidence/diff-r3-delta.patch` — Round 3 delta (`e28b419a26c03b56be5760ebfb3b7d077ec8671c...4681df893e983a2cc17e80230ddbb544a946c029`)
- `evidence/policy-checks.txt` — `rules_sync`, `policy_lint`, `--budgets`, `check-wave-script`, `role_pack check`, self-tests, protected-file diffs, and `merge-tree`
- `evidence/negative-control.txt` — `root-cause-detectable` negative control and step 17 `visual-check` parse/shadow checks
- `evidence/pr-body-lint.txt` — `policy_lint.mjs --pr-body` output
- `evidence/check-runs-head.txt` — live `check-runs` snapshot and `tests / nightly-status` log summary
- `evidence/gate-edit-run.txt` — edit run `50900316128` `gate` job `157126355872` wait line

bus-nonce: 4681df89
