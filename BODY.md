`R12-CLASS-CLOSE-GOV` Part 2: resolves all five minor review notes carried from Part 1 (`probe/pre-class-close-gov-p1-da9e2260-local`, `049b3c2cdc44`) and lands remaining clean, non-ratchet carries from `origin/handoff/audit-r12-roster` (`b6b4b63c0a68`). Zero changes under `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json`.

Base: `refs/heads/handoff/r12-class-close-gov-p2` (`d75a64119c755c5d76f030f64e53a168663b74ed`) merged with `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`).

### Rotation and scopes sync (`D7.M9`)
- `dev/audit/config/rotation.json` (`D7.steps`) and `dev/audit/config/scopes.json` (`D7.steps`, `D7.seats.s3`): add `M9` to match step `9. **Special cases.**` in `dev/governance/dimensions/D7.md`.

### Part 1 review notes resolved (5/5)
- `tools/audit/regret_oracle.py`: guard promise slicing with `if p_start is not None and step_m is not None:` so `step_minutes=0` reaches `if step_s <= 0: raise Refuse(...)` instead of silently falling back to `costs[-1]`. Pinned for `step_minutes=0` and `step_minutes=-15` in `self_test()`.
- `tools/audit/regret_oracle.py`: merge `entry.options` over `entry.data` unconditionally (`{**(raw_entry.get("data") or {}), **(raw_entry.get("options") or {})}`) to match production (`coordinator.py`, `__init__.py`, `config_flow.py`). Pinned in `SYNTH` (`options={"heat_pump_power_entity": None}` yields `metered == 0.0`).
- `tools/audit/classes/p11_write_record.py`: add `_target_names()` and track `self.shadowed` local bindings (`Assign`, `AnnAssign` with value, `NamedExpr`, `For`/`AsyncFor`, `With`/`AsyncWith`, `ExceptHandler`) so shadowed locals are not resolved as external modules (`OUTSIDE`), and add `alias_controls()` executed under `--controls` covering `os.write`, `p = os; p.write`, and all four shadowing forms against real `Writer.send`.
- `tests/harness_headers.py`: accept keyword `name=` in `_numeric_mod_hits()` for `import_module` and `__import__`; replace the flat module-body scan in `contract_defects()` with recursive `_scan_stmts()` that steps through compound statements (`try`/`except`/`else`/`finally`, `if`/`elif`/`else`, `with`, `for`, `while`, `match`) in execution order while skipping `FunctionDef`/`AsyncFunctionDef`/`ClassDef` bodies during top-level order. Pinned in `main()` self-tests.
- `tools/audit/seat/content_guard.py`: strip trailing CR from patterns passed to `git grep -f -` in `on_main()` (deduplicating encoded bytes) so CRLF-vs-LF-main lines are also recognized as already on main. Pinned in `self_test()`.

### Additional unlanded carries landed
- Carry 22 (part 2, `probe/pre-archscore-recalibration-18e28800-local`): `tests/arch_score.py` adds `alias(Any, coord)` and `N(coord)` to `coord_footprint`'s `given` loop (holding `_imports` label merge in `common.py`) and adds a subpackage `__init__.py` re-export case to `annotated_clones` (holding `src / "__init__.py"` in `package_imports`).
- Carry 31 (`verdict/4919`): update `dev/audit/harnesses/r10_trust_relative_bundle.py` and `dev/audit/harnesses/r11_no_indoor_learners.py` to import `HOUSE_LOSS_MAX_RESIDUAL`, `HOUSE_LOSS_ALPHA`, `LEARNER_TRUST_REGION`, `house_loss_terms`, and `loss_residual_rejected` from `fabric_learning` instead of removed `coordinator` aliases. (`r10_dead_rate_limit.py` is skipped here because open PR `#4954` touches it.)
- Issue `#4632`: line-anchor `LIVE_HEADER_RE = re.compile(r"^(?:#\s*)?live-header:", re.MULTILINE)` and scan `dev/audit/harnesses/*.py` alongside `dev/audit/rounds/round*/D*/*.py` in both `_discover()` and an independently derived `declared_live()` in `tests/harness_headers.py`, ignoring prose such as `"Not a live-header harness"`.
- P1 regression fix (`tests/entities.py` `#2227` cited-program arm): restore the full path `` `dev/audit/rounds/round4/D12/units.py` `` in `dev/governance/roles/COMMON.md` (where Part 1 had abbreviated it to `D12/units.py`, dropping cited count below 2).

### Verified already landed on main (no edit needed)
- Issue `#4633`: `r10_rca_flush_dispatch.py --self-test` (`RESULT self_test planted=1 null=0`) and `r10_rca_sav_estimate.py --self-test` (`RESULT self_test planted=4 null=0`) both carry `--self-test` and pass.
- Issue `#4560`: `dev/audit/config/bugclasses.json` marks `N-dispatch-overreach` as `status="detector"`; `N-postreview-merge-red` and `N-stamp-claim-conflict` have `detector=None`.
- Carry 34 (`D7-s1-06`): `tests/arch_score.py --stored` already asserts and passes `literal_clone_copies: a declaration written twice is two copies, whatever holds the calls inside it (D7-s1-06)`.

### Remaining items already tracked on `origin/handoff/audit-r12-roster` (`R12-CLASS-CLOSE-GOV`)
No new findings are opened here. Remaining round-end items stay on `R12-CLASS-CLOSE-GOV`: owner rulings (`D7-s1-04`), open PR files (`#4945` owning `tests/debug_collect.py`, `dev/governance/dimensions/D15.md`, `dev/programme/RULINGS.md`; `#4954` owning `dev/audit/harnesses/r10_dead_rate_limit.py` and `.github/workflows/governance.yml`), production edits (`#4557` / `D14-k1-14`), archscore recalibration / budget files (`#4672`, `#4677`, `#4683`, `#4685`, `D7-s1-03`, `D9-s3-05`), `Carry 47` (`tests/structure.py` `scope_imports` for function-local `from . import m`, which risks shifting `structure_budgets.json` if dead namesakes clear), `M9-3` (needs dated counter in bundle or design decision), `Carry 21`/`33`/`43`/`45`/`46`, `#3369`, `#3758`, `#4639`, `#4645`, final `tools/audit/classes/ratchet.py == 0` sweep, and class issue closures (`#4730`-`#4759`, `#3746`-`#3787`, `#4633`, `#4560`).

## Approval

Pending owner approving review (`@tvofi`) before merge for the 14 policy files under `dev/governance/` (plus `dev/audit/README.md`) carried from Part 1 (`da9e22602b`) plus the `dev/governance/roles/COMMON.md` `#2227` citation restoration; zero `policy_budgets.json` or `structure_budgets.json` caps are raised.

## Head

`904e92313676d08f1d5ecfae2895020816a13ec8`

## Mutation proof

- `node tools/policy/check-wave-script.mjs`: `329 passed, 0 failed` (`D7.M9` matches `dev/governance/dimensions/D7.md` step 9 and `dev/audit/config/rotation.json`).
- `python3 -I tools/audit/check_scopes.py --repo .`: `ok D7 mode=cells seats=4 universe=145`, `ok coverage tracked=23749 in_universe=2178 excluded=21571 unclassified=0`, `ok harness citations`.
- `python3 -I tools/audit/seat/content_guard.py --self-test < /dev/null`: `SELF-TEST PASS` (includes `PASS unchanged CRLF line on main is not charged again`, `PASS CRLF copy of unchanged LF line on main is not charged again`, and `PASS NUL-bearing matching line fails closed with path, not unreadable git grep`).
- `python3 tools/audit/classes/p11_write_record.py --controls`: `p11_write_record alias_controls: 7 checks, 0 failed` (covers `Writer.send`, `os.write`, `p = os; p.write`, `for`, `with`, annotated assign, and walrus shadowing) and `RESULT controls_classes=1 failed=0`; real-package scan unchanged at `RESULT seams=25`, `RESULT flagged=20` (same as `da9e22602b`).
- `PYTHONPATH=tests/hastub python3 -u tools/audit/regret_oracle.py --self-test`: `SELF-TEST passed (83 arms)` (adds `options={"heat_pump_power_entity": None}` -> `metered=0.0`, `step_minutes=0` -> `Refuse`, `step_minutes=-15` -> `Refuse`).
- `tests/harness_headers.py` unit assertions and `contract_scan(None, LEGACY_CONTRACT_EXEMPT, Path('.'))`: `[]` (`0` defects); `declared_live()` and `_discover()` agree and ignore prose `"Not a live-header harness"`.
- `PYTHONPATH=tests/hastub python3 -u tests/arch_score.py --stored`: `ALL 431 ARCHITECTURE SCORE CHECKS PASSED` (includes the added `alias`/`NewType` and subpackage `__init__.py` re-export checks).
- `python3 -m py_compile dev/audit/harnesses/r10_trust_relative_bundle.py dev/audit/harnesses/r11_no_indoor_learners.py` and `fabric_learning` symbol check: passed.
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes`.
- `node tools/policy/policy_lint.mjs --budgets`: passed (`0` cap raises).
- `node tools/policy/brief_lint.mjs`: `TOTAL: 0 error(s) across 43 file(s)`.
- `python3 -I tools/audit/seat/selftest_wiring.py --check`: `183 self-testing, 183 wired, 0 unwired`, `0 index gap(s)`.
- `python3 -I tools/policy/agreement_py.py --out ...` and `node tools/policy/agreement.mjs --py-json ...`: `RESULT divergent=0 unregistered=0 dead=0 refused=0`, `AGREEMENT ok` (`29 closure file(s), 29 covered by the wave-script restore list, 0 missing`).
- `PYTHONPATH=tests/hastub python3 -u tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `PYTHONPATH=tests/hastub python3 -u tests/entities.py`: ran through line 45389 (`derive_closures.sh`) before stopping under 4-core shared-host contention (load avg 6.2–14.8 from concurrent `score.py --diff` and `stress.py` runs); caught the P1 `#2227` `COMMON.md` regression (restored and re-verified directly: both `dev/audit/rounds/round4/D11/dora_keys.py` and `dev/audit/rounds/round4/D12/units.py` cited and compile cleanly; zero other real failures through line 45389).
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`.
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: `38 file(s) with a push site, 14 guarded, 400 line(s) added since 5058e9d1086f judged, 0 refused`.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 5058e9d1086f (a data-file read is not seen)`.
- `git merge-tree --write-tree origin/main HEAD`: `ea68376da514a1ac621a593e1948d6c6c3fef43e` (clean).

## Null control

- Before this fix (`d75a64119c`): `node tools/policy/check-wave-script.mjs` exited non-zero at `328 passed, 1 failed` (`rotation.json D7 lacks D7.M9, which the brief numbers`).
- Before Part 2 (`da9e22602b`): `regret_oracle.read_bundle` returned `20.0` instead of raising `Refuse` on `step_minutes=0` and kept `data`'s power sensor when `options` set it to `None`; `content_guard.on_main` returned `set()` (unexcused) for a CRLF copy of an LF line on main; `harness_headers.contract_defects` returned `()` for `import_module(name='numpy')` before pins and `('pin',)` for pins inside `try:` before `import numpy` and for `try: def _helper(): import numpy` before top-level pins; `p11_write_record.py` had no `--self-test` and treated `for`/`with`/`AnnAssign`/`NamedExpr` bindings named after an external module as `OUTSIDE`; `r10_trust_relative_bundle.py` and `r11_no_indoor_learners.py` imported removed symbols from `coordinator`; `harness_headers._discover()` skipped `dev/audit/harnesses/*.py` and used substring matching for `live-header`.
- On `custom_components/heatpump_optimizer`, `p11_write_record.py` matches `da9e22602b` identically (`RESULT seams=25`, `RESULT flagged=20`).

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
Third-party: none
