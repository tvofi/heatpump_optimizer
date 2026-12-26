## Head

4bf475e28aca9f9ab5b44169f2ce5fde7a71617b

## Design note

Design-only note (no production code, no pull request) for `R12-OWNER-ASSISTANT-GUIDE` part 2.
Published to `refs/heads/design/r12-owner-assistant-guide-figures` at `4bf475e28aca9f9ab5b44169f2ce5fde7a71617b` (`design.md`, `spike/measure_figures.py`, `spike/measure_figures.txt`).

- Build (click-to-take-over only, no second estimator): `heat_pump_max_power`, `heat_pump_min_power`, `heat_pump_max_outlet_temp`, `house_heat_loss_coefficient` (guarded).
- Refuse (measured error or unidentifiability in `design.md` section 2): `dhw_cooling_rate` (`-38.1%` at `0.1 C` noise, `+161.6%` at `0.5 C` quant), `dhw_daily_consumption` (`-26.0%` to `-66.6%`), `lower_floor_heat_loss`/`upper_floor_heat_loss`, `house_thermal_mass`, `slab_*`, `heat_pump_cop_nominal`, `window_area`/`solar_heat_gain_coefficient`, `dhw_inlet_*`, `tank_room_temperature`, `compressor_freq_*`, and all non-estimated options.
