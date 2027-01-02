## v12.0.0

**Combi tanks are now planned as hot water on top and heating water below, a new Set-up check compares what you entered with what your sensors recorded, and zone groups get their own setup pages.**

**Do first (combi tanks and `dhw_split` only):**
- Combi tank owners: make a backup before you update. If you go back to v11.3.5 without one, your tank is planned as two separate tanks of half the size.
- Combi tank owners: answer the repair notice *Tell us how your combi store behaves*. Until you answer, your tank is planned as hot water on top and heating water below. If your tank was already set as tank in tank, that is kept and no notice comes. *Hot water tank size* and *Buffer tank size* together are now the whole tank, half in each; correct them if you know better.
- Combi tank owners: check your temperature sensors. The hot water sensor is read as the upper part of the tank and the buffer sensor as the lower part, so they should sit there. A single sensor is now read as the hot-water part.
- Combi tank owners: check *Maximum buffer tank temperature*. Heating may now charge the heating part up to it (70 °C unless you changed it).
- Automations or templates that read the `dhw_split` attribute need changing. The attribute is gone.

**Changed behaviour:**
- Combi stores are modelled in two layers. The plan no longer runs a separate exchange step between space heating and hot water for them, and the learned time the pump takes to reach hot water now applies to them as it does to a separate tank.
- A combi store needs a throttling mixing valve, at least 100 L in its two parts together, hot water turned on and no wood coil heating the hot water. The settings pages refuse a combi setting that cannot work.
- When a disinfection cycle ends short because the *Maximum buffer tank temperature* of a combi store is below the disinfection temperature (for example 55 °C against the default 60 °C), a repair notice now says so. The settings pages also refuse a change that leaves that maximum further below what your hot water needs.
- On a combi store, the space-heating set-point written to the pump is capped at the store's maximum temperature.
- The pump control now works from tank, buffer, room and outdoor sensors read at most a minute before it acts, not only as they were at the last plan.
- Months counted before v12.0.0 show no savings figure any more, and neither does the month in which you install it. The reference that savings are counted against has changed, so those months keep their two cost columns only. The first figure comes with the next month.
- Combi tanks: hot water cost and energy are counted by what charging the hot water used, so they grow differently than before.
- The hot water setpoint advisor is not shown for combi tanks.
- Combi tanks: rooms are planned a little cooler than on v11.3.5, inside your limits and as in a house with separate tanks. Part of the saving below comes from this. In a simulated winter test the coldest hour of the night went from about 20 °C to 18.7 °C. If that is too cool for you, raise *Coldest acceptable temperature* or lower *Allowed drop below the minimum at night*.
- Known weakness: in simulated cold weather, combi houses with two zones run short of hot water more often than on v11.3.5. A repair is planned for the next round.

**New:**
- *Set-up check*, a new page in the options and weekly repair notices: nine checks compare your entries with the last ten days of sensor history, for example swapped supply and return sensors, one sensor chosen for two places, or a heat pump drawing more than its entered power. Nothing is changed unless you choose to apply a suggested figure.
- Zone groups have their own pages in setup and in the options, and their rooms and floors are computed exactly over each plan step.
- The *Learning Finalize Debug Collection* button is enabled by default on new installations; on an existing one, enable it yourself.
- New optional question: is an electric heater on the heat pump's power meter? The Set-up check needs it to judge the pump's power.
- The Set-up check also runs at every start, so a notice can come right after the update.

**Fixed:**
- Combi houses without a circuit around the mixing valve cost less to run on cold days: in a simulated house, over four days, such a house costs 37 % less to run than on v11.3.5 at -10 °C, 35 % less at 2 °C and 27 % less at 7 °C. If you answer that the whole tank is about equally warm, the same days cost 20, 2 and 12 % less; as tank in tank, 36, 31 and 30 %.
- Underfloor and radiator circuits: the check for a stopped heating loop is now one shared rule, and the pump is only taken to be off when a meter or the pump's running signal says so. In houses without a meter, saved emitter data from before this repair is dropped and learned again.
- The calculation of the flow temperature through a mixing valve in series no longer uses a fixed number of sub-steps; it picks the number from the store and the heat source.
- Changing the buffer tank size now resets the learned buffer heat loss to the new tank's starting value.
- The setup summary text about a wood furnace is translated in all languages and names the heating circuits.
- If the system kills the planning process, for example for lack of memory, the message now says so.
- *Download diagnostics* on the dashboard card opens the integration's settings page for users who are not administrators.
- The repair notices about the floor return temperature and a shared return sensor are replaced by the Set-up check, and old ones are cleared.
- The notice that a floor is piped straight to the tank is gone too.
- The what-if simulation counts a planned wood burn by how much of each step it covers.
- The savings backfill for scenarios ignores implausible long-term statistics.
- Planning when to heat the hot water up to the hour you need it takes less processor time; the plans are the same.
- The README now gives the number of entities that ship disabled as twenty, not twenty-one.

### Integration changes

- #5023 Adds the Set-up check, zone group pages and suggested figures.
- #5026 Exact zone-group step, the debug button enabled by default, and internal simplifications.
- #5025 Fixes a card box and plan-run bookkeeping.
- #5024 Fixes left over from v11.3.5 checks.
- #5030 Takes back a plan-search change from #5026 that made two-floor planning about twice as slow.
- #5033 Models combi tanks in layers, removes the `dhw_split` attribute and changes the savings reference.
- #5031 Late repairs: emitter evidence, combi limit and live sensor reading in pump control, buffer learning, diagnostics and texts.
- #5034 Last repairs before the release.

### Development and tests

- #5027 Test coverage and continuous-integration fixes.
- #5028 Records which files the tools' own tests read.
- #5032 Records the merges since v11.3.5.
- #5035 Closes the records of audit round 12.

## v11.3.5

**Hotfix for the Lovelace card syntax error introduced in `v11.3.4`, plus slow-device fallback.**

**Do first:** upgrade from `v11.3.4` to restore the Lovelace dashboard card.

**Fixed:** fixes the `Unexpected end of input` syntax error in `www/heatpump-optimizer-card.js` (#5022, verified by Playwright browser CI) and adds slow-device fallback handling (#5021).

### Integration changes

- #5022 Fixes the Lovelace card syntax error in `www/heatpump-optimizer-card.js` and updates translations, `.github/CODEOWNERS`, and guard checks.
- #5021 Adds slow-device fallback handling (`R12-OWNER-SLOW-DEVICE-FALLBACK`).

### Development and tests

- #5022 Restores green `tests / browser` and `governance / policy-docs` checks over `v11.3.4`.

## v11.3.4

**Combi tank physics and n-zone solver parity, cold-house emitter learning, circulation planning, platinum strict typing, card modules and docs polish, and full mutation/test hygiene.**

**Do first:** nothing is required. No setting is renamed or removed.

**Improved:** combi tank physics and multi-zone solver parity (#4952, folding #4871), cold-house emitter learning and diagnostics (#5016), circulation planning and emitter conductance/learned-edit simplifications (#4962, folding #4951), options schema, n-zone config flow, and assistant guide (#5017), dashboard card modules, product strings, comments, and docs polish (#5019), platinum strict typing quality scale (#4992), iOS dashboard card diagnostics (#5006), worker PYTHONPATH hardening (#5018), and Batch K fixes (#4997).

### Integration changes

- #4952 Fixes combi tank physics and restores multi-zone solver parity (folding #4871).
- #5016 Adds cold-house emitter learner and resolves Azure BLAS runner-conditional may-drift (Batch E v13).
- #4962 Adds circulation planning and folds emitter conductance, learned edits, and P03/P04/P05/P12/P16/P17 simplifications from #4951 (Batch H).
- #5017 Extracts options schema, updates n-zone config flow, adds assistant guide, and simplifies P11 (Batch P r8).
- #5019 Splits dashboard card modules and polishes docs, product strings, and comments (Unified Batch V r3).
- #5018 Omits `<config>/tests` from worker `PYTHONPATH` in `_worker_env()` (`hacs/default#14201`).
- #5006 Fixes iOS dashboard card diagnostics rendering.
- #4997 Applies Batch K fixes across thermal/DHW learning and tests.
- #4992 Achieves Home Assistant integration `platinum` strict typing quality scale.

### Development and tests

- #4967 Completes setup-tests P2 suite and pins mutation sites (r11).
- #4958 Reduces unpinned mutation survivors from 241 to 14 with zero production edits.
- #5015 Absorbs selftest fixes.
- #5013 Drops stale `entities.py` `_EC_DISPOSITIONS` entry and updates `winter/1z/dhw.solves` budget 1 -> 2.
- #5009 Classifies `dev/audit/config/bundles.json` in `tests/closure.py` and `tests/closures.json`.
- #5003 Cures `#4997` Batch K x `#4966` M8 `main`-red regressions and closures.
- #4999 Fixes `settings_index.py:403` entry type for `doc_claims.py`.
- #4995 Fixes `tests/features.py` dual-import `BlasThreadController` check and folds `entities.py`/`closures.json` cures.
- #4994 Registers `thermal_learning` in `features_freeze.py` model seam.
- #4993 Renames `_ThreadHandle._library` to `library` to clear `archscore.unread_private_globals`.
- #4989 Records delivery rows (autofix).
- #5010 Records delivery rows (autofix).

## v11.3.3

**Configurable night-minimum setback, confirmed DHW disinfection cycles, editable learned parameters, and cleaner learner/actuation internals.**

**Do first:** nothing is required. No setting is renamed or removed.

**Improved:** learned thermal parameters can be inspected and edited directly (#4971), night-minimum setback is configurable per household (#4964), DHW disinfection tracks confirmed cycles with clearer guard handling (#4970), learner state and actuation feedback transitions are cleaner across cycles (#4966, #4972), shortfall handling is simplified (#4977), the dashboard card splits into focused modules (#4973), and product strings and setup guides are clearer (#4965, #4968).

### Integration changes

- #4964 Adds configurable night-minimum setback and extracts the solve-frame data boundary (Batch L).
- #4970 Adds confirmed DHW disinfection cycle tracking and simplifies disinfection/guard paths (Batch M).
- #4966 Consolidates learner state readiness checks across startup and runtime paths.
- #4971 Adds direct editing of learned model values and simplifies tariff/model handling (Batch N).
- #4972 Improves actuation feedback across hold and release transitions.
- #4973 Splits dashboard card responsibilities into focused modules.
- #4977 Simplifies shortfall handling and moves stateless documentation assets (Batch O).
- #4965 Refines user-facing product strings and setup documentation (Batch 8).
- #4968 Aligns mechanics documentation and production code comments (Batch 9).

### Development and tests

- #4991 Pins `homeassistant==2026.12.4` in `tests/requirements-typing.txt` to match the current upstream stable release.
- #4988 Fixes `tests/closure.py` selftest matching of `closure.py select --diff` lines after #4983.
- #4987 Calibrates runner-specific stress and timeout limits and hardens harness regexes.
- #4985 Lands Round 12 round-end proposal triage and permanent planner/CI-ratchet updates.
- #4983 Adds batch-aware merge instruments and batch swimlane rendering on the plan page.
- #4955 Lands the stateless round playbook and governance class-closure checks (Tools Batch 4).
- #4963 Lands governance class-closure part 2, closeout tooling part 1, Round 13 n-zone design notes, and proposal triage framework (Tools Batch 6).
- #4961 Lands independent twin-finder pairing and seat/gate prediction helpers (Tools Batch 7).
- #4982 Expands install-replay testing across registered houses and diagnostics bundles and aligns test documentation (Batch U).
- #4959 Tags all 992 plant test cells with regime, validity, and capability metadata.
- #4974 Updates developer documentation to match current repository tooling.
- #4956 Updates nine pinned test-environment Python dependencies.
- #4975 Records which files the tools' own tests read.
- #4981 Records which files the tools' own tests read.

- Delivery record: the rows flushed for this release (#4976, #4984).

## v11.3.2

**Planning uses less CPU on slower machines by cutting repeated solver loop work.**

**Do first:** nothing is required. No setting is renamed or removed.

**Improved:** on slower machines such as a Raspberry Pi, the planner now makes far fewer redundant internal loop calls during optimization, reducing planning CPU time without changing heating or hot-water decisions.

### Integration changes

- #4947 Cuts repeated solver loop calls on slower machines and ports the fuse advisor onto the updated plan seam.
- #4957 Updates internal code comments across eight integration modules; no change in behaviour.

### Development and tests

- #4943 Records which files the tools' own tests read.
- #4944 Audit and planning tooling updates (batch 1).
- #4945 Audit and planning tooling updates (batch 2).
- #4946 Records which files the tools' own tests read.
- #4948 Records merged changes.
- #4954 Adds install-replay, finder-pair, and setup-test tooling plus documentation and test comment updates (batch 3).
- #4960 Records which files the tools' own tests read.

- Delivery record: the rows the stamp flushed before tagging (#4969).

## v11.3.1

**Why now tells the real reason the house is being heated, and a delayed switch of the heat pump no longer stops the learning for longer than needed.**

**Do first:** nothing is required. No setting is renamed or removed. If the card looks unchanged after the update, reload the browser without its cache.

**Fixed:** *Why now* could say "Keeping the house at target" while the house was heated early for the next day. It now names the zone, the temperature and the time the heating run is for, for example "Heating now so the upper floor stays above 18 °C at 14:00 tomorrow". Reported by an outside user.

**Fixed:** when the heat pump's minimum run or pause time delayed a switch, all learning paused until two plan intervals after the last attempt. Now only the measurements that overlap the delay are left out. Reported by an outside user.

**Fixed:** the learned internal gains no longer climb to their highest value in hours that were never measured.

**Changed behaviour:** a repair notice appears when the heat pump's return and the floor loop's return are set to the same sensor in a house with a buffer tank or a mixing valve, where the two temperatures differ. Nothing is blocked; check which sensor belongs where.

### Integration changes

- #4937 This merge holds the changes below.
  - Why now: the reason of a heating run is read from the plan itself, for each zone and for hot water apart, in all six languages.
  - Learning: a measurement is left out only where a delayed switch overlaps it.
  - Setup: the help text of the combi tank option says which kind of tank it is for.
- #4940 This merge holds the changes below.
  - Learning: a clock set back no longer teaches a wrong heat output; a zone group beside one with an unread thermometer now learns; a hot-water charge is settled 30 minutes after it ends.
  - Hot water: a disinfection stamped ahead of the clock no longer holds off the next one.
  - Prices: a price row that is plausible after the currency factor is kept, and the what-if preview refuses a wood price that is not a number in the allowed range.
  - Internal: special cases that gave no measured benefit are removed from the learners, the grid fee and the experiment.

## v11.3.0

**A heat pump the optimizer has switched off is switched on again when Home Assistant stops, and learning and costs read the power meter over the whole interval.**

**Do first:** nothing is required. No setting is renamed or removed. If the card looks unchanged after the update, reload the browser without its cache.

**Changed behaviour:** when Home Assistant stops or restarts while the optimizer has the heat pump's power switch off, the switch is now turned back on. Before, the pump stayed off for as long as Home Assistant was down. If you turned the switch off yourself, it is left alone. A power cut or a hard kill cannot do this. The pump then runs on its own control until Home Assistant is back, which can cost a little more when the stop falls in expensive hours.

**Fixed:** learning and the cost figures used the one power reading at the end of each interval. They now use the meter's mean over the interval.

**Fixed:** a planned hot-water run that the pump cannot start no longer takes that time from heating, and a compressor frequency target now matches the planned power.

### Integration changes

- #4935 This merge holds the changes below.
  - Devices: the power switch is handed back when Home Assistant stops; a frequency target between two learned points matches the planned power.
  - Learning and costs: the slab estimate, the heat-loss learning and the settled cost read the power meter's mean over the interval.
  - Planning: a hot-water run the pump cannot start leaves its time to heating; the price tiles and the fuse advice are calculated after the plan is shown and acted on.
  - Internal: the solve steps and the card's code are split into smaller parts; nothing looks or works differently.

### Development and tests

- #4898 Records which files the tools' own tests read.
- #4921 Corrects the architecture score used during development.
- #4924 Tests and development tools that stayed green although something was wrong.
- #4925 Records decisions.
- #4933 Records merged changes.
- #4936 Records decisions and the development plan.

## v11.2.0

**Held devices are handed back when the optimizer lets go, setup pages keep your answers, and sensors that stop working are reported.**

**Do first:** nothing is required. No setting is renamed and no published attribute changes.

**Handing back:** when the optimizer stops steering a switch, pump or number, it now puts back your own value once, and no longer switches a pump on from a value it could not read. Stopping Home Assistant still writes nothing.

**Setup pages:** a page saves only the fields it showed, "Continue setup" keeps the answers from Quick setup and the pre-fill, and saving the grid-fee page again no longer overwrites your edited fee rules with the catalogue's.

**Sensors:** a secondary sensor that stops reporting is now listed as an input problem.

### Integration changes

- #4923 This merge holds the changes below.
  - Devices: every held device is returned to its own value when the optimizer lets go; a repair or notice goes away when its cause ends; a compressor frequency range that is empty or reversed is refused.
  - Setup: each price source asks its own required field on its own page; Quick setup suggests the wood furnace that runs; the card sends only the settings you changed.
  - Inputs: secondary sensors join the input health check; a lost floor return clears; setting the clock back no longer stretches how old a plan may be.
  - Planning: a "what if" run while away keeps the mold floor the live plan uses.
  - Lighter: the plan is held once instead of four times; the sensors show the same rows as before.
  - Groundwork for more than two heating zones, including what each zone learns. No form writes it yet, so nothing changes.

## v11.1.1

**The plan is shown and acted on as soon as it is ready after a restart.**

**Do first:** nothing is required.

**Fixed:** after a restart the card could show "Fallback: pump's own curve" for half an hour or more although a plan was ready. The plan now shows and acts as soon as it is ready, the extra price calculations wait their turn, and a calculation that fails says so again instead of giving a plan without heating.

### Integration changes

- #4922 A finished plan is published and acted on at once after a restart; the extra price calculations no longer hold it back; a failed calculation is reported as failed.

## v11.1.0

**A dashboard card that states what it knows, the process view as a card of its own, and fixes to away recovery, cost and savings figures, learning and hot-water planning.**

**Do first:** nothing is required. No setting is renamed or removed. If a card or the card picker looks unchanged after the update, reload the browser without its cache.

**New card:** the process view can now be placed on a dashboard, as the card type `custom:heatpump-optimizer-process-card` ("Heat Pump Optimizer Process Card" in the picker). It is optional, has no controls, and like the view on the Setup tab it is BETA.

**Away with a return time:** the house stays set back longer and can be cooler at the return than before. It is planned to be at the minimum temperature an hour before the return.

**Changed sensors:** choosing another outdoor, supply, buffer, hot-water or wood tank sensor empties what was learned from the old one; a restart or an unavailable sensor empties nothing. Measurement experiments now recalculate at least every 30 minutes, whatever *Recalculate every* says.

**Restart and reload:** unloading now waits for a command that is still on its way before the pump is handed back, so a slow switch can make a reload take longer.

**Known issue:** a combi tank can still plan too little hot water when it is cold. The repair comes in the next releases.

### Integration changes

- #4919 This merge holds the changes below.
  - Away, manual plan and failed solves: heat for a return is bought in the cheap hours before it; a pinned step that could not run and a shortened expiry are said; a failed plan never replaces one that solved.
  - Cost and savings: a settled interval is priced quarter by quarter and booked in its own month; a kWh taken from a solar surplus costs the export compensation it gave up, in the bill lines, the savings, the plan cost and the summary text; the savings percentage is unknown when the thermostat cost is 0.01 or less, and is no longer clipped.
  - Hot water: where the integration commands the pump's duty, the plan no longer books a heating draw that no leg ran; while away, no hot-water draws are planned, and the legionella cycle stays; a hot-water block runs at 0.8 of nameplate or at the pump's minimum, whichever is higher.
  - Learning: heat loss and internal gains are fitted per hour of day, and each sample limit follows the update interval.
  - Inputs and clock: after the clock is set back, the external-heat fade and the early cut-off's hold no longer outlast their windows.
  - Unload and reload: every write in flight lands, the entry's other work ends, and only then is the pump handed back.
  - Groundwork for any number of heating zones. No form writes it yet, so nothing changes.
- #4920 The dashboard card states what it knows: the what-if money range has its signs, a missing minimum prints nothing instead of 0.0 °C, yesterday's replay compares cost and promise over the same intervals and says how much of the day was measured, a failed history request is retried, and the card editor does not save a refused value. In the process view the valves show which ways are open, each in the colour of its pipe, and water is no longer drawn running backwards through the hot-water coil or out of a mixing valve's inlet. The process view can be placed on a dashboard as its own card.

### CI, governance, and tooling

- #4862 Six blind spots of the architecture score are closed.

## v11.0.9

**Price and grid-fee handling, setup forms that check what they store, repair notices that say what happened, and corrected texts.**

**Do first:** nothing is required. Two changes can show up after the update: saving options, re-authenticating or assigning an entity is now refused when it would copy another entry's heat pump; and with frequency control on a compressor declared on/off, or with the older "clamp planned levels" option on, the integration stops writing a compressor frequency and the pump goes on under its own control. If your compressor is an inverter and you want frequency control back, set "Compressor runs below min power" (options, thermal model) to "Yes: modulating".

**Planning with a cost per compressor start:** every candidate plan is now compared with its starts counted, so the chosen plan can differ. With a capacity tariff as well, planning took between 0.6 and 1.5 times as many calculations as before in our tests.

### Integration changes

- #4918 This merge holds the four changes below and these. Setup and options: each price source is read the way the planning cycle reads it, and an unreadable one is a form error; an entry that duplicates another's plant is refused; refused values are named by label and accepted range in all six languages; hot-water windows kept from device pre-fill switch hot-water planning on. Repairs and services: with two entries, one no longer clears the other's repair notices; a repair states the temperature it actually writes, and warns when the set-point entity's maximum is too low; refusals name the cause in your language; overlapping hot-water and quiet windows are refused by every way of writing them; manual hot-water slots are refused without hot water; a refused Tibber sign-in is reported as that; repeated publish and write failures log once.
- #4809 Money, tariffs and prices: the capacity peak is charged against the right peak of the month, the capacity estimate no longer jumps with the number of peaks, the learned capacity limit is compared at the efficiency it was measured at, grid fees are priced across their boundaries and rate lines are read separately, and a price reply that does not cover the present, or holds absurd values, is no longer used.
- #4912 Twelve texts that could lead you to act on a wrong fact are corrected, in all languages: among them what Off and Observe write, what a factory reset keeps, the disinfection interval, and that the main-fuse amperes cap nothing until the guard is on.
- #4910 Groundwork for more than two heating zones. No form writes it and no model reads it yet, so nothing changes.

### CI, governance, and tooling

- #4858 The structure checks count every spelling their descriptions claim.

## v11.0.8

**What the pump is told and shows, comfort warnings, learner input checks, and joined tanks.**

**Do first:** if you left the two-zone model on Automatic and have saved only a floor-area share or a solar orientation, your house is planned as two zones after this update. To stay on one zone, set two-zone to Off.

**Grid fee entity:** if you use one and it is unavailable, stale or out of range, the plan prices those hours at the fixed fee alone, and no fee or savings figure is published or booked until it reads again.

**Disinfection with a combined tank:** the planned temperature on a disinfection day can now stop at 58.7 to 59.5 °C instead of 60 °C, because the plan now shows the heat the house draws in the same step. The heat delivered is the same.

### Integration changes

- #4855 Every live value is checked for age, unit and range before it is used. A source that is lost is shown as missing instead of held or replaced: no solar irradiance reading, no weather forecast (no invented 5 °C rows), an unreadable grid fee, export price, compressor frequency, heat meter or hot-water inlet.
- #4907 A command counts as done only once its entity can take it, and is retried otherwise. Whatever the integration has taken over is handed back when it stops writing, including after a failed update or an out-of-date plan. The heat-curve displacement sensor is unavailable when no heat-curve output is configured.
- #4845 Hot-water events are recorded when they happen: charging is judged from the end of the heating, short runs of the tank's electric booster are counted, the threshold for an unplanned charge follows the tank size, no COP is learned from a period with an unobserved mode change, and contradicting hot-water ceiling samples are reported instead of used.
- #4908 Joined tanks and coils: the model moves only the heat the pump can actually deliver into the other tank. Saving any value of the two-zone page on Automatic turns two zones on.
- #4911 The Driving grade splits prices correctly, and the first setup checks the currency of its scenario.
- #4915 Every learner takes a sample only when the same freeze rule allows it, and learned values follow their sensor when it is replaced. A refused reset leaves no undo point, and a settings reset keeps the fault texts. This merge also holds the five changes below.
- #4914 Each step's writes are delivered and reported, and nothing is learned from a pump that has just been switched on.
- #4879 A plan that has to break the comfort floor says so.
- #4880 The climate entity shows what the pump delivers now.
- #4913 A saved time without a time zone is read in the zone of its store.
- #4909 Debug bundles carry the forecasts each plan was solved with.

### CI, governance, and tooling

- #4888 Record formats are enforced and merge records are posted automatically.
- #4899 What a push publishes is read on every path.
- #4916 The push checks cover more cases.
- #4885 Merge and mandate checks refuse what their rules do not accept.
- #4849 A pull request's own structure rows are judged by their own change.
- #4917 Delivery records for the changes above.

## v11.0.7

**One set of plant physics, learned values that survive a restart, plans from one snapshot of the inputs, and a redrawn process view.**

**COP map:** a map with a value above the theoretical (Carnot) limit for its temperatures is now refused and the modelled curve is used instead. Correct that value to use your map again.

**Known issue:** a combi tank can plan too little hot water when the room temperature ceiling is low. The repair is being built.

Nothing else needs doing.

### Integration changes

- #4859 The plant model uses one version of each physical rule everywhere. A derated heat pump's COP never goes below 1, a circuit without a mixing valve takes no more heat than the supply limit allows, and a combi tank or wood coil gives no more heat than it holds. A fixed-speed heat pump with a derate no longer fails to plan.
- #4843 What the integration has learned is handled the same way everywhere: system identification and the learned room heat source survive a restart, a factory reset also clears the room heat source (and can be undone), a changed target temperature is recorded once and kept across a reload, and learning pauses when another source owns hot water.
- #4872 A plan and a what-if are each calculated from one consistent snapshot of the inputs. With fewer than four published price quarters, planning is refused as having no prices.
- #4905 When a drawing in the layout editor matches no layout, the suggested closest layout is one your setup can actually use.
- #4867 Process view: tanks are drawn to scale, a house circulation pump with no sensor is shown running and labelled as assumed, cooling is shown as cooling, and the stored-energy figure now counts the wood tank.

### CI, governance, and tooling

- #4870 Instrument fixes and tighter checks for known classes of fault.
- #4876 A check for background tasks that nothing owns.
- #4878 Closed gaps in the recurring-fault checks.
- #4887 Each documented refusal of the CI scripts has a test that triggers it.
- #4892 Usage and yield counts are collected from automated runs.
- #4901 Delivery records.
- #4903 Recorded owner rulings.
- #4904 Recorded why one recurring-fault check refused.
- #4906 Delivery records.

## v11.0.6

**Fixes for how your plant settings, times, modes, prices and sensors are read.**

**If an automation or template compares these sensor values, update it.** Predictive Optimization Insight reports "no_forecast" instead of "no forecast". Second Heat Source Status reports "availability_unknown" instead of "unknown". Pump Duty Step reports "unmeasured" instead of "unknown".

**The price source, Tibber token and weather forecast are now changed under Reconfigure**, not on the Sensors and entities page. Your stored settings are moved there automatically when the integration starts (config entry 7.2 to 7.3); you do not need to enter them again.

Nothing else needs doing.

### Integration changes

- #4852 Plant setup: features, weather curves, learning and sensor suggestions now follow the plant you have configured, for example two heating zones, hot water, or a pump that can only be switched on and off.
- #4808 Times and dates: stored and incoming times are read the same way everywhere, including across the summer-time changes, and absurd values no longer cause errors.
- #4853 Settings: each stored setting is read in one way everywhere, a damaged choice no longer stops the integration from starting, a settings reset keeps your sensor choices and tank set-up, and a climate entity used as the on/off switch is read and restored correctly around a block.
- #4842 Money and second heat source: savings scenarios use the right units and flag a currency mismatch, and the comparison with a second heat source prices the pump the same way the rest of the plan does.
- #4857 Modes: away, holiday, comfort and manual each keep their own temperature limits, the return from away aims at the comfort level for the time you come home, and manual pins now act in comfort and boost modes too.
- #4851 Sensors: names, icons, categories and values match what each entity reports, and the device is named after your setup's name. Entity IDs do not change.
- #4897 Saved learning: a stored file that cannot be read is no longer overwritten, damaged entries are dropped with a warning instead of stopping setup, and a factory reset is refused while stored learning cannot be read.

### CI, governance, and tooling

- Tooling, audit and record work with no change to the integration: #4779, #4780, #4782, #4814, #4830, #4831, #4834, #4839, #4840, #4841, #4844, #4846, #4848, #4850, #4856, #4861, #4863, #4864, #4865, #4866, #4868, #4869, #4873, #4874, #4875, #4877, #4881, #4882, #4883, #4884, #4886, #4889, #4890, #4891, #4893, #4894, #4895, #4900.

## v11.0.5

**Fixes for notifications, services, repairs and unusable input values (12 merges since v11.0.4).**

**One step if you use the blueprints.** Home Assistant does not update a blueprint you have already imported. To get the fixes below, open Settings, Automations & scenes, Blueprints, and choose Re-import blueprint for each one you use: notifications, notify when a manual plan takes over, charge an EV from grid headroom, economy mode through the evening price peak, and notify when wood beats the heat pump today. Your automations and their settings are kept.

Nothing else needs doing. Option keys and setup page ids are unchanged, so stored settings carry over.

### Integration changes

- #4847 Notifications and blueprints: the manual-plan notification is sent once per manual plan and no longer repeats each time a slot is released (#4459). The monthly receipt now says when wood could not be counted because it has no price; that sentence could never appear before (#4460). The stale-input notification handles a sensor whose time stamp is ahead of the clock (#4461). The blueprints' sensor pickers list only this integration's sensors (#4428).
- #4860 Services and repairs: a failed service call or a failed update is reported once in the log instead of twice (#4467, #4468). The setup tab's tank buttons keep the stored plumbing layout, and `apply_topology` accepts a call without `layout` (#4453). Number settings share one range check, so the limits read the same everywhere (#4694). Debug snapshots no longer contain values that are not valid JSON (#4466). The repair shown when a learned accuracy correction was undone now says what to check (#4470).
- #4811 Input values: a reading that overflows when its unit is converted is treated as missing instead of being passed on as infinity (#4501). The wood what-if refuses prices and amounts that give no finite answer (#4503). Tests now cover a set-point step of 0 and a missing mode sensor (#4720, #4723).

### CI, governance, and tooling

- #4825 `R12-INSTR-PREPR-SIMPLIFY`: opening or updating a pull request runs the scoped checks by default.
- #4827 Absorbed `main` measured self-test reads.
- #4829 `R12-INSTR-OWED-LINES`: a bookkeeping step after each merge and one contract for owed lines.
- #4832 `R12-OWNER-GENERALITY-MATRIX`: a deterministic all-pairs runner for setup combinations.
- #4833 Replay: declared the #3147 cost shift and widened the level-shift checks.
- #4835 A seeded suite of physical invariants for the thermal model, run in its own process.
- #4836 `R12-EVAL-CONVERGENCE-FIELDS`: a round cannot close while a group's convergence fields are missing.
- #4837 Delivery rows for #4826 and #4828.
- #4838 A mechanical verdict class for a red class ratchet.

## v11.0.4

**Process Flow overhaul PR 2 and the 0018 definition trim (2 merges since v11.0.3).**

No action is needed to update. Option keys and setup page ids are unchanged, so stored settings carry over.

### Integration changes

- #4828 Process Flow overhaul PR 2: the dark-mode model bar keeps its background, process-view and boost-pill colours follow the active card theme with readable contrast in light and dark mode, and the process diagram keeps its drawn size instead of shrinking to the card width (BETA badge from #4799 retained).

### CI, governance, and tooling

- #4826 `R12-0018-TRIM-DEFINITIONS`: amended decision 0018 escapes and coverage definitions, and added `reporting_pass` to `escapes.py`.

## v11.0.3

**Process Flow overhaul PR 1, test gates, and design-review-readiness PR 2 (4 merges since v11.0.2).**

No action is needed to update. Option keys and setup page ids are unchanged, so stored settings carry over.

### Integration changes

- #4821 Process Flow overhaul PR 1: D-2 Option B two-tank pipework and D-3 DHW pump parity (BETA badge from #4799 retained).

### CI, governance, and tooling

- #4817 `R12-SEAM-test-gates`: retention slope, full profile, warm stress, and replay invariants.
- #4818 Absorbed `main` measured self-test reads.
- #4824 `R12-DESIGN-REVIEW-READINESS` PR 2 (`ciproxy`, `head_ready`, shadow-first, mint-check).

## v11.0.2

**Main test-gate fixes, Round 12 evaluation, and design-review-readiness PR 1 (6 merges since v11.0.1).**

No action is needed to update. Option keys and setup page ids are unchanged, so stored settings carry over.

### CI, governance, and tooling

- #4801 Finalised Round 12 start evaluation (`EVALUATION.json`) at `v11.0.0`.
- #4816 Recorded autofix delivery rows for recent merges.
- #4819 Restored `tests / fast (3/4, 4/4)` checks after #4807 and #4812.
- #4820 Restored `tests / fast (1/4)` `features.py` freeze and registered #4812 fabric folds in the R11 barrier.
- #4822 Landed `R12-DESIGN-REVIEW-READINESS` PR 1 (`introduced-red`, `VERDICT_ALIASES`, `--verdict-aliases`, `--extra-ref`, and 2026-12-22 rulings).

- Delivery record: the rows the stamp flushed before tagging (#4823).

## v11.0.1

**Process Flow BETA badge & Round 12 seam fixes (15 merges since v11.0.0).**

No action is needed to update. Option keys and setup page ids are unchanged, so stored settings carry over.

### Integration changes

- #4799 Mark the Process Flow schematic view as BETA pending the Round 12 hydraulic and visual overhaul.
- #4806 Card visual seam: paint from integration tokens, separate labels, row-major Tab order, and editor help.
- #4805 Card data seam: align manual setpoint grid, validate currency, report wrong plan entities, and convert advisor temperature units.
- #4807 Solver publish seam: align published plan outputs with solved arrays and fix single-zone valved combi DHW accounting.
- #4810 Dead-state seam: remove unreachable dead state and keep `claims.py` aligned with `_OPTION_PAGES`.
- #4812 Learners/sysid seam fixes across admission, drift, and held-state learning.

### CI, governance, and tooling

- #4795 Pinned two mutation-nightly survivors (`0ce0b9e4`, `ea16c6a8`).
- #4797 Recorded Process Flow v11.0.0 shipped-defect RCA.
- #4798 Required rendered screenshot review across supported setup combinations on new or reshaped card/SVG views.
- #4800 Absorbed measured instrument self-test reads from `main`.
- #4802 Scrubbed scratch-root and host paths in Round 12 finder-cut artifacts.
- #4803 Spread D11.M4/M5 scopes over all three D11 seats by tool family.
- #4804 Updated plan HTML rendering for 3-fix/1-feature stamp cadence, zero SVG overlaps, and round-scoped phases.
- #4813 Autofix delivery rows for #4796, #4797, #4802, #4804, and #4806.
- #4815 Autofix delivery rows for #4799, #4805, #4807, and #4812.

## v11.0.0

**Round 11 closeout stamp: 31 merges since v10.4.22 (major version per audit-round numbering).**

No action is needed to update. Option keys and setup page ids are unchanged, so stored settings carry over.

### Integration changes

- #4333 Two-tank coupling and its effect on heat pump efficiency (part 1): thermal coupling between two tanks, max-outlet taper, charging offset learning, and two-tank plumbing topology answers (`R11-OWNER-TWO-TANK-COUPLING-COP`).
- #4359 Two-tank coupling part 3 and process view part 2 stacked on #4333 (`R11-OWNER-TWO-TANK-COUPLING-COP`, `R11-OWNER-SETUP-PROCESS-VIEW`).
- #4374 Setup pickers for the ten fan-out roles (`R11-OWNER-ROLE-SLOT-PICKERS`).
- #4356 Measured placement of mixing-valve position and scenario-price roles pinned in `tests/entities.py` (`R11-OWNER-ROLE-SLOT-PICKERS-P2`).
- #4715 HACS review fixes: removed flow text promoting another project and ensured circulation restore returns the pump to its prior state.
- #4355 Docs truth delta: verified shipped docs against every product merge since `2f8bf998` and refreshed `03-menu.png` (`R11-DOCS-TRUTH-DELTA`).
- #4784 Docs truth delta part 2: updated `configuration.md`, `dashboard-card.md`, `how-it-works.md`, and fixed `assistant_bad_format` across all six translations (`R11-DOCS-TRUTH-DELTA`).

### CI, governance, and tooling

- #4327 Lossless branch-pruning check with dry-run record (`R11-CLOSEOUT-BRANCH-CLEANUP`).
- #4332 Halved wall time for the coverage CI lane.
- #4336 Split per-script closure timings into individual files.
- #4337, #4358, #4714, #4776, #4785, #4794 Absorbed measured instrument self-test reads from `main`.
- #4344 Round 11 round-end proposal triage, first pass (`P801` to `P816`).
- #4351, #4413, #4774, #4788, #4789 Autofix delivery rows for merged PRs.
- #4357 Root-cause records for round-11 friction families.
- #4518 Class ratchet enumerators for open bug classes (`R11-CLASS-RATCHET`).
- #4775 Round 11 objective record under decision 0018.
- #4777 Round 11 state docs in the tree and `carry-loop-ledger` citation at its archive tag.
- #4786 Route mutation survivors refused by `mutation-ledger-push`.
- #4787 `nightly-ha` options menu save fix on floor and stable.
- #4790 `gate_lock`: hold unwinding signals across the `run_group` spawn.
- #4791 `nightly_ha`: republish every entity in `a16` after restoring the registry.

- Delivery record: the rows the stamp flushed before tagging (#4796).

## v10.4.22

**Patch stamp: 1 merge since v10.4.21: a masonry heater, stove or fireplace learns its own surface coefficient and decay time (`#4349`).**

No action is needed to update. Option keys and setup page ids are unchanged, so stored settings carry over.

### Integration changes

- #4349 A stored room heat source (masonry heater, stove, fireplace or other) learns its surface-to-room heat coefficient and its cooling decay time from its own surface readings, each clamped to a physical range, instead of keeping the preset values; a room-source slot pair across two zones hosts the source at the upper zone. Thanks to the outside contributor for this work (`R11-OUTSIDE-WOOD-MASONRY-HEATER-P2`).

## v10.4.21

**Patch stamp: 1 merge since v10.4.20: the six room-source entity roles appear as setup role slots (`#4353`).**

No action is needed to update. Option keys and setup page ids are unchanged, so stored settings carry over.

### Integration changes

- #4353 The room heat source A and B surface temperature, power and firing or on/off entities appear as role slots on the setup topology page, with labels in every translated language, so a room-source setup is assigned like the other roles (`R11-ROOM-SOURCE-ROLE-SLOTS`).

## v10.4.20

**Patch stamp: 1 merge since v10.4.19: the space circulation pump and the power guard follow a delivered holiday or away setback (`#4354`).**

No action is needed to update. Option keys and setup page ids are unchanged, so stored settings carry over.

### Integration changes

- #4354 While a holiday or away setback is delivered, the space circulation pump rule and the power-guard floor hold compare the house against the setback floor instead of the configured minimum, so a night planned down to the setback no longer keeps the pump on or releases the power guard; with no setback in force both behave as before, and the frost rail still turns the pump on at freezing outdoor temperatures (`R11-SETBACK-RUNTIME-RAILS`).

## v10.4.19

**Patch stamp: 1 merge since v10.4.18: the AI setup assistant answers visibly again (`#4352`).**

No action is needed to update. Option keys and setup page ids are unchanged, so stored settings carry over.

### Integration changes

- #4352 The card's AI setup assistant answers visibly: Ask shows a busy state while the call runs, then an outcome line (how many suggestions, how many were refused, or why there were none) above the suggestions, scrolled into view; on the options page a single AI Task entity is preselected and an empty submit is refused with a message (`R11-HOTFIX-AI-ASK-SILENT`).

## v10.4.18

**Patch stamp: 3 merges since v10.4.17: the climate entity is available again within minutes of a restart (`#4350`), comfort options accept a holiday pair inside the new comfort band (`#4339`), and each role slot's options picker offers every domain the slot accepts (`#4347`).**

No action is needed to update. Option keys and setup page ids are unchanged, so stored settings carry over.

### Integration changes

- #4350 After a restart, a cycle publishes returned sensor readings before its solve, so the climate entity is available again within minutes instead of waiting for the first plan.
- #4339 The comfort options accept a holiday temperature pair that lies within the new comfort band, instead of refusing it against the old band (`R11-OWNER-COMFORT-HOLIDAY-BAND`).
- #4347 Each role slot's picker in the options flow offers every domain that slot accepts, and the room thermometer picker uses the same filter (`R11-OWNER-ROLE-SLOT-PICKERS`).

## v10.4.17

**Patch stamp: 15 merges since v10.4.16: room-side masonry and stove heat sources (`#4301`), one consolidated settings menu (`#4324`), a card loading state while the integration starts (`#4341`), the legionella cycle completing and being recorded (`#4343`), the monthly savings sensor no longer reporting unavailable (`#4340`), integration unload no longer failing after a setup that did not finish (`#4338`), and one COP pricing pump heat in the hybrid source, wood advisor and plan chart (`#4330`, `#4348`).**

No action is needed to update. Option keys and leaf setup page ids are unchanged, so stored settings carry over.

### Integration changes

- #4301 Room-side heat sources, part 1: two independent masonry or stove heat source slots outside the hydronic loop, with their own options (`R11-OUTSIDE-WOOD-MASONRY-HEATER`, #4244).
- #4324 Options flow: the two settings menus become one navigable index of submenus and pages, with Back on every submenu (`R11-OPTIONS-FLOW-CONSOLIDATION`).
- #4331 Setup description: gains a plant model of parts, ports and pipes, as an additive `plant` key (`R11-OWNER-SETUP-PROCESS-VIEW`, part 1).
- #4341 The card shows "Home Assistant is starting..." and "Calculating the first plan..." instead of error text while the integration starts (`R11-OWNER-CARD-STARTUP-LOADING`).
- #4343 The legionella cycle completes and is recorded on a pump that honours its disinfection switch only in a hot-water mode (`R11-OWNER-LEGIONELLA-NEVER-COMPLETES`).
- #4340 The monthly savings sensor keeps its attributes and closed-month rows instead of reporting unavailable while the open month states no saving (`R11-OWNER-MONTHLY-SAVINGS-UNAVAILABLE`).
- #4338 Unloading the integration no longer leaves the config entry in a failed-unload state when scenario savings is enabled (`R11-HOTFIX-10416-FAILED-UNLOAD`).
- #4330 The hybrid source sensor and the plan chart price pump heat at one COP, so both name the same cheaper source on a step (`R11-OUTSIDE-HYBRID-SOURCE-P5`).
- #4348 The wood fuel advisor and the chart's hot-water heat price use the solve's derated COP (`R11-OUTSIDE-HYBRID-SOURCE-P6`, #4001).

### Evidence, tests and tooling

- #4328 User docs, blueprints and README re-verified against the code, with false or stale claims corrected (`R11-DOCS-TRUTH-AUDIT`).
- #4335 The five open code-scanning alerts fixed at their root in test and instrument code (`R11-HOTFIX-CODESCAN-1217`).
- #4345 `checkPrBody` refuses a Friction id that resolves to no policy file, and one Friction vocabulary is read by both checks (`R11-FRICTION-VOCABULARY`).
- #4326 The closeout instrument's dry plan reads pull requests and issues over REST, so it runs in a cloud seat (`R11-CLOSEOUT-CLEANUP`).
- #4334 The real-Home-Assistant nightly lane's A9 check waits for background tasks before sampling (`R11-CLOSEOUT-CLEANUP`, part 2).
- #4342 Delivery rows for #4324, #4326, #4328, #4330, #4331, #4334, #4335, #4338, #4340, #4341 and #4343.

## v10.4.16

**Patch stamp: 3 merges since v10.4.15: scenario savings, which tracks what an alternative tariff would have cost, with a backfill and an offer flow (`#4298`), setup topology role slots decoupled from controller roles (`#4321`), and a faster Home Assistant start-up that no longer waits on the first refresh (`#4329`).**

No action is needed to update.

### Integration changes

- #4298 Scenario savings: tracks what a counterfactual tariff would have cost against your actual cost, with a history backfill and an offer flow (`R11-OWNER-SCENARIO-SAVINGS`).
- #4321 Setup topology: role slots decoupled from controller roles (`R11-OWNER-TOPOLOGY-ROLE-SLOTS`).
- #4329 Home Assistant start-up no longer waits on the first refresh (`R11-HOTFIX-STARTUP-TRACKED-REFRESH`).

### Evidence, tests and tooling

- None beyond the integration changes above.

## v10.4.15

**Patch stamp: 4 merges since v10.4.14: the AI setup assistant's third part, which asks a Home Assistant AI Task entity for suggested settings (`#4325`), and the second heat source's fourth part, which settles hybrid fuel and savings (`#4295`).**

No action is needed to update. The AI setup assistant stays opt-in and sends nothing until you choose an AI Task entity and ask it.

### Integration changes

- #4325 AI setup assistant, part 3: suggested settings from a Home Assistant AI Task entity, on the options page and as a setup step, beside part 2's copy and paste (`R11-AI-SETUP-ASSISTANT-P3`).
- #4295 Second heat source, part 4: plans hybrid fuel at the active source's price and settles hybrid fuel and savings (`R11-OUTSIDE-HYBRID-SOURCE-P4`, #4001).

### Evidence, tests and tooling

- #4319 Replay cycle cost: loop-thread creep paid in code (`R11-HOTFIX-REPLAY-CYCLE-COST`).
- #4323 Delivery rows for #4297 and #4320.

## v10.4.14

**Patch stamp: 4 merges since v10.4.13: a second heat source sensor with diagnostics, a summary and a heat-price series (`#4297`).**

No action is needed to update.

### Integration changes

- #4297 Second heat source, part 3c: a Second Heat Source sensor with diagnostics, a summary and a heat-price series, shown on the card (`R11-OUTSIDE-HYBRID-SOURCE-P3C`, #4001).

### Evidence, tests and tooling

- #4317 Replay cost class rule, part 2: the nearest-outer-class fallback and bounded per-class supersession (`R11-REPLAY-COST-CLASS-RULE`).
- #4320 Absorb main's measured self-test reads.
- #4322 Delivery rows for #4317.

## v10.4.13

**Patch stamp: 4 merges since v10.4.12: the AI setup assistant's second part, which suggests settings from an exported brief (`#4314`), and the replay cost class rule's first part (`#4315`).**

No action is needed to update.

### Integration changes

- #4314 AI setup assistant, part 2: suggest settings from an exported brief (`R11-AI-SETUP-ASSISTANT-P2`).

### Evidence, tests and tooling

- #4315 Replay cost: the replay_cuts verdict substitutes the perturbed first cut (class rule p1, `R11-REPLAY-COST-CLASS-RULE`).
- #4316, #4318 Absorb main's measured self-test reads.

## v10.4.12

**Patch stamp: 8 merges since v10.4.11: self-priced hot-water rounds for descended wood-tank coil arms (`#4296`), a barrier on unplanned hot-water learner consumers (`#4308`), refreshed card screenshots and docs (`#4307`), and Antigravity seat tooling (`#4302`).**

No action is needed to update.

### Integration changes

- #4296 Ship a self-priced hot-water round for descended wood-tank coil arms (`both`, `operand`, `unpriced`) without `_co_optimize` coil replans (`R11-ZERO-POWER-BUILDS-T3`).
- #4308 Barrier unplanned hot-water learner consumers, with its root-cause analysis (`R11-N-CONFOUNDED-LEARNER`, #3760).

### Documentation

- #4307 Refresh card screenshots, SVGs and docs sizes (`R11-DOCS-SCREENSHOTS-CARD`).

### Evidence, tests and tooling

- #4302 Add generated Antigravity `.agents/` skills, the hooks bridge and policy wiring (`R11-ANTIGRAVITY-PORTS`).
- #4312 Record the round-11 reintake judge register.
- #4310, #4313 Absorb main's measured self-test reads.
- #4311 Record delivery rows for #4307 and #4310 (autofix).

## v10.4.11

**Patch stamp: 9 merges since v10.4.10: user solar forecast sensor option (`#4294`), two-zone lower-zone learner at rest (`#4290`), refreshed setup screenshots and docs (`#4304`), and Antigravity seat tooling (`#4300`, `#4299`, `#4306`).**

No action is needed to update. To use your own PV production forecast, pick one or more forecast sensors under the solar PV options page (`pv_forecast_entities`); the built-in PV model remains the fallback for any step the forecast does not cover.

### Integration changes

- #4294 Add the optional `pv_forecast_entities` solar forecast option (Solcast `detailedForecast`/`detailedHourly`, Open-Meteo `watts`, or plain `forecast` attributes), mapped by timestamp with per-step fallback to the built-in PV model, staleness gating, diagnostics redaction and translations (`R11-OUTSIDE-SOLAR-FORECAST-SENSOR`).
- #4290 Open the carried lower zone at rest and propagate the unsensed slab from learners opening the lower zone (`R11-D12-TWOZONE-LEARNER-P2`).

### Documentation

- #4304 Refresh setup screenshots, the supported-installs table and reader docs (`R11-DOCS-SCREENSHOTS`).

### Evidence, tests and tooling

- #4300 Support Antigravity host binaries, compaction boundaries, telemetry and privacy guards in seat instruments (`R11-ANTIGRAVITY-INSTRUMENTS`).
- #4299 Port the Antigravity orchestrator plugin helpers into tracked seat instruments (`R11-ANTIGRAVITY-PORTS`).
- #4306 Absorb main's measured self-test reads.
- #4303, #4305 Record delivery rows for the merges above (autofix).

- Delivery record: the rows the stamp flushed before tagging (#4309).

## v10.4.10

**Patch stamp: 4 merges since v10.4.9: buffer-room temperature sensor fallback (`#4154`), DHW-path energy guess seed (`#4293`), cold-rank dead helper removal (`#4289`), and CI flake hardening (`#4291`).**

No action is needed to update.

### Integration changes

- #4154 Add optional buffer-room temperature sensor entity with numeric fallback in the config flow and optimization inputs (`R11-D12-tank-ambient-entity`).
- #4293 Add a `0.20x` smooth-guess energy seed in the DHW-path first space solve and re-derive the `#921` stop-rule check (`R11-D0-GUESS-ENERGY-SEED`).
- #4289 Remove the `_off_breaches_` helper so an all-off plan that misses hot water can be ranked (`R11-COLD-RANK-BOUND-REMEASURE`).

### Evidence, tests and tooling

- #4291 Harden CI workflows and checks against runner flakes.

## v10.4.9

**Patch stamp: 2 merges since v10.4.8: performance-map COP source card display and dateless replay fixture placeholders.**

No action is needed to update.

### Integration changes

- #4282 Display the COP source on the card when a performance map is in force (`R11-OUTSIDE-COP-SOURCE-CARD`).

### Evidence, tests and tooling

- #4287 Replace dated replay fixture data, coordinates, and entity IDs with dateless placeholders.

## v10.4.8

**Patch stamp: 2 merges since v10.4.7: DHW-path first space-solve basin alignment and options-flow building page save-table consolidation.**

No action is needed to update.

### Integration changes

- #4240 Align the DHW path's first space solve with the seven-start smooth-guess and thermostat-reference energy seeding (`R11-D0-SOLVER-BASINS-P2`).
- #4271 Consolidate the options-flow building save path through the shared `_SAVES` table with `_building_finish` validation (`R11-AI-SETUP-ASSISTANT` part 1).

## v10.4.7

**Patch stamp: 4 merges since v10.4.6: hybrid second heat source enabled (`#4001`), diagnostics/coordinate/export hardening, restart carry fix, and delivery rows.**

No action is needed to update.

### Integration changes

- #4273 Hybrid second heat source, part 3b (`#4001`, Markus8510): configuration options, cost and availability entities, card health labels in six languages, and replay coverage make the hybrid source mode reachable.
- #4286 Diagnostics away-entity redaction, Open-Meteo coordinate rounding to two decimal places, MySQL export URL parsing hardening, and hash-pinned tooling installs.

### Evidence, tests and tooling

- #4285 Record the `#3529` / `#4265` reconnect startup write requirement across restarts past 600 s.
- #4284 Delivery record rows for `#4276`, `#4279`, `#4281`, and `#4283` (`autofix`).

## v10.4.6

**Patch stamp: 13 merges since v10.4.5: observed COP sensor input and learner switch, hot-water shortlist pricing and all-off commit guard, clamped-floor cap source guards, and actual-duty signal reading, plus tooling and CI absorption.**

No action is needed to update.

### Integration changes

- #4175 Add an observed COP sensor (`heat_pump_cop_entity` with `heat_pump_cop_source` auto/meter/estimate and `heat_pump_cop_sees_dhw`) and a switch to turn the COP learner off (`#4002`, requested by Markus8510).
- #4254 Price any hot-water shortfall left by a hot-water candidate walk (`dhw_breach_cost`) in both `_better_objective` and `_hot_water_better`.
- #4183 Hot-water commit-stage selection (`_lowest_arm`) withdraws the all-off plan when its walk falls more than 0.05 K under requirement and the descended candidate stays within 0.05 K.
- #4276 Clamped (on/off) compressor installs: cap sources no longer generate sub-floor caps from the operating envelope, silent windows below the compressor floor are refused, and single low-cap steps no longer re-rate the learned envelope (part 1 of 2).
- #4281 Metered-heat duty dwell and flow-meter runtime read the actual-duty role signal before the operating-mode select (`#4243`), and heating passes no longer cut a running hot-water charge when `dhw_enabled` is false.

### Evidence, tests and tooling

- #4283 CI self-test closure table absorbs main's measured self-test reads.
- #4280 Delivery record rows for `#4175`, `#4183`, `#4254`, `#4259`, `#4261`, `#4275`, `#4277`, and `#4278`.
- #4279 CI self-test closure table absorbs main's measured self-test reads.
- #4278 Bump the GitHub Actions group (4 updates) with the `setup-node` pin in `tests/entities.py` (supersedes `#4274`).
- #4277 `prepr --self-test` re-records `tests/structure_budgets.json` against the 6d fixture's `origin/main` tree.
- #4275 Bump the pip group in `/tests` (14 updates).
- #4261 Merge train orders within a tier by blast rank (`Train.drain_order`), landing merges that stale fewer open PRs first.
- #4259 Rewrite the `tests/features_surface.py` `_SP_ONLY_SLOTS` bare-template regex without a nested quantifier to fix CodeQL #74 (`py/redos`).

## v10.4.5

**Patch stamp: 6 merges since v10.4.4: find any setting from the options menu, the pump select is no longer handed back to Heating + DHW on a restart, hot-water duty is read from a running signal, and fixes for two-zone, clamped and peak-guard setups.**

No action is needed to update.

### Integration changes

- #4256 The options menu can find a setting by name and show all settings as text, each value next to the page that holds it, in all six shipped languages (#4244, requested by joonas141).
- #4265 A restart or reload no longer hands the heat pump's operating-mode select back to Heating + DHW: the unload defers that hand-back for five minutes, and a setup of the same entry inside that window keeps control. Removing or disabling the integration still hands it back at once (#3529, reported by Bankaifan).
- #4258 Hot-water duty is read from a running signal, not from the operating-mode select alone (#4243, reported by nickles-lee).
- #4252 Two-zone installs with an indoor sensor but no lower-floor sensor carry the modelled lower zone between intervals, so they no longer book false heat loss.
- #4179 On a clamped (on/off) install, a power cap below the pump's minimum power now turns the pump off at that step and reports the shortfall, instead of running it above the cap.
- #4155 The peak guard options are offered only where the guard has something to act on (hot water enabled, or a heat-curve output configured); without one, the guard no longer latches and setup logs why it is dormant.

## v10.4.4

**Patch stamp: 9 merges since v10.4.3: the floor-slab heat estimate is kept across a restart, and repair notes name the heat pump's mode in the user's language.**

No action is needed to update.

### Integration changes

- #4251 The floor-slab heat estimate is kept across a restart or reload in its own store file, advanced toward the room temperature over the time Home Assistant was offline; a record older than the slab's response time, or stamped ahead of the clock, is refused and the usual seed is taken. A floor-return reading is ignored while the mapped space circulation pump reads off (#4239, reported by magdalenapavelkova).
- #4247 A repair note that names the heat pump's mode (cooling, cooling kept, mode unreadable) now names it in the user's language in all six shipped languages, instead of an English word inside a translated sentence.
- #4249 Hybrid second heat source, part 3a: its state, its two switches ("Second Heat Source" and "Second Heat Source Manual Control"), their store and the learning-freeze rows. Nothing in this part is reachable yet: no option enables the mode until a later part (#4001, requested by Markus8510).

### Evidence, tests and tooling

- #4268 A test-local name in the diagnostics collection test is renamed so it no longer shadows a production name, restoring main's closures check.
- #4255 Root-cause record for D12 setup matrices written in prose rather than joined to the enumerated set they claim, with its probes.
- #4269 The CI self-test closure table absorbs the self-test reads measured on main's push runs.
- #4266 Delivery record: rows for #4247, #4249, #4251, #4255, #4264 and #4268.
- #4270 Delivery record: row for #4269.
- #4264 Round-11 evaluation revision 7 grades the objects added since the last review and repoints stale builders.

## v10.4.3

**Patch stamp: 6 merges since v10.4.2: a hot-water window binds from the step it opens in, the meter's running threshold clears the learned idle draw, and the heat-curve learner stays off when nothing applies its bias.**

No action is needed to update.

### Integration changes

- #4253 A hot-water window that opens between two 15-minute boundaries (for example 13:40-13:55) now binds from the step it opens in, so the tank is ready by the time typed instead of up to 14 minutes after (#4242, reported by nickles-lee).
- #4226 The meter's running threshold is raised above the learned idle draw (capped at the configured minimum), so a pump whose standby draws more than half its minimum is no longer counted as running and no longer books a start on every standby/run transition.
- #4159 The heat-curve learner collects no evidence and moves no bias unless a sink applies it (an ECL110 command topic or the curve entity); with none stored it no longer publishes a bias nothing applies or logs one as applied.

### Evidence, tests and tooling

- #4250 The nightly Home Assistant run checks the typing pin against the latest stable Home Assistant and refuses a pin behind it; an unreadable stable version only warns.
- #4260 The owner-only probe exempts the local session-messaging token by its exact name.
- #4257 The merge-main bot leaves a head that holds a merge verdict untouched, so the head stays on its verdict until its merge turn.

## v10.4.2

**Patch stamp: 6 merges since v10.4.1: the hot-water leg minimum is raised to at least an approach time learned per install (up to 15 min), and failure messages are translated into the user's language instead of splicing English text.**

No action is needed to update.

### Integration changes

- #4224 The optimizer learns, per install, how long the pump takes to bring the supply temperature up to the tank at the start of a hot-water charge, and raises the hot-water leg minimum to at least that approach (capped at 15 min) so a short charge is not cut before it delivers heat (#3529). It rides the existing hot-water leg minimum: with *mode_leg_dhw_min_minutes* at 0 it stays off, and there is no new setting. An install that never learns an approach behaves as before.
- #4222 Known failure causes (update failed, Tibber sign-in and fetch failures and the like) are shown as a sentence in the user's language (en, sv, de, da, fi, nb) with the numbers or entity ids filled in, instead of splicing the English cause into a translated message. An unrecognised cause keeps its English text behind a fixed "technical detail" mark (#3798).

### Evidence, tests and tooling

- #4248 The staleness guard on input readings is pinned by tests at every place the coordinator reads one, so a stale hot-water, buffer, power or energy reading can no longer reach the plan as current unnoticed.
- #4203 The governance self-test job on main runs inside its time limit.
- #4234 Main's measured self-test reads are absorbed into the scoped-CI table.
- #4235 Delivery-status rows recorded for the previous window's merges.

## v10.4.1

**Patch stamp: 8 merges since v10.4.0: a hot-water charge the pump starts after a restart is no longer cut by the first heating write, the hot-water draw learner books each charge episode by the heat counter, the lower setpoint stays within the maximum temperature, and a refused what-if never shows server English.**

No action is needed to update.

### Integration changes

- #4223 A hot-water charge the pump started on its own after a restart is no longer cut by the first plan's heating write (#3529). A new optional input, *Duty under way*, takes the pump's operating-state sensor; with *Pump duty control* at Control and hot water planned, such a charge is kept for the shortest hot-water leg and ends as soon as the sensor leaves hot water. Installs without the sensor behave as before.
- #4173 The hot-water draw learner books each charge episode's draw by the heat counter's energy balance, so the start dip of a charge the plan never flagged is no longer learned as a draw (#3769). Without a heat counter that sees hot water it books as before.
- #4148 On two-zone plants the published lower-zone setpoint (`lower_floor_setpoint`) no longer reads up to 1.0 K above the configured maximum temperature; both zones map the one power schedule onto the minimum-to-maximum range. Display only: the plan and the values written to the pump do not change.
- #4237 A refused what-if simulation never shows the server's English text in the card (#3798); a solve failure with no message is refused like every other solve failure, in the user's language.

### Documentation

- #4246 `docs/configuration.md` gains *A mode select you built yourself*: how a mode `select` built in ESPHome or a template is read today (part 1 of 2 for #4243).

### Evidence, tests and tooling

- #4241 The dependency graph is submitted on the daily run too, after its check, so a lost push event costs at most one red check.
- #4231 Every mutation site in `comfort_band.py` is killed and pinned by boundary tests.
- #4245 The recorded replay CPU budget is re-derived over the two solver changes that raised it, and the replay job's time limit moves to 79 minutes.

## v10.4.0

**Minor stamp: 3 merges since v10.3.1: the optimizer carries a priced second heat source (the first part of the hybrid-source request, #4001), a refused system-identification cause shown in the user's language, and the feature tests back under their frozen size.**

No action is needed to update.

### Integration changes

- #4202 Hybrid heat source, part 2: the optimizer's forecast and horizon carry a priced second source and its fuel cost per kWh of heat; a step with no finite, non-negative cost gives that source no capacity. External-heat readings take the value the input reader already converted. The source is not yet offered in the configuration; later parts add it.
- #4219 The refused system-identification cause is shown in the user's language instead of English.

### Evidence, tests and tooling

- #4238 `tests/features.py` is back under its frozen line budget, clearing main's red.

## v10.3.1

**Patch stamp: 16 merges since v10.3.0: Finnish, Norwegian and Danish translations, store loaders that drop one bad record instead of a whole month, a non-store buffer named for what it is, and the lower-floor learner gated on an indoor sensor.**

No action is needed to update.

### Integration changes

- #4192 Finnish, Norwegian (bokmål) and Danish translations: `fi.json`, `nb.json` and `da.json` carry every `strings.json` key, and the narrative, preset warning and topology texts gain the three languages.
- #4221 The store loaders drop a single malformed record and keep its container: one bad ledger line no longer quarantines its whole month.
- #4211 A buffer that is not a store is named "System water" in the text summary and the other views that apply the `buffer.is_store` rule.
- #4216 The lower-floor learner no longer learns without an indoor sensor, where the replay coupled its prediction to a stand-in upper zone.
- #4232 `silent_mode.py`'s step-cap guard is pinned by tests that see a moved bound.
- #4233 `config_flow.py`'s mutation sites are killed and pinned; an unused options-flow view is removed.

### Evidence, tests and tooling

- #4229 Root cause of main's closures red on `verify_eight.py`.
- #4230 `verify_eight.py` joins `tests/entities.py`'s recorded closure.
- #4227 CI absorbs main's measured self-test reads.
- #4212 Instrument self-tests read their own caps, not the live ledger.
- #4130 Every mutation survivor is routed to a classification.
- #4208 The nightly coil-wood checks pair the published build by identity.
- #4164 The documentation is brought to the code.
- #4236 Roster: R11-D4-WHATIF-REFUSED-TEXT landed.
- #4139 Site dependency: mermaid 12.3.0 to 12.4.1.
- #4141 Test dependency: playwright 1.65.1 to 1.65.2.

## v10.3.0

**Minor stamp: 21 merges since v10.2.6: the card's plan chart can show the price of a kWh of heat per step (outside request #4167), an optional house-circuit flow meter, firewood's cost subtracted from the saving, and fixes for idle-draw learning and installs without indoor readings; the rest is plan page, CI and tooling.**

No action is needed to update. The new heat-price series is hidden by default; the house-circuit meter is optional.

### Integration changes

- #4201 The solver publishes the COP it priced each step at, and the plan views add a `heat_price` per space and hot-water step (price divided by that COP; empty while the pump is cooling). The card draws two hidden-by-default series, `heat_space` and `heat_dhw`, on the price axis (R11-OUTSIDE-THERMAL-PRICE, closes #4167).
- #4200 An optional house-circuit flow meter is read at the replay's emitter node, with three options-flow slots, and system identification books the pump's measured heat per sample (R11-OWNER-FLOW-METER-HEAT-P2).
- #4067 Firewood's cost is subtracted from the planned and monthly saving at the configured firewood price, labelled estimated; a per-source fuel interface carries it, with wood as its first supplier (R11-OWNER-WOOD-COST-SAVING).
- #4195 On a control surface no flow set-point drives, an interval the plan left idle teaches the idle draw, so standby consumption is no longer booked as space draw (R11-D12-idle-floor).
- #4120 With no fresh indoor reading, the room temperature is no longer seeded with the 21.0 default (R11-D12-no-indoor-house); the seed change itself shipped earlier, with #4136 in v10.2.5.
- #4205 A hot-water share entered from running heating that an idle step ends is treated as a cut-short charge in the minimum-run rule (R11-OUTSIDE-RUNS-RESIDUE carry 3).
- #4153 Mutation pins for the coordinator and repairs survivors (R11-MUTPIN-coordinator, R11-MUTPIN-repairs).

### Evidence, tests and tooling

No change to the integration's behaviour.

- #4220 plan page: Gantt accepts a lapse after its slip; plan beat and page read liveness.
- #4213 the round-11 fold-in triage record.
- #4214 CI absorbs main's measured self-test reads.
- #4163 the test-barriers reintake.
- #4215 beatd's group kill survives a PermissionError.
- #4218 mutation table baseline.
- #4217 fixer and fix-review read the prehandoff check lines.
- #4138 the nightly mutation drain is planned once and nightly lanes gate on moved inputs.
- #4209 audit scope recut for dev/audit/harnesses.
- #4210 guard_pins reads the System water heading for a non-store buffer.
- #4193 internal mirror update.
- #4207, #4225, #4228 record: delivery rows.

## v10.2.6

**Patch stamp: 11 merges since v10.2.5: `set_thermal_parameters` refuses hot-water keys on an install without hot water and takes an optional `entry_id`, setup and health text follows the install's layout, and two catalogue descriptions name the wood-mix probe; the rest is the plan page, CI and tooling.**

No action is needed to update.

### Integration changes

- #4194 `set_thermal_parameters` refuses `dhw_windows` or `dhw_tank_volume` when an entry the call reaches has no hot water, before anything is written; the service takes an optional `entry_id`, as `set_boost` and `apply_schedule` do (R11-D12-apply-schedule-dhw, part 2).
- #4196 User-facing text matches the code: the window refusals fall back to the catalogue English, an install without a store buffer names it "System water", two catalog layouts take positional wording when the install's floor answer contradicts the emitter named, and the health page names the floor-loop return probe by the lower-zone answer (R11-SEAM-product-text).
- #4198 The `buffer_tank_temp_entity` and `valve_outlet_temp_entity` descriptions name the buffer probe as the heat-pump side of the wood mix without the two-tank model, in strings.json, en, sv and de (R11-D12-WOOD-MIX-PROBE-TEXT).

### Evidence, tests and tooling

No change to the integration's behaviour.

- #4146, #4149 mutation pins for the topology and sensor survivors.
- #4172 plan page: capacity pauses, capacity-aware replan and cost recalibration.
- #4178 train throughput, part 1: post-merge bookkeeping off the merge path, proof push before pre-approval.
- #4197 solver basins: the per-seed basin harness; no production line changes.
- #4199 `codescan_wait` reads an earlier-attempt codeql job as carried over.
- #4110, #4204 record: delivery rows.

## v10.2.5

**Patch stamp: 13 merges since v10.2.4: fixes for installs without indoor learners and the card's charge slots, and store cell-loader contract tightening; the rest is CI and tooling.**

No action is needed to update.

### Integration changes

- #4136 Installs without indoor learners (R11 D12 no-indoor learners).
- #4174 A harness for the DHW-path space solve seeds; no production change.
- #4169 The card's charge slots get a minimum tap size.
- #4170 Store cell-loader hardening: tighten night-register bounds, pair-integrity domains, and floor comments.

### Evidence, tests and tooling

No change to the integration's behaviour.

- #4161, #4162, #4189 mutation pins for the narrative, manual_plan and optimizer survivors.
- #4180 a cheaper runs commit stage and the carries it leaves.
- #4187 prompt-cache ordering for cloud fires.
- #4188 CI ratchet hotfix (D09).
- #4190 toolchain freshness, part 2.
- #4191 CI rate budget, part 2.
- #4171 record: delivery rows (autofix).

## v10.2.4

**Patch stamp: 15 merges since v10.2.3 (`git log --first-parent --format=%s v10.2.3..HEAD | grep -c '#'`): a hybrid heat-source feature, hot-water and card-chart fixes for installs without those parts, and corrected user-facing text; the rest is CI and tooling.**

No action is needed to update.

### Integration changes

- #4106 Hybrid heat source (R11-OUTSIDE-HYBRID-SOURCE).
- #4118 "Save as my schedule" and `set_thermal_parameters` store no hot-water key on an install without hot water (R11-D12-apply-schedule-dhw).
- #4157 The card chart's recorded-past rule is applied by part (R11-D12-card-chart-parts).
- #4104 User-facing text fixes across the catalogues (R11-SEAM-product-text).
- #4166 The unload reap (R11-REINTAKE-unload-reap).

### Evidence, tests and tooling

No change to the integration's behaviour.

- #4156, #4143 mutation pins for sysid and snapshots.
- #4127 churn guard: main absorbs are held for churning PRs.
- #4177 cloud fires paced against the shared token's rate bucket.
- #4181 CI queue: a stale pin keeps its red while a code unit at the head is running (#3885).
- #4176 habluetooth held at 7.1.3 in the pip group bump.
- #4182 D5 seat s6 re-cut so main's instrument self-tests pass.
- #4184, #4185, #4186 absorb main's measured self-test reads.

## v10.2.3

**Patch stamp: 14 merges since v10.2.2 (`git log --first-parent --format=%s v10.2.2..HEAD | grep -c '#'`): the external-heat detector reads the wood plant as built; the rest is the supported-installs matrix, mutation pins and toolchain tooling.**

No action is needed to update.

### Integration changes

- #4147 Wood plant, part A (R11-D12-wood-plant): the external-heat detector reads the plant as built.

### Documentation

- #4132 Supported installs (R11-DOCS-SUPPORTED-INSTALLS): the supported-installs matrix in the README is derived from the code.

### Evidence, tests and tooling

No change to the integration's behaviour.

- #4168 solver seam mutation pins, the last 28 judged survivors (D3, part 3).
- #4125, #4151, #4150, #4145, #4133, #4129 mutation pins for drift, store, ledger, diagnosis, battery and name_match.
- #4117 toolchain freshness: a train, launcher or relay started on a checkout behind toolchain/stable is refused.
- #4119 hotfix case closures.
- #4158 admit actions/setup-node (part 1 of the #4140 split).
- #4165 absorb main's measured self-test reads.
- #4160 record: delivery rows (autofix).

## v10.2.2

**Patch stamp: 24 merges since v10.2.1 (`git log --first-parent --format=%s v10.2.1..HEAD | grep -c '#'`): heat measured by a flow meter feeds the COP learner; a heat block now holds the supply write through the block; a tank's standing loss is taken against its own room; no space-circuit writer writes while the pump is cooling; the rest is tests and tooling.**

No action is needed to update.

### Integration changes

- #4108 Flow-meter heat (R11-OWNER-FLOW-METER-HEAT): heat measured from a mapped flow meter is read as measured heat for the COP learner.
- #3907 Start approach (R11-OUTSIDE-START-APPROACH): a space run's approach to its floor is learned and priced in the plan.
- #4097 Heat block: the supply write is held through a block, and the block is reported on its panel.
- #4113 Tank ambient (R11-D12-tank-ambient): a tank's standing loss is taken against its own room, not a fixed 20 C.
- #4114 Cooling writers (R11-D12-cooling-writers): no space-circuit writer writes while the pump reads cooling.
- #4112 Wood/heat-pump tank probe (R11-D12-wood-hp-tank-probe): the external-heat detector reads the tank level from a probe, or on the two-tank layout from the previous plan's estimate when none reads.
- #4116 Card buffer label (R11-D12-card-buffer-label): the setup diagram names the buffer by the model's own buffer rule.

### Evidence, tests and tooling

No change to the integration's behaviour.

- #4128, #4137, #4135, #4126, #4134, #4124, #4122, #4121 mutation pins for binary_sensor, device prefill, prefill offer, pump arbiter, legionella, frontend, services and climate.
- #4115, #4107 instrument head readiness, parts 4 and 3.
- #4111 predictor residue.
- #4099 relay: a conflicted update goes to the fixer, a disposed refusal is not re-run.
- #4103 merge train, part 3.
- #4079 record beat reads the thread.
- #4109 fixer policy for generalization (D12).
- #4096 DX0 mirror: a 30-day default window.
- #4131 record: delivery rows (autofix).

## v10.2.1

**Patch stamp: 8 merges since v10.2.0 (`git log --first-parent --merges --format=%h v10.2.0..HEAD | wc -l`): you can now give the optimizer your heat pump's own COP performance map in place of the nominal COP curve; on a combi tank the hot-water cost and energy figures now count hot water by use, so space heat drawn from the tank is counted as space heating; the rest is tooling work.**

No action is needed to update. The performance map is off until you enter one.

### #4013 Heat pump performance map (COP) (R11-OUTSIDE-COP-SOURCE)

The thermal-model options page has a new optional field, **Heat pump performance map (COP)**, where you can enter your heat pump's own COP figures from its data sheet (EN 14511 tables) or from your own measurements: a first line of outdoor temperatures, then one line per supply temperature with a COP for each outdoor temperature. With a map, plans are priced from it, interpolated between its points, instead of from the nominal COP curve; the learned COP correction still multiplies it and the price never falls below 1.0. A supply temperature above the map's top row, as a hot-water tank often needs, is priced from the top row reduced by the Carnot ratio. A second switch, **The map's values include defrost** (on by default), keeps the learned defrost loss from being applied on top of figures that already carry it. The page refuses a map it cannot read or whose points are out of range, and names the problem. Adding, editing or clearing the map, or flipping the defrost switch, restarts the learned COP correction, which then re-learns from your meter; while a map is in force, diagnostics show `cop_basis: map`. With no map entered, plans are unchanged. See *Performance map* in the configuration guide. English, German and Swedish. This is part 1 of #4002; part 2, an observed-COP sensor, follows. Thanks to @Markus8510, whose request on #4002 asked for this.

### #4014 Combi tank: hot water counted by use (R11-SEAM-combi-split)

On a combi tank the store also feeds the space heating, so what the pump spends in hot-water mode includes space heat the house then draws from the tank. **DHW Heating Cost (next 24 h)**, **DHW Cost (lifetime)** and **DHW Energy (lifetime)** counted all of it as hot water. They now count the tap's share of the heat the plan draws from the tank, and the space heat drawn from the tank counts as space heating; the `dhw_split` attribute says so. The plan itself, the predicted and baseline costs, savings and the totals are unchanged. A separate hot-water tank is counted as before. Lifetime figures already accumulated are not recounted.

### Evidence, tests and tooling

No change to the integration's behaviour.

- #4098 seat text: each role's stop channel in the cloud dispatch text (part 1).
- #4101 a blocked seat's refusal is kept as a record its relay folds from.
- #4102 tick owed lines part 2: one fire-stamp parser, one reader of a group's model field.
- #4100 hotfix: the prepr self-test's kept-read arm sets its read age instead of waiting for it.
- #4105 ci: main's measured self-test reads absorbed.
- #4082 record: delivery rows for the merges since v10.2.0.

## v10.2.0

**Minor stamp: 37 merges since v10.1.18 (`git log --first-parent --merges --format=%h v10.1.18..HEAD | wc -l`): a new diagnostic sensor, *Pump Duty Step*, reports what the pump did with each planned step, and the duty ledger behind it now survives a restart; a hot-water charge entered from a stopped compressor now gets the minimum hot-water leg; the first setup screen states that this is an experimental hobby project; the deprecated Home Assistant sentinel that Home Assistant 2026.12 warns about is gone; the rest is solver, test and tooling work.**

No action is needed to update. The stored duty ledger moves to a new store version on its own at the first start.

### #4044 Pump duty ledger: kept across a restart, published as a sensor (R11-OUTSIDE-DUTY-LEDGER-KEPT)

A new diagnostic sensor, **Pump Duty Step**, shows the verdict on the last closed plan step: delivered, hot water without a tank rise, heating, hot water or idle instead, tank too warm to start, device fault, frost hold, incomplete, unknown or baseline. A hot-water step that ran but left the tank temperature flat now reads *Hot water without a tank rise* instead of *Delivered*. The ledger's rows are saved after each closed step and restored after a restart. Thanks to Bankaifan, whose report on #3805 found this.

### #4087 Hot water: a short charge from a stopped compressor gets the minimum leg (R11-OUTSIDE-DHW-SHORT-CHARGE)

A hot-water share entered from a stopped compressor could be planned shorter than the minimum hot-water leg, because the leg was counted as part of the run the idle step before it continued. A run is now counted from its start after a stop, so such a charge gets at least the minimum leg. A pump with no running signal plans as before. Thanks to Bankaifan, whose report on #3805 found this.

### #4066 Setup and hot-water texts (R11-OWNER-LEGAL-STRINGS)

The first setup screen now carries the experimental, no-warranty, own-risk notice from `DISCLAIMER.md`. The hot-water texts say what the plan aims for instead of what it "guarantees"; the schedule option is now labelled *Only plan hot water for set times*. The legionella and small-tank cycle help no longer states health facts or recommended temperatures and points to local guidance and the installer. English, German and Swedish.

### #4052 Home Assistant 2026.12: no deprecated-alias warning

Home Assistant 2026.12 logged a "deprecated alias UNDEFINED was used from heatpump_optimizer" warning, and the alias goes away in 2027.12. The integration no longer uses it. The nightly test now runs the declared minimum Home Assistant and the latest stable release.

### #4037, #4070 Solver

- #4037 the co-optimisation seam (R11-SEAM-solver-coopt): a cycle's first solve now publishes a plan no costlier than each descent arm run alone.
- #4070 the descent prices the capacity threshold smoothly, which cuts the solver work a committed hot-water charge cost on a capacity tariff; plans are still scored on the exact threshold, so every billed or published figure is computed as before.

### #4058, #4064, #4091, #4092 Packaging, site and documentation

- #4058 the release ZIP now carries `LICENSE` and `NOTICE`, and the documentation site carries mermaid's licence.
- #4064, #4091 documentation-site dependency `dompurify` raised to 3.5.1 for two security advisories (GHSA-qm7q-q8h9-jg8q, GHSA-hrxw-jjj6-2g2j); not part of the integration.
- #4092 the README and configuration guide link esphome-heating-monitor as an example of a Modbus setup through ESPHome.

### Evidence, tests and tooling

No change to the integration's behaviour.

- #4080 store: the manual plan's fields declared whole (R11-SEAM-store-cells part 4).
- #4041 tests: D3 test pins for the actuation seam.
- #4084 COP gate band harness: #3106's band measurement settled as a verdict.
- #4071 pr-contract enforces the contribution-licence statement.
- #4060, #4061, #4068 instruments: roster-queue fold, one tree-keyed prepr receipt, head readiness before a reviewer nonce.
- #4062, #4063, #4073, #4074, #4075, #4078, #4083, #4085 orchestrator, merge-train, relay, prediction and toolchain carries.
- #4069 mutation table: budgeted mutants admitted by shared work.
- #4081 the inherited-red read wired into the bus, re-run and pause instruments.
- #4090 policy: carries route to a live owner; feature designs carry the setup matrix.
- #4095 pins: a workflow reading its own commit restores nothing.
- #4088 selftest scope: absorb counts reads as the table writes them.
- #4065, #4077, #4086, #4089, #4093, #4094 ci: main's measured self-test reads absorbed.
- #4055 record: delivery rows.

## v10.1.18

**Patch stamp: 17 merges since v10.1.17 (`git log --first-parent --merges --format=%h v10.1.17..HEAD | wc -l`): the card's status pill now shows the pump heating whenever the climate entity does, and a system-identification fit or probe no longer reports an earlier cycle's hold reason; the documentation now states the project is an experimental hobby project and carries a disclaimer and a privacy section; the rest is test and tooling work.**

No action is needed to update.

### #4042 Status pill: reads the live action, not the last solve's first step (R11-OWNER-STATUS-PILL)

The card's status pill could read Idle while the climate entity reported the pump heating: the pill read the first step of the last solve, while the climate reads the live action, which moves at each step boundary and under boost and the fixed modes. Both now read one rule, the running action, so after a step boundary, during a boost, on a hot-water step or in a fixed mode the pill shows what the climate shows. The "next slot" time now reads the plan itself and no longer moves with a boost.

### #4051 System identification: a fit's or probe's hold is the cycle's own (R11-RECUT-sysid)

An armed fit or probe that an earlier cycle had stood down (for example for an open window) kept reporting that reason on later cycles that nothing held. Each cycle now derives the hold for every experiment kind, as it already did for a sweep. Six guard pins for the system-identification step are added in the same change.

### #4050 Documentation: experimental hobby project, disclaimer and privacy

The README, `DISCLAIMER.md` and the documentation site now state that this is an experimental hobby project with no warranty and no support obligation, and that it is not a safety device: the frost hold, comfort floor, mold guard, peak guard and main-fuse advisor are planning aids, and the fuse and peak guards are not overcurrent protection. New text covers hot-water storage temperature, installer-commissioned settings, non-affiliation and trademarks, and what a donation does not buy. A new *Data and privacy* section of the README lists the integration's outbound calls. `docs/CONTRIBUTING.md` states that a contribution comes in under the MIT licence, and `NOTICE` names the bundled fonts and scripts. No change to the integration.

### Evidence, tests and tooling

No change to the integration's behaviour.

- #4024 tests: D3 test pins for the inputs seam.
- #4047 COP gate band harness: reads diagnostics downloads and debug bundles.
- #4030 R11-ARBITER-PLANT phase 2: the frozen-features copy guard resolves import aliases by Python's scope rule; shared plants moved to `tests/plants.py`.
- #4027 head-readiness module (part A).
- #4036 the roster queue instrument.
- #4029 merge-train carries.
- #4039 survivor repeats ledger.
- #4053 machinery check: the stage grammar's two readers registered.
- #4049 fixer contract step 2: the mutation proof through `mutant_run.py`.
- #4056 outside-contributor allowlist: one contributor added.
- #4046, #4048, #4057, #4059 ci: main's measured self-test reads absorbed.

## v10.1.17

**Patch stamp: 23 merges since v10.1.16 (`git log --first-parent --merges --format=%h v10.1.16..HEAD | wc -l`): the configuration-changing actions now need an administrator and Home Assistant 2025.6.0 is the minimum, a pump with no cooling circuit can be returned to heating automatically, and a stopping hot-water charge is no longer planned as one still running; the rest is test, record and tooling work.**

### Action needed

- **Home Assistant 2025.6.0 or newer is now required.** Update Home Assistant before you update the integration; an installation on an older Home Assistant is not offered this release through HACS.
- **Eight actions now need an administrator**: `set_thermal_parameters`, `apply_schedule`, `apply_topology`, `assign_entity`, `factory_reset`, `debug_collect`, `reset_heat_loss_learners` and `restore_learned_snapshot`. A logged-in user who is not an administrator gets an *Unauthorized* error, and the card hides the buttons that call them. Automations and scripts, which run with no user, keep working unchanged. If a dashboard user who is not an administrator used these buttons, make that user an administrator or make the change from an administrator account.

### #4043 Admin-only actions and minimum Home Assistant 2025.6.0

The eight actions above, the ones that change the configuration or what the integration has learned, are registered as administrator-only actions. The other eight (`run_optimization`, `set_mode`, `set_away`, `set_boost`, `apply_manual_plan`, `clear_manual_plan`, `simulate_plan`, `diagnose_interval`) stay open to every user, like the entities they mirror. For a user who is not an administrator, the card hides the what-if Save button, the inbox buttons that end in an admin action (the advice itself still shows), the setup page's tank bar, sensor picker and layout editor, and the health page's debug row. The minimum Home Assistant moves from 2025.2.0 to 2025.6.0, the first release whose administrator-only registration still returns an action's response.

### #4006 Cooling auto-return: an opt-in return to heating (R11-OWNER-COOLING-AUTORETURN)

A new option, **No cooling circuit** on the Heat pump telemetry page, is off by default and offered once a mode select is configured. With it on, when the pump's mode reads Cooling or Cooling + DHW, the optimizer writes the heating counterpart (Heating, or Heating + DHW) back to the mode select, then lands the switch-on the plan or a boost asks for. It retries every 5 minutes, never while the optimizer is Off, released, or holding for a pump fault. A new repair, *The heat pump stays in cooling after the optimizer wrote a heating mode*, appears if the pump still reads cooling after a write. With the option off, nothing changes: a cooling pump is left alone and the existing cooling notice asks you to set a heating mode.

### #4016 Hot water: a stopping charge is no longer planned as one under way (R11-RECUT-dhw-step0)

During a hot-water leg, a compressor stop the pump has reported but not yet settled is now read as a stop, so the next plan no longer keeps a first-step hot-water charge that is not happening. A pump with no running signal keeps the planned charge as before. The what-if simulation now uses the same charge reading the live plan was solved with. Thanks to Bankaifan, whose pull request 3848 found this and built the flag this change finishes.

### Evidence, tests and tooling

No change to the integration's behaviour.

- #4040 R11-OWNER-COOLING-AUTORETURN carries: test spans moved into the actuation seam script.
- #4038 tests: killing tests for the D3 mutation survivors in the optimizer, coordinator, thermal model, hot-water planner and sensors.
- #4015 R11-SEAM-learners-freeze-walk: a learner carry dismissed on the record in its harness; no production line changes.
- #4010 advisor harness: the steady bracket priced on a recorded SE4 day-ahead day.
- #4012 machinery target re-anchored at the current main.
- #4021 pr-contract reads retried through `gh_read`.
- #4022 loop ledger: a red cleared by a re-judging run is told from one cleared by a re-run.
- #4023, #4025, #4026 orchestrator tick, CI predictor and machinery-check carries.
- #4032 one grammar from a group id to a ref name.
- #4033 policy budget sample paths recut, and a dead path now refused.
- #4034 the mutation proof a fixer owes and a reviewer checks.
- #4035 prepr receipt reuse at pull-request open.
- #4017, #4018, #4020 policy and role-contract carries.
- #4031 policy: the security-advisory draft exception.
- #4028, #4045 record: delivery rows.

## v10.1.16

**Patch stamp: 6 merges since v10.1.15 (`git log --first-parent --merges --format=%h v10.1.15..HEAD | wc -l`): every boost now has a length you pick, the learners and the store gain the seam work their designs set, and the rest is test, record and ratchet work.**

### Action needed

Nothing asks you to act. A boost started the old way, from the switch's `turn_on` or a service call that names no length, still runs two hours.

### #3998 Boost duration: pick a length for each boost (R11-OWNER-BOOST-DURATION)

In the card, an off boost channel shows the pills `2 h 4 h 6 h 8 h`; a running channel shows a countdown, a depleting bar, `+1 h` and `Stop`. The new `heatpump_optimizer.set_boost` service takes `entry_id`, `channel`, `duration` or `extend` (15 to 480 minutes) and `active`. While a boost switch is on it publishes `started_at`, `finishes_at` and `duration`. A length other than two hours is kept across a restart, and a restored block is held to two hours before any cycle runs. The strip names a block or the global boost mode on its channel. A refused call clears the card's starting state and shows its reason. The learner's settling tail follows the boost's real length.

### #4009 Learners: reading-noise term and closed-loop harness (R11-SEAM-learners part 1)

The fitted slab UA's adoption interval now includes the errors-in-variables attenuation from the sensor's reading noise, so a quantised or noisy night that missed its own interval is refused; a flat room series is refused. The cycle and dither harnesses gain a closed-loop mode and gate-off arms; no other production change.

### #4011 Store: name the spent cells of the persisted store (R11-SEAM-store-cells part 0)

`store.Domain` gains an order-free marker, and the finite-boundary sweep admits it by declaration and compares a marked list as a multiset. No loader changes and no stored byte moves.

### Evidence, tests and tooling

- #4005 R11-SEAM-inputs-freshness part 2: the `archscore.layer_violations` ratchet row lowered from 22 to 2, the two carriers ADR-002 keeps.
- #4007 R11-ARBITER-PLANT carries: the frost-hold span moves to `tests/features_surface.py`; no production change.
- #4008 rca: the record for the `metric-gamed` review-block class (#3872, #3933).
## v10.1.15

**Patch stamp: 8 merges since v10.1.14 (`git log --first-parent --merges --format=%h v10.1.14..HEAD | wc -l`): the integration now stops commanding the pump while its fault alarm stays on, and the learners gain a power-response sweep armed by its own button.**

### Action needed

Nothing asks you to act. If a Fault alarm entity is configured, the new fault hold is on by default; turn the `fault_hold` option off to keep the old behaviour.

### #3872 Fault hold: suspend actuation while the pump reports a latched fault (R11-OWNER-FAULT-HOLD)

When the pump's fault alarm has been on for 10 minutes, the integration stops commanding the pump: no mode, supply, frequency or curve writes, and no hand-back of a stale plan, until the alarm clears. A `pump_fault_hold` repair tells you it happened and says to turn Optimizer active off first before resetting the pump by hand. Unavailable or unknown alarm readings neither start nor end a hold; turning the optimizer off or the `fault_hold` option off clears it. Steps held this way are marked `device-fault` in the step ledger.

### #4003 Fault hold named on the setup page (R11-OWNER-FAULT-HOLD)

The setup page's Fault alarm help and the Fault alarm row in `docs/configuration.md` now name the hold and its 10 minutes.

### #3933 Learners: power-response sweep and ceiling probe (R11-SEAM-learners part 2)

A power-response sweep now runs only when you press its own button, also on a flat price, and its armed reason states the upper cost bound; the metered energy is kept in `last_sweep`. The ceiling probe can arm ahead of an unconverged fit while the pump's top is still unlearned, and the ceiling row shows where its value came from.

### Evidence, tests and tooling

- #3994 tests: mutation pins on the learners seam.
- #3993 record: delivery rows.
- #3999, #4000 ci: the instrument self-tests absorb their own reads.
- #4004 policy: the fixer contract's carry rules (R11-CARRY-FIXER-CONTRACT).

## v10.1.14

**Patch stamp: 5 merges since v10.1.13 (`git log --first-parent --merges --format=%h v10.1.13..HEAD | wc -l`): the debug collection now also records the configured sensors and switches once a minute, Download diagnostics sizes the collected week to what fits beside its other sections, and the rest is test pins and tooling.**

### Action needed

Nothing asks you to act. If debug collection is on, it now also keeps one row a minute of the readings this entry is set up to read, stored under the entry's own setting names, never entity names or ids; turning it off deletes them with the rest.

### #3984 Minute readings in the debug collection, and a diagnostics bundle sized to its cap (R11-SEAM-cycle-reporting part F)

While debug collection runs, the readings of the sensors and switches the entry reads are stored once a minute for the seven days, with on/off and selector states the only text kept. Download diagnostics now cuts the collected week against the inline cap less what its other sections measure, so the file no longer overruns the cap when those sections are large; a week still too large is carried as its summary. The option's description in English, German and Swedish says what is recorded.

### Evidence, tests and tooling

- #3973 R11-ARBITER-PLANT: the arbiter's test plant; no production change.
- #3978, #3988 pin the system-identification and fabric learner seams' mutation survivors.
- #3997 absorbs main's measured self-test reads.

## v10.1.13

**Patch stamp: 14 merges since v10.1.12 (`git log --first-parent --merges --format=%h v10.1.12..HEAD | wc -l`): actuator writes now happen on one step tick and are checked against each entity's grid, range and availability, live inputs are aged and expired where they are read, the current hour is planned at the live outdoor reading, and the rest is evidence harnesses, test pins and tooling.**

### Action needed

Nothing asks you to act.

### #3897 One step tick, grid- and delivery-checked actuator writes (R11-SEAM-actuation-writes)

The step tick runs on every install and re-cuts the action at each plan step. A value is written only on the entity's grid and inside its range; a write to an entity with no state, or reading `unavailable`, is neither sent nor recorded. A frequency write refused by its rate limit is retried at the first minute it is allowed.

### #3930 Age and expiry of live inputs (R11-SEAM-inputs-freshness)

Every coordinator read, the PV meter and the humidity read included, now applies the watchdog switch and age scale. The current weather reads the forecast row covering now instead of the first row, and a fetched reply with no such row counts as a failed fetch. A flag latched yesterday no longer excuses a COP sample today, and a quiet pushed flag is no longer listed as stale. The current hour is planned at the live outdoor reading. An ECL110 state that is a JSON boolean is refused.

### Evidence, tests and tooling

- #3995 hot-water candidate stage: the design's evidence harnesses for outside pull request #3529 by @Bankaifan, with thanks; no production change.
- #3977, #3992 pin the solver seam's mutation survivors.
- #3986 case-select gain census harness.
- #3991 lands the D3 wave-2 verify result.
- #3967 fixes the Nightly HA-floor probes on main; #3989 renames a test helper that collided with a production name.
- #3983, #3985, #3990 absorb main's measured self-test reads; #3979 records delivery rows.
- #3963 bumps four GitHub Actions.

## v10.1.12

**Patch stamp: 8 merges since v10.1.11 (`git log --first-parent --merges --format=%h v10.1.11..HEAD | wc -l`): hot-water plans no longer ship runs under the pump's floor on installs that can duty-cycle, a persisting save failure is logged once per outage, `set_away` refuses an unreadable return time, the two-zone space plan can no longer be worse than the plan without the half-price continuation, and the rest is tooling and test pins.**

### Action needed

Nothing asks you to act. A `set_away` call whose return time neither clears it nor parses is now refused with the error `away_invalid_return_time` instead of being accepted.

### #3805 Hot-water runs honest to the pump's floor (R11-OUTSIDE-HONEST-DHW-RUNS)

Group B of outside pull request #3529 by @Bankaifan, with thanks. On an install that can duty-cycle and has a start priced, the hot-water planner could ship levels under the pump's floor, because its linear program has no start term and no lower level. On a solve that plans runs, the planner now commits its finished plan only if every charge runs at the floor or above and the planner's own start rule accepts it; otherwise the uncommitted plan ships as before. A solve that plans no runs is unchanged.

### #3960 Two-zone continuation never ships a worse plan (R11-CARRY-D0-CONTINUATION)

In the two-zone space solve, the half-price continuation replaced the multi-start's first plain start, so where the half-price basin was the worse one the plan shipped was worse than the one reached without it. The refined start now joins the starts beside the plain one, and the better of the two ships. Cost is one more solve per two-zone space plan; single-zone solves are unchanged.

### #3845 How a failure is reported (R11-SEAM-cycle-reporting)

A save that keeps failing is logged as one error when the outage starts and once more when it resolves, with the 18 persist handlers going through one wrapper. An update-cycle failure is held the same way. A broad handler that swallowed an exception now leaves a record. `set_away` refuses an unparseable return time. A target or comfort-weight change publishes a new context, which the held early cut-off reads at each reading. The quality scale in the manifest stays gold; its strict-typing row is `todo` because `threadpoolctl` ships no type information.

### Tooling and tests

- #3981 codeql: the Python push analysis ignores `tests/features.py`, the file its extraction stalls on.
- #3982 rca: record of why the 165-minute CodeQL cap did not hold.
- #3972 selftest_closures: the self-test scope table is re-recorded by a CI job and merged on that job's guard.
- #3980 case_select: an entry is one recording of one text, with a fail-safe on its commit (part A, P3).
- #3976 test: D3 judge retake evidence; no production or test file changes.

