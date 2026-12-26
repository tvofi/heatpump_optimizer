Fix review: merge 66f336f9936f996d850bf04a73f82d111ad86639
pending-ci: gate

Part 1 of R12-OWNER-EMITTER-CONDUCTANCE, round 2 fix review: delta from `2cfa042c3a9c90bed268f540a48a3fa110d12255` to `66f336f9936f996d850bf04a73f82d111ad86639` (9 files, 30 insertions, 12 deletions; commits `0d5af2a3fa` and `66f336f993`). Base: `4fe49cec1b177c99a1ce6b30aefd8552b31e5b49`, which merges cleanly with `origin/main` (`0bba75592750000e6ef6c349aba9be5db8cb853a`; `git merge-tree --write-tree` exits 0 with ledger/closure auto-resolution). Paths are under `custom_components/heatpump_optimizer/` unless they start with `tests/` or `dev/`. Role contract diff against `origin/main` (`dev/governance/roles/`) is empty.

## Prior blocking finding

**Resolved.** Round 1 (`78788b96`) blocked because `valve_flow_written` was `True` in a one-zone house with a stored `mixing_valve_write_target_kind: flow`, where `coordinator.py` `_command_valve_target` refuses to write the valve.

- **One shared predicate, no new rule.** `mixing_valve.flow_needs_two_zone(kind, two_zone)` (`return kind == WRITE_TARGET_FLOW and not two_zone`) is the coordinator's existing refusal condition moved into `mixing_valve.py`. Both `coordinator.py:6888` (`_command_valve_target`) and `emitters.py:118` (`emitter_setup`) call it; `thermal_model.py:1153` passes `values["two_zone_enabled"]` (from `two_zone_from_config(config)`). No new rule, threshold or constant is added. `emitters.py:115` checks `CONF_MIXING_VALVE_MODE == MODE_SMART_WRITE` (which matches `thermal_model.py:1120-1121` because `MODE_SMART_WRITE` is in `mixing_valve.MODES`), and both callers read `mixing_valve_write_entity` / `mixing_valve_write_target_kind` from `EntryConfig.from_mapping`. `EmitterEvidence.load` calls `self._hold_ends(p)`, so switching `two_zone_mode` from `on` to `off` discards stored two-zone evidence.
- **Entry and options-flow checks (own runner).** 13 `ThermalParameters.from_config` cases across `two_zone_mode` (`off`, `on`, `auto`, unknown), zone-key presence, valve modes, entity absence, and `indoor`/`flow` targets all matched expectations, plus all 10 `(kind, two_zone)` predicate pairs. Reproducing round 1's options-flow save (`async_step_thermal_model_zones` with `two_zone_mode: off` on an entry holding `smart_write`, `number.valve`, `flow`, and two-zone keys): `two_zone_enabled=False, valve_flow_written=False` (null with `on`: both `True`).
- **One-zone flow house matches today.**
  - **Hex bit-equality (own runner):** For `one_rad_mid_trv19`, `one_rad_mid_trv17`, and `one_floor_trv17_all`, comparing `manual` against `smart_write` + `number.valve` + `flow` + `two_zone_mode: off` (with `valve_flow_written=False` proven from `from_config`): `valve_ua`, `flow_target_for_indoor(21.0, t)` and `curve_flow_temp(t)` at `-20, -5, 10` degC, and a 24 h 15-min `simulate_trajectory` match to the bit. At `emitter_evidence=1.0`, flows still match `manual`; forcing `valve_flow_written=True` wrongly caps `one_rad_mid_trv19` and `one_rad_mid_trv17` from `(65.21, 48.58, 31.96)` down to `(55.19, 45.0, 31.96)`.
  - **Followed plant at 30 min (product default, `DEFAULT_OPTIMIZATION_INTERVAL=30`) and 2 h (form's longest, `config_flow.py:1823`):** `one_rad_mid_trv19` with `mode=smart_write`, `number.valve`, `flow`, `two_zone_mode=off` (`from_config_two=False`, `from_config_vfw=False`, `p0_vfw=False`), 72 h, 15-min step, `start=0`, exact `r12_emitter_rows.py` plant (checkpointed wrapper; note `r12_emitter_rows.py:124` hardcodes `valve_flow_written`):

    | Replan interval | Arm | Hours | Position | Moved | Windows | Reason | Most follow | Number | Bill | Under 20 C, Kh | Starts |
    |---|---|---|---|---|---|---|---|---|---|---|---|
    | 30 min | evidence (head) | 72 | 0.0 | - | 62 | `store_not_the_limit` | 0.20 (0.202) | 14462.47 | 153.98 | 62.84 | 4 |
    | 120 min | evidence (head) | 72 | 0.0 | - | 62 | `store_not_the_limit` | 0.15 (0.145) | 14457.09 | 159.42 | 62.81 | 2 |
    | 120 min | `valve_flow_written=True` (pre-fix control, paused at `s=136/288`) | 34 | 1.0 | 8.0 h | 27 | `moved` | 0.00 | - | - | - | - |

    Because `position` stayed `0.0` at every step of both 72 h runs (including the settled periodic cycles on days 2-3, where `Tb` cycled 42.16-65.26 degC at 30 min and 44.78-67.11 degC at 120 min against the TRV-adjusted plant curve of 43.19-50.82 degC), both runs execute identically to `today` at every step. The pre-fix perturbation control at 120 min jumped to `position=1.0` at `h=8.00` (`win=3`) and diverged in `Tb` by 0.8-5.1 K through `h=32` (e.g. `h=10: 54.94 -> 52.10`, `h=14: 55.16 -> 58.23`, `h=22: 45.70 -> 50.80`, `h=32: 62.41 -> 59.21`).
- **Mutation proof (own isolated overlay runner, module `__file__` asserted inside overlay for all 4 changed modules).** All 14 targeted delta mutants were killed by the repository's own unmodified checks (`tests/features_model.py` lines 11843-12021 slice and `tests/features_actuation.py` `_r4409_gates`), while `clean` and `comment_only` controls survived (`fm_rc=0`, `fa_ok=True`, `tzf_ok=True`):
  - `mixing_valve.py:80`: `BOOLOP` (`or`), `RETURN_DEL` (`pass`), `return False`, `return True` killed by both slices; drop `not two_zone` killed by `features_model` slice; drop `kind == WRITE_TARGET_FLOW` killed by `_r4409_gates`.
  - `coordinator.py:6888`: guard `False`, guard `True`, and inverted `not params.two_zone_enabled` all killed by `_r4409_gates`.
  - `emitters.py:117-118`: dropped predicate, dropped `not`, and dropped `WRITE_TARGET_FLOW` check all killed by `features_model` slice.
  - `thermal_model.py:1153`: passing `True` and passing `False` instead of `values["two_zone_enabled"]` both killed by `features_model` slice.
  - Mutation ledger delta replaces `coordinator.py:HeatPumpOptimizerCoordinator._command_valve_target.BOOLOP.d4649e70.json` with `mixing_valve.py:flow_needs_two_zone.BOOLOP.7431f72e.json` and `mixing_valve.py:flow_needs_two_zone.RETURN_DEL.7431f72e.json`.

## Other checks run at this head

| Check | Result |
|---|---|
| `tests/guard_pins.py` (full) | `ALL 656 GUARD PIN CHECKS PASSED` (rc=0) |
| `dev/audit/harnesses/r12_emitter_coverage.py --repo .` | `RESULT levels=236 unplaced=0 unit=count` (rc=0) |
| `tests/generality_matrix.py` | `RESULT generality_matrix rows=73 passed=73 failed=0 accepted=13 expected_refused=60 levels=236/236 pairs=27477/27477 missing_levels=0 missing_pairs=0` (rc=0) |
| `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/`, claim files vs merge base `4fe49cec` | untouched (0 lines diff) |
| `tests/structure_budgets.json` delta (`2cfa042c..66f336f9`) | untouched |
| `refs/heads/handoff/r12-owner-emitter-conductance-p1` before publish | unchanged at `66f336f9936f996d850bf04a73f82d111ad86639` |

## Notes, not blocking

- Note: figure: `BODY.md` line 129 still reads "Ten equivalent mutants in nine files under `tests/mutation_ledger/survivor_triage/`"; the diff against merge base adds 9 files holding 9 mutants (2 `TYPE_CHECKING` guards, 1 `_stand` `return False`, 1 `best > self.index`, 1 `hourly_changes` clip, 4 position-0 boundary checks).
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- Note: matrix: `dev/audit/harnesses/r12_emitter_coverage.py` line 276 documents the `two_zone_mode=off` + stored `flow` pair by citing `tests/features_model.py` rather than adding a dedicated row in `r12_emitter_rows.py`, whose `base_params` (line 124) hardcodes `valve_flow_written=r.get("mode") == "smart_write"`.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- Note: duplication: `config_flow.py` (lines 2447-2449, 3727-3728) and `modbus_prefill.py` (lines 251-252) still inline `== WRITE_TARGET_FLOW and not ...two_zone_enabled` instead of calling `mixing_valve.flow_needs_two_zone`; pre-existing outside this delta and logically identical.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- Note: style: `mixing_valve.py` line 80 has one blank line before `def is_throttling` instead of two.
  Carry: dismissed: cosmetic blank line only

## Not checked

Full `tests/features_model.py`, full `tests/features_actuation.py`, `tests/structure.py`, and `tools/audit/archscore/score.py --diff` hit the 600 s per-command timeout under shared host load (load average 18-30 across 4 vCPUs); they remain for `pending-ci: gate` alongside the rest of the suite and the PR check runs (no PR exists yet). The other 147 rows of `r12_emitter_rows.py` were not rerun: this is a round-2 delta review touching only one-zone houses with a stored flow target, so there is no named reason to widen beyond the delta. The 120 min `bug_true` perturbation control was paused after `h=34` once it had already moved at `h=8.00` and diverged in `Tb`. The 30 min and 120 min runs started from `r12_emitter_rows.py`'s initial state (`Tb=35.0`, `up=lo=21.0`, `Su=Sl=23.0`) rather than a separate pre-run warmup; days 2-3 show settled periodic cycling with `position` still `0.0`.
