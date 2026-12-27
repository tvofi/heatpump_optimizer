Align development-record, governance, policy, dimension, role, decision, architecture, release-note, quality-scale, plan, and seat-instrument documentation with `origin/main` (`0e3e1740ef6ed58f5418322dc091dc8d2911876d`). Merged `origin/main` into prior handoff `081f855e0a40e52d05b67678c54659269b6fe262` at `251a776292` (resolving `tools/ci/selftest_closures.json` to `origin/main` and keeping the auto-merged `store_schema.DOMAINS` wording in `dev/governance/dimensions/D15.md`), and updated `tools/audit/archscore/ABOUT.md:279` from `common.py:263` to `common.py:541` at `73d03f00fd9ff687afe1e475275c6eaefff646a5`.

Closes #4477
Closes #4524
Closes #4530
Closes #4542

Partial progress (leaving open because excluded files or forwarded carries remain): `#4538` (`D6-k2-16` in `D9.md` carried to `R12-CLASS-CLOSE-GOV`), `#4539` (legacy `paths:` globs in `defect-root-cause.md` and `ratchet-budgets.md` still required by `policy_lint.mjs` `liveRuleBinding`), `#4541` (`dev/programme/HANDOVER.md` excluded), `#4543` (`dev/audit/README.md` excluded), `#4607` (`dev/programme/HANDOVER.md` excluded; `0005`, `0006`, and `.github/CODEOWNERS` updated here).

### Policy files edited (every modified policy file)

- `CLAUDE.md`
- `.claude/skills/steward/SKILL.md`
- `.claude/workflows/web-fragments.md` (synced `.claude/workflows/web-fix-wave.js`, `.claude/workflows/web-stamp.js`, `.claude/workflows/web-triage.js`)
- `.github/CODEOWNERS`
- `dev/governance/rules/brief-citations.md` (+ `.claude/rules/brief-citations.md`, `.cursor/rules/brief-citations.mdc`)
- `dev/governance/rules/ci-autofix.md` (+ `.claude/rules/ci-autofix.md`, `.cursor/rules/ci-autofix.mdc`)
- `dev/governance/rules/claim-files.md` (+ `.claude/rules/claim-files.md`, `.cursor/rules/claim-files.mdc`)
- `dev/governance/rules/defect-root-cause.md` (+ `.claude/rules/defect-root-cause.md`, `.cursor/rules/defect-root-cause.mdc`)
- `dev/governance/rules/gate-scoping.md` (+ `.claude/rules/gate-scoping.md`, `.cursor/rules/gate-scoping.mdc`)
- `.agents/skills/steward/SKILL.md`
- `dev/governance/roles/COMMON.md`
- `dev/governance/roles/designer.md`
- `dev/governance/roles/fix-review.md`
- `dev/governance/roles/fixer.md`
- `dev/governance/roles/orchestrator.md`
- `dev/governance/roles/standing.md`
- `dev/governance/dimensions/D1.md`
- `dev/governance/dimensions/D3.md`
- `dev/governance/dimensions/D4.md`
- `dev/governance/dimensions/D5.md`
- `dev/governance/dimensions/D7.md`
- `dev/governance/dimensions/D8.md`
- `dev/governance/dimensions/D9.md`
- `dev/governance/dimensions/D13.md`
- `dev/governance/dimensions/D14.md`
- `dev/governance/dimensions/D15.md`
- `dev/governance/dimensions/D17.md`
- `dev/governance/dimensions/criteria/D10-criteria.md`
- `dev/governance/decisions/0005-no-codeowners-while-one-identity-authors-and-approves.md`
- `dev/governance/decisions/0006-policy-merge-grant-regranted-to-the-local-session.md`
- `dev/governance/decisions/0018-objective-function.md`

### Cured, untouched (judge-rejected), excluded, and brief-carry dispositions

- Cured at base: `D6-k2-6` (`cloud_relay.sh.md`), `D6-k2-32` (`toolchain.py.md`), `D6-s5-13` (`dev/programme/RULINGS.md` `#4903`), 4 of 10 `SKILL.md` rows, `D6-s5-08` (`ABOUT.md:191`), `Carry 2` (`dev/audit/rounds/round11/evaluation/EVALUATION.json` `revision_7` / `#4801` already updated on main).
- Merge resolution against `origin/main` (`0e3e1740ef6e`): `tools/ci/selftest_closures.json` conflict (7 hunks carrying removed `tools/audit/seat/codeql-triage-poll.sh`) resolved to `origin/main` (0-line diff vs `origin/main`); `dev/governance/dimensions/D15.md` auto-merged `store_schema.DOMAINS` from `origin/main` alongside the `SnapshotRing.observe_bias` edit; `tools/audit/archscore/ABOUT.md:279` line pin updated from `common.py:263` to `common.py:541` (`if isinstance(t, ast.Name):` in `Pkg._load`). The pre-`#4944` tools-batch delta carried in `081f855e0a40` is now absorbed cleanly; `origin/main...HEAD` touches exactly the 62 group files (380 insertions, 400 deletions).
- Untouched per judge/verifier rejections (`e141f933`, `adcd13e8`): `web-fragments.md:152`, `CLAUDE.md:134-136`, `brief-citations.md:36`, `ABOUT.md:166,174` (shifted to `173,186`), `body_push.sh.md:3` (`26342c29af` rejected; `4b18e7b6d1` on line 21 updated), `merge_train.py.md:143`, `sweep_template.md:68` section 5 paraphrase, `D1.md:57`, `D7.md:21` `CoordinatorContext`, `fixer.md` `CoordinatorContext`.
- Excluded from this group (untouched): `tests/README.md` (`R12-TEXT-tests-readme`: `D6-k2-3`, `#4540`, `D6-s5-14`, `D6-s5-81`), `dev/programme/HANDOVER.md` (`#4541`/`D6-k2-4`, `#4607`/`D11-k2-29`, `D6-s5-12`, `Carry 0`, `Carry 1`), `dev/audit/README.md` (`#4543`/`D6-k2-22`, `D6-s5-05`), closeout text, `D11.md` (`D6-s7-03`, refuted), `D12.md` (`D6-s7-04`), `D2.md` (`D6-s7-09`, refuted), `D6.md` (`D6-s7-13`), `docs/CONTRIBUTING.md` (`D6-s7-25`), and instrument `.md` files outside the roster (`D6-s5-23,25,26,28..36,38`).
- `Carry 0` (`HANDOVER.md` `--orch-root` dry-run enumerator): excluded with `HANDOVER.md` (not edited here).
- `Carry 1` (`HANDOVER.md` running-session state): excluded with `HANDOVER.md` (not edited here).
- `Carry 2` (`EVALUATION.json` D16 escape-row count / round-start card record): cured on base by `#4801` (`revision_7`).
- `Carry 3` (`#4893` `policy-row-stale`): built in `dev/governance/decisions/0018-objective-function.md:350` (updated to reflect the register's recorded instance dates).
- `Carry 4` (late finding ids placed onto `R12-TEXT-dev-docs`): built across the modified files above, except excluded files, judge-rejected statements, and the two `R12-CLASS-CLOSE-GOV` carries under `## Forward-carry`.
- `D11-s2-07` (`058b103409`): `0005` and `0006` decision status updated; 6 dead patterns removed from `.github/CODEOWNERS` (`/tools/audit/briefs/COMMON.md` already absent at base). `D6-s5-82` (`e0e04b40`): `harness_headers.py` gate-lease note added to `web-fragments.md` (`GATE` synced).
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`, and `tests/structure_budgets.json`: untouched (`0` diff lines against `origin/main`). `RELEASE_NOTES.md` top heading is untouched; only historical entries from `v11.0.2` downward are edited.

## Head

73d03f00fd9ff687afe1e475275c6eaefff646a5

## Mutation proof

- `node tools/policy/policy_lint.mjs`: exit 0, `TOTAL: 0 error(s) across 58 policy file(s)`, `KNOWN-BAD: 5 of 5 recorded defect(s) still present, in 6 recorded occurrence(s)`, `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/`.
- `node tools/policy/policy_lint.mjs --budgets`: exit 0, all 58 per-file caps and all 5 aggregate caps within limit (`always-loaded: ~3595 tokens, cap 3349 +band 500 = 3849`; `corpus: ~71302 tokens, cap 71488 +band 500 = 71988`; `role fixer ~6247 tokens, cap 5852 +band 500 = 6352`; `role record ~7128 tokens, cap 7405 +band 500 = 7905`; `role policy ~9858 tokens, cap 9958 +band 500 = 10458`).
- `node tools/policy/rules_sync.mjs --check`: exit 0 (`RULES-SYNC ok: every generated rule is the generated form of its source`).
- `node tools/policy/fragments_sync.mjs --check`: exit 0 (`FRAGMENTS ok: 13 canonical fragment(s) [GH_READ, GH_WRITE, GH_MERGE, GATE, DOC, WT, WT_REVIEW, RANK, tierOk, MERGE, mergePrompt, waitMainPrompt, stampPrompt] match every copy across 3 script(s)`).
- `node tools/policy/brief_lint.mjs`: exit 0 (`TOTAL: 0 error(s) across 43 file(s)`, `FIXTURE ok: 13 error(s) pin the 931dffe acceptance (9 required)`, `FIXTURE ok: 10 error(s) pin the shape-defects acceptance (10 required)`).
- `node tools/policy/check-wave-script.mjs`: exit 0 (`329 passed, 0 failed`).
- `python3 tools/audit/seat/selftest_wiring.py --check`: exit 0 (`184 self-testing, 184 wired, 0 unwired`, `5 control(s) that need a run line, 0 without one`, `0 index gap(s)`).
- `python3 -I tools/audit/seat/ref_privacy.py --check --base origin/main`: exit 0 (`38 file(s) with a push site, 14 guarded, 373 line(s) added since 0e3e1740ef6e judged, 0 refused`).
- `python3 tests/closure.py no-copies`: exit 0 (`closure: no test file defines a symbol production also defines`).
- `PYTHONPATH=tests/hastub:custom_components python tests/structure.py`: exit 0 (`STRUCTURE RATCHET PASSED`).
- 10 static `tests/doc_claims.py` checks (`check_doc_wiring`, `check_named_elements`, `check_marker_census`, `check_machinery_edges`, `check_surface_coverage`, `check_comment_length`, `check_quality_scale`, `check_prose_tree_counts`, `check_py_typed_claim`, `check_docs_strings_residue`): `147 ok, 0 FAIL`.

## Null control

- `tests/doc_claims.py` static checks run their built-in red/null-control fixtures (`147 ok, 0 FAIL`), and `node tools/policy/policy_lint.mjs` runs its `KNOWN-BAD` (`5 of 5`) and `fixtures/policy-rot/` + `fixtures/policy-loop/` acceptance (`98 error(s) hold 329 pins`).
- `node tools/policy/brief_lint.mjs` passes both acceptance fixture suites (`13 error(s)` and `10 error(s)`).
- Full `tests/features_plan.py`, `tests/replay.py`, `tests/entities.py`, and `tools/audit/archscore/gate.py` were not run on this lightweight host; CI runs those scoped checks on push.

## Figures

none

## Red checks

- `code-scanning alert 89 (py/redos)` and `code-scanning alert 90 (py/redos)` at `dev/audit/harnesses/mutant_guard.py:193`: pre-existing on `origin/main` (`0e3e1740ef6ed58f5418322dc091dc8d2911876d`). This diff does not touch `dev/audit/harnesses/mutant_guard.py` (`git diff origin/main...HEAD -- dev/audit/harnesses/mutant_guard.py` is empty). Line 193 defines `_GIT_RESTORES = re.compile(r"(?:^|[;&|(]\s*)git\s+(?:-[Cc]\s+\S+\s+)*(?:checkout|restore)\s")`, where nested whitespace and quantifier repetition in `(?:-[Cc]\s+\S+\s+)*` can backtrack over repeated `-C`/`-c` and whitespace tokens lacking a trailing `checkout`/`restore`. Cheaper detector: CodeQL `py/redos`, already running in CI (no standing local detector added). Left untouched as out of scope for docs group `R12-TEXT-dev-docs`.

## Forward-carry

- Zone solver seed-cells sentence (`D6-s7-01`, probe `D0-seedcells`) in [dev/governance/dimensions/D0.md](dev/governance/dimensions/D0.md) lines 70-71: currently states `_solve_space`'s DHW seed set is unguarded (`_CERT_CELLS` holds space-only cells); update to match `tests/optimality.py` (`_SEED_CELLS`). Carry: dismissed: round-12 roster is not on main yet so carry_audit cannot resolve round-12 owner; reported to the orchestrator for R12-CLASS-CLOSE-GOV
- Solve-frame yields sentence (`D6-k2-16` / `D6-s7-16`, probe `D9-yields`) in [dev/governance/dimensions/D9.md](dev/governance/dimensions/D9.md) lines 61-63: currently states two `sleep(0.002)` yields (between L-BFGS starts and between DHW and space stages); update to state the three `sleep(0.002)` yields in `custom_components/heatpump_optimizer/optimizer.py` (including the one at the head of `_lbfgsb_restart`). Carry: dismissed: round-12 roster is not on main yet so carry_audit cannot resolve round-12 owner; reported to the orchestrator for R12-CLASS-CLOSE-GOV

## Friction

none

## Approval

Policy files were edited in this diff (listed above); the owner's approving GitHub review is required before merge.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
