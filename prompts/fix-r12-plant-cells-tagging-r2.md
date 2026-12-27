## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-plant-cells-tagging-r2 model=flash
- Role/Topic: `fixer` / `r12-plant-cells-tagging-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-plant-cells-tagging-r2`, `refs/heads/handoff-body/r12-plant-cells-tagging-r2`

---

Fix the 3 review blockers + 1 note on `refs/heads/handoff/r12-plant-cells-tagging` (`23c0e5d806812b2b3b3c8511c2fee276bf193818`, verdict `probe/pre-plant-cells-23c0e5d8-local` `974ff2110e0a`), merge `origin/main` (`5058e9d1086f`) cleanly, and push `refs/heads/handoff/r12-plant-cells-tagging-r2` (plus updated `handoff-body/r12-plant-cells-tagging-r2`).

## Blockers to fix (all 3 required)
1. **mutation-vacuous (`room_source_refused`)**: `tests/plant_cells.py:176,180,238-239` have 0/992 cells hitting `room_source.refusal` and no null control in `tests/features_surface.py:10079-10090`; `M4_drop_room_refusals` and `M21_drop_room_source_refused_tag` both survive. Add a focused unit/null-control test in `tests/features_surface.py` that directly invokes `describe_cell` / tagger with a config that triggers `room_source.refusal` (and a clean control that does not), asserting `options_valid is False`, the refusal reason, and `room_source_refused` tag so both mutants are killed.
2. **mutation-vacuous (unchecked tags & exclusivity)**: `tests/features_surface.py:10023-10036` checks only 12/38 emitted tags and lacks mutual-exclusivity checks on `buffer_*` and `single_zone`/`two_zone` (15 mutants survive: `M10_drop_dhw_jacket_tag`, `M11_drop_vvc_tag`, `M12_drop_cooling_tag`, `M13_drop_pv_tag`, `M14_drop_dhw_wood_coil_tag`, `M15_drop_tanks_joined_tag`, `M16_drop_emitter_tags`, `M17_add_wrong_buffer_tag`, `M18_drop_single_zone_tag`, `M22_drop_dhw_tag`, `M23_drop_rooms_tag`, `M24_drop_meter_sees_dhw_tag`, `M25_drop_cop_sensor_tag`, `M26_drop_pump_max_outlet_tag`, `M27_drop_valve_tag`). Expand the tag assertions in `tests/features_surface.py` to cover ALL 38 emitted tags + mutual-exclusivity invariants (`buffer_*` and `single_zone`/`two_zone`), proving all 15+ mutants are killed.
3. **predicate-divergence**:
   - `tests/plant_cells.py:223`: tag `rooms` via `st['plant']['rooms']` (matching `EntryConfig.room_temperature_entities`), not raw `cfg.get(...)` (which diverges on scalar `'sensor.r1'`).
   - `tests/plant_cells.py:166`: treat falsy/empty `CONF_TOPOLOGY_LAYOUT=''` as unset (matching `thermal_model.py:412`), not `stale_stored_layout`.
4. **non-cart-predicate note**: `tests/features_surface.py:10054` uses `'/' not in _lbl`, misclassifying 15 valid non-cartesian labels with `/`; change to `'/zones=' not in _lbl`.

## Verification before push
- Merge `origin/main` cleanly.
- Run `python3 tests/plant_cells.py`, targeted slice of `tests/features_surface.py`, `node --check tests/card.mjs`, `python3 tests/structure.py`, `python3 dev/audit/harnesses/features_freeze.py`, `python3 tools/audit/seat/ref_privacy.py --check`, `python3 tools/audit/seat/tmp_paths.py --check`.
- Push `refs/heads/handoff/r12-plant-cells-tagging-r2` (and `handoff-body/r12-plant-cells-tagging-r2` via `body_push.sh`). Do NOT open a PR.
