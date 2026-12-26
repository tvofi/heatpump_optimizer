## Head

ff5889b2d4a4d7fac2c3cd25b36c17996a9f0889

## Design note (r2)

Design-only revision r2 (no production code, no pull request) for `R12-OWNER-ASSISTANT-GUIDE` part 2, addressing all 5 revise points and notes from `refs/heads/design-verdict/r12-owner-assistant-guide-figures` (`358ab96189611ee66d70beb8246fded4b78d28da`).
Published to `refs/heads/design/r12-owner-assistant-guide-figures` at `ff5889b2d4a4d7fac2c3cd25b36c17996a9f0889` (`design.md`, `spike/measure_figures.py`, `spike/measure_figures.txt`).

Base: `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`, `v11.3.1`), approved Part 1 (`697059b1e85de4443816475bd2e49aaa11990607`), Part 1a handoff (`8bc3ccc0dd890ca77448a4701cfa52f45a581b35`).

- **Point 1 (`coordinator.data` & `setup_history.py`):** Pinned `suggested_figures` directly to `coordinator.data` (`data["pump_max_power"]` `SolveBand` dict for both ends, no invented `pump_min_power` key; `house_heat_loss_effective`, `house_heat_loss_scale`, `house_heat_loss_samples`, `house_heat_loss_learned`, `cop_observability`), added `setup_history.py` to change set and hot files, and defined `setup_history.live_figures` / `async_check_inputs` returning `(Evidence, LiveFigures)` without bypassing `setup_history.py`.
- **Point 2 (validated write path):** Rounded & clamped candidates to widget ranges (`[1, 20]`, `[0, 10]`, `[40, 85]`, `RANGE_HOUSE_HEAT_LOSS = (0.01, 1.0)`), routed writes through a `config_flow.py` callback reusing `_power_errors`, `_partload_errors`, `_silent_floor_errors`, and `_disarm_preset_on_derived_edit` (`building_preset_enabled = False` on UA take-over), and re-validated on confirm submit.
- **Point 3 (outlet-temp tolerance):** Split rule 1 by unit class — `heat_pump_max_outlet_temp` compares after `1 °C` rounding against `setup_check.SENSORS_DIFFER_K` (`1.0 °C`), never `draw_range.AGREE_TOLERANCE`, and handles `entered is None` (`"not set"`).
- **Point 4 (downward `max_power`):** Refused downward `heat_pump_max_power` take-over from `draw_range.learned_max_kw` everywhere (status-only, `transient_ceiling_cap`), preserving `CEILING_LAPSE_DAYS = 45.0`, `CEILING_OVERDRAWS = 2`, and `immersion_level_kw` in `solve_band`.
- **Point 5 (`class-open`):** Stated downward `max_power` off on non-flow-set-point installs (`takes_ceiling`/`observe_ceiling`) and everywhere else; specified exact 6-state COP observability predicate (`COP_HEAT_METERED`, `COP_SENSOR`, or `COP_NO_ELECTRIC and install.metered_heat_basis`); added all missing D12 rows and stated `min_reason == "cycled"` raising is intended.
- **Notes & routed decisions:** HA `OptionsFlow` menu entries (`take_over_<key>`) + confirm step (`setup_check_apply`), `tests/golden/config_flow.json` claim note, light/dark desktop/mobile previews & 6-language strings, ruling #3 vs ruling #4 / Part 3 (`comfort_weight`) citation, `0.35x` `n=200` convergence caveat (`+18.2 %` / `+27.9 %`), evidence plan groups (a)-(e), and Part 1a-1c / `R12-OWNER-LEARNED-EDITS` / `design/r12-config-flow-input` ordering.
