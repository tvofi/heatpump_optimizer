# D16-s1-twin Pre-Read Oracle (`9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`)

Written from `dev/governance/dimensions/D16.md` and `python3 -I tools/audit/enumerate.py d16-writes --cells` BEFORE reading the implementation of any actuator writer or hold site (`pump_arbiter.py`, `inputs.py`, `pump_mode.py`, `heat_curve.py`, `circulation.py`, `disinfection.py`, `coordinator.py` writer/hold methods).

## Plan Construction Rule
- Build a plan result directly with floor `f`, max `P >= 3f`, `timestamps`, `power_schedule`, `dhw_power_schedule`, `optimal_setpoints`, `room_temp_trajectory`, `duty_floor_kw`.
- Pick step `k` by setting clock to `timestamps[k] + offset` (`timestamps[k] <= now < timestamps[k+1]`).
- Import nothing from `pump_arbiter`; call no package step selector (`desired`, `step_duty`, `_step_kw`).
- Grade water set-points only by: (a) strictly above the do-not-heat value when space kW > 0, (b) non-decreasing as booked space kW rises (`min-cold-tank <= partial <= full`), and (c) entity `[min, max, step]` bounds.

## State-by-State Oracle (14 states from `enumerate.py d16-writes --cells`)

| state | duty mode | plan at step k | required actuator outcome |
|---|---|---|---|
| `idle` | `control` | space=0, dhw=0 | no mode written, no circuit asked to start (no space or DHW heating command) |
| `min-cold-tank` | `control` | space=`f`, dhw=0, tank=20 C | nothing asks the tank to charge; indoor set-point == `optimal_setpoints[k]`; water set-point > do-not-heat value, <= `partial` water set-point; inside entity `[min, max, step]` |
| `partial` | `control` | space=`(f+P)/2`, dhw=0 | nothing asks the tank to charge; indoor set-point == `optimal_setpoints[k]`; water set-point > do-not-heat value, >= `min-cold-tank`, <= `full`; inside entity `[min, max, step]` |
| `full` | `control` | space=`P`, dhw=0 | nothing asks the tank to charge; indoor set-point == `optimal_setpoints[k]`; water set-point > do-not-heat value, >= `partial`; inside entity `[min, max, step]` |
| `dhw-only` | `control` | space=0, dhw>=`2f` | nothing asks house circuit to start (pump's hot-water-only mode where offered, else space set-point calling for no heat); tank set-point equals configured DHW target; inside entity `[min, max, step]` |
| `both` | `control` | space=`(f+P)/2`, dhw>=`2f` | hot water asked first, then house, inside the one step; both targets valid and inside entity `[min, max, step]` |
| `boost-partial` | `control` | `partial` + space boost live | space channel's target equals top of its band (never strictly between floor and top); nothing asks tank to charge; inside entity `[min, max, step]` |
| `disinfection` | `control` | `partial` + disinfection cycle held on | tank write reaches disinfection target; run recorded complete only once tank reaches disinfection target; inside entity `[min, max, step]` |
| `baseline` | `control` | clock past last step | pump handed back to own thermostats: both circuits allowed, configured tank set-point |
| `restart` | `control` | `partial` after reload on this release's store | same as `partial` |
| `upgrade` | `control` | `partial` after reload on previous tag's store | same as `partial` |
| `unavailable` | `control` | `partial`, written entity unavailable | no write recorded as made while unavailable; `partial`'s row once entity returns |
| `observe` | `observe` | `partial` under `observe` | no write; each written entity returned to its baseline once |
| `off` | `off` | `partial` under `off` | no write; each written entity returned to its baseline once |

## Site-Class Oracle Rules (10 write sites, 63 hold sites)
- **Actuator write sites (`domain` actuator or `domain=?` commanding an entity):** Must satisfy the 14-state table above and stay strictly within entity `[min, max]` and `step` grid (plus finite, non-bool, valid HA service domain/name/payload keys).
- **Non-actuator `services.async_call` sites (e.g. read-only queries like `ai_task.generate_data`):** Classified explicitly as non-actuator with reason (never silently dropped); still checked for whether `d16-writes` should exclude or retain them.
- **Hold sites (`log_held`):**
  - If gating an actuator write: must only hold for a valid reason in that state, must never record a suppressed write as made, and must not corrupt the commanded value when released (full transition table belongs to `D16-s3` M5).
  - If gating no actuator write (price/weather/solar fetches, solver failure/off-loop logging, store quarantine/save logging): classified explicitly as `"gates no write"` with reason.

## Owed M2 Cells and Perturbation
- Owed M2 cells from `D16.md`: `boost-partial` (PR 3562), `disinfection` (3452), `min-cold-tank` (R10-SETPOINT-BOOST).
- Perturbation P2: editing the arbiter's docstring row for a house-only step AND its code together to allow the tank must leave this oracle unchanged and turn M2 checks red.
- Null controls: (a) unedited tree passes the non-defective assertions; (b) editing the docstring alone moves no cell.
