## v12.0.0

**Combi tanks are now planned as hot water on top and heating water below, a new Set-up check compares what you entered with what your sensors recorded, and zone groups get their own setup pages.**

**Do first:**
- Months counted before v12.0.0 show no savings figure any more, and neither does the month in which you install it. The reference that savings are counted against has changed, so those months keep their two cost columns only. The first figure comes with the next month.
- Combi tank owners: answer the repair notice *Tell us how your combi store behaves*. Until you answer, your tank is planned as hot water on top and heating water below. An existing combi setup is split in two halves: *Hot water tank size* and *Buffer tank size* together are the whole tank.
- Automations or templates that read the `dhw_split` attribute need changing. The attribute is gone.

**Changed behaviour:**
- Combi stores are modelled in two layers. The plan no longer runs a separate exchange step between space heating and hot water for them, and the learned time the pump takes to reach hot water now applies to them as it does to a separate tank.
- A combi store needs a throttling mixing valve, at least 100 L in its two parts together, hot water turned on and no wood coil heating the hot water. The settings pages refuse a combi setting that cannot work.
- When a disinfection cycle ends short because the *Maximum buffer tank temperature* of a combi store is below the disinfection temperature (for example 55 °C against the default 60 °C), a repair notice now says so. The settings pages also refuse a change that leaves that maximum further below what your hot water needs.
- On a combi store, the space-heating set-point written to the pump is capped at the store's maximum temperature.
- The pump control now works from tank, buffer, room and outdoor sensors read at most a minute before it acts, not only as they were at the last plan.

**New:**
- *Set-up check*, a new page in the options and weekly repair notices: nine checks compare your entries with the last ten days of sensor history, for example swapped supply and return sensors, one sensor chosen for two places, or a heat pump drawing more than its entered power. Nothing is changed unless you choose to apply a suggested figure.
- Zone groups have their own pages in setup and in the options, and are computed exactly over each plan step.
- The *Learning Finalize Debug Collection* button is enabled by default.

**Fixed:**
- Since v11.3.4, combi houses without a circuit around the mixing valve paid more on cold days than on v11.2.0. v12.0.0 takes that back: over four simulated days, such a house costs 37 % less to run than on v11.3.5 at -10 °C, 35 % less at 2 °C and 27 % less at 7 °C. If you answer that the whole tank is about equally warm, the same days cost 20, 2 and 12 % less; as tank in tank, 36, 31 and 30 %.
- Underfloor and radiator circuits: the check for a stopped heating loop is now one shared rule, and the pump is only taken to be off when a meter or the pump's running signal says so. In houses without a meter, saved emitter data from before this repair is dropped and learned again.
- The calculation of the flow temperature through a mixing valve in series no longer uses a fixed number of sub-steps; it picks the number from the store and the heat source.
- Changing the buffer tank size now resets the learned buffer heat loss to the new tank's starting value.
- The setup summary text about a wood furnace is translated in all languages and names the heating circuits.
- If the system kills the planning process, for example for lack of memory, the message now says so.
- *Download diagnostics* on the dashboard card opens the integration's settings page for users who are not administrators.
- Two repair notices that could appear empty (floor return temperature, shared return sensor) are no longer raised, and old ones are cleared.
- Wood fuel is now counted by how much of each plan step it covers, and implausible values in Home Assistant's long-term statistics are ignored.
- [PART-SPEED] Planning when to heat the hot water up to the hour you need it takes less processor time; the plans are the same.
- [PART-README] The README now gives the number of entities that ship disabled as twenty, not twenty-one.
- [PART-HOLD] On a combi store that is one body of water (about equally warm, or tank in tank), a disinfection cycle's charge stays on for the hold time again, as in v11.3.5.

### Integration changes

- #5023 Adds the Set-up check, zone group pages and suggested figures.
- #5026 Exact zone-group step, the debug button enabled by default, and internal simplifications.
- #5025 Fixes a card box and plan-run bookkeeping.
- #5024 Fixes left over from v11.3.5 checks.
- #5030 Takes back a plan-search change from #5026 that made two-floor planning about twice as slow.
- #5033 Models combi tanks in layers, removes the `dhw_split` attribute and changes the savings reference.
- #5031 Late repairs: emitter evidence, combi limit and live sensor reading in pump control, buffer learning, diagnostics and texts.
- [PR-LAST] Last repairs before the release.

### Development and tests

- #5027 Test coverage and continuous-integration fixes.
- #5028 Records which files the tools' own tests read.
- [PR-RECORDS] Closes the records of audit round 12[README-IF-RECORDS].
