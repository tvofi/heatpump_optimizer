Fix review: blocked 1db04a2340101747752d3600b8be5f239c4ef12e harness: --select executes 0 houses, ReachRecorder drops PY_START after house 0, TrackedRaw leaks items()/values(), class-constant AST gap, --nightly omits limit checks

Round 1 (pre-PR adversarial review) of `R12-OWNER-SETUP-TESTS` Part 1 (`1db04a2340101747752d3600b8be5f239c4ef12e`) over base `60032bc8ebd4111caea1bf870c59f3c9be7a737d`, body `78cfb3c7a92003139353f0ad9246d83700396ba8`, design `40810414ff427966bb50d2bd6d5de59c5a650f43`, design verdict `55079a21fbc8396a25cb22ac947e2c5f82ea24ee`.

No file under `custom_components/` is modified. `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`, and golden claim files are untouched. Merge tree against live `origin/main` (`aa618b5ad1461b66b60f3ced11609eff1dbfab0d`) is clean (`0559f4e35eea1c0d5d658d72e7689110e890341b`). Pre-D2 combi detectors (`#4942` row 6 `over_cap=1.0`, `#4938`) are expected red on `60032bc8ebd4` and are NOT blocking reasons here.

## Blocking findings (`harness`)

1. **`tests/setup_outcomes.py:1850-1866` and `.github/workflows/tests.yml:1615-1621` — `--select` never executes any selected house.**
   Approved `design.md` §5 specifies that a PR runs diff-reached houses rarest-first, then cheapest-first within 5 minutes (and without a readable artifact runs the cheapest houses covering every plant axis level). In `1db04a23`, `--select` computes `chosen`, prints `reached {reached}, run {len(chosen)}, left to the night {left}`, and returns `0` without calling `run_house` on any house — neither with a reach artifact nor in fallback mode. On this PR's own diff (`60032bc8...1db04a23`) with a stub reach map, `--select` exited `0` with `reached 0, run 0, left to the night 0` (`evidence/probes.txt`).

2. **`tests/setup_outcomes.py:1452-1475, 1881-1886` — `ReachRecorder` permanently disables `PY_START` after the first house.**
   `_on_start` returns `sys.monitoring.DISABLE`, and neither `__enter__` nor `__exit__` calls `sys.monitoring.restart_events()`. In Python `sys.monitoring`, `DISABLE` persists on code objects across `free_tool_id()` / `use_tool_id()` on tool id `2`. Running `ThermalParameters.from_config(cfg)` in two consecutive `with ReachRecorder(ROOT):` blocks returned `house0_hits= 35 house1_hits= 0` (`evidence/probes.txt`). In `--nightly`, house 0 claims every shared function and houses 1..162 miss functions already entered by earlier houses, corrupting the `setup-outcomes-reach` artifact and the PR selector's rarity counts and reach sets. (`run_self_test()` only enters `ReachRecorder` once, so it missed this.)

3. **`tests/setup_outcomes.py:228-259` — `TrackedRaw` does not override `.items()` or `.values()`.**
   `TrackedRaw` subclasses `collections.abc.Mapping` and overrides `__getitem__`, `get`, `__contains__`, `keys`, `__iter__`, and `__len__`, leaving `Mapping.items()` and `Mapping.values()` inherited. Both inherited views iterate `self` and call `self.__getitem__(k)` without calling `keys()` or incrementing `cf.in_view`. Confirmed empirically (`evidence/probes.txt`): `dict(raw)`, `{**raw}`, and `list(iter(raw))` log `[]`, whereas `list(raw.items())` logs `['unused_a', 'unused_b']` and `list(raw.values())` logs `['unused_a', 'unused_b']`. `EntryConfig` is patched with `tr_items`/`tr_values` in `_run_coordinator_cycles` (lines 863-864); `TrackedRaw` needs matching `.items()`/`.values()` overrides that guard `cf.in_view` and `cf.suppress_raw`.

4. **`tests/setup_outcomes.py:1478-1501, 1887, 1905` — `_top_level_symbol_map` drops class-level constants/attributes, and `--nightly` ignores outcome failures.**
   - `_walk` appends non-`def`/non-`class` AST nodes to `module_nodes` only `elif not prefix:`, so editing a class constant/attribute or dataclass default inside a `ClassDef` produces identical `funcs` and identical `module_nodes` (`class Foo: BAR = 1` vs `BAR = 2` -> `funcs eq: True mod eq: True class const detected: False`, `evidence/probes.txt`). Its return annotation also says `tuple[dict[str, str], bool]` while returning a 3-tuple.
   - In `--nightly`, `failed` increments only for `out["refused"] or out["form_errors"] or (out.get("twin", {}).get("confound_keys"))` (line 1887). It ignores `out["finite"] is False`, `out["over_max"] > 1e-6`, `out["over_cap"] > 1e-6`, `out["settle_src"] != "plant"`, and `cold_rerun` / `twin_res` failures. (Note: `over_max`/`over_cap` for combi `#4942`/`#4938` are tracked separately post-D2 via `KNOWN_RED` or the D2 hold, not silently dropped.)

## Non-blocking notes

- Note: selector-inputs: `diff_changed_symbols` (lines 1520-1523) skips `tests/setup_outcomes.py`, `tests/house_plant.py`, and `tests/generality_matrix.py`, even though `tests/closure.py` `setup-outcomes-reach` sets `setup_outcomes=true` for those files; `diff_changed_symbols("60032bc8ebd4111caea1bf870c59f3c9be7a737d")` returned `(False, set(), [])`. Also `tests/closure.py` `SETUP_OUTCOMES_FILES` omits `tests/harness.py`, `tests/profiles.py`, and `tests/hastub/*`, which `tools/ci/nightly_lanes.json` includes (`evidence/houses_and_ci.txt`).
- Note: tracking-flag-restore: `tr_fm` (`tests/setup_outcomes.py:851-856`) sets `tracking["on"] = True` unconditionally in `finally:` rather than restoring the prior value.
- Note: fault-hold-note3: `fault_hold.py:88` reads `cfg.heat_pump_fault_entity` via `EntryConfig.__getattribute__` before `InputReader(hass, dict(config)).read_bool(...)` at line 91, so `fault_hold.py` is not misreported unread; any future caller reading an entity key solely via `dict(config)` without attribute access would still be suppressed by `CopyFilter`.
- Note: artifact-filter: `.github/workflows/tests.yml:1608` queries `artifacts?name=setup-outcomes-reach&per_page=1` without filtering `expired == false` (fallback handles fetch failure cleanly).
- Note: note4-wood-top: `M.houses()` confirmed `i=37, 51, 93` (`hw=combi, layout=single_tank_valve, coil=True`) and `i=114` (`layout=two_tank_4way, coil=False, dropped=['flow_curve_cop_enabled', 'dhw_wood_coil_enabled']`); on `i=37, 51, 93`, the `CONF_WOOD_TANK_TOP_ENTITY` axis level is `"absent"` (`evidence/houses_and_ci.txt`).
- Note: light-seat-scope: full `python3 tests/entities.py` was skipped per light-seat dispatch adjustment; `_NS_OVERRIDES`, `_NS_LIVE`, `fast` permissions, `HPO_JOB_GRADES`, `REQUIRED_LANES`, `LANES`, `nightly_lanes.json`, `NOT_A_TEST`, and `tests/run.sh` skip parity were verified directly (`evidence/houses_and_ci.txt`).

## Verified clean areas

- Scope guard: 13 changed files, 0 under `custom_components/`, no edits to `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`, or golden claim files.
- `tests/house_plant.py`: imports `valve_store.two_zone_uas`, `valve_store.valve_ua`, `TM.DHW_WOOD_COIL_EFFECTIVENESS`, and `ThermalModel(p).dhw_draw_rates`; preserves RNG draw order (`coil` drawn last); supports `balance_mode="excess"|"equal_back"`, direct slab, and storeless `House.minute`; energy balances in `equal_back` and coil debit conserve heat.
- `tests/generality_matrix.py`: `validate_optimizer_result` checks `power_schedule + dhw_power_schedule <= max_power_kw` and DHW schedule length; `houses()` produces `houses=163`, `plants=150`, `accepted=1800`, `dropped_base_axes=['grid_fee_mode']`, `shipped_off=30`, `shipped_on=5`, `switch_axes=31`, `refused=0`, `twin_confounded=0`, `companion_clobber={'elastic_on_leg_off': 0, 'free_on_leg_off': 0}`, `grid_fee_mode_counts={'none': 123, 'entity': 20, 'rules': 20}`, `zero-on=[]`, `zero-off=[]`.
- CI/workflow wiring: `nightly.yml` top-level `contents: read` with 0 job overrides, `setup-outcomes` timeout 120, `if: always()` reach artifact upload, registered in `nightly-gate-record.needs`, `nightly_status.REQUIRED_LANES`, `nightly_gate.LANES`, and `nightly_lanes.json`; `tests.yml` top-level `contents: read`, `fast` permissions unchanged (`None`), `setup-outcomes` job-level `{contents: read, actions: read}` and `HPO_JOB_GRADES: nothing`; `NOT_A_TEST` and `tests/run.sh` skip lists match for `house_plant.py` and `setup_outcomes.py`.
- Bounded checks (`evidence/checks.txt`):
  - `house_plant.py --self-test`: `SELF-TEST passed (9 arms)`, rc=0
  - `generality_matrix.py --self-test`: `SELF-TEST passed (40 arms)`, rc=0
  - `setup_outcomes.py --self-test --allow-known-d2-red`: `EXPECTED_RED_D2 combi_4942={"rows": [{"row": 6, "p_max": 5.0, "cap_kw": 3.0, "max_tot": 4.0, "over_cap": 1.0, "over_max": -1.0, "ok": false}], "ok": false}`, `SELF-TEST passed (22 arms)`, rc=0
  - `structure.py`: `STRUCTURE RATCHET PASSED`, rc=0
  - `closure.py selftest`: `ALL 137 closure shrink pins PASSED`, rc=0
  - `policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`, rc=0
  - `ref_privacy.py guard`: rc=0
  - `tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 60032bc8ebd4`, rc=0
- Isolated predicate mutants (`evidence/mutants.txt`, 6/6 killed):
  - `gm_drop_sum_check`: rc=1 (`FAIL null control: heating+DHW sum over max caught:`)
  - `gm_drop_companion_after_loop`: rc=1 (`FAIL SWITCH_COMPANIONS applied after switch loop:`)
  - `gm_keep_grid_fee_mode_in_base`: rc=1 (`FAIL grid_fee_mode moved from base_axes to day:`)
  - `so_disable_copy_filter`: `ok=False`, `after_copies=['dhw_tank_volume', 'totally_unused_fake_key']`
  - `so_drop_module_constant_rule`: `detected=False`, `old=''`, `new=''`
  - `nightly_gate_drop_setup_outcomes`: `KeyError: 'setup-outcomes'`
