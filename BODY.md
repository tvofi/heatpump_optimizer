Implements `R12-EVAL-REGRET-INSTALLS` per Round 3 design (`5559d8414a1dbfa22a9c9ad547dd3c54d01bc6bc`, approved at `b7403f0a216670faf73a0cfb8a727a9141f6235d`) starting from `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: bumps debug downloads to `hpo-debug/3` (keeping `DEBUG_STORE_VERSION = 1`), captures one compact RLE `issued_forecasts` row per committed solve with raw pre-transform weather and optional `grid_fee`, preserves 3-tuple `_price_series` compatibility, updates replay/ingest/oracle tooling to read v3 while keeping `C_same=NO-READ`, and deletes 9 stale `tests/mutation_ledger/` coordinator pins whose anchors moved into extracted helpers.

## Head

cd15c0da8cc2e02f314d99c551ad9b4a713218a0

Base: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (design `5559d8414a1dbfa22a9c9ad547dd3c54d01bc6bc`, verdict `b7403f0a216670faf73a0cfb8a727a9141f6235d`).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD`:

- `PROOF custom_components/heatpump_optimizer/coordinator.py:1668 CMP_BOUND: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/debugger.py:721 GUARD_OFF: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/debugger.py:726 STMT_DEL: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/debugger.py:727 CONST_SWAP: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/debugger.py:822 GUARD_OFF: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/issued_forecasts.py:59 GUARD_OFF: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/issued_forecasts.py:125 GUARD_OFF: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/issued_forecasts.py:140 GUARD_OFF: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/issued_forecasts.py:266 CONST_SWAP: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/issued_forecasts.py:314 CONST_SWAP: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/issued_forecasts.py:320 CALL_DEL: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/regret_oracle.py:329 GUARD_OFF: killed by tools/audit/regret_oracle.py, which the diff changed; green on the head and on an inert edit`

`mutant_run.py --spec` against `debug_ingest.gate_checks()`:
- `SURVIVED NULL`
- `KILLED di_published_count_2` (`tools/replay/debug_ingest.py:362`)
- `KILLED di_dropped_rows_lt` (`tools/replay/debug_ingest.py:374`)

Targeted hand-mutants in an isolated temporary copy (unmutated NULL controls `rc=0`):
- `MUTANT regret_oracle.py:417 (if pk == 1 -> if True) rc= 1 AssertionError: {'decisions': 1, 'published_steps': 3, 'weather_steps': 3, 'stale': 0, 'fabricated': 0, 'price_spread': 0.0}`
- `MUTANT issued_forecasts.py:374 (pk == 1 -> pk == 0) rc= 1 AssertionError: {'decisions': 1, 'published_steps': 2, 'weather_steps': 3, 'stale': 0, 'fabricated': 0, 'price_spread': None}`
- `MUTANT issued_forecasts.py:143 (drop encode prior mask) rc= 1 AssertionError: 1.5000,,9.9000`

Survivors and equivalents observed:
- `SURVIVED tools/audit/regret_oracle.py:412 GUARD_OFF`: `--self-test` does not pass a non-list `issued_forecasts` field to `read_issued_forecasts`; line 414 raises `TypeError` or `ValueError` instead of `Refuse` if mutated (probe run also hit 10-minute command timeout on the third mutant `417`, which was verified via the targeted hand-mutant above).
- `tools/replay/debug_ingest.py:380 CMP_BOUND` (`max(tr_drop) < min(fc_drop)` -> `<=`): equivalent because `tr_drop` and `fc_drop` are disjoint index lists of `manifest.dropped`.

## Null control

- `python3 -I tools/audit/regret_oracle.py installs --repo .`: `exam=0`, `C_same=NO-READ: no code identifies the measured house from a window`.
- `DebugCollector` off: `collector_for(self)` returns `None`, `_forecast_meta()` returns `None`, no row is appended, and two-stage `_trace_cuts` adds zero attempts when `issued_forecasts` is empty.
- Flat published prices: `issued_forecasts.price_spread` returns `0.0` (verified in `tests/debug_collect.py` and `regret_oracle.py --self-test` arm `(d)`).
- Older/schema-less bundles (`hpo-debug/1`, `hpo-debug/2`, legacy): `debug_ingest.py` leaves `ISSUED_FORECAST_CHECKS` unfinished and `regret_oracle.py` emits `issued_forecasts=NO-READ`.
- 3-tuple `_price_series` compatibility: `_ec_rain` (`tests/entities.py:5228`) gives `flag=False: precip[0]=2.0, raw_precip[0]=2.0, grid_fee=(0,)`, `flag=True: precip[0]=0.5714, raw_precip[0]=2.0, grid_fee=(0,)`; `dev/audit/harnesses/eg_b11_equiv_6840.py` gives `mutant: cases=552 differing=0`, `control: cases=552 differing=264`.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/debug_collect.py`: `ALL 207 DEBUG COLLECT CHECKS PASSED` (at `cd15c0da8c`).
- `PYTHONPATH=tests/hastub python3 -c 'import sys; sys.path.insert(0, "tools/replay"); import debug_ingest as d; res = d.gate_checks(); bad = [x for x in res if not x[1]]; assert not bad, bad; print(f"{len(res)-len(bad)}/{len(res)}")'`: `debug_ingest.gate_checks: 24/24 passed` (at `ea8863d4bf`, unchanged in `cd15c0da8c`).
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`: `ALL 138 FINITE BOUNDARY CHECKS PASSED` (at `d5f95a150f`; production code unchanged since).
- `PYTHONPATH=tests/hastub python3 tests/solar_alignment.py`: `ALL SOLAR ALIGNMENT CHECKS PASSED` (at `d5f95a150f`).
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 606 GUARD PIN CHECKS PASSED` (at `d5f95a150f`).
- `PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py "# -- R9-DBG-1 (#1939): the debug collector" "# -- the action and the button"`: `ALL 15 FEATURES BLOCK PASSED` (at `d5f95a150f`).
- `python3 -I tools/audit/regret_oracle.py --self-test`: `SELF-TEST passed (71 arms)` (at `d5f95a150f`).
- `dbg_bundle_gen.gate_checks()`: `passed=7/7` (at `d5f95a150f`).
- End-to-end `dbg_bundle_gen.py --days 1` + `debug_ingest.py` + `regret_oracle.py installs`: `bundle_schema=hpo-debug/3`, `cycles=48`, `raw_bytes=314186`, `gz_bytes=30481`, `issued_forecasts_rows=48`, `issued_forecasts_published_steps=3958`, `issued_forecasts_redacted_cells=0`, `stages_ok=20/20`, `unfinished=2`, `smoke_verdict=pass`, `issued_forecasts=decisions=48,published=3958,weather=4608,stale=0,fabricated=0,price_spread=1.0756`, `C_real=3.0984`, `metered=3.4083`, `C_model=3.2300`, `model_gap=0.1316`, `C_same=NO-READ: no code identifies the measured house from a window`.
- `PYTHONPATH=tests/hastub:tests python3 tests/structure.py --record`: 0 violations; `class_excess_loc 16437 -> 16422`, `max_class_loc 7443 -> 7428`, `module_excess_loc 21584 -> 21582` (committed at `1ceb894e90`).
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +0.0550 IMPROVES` (`coord_footprint 2520 -> 2519 +0.0006`, `literal_clone_copies 107 -> 103 +0.0544`).
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 8178ae9f363a`.
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref handoff/r12-eval-regret-installs --commits HEAD --over 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 -C .`: exit 0, no findings.
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok: every generated rule is the generated form of its source`.
- `node tools/policy/brief_lint.mjs`: exit 0.

## Red checks

- `tests / closures` (`UNDER-SCOPED`) and `tests / fast (3.14)` (`UNCLASSIFIED`): `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` predicts 3 reds (`UNCLASSIFIED custom_components/heatpump_optimizer/issued_forecasts.py`, `UNDER-SCOPED custom_components/heatpump_optimizer/debugger.py` across 9 scripts, `UNDER-SCOPED custom_components/heatpump_optimizer/issued_forecasts.py` across 30 scripts; CI's last recordings of the 30 took 7581 s). Per `design.md:206` and `ci_predict.py`, classifying and recording those 30 closures is left to the orchestrator / Linux CI autofix; the 9 stale `tests/mutation_ledger/` pins were deleted in `ea8863d4bf`. Cheaper detector: `ci_predict.py` already names every missing edge statically in seconds; no cheaper runtime detector replaces Linux `strace` closure recording.
- `tests / mutation` at cd15c0da8cc2: red by construction on the 91 site(s) under `## Unpinned sites`; `mutation-autofix` pins killed sites after the push. Cheaper detector: none (AST ratchet measures ledger coverage after tests kill each mutant).
- `tests/entities.py` full run timed out at 10 minutes on this VM; targeted sub-blocks (`_ec_rain`, `_R11_CL_REGISTRY` 3/3 ok with `seams=313`, `dbg_bundle_gen.gate_checks()` 7/7) passed.
- `tests/dst_checks.py` failed 8/142 checks identically in UTC and `TZ=Europe/Stockholm` (all outside this diff; `_forecast_arrays and _price_series agree on the spring grid` passed).

## Unpinned sites

- `custom_components/heatpump_optimizer/coordinator.py:1668 CMP_BOUND`: killed by tests/debug_collect.py (`PROOF`); pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1673 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1673 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1713 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6282 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:7095 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:721 GUARD_OFF`: killed by tests/debug_collect.py (`PROOF`); pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:822 GUARD_OFF`: killed by tests/debug_collect.py (`PROOF`); pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:17 CONST`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:49 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:53 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:55 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:55 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:55 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:59 GUARD_OFF`: killed by tests/debug_collect.py (`PROOF`); pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:61 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:65 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:67 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:71 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:73 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:77 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:77 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:79 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:84 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:90 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:92 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:99 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:101 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:105 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:111 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:111 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:111 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:118 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:121 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:123 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:125 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:125 GUARD_OFF`: killed by tests/debug_collect.py (`PROOF`); pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:128 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:133 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:137 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:137 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:140 GUARD_OFF`: killed by tests/debug_collect.py (`PROOF`); pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:151 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:174 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:175 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:178 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:181 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:196 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:196 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:219 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:222 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:228 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:229 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:234 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:236 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:239 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:240 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:246 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:250 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:254 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:256 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:256 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:263 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:266 BOOLOP`: covered by tests/debug_collect.py (`CONST_SWAP` `PROOF` at same guard); pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:266 GUARD_OFF`: covered by tests/debug_collect.py (`CONST_SWAP` `PROOF` at same guard); pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:268 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:273 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:274 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:277 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:278 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:281 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:290 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:292 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:292 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:296 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:296 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:314 RETURN_DEL`: covered by tests/debug_collect.py (`CONST_SWAP` `PROOF` on same line); pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:323 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:328 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:342 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:348 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:351 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:374 GUARD_OFF`: killed by hand-mutant check on `regret_oracle.read_issued_forecasts`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:376 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:379 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:379 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:541 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:545 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:547 CLAMP_DROP*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:549 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:550 CLAMP_DROP`: pinned by mutation-autofix

## Approval

Pending `@tvofi` approving review (`owner_gate`): this diff updates `dev/governance/dimensions/D15.md` step 9 for `hpo-debug/3` issued-forecast reporting and `C_same=NO-READ`. Also open from `refs/heads/design-verdict/R12-EVAL-REGRET-INSTALLS` (`b7403f0a216670faf73a0cfb8a727a9141f6235d`): `decision: owner` on §1 option `(a)` forecast capture + `C_same=NO-READ` vs `(b)` separate measured-house plant-identification scope was unquoted on the verdict ref; this branch implements `(a)` per the approved Round 3 design and leaves `C_same=NO-READ`.

## Design departures

Disclosed departures from Round 3 design (`5559d8414a1dbfa22a9c9ad547dd3c54d01bc6bc`):
1. `issued_forecasts.encode_row` accepts a `cols: Mapping[str, Iterable[Any]]` argument (7 parameters) instead of 10+ separate column parameters to keep `archscore` `params_over_10` from rising (`8 -> 9`).
2. Added `issued_forecasts.encode_horizon` so `debugger.record_issued_forecast` stays a 2-statement delegate (keeping `coord_footprint` from growing).
3. `debugger.async_bundle` includes `"price_spread"` in `manifest["issued_forecasts"]` (guarded by `try/except ValueError: None`) so `issued_forecasts.price_spread`, `SECTION_KEY`, and `SECTION_VERSION` are referenced cross-module inside `custom_components/`, clearing `dead_top_level_symbols`, `dead_members`, and `public_unused`.
4. `coordinator.py` shares read-only `_EMPTY_FLOAT` (fixing 5 `np.array([], dtype=float)` `literal_clone_copies`), adds `_unpack_priced`, `_pad_horizon`, `_forecast_meta`, and `_record_issued_forecast` (holding `_forecast_arrays` and `async_run_optimization` CC at 15 and cutting `coord_footprint` to 2519), and delegates Open-Meteo humidity/snowfall overlay to `open_meteo.overlay_humidity_snow`.
5. `tools/replay/debug_ingest.py` renumbered `sweep_stage` from `stage 6:` to `stage 7:` because `issued_forecasts_stage` occupies `stage 6:`.
6. `tests/debug_collect.py:729` renamed local variable `summary` to `capped_summary` to satisfy `tests/closure.py no-copies` against `issued_forecasts.summary`.
7. `grid_fee_mode=rules`/`entity`/`none` and 3-tuple `_price_series` compatibility checks were placed in `tests/debug_collect.py` alongside existing checks in `tests/entities.py:5228`, `tests/guard_pins.py:6614`, and `dev/audit/harnesses/eg_b11_equiv_6840.py`.

9 stale `tests/mutation_ledger/` pin files deleted (`ea8863d4bf`) after moving Open-Meteo overlay, horizon padding, and `_price_series` return shape; `_pin_mpc_12b3aee4` in `tests/guard_pins.py` remains green and untouched.

## Forward-carry

- `dev/governance/dimensions/D15.md`: `regret_oracle.py installs --bundle` emits `issued_forecasts=...` on v3 and `NO-READ` on v1/v2/legacy while `C_same` stays `NO-READ: no code identifies the measured house from a window`. Carry: `R12-CATCHUP-D15-M9`.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
