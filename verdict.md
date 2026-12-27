Fix review: blocked ebb706d1c79f25e6204b2a3e75eff7e6d839c3b1 conflict: merge conflicts in tools/audit/seat/bus.sh and tools/audit/seat/selftest_absorb.py against origin/main 20fc724ee43a, plus barrier and instrument code defects in tests/card.mjs, tools/audit/seat/finder_overlap.py, and tools/pr/ci_predict.py

bus-nonce: 2ed82ff4159a8487335847a077b61d79

Round: 1 (PR #4961, Tools Batch 7: R12-OWNER-FINDER-PAIRS + P849/P850/P851/P852/P869).
Head measured: `ebb706d1c79f25e6204b2a3e75eff7e6d839c3b1` (code head `184c6e583666dbe7eacb899b61deeff56807ab47`; merge-base `4d5b96bb01332597d49d4138b425ee278c4b6766`; live `origin/main` moved from `a83392351405` to `20fc724ee43afd32797968762b91649b86723d33` during review via PR #4954).
Role-contract diff (`merge-base...origin/main -- dev/governance/roles/`): empty.
Untouched check: `VERSION`, manifest version, `RELEASE_NOTES.md`, `*_budgets.json`, `custom_components/**`, `tests/closures.json`, mutation ledger, and claim files are untouched (`FORBIDDEN_TOUCHED: []`).

## Blocking findings

- `conflict`: Live PR #4961 is `DIRTY`/`CONFLICTING` against `origin/main` (`20fc724ee43afd32797968762b91649b86723d33`, PR #4954). `git merge-tree --write-tree origin/main HEAD` exits `1` with content conflicts outside claim files in `tools/audit/seat/bus.sh` and `tools/audit/seat/selftest_absorb.py` (`Auto-merging` cleanly on `tests/card.mjs`, `tools/audit/seat/merge_pr.sh`, `tools/policy/check-wave-script.mjs`, `tools/pr/ci_predict.py`, `tools/pr/prepr.sh`). Rebase or merge `origin/main` and resolve both conflicts.
  Carry: #4961

- `code-defect` (`tests/card.mjs`, P869, `N-untranslated-splice`): `scanSpliceSites` misses straight-line JS splice spellings outside the disclosed bounds (only dynamic computed property keys and aliases beyond one hop are disclosed in `tests/card.mjs:19773-19776` and `dev/audit/config/bugclasses.json:7891`), and `serviceFailureText` exemption blanks the entire function body unconditionally when it contains `hass.localize(` and is `< 40` lines:
  - `tests/card.mjs:20081`: `collectErrorAliases` uses `([^;\n]*)`, so multiline aliases (`const msg =\n  first.error;\nreturn L("errors.x", { err: msg });`), multiline parenthesised aliases (`const msg = (\n  first.error\n);`), and multiline ternary aliases (`const msg = key\n  ? first.error\n  : "fallback";`) all return `errmsg=[] errfield=[]`.
  - `tests/card.mjs:20081`: same-line arrow-block alias (`const f = () => { const msg = first.error; return L("errors.x", { err: msg }); };`) binds `f` instead of `msg` and returns `errmsg=[] errfield=[]`.
  - `tests/card.mjs:20102-20115`: inserting `if (text) return text + " " + err.message;` inside `serviceFailureText` returns `errmsg=[]` (`sftLines=11`), violating the documented single-fallback bound.
  - `return err + "";` (implicit string coercion) returns `errmsg=[] errfield=[]`, whereas `` `${err}` `` and `String(err)` are flagged.
  Marking `N-untranslated-splice` `status: "barriered"` (`trigger.barriered_any: true`) in `dev/audit/config/bugclasses.json:7869` is premature until these paths are closed or explicitly bounded.
  Carry: #4961

- `code-defect` (`tools/audit/seat/finder_overlap.py`, `R12-OWNER-FINDER-PAIRS`): `join_reports()` and `ledger_summary()` accept invalid, colliding, or mismatched inputs contrary to their documented guarantees:
  - `join_reports()` (`tools/audit/seat/finder_overlap.py:238-286`) checks only `ids_a & ids_b` per pair and `_finding_num()` digits without prefix, length, or global uniqueness checks. Verified probes returning `ok=True`: wrong seat prefix (`D0-s1` emitting `D0-s2-01`), intra-report duplicate (`D0-s1` emitting `D0-s1-01` twice), cross-pair collision (`D0-s1` and `D0-s2` both emitting `D0-s2-01`), 3-digit tail (`D0-s1-001`, vs `audit-find.js`'s `/^\d{2}$/`), and single-finder out-of-range id (`D5-s1` emitting `D5-s1-99`).
  - `ledger_summary()` (`tools/audit/seat/finder_overlap.py:402,431`) uses unanchored `SEAT_RE.match(s_name)` and does not check that `s_name`'s dimension prefix matches `r.get("dimension")`. Verified probes returning fabricated numeric totals instead of `unread`: `{dimension: "D0", seat: "D5-s1", tokens: 1000}` and `{dimension: "D0", seat: "D0-s1-extra", tokens: 1000}` both yielded `tokens without pairing: 2500 (product 2000, single 500)`.
  Carry: #4961

- `code-defect` (`tools/pr/ci_predict.py`, P849): at `tools/pr/ci_predict.py:1847`, ``via = "CI `closures-autofix` above" if oversized and not local else "the --single above"``. For a mixed set `{"tests/features_plan.py", "tests/entities.py"}` with `("closures", "UNDER-SCOPED INERT tests/entities.py: x")`, `repairs()` directs `tests/entities.py` (4065 s) to "the --single above" even though the `--single` line above intentionally omitted `tests/entities.py` and the second line routed it to CI `closures-autofix`.
  Carry: #4961

## Non-blocking notes

Note: docs-mismatch: `tools/audit/seat/instruments/finder_overlap.py.md:6` names `--brief-order reversed`, but `finder_overlap.py` defines no `--brief-order` CLI flag (`brief_order` is set automatically in `PAIR.json` when `--model-a` matches `--model-b`).
Carry: dismissed: documentation inaccuracy to fix alongside PR #4961

Note: docs-mismatch: `handoff-body/r12-prop-p852-unit-scale-barrier` states it dispositions all module-level unit tables in `custom_components/heatpump_optimizer/*.py`, yet omits `pv_forecast.py:54-57` (`_unit_scale`, which reads `POWER_UNIT_TO_KW` and `ENERGY_UNIT_TO_KWH` and already has killed-mutant pins in `tests/mutation_ledger/killed_by/pv_forecast.py/`), `external_heat.py:78` (membership check only), and `inputs.py:308` (membership check only).
Carry: dismissed: omitted seams are membership-only or already mutation-pinned

Note: wording-mismatch: `tools/audit/seat/selftest_absorb.py:100` `NO_ARTIFACT` regex does not match `"no artifact matches any of the names or patterns provided"` (returns `False`, so it fails loud as `artifact download failed` rather than `no selftest-closures artifact`; safe direction).
Carry: dismissed: fail-loud phrasing mismatch in selftest_absorb

Note: root-cause-unanswered: required check `tests / coverage-ratchet` (in `merge_train.py owed-reds`) failed at `ebb706d1` (package 90.74% < 96.0%, `config_flow.py` 94.05% < 100.0%, 70 modules < 95.0%; pre-existing on main, zero `custom_components/` files changed in PR #4961), which also failed `pr-contract / pr-contract` because `## Red checks` reads `none`. Also non-success at `ebb706d1`: `tests / coverage` (cancelled at 90 min timeout), `governance / instrument-self-tests` (cancelled at 45 min timeout), `tests / nightly-status` (unrequired; `NIGHTLY FAILED: slow failed last night`), and three `gate` runs (failed while run `52129407018` was active).
Carry: dismissed: pre-existing main coverage and CI timeout reds outside diff

Note: paper-figure: `handoff-body/r12-owner-finder-pairs-ready` quotes `node tools/policy/check-wave-script.mjs` as `341 passed, 0 failed`; re-run at `ebb706d1` printed `339 passed, 0 failed`.
Carry: dismissed: two-check count drift after origin/main merge

Note: ledger-extrapolation: `tools/audit/seat/finder_overlap.py:423-438` treats `D0-s1` and `D0-s1-twin` as two distinct passes (`pass_count=2`) in two-seat dimension `D0`, extrapolating `2000` when `D0-s2` has no row instead of labelling the estimate extrapolated or requiring every base seat.
Carry: dismissed: intentional pass-mean extrapolation formula in ledger_summary

Note: policy-overlap: `dev/governance/roles/fix-review.md` is also edited by open PR `#4955`, as disclosed in the PR body.
Carry: dismissed: known concurrent PR overlap disclosed in body

## Checks and mutation proofs run at ebb706d1c79f25e6204b2a3e75eff7e6d839c3b1

- `python3 -I tools/audit/seat/shell_hazard.py --check --base 4d5b96bb01332597d49d4138b425ee278c4b6766`: rc=0.
- `python3 -I tools/policy/agreement_py.py --run`: `RESULT divergent=0 unregistered=0 dead=0 refused=0 AGREEMENT ok` (rc=0; `29/29` restore files covered).
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok` (rc=0).
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)` (rc=0).
- `node tools/policy/policy_lint.mjs --budgets`: rc=0 (`always-loaded: ~3581/3849`, `corpus: ~71273/71988`).
- `python3 -I tools/audit/fold_ledger.py check`: `0 violation(s)` (rc=0).
- `python3 -I tools/audit/seat/ref_privacy.py --check --base 4d5b96bb01332597d49d4138b425ee278c4b6766 --head HEAD`: `1950 line(s) added ... 0 refused` (rc=0).
- `python3 -I tools/audit/check_scopes.py --repo .`: `seats=81`, `unclassified=0`, `0 harness(es)` (rc=0).
- `python3 -I tools/audit/seat/finder_overlap.py --self-test`: `finder_overlap self-test: ok (with mutants)` (33 mutants killed).
- `python3 -I tools/audit/seat/selftest_absorb.py --self-test`: `selftest_absorb self-test: 124 checks, 0 failed` (incl. `download_rc_ignored`, `download_err_swallowed`, `download_mixed_any`).
- `bash tools/audit/seat/merge_pr.sh --self-test`: `merge_pr self-test: 60 checks, 0 failed`; isolated temp worktree mutants `mut:posted_merge` (rc=1, 1 failed: `merged deadbeef`) and `mut:posted_pre` (rc=1, 1 failed) killed.
- `node tools/policy/check-wave-script.mjs`: `339 passed, 0 failed`.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --self-test`: `ci_predict self-test: 0 failed`.
- P849 isolated mutants and `closures_verdict` probes: flipping `secs > lease` to `secs >= lease` killed (rc=2, 2 boundary checks failed); `closures_verdict` on `over` (`tests/entities.py`, 4065 s) directs only to `closures-autofix`, `fast` (`tests/features_plan.py`) keeps `--single`, `mixed` splits both.
- P852 `tests/features_inputs.py`: full script passed `ALL 392 FEATURE CHECKS (inputs) PASSED`; isolated barrier section against copied `custom_components/` passed clean (`OK=12 FAILS=0`) and killed `price_div100` (rc=1, 2 failed), `price_minor_after_iso` (rc=1, 1 failed), `wind_scale` (rc=1, 1 failed), `rain_scale` (rc=1, 1 failed), and `power_factor` (rc=1, 1 failed).
- P869 `tests/card.mjs:19768-20297` extracted block: clean `TOTAL_FAILS=0`; mutants `disable_msgRe` (`TOTAL_FAILS=3`), `disable_errfield` (`TOTAL_FAILS=2`), and `disable_sft_exempt` (`TOTAL_FAILS=2`) killed. Card `this.L(` count is `0` (`bare L(` count `604`). Full `node tests/card.mjs` after `plan_view.py` timed out at 10 min under shared VM CPU load, so only the extracted barrier block completed here.
- `bash tools/audit/seat/bus.sh --self-test`: `bus self-test: 314 checks, 0 failed` (rc=0).

RESULT verdict=blocked
RESULT primary_class=conflict
RESULT blocking_findings=4
RESULT notes=7
RESULT head=ebb706d1c79f25e6204b2a3e75eff7e6d839c3b1
RESULT origin_main=20fc724ee43afd32797968762b91649b86723d33
RESULT merge_tree_rc=1
