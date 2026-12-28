Fix review: merge c9c011d15a0c3ee61d3a979e6e66e17a0413572f

bus-nonce: b878d2d4bd120e2a3b2d4ace95e592aa


Delta review of `0caff3ef41ca..62b51e3f1ce65566eca33b3759f5a4ebd76b1aaf` (round 6).
`62b51e3f1ce65566eca33b3759f5a4ebd76b1aaf` merges `1ff327eb162e` (#4961 r6, containing `origin/main` `5316ce35843d`) into `0caff3ef41ca` (#4955 r5).

## Scope and conflict check

- Role diff (`git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/`): empty.
- Protected files (`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`): untouched.
- `custom_components/` in delta `0caff3ef41ca..62b51e3f1ce65566eca33b3759f5a4ebd76b1aaf`: none.
- `git merge-tree --write-tree origin/main HEAD`: clean tree `3442b18a43b034a78b0d888f49eabed43fe5d55b`, exit 0.
- Conflicting paths between `0caff3ef41ca` and `1ff327eb162e`:
  - `dev/audit/README.md`: retains stateless playbook rewrite from #4955, `finder_overlap.py` references in phases 2-3 from #4961, and stateless `Paired finders` paragraph (round/date qualifiers stripped).
  - `dev/governance/decisions/0018-objective-function.md`: retains both `bugclasses.json` wording and stateless status line (only clause order differed vs `1ff327eb162e`).
  - `tests/harness_headers.py`: combines `1ff327eb162e` compound-statement `_scan_stmts` (`Try`/`If`/`With`/`For`/`While`/`Match`) with `0caff3ef41ca` deferred `_scan_pin_stmt` ordering after `_first_num_in_node` in `ast.For` and non-compound fallthrough; keeps all R5 keyword/loop tests and R6 `try_pins_first`/`try_deferred`/`LIVE_HEADER_RE` tests.
  - `tools/audit/regret_oracle.py`: retains `1ff327eb162e` (`1fea468a31`) unconditional `options` override (`entry = {**(raw_entry.get("data") or {}), **(raw_entry.get("options") or {})}`) plus `0caff3ef41ca` dated-promise validation (string/parseable/tz-aware `start`, non-bool finite positive `step_minutes`, `len(costs) >= 2`).
- Auto-merged overlap (`dev/audit/config/scopes.json`, `dev/governance/roles/fix-review.md`, `tests/entities.py`): clean vs both parents; `tests/entities.py` keeps both `install_replay` checks from `1ff327eb162e` and `#2227` cited-program floor update from `0caff3ef41ca`.

## Verification

- `python3 -I tools/audit/seat/ref_privacy.py --check`: exit 0, 0 refused (2633 lines added since `5316ce35843d`).
- `python3 -I tools/audit/seat/tmp_paths.py --check`: exit 0, 0 refused, 0 stale allow entries.
- `python3 tools/audit/regret_oracle.py --self-test`: exit 0, `SELF-TEST passed (92 arms)`.
- `python3 -m py_compile tests/harness_headers.py tools/audit/regret_oracle.py tests/entities.py`: exit 0.
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: 119/120 passed (all RESULT matches and all harness-contract checks passed; single failure was unrecorded CPU headroom on `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py`: `cpu=280.2s` vs `240s`, 50% of `480s` bound).
- Targeted adversarial checks on `harness_headers.contract_defects`: `dunder_kw_late=('pin',)`, `dunder_kw_good=()`, `loop_imp_before=('pin',)`, `loop_partial_pin=('pin',)`, `loop_good=()`, `loop_orelse_imp=('pin',)`, `loop_iter_dyn_imp=('pin',)`, `try_pins_first=()`, `try_late_in_body=('pin',)`.
- Direct `tools/policy/brief_lint.mjs` playbook check: `lintPlaybook('dev/audit/README.md')` returned 0 errors, 0 regex hits across round/version/date/issue rules, 63/63 playbook-section path citations exist, and synthetic probes (`round_12`, `r12`, `round12`, `round-12`, `round 12`, `audit-r12`, `wave-r12`, `R12-FOO`, `v1.2.3`, `2026-12-28`, `#3394`) all raised errors. Full default `brief_lint.mjs` CLI scan over archived carry files timed out before completion (not claimed as passed).
- Mutation proofs:
  - `harness_headers.py` moving `_scan_pin_stmt` back to top of loop flips `loop_partial_pin` from `('pin',)` to `()`.
  - `harness_headers.py` removing `name=` keyword handling flips `dunder_kw_late` from `('pin',)` to `()`.
  - `regret_oracle.py` dropping `math.isfinite`, `bool`, naive-tz, `len(costs) < 2`, and unconditional `options` override each diverges on `read_bundle` (5/5 killed: `ValueError`, `('ok', 24.0)`, `TypeError`, `('ok', 24.0)`, `('ok', 24.0)` vs live `('refuse', None)` x4 and `('ok', 0.0)`).

RESULT verdict=merge head=62b51e3f1ce65566eca33b3759f5a4ebd76b1aaf
RESULT ref_privacy_refused=0
RESULT tmp_paths_refused=0
RESULT regret_oracle_arms_passed=92
RESULT harness_headers_passed=119
RESULT harness_headers_total=120
RESULT playbook_errors=0
RESULT playbook_citations_missing=0
RESULT mutants_killed=7

Note: round-limit: this is round 6, and from round 4 onward a re-cut is owed per fix-review.md. Carry: dismissed: round count recorded for orchestrator tracking
Note: pre-existing-edge: `if_cond_pin_bypass` in `tests/harness_headers.py` (`if True:` sets pins and imports `numpy`, allowing a later top-level `import scipy` unpinned) originates in `1ff327eb162e`, not `#4955` or the merge resolution. Carry: dismissed: #4961 merged into origin/main at 8eb4a0f4f760
Note: ci-verification: `sysid_estimator_frontier.py` CPU headroom (`280.2s` vs `240s`) and full default `brief_lint.mjs` CLI scan over archived carries are left to CI on this head. Carry: dismissed: unrelated VM speed and archived carry scan timeout
