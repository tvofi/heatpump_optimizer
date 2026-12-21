Design review: approve 9cbd4e89a769b3372a76fdfe795c4b109c1220b2

Reviewed `design.md` at `9cbd4e89a769b3372a76fdfe795c4b109c1220b2` (orphan commit, sole file `design.md`) against base `origin/main` `89df4c1b29d87e25e92ff3b0a435cff51c461535` (current `origin/main` `80bd02f88e`), previous draft `cdbd256069664b3b68c373aae27713d44ae7678c`, Round 2 verdict `af8582e4e04a8e332c6b2169d333d3827163e380`, Round 1 verdict `e446b9f97f87cbce6df714e943e21e8e1c00efc5`, and `r12pre/find/D1-k2` `fb9314f0bc9a0f106a77e31480ad3aa04577e3be`.

## Revise points

None.

## Round 2 revise point verified closed

- `architecture-unsound` (`types.SimpleNamespace` weak-reference crash at `inputs.py:357` and `log_latch.py:52`): closed. Every `SimpleNamespace` construction in `design.md` (`:125,131,132,137` in R2) is replaced by `_StatesView` + `StateLookupHass` defined once in `inputs.py` above `entry_reader` (`:1084`) with `__slots__ = ("states", "__weakref__")` (`design.md:125-138,139,145,146,209,214,215`). The sole remaining mention of `SimpleNamespace` (`design.md:138`) explains why it was rejected. Verified at `89df4c1b29` and in Python 3.12:
  - `inputs.py:37` uses `from __future__ import annotations`, `:44` imports `Callable`, and `:45` imports `Any`.
  - No existing `StateLookupHass` or `_StatesView` symbol exists at `89df4c1b29`.
  - `StateLookupHass(get_state)` exposes `.states.get`, is accepted by both `WeakKeyDictionary` tables (`inputs.py:325,357` `_POLLING_SOURCES` and `log_latch.py:25,52` `_HELD_CONDITIONS`) without raising `TypeError`, creates no reference cycle with `_StatesView`, and evicts immediately on reference drop (matching `design.md:151-152`).
  - `inputs.py:357` and `log_latch.py:52` stay unchanged, and `inputs.py:1183` (`self.hass.states.get(entity_id)`) works directly against the shim.

## Previously closed blockers & `meter-bypass-tz` verified intact

- **Diff R2 -> R3 scope (`cdbd256069..9cbd4e89a7`):** confined strictly to header/meta (`:1,4,17`), §2.D (`:125-152`, `StateLookupHass` and `_POLLING_SOURCES`/`_HELD_CONDITIONS` note), §6 table rows (`:209,214,215`), §7 (`:244`), §8 (`:257-258`), and §9 (`:266`). Every closed Round 1 blocker (`ledger.py:436` / `scenario_savings.py:303`, `n_staleness.py:90` suffix widening, `inputs.py:1211` future-stamp gate independent of `limit`, `quiet_windows.py` 5-function `reader` forwarding and `_power_entity_kw` routing, and the two-arm `D/meter_age_bypass.py` verification contract) is unchanged and intact.
- **`item meter-bypass-tz`:** verified directly at `origin/r12pre/find/D1-k2:harnesses/dev/audit/rounds/round12pre/D1-k2/D/meter_age_bypass.py:22,30` — `:22` imports `timezone` (not `UTC`) and `:30` uses `timezone.utc`. `design.md:244` and `:257` both specify `datetime.now(timezone.utc)` (while `:242` accurately quotes `inputs.py:1126`'s `datetime.now(UTC)`).
- **Carried items (§8 `:249-258`):** all 8 Round 1 carries plus `meter-bypass-tz` (`R12-SEAM-inputs-freshness`) and `ledger-doc-claim` (`dismissed`) remain present in valid `carry_audit.py` grammar.

## Decisions open (not revise points; per `design-review.md`, no fixer is dispatched before their rulings are quoted here)

- `decision: owner` — `D1-k2-C3` (`#4493`) vs `D14-s2-01` on `CONF_HEAT_PUMP_{BACKUP_HEATER,DHW_BOOSTER,CAPACITY_LIMITED}_ENTITY`: Option A (`math.inf`, `PUSHED_FLAG_KEYS` narrowed, `n_staleness.py` `flagged=18`) vs Option B (keep `30.0`, `flagged=21`).
- `decision: orchestrator` — Roster `files` additions (`inputs.py`, `ledger.py`, `scenario_savings.py`, `tools/audit/classes/n_staleness.py`, `dev/audit/config/class_ratchet.json`, `tests/guard_pins.py`, `tests/features.py`, and `tests/features_plan.py` if Option A; drop unused `strings.js`), ordering against open PR #4811 (`fix/r12-seam-inputs-guards`, `221809091e`), and `#4764`/`#3774` close count (`18` Option A / `21` Option B).

## Notes for the fixer

- `custom_components/heatpump_optimizer/quiet_windows.py:85,375`: `state_power_kw` is only referenced at `:375` at `89df4c1b29`; once `_power_entity_kw` delegates to `r.read_state_power_kw`, drop the unused import at `:85` (or confirm whether any scratch test monkeypatches it). Carry: R12-SEAM-inputs-freshness (item qw-unused-state-power-import)

## Verified clean

- **Import acyclicity & HA-freedom:** AST runtime-import walk from `inputs.py` at `89df4c1b29` (excluding `TYPE_CHECKING` blocks; `payload.py:47` `open_meteo` and `currency.py:22` `HomeAssistant` are type-checking only) reaches only `const`, `drift`, `entry_config`, `inputs`, `log_latch`, `mixing_valve`, `payload`, `plan_step`, `rooms` — zero runtime `homeassistant` imports, and none of `freq_control`, `quiet_windows`, `ledger`, `scenario_savings`, or `coordinator`. `quiet_windows.py:85` already imports from `.inputs`.
- **Caller & config compatibility:** `EntryConfig` (`entry_config.py:137`) inherits `Mapping[str, Any]` and defines `__getitem__` (`:439`), so `InputReader`'s `self.config.get(key)` (`inputs.py:1158`) works with `EntryConfig.from_mapping(config)`. `freq_control.py` `.const` imports move `3 -> 5` (`:37-39` plus the two `CONF_COMPRESSOR_FREQ_*` keys); `quiet_windows.py` stays at `14` (`:61-74`).
- **Structural headroom & budgets:** zero `tests/structure_budgets.json` raises; `inputs.py` (`1625` lines -> `~1636`), `freq_control.py` (`368`), and `quiet_windows.py` (`707`) stay well under `MODULE_LOC_LIMIT = 2000` (`tests/structure.py:280`). `StateLookupHass` lives once in `inputs.py` (`duplication_copies` unchanged).
- **`origin/main` movement (`89df4c1b29..80bd02f88e`):** touches only `dev/audit/config/scopes.json`, `dev/governance/roles/{design-review,fix-review}.md`, `dev/programme/delivery/*.md`, and `tests/guard_pins.py:8006-8162` (disjoint from `:3669,6006-6014`). No card views or SVG diagrams are introduced (`design-review.md` step 4 preview requirement is N/A).
- **Hygiene & scope:** orphan commit `9cbd4e89a769b3372a76fdfe795c4b109c1220b2` contains only `design.md` (zero production edits), zero `VERSION`/manifest/`RELEASE_NOTES.md` edits, and passes `ref_privacy.py` with zero host-path or attribution leaks.

Token count: not reported by harness.
