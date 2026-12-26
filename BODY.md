Align development-record, governance, policy, dimension, role, decision, architecture, release-note, quality-scale, plan, and seat-instrument documentation with the stacked base behaviour (`25e21cba8e36db9b252c6994eee083f595340870` merged with `266b007092f0f92ba9a32388a397227a610d4a72`, merge commit `6e011d7b03e27e9b71c8ce9433b51f3ff165f448`).

Closes #4477
Closes #4524
Closes #4530
Closes #4542

Partial progress (leaving open because excluded files or forwarded carries remain): `#4538` (`D6-k2-16` in `D9.md` carried to `R12-CLASS-CLOSE-GOV`), `#4539` (legacy `paths:` globs in `defect-root-cause.md` and `ratchet-budgets.md` still required by `policy_lint.mjs` `liveRuleBinding`), `#4541` (`dev/programme/HANDOVER.md` excluded), `#4543` (`dev/audit/README.md` excluded), `#4607` (`dev/programme/HANDOVER.md` excluded; `0005`, `0006`, and `.github/CODEOWNERS` fixed here).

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

- Cured at base: `D6-k2-6` (`cloud_relay.sh.md`), `D6-k2-32` (`toolchain.py.md`, `f5_synopsis.py` `UNDOCUMENTED=0`), `D6-s5-13` (`dev/programme/RULINGS.md` `#4903`), 4 of 10 `SKILL.md` rows, `D6-s5-08` (`ABOUT.md:191`), `Carry 2` (`dev/audit/rounds/round11/evaluation/EVALUATION.json` `revision_7` / `#4801` already updated on main).
- Untouched per judge/verifier rejections (`e141f933`, `adcd13e8`): `web-fragments.md:152`, `CLAUDE.md:134-136`, `brief-citations.md:36`, `ABOUT.md:166,174` (shifted to `173,186`), `body_push.sh.md:3` (`26342c29af` rejected; `4b18e7b6d1` on line 21 fixed), `merge_train.py.md:143`, `sweep_template.md:68` section 5 paraphrase, `D1.md:57`, `D7.md:21` `CoordinatorContext`, `fixer.md` `CoordinatorContext`.
- Excluded from this group (untouched): `tests/README.md` (`R12-TEXT-tests-readme`: `D6-k2-3`, `#4540`, `D6-s5-14`, `D6-s5-81`), `dev/programme/HANDOVER.md` (`#4541`/`D6-k2-4`, `#4607`/`D11-k2-29`, `D6-s5-12`, `Carry 0`, `Carry 1`), `dev/audit/README.md` (`#4543`/`D6-k2-22`, `D6-s5-05`), closeout text, `D11.md` (`D6-s7-03`, refuted), `D12.md` (`D6-s7-04`), `D2.md` (`D6-s7-09`, refuted), `D6.md` (`D6-s7-13`), `docs/CONTRIBUTING.md` (`D6-s7-25`), and instrument `.md` files outside the roster (`D6-s5-23,25,26,28..36,38`).
- `Carry 0` (`HANDOVER.md` `--orch-root` dry-run enumerator): excluded with `HANDOVER.md` (not edited here).
- `Carry 1` (`HANDOVER.md` running-session state): excluded with `HANDOVER.md` (not edited here).
- `Carry 2` (`EVALUATION.json` D16 escape-row count / round-start card record): cured on base by `#4801` (`revision_7`).
- `Carry 3` (`#4893` `policy-row-stale`): built in `dev/governance/decisions/0018-objective-function.md:350` (updated to reflect the register's recorded instance dates).
- `Carry 4` (late finding ids placed onto `R12-TEXT-dev-docs`): built across the modified files above, except excluded files, judge-rejected statements, and the two `R12-CLASS-CLOSE-GOV` carries under `## Forward-carry`.
- `D11-s2-07` (`058b103409`): `0005` and `0006` decision status updated; 6 dead patterns removed from `.github/CODEOWNERS` (`/tools/audit/briefs/COMMON.md` already absent at base). `D6-s5-82` (`e0e04b40`): `harness_headers.py` gate-lease note added to `web-fragments.md` (`GATE` synced).
- `dev/audit/config/scopes.json`: untouched; at the merged base `25e21cba` + `266b0070`, `check_scopes.py` reports `D5 s2` at 4577 > 4500 (`scopes.json` not modified).

## Head

a98364af36110146ad7c125d5b04770e775ca4ee

## Mutation proof

- `node tools/policy/policy_lint.mjs` (full corpus): exit 0, `TOTAL: 0 error(s) across 58 policy file(s)`, `KNOWN-BAD: 5 of 5 recorded defect(s) still present, in 6 recorded occurrence(s)`, `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/`. Dropping legacy `tools/audit/briefs/**` from `dev/governance/rules/defect-root-cause.md` or `tools/audit/README.md` from `dev/governance/rules/ratchet-budgets.md` triggers 21 `[rule-binding]` errors in `policy_lint.mjs`.
- `node tools/policy/policy_lint.mjs --budgets`: exit 0, all per-file caps and all 5 aggregate caps within limit.
- `node tools/policy/brief_lint.mjs`: exit 0 (`TOTAL: 0 error(s) across 43 file(s)` + all fixtures/acceptance arms).
- `node tools/policy/rules_sync.mjs --check`: exit 0 (`RULES-SYNC ok`).
- `node tools/policy/fragments_sync.mjs --check`: exit 0 (`13 canonical fragment(s) ... match every copy across 3 script(s)`).
- `node tools/policy/check-wave-script.mjs`: exit 0 (`329 passed, 0 failed`).
- `python3 tools/audit/seat/selftest_wiring.py --check`: exit 0 (`182 self-testing, 182 wired, 0 unwired`, `0 index gap(s)`).
- Static `tests/doc_claims.py` checks (`check_doc_wiring`, `check_named_elements`, `check_marker_census`, `check_machinery_edges`, `check_surface_coverage`, `check_comment_length`): exit 0 (`ALL 80 static PASSED`). Additional `tests/doc_claims.py` checks (`check_quality_scale`, `check_prose_tree_counts`, `check_py_typed_claim`, `check_docs_strings_residue`): exit 0 (`ALL 67 doc_claims_more PASSED`).
- `bash /tmp/r12_harnesses/harnesses/out/c4.txt.harness.sh . D8`: `symbol=HeatPumpOptimizerEntity MISMATCH=0 NULL=0` (previously failed on `HeatPumpOptimizerSensorBase`).

## Null control

- `node tools/policy/policy_lint.mjs CLAUDE.md dev/governance/rules/brief-citations.md`: exit 1 with ONLY the 3 `policy_known_bad.json` hits (`SEAT-BLOCK.md` at `CLAUDE.md:132`, `foo.py` x2 at `brief-citations.md:20`).
- `python3 dev/audit/rounds/round4/D10/qs_rules.py`: exit 0 (`declared_mismatch=0 rules`).
- Instrument and plan harnesses (`h_instruments.py` `entries=144 MISMATCH=0`, `h_sweep.py` `MISMATCH=0`, `f1_rows.py` `MISMATCH=0`, `f2_cases.py` `MISMATCH=0`, `f3_ci.py selftest_wiring.py` `MISMATCH=0`, `f4_first.py` `MISMATCH=0`, `f5_synopsis.py behind/promote` `UNDOCUMENTED=0`, `plan_paths.py` `present_tense_missing_citations=0`, `plan_count.py` `count_diff=0`, `rn_merges.py` `sections_checked=17 mismatched=0`, `req_typed.py` `untyped_requirements=2`): all exit 0.

## Figures

none

## Red checks

none

## Forward-carry

- Zone solver seed-cells sentence (`D6-s7-01`, probe `D0-seedcells`) in [dev/governance/dimensions/D0.md](dev/governance/dimensions/D0.md) lines 70-71: currently states `_solve_space`'s DHW seed set is unguarded (`_CERT_CELLS` holds space-only cells); update to match `tests/optimality.py` (`_SEED_CELLS`). Carry: R12-CLASS-CLOSE-GOV
- Solve-frame yields sentence (`D6-k2-16` / `D6-s7-16`, probe `D9-yields`) in [dev/governance/dimensions/D9.md](dev/governance/dimensions/D9.md) lines 61-63: currently states two `sleep(0.002)` yields (between L-BFGS starts and between DHW and space stages); update to state the three `sleep(0.002)` yields in `custom_components/heatpump_optimizer/optimizer.py` (including the one at the head of `_lbfgsb_restart`). Carry: R12-CLASS-CLOSE-GOV

## Friction

none

## Approval

Policy files were edited in this diff (listed above); the owner's approving GitHub review is required before merge.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
