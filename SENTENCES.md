# The false and the true words, by finding

## D5-s2-66

- `docs/dashboard-card.md` (line 270; a code group that gives plan and card one running rule changes this again)
  - now: A channel counts as heating only when combined space and hot-water draw exceeds 0.1 kW and that channel's own share exceeds 0.05 kW.
  - true: A channel counts as heating when its own planned draw is over 0.05 kW.

## D6-gh-01

- `README.md` (the HACS steps below keep the category)
  - now: 1. Add this repository to the Marketplace as a custom repository: `https://github.com/tvofi/heatpump_optimizer`, category **Integration**.
  - true: 1. Add this repository to the Marketplace as a custom repository: `https://github.com/tvofi/heatpump_optimizer`. The Marketplace finds the category itself; it may first ask you to connect a GitHub account.
- `README.md` ()
  - now: Then uninstall the code: in the Marketplace (HACS before 2026.11), open **Heat Pump Cost Optimizer** and choose **Remove** (for a manual install,
  - true: Then uninstall the code: in the Marketplace, open **Heat Pump Cost Optimizer** and choose **Uninstall** (**Remove** in HACS before 2026.11; for a manual install,

## D6-gh-05

- `SECURITY.md` ()
  - now: That is the Security tab, then Advisories,
  - true: That is the Security and quality tab, then Advisories,

## D6-s1-01

- `README.md` (index.html quotes it: change both in one commit (D6-s9-04))
  - now: The heat-loss scale, tank cooling rates, the COP curve and its defrost derate, the solar aperture, and internal gains are all estimated from your own house. So are how the loss splits between floors, your hot-water draw statistics, your revealed comfort preference, and a cool-only heat-curve correction.
  - true: The heat-loss scale, tank cooling rates, the COP curve and its defrost derate, how the loss splits between floors, and your hot-water draw statistics are all estimated from your own house. Four more learners start when you switch them on: the solar aperture, internal gains, your revealed comfort preference, and a cool-only heat-curve correction.
- `README.md` ()
  - now: six more are disabled by default too, there being no hot-water plan, cost or schedule to report:
  - true: eight more are disabled by default too, there being no hot-water plan, cost or schedule to report: the switches DHW Boost and Block DHW, and
- `README.md` (the counts in this sentence move with R13-ASSISTANT-REMOVAL and R13-SETTINGS-TABLE: take theirs)
  - now: three read-only pages (system overview, setup check, and all settings as text),
  - true: two read-only pages (system overview and all settings as text), the **Set-up check**, which saves a suggested figure only when you confirm it,
- `README.md` ()
  - now: It is retried on every update; check the entity, or set the switch mode back to observe.
  - true: Turning it on is tried twice in a cycle and then not again until the next one; turning it off is tried again on every update. Check the entity, or set the switch mode back to observe.
- `README.md` ()
  - now: the cycle never writes above the disinfection temperature you chose, so it writes the step below, too low to count.
  - true: the cycle never writes above your disinfection temperature, or above your hot water charge limit where that is higher, so it writes the step below, too low to count.

## D6-s1-02

- `docs/configuration.md` (line 150)
  - now: After Quick setup, and on the full path when the offer is switched on, this screen reads the heat pump's own entities.
  - true: This screen reads the heat pump's own entities. It is the first page of Quick setup, before the house questions; on the full path it comes only when the offer is switched on.
- `docs/configuration.md` (line 384; R13-HELP-PAGE changes the same sentence: take its count and its pages, keep the Set-up check half)
  - now: Four of the pages save nothing — *Your system, as configured*, *Set-up check* and *All settings as text* are read-only, and *Find a setting* only opens another page — and one more, *Reset to factory defaults*, is an action behind a confirmation rather than settings.
  - true: Three of the pages save nothing: *Your system, as configured* and *All settings as text* are read-only, and *Find a setting* only opens another page. *Set-up check* saves a suggested figure only when you confirm it, and *Reset to factory defaults* is an action behind a confirmation rather than settings.
- `docs/configuration.md` (line 391)
  - now: Each page saves on its own, so changing one setting never touches another page's values.
  - true: Each page saves on its own, so changing one setting does not touch another page's values. There is one exception: change a thermal value that was derived from the building answers, and deriving is switched off on *Building type and emitters*, so that your own figure stands.
- `docs/configuration.md` (line 727)
  - now: each register is hour × 256 + minute; only while the DHW schedule (02C7H) has a day set.
  - true: each register is hour × 256 + minute; only while the DHW schedule register (02C7H) is not zero. Which days it names is not read.
- `docs/configuration.md` (line 1112)
  - now: A stale plan, comfort mode, a system-identification experiment and unloading the integration all get the fallback row, the space set-point apart, and an unload after a short wait (see below).
  - true: A stale plan, comfort mode and unloading the integration all get the fallback row, the space set-point apart, and an unload after a short wait (see below). A system-identification experiment gets the row of what it is doing at that moment: heating the rooms, or idle.
- `docs/configuration.md` (line 1239)
  - now: **Observe** writes nothing.
  - true: **Observe** writes no set-point and no mode; the plan still turns the heat pump's power switch on and off where you have set one.
- `docs/configuration.md` (line 1251)
  - now: a Heating + DHW run reads as hot water, and a large draw can hide a tank rise.
  - true: a Heating + DHW run reads as hot water only when the tank rises, otherwise as heating, and a large draw can hide a tank rise.
- `docs/configuration.md` (line 1355)
  - now: The indoor temperature sensor on **Sensors and entities** is still the one the model runs on, and the plan uses the rooms only with the setting below.
  - true: The indoor temperature sensor on **Sensors and entities** is still the one the model runs on. The plan uses the rooms only with the setting below, or when no indoor sensor reads: in a house with one zone it then starts from the rooms' mean.
- `docs/configuration.md` (line 1383; const.COMBI_LEGIONELLA_POTABLE_LIMIT_L, thermal_model.py:352)
  - now: 0 for a station. It adds to the store's heat capacity. |
  - true: 0 for a station. Above 3 L the anti-legionella cycle is on for this tank; the figure does not change how much heat the store holds. |
- `docs/configuration.md` (line 1443; R13-SEAM-READINGS owns the limits: check them at its head)
  - now: if its numeric sensor goes stale past `60 min` or an on/off flag stays on past `12 h`.
  - true: if its numeric sensor goes stale or an on/off flag stays on past `12 h`. Stale means past `60 min` for a sensor that reports at a steady pace and past `6 h` for a surface temperature sensor that reports only when it changes; a power sensor that reports only when it changes never goes stale.
- `docs/configuration.md` (line 1512)
  - now: **Automatic** counts a power switch plus a setpoint with no frequency entity as on/off, anything else as modulating.
  - true: **Automatic** counts a power switch with no frequency entity as on/off, with or without a set-point, and anything else as modulating.
- `docs/configuration.md` (line 1625)
  - now: | Splits the solar gain between the floors. |
  - true: | The upper floor's share of the heated area. The sun's heat is split between the floors by a fixed share, not by this. |
- `docs/configuration.md` (line 1688)
  - now: A write that fails, times out or does not read back raises a repair notice, is retried on the next update, and the notice clears on the first write that goes through.
  - true: A write that fails, times out or does not read back raises a repair notice, which clears on the first write that goes through. A failed turn-off is tried again on every update; a failed turn-on is tried twice in a cycle and then not again until the next one.
- `docs/configuration.md` (line 1763)
  - now: On an on/off compressor whose minimum power is above that ceiling the pump cannot run under it, so the plan keeps the pump off at those steps and reports the shortfall. |
  - true: On an on/off compressor the ceiling never goes under the pump's minimum power, so the plan can still run the pump at those steps. |
- `docs/configuration.md` (line 1790; grid_fee.fee_bound)
  - now: A rate must be zero or above and at most 10 per kWh — a negative rate or one that size is refused when the page is saved,
  - true: A rate must be zero or above and at most 10 per kWh, or what that is worth in a currency of smaller units (500 in Hungarian forints). A negative rate or a larger one is refused when the page is saved,
- `docs/configuration.md` (line 1937)
  - now: On every layout the heat pump also feeds the hot water tank directly whenever hot water is modelled; that pipe is left out above to keep the sketches readable.
  - true: On every layout but the combi store the heat pump also feeds the hot water tank directly whenever hot water is modelled; that pipe is left out above to keep the sketches readable. A combi store heats the hot water from the store itself.
- `docs/configuration.md` (line 2210)
  - now: However it ends, five self-tests then run once in the background,
  - true: However it ends, six self-tests then run once in the background,
- `docs/configuration.md` (line 2210, the sixth test)
  - now: the inputs' missing and unchanged readings, and the price and forecast feeds across the week
  - true: the inputs' missing and unchanged readings, the set-up check, and the price and forecast feeds across the week
- `docs/configuration.md` (line 2222; debugger.py:109-112, 293-332)
  - now: A number is kept to two decimals, and the only text kept is an on/off or selector state; anything else is left blank, and so is any value the download's own redaction removes.
  - true: A number is kept to two decimals. The only text kept is an on/off or selector state and Home Assistant's own *unavailable* and *unknown*; any other text is marked as a gap, and so is any value the download's own redaction removes.

## D6-s1-03

- `RELEASE_NOTES.md` ()
  - now: #4968 Aligns dashboard card comments, mechanics documentation, and production code comments (Batch 9).
  - true: #4968 Aligns mechanics documentation and production code comments (Batch 9).
- `RELEASE_NOTES.md` ()
  - now: **Grid fee entity:** if you use one and it is unavailable, stale or out of range, no price is formed until it reads again, and no fee or savings figure is booked for that time.
  - true: **Grid fee entity:** if you use one and it is unavailable, stale or out of range, the plan counts only the fixed transfer fee until it reads again, and no fee or savings figure is published or booked for that time.
- `RELEASE_NOTES.md` ()
  - now: (config entry 1.2 to 1.3)
  - true: (config entry 7.2 to 7.3)
- `RELEASE_NOTES.md` ()
  - now: #4289 Remove the dead `_off_breaches_` helper from the cold-rank remeasurement cleanup (`R11-COLD-RANK-BOUND-REMEASURE`).
  - true: #4289 Remove the `_off_breaches_` helper: a plan that keeps the pump off and misses hot water is ranked like any other (`R11-COLD-RANK-BOUND-REMEASURE`).
- `RELEASE_NOTES.md` ()
  - now: #4120 With no fresh indoor reading, the room temperature is no longer seeded with the 21.0 default (R11-D12-no-indoor-house).
  - true: #4120 Tidying after #4136 (v10.2.5), which stopped seeding the room temperature with the 21.0 default when no fresh indoor reading is there (R11-D12-no-indoor-house).
- `RELEASE_NOTES.md` ()
  - now: fixes for installs without indoor learners, the DHW-path space solve and the card's charge slots, and store cell-loader contract tightening;
  - true: fixes for installs without indoor learners and the card's charge slots, and store cell-loader contract tightening;
- `RELEASE_NOTES.md` ()
  - now: #4174 The DHW-path space solve seeds are anchored on thermostat demand.
  - true: #4174 Tests and tooling only: the DHW-path space solve seeds are anchored on thermostat demand.
- `RELEASE_NOTES.md` ()
  - now: #4169 The card's charge slots are floored on the re-intake seeds.
  - true: #4169 The card's charge slots have a minimum size to tap.
- `RELEASE_NOTES.md` ()
  - now: the external-heat detector reads the tank level only from a probe.
  - true: the external-heat detector reads the tank level from a probe; on the two-tank layout it takes the previous plan's estimate when no probe reads.

## D6-s1-85

- `README.md` (carry of R12-TEXT-docs-mechanics; DISCLAIMER section)
  - now: If the integration or Home Assistant stops, the heat pump stays wherever it was last told to be, except that a normal stop turns a power switch the optimizer turned off back on.
  - true: If Home Assistant stops, the heat pump stays wherever it was last told to be, except that a normal stop turns a power switch the optimizer turned off back on. Unloading, disabling or deleting the integration also puts back the set-points, the operating mode and the heat curve it had changed.

## D6-s2-07

- `docs/dashboard-card.md` (line 92)
  - now: (the pressed pill reads *Starting…* until the switch turns on)
  - true: (*Starting…* stands after the pills until the switch turns on)
- `docs/dashboard-card.md` (read the sentences around it at the merge)
  - now: The score has no value until enough history exists, the savings sensors go blank between optimizer runs.
  - true: The score has no value until enough history exists, and the savings sensors keep the last run's value between optimizer runs.
- `docs/dashboard-card.md` (picture text)
  - now: then says space heating and hot water are off and gives the likely reasons: the price rank, the night run the house is coasting on, the next heating run, when the tank was last heated and the next hot-water run
  - true: then says space heating and hot water are off and gives two likely reasons: this hour is dearer than the hours the plan uses, and the house is above its floor and coasting
- `docs/dashboard-card.md` (picture text)
  - now: with the slot lanes and the schedule editor under it
  - true: with the slot lanes under it
- `docs/dashboard-card.md` (button text)
  - now: **Undo** throws the draft away,
  - true: **Undo my changes** throws the draft away,
- `docs/dashboard-card.md` (lane label)
  - now: Press Enter to add a slot
  - true: Press Enter to add or edit a slot
- `docs/dashboard-card.md` (schedule figure)
  - now: A hot water, quiet-hours or wood change sent together with a comfort change adds nothing to this figure: it prices the heating energy alone.
  - true: A hot water or quiet-hours change sent together with a comfort change adds nothing to this figure: it prices the heating energy alone. A wood change adds what the wood costs.
- `docs/dashboard-card.md` (heading)
  - now: is offered under **More advice, once turned on** instead.
  - true: is offered under **More advice** instead.
- `docs/dashboard-card.md` (line 690)
  - now: - **Clicking a row acts.** The row opens the Setup page's assign picker for that exact slot, pre-opened — the one editing lane the card already owns.
  - true: - **Clicking a row acts, for an administrator.** The row opens the Setup page's assign picker for that exact slot, pre-opened — the one editing lane the card already owns. For any other user it opens nothing.
- `docs/dashboard-card.md` (line 709)
  - now: the card computes no figure of its own.*
  - true: the card works out two figures itself: the lower floor's per cent, from two attributes, and the plan's age limit, three optimizer intervals.*
- `docs/dashboard-card.md` (line 749)
  - now: - **Debug collection.** Off until a bug report asks for one:
  - true: - **Debug collection** (administrators only). Off until a bug report asks for one:
- `docs/dashboard-card.md` (line 754)
  - now: **Assign** on the power meter opens the Setup page's picker.
  - true: For an administrator, **Assign** on the power meter opens the Setup page's picker.
- `docs/dashboard-card.md` (line 796)
  - now: — to pick the entity that feeds it.
  - true: — to pick the entity that feeds it. Only an administrator can; for any other user the rows are there to read.
- `docs/dashboard-card.md` (line 927)
  - now: the card says so and names the sensor it is waiting for.
  - true: the card says so, and names the sensor when that sensor is missing or has no state.
- `docs/dashboard-card.md` (line 984; recorded against Home Assistant 2026.12.4, the version of the change is not established)
  - now: lovelace: mode: yaml resources:
  - true: lovelace: resource_mode: yaml # on an older Home Assistant: mode: yaml resources:
- `docs/dashboard-card.md` (line 1088)
  - now: only the Simulate, Save and Apply buttons reach Home Assistant.
  - true: only the Simulate, Save, Apply and Back to automatic buttons reach Home Assistant.
- `docs/dashboard-card.md` (line 1167)
  - now: Series whose sensor has no data are rendered as disabled (greyed-out) legend chips.
  - true: Most series whose sensor has no data are rendered as disabled (greyed-out) legend chips; the silent and off windows and the three heat prices then get no chip.

## D6-s2-09

- `README.md` (index.html quotes it twice (D6-s9-04))
  - now: Hot water is guaranteed inside demand time frames rather than kept permanently hot, which is where most of the saving comes from.
  - true: Hot water is planned to be ready inside your demand time frames rather than kept permanently hot, so the tank can be heated in the cheapest hours.
- `README.md` (line 948)
  - now: hot water is only guaranteed inside them
  - true: hot water is only planned to be ready inside them
- `docs/img/model/make_model_figures.py` (line 278; draw the picture again in the same commit, after R13-HOT-WATER-STEP)
  - now: — guaranteed inside a frame
  - true: — aimed for inside a frame
- `docs/img/readme/make_readme_figures.py` (line 149; draw how-it-works* again in the same commit)
  - now: subject to comfort floor, tank limits,
  - true: comfort floor at a high price, tank limits,

## D6-s2-10

- `docs/img/card/make_card_figures.mjs` (line 295; draw chart-anatomy.svg again in the same commit)
  - now: a relative curve behind the price
  - true: a relative curve over the price

## D6-s6-01

- `docs/how-it-works.md` (line 462; measured at the baseline, measure again after R13-QUICK-SOLVE)
  - now: On the author's Swedish winter price curve that is worth roughly 1–2 SEK a day on top of what storage already saves; at flat prices the optimizer does not do it at all, because there is nothing to gain.
  - true: On the four winter price curves in `tests/profiles.py` that is worth about 0.4 to 0.8 SEK a day on top of what storage already saves; at flat prices the optimizer does not do it at all, because there is nothing to gain.
- `docs/how-it-works.md` (line 568)
  - now: it is the shipped tank simulation perturbed by one kWh and asked what is left.
  - true: it is the shipped tank simulation given a small extra charge, scaled to one kWh, and asked what is left.
- `docs/how-it-works.md` (line 709; if R13-HOT-WATER-STEP or its follower makes a stalled cycle due again at once, the old sentence is true: read legionella.py first)
  - now: If the tank does not warm by a degree within an hour, the cycle ends, says so and stays due.
  - true: If the tank does not warm by a degree within an hour, the cycle ends and says so, and the next one is due a whole interval later.
- `docs/how-it-works.md` (line 926)
  - now: - **The fuse advisor** answers, monthly, whether this house
  - true: - **The fuse advisor** answers, once a week, whether this house
- `docs/how-it-works.md` (line 1118)
  - now: the ramp begins a full estimated recovery duration plus the hour's margin ahead, rounded up and capped at 24 hours.
  - true: the ramp begins a full estimated recovery duration ahead, rounded up and capped at 24 hours, plus the hour's margin.
- `docs/how-it-works.md` (line 1476; sysid.py identify_slab)
  - now: The fit regresses the room's rate of change on `(T_room − T_out)`, applied power and a **constant**, over both the step and relaxation phases: relaxation carries the cleanest information about the loss coefficient (no input to confound it), the step carries the information about thermal mass. The constant is not decoration — relaxation samples carry zero pump power while household gains keep heating the room, so a fit without an intercept pushes those gains into the other two coefficients and biases both, the exact parameters the experiment exists to pin.
  - true: The fit simulates the house as two connected stores, the room and the floor slab, over both the step and relaxation phases, and looks for the loss coefficient, the room's thermal mass and a **constant** heat gain with which the simulated room follows the measured one. The slab's own mass and its contact with the room are taken from your settings. Relaxation carries the cleanest information about the loss coefficient (no input to confound it), the step carries the information about thermal mass. The constant is not decoration — relaxation samples carry zero pump power while household gains keep heating the room, so a fit without it pushes those gains into the other two figures and biases both, the exact parameters the experiment exists to pin.
- `docs/how-it-works.md` (line 1485)
  - now: **But the intercept is weakly identified.** The comfort constraint bounds the room's excursion, keeping `ΔT` nearly constant and nearly collinear with the intercept. With realistic noise, the unregularised three-column fit is ill-conditioned. It either fails the outcome guards almost every night or keeps a selection-biased loss coefficient. That bias was measured at roughly +34% in an earlier review (noted in `custom_components/heatpump_optimizer/sysid.py`; no standalone script reproduces it).
  - true: **But the constant is weakly identified.** The comfort constraint bounds the room's excursion, so the heat loss hardly changes during the night and looks much like a constant gain. Left to itself, the fit missed the loss coefficient by −91 to +112 % (5th to 95th percentile, 0.01 °C of sensor noise; noted in `custom_components/heatpump_optimizer/sysid.py`).
- `docs/how-it-works.md` (line 1492; night_gains_prior_kw, SLAB_INTERCEPT_PRIOR_SD_KW)
  - now: So the intercept is ridged toward a **genuine prior** — the configured internal gains divided by the configured thermal mass, not toward zero — with a Bayesian weight calibrated by the data's own noise. A first unregularised pass measures the residual scatter, and the prior then enters as exactly one pseudo-observation whose uncertainty is a generous ±0.5 kW on the gains. Clean data out-weighs the prior and recovers the truth; a noisy night leans on the prior instead of handing the collinear intercept the noise.
  - true: So the constant is pulled toward a **genuine prior**, not toward zero: the internal gains of the experiment's own night hours, learned where gain learning is on and configured otherwise. The prior enters as exactly one extra observation with an uncertainty of 0.1 kW. With it, the same nights miss the loss coefficient by −6.7 to +4.2 %.
- `docs/how-it-works.md` (line 1507; identify_slab refuses a cadence gap)
  - now: If the data cannot support three columns at all, the fit degrades to the two-column form and reports no gains figure.
  - true: A gap in the readings that breaks the simulated run ends the experiment without a result, and the log and the result say so.
- `docs/how-it-works.md` (line 1586; snapshots.observe_bias, BIAS_TRIP_DAYS = 5)
  - now: All three detectors — open window, compressor health, snapshot bias — share one CUSUM primitive: accumulate evidence beyond a per-sample allowance, trip on the accumulated total, release with hysteresis, so a noisy but centred signal accumulates nothing.
  - true: Two detectors, open window and compressor health, share one CUSUM primitive: accumulate evidence beyond a per-sample allowance, trip on the accumulated total, release with hysteresis, so a noisy but centred signal accumulates nothing. The drift alarm counts days instead: five in a row out of band trip it, one day back in band clears it.

## D6-s8-02

- `docs/architecture.md` (setpoint_check.py:17)
  - now: The rest take numbers in and give numbers back.
  - true: The rest take numbers in and give numbers back, but for `setpoint_check`, which raises a notice through `issues` and so loads Home Assistant with it.
- `docs/architecture.md` (coordinator.py:4481, config_flow.py:437, open_meteo.py:340; R13-SEAM-FEEDS moves the client)
  - now: Each is reached through a Home Assistant entity or service, never imported.
  - true: Tibber and Open-Meteo are asked directly over HTTP through Home Assistant's shared client session; the others are reached through a Home Assistant entity or service. None is imported.
- `docs/architecture.md` (snapshots.py imports no store)
  - now: `dhw_learning`, `thermal_learning` and `snapshots` reach persistence through `store.py`.
  - true: `dhw_learning` and `thermal_learning` reach persistence through `store.py`, and the coordinator keeps the store of `snapshots`.
- `docs/architecture.md` (line 395)
  - now: No module outside that set imports it on load;
  - true: No module outside that set imports it on load, but for `setpoint_check`, through `issues`;
- `docs/architecture.md` (line 398)
  - now: Every other module is deliberately free of it,
  - true: Every other module but that one is deliberately free of it,
- `docs/architecture.md` (test map)
  - now: - `tests/doc_claims.py` scans every count of a tree-measurable set across the reader docs, so a stale number here is a red check wherever it is written.
  - true: - `tests/doc_claims.py` reads the counts written in digits, in the shapes its `_PROSE_COUNT_SHAPES` names, across the reader docs, so a stale one is a red check wherever it is written. It does not read a count in words, nor one of sensors, switches or actions.
- `docs/architecture.md` (line 502)
  - now: and names only nodes it declares.
  - true: and declares every node it names only once; an undeclared node named twice passes.
- `docs/architecture.md` (line 505)
  - now: a decomposition elsewhere — the optimizer, for example — reads NULL.
  - true: a decomposition elsewhere — the optimizer, for example — moves only the two package-wide counters, so it can read NULL or worse.

## D6-s9-02

- `docs/heat-curve.md` (line 45; curve_learning.BIAS_MIN)
  - now: That bias may only cool an over-hot curve, never heat, and is clamped well inside your configured range.
  - true: That bias may only cool an over-hot curve, never heat, and by at most 4 °C.
- `docs/heat-curve.md` (line 53)
  - now: The live peak guard can override any of them mid-window: while it is suppressing, it publishes the plan's displace minus 2 °C, and re-publishes the plan's own value when it releases.
  - true: The live peak guard can override the plan, comfort and boost mid-window, but not off: while it is suppressing, it publishes the plan's displace minus 2 °C, and re-publishes the plan's own value when it releases.
- `docs/heat-curve.md` (line 274)
  - now: After a write, the next waits at least **Least time between writes to a stored parameter** (default 60 min, 15 min to 6 h), counted on the wall clock so it holds across a restart.
  - true: After a write, the plan's next one waits at least **Least time between writes to a stored parameter** (default 60 min, 15 min to 6 h), counted on the wall clock so it holds across a restart. The write back on off or unload does not wait.
- `docs/heat-curve.md` (line 290)
  - now: Removing the integration writes nothing: if a baseline is still owed then, a warning names the entity and the value to set by hand.
  - true: Removing the integration unloads it first, so the baseline is written back then too. If that write fails, a warning names the entity and the value to set by hand.

## D6-s9-03

- `docs/automations.md` (line 15; R13-BLUEPRINTS adds '(a tariff alone reports only in the months it bills)' five lines on: then drop that bracket)
  - now: Once enabled, it stays unavailable only while nothing bounds the house. Set a main fuse size in the options, or enable a capacity tariff, and it reports; the fuse is unset by default, so a tariff-only install has the sensor too. Until the month's first metering window closes there is no reference peak yet, so a tariff-only install reads 0.0 kW because no kW is free while the peak is being set.
  - true: Once enabled, it reports whenever something bounds the house. Set a main fuse size in the options and that is always. With a capacity tariff alone it reports where the tariff bills, and is unavailable in months and hours it does not bill until a peak has been recorded. Until the first metering window of a billed month closes there is no reference peak yet, so a tariff-only install reads 0.0 kW because no kW is free while the peak is being set.
- `docs/automations.md` (line 58)
  - now: A charger with a dynamic current limit can instead follow the number directly, writing it to the charger's current entity with `number.set_value`.
  - true: A charger with a dynamic current limit can instead follow the number. The sensor is in kW and the charger's current entity in amperes, so divide first (kW × 1000 ÷ 230 on one phase, ÷ 690 on three), then write the result with `number.set_value`.
- `docs/automations.md` (line 63)
  - now: publishes the current electricity price (spot plus any configured DSO transfer fee, quarter-hourly or hourly) in your currency per kWh.
  - true: publishes the current electricity price (the price source's figure, with the VAT and surcharge you set for a price sensor, plus any configured transfer fee; quarter-hourly or hourly) in your currency per kWh.
- `docs/automations.md` (line 158; R13-SEAM-READINGS and R13-MESSAGE-PATH own this rule: read inputs.py at their heads)
  - now: | a tracked input (required or optional) has not updated within its limit; once per input |
  - true: | a tracked input (required or optional) has not updated within its limit; once per input. An input that reports only when it changes is left out while it is quiet |
- `docs/automations.md` (line 160; keyed on expires_at)
  - now: | safety released slots of a manual plan; once per channel for each release |
  - true: | safety released slots of a manual plan; once per channel for each manual plan, until all its slots stand again |

## D6-s9-04

- `README.md` (index.html quotes it)
  - now: with a heavy-day (90th percentile) target so the second shower is not the one that runs cold.
  - true: and a heavy-day (90th percentile) target can be switched on so the second shower is not the one that runs cold.
- `README.md` (index.html quotes it)
  - now: and a contract comparison settles the month three ways so you can see what your tariff choice is worth.
  - true: and a contract comparison settles the month at hourly and at monthly average prices, and at a fixed price if you enter one, so you can see what your tariff choice is worth.
- `docs/index.html` (twice on the page; README first)
  - now: Hot water is guaranteed inside demand time frames rather than kept permanently hot, which is where most of the saving comes from.
  - true: Hot water is planned to be ready inside your demand time frames rather than kept permanently hot, so the tank can be heated in the cheapest hours.
- `docs/index.html` (as README)
  - now: The heat-loss scale, tank cooling rates, the COP curve and its defrost derate, the solar aperture, and internal gains are all estimated from your own house. So are how the loss splits between floors, your hot-water draw statistics, your revealed comfort preference, and a cool-only heat-curve correction.
  - true: The heat-loss scale, tank cooling rates, the COP curve and its defrost derate, how the loss splits between floors, and your hot-water draw statistics are all estimated from your own house. Four more learners start when you switch them on: the solar aperture, internal gains, your revealed comfort preference, and a cool-only heat-curve correction.
- `docs/index.html` (as README)
  - now: and a contract comparison settles the month three ways so you can see what your tariff choice is worth.
  - true: and a contract comparison settles the month at hourly and at monthly average prices, and at a fixed price if you enter one, so you can see what your tariff choice is worth.
- `docs/index.html` (as README)
  - now: with a heavy-day (90th percentile) target so the second shower is not the one that runs cold.
  - true: and a heavy-day (90th percentile) target can be switched on so the second shower is not the one that runs cold.
- `docs/index.html` (DISCLAIMER.md holds the same sentence: change both)
  - now: Every saving, and every planned cost, is the output of a model computed against forecast prices and weather; cost totals use the measured draw where a power meter is set.
  - true: Every saving, and every planned cost, is the output of a model: plans use forecast weather and prices, the savings of a past month the prices that were published. Cost totals use the measured draw where a power meter is set.
- `docs/index.html` (data-copy)
  - now: Every sentence of fact on this page is quoted from the documentation, and a test refuses one the documentation no longer makes.
  - true: The facts on this page are quoted from the documentation, and a test refuses a quotation the documentation no longer makes.
- `docs/index.html` (data-copy)
  - now: Each document is a page of this site, built from its source in the repository, and changes only when that file does.
  - true: Each document is a page of this site, built from its source in the repository.
- `DISCLAIMER.md` (the page quotes it)
  - now: Every saving, and every planned cost, is the output of a model computed against forecast prices and weather; cost totals use the measured draw where a power meter is set.
  - true: Every saving, and every planned cost, is the output of a model: plans use forecast weather and prices, the savings of a past month the prices that were published. Cost totals use the measured draw where a power meter is set.
- `docs/setup.md` (line 9)
  - now: , which follows the same order the UI does
  - true: (delete)
- `docs/setup.md` (line 197; _MENU_NODES; R13-SETTINGS-TABLE may move it)
  - now: is the second page of the first group
  - true: is the third page of the first group
- `docs/setup.md` (line 263)
  - now: Submitting the page moves straight to a screen that reads your heat pump's own entities:
  - true: Before these questions, Quick setup opens a screen that reads your heat pump's own entities:
- `docs/setup.md` (line 279)
  - now: the wizard continues to the menu.*
  - true: Quick setup goes on to the house questions.*
- `docs/setup.md` (line 284)
  - now: is listed under the form, as `role → friendly name (entity id)`
  - true: is listed in the text above the form, as `role -> friendly name (entity id)`
- `docs/setup.md` (line 312)
  - now: and the flow continues to the menu.
  - true: and Quick setup goes on to the house questions (on the full path, to the menu).
- `docs/setup.md` (line 3)
  - now: Every screen Home Assistant shows when you add the Heat Pump Cost Optimizer, in the order you meet it, with a picture of each.
  - true: The screens Home Assistant shows when you add the Heat Pump Cost Optimizer, in the order you meet them, with pictures of the main ones.
- `docs/setup.md` (line 39)
  - now: so hourly forecasts are the one input it will not proceed without.
  - true: so it asks for hourly forecasts at set-up, as it does for a price source.
- `docs/setup.md` (picture text, line 321)
  - now: seven sliders for target, minimum, maximum, day and night comfort, and the day's hours
  - true: eight sliders for target, minimum, maximum, day and night comfort, the allowed drop below the minimum at night, and the day's hours
- `docs/setup.md` (line 326)
  - now: either the Quick setup questionnaire, or raw thermal values if you hold a real
  - true: either with *Describe my building*, a page of questions, or with raw thermal values if you hold a real
- `docs/setup.md` (line 356)
  - now: everything the wizard asked and more
  - true: everything the wizard asked but its first screen, which **Reconfigure** holds, and more

