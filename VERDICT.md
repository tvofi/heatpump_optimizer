Fix review: merge c3e972abb0256eb7be1ca09b3f4205ed38729bbd

bus-nonce: 3de6597d07593d66de2a157d553ad13f

Round: 1 (0 prior reviews, 0 comments, 3 commits; PR #4304 `fix/r11-docs-screenshots` -> `main`, `OPEN`, `MERGEABLE`).

## Mergeability, Scope, and Live CI

- Head verified unchanged on GitHub at `c3e972abb0256eb7be1ca09b3f4205ed38729bbd` (merge base with `origin/main` `3a8d14d2e8491715a8117198428017d6e0f8b177`; `origin/main` at `1e98006662ec5ac48051aeb9899efa2f28e9bb51`).
- `git merge-tree --write-tree origin/main c3e972abb0256eb7be1ca09b3f4205ed38729bbd` -> tree `f371de95a1d706a9480ae3e9d6ffb59c1fab70e0`, rc 0 (clean merge, zero conflicts).
- Three-dot diff modifies 12 files (`dev/audit/config/supported_installs.json`, `dev/programme/delivery/4304.md`, `docs/configuration.md`, six `docs/img/setup/*.png` files, `docs/index.html`, `docs/setup.md`, `tools/audit/enumerate.py`). Zero `custom_components/` files modified; `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are untouched (`0` diff files).
- Live check-runs at `c3e972abb0256eb7be1ca09b3f4205ed38729bbd`: `gate` (`152099657440`), `pr-contract / pr-contract`, `tests / fast (3.14, 1-4/4)`, `tests / browser`, `tests / closures`, `tests / coverage`, `tests / coverage-ratchet`, `tests / lane-proofs`, `tests / mutation`, `governance / instrument-self-tests`, `governance / policy-docs`, `tests / briefs`, `arch-score / arch-score`, `budget-raise-gate / budget-raise-gate`, `hassfest / hassfest`, `validate / validate-hacs` all `completed/success`. Only red check is `tests / nightly-status` (`completed/failure`), which `merge_train.py` classifies as non-blocking (`reds: tests / nightly-status=introduced`).
- `python3 -I tools/audit/seat/merge_train.py classify c3e972abb0256eb7be1ca09b3f4205ed38729bbd --repo tvofi/heatpump_optimizer --pr 4304 --stage verdict` -> `GREEN c3e972abb0256eb7be1ca09b3f4205ed38729bbd pending: none red: none stage: verdict ready cause: none reds: tests / nightly-status=introduced` (rc 0).

## Adversarial Audit of Carries and Screenshots

- **Carry 0 (`75f36180`) and Carry 3 (`1af37daf`)**: Verified `k6` gate kind in `tools/audit/enumerate.py` (`674-688`) and `buffer-room-sensor` row in `dev/audit/config/supported_installs.json` (`ThermalParameters.buffer_room_current is not None` via `coordinator._live_sensor_fields`, `also_needs: CONF_BUFFER_ROOM_TEMP_ENTITY`). Empty-M refusal (`call="buffer_room_temp"`) and `0.0` C non-None truthiness (`(True, False, False)`) pass in `si_self_test` (`1236-1250`).
- **Carry 1 (`6dd5011d`) and Carry 2 (`296550d7`, `eee44c8d`)**: Verified against `origin/main` production modules (`thermal_model.py`, `entry_config.py`, `config_flow.py`, `battery.py`, `dhw_learning.py`, `fabric_learning.py`, `optimizer.py`, `sysid.py`) that no production predicate gates tank standing loss on `needs hot-water tank or buffer tank`. Dismissal (`#4304 body item 5fd2ff8e`) accepted by `python3 -I tools/audit/carry_audit.py pr 4304`: `CARRY-AUDIT #4304: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)` (rc 0).
- **Carry 4 (`820e3ccc`), Carry 6 (`d28e5b31`), Carry 8 (`aa2cdb8b`), Carry 9 (`f33071ff`)**: Confirmed all seven previously `"planned"` groups merged on `origin/main`, `wood_fuel.saving_includes_wood` remains live, all 8 `"planned"` markers removed, all 4 `objective.json` axes (`dhw`, `wood`, `cooling`, `rooms`) retained in `dev/audit/config/supported_installs.json`, and `docs/setup.md`'s `<!-- begin supported-installs ... -->` block is byte-identical (`d12_installs_byte_identical_with_markers: True`) to `python3 -I tools/audit/enumerate.py d12-installs --markdown`.
- **Carry 5 (`452440fb`)**: Confirmed `config_flow.py` (`2462-2467`, `3831-3835`), `modbus_prefill.py` (`246-255`), and `translations/en.json` (`368-369`, `1780`) match `docs/configuration.md` (`Flow temperature` requires mixing valve and two zones; `Indoor temperature` does not require two zones; stale setup `After saving` row removed).
- **Carry 7 (`D5-s1-01..04`) and Carry 10 (`58541d80`)**: Confirmed `docs/configuration.md:1616` (`top or bottom`), `docs/setup.md:212`, `README.md:249-304`, and `docs/how-it-works.md:795-800` match production; confirmed `config_flow.py:1571-1611` has 10 `_TOP` options pages plus `advanced` (`docs/setup.md:182` `"ten"`), and `03-menu.png` depicts `config.step.finish_setup`.
- **Non-card screenshots & `docs/index.html`**: Visually inspected `docs/img/setup/01`..`08.png` and `docs/img/readme/*.png`; `01`..`08.png` match `translations/en.json` and `topology.render_text_summary` (`08-setup-overview.png`: `"System water: 500 L"` / `"- System water temperature: not configured"`; `06-prefill-result.png`: 6 fields without `After saving`; `01-first-screen.png`: `"setup"`). `docs/index.html` height attributes (`04-quick-setup.png` `1360x3578`, `08-setup-overview.png` `1360x1848`) match PNG headers (`doc_claims.py` `#2298`). `docs/img/model/hydronic-{coil,single-buffer,two-tank}.svg` match `tests/setup_qa_render.mjs` XML body after `</style>` whitespace-normalized (`whitespace_normalized_body_equal: True`, `.invalid` unused in all three SVGs).

## Mutation Verification

- Ran `python3 -I tools/audit/seat/mutant_run.py --diff <merge-base>...HEAD --cmd "python3 -I tools/audit/enumerate.py --self-test --production"`:
  - 18 of 19 mutants killed (all 11 production/gate mutants in `tools/audit/enumerate.py` `58`, `674`, `675`, `676`, `680`, `683`, `684`, `685`, `686`, `687`, `688` plus 7 self-test mutants `1242`..`1247` and `1250`).
  - 1 survivor: `tools/audit/enumerate.py:1248 STMT_DEL  pass`, which deletes the `arm(...)` assertion statement itself inside `si_self_test` (non-production self-test code, not `si_gate`).
- Probed all 18 killed mutants via `mutant_run.py --probe --diff <merge-base>...HEAD --cmd "python3 -I tools/audit/enumerate.py --self-test --production"`: all 18 returned `PROOF` (green on HEAD and on an inert comment edit); `1248 STMT_DEL` returned `SURVIVED`.

## Targeted Verification Results

- `python3 -I tools/audit/enumerate.py --self-test` -> `SELF-TEST passed (167 arms)`, rc 0.
- `python3 -I tools/audit/enumerate.py --self-test --production` -> `SELF-TEST passed (63 arms)`, rc 0.
- `python3 -I tools/audit/enumerate.py d12-installs --markdown` -> rc 0, byte-identical to `docs/setup.md` block.
- `python3 -I tools/audit/enumerate.py d12-installs` -> rc 0 (200 lines).
- `PYTHONPATH=tests:tests/hastub python3 tests/doc_claims.py` -> `ALL 473 checks PASSED`, rc 0.
- `node tests/md_tables.mjs` -> `RESULT doc_files_checked=8 count`, `doc_swallowed_prose_lines=0 count`, `doc_orphaned_table_rows=0 count`, `doc_misrendered_lines=0 count`, rc 0.
- `node tools/site/build_docs.mjs` -> `pages 9, pageLinks 73, anchors 105, githubLinks 13, images 39, badges 5, external 31, mermaid 6, redirects 1`, `RESULT: PASS`, rc 0.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D5/s1/page_names.py` -> `RESULT missing_pages=0 pages`, rc 0.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D5/s1/fee_refusal.py` -> `RESULT refused_rules=3 rules`, rc 0.
- `python3 -I tests/structure.py` -> `STRUCTURE RATCHET PASSED` (`class_excess_loc=16592`, `coordinator_attrs=133`, `seam_cut_total=415`, `dead_methods=0`), rc 0.
- `python3 -I tests/comment_ratchet.py` -> `RESULT base=3a8d14d2e849 files=229 long_units_base=2261 long_units_head=2261`, `comment_ratchet: OK`, rc 0.
- `node tools/policy/policy_lint.mjs` -> `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 96 error(s) hold 281 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/`, rc 0.
- `node tools/policy/brief_lint.mjs` -> `TOTAL: 0 error(s) across 43 file(s)`, rc 0.
- `python3 -I tools/audit/archscore/score.py --diff origin/main` -> `Architecture score: dS +0.0000 NULL`, rc 0.
- `python3 -I tools/pr/ci_predict.py --base origin/main` -> `CI PREDICT: no closures, fast, governance or instrument red predicted against 3a8d14d2e849 (a data-file read is not seen)`, rc 0.
- `python3 -I tools/audit/carry_audit.py pr 4304` -> `CARRY-AUDIT #4304: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)`, rc 0.
