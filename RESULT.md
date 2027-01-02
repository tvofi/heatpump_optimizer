INCOMPLETE
# Second reader from the home's side: R13-SYSID-ONE-FIT at 0042f862fe and 485792f418 (base 4989674191)
Findings 1, 2 and 4 and the repair under 1 were run at the newest head, 0042f862fe, the rest at 485792f418. Between the two, sysid.py changed in comments only and coordinator.py not at all.
"Run" = whole nights driven through `step()` and `adoption_decision` on a simulated house, free of noise, 0 C outdoors, the same script on head and base. "Read" = by the lines named, not run.

## Findings by weight
1. BLOCKING, new in this branch (run): heavy rain is priced at nothing, and a wrong heat loss is adopted.
   Who: a house the rain does not cool, or any house on a night when the forecast's rain stays away.
   Line: sysid.py `_told_path_error`, `outdoors * [1, sky, sky]`, scales the reading. The rain's effect is flat from 2 mm/h (`effective_heat_loss_coefficient`), so from 4 mm/h both shifts change nothing.
   One-zone slab house, UA 0.15, dry night. Told 1 mm/h: refused, +-10 %. Told 2: refused, +-16 %. Told 3: adopted, UA 0.870 of the true, weight 0.03. Told 4 or 6: adopted, UA 0.870, told half-width 0.018 (still and dry: 0.019), weight 0.31. 4 mm/h falling on a house it does not cool: 0.870 at 0.31 again. The base: 1.000 at 0.31 in every case.
   Should: scale the effect, not the reading: the wind sensitivity times sky, the rain multiplier 1 + (m - 1) times sky. Tried in a probe: told 4 mm/h is refused at +-16 %, as 2 is; still air (1.000 at 0.31) and 2 m/s of wind (1.000 at 0.12) stay as they are. It needs a test at 4 mm/h in still air.
   The branch's rain test tells 6 m/s of wind beside its 2 mm/h. Wind alone is refused at 5 and at 7 m/s, so that test does not see this.
2. To decide before the handoff, new in this branch (run): from 3 m/s of told wind, or 1 mm/h of told rain, the experiment is given up after its one-hour settle.
   Line: `_begin_step_phase`, `_unadoptable`, `abort`. Default slab house: +-11, 13, 16, 21 % at 3, 4, 5, 7 m/s. Default radiator house: +-11, 13, 15, 20 %. At 2 m/s both still adopt, at weight 0.12 and 0.08.
   The base ran the nights from 3 m/s and adopted 9 to 21 % too much loss at weight 0.34 to 0.44, so refusing is right. Giving up is the question: the abort uses up the press (read: only the buttons arm, and `state_dict` stores an aborted run as idle), so the next calm night runs nothing, and the reason shown does not name the weather.
   Should: wait for another night, as it does when it is too cold or too dear, and name the wind or the rain.
3. Low, older (run on both): `_valve_regulates` judges in still air.
   Two floors behind a valve at its curve: at 0 m/s refused with the valve's reason. At 2 m/s the check says no (room 21.0: held tank 24.36 C in still air, 24.54 in the wind, curve 24.40), the step is sized at the pump's full 5 kW, and only the check of finding 2 stops it (+-47 %), with a reason that does not name the valve. No step was given. The base gives the step in full at 2 m/s, heats the tank to 53 C, and its fit answers "fitted parameters outside plausible bounds": the branch is the better of the two here.
   Should: hand it the weather `_held_state` already takes.
4. Low (run): a one-zone house behind a valve at its curve gets the whole experiment for nothing.
   The valve check is given the two-floor plant, which a one-zone house does not have, so it always says no. Default house, 300 l tank standing 8 K above the curve of 27.0 C: a step of 4.79 kW is given, the tank ends at 54 C, and the fit answers "fitted parameters outside plausible bounds"; at 2 m/s the same. Nothing wrong is adopted, and the valve is not named.
   The base gives the same two answers, so it is older than this branch. Should: ask the valve for one zone as for two, and refuse before the step.
5. Low (read): snow counts as rain. With the precipitation-type option on, the plan weighs rain by its liquid share (`_liquid_fraction`), but `_current_weather` hands the experiment the raw precipitation. By the formula 1 mm/h of snow is a factor of 1.075 that the plan does not have. The hybrid source's replay takes the same raw figure, on main too.
6. Low (read): left over from the removed fit. `SysIdConfig.sensor_drift_prior_c_per_h` and `thermal_mass_prior` have no reader in production (the coordinator still fills the second). The comment at `_slab_pair` still promises the one-state regression. README's limits still name a "cadence-gap fallback": the gap is refused. how-it-works.md says "a mild, cheap night" and not that wind now decides too.
7. Low (read): a single zone group stored with an exposure factor other than 1 is fitted in the whole wind, while the plan gives it its share. The zone form does not offer the factor.

## Followed and found right
- #5475 (D7-s2-01): at 2 m/s the base fits 1.060 of the house's loss, the head 1.000, slab and radiators alike (run). `_run_system_identification` hands over `_current_weather()`, and a check in features_model.py reads it there (read, no mutant run).
- #5452 (D7-s3-07): no `.identify(` and no `_slab_fit_used` is left in production (searched).
- #5136 (D2-s4-71): the comment at `ua_told_halfwidth` now says why the COP is not priced. I looked for no test of it.
- Carry (14), one zone group: the capacity is the group's own mass and the slabs come from the zones; a check pins 9.0 where the old code gave 5.0. One group, with and without the two-floor setting, told wrong by loss x1.3, air mass x1.5 and slab transfer x0.8: 1.300, 1.000, and 0.994 or 0.996 (run).
- The two carries on 60 and 120 minute intervals: `experiment_interval` keeps the cycle at 30 minutes or less while an experiment runs (read), as the builder says.
- A wind reading lost after 1 or 3 hours at 2 m/s: not adopted (fits 1.117 and 0.964). At 4 and 8 m/s the night had already been refused (run).
- A restart or an update: the branch does not touch what is stored; a stored run is armed again and seeded with the weather's plant (read). A metered interval keeps its sample's weather (`book_measured`, read).
- Still, dry nights: head and base give the same answers on both default houses (run).

Left: the shipped building presets at 2 to 7 m/s (finding 2); what `adopt_house` makes of the weight; the retired checks by name; the mutation records; the step-kernel half.
