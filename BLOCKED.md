Question: the brief makes the choice an owner ruling first, and main (84b68dc994) already holds a choice made by the orchestrator under mandate 6893738184: set_thermal_parameters refuses dhw_windows and dhw_tank_volume on a tank-less entry (commit 27be863b00, "set_thermal_parameters: refuse dhw_windows/dhw_tank_volume on an entry with no hot water", merged with R11-D12-apply-schedule-dhw p2). Does the owner confirm refuse? If so, this group has nothing to build and its carry (add2e33b) should close as "built at 27be863b00". If the owner wants an explicit dhw_tank_volume to configure hot water instead, say so and this seat builds that change against the existing matrix.

Seat: fixer-r11-d12-tankless-dhw-params, base 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab. No code written.

Re-measured at the base:
- custom_components/heatpump_optimizer/services.py: handle_set_thermal_params calls _refuse_presence_without_tank before its only write (coord.async_update_thermal_params). That check covers _HOT_WATER_PRESENCE_KEYS = {CONF_DHW_WINDOWS, CONF_DHW_TANK_VOLUME} and routes through _refuse_hot_water_without_tank, the same check set_boost uses.
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py` -> exit 0; the section "set_thermal_parameters on an install with no hot water (carry 0)" passes every row. That covers hot water absent (by presence, by the switch) and present, each key alone and beside house_thermal_mass, plus mixed tank and tank-less calls.
- Null control: in a git-archive copy, services.py line 911 was changed from `if presence:` to `if False and presence:`. The same run -> exit 1 with 17 FAIL lines, among them:
  FAIL set_thermal_parameters, hot water absent by presence, dhw_windows alone: refused, nothing stored, hot water still off  [stored {'dhw_windows': '05:00-06:00'}, refused None]
  FAIL set_thermal_parameters, hot water absent by presence, dhw_tank_volume alone: refused, nothing stored, hot water still off  [stored {'dhw_tank_volume': 150.0}, refused None]
  FAIL set_thermal_parameters over one tank-less entry, no entry_id, dhw_tank_volume: refused naming e0, nothing stored on any entry  [stored [{'dhw_tank_volume': 150.0}], refused None]
