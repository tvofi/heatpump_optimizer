Design review: revise 4691d789cf8616f273d32d8d364ef4e1412b1fc1 class-open

Read at the note's code SHA 8d09215b4e (#4301's head), base b07ba1e0a4, diff dcb9eb6c1d..4691d789cf. The answers to the round-1 points hold. Item 1: `compute_cop` and `compute_cop_dhw` keep one meaning, the known outlet; the outlet helper runs only through `marginal_cop` and `_batch_cop`; flow_meter.py:343, coordinator.py:1316 and accuracy.py:1485 stay at a known temperature. Item 2: test (d) is now on a fading detector, where `free_heat_kw` is non-zero, so f = 1 moves it. Item 3: the 10 K / 5 K defaults and their source are named, the guard is 0.5 K, and HW-N1..N3 have matrix rows. Notes r1-n1..r1-n4 are answered in §3 and §7. Steps 1, 2, 5 and 6 pass unchanged from round 1.

## Revise points

1. class-open: §5 enumerates hot-water pricing sites with `git grep -n "compute_cop_dhw("`. That grep misses thermal_model.py:3640, where `extend_dhw_temps` (thermal_model.py:3624, also reached through the wrapper at :3613) binds `compute_cop = self.compute_cop_dhw`. At :3644-3649 it prices each step at the tank temperature and turns pump power into tank heat (`dhw_power_thermal=cop * heat_per_cop[i]`). This is a tank-kind site that turns power into heat. dhw_planner.py:2006, :2039 and :2195 call it to refresh the published tank trajectory after a schedule change. Left as is, the refreshed trajectory charges at full pump heat past the ceiling and prices at the tank. Meanwhile dhw_planner.py:1858 and thermal_model.py:2250 taper and price at the outlet. So the plan and its own refresh disagree whenever a ceiling or offset_dhw is set, which breaks carry 0's law on the published trajectory. Fix wanted: add thermal_model.py:3640/3644 to §5 as "T, with taper", repointed to `marginal_cop("dhw", temp)` with the same taper and end-temperature clip. Add the aliased-binding pattern to the enumeration command, for example `git grep -n "compute_cop_dhw\b" -- custom_components/`, which prints the alias line. Add a mutation target or a test (c) leg asserting that `extend_dhw_temps` from a mid-horizon step reproduces the simulation step's tapered temperatures.

## Decisions routed (open; no fixer dispatches before the owner's ruling is quoted on the approving verdict)

- decision: owner. OD1 (§8): offset_space is 0 with no supply entity (brief null control), against gap 2's "documented default spread otherwise".
- decision: owner. OD2 (§8): HW-N2/HW-N3 hold carry 0's below-the-knee null control to the charge only, because the hot-water COP moves to the outlet. The alternative is to price at the outlet only where a ceiling is configured.

## Notes for the fixer

- Calls to `marginal_cop` that already exist (dhw_planner.py:1746; optimizer.py:4023, :5397, :6293, :6387) pick up the outlet helper with no edit of their own, and §5's table does not list them. Before handoff, the fixer states for each one that its `store_temp` is a tank temperature, not an outlet, so the offset is not applied twice. Carry: R11-OWNER-TWO-TANK-COUPLING-COP (item r2-n1)
- heat_price.py:72 `dhw_cops` reads `DhwPlanner._dhw_cop_profile` (the dhw_planner.py:1330 site). Once that site is repointed, the published hot-water heat price follows it. Pin this with one assertion in test (h). Carry: R11-OWNER-TWO-TANK-COUPLING-COP (item r2-n2)
