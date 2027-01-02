# R13-TEXT-DOCS, first half by id, made ready to build

Findings D10-s2-74, D10-s2-75, D5-s1-01 to -05, -07 to -15, -30, D5-s2-01 to -05.
Measured at main 33fe6194ce and at every branch in flight that touches a document
or the code behind one of these sentences.

## How to build it
1. Start when the groups of the `after` edges have merged. Take `sentences.json` and
   `apply.py` from this ref; the finders' programs are on `handoff-wip/finder-r13-D5-s1`
   (`seats/D5-s1/truth.py`, `reader_paths.py`) and `handoff-wip/finder-r13-D5-s2`
   (`seats/D5-s2/claims.py`). They are not on main: lay them beside the checkout.
2. `python3 apply.py --tree . --state all` says for each sentence whether the old one still
   stands (FREE), the new one does (DONE), or neither (GONE: read what stands there now).
3. `python3 apply.py --tree . --state now --write` puts in the sentences nothing in flight touches.
4. `reread:<group>`: that group changes the code under the sentence. Read the code after its
   merge, correct the new sentence if the fact moved, then `--state reread --id <id> --write`.
5. `skip:<group>`: that group already rewrites the sentence. Only check that what it wrote is true.
6. The failing test, before and after: from the root of the checkout
   `PYTHONPATH=tests/hastub REPO=. python3 <dir>/truth.py`, `<dir>/reader_paths.py` and
   `<dir>/claims.py --file <document>`. Each counts the sentences that contradict the code; it
   must go to 0 for the ids below, except D5-s2-01 (see "Do not change").
7. Then `tests/doc_claims.py` and `tests/entities.py`: both pin sentences by their words. Where a
   pin holds an old sentence, change the pin to the new one in the same commit.

## Do not change
- README "Eight more exist only…" (D5-s2-01) is right: three room sensors, the upper slab sensor,
  the duty step sensor, the hybrid status sensor and two hybrid switches are eight. The finder's
  count takes "Slab Temperature, Upper Floor" for two names.
- README "Sensors (62 total)" (D10-s2-74) is right: that many every install creates.
  `tests/entities.py` and `tests/doc_claims.py` pin the heading.

## Work that is not one sentence
- **D10-s2-74, README 643-646 and the tables.** "six more are disabled" is eight: the boost and the
  block switch for hot water are off by default too (`switch.py` 225 and 247, `DHWEntityMixin`).
  Add them to the list. Add table rows for the sensors that exist only with their feature: the room
  mean, spread and separability, the duty step, the upper slab, the second heat source's status.
- **D10-s2-75, README, a new section `## Data updates`** (read again after R13-SEAM-FEEDS):
  "One cycle runs every optimization interval, 30 minutes by default. Each cycle asks for prices
  (from Tibber, or from your price entity), reads the weather entity's hourly forecast and reads
  your sensors. Open-Meteo, if you selected it, is asked at most once every 20 minutes, and its
  observed irradiance is used only while it is no more than 90 minutes old. When Open-Meteo does
  not answer, the last data is kept." (`coordinator.py` 2746, 3918, 4576; `const.py` 96, 99;
  `open_meteo.py` 314, 327)
- **README 393, the set-up diagram** (after R13-ASSISTANT-REMOVAL, R13-HELP-PAGE, R13-SETTINGS-TABLE):
  the menu leads to "Heat pump entities read from a device", then to the Quick setup questions, then
  back to the menu; the buffer tank belongs in the thermal-model box, not the two-zone box. Draw the
  two pictures again (`docs/img/readme/mermaid-setup-flow.png` and `-dark.png`, listed in
  `mermaid_figures.json`) and correct the alt text at 387.
- **docs/setup.md 321:** the alt text counts seven sliders, the page has eight fields (the night
  drop). Take the picture `07-wizard-temperatures.png` again and describe what it shows.
- **docs/dashboard-card.md 53-66:** the **Planning…** row goes directly above the **Comfort** or
  **Boost** row: the card tests them in that order.
- **docs/img/card/make_card_figures.mjs 63-66 (D5-s1-30):** the real clock is later than the payload,
  not earlier. "Any later instant leaves the tail of the window empty, and one past the payload's
  last sample (the real clock) trips `defaultWindow`'s historical-data fallback and draws no marker."

## The sentences, by document and line at main

### README.md

- **275** `0398e91cf3` see line, now
  old: Without MQTT, the displace reaches a controller only through a `number` entity: a volatile offset, 0 neutral, or a curve setting the controller stores, which wears its memory and is capped at a few writes a day.
  new: Without MQTT, the displace reaches a controller only through a `number` entity: a volatile offset, 0 neutral, or a curve setting the controller stores, which wears its memory and is capped at 12 writes a day by default.
- **450** `468cd7b1c0` D5-s1-09, now
  old: It then asks for the two-zone and solar values: per-floor masses and losses, inter-zone transfer, radiator power fraction, buffer tank volume, window area, orientation factor and SHGC.
  new: It then asks for the two-zone and solar values: per-floor masses and losses, inter-zone transfer, radiator power fraction, window area, orientation factor and the solar heat gain coefficient (SHGC). Buffer tank volume is asked with the thermal masses.
- **496** `37dfa257b5` D5-s1-09, reread:R13-SEAM-ENTITIES
  old: Where a feature is not configured, such an entity is either disabled by default or reports itself unavailable — waiting for its configuration or its first evidence, and saying which — so it does not appear and disappear under your dashboards.
  new: Where a feature is not configured, such an entity is either disabled by default or reports itself unavailable while it waits for its configuration or its first evidence, so it does not appear and disappear under your dashboards. The card's Health page says what each is waiting for.
- **518** `09f83e7379` D5-s1-09, now
  old: `CUR` is your Home Assistant instance currency.
  new: `CUR` is the currency your price source declares, or your Home Assistant instance currency where it declares none.
- **585** `695fd5db38` see line, now
  old: | Learning Estimated COP | — | Modelled COP at the current outdoor temperature | Follows the Outdoor Temperature sensor below, forecast fallback included |
  new: | Learning Estimated COP | — | Modelled COP at the current outdoor temperature | Follows the Outdoor Temperature (Optimizer) sensor above, forecast fallback included |
- **636** `a8a84dafa7` see line, now
  old: Without a hot water tank (Finish setup now, or Quick setup with no tank) six more are disabled by default too, there being no hot-water plan, cost or schedule to report: DHW Cost (lifetime), DHW Energy (lifetime), DHW Heating Cost (next 24 h), DHW Heating Schedule, DHW Setpoint Advisor and Plan DHW Heating (next 24 h).
  new: Without a hot water tank (Finish setup now, or Quick setup with no tank) eight more are disabled by default too, there being no hot-water plan, cost or schedule to report: DHW Cost (lifetime), DHW Energy (lifetime), DHW Heating Cost (next 24 h), DHW Heating Schedule, DHW Setpoint Advisor, Plan DHW Heating (next 24 h), and the switches DHW Boost and Block DHW.
- **855** `5f882f810e` D5-s1-09, now
  old: The weather comes from the Home Assistant weather entity you pick at setup — the one field the config flow will not proceed without.
  new: The weather comes from the Home Assistant weather entity you pick at setup. That entity and the price source are the only answers the config flow will not proceed without.
- **867** `8b462bcc79` D5-s1-09, now
  old: The objective is cost plus a comfort penalty, subject to the comfort floor, tank minimums and maximums, the legionella clock, and the fuse and capacity-tariff caps.
  new: The objective is cost, the capacity tariff included, plus a comfort penalty. It is subject to the comfort floor, tank minimums and maximums, the legionella clock and the fuse limit.
- **1032** `bc13bff1b1` D5-s1-08, skip:R13-MESSAGE-PATH
  old: - **The pump return and the floor loop return are the same sensor** — one sensor is set as both, on a plant with a buffer tank or a mixing valve between the heat pump and the floor.
- **1033** `9e067a3341` D5-s1-08, skip:R13-MESSAGE-PATH
  old: - **The floor return sensor reads far warmer than any floor loop** — the floor return field reads more than 12 K above the room, almost always the heat pump's own return or a buffer-tank sensor.
- **1138** `10ad2713b9` see line, now
  old: None of it is arbitrary — every rule exists because something got through without it — but a small manual fix can still owe a mutation proof, a claim file entry and a closure recording.
  new: None of it is arbitrary — every rule exists because something got through without it — but a small manual fix can still owe a test that fails without it. Claim files and closure recordings are the maintainers' part: a change to them from outside is refused ([docs/CONTRIBUTING.md](./docs/CONTRIBUTING.md)).
- **1141** `7a000957ab` see line, now
  old: **Using an LLM to prepare a contribution is a reasonable shortcut**, and the repository is arranged to make that work.
  new: **Using an LLM to prepare a contribution is a reasonable shortcut**, and the repository is arranged to make that work. Only accounts on the project's allowlist can open a pull request; from any other account, open an issue instead ([docs/CONTRIBUTING.md](./docs/CONTRIBUTING.md)).

### docs/setup.md

- **3** `be1fc284e9` D5-s1-15, now
  old: Every screen Home Assistant shows when you add the Heat Pump Cost Optimizer, in the order you meet it, with a picture of each.
  new: Every screen Home Assistant shows when you add the Heat Pump Cost Optimizer, in the order you meet it, with pictures of the main ones.
- **39** `b493ee1ef5` D5-s1-15, reread:R13-SEAM-FEEDS
  old: - **A weather entity.** The optimizer plans 24 hours ahead, so hourly forecasts are the one input it will not proceed without.
  new: - **A weather entity.** The optimizer plans 24 hours ahead, so the form asks for one before it goes on. If a forecast is missing later, the plan uses the current conditions.
- **197** `d67697d905` D5-s1-02, now
  old: Open the integration and choose **Configure**: **System overview & setup → Quick setup** is the second page of the first group.
  new: To find them, open the integration and choose **Configure**, then **System overview & setup → Quick setup**.
- **238** `cca59bcf45` D5-s1-05, reread:R13-SETTINGS-TABLE
  old: "Yes" records the tank's volume — and with a throttling mixing valve and the two-zone model, either probe below it switches the two-tank physics on. |
  new: "Yes" records the tank's volume — and with a throttling mixing valve and the two-zone model, the top probe below it switches the two-tank physics on. |
- **243** `db3b2e5e25` D5-s1-05, now
  old: A hot top over a cold bottom means the charge is nearly spent.
  new: The charge counts as spent once the tank averages no more than 2 °C above the pump's own tank.
- **263** `1a75b8a2f8` D5-s1-02, now
  old: Submitting the page moves straight to a screen that reads your heat pump's own entities:
  new: Quick setup opens with a screen that reads your heat pump's own entities, before the questions above:
- **278** `619dc2fe51` D5-s1-02, now
  old: Keep what looks right, clear what does not, and the wizard continues to the menu.*
  new: Keep what looks right, clear what does not, and the wizard goes on to the Quick setup questions, or to the menu if you did not choose Quick setup.*
- **312** `836bfb72bf` D5-s1-02, now
  old: - **Leaving the device empty is a decline, not an error.** Nothing is written, and the flow continues to the menu.
  new: - **Leaving the device empty is a decline, not an error.** Nothing is written, and the flow goes on to the Quick setup questions, or to the menu if you did not choose Quick setup.

### docs/configuration.md

- **84** `49d894d11a` D5-s1-11, now
  old: | Enable scenario savings | off | Enables counterfactual scenario tracking for this entry. |
  new: | Enable scenario savings | on here, otherwise off | Enables counterfactual scenario tracking for this entry. The box comes ticked on this screen; an entry that never showed it has it off. |
- **101** `7830743463` D5-s1-03, now
  old: Without it — and without the heat-curve or frequency-control paths — the plan is published on sensors for your own automations to act on ([worked examples](automations.md)).
  new: Without it, and with heat-curve control, frequency control and **Pump duty control** all off, the plan is published on sensors for your own automations to act on ([worked examples](automations.md)).
- **150** `3bd3be8603` D5-s1-02, now
  old: After Quick setup, and on the full path when the offer is switched on, this screen reads the heat pump's own entities.
  new: Quick setup opens with this screen; on the full path it appears only when the offer is switched on and a device qualifies. It reads the heat pump's own entities.
- **253** `574aa1e1ec` D5-s1-11, now
  old: Their fields, once written, are what switches the two-zone model on, and a fresh install should not be given a two-zone model it did not ask for.
  new: The two-zone page is where the wizard asks whether the house has two zones, and a fresh install should not be given a two-zone model it did not ask for.
- **384** `99ac75706c` D5-s1-11, skip:R13-HELP-PAGE
  old: Four of the pages save nothing — *Your system, as configured*, *Set-up check* and *All settings as text* are read-only, and *Find a setting* only opens another page — and one more, *Reset to factory defaults*, is an action behind a confirmation rather than settings.
- **384** `0862ae5798` D5-s1-11, now
  old: Each page saves on its own, so changing one setting never touches another page's values.
  new: Each page saves on its own. Three of them also write values shown on other pages: *Quick setup* and the building questionnaire store the thermal values they derive, and *Set-up check* stores the figure you confirm.
- **704** `3d5c3b06d3` D5-s2-02, now
  old: Nothing is written until that second submit, a field you clear is left as it was, and if nothing is found, nothing is written at all.
  new: Nothing is written until that second submit, and a field you clear is left as it was. If nothing is found nothing is written either, except that a changed *Offer this pre-fill at setup* switch is saved when you picked no device.
- **769** `efb6aade98` D5-s2-02, reread:R13-SETTINGS-TABLE
  old: | VAT multiplier | 1.0 | 0–2 | Applied to entity-sourced prices as value × VAT + surcharge.
  new: | VAT multiplier | 1.0 | 0–2 | Applied to entity-sourced prices as value × VAT + surcharge; 0 counts as 1.
- **805** `d6412c8d6a` D5-s1-04, now
  old: A measured COP, and the heat pump grade, need metered heat over metered power; without a heat reading at all the Health tab says COP cannot be measured on this install. |
  new: A measured COP, and the heat pump grade, need metered heat over metered power, or a COP sensor not marked as an estimate; with neither a heat reading nor a COP sensor the Health tab says COP cannot be measured on this install. |
- **812** `74d8b58377` see line, now
  old: | Water flow sensor | none | a `sensor` in L/min, L/s, m³/h or kg/s | The water flow in the heat pump's own loop: the same water as the heat pump's supply and return temperature sensors, upstream of any mixing valve, buffer-to-house circuit or wood tank.
  new: | Water flow sensor | none | a `sensor` in L/min, L/s, L/h, m³/h, m³/s, kg/s, kg/min or kg/h | The water flow in the heat pump's own loop: the same water as the heat pump's supply and return temperature sensors, upstream of any mixing valve, buffer-to-house circuit or wood tank.
- **840** `611c01d2ca` see line, now
  old: It also decides what the duty ledger counts as a hot-water run (see *A mode select that shows its own write*).
  new: It also decides what the duty ledger counts as a hot-water run (see [A mode select you built yourself](#a-mode-select-you-built-yourself)).
- **864** `30faccc0d9` see line, now
  old: | Hot water only | *DHW (Hot Water)*, when the mode entity offers it | the **hot water set-point** on the hot water page | the space gate (below) |
  new: | Hot water only | *DHW (Hot Water)*, when the mode entity offers it | the **Heat pump DHW set-point entity** on the hot water page | the space gate (below) |
- **870** `4f44912c4e` D5-s1-11, now
  old: A lower planned level moves the target toward the return-water temperature, or toward 35 °C when no return sensor is configured, so the pump's own water thermostat can deliver that level.
  new: A lower planned level moves the target toward the temperature of the water coming back, so the pump's own water thermostat can deliver that level. That is the first of these sensors that reads: heat pump return, buffer tank, floor return, valve outlet. With none of them it is taken as 35 °C.
- **920** `36403cbcac` D5-s1-11, now
  old: - A ceiling write counts as "the pump may draw its maximum" for the learned power range and the ceiling probe only while the measured return sits at least 5 K below the ceiling.
  new: - A ceiling write counts as "the pump may draw its maximum" for the learned power range and the ceiling probe only while the measured inlet water sits below the ceiling by at least the *Minimum lift above the inlet water* (5 K by default).
- **1038** `9f7f52f2b6` D5-s1-03, now
  old: - **Idle steps leave the mode alone.** The mode on the pump served the duty that just finished, whose thermostat the plan has just satisfied, so it is the least likely to start anything; *Heating + DHW* would arm both.
  new: - **Idle steps leave the mode alone.** The mode on the pump served the duty that just finished, whose thermostat the plan has just satisfied, so it is the least likely to start anything; *Heating + DHW* would arm both. One exception: while space heating alone is blocked and there is a hot water tank, an idle step writes the hot-water mode, because the mode left may be *Heating*.
- **1108** `2e32b20e3e` D5-s1-03, now
  old: A stale plan, comfort mode, a system-identification experiment and unloading the integration all get the fallback row, the space set-point apart, and an unload after a short wait (see below).
  new: A stale plan, comfort mode and unloading the integration all get the fallback row, the space set-point apart, and an unload after a short wait (see below). A system-identification experiment does not: its steps are written as heating or idle, and as hot water when a sweep finds the tank below its start temperature.
- **1129** `40be79f91e` D5-s1-03, reread:R13-HOLD-LEDGER
  old: To change the pump by hand, turn **Optimizer active** off first: from then on nothing is written to the pump, not even the fallback row, until you turn it back on — except the space set-point, restored once as described next.
  new: To change the pump by hand, turn **Optimizer active** off first. That writes the fallback row once and restores your space set-point, as described next. After that nothing is written to the pump until you turn it back on.
- **1184** `0f55492113` D5-s1-03, reread:R13-HOLD-LEDGER
  old: - **A pump in cooling is left alone.** While the mode reads *Cooling* or *Cooling + DHW*, nothing is written: not the mode, not the set-points, not the silent switch, and not the heat pump power switch, which is switched neither on nor off, by the plan, a boost or the early cut-off.
  new: - **A pump in cooling is left alone.** While the mode reads *Cooling* or *Cooling + DHW*, the mode, the set-points, the silent switch and the heat pump power switch are not written. The power switch is switched neither on nor off, by the plan, a boost or the early cut-off. Two writes go on: the compressor frequency where the optimizer controls it, and the pump's own night-mode hours.
- **1184** `07c5b43176` D5-s1-03, reread:R13-HOLD-LEDGER
  old: What the optimizer had written to them is handed back once when the mode turns to cooling: the pump switched on, the displace to 0 or the curve's own value, the valve to the value read before its first write; while the [fault hold](#a-pump-that-reports-a-fault) holds, once it clears.
  new: What the optimizer had written to them is handed back once when the mode turns to cooling: the circulation pump to on or off as it read before the first write, the displace to 0 or the curve's own value, the valve to the value read before its first write; while the [fault hold](#a-pump-that-reports-a-fault) holds, once it clears.
- **1234** `5e7b01745e` D5-s1-11, now
  old: - **Its own mode is not a pump limit.** A mode the optimizer wrote does not stop the next plan from heating the house or making hot water, even when the pump has not shown it yet or after a restart; one set by anybody else does.
  new: - **Its own modes are not a pump limit.** Under *Control*, a pump that reads *Heating*, *DHW (Hot Water)* or *Heating + DHW* does not stop the next plan from heating the house or making hot water, whoever set that mode: the optimizer writes the one it needs. A mode it never writes, such as *Cooling*, does.
- **1239** `aa873c5cce` D5-s1-03, now
  old: docs/configuration.md#aa873c5cce
  new: **Observe** writes nothing, apart from the write back to heating under **No cooling circuit** ([above](#pump-duty-control)).
- **1239** `0abb6bfcc5` D5-s1-03, now
  old: *Off* (the default) does neither.
  new: *Off* (the default) keeps no ledger, and that same write back is its only write.
- **1239** `6a117f9d52` D5-s1-11, skip:R13-HOT-WATER-STEP
  old: In *Observe* and *Control* the optimizer keeps a ledger of the last 24 hours: per 15-minute step, the duty the plan wanted against what the pump did, and a verdict — *delivered*, *no-rise* (a hot-water run, read from the operating mode, on a tank that rose less than 0.5 °C from the step's start to its end), *space-instead*, *dhw-instead*, *idle-instead*, *not-startable* (a hot-water step left idle on a tank at or above the pump's own start temperature), *device-fault* (a step in which the pump's fault alarm held actuation; the step in which a long fault began keeps its own verdict, because a row is closed when its step ends), *frost-hold*, *incomplete* (the optimizer did not watch the whole step: Home Assistant restarted, or the step's first or last reading is more than 2 minutes from its edge), *unmeasured* (sensor label "Unmeasured") or *baseline* (no plan duty).
- **1239** `bb53b590dd` D5-s1-11, reread:R13-HOLD-LEDGER
  old: Each step also records the tank temperature at its start and end, the minutes the mode read hot water, and, on a step that did something other than its plan, the power-switch and mode writes made in it with their reason (the plan, a boost, the early cut-off, a supply hold, a frost hold).
  new: Each step also records the tank temperature at its start and end and the minutes the mode read hot water. A step that did something other than its plan also records the power-switch and mode writes made in it with their reason: for the switch the plan, a boost, the early cut-off, a supply hold or a frost hold, for the mode the step, a write ahead of a switch-on, or a release.
- **1355** `aa6ebc4c79` D5-s1-11, now
  old: The indoor temperature sensor on **Sensors and entities** is still the one the model runs on, and the plan uses the rooms only with the setting below.
  new: The indoor temperature sensor on **Sensors and entities** is still the one the model runs on. While it is not set or does not read, the mean of the rooms stands in for it; apart from that the plan uses the rooms only with the setting below.
- **1356** `51346b7059` D5-s1-11, now
  old: | Let a cold room raise the planned minimum | off | on / off | Off, a room list changes nothing in the plan.
  new: | Let a cold room raise the planned minimum | off | on / off | Off, a room list changes nothing in the plan while the indoor temperature sensor reads.
- **1356** `59ac43d001` D5-s1-11, now
  old: The raise is the coldest such room's shortfall less the house's own, at most 1 °C, and it never lifts the minimum above your comfort target for that hour — so the plan holds the house at its target while a room is short; raise the target for more.
  new: The raise is the coldest such room's shortfall less the house's own, at most 1 °C, and it never lifts the minimum above your comfort target for that hour. With the shipped 19 °C minimum the plan then holds at most 20 °C for a short room; raise the minimum for more.
- **1426** `a5152ec74c` D5-s2-02, now
  old: Turning it on adds the *Second Heat Source* and *Manual Control* switches. |
  new: Turning it on adds the *Second Heat Source Status* sensor and the *Second Heat Source* and *Second Heat Source Manual Control* switches. |
- **1427** `bffc1258b3` D5-s1-11, reread:R13-SETTINGS-TABLE
  old: | Its cost per kWh of heat | none | 0–10 per kWh, in your price currency | The fuel price per kWh of heat delivered, the source's efficiency included: oil at 15 per litre, about 10 kWh per litre and 90 % efficiency is 15 / (10 × 0.9) ≈ 1.67 per kWh.
  new: | Its cost per kWh of heat | none | 0–10 per kWh in your price currency, more in a currency with small units (0–500 in HUF) | The fuel price per kWh of heat delivered, the source's efficiency included: oil at 15 per litre, about 10 kWh per litre and 90 % efficiency is 15 / (10 × 0.9) ≈ 1.67 per kWh.
- **1486** `c7df663538` D5-s1-11, reread:R13-SETTINGS-TABLE
  old: | Derive thermal values from the building type | off | on/off | While this is on, **every save of this page** recalculates the ten derived values on *Thermal model (expert)* from your answers below and overwrites whatever is there.
  new: | Derive thermal values from the building type | off | on/off | While this is on, **every save of this page** recalculates ten derived values from your answers below, four on *Thermal model (expert)* and six on *Two-zone model*, and overwrites whatever is there.
- **1486** `0758c57241` D5-s1-11, now
  old: docs/configuration.md#0758c57241
  new: Apart from that it runs when you answer the questionnaire at setup and when you submit **Quick setup**.
- **1512** `3ad7f5da2d` D5-s1-11, now
  old: **Automatic** counts a power switch plus a setpoint with no frequency entity as on/off, anything else as modulating. |
  new: **Automatic** counts a pump with a power switch and no frequency entity as on/off, anything else as modulating. |
- **1688** `ab6dacf0fb` D5-s1-11, now
  old: A write that fails, times out or does not read back raises a repair notice, is retried on the next update, and the notice clears on the first write that goes through.
  new: A write that fails, times out or does not read back raises a repair notice, which clears on the first write that goes through. A switch-on is tried at most twice in one boost; a switch-off is sent again on every update until it holds.
- **1763** `06c1a80690` D5-s2-02, now
  old: On an on/off compressor whose minimum power is above that ceiling the pump cannot run under it, so the plan keeps the pump off at those steps and reports the shortfall. |
  new: For an on/off compressor the ceiling never goes below the pump's minimum power, so the pump can always run under it. |
- **1790** `765f2287a9` D5-s1-11, now
  old: A rate must be zero or above and at most 10 per kWh — a negative rate or one that size is refused when the page is saved, since the first is a sign slip and the second is öre typed where whole units were meant. |
  new: A rate must be zero or above and at most 10 per kWh, or more in a currency with small units (500 in HUF). Anything else is refused when the page is saved: a negative rate is a sign slip, and one that large is öre typed where whole units were meant. |
- **1845** `2ce98b85f0` D5-s2-02, skip:R13-HELP-PAGE
  old: - **You review every change.** Leaving the review form unchanged or clearing proposed fields writes nothing.
- **1937** `1b33070272` D5-s1-11, now
  old: On every layout the heat pump also feeds the hot water tank directly whenever hot water is modelled; that pipe is left out above to keep the sketches readable.
  new: Wherever hot water is modelled the heat pump also feeds the hot water tank directly, except with a combi store, where the buffer tank feeds it; that pipe is left out above to keep the sketches readable.
- **2024** `f3f4ade5ac` D5-s1-11, now
  old: The Away switch and the Away Expected Return datetime call this service; they are not a second store.
  new: The Away switch and the Away Expected Return datetime set the same away state as this service; they are not a second store.
- **2177** `4d81106e62` D5-s1-11, now
  old: However it ends, five self-tests then run once in the background, read only and within 15 minutes together: the stored documents against their declared domains, the accuracy monitor re-derived from its store, one what-if solve with no change, the inputs' missing and unchanged readings, and the price and forecast feeds across the week — with the longest gap between published payloads (a price feed that is failing publishes nothing, so the gap is the only record of it) and the outage streak the collection ended in.
  new: However it ends, six self-tests then run once in the background, read only and within 15 minutes together: the stored documents against their declared domains, the accuracy monitor re-derived from its store, one what-if solve with no change, the inputs' missing and unchanged readings, the set-up check, and the price and forecast feeds across the week — with the longest gap between published payloads (a price feed that is failing publishes nothing, so the gap is the only record of it) and the outage streak the collection ended in.

### docs/how-it-works.md

- **109** `9aefd3fcf9` see line, now
  old: A one-zone space-only solve scores five candidate profiles cheaply, six beside hot water (a warm start or naive guess, price-ranked profiles at different energies, the reference thermostat schedule, and the all-off plan).
  new: A one-zone space-only solve scores five candidate profiles cheaply, six beside hot water (a warm start or naive guess, price-ranked profiles at different energies, the reference thermostat schedule and, with no hot water, the all-off plan).
- **109** `29af460989` D5-s1-14, now
  old: A two-zone solve has six starts from `_space_only_starts`, seven from `_dhw_space_starts`, plus the two best continuation starts in `optimizer.py`.
  new: A two-zone solve builds six starts (`_space_only_starts`), or seven beside hot water (`_dhw_space_starts`). On the space-only path a smoothed solve first moves the six, and the two best of them go on (`_with_continuation` in `optimizer.py`).
- **229** `abee764443` D5-s1-14, now
  old: - the **DHW tank** charges at `compute_cop_dhw` at the tank's temperature: the buffer's own flow-derated law, on every plant, so the two tanks cost the same per kWh at the same water temperature.
  new: - the **DHW tank** charges at `compute_cop_dhw` at the tank's temperature, with the buffer's own flow-derated law on every plant. The two tanks still differ per kWh at the same water temperature: each charge has its own offset, and the buffer is derated only behind a throttling valve.
- **356** `20db0b7abb` D5-s1-14, now
  old: In two-zone mode (`ThermalModel._zone_loss`), that formula applies directly to the upper floor; the lower floor uses half the wind speed and half the precipitation (`wind_speed * 0.5`, `precipitation * 0.5`).
  new: In two-zone mode (`zone_groups.zone_loss`), that formula applies directly to the upper floor; the lower floor uses half the wind speed and half the precipitation (`wind_speed * 0.5`, `precipitation * 0.5`).
- **404** `f5bc6cf018` D5-s1-14, now
  old: That is open-loop: nothing corrects it, so it can drift from the real downstairs over a long cold spell, and a repair notice says so rather than letting a modelled number pass for a measured one.
  new: Nothing measures the real downstairs, so it can be colder or warmer than the model says for as long as the cold spell lasts; a repair notice says so rather than letting a modelled number pass for a measured one.
- **507** `846231e346` D5-s1-14, now
  old: - **Outside the frames** there is no availability requirement at all.
  new: - **Outside the frames** the tank only has to stay above *Let the tank cool to* (20 °C by default).
- **530** `5eb89fed17` see line, now
  old: Switching the optimizer off inside a window undoes nothing.
  new: Switching the optimizer off inside a window hands the silent switch, or the pump's own night hours, back to the values they had before.
- **530** `18f3321713` D5-s1-14, now
  old: Each row is a day selector, start, end and an action: **Silent** caps the compressor in those hours; **Off** means the plan schedules no space heating and no hot-water slots in the window, with nothing extra written.
  new: Each row is a day selector, start, end and an action. **Silent** caps the compressor in those hours where the optimizer can hold a control for it: a *capacity limited* switch, or the pump's own night hours with one window a day; without either the plan is not capped and a repair notice says so. **Off** means the plan schedules no space heating and no hot-water slots in the window, with nothing extra written.
- **568** `9f0a52c9e2` see line, reread:R13-HOT-WATER-STEP
  old: The decay above is not the formula below plotted; it is the shipped tank simulation perturbed by one kWh and asked what is left.
  new: The decay above is not the formula below plotted; it is the shipped tank simulation perturbed by 0.05 kWh and asked what is left.
- **575** `e374462cc8` D5-s1-14, now
  old: The decay factor *is* the standby loss, so buying early is automatically priced above buying late and no artificial "don't pre-heat more than N hours ahead" cap is needed — none is applied.
  new: The decay factor *is* the standby loss, so buying early is automatically priced above buying late. The search still looks first at the hours the tank can hold its heat before a shortfall, and earlier only if none of those can be used.
- **680** `032f226091` see line, now
  old: The **buffer** tank rate uses the same estimator, but only when a buffer tank temperature sensor is configured.
  new: The **buffer** tank rate uses the same estimator, but only with a buffer tank temperature sensor and no throttling valve.
- **693** `bea195fb0a` D5-s1-14, now
  old: Where the plan does not, the tank is charged as far as the plan goes, the notice says how hot it got, and the cycle stays due and is planned again a day later.
  new: Where the plan does not, the tank is charged as far as the plan goes, the notice says how hot it got, and the cycle stays due. It is planned again a day later; with no tank sensor, a tank that stopped warming, or a limit set below the target it waits the whole interval.
- **740** `e77f9d2b97` D5-s1-14, now
  old: - **Heavy-day targets** (opt-in): the integration learns how much hot water each frame actually draws — whole occurrences, weekdays and weekends separately — and readies the tank for the 90th-percentile day of *that* frame rather than the average.
  new: - **Heavy-day targets** (opt-in): the integration learns how much hot water each frame actually draws — whole occurrences, one record per frame — and readies the tank for the 90th-percentile day of *that* frame rather than the average.
- **884** `65af954395` D5-s1-14, now
  old: - **Only exceeding the peak already billed this month costs anything.** If the month has a 9 kW peak recorded, an 8 kW hour is free — the bill is already set.
  new: - **Only an hour above the lowest of the billed peaks costs anything.** With the month's three highest hours billed and already at 9 kW, an 8 kW hour is free — the bill is already set.
- **912** `e4c88ff7e8` D5-s1-14, now
  old: The DSO bills the *average* over a metering window, so mid-window the damage is not yet done: when the projected window average crosses the billed threshold (or the main fuse), the guard defers what can wait — electric hot water and a small heat-curve nudge — for the rest of the window, then releases.
  new: The DSO bills the *average* over a metering window, so mid-window the damage is not yet done: when the projected window average comes within the *Peak guard margin* (0.5 kW by default) of the billed threshold or the main fuse, the guard defers what can wait — electric hot water and a small heat-curve nudge — for the rest of the window, then releases.
- **926** `cd14d6585c` D5-s1-14, now
  old: - **The fuse advisor** answers, monthly, whether this house — with its peaks flattened — would run under the next-smaller main fuse, and what that would do to comfort and the bill.
  new: - **The fuse advisor** answers, once a week, whether this house — with its peaks flattened — would run under the next-smaller main fuse, and what that would do to comfort and the bill.
- **947** `87810985fd` D5-s1-14, now
  old: The **Compressor Starts** sensor counts realised starts from the power meter (debounced, and blind to the immersion element on purpose).
  new: The **Compressor Starts** sensor counts realised starts from the compressor frequency sensor, or from the power meter where there is none (debounced, and blind to the immersion element on purpose).
- **1004** `20be1e94cd` D5-s1-05, now
  old: The probe pair also ends the keep-assuming-the-fire window early once a hot top sits over a cold bottom, because that charge is nearly spent whatever the timer says.
  new: The probes also end the keep-assuming-the-fire window early: once the wood tank averages no more than 2 °C above the pump's own tank, no heat is left to count, whatever the timer says.
- **1023** `86c346323c` D5-s1-05, now
  old: **With a two-zone house and a mixing valve, the wood tank becomes its own modelled store.** With a wood-tank probe, top or bottom, configured on such a system, the model simulates two tanks side by side: a burn charges the *wood* tank, the 4-way valve draws wood-first while the wood side can meet the flow temperature and shifts to the heat-pump tank as it depletes, and the blend law is the same one the outlet sensor measures, so model and measurement cannot disagree.
  new: **With a two-zone house and a mixing valve, the wood tank becomes its own modelled store.** It needs the wood tank's top probe; a bottom probe makes the reading better but is not enough alone. The model then simulates two tanks side by side: a burn charges the *wood* tank, the 4-way valve draws wood-first while the wood side can meet the flow temperature and shifts to the heat-pump tank as it depletes, and the blend law is the same one the outlet sensor measures, so model and measurement cannot disagree.
- **1023** `c1799d9080` D5-s1-05, now
  old: Without the probe, or while it is stale, the wood tank is not a store of its own: the model keeps the one buffer tank, and a burn is the bounded free heat described above.
  new: Without the top probe, or while it is stale, the wood tank is not a store of its own and no free heat is counted: the model keeps the one buffer tank, and a burn only holds hot-water charging back.
- **1110** `d6d24eae22` D5-s1-14, now
  old: Away state can come from a person, a device tracker, a calendar entry or a plain toggle, and the return time from a datetime helper or the end of a calendar event.
  new: Away state can come from a person, a device tracker, a calendar event, a binary sensor or the Away switch, and the return time from *Away Expected Return* or the end of the calendar event.
- **1203** `798e62a91d` D5-s1-14, now
  old: The reverse never holds: an unconfigured slot, an unavailable entity, an unrecognised mode and a reading past its age limit all mean *no evidence*, and no evidence changes nothing.
  new: The reverse never holds: an unconfigured slot, an unrecognised mode and a reading past its age limit all mean *no evidence*, and no evidence changes nothing. One reading outlives its entity: a mode entity that stops answering keeps its last good mode for up to three hours.
- **1218** `4f325978e8` D5-s1-04, now
  old: | Heat pump power meter | Real COP, predicted-versus-actual cost, reliable wood-furnace detection |
  new: | Heat pump power meter | Predicted-versus-actual cost, reliable wood-furnace detection and, with a heat reading, a measured COP |
- **1282** `401bc82ee0` D5-s1-04, now
  old: With a power meter, COP becomes observable instead of derived from a nameplate figure and a temperature curve.
  new: With a power meter and a heat reading, COP is measured instead of derived from a nameplate figure and a temperature curve. With the power meter alone, the optimizer corrects its COP model from the power the pump drew against the power the plan asked for.
- **1295** `e0f2af6e90` D5-s1-04, now
  old: **Measured COP, and the model's COP.** A COP is *measured* only where both sides are meters: a heat energy meter or a thermal power meter for the heat, and a power or energy meter for the electricity, neither of them the pump's own estimate (the *meter or estimate* settings on the **Power and solar sensors** page), and, for an interval that heated hot water, a heat reading declared to see the hot-water circuit.
  new: **Measured COP, and the model's COP.** A COP is *measured* in two cases: a COP sensor gives it, or both its sides are metered. The heat side is a heat energy meter, a thermal power meter, or a flow sensor with the supply and return probes; the electric side is a power or energy meter. None of them may be the pump's own estimate (the *meter or estimate* settings on the **Power and solar sensors** page). An interval that heated hot water also needs a heat reading declared to see the hot-water circuit.
- **1385** `870737849b` see line, now
  old: On a mild, cheap night the integration runs a small deliberate heating step and fits the first-order response, getting the time constant and loss coefficient in days rather than the weeks passive learning needs.
  new: On a mild, cheap night the integration runs a small deliberate heating step and fits the response of the room and the slab, getting the time constant and loss coefficient in days rather than the weeks passive learning needs.
- **1476** `935aacc505` D5-s1-07, reread:R13-SYSID-ONE-FIT
  old: The fit regresses the room's rate of change on `(T_room − T_out)`, applied power and a **constant**, over both the step and relaxation phases: relaxation carries the cleanest information about the loss coefficient (no input to confound it), the step carries the information about thermal mass.
  new: The fit runs a small model of the room and its slab through the whole experiment and adjusts three figures until the model follows the measured room temperature: the loss coefficient, the room's thermal mass and a **constant** free heat. It uses both phases: relaxation carries the cleanest information about the loss coefficient (no input to confound it), the step carries the information about thermal mass.
- **1492** `8c0eef230a` D5-s1-07, reread:R13-SYSID-ONE-FIT
  old: So the intercept is ridged toward a **genuine prior** — the configured internal gains divided by the configured thermal mass, not toward zero — with a Bayesian weight calibrated by the data's own noise.
  new: So the free heat is held near a **genuine prior**, the house's own learned night free heat, and not near zero.
- **1492** `2a276fcdc9` D5-s1-07, reread:R13-SYSID-ONE-FIT
  old: A first unregularised pass measures the residual scatter, and the prior then enters as exactly one pseudo-observation whose uncertainty is a generous ±0.5 kW on the gains.
  new: The prior enters as one extra observation with a fixed uncertainty of ±0.1 kW, the same every night.
- **1492** `b5a741ba18` D5-s1-07, reread:R13-SYSID-ONE-FIT
  old: Clean data out-weighs the prior and recovers the truth; a noisy night leans on the prior instead of handing the collinear intercept the noise.
  new: A night that says much about the free heat moves it off the prior; a night that says little leaves it there, instead of handing the free heat the noise.
- **1500** `c4708c2f88` D5-s1-07, reread:R13-SYSID-ONE-FIT
  old: If the data cannot support three columns at all, the fit degrades to the two-column form and reports no gains figure.
  new: (delete the sentence)
- **1532** `683233583e` D5-s1-14, now
  old: | DHW draw quantiles | Observed tank temperature drops per frame | Weekday/weekend split; blend ramps with occurrence count |
  new: | DHW draw quantiles | Observed tank temperature drops per frame | One record per frame; blend ramps with occurrence count |
- **1537** `225d79e35b` D5-s1-14, now
  old: It surfaces as the **Open Window Detected** binary sensor, and can optionally (off by default) ease the heating target by 1 °C while the window is open.
  new: It surfaces as the **Open Window Detected** binary sensor, and can optionally (off by default) lower the coldest indoor temperature the plan accepts by 1 °C while the window is open.
- **1586** `f83a1b5d21` D5-s1-14, now
  old: All three detectors — open window, compressor health, snapshot bias — share one CUSUM primitive: accumulate evidence beyond a per-sample allowance, trip on the accumulated total, release with hysteresis, so a noisy but centred signal accumulates nothing.
  new: Two of the detectors, open window and compressor health, share one CUSUM primitive: accumulate evidence beyond a per-sample allowance, trip on the accumulated total, release with hysteresis, so a noisy but centred signal accumulates nothing. The snapshot bias alarm counts consecutive days outside its band instead.
- **1597** `c35fc081c8` see line, reread:the table under it
  old: Everything below is built on those codes:
  new: The first two rows below are built on those codes:
- **1667** `23e8c838da` D5-s1-14, now
  old: - it **never overshoots more than 0.15 past the true error**;
  new: - it **ends no more than 0.15 past the true error**;

### docs/dashboard-card.md

- **46** `cf0573d63d` D5-s1-12, now
  old: `HPO_PAGES_OUT=docs/img/card node tests/card_browser.mjs` re-takes all of them, light and dark.
  new: `HPO_PAGES_OUT=docs/img/card node tests/card_browser.mjs` re-takes all but one of them, light and dark; the weekly hot-water band is drawn by `docs/img/model/make_card_weekly_figure.mjs`.
- **63** `2e38c75868` D5-s1-12, reread:R13-SEAM-LIFECYCLE
  old: | **Planning…** | Setup has finished and the first plan is still being calculated, for at most one optimization interval.
  new: | **Planning…** | Setup has finished and the first plan is still being calculated, for at most one optimization interval and the 30 minutes a solve may take.
- **73** `c79211eae7` D5-s1-12, reread:R13-SEAM-LIFECYCLE
  old: Once setup has finished and the first plan is being calculated, it says "Calculating the first plan…" instead, for at most one optimization interval.
  new: Once setup has finished and the first plan is being calculated, it says "Calculating the first plan…" instead, for at most one optimization interval and the 30 minutes a solve may take.
- **90** `1a59aec501` see line, now
  old: While a boost is off the row offers four lengths, `2 h`, `4 h`, `6 h` and `8 h`; one tap starts a boost of that length (the pressed pill reads *Starting…* until the switch turns on).
  new: While a boost is off the row offers four lengths, `2 h`, `4 h`, `6 h` and `8 h`; one tap starts a boost of that length (a note beside the pills reads *Starting…* until the switch turns on).
- **124** `105dfb5e0a` D5-s1-12, now
  old: Each is the electricity price the plan priced a step at divided by the COP the plan expects for that step, so it reads in your currency per kWh of heat, on the same axis as the electricity price.
  new: For the heat pump, each is the electricity price the plan priced a step at divided by the COP the plan expects for that step; for a second heat source it is that source's own fuel cost. Both read in your currency per kWh of heat, on the same axis as the electricity price.
- **143** `1557938637` D5-s1-12, now
  old: The two photographs further down — the weekly band and the Advisor page — are the shipped card itself, rendered in a headless browser against the same solved plan.
  new: The photographs further down are the shipped card itself, rendered in a headless browser against the same solved plan.
- **158** `9c73ea5708` D5-s1-12, now
  old: The solid line between them is the whole-house temperature the optimizer plans against.
  new: The solid line between them is the whole-house temperature: the floors' mean, weighted by area. The optimizer keeps each floor within its own comfort limits.
- **190** `2ccfd73fcb` D5-s1-12, now
  old: That hover text also carries the sentence explaining what the dashes mean, which is the one place a puzzled reader looks.
  new: What the dashes mean is written in a note under the chips.
- **200** `d7eedd5ac6` D5-s1-12, now
  old: The lines are the narrative sensor's own, already in Home Assistant's language.
  new: Each row names its reason in the card's own words, in Home Assistant's language; the sensor's own line is shown only for a reason the card does not know.
- **215** `ab2092066f` D5-s1-12, now
  old: *No evidence yet — not a zero.* marks a part with nothing to grade.
  new: A part with nothing to grade says why, for example *Waiting for the first scored day.*; *No evidence yet — not a zero.* stands where no reason is known.
- **223** `7bc04407e3` D5-s1-12, now
  old: Where the run keeps a zone or tank above its floor, a line says how cold it would get without the run and when.
  new: Where keeping a zone or tank above its floor is the largest thing the run does, a line says how cold it would get without the run and when.
- **237** `95be861122` D5-s1-12, now
  old: The score has no value until enough history exists, the savings sensors go blank between optimizer runs.
  new: The score has no value until enough history exists, and the savings sensors have none until a plan has been solved.
- **358** `f4a9d054c1` D5-s1-12, now
  old: They are sized in `em`, and the card sets the single font size they derive from once the dialog has been laid out, from its measured width and clamped at both ends.
  new: Their sizes are pixel values times one scale, and the card sets that scale once the dialog has been laid out, from its measured width and clamped at both ends.
- **370** `5a9b078e7e` D5-s1-12, now
  old: It is drawn at all only when the plan is long enough to be worth zooming into.
  new: It is drawn when the plan is long enough to be worth zooming into, or when there is recorded history to pan back to.
- **384** `86c45ddec4` D5-s1-12, now
  old: There is no history of past plans to scroll back into: both plan sensors keep their `forecast` attribute out of the recorder, so nothing stores what an earlier plan said.
  new: There are no past plans to scroll back into: both plan sensors keep their `forecast` attribute out of the recorder. The one exception is each day's first plan, which the Savings page draws against what happened.
- **384** `cf358599ba` see line, now
  old: The window therefore stays between now and the end of the plan, and zooming out stops at the plan's real extent rather than at the configured plot width — past the optimizer's horizon there is empty chart, not more plan.
  new: The window therefore stays between now and the end of the plan, and zooming out stops at the plan's real extent or at the configured plot width, whichever is shorter — past the optimizer's horizon there is empty chart, not more plan.
- **392** `5f07301204` D5-s1-12, now
  old: The history is fetched from Home Assistant's recorder lazily, one 12-hour window per stretch you pan into, so a quick glance back costs one small request rather than the whole span.
  new: The history is fetched from Home Assistant's recorder lazily, one 12-hour window per stretch you pan into, so a quick glance back costs two small requests rather than the whole span.
- **455** `af69e86acd` D5-s1-12, now
  old: Press Enter to add a slot", or a slot's own start and end times.
  new: Press Enter to add or edit a slot.", or a slot's own start and end times.
- **482** `969f5a5166` D5-s1-12, now
  old: A hot water, quiet-hours or wood change sent together with a comfort change adds nothing to this figure: it prices the heating energy alone.
  new: A hot water or quiet-hours change sent together with a comfort change adds nothing to this figure: it prices the heating energy, and the firewood of a wood slot.
- **517** `ba61d7384e` D5-s1-12, now
  old: Each hot water window carries a day selector — *Every day*, *Weekdays* or *Weekend* — so a household whose mornings differ can say so from the card, in the grammar the integration's weekly windows use.
  new: Each hot water window carries a day selector — *Every day*, *Weekdays*, *Weekend* or a single weekday — so a household whose mornings differ can say so from the card, in the grammar the integration's weekly windows use.
- **542** `c0e65e909a` D5-s1-12, now
  old: Two buttons act on it: **Simulate these slots** prices the draft against the plan currently in force, and **Save as my schedule** writes it into the configuration through `apply_schedule`, after a confirming second press.
  new: Three buttons act on it. **Simulate these slots** prices the draft against the plan currently in force. **Reset** discards it. **Save as my schedule**, shown to administrators only, writes it into the configuration through `apply_schedule`, after a confirming second press.
- **596** `c5e60de55e` see line, reread:R13-HONEST-SAVING
  old: Receipt and table then note that the saving includes wood heat without counting its cost.
  new: Receipt and table then note that the firewood is not counted.
- **644** `e63f0ffee3` D5-s1-12, now
  old: The tiles exist only while the integration's price-tiles option is on; with it off the row is offered under **More advice, once turned on** instead.
  new: The tiles exist only while the integration's price-tiles option is on; with it off the row is offered under **More advice** instead.
- **709** `ff29ff1a06` D5-s1-12, now
  old: *Everything here is read from the integration's sensors; the card computes no figure of its own.* The page shows, top to bottom:
  new: *Everything here is read from the integration's sensors, but for the Debug collection row, which asks a service. The card itself works out only ages, shares and the highest free-heat hour.*
- **712** `ebfdb322df` D5-s1-12, now
  old: Home Assistant hides an unavailable entity's attributes, so the card cannot read the sensor's own `waiting_for` code and the reason is keyed by the sensor.
  new: Home Assistant hides an unavailable entity's attributes, so for those sensors the card cannot read `waiting_for` and keys the reason by the sensor; the savings and the score stay readable and name their own reason.
- **720** `5bac29daa3` D5-s1-12, now
  old: A failing input states what is wrong in words: stale, unavailable, entity not found, not a number, outside its plausible range, unrecognised state, or not a yes/no flag.
  new: A failing input states what is wrong in words: stale, unavailable, entity not found, not a number, outside its plausible range, unrecognised state, not a yes/no flag, unknown unit, no flow while running or not set up.
- **733** `6cf33f63e9` D5-s1-12, now
  old: - **Lower floor**, once learned: its share of the house-wide estimate, and how its own loss compares with the settings.
  new: - **Lower floor**: once learned, its share of the house-wide estimate and how its own loss compares with the settings; until then, how far the learning has come.
- **761** `4ecc10c2ef` D5-s1-12, now
  old: Tanks show a domed cylinder (with a drop for hot water), upper floor or house a radiator, and lower floor a slatted slab.
  new: Tanks show a domed cylinder (with a drop for hot water). A floor shows what heats it: a slatted slab for floor heating, a radiator, a fan convector, or a mark for several kinds.
- **796** `21e998fbdc` D5-s1-12, now
  old: An empty slot is a sensor this setup could use and does not have; it is shown on purpose.
  new: An empty slot is a sensor this setup could use and does not have. Each box folds its empty slots behind a line that counts them; open it to see them.
- **816** `6c3541a826` D5-s1-12, now
  old: On two-tank layouts the card offers up to four plumbing controls under the drawing.
  new: Above the drawing the card offers up to four plumbing controls on two-tank layouts, and the exchanger control on any layout with a separate hot-water tank.
- **816** `76529a072f` D5-s1-12, now
  old: While any plumbing answer is unset and drawn in its typical form, the legend adds "typical plumbing (not configured)".
  new: While the way the tanks are joined, or a drawn part, is unset and shown in its typical form, the legend adds "typical plumbing (not configured)".
- **826** `d6f43d6574` D5-s1-12, now
  old: When the heat pump's operating mode reads as cooling, its status says `cooling`, the Cooling box is marked as running and the strip names the figure "Cooling output".
  new: While the heat pump runs in a cooling mode and is not on hot water, its status says `cooling`, the Cooling box is marked as running and the strip names the figure "Cooling output".
- **932** `28ca37a0db` D5-s1-12, now
  old: Everything clickable is a real button: legend chips, expandable Plan by reason and Why now headers, and the header expand button.
  new: Legend chips, the expandable Plan by reason and Why now headers and the header expand button are real buttons; rows and chips drawn inside a diagram, and schedule slots, carry a button's role.
- **1088** `80e903bf42` D5-s1-12, now
  old: Editing is local to the card; only the Simulate, Save and Apply buttons reach Home Assistant. |
  new: Editing is local to the card until you press Simulate, Save or Apply, or move a temperature slider, which simulates by itself a moment later. |
- **1167** `bd8d931fbd` D5-s1-12, now
  old: Series whose sensor has no data are rendered as disabled (greyed-out) legend chips.
  new: Series whose sensor has no data keep a legend chip in italics with a dashed border; it can still be switched.

### docs/architecture.md

- **87** `fe8bf10e5f` D5-s1-10, reread:R13-SEAM-FEEDS
  old: Each is reached through a Home Assistant entity or service, never imported.
  new: Each is reached through a Home Assistant entity or service, or, for Tibber and Open-Meteo, over HTTP; none is imported.
- **91** `c6e1870c4c` D5-s1-10, skip:R13-SEAM-FEEDS
  old: `store.QuarantiningStore` is the persistence boundary, `open_meteo.py` owns the network client, and `issues.py` and `repairs.py` own the repair registry.
- **432** `5d3a66432d` D5-s1-10, now
  old: ```text prices ─┐ weather ┼─► coordinator._forecast_arrays() ──► ForecastArrays ──► optimizer.optimize() solar ─┘ │ │ ├─ learned price shape fills the unpublished tail ├─ with hot water: ├─ PV surplus replaces the import price │ plan the tank by LP, └─ Open-Meteo overrides irradiance by timestamp │ then solve space │ around it, then │ re-plan the tank │ against contention └─ without: solve directly │ entities ◄── coordinator._build_data_dict() ◄── OptimizationResult ◄──────┘ │ └─ composed from per-domain views (thermal, dhw, learning, measurement, grid, ECL110, external heat, health) ```
  new: ```text prices ─┐ weather ┼─► coordinator._forecast_arrays() ──► ForecastArrays ──► optimizer.optimize() solar ─┘ │ │ ├─ learned price shape fills the unpublished tail ├─ with hot water: ├─ PV surplus goes beside the import price │ plan the tank by LP, └─ Open-Meteo overrides irradiance by timestamp │ then solve space │ around it, then │ re-plan the tank │ against contention └─ without: solve directly │ entities ◄── coordinator._build_data_dict() ◄── OptimizationResult ◄──────┘ │ └─ composed from per-domain views (thermal, dhw, learning, measurement, grid, ECL110, external heat, health) ```
- **518** `56265508ed` D5-s1-04, now
  old: - **An honest COP state.** `accuracy.cop_observability` owns the state: no electric meter, then an electric meter with no measured heat, which reads "not measurable", then estimated inputs or a heat meter.
  new: - **An honest COP state.** `accuracy.cop_observability` owns the state, tested in this order: no electric meter; a COP sensor, measured or estimated; an electric meter with no measured heat, which reads "not measurable"; estimated inputs; a heat meter.
- **522** `bb44819856` D5-s1-10, skip:R13-SETTINGS-TABLE
  old: - **One options page template.** `config_flow.py` builds the options pages that edit stored fields from one field registry.

### docs/automations.md

- **3** `fd5cb04922` D5-s1-03, now
  old: Without a heat pump on/off switch — and without the heat-curve or frequency-control paths — the optimizer's plan is published on sensors for your own automations to act on ([configuration.md](configuration.md) says exactly that where the trade-off is made).
  new: Without a heat pump on/off switch, and with heat-curve control, frequency control and **Pump duty control** all off, the optimizer's plan is published on sensors for your own automations to act on ([configuration.md](configuration.md) says exactly that where the trade-off is made).

### docs/heat-curve.md

- **284** `f44ec26712` D5-s1-13, reread:R13-HOLD-LEDGER
  old: A write back that fails is logged, kept, and tried again at the next off or unload.
  new: A write back that fails is logged, kept, and tried again every cycle while the optimizer stays off, and at an unload.

## Four sentences to place by hand (their old sentence is not in `sentences.json`)
- how-it-works.md 613: "Before v5.1.10 the external clamp predicted the tank without draw relief, so it read in-frame
  top-ups, which exist precisely because the frame is draining the tank, as rating breaches and truncated them
  straight back out; it counts the draw now."
- how-it-works.md 1220: "| Cumulative energy meter | With a heat energy meter, the electricity side of the measured
  COP: it counts short runs that power readings miss. The cost figures stay on integrated power |"
- how-it-works.md 1681: "There is no assertion about the percentage of the error recovered. The one lower bound is a
  move of at least 0.05 toward the truth, so this document states no more than that."
- dashboard-card.md 1108: "The id you configured, if that entity exists and is a plan sensor of the right kind."
- README 761: the compressor's lowest and highest frequency are not on the page that sentence names; find the two
  fields' page in configuration.md and name it. configuration.md 1980: `restore_learned_snapshot` writes the entry
  too if `coordinator.py` 1121 is its path; then it belongs in the first list and "the other six" is five.
- configuration.md `aa873c5cce` ("Observe writes nothing") and `0758c57241` (when the derived values are
  recalculated): `apply.py` answers GONE for both at main, so they are not in the patch. Their lines and new
  words are in the list above.
- dashboard-card.md 819 "has no litres" is true once the code stops publishing a volume for an external station.

## Carries of the group
With content, still to do in this group:
- configuration.md 789: the 35 °C hold is written at the ceiling where the ceiling is lower (30 is
  written under a 30 °C ceiling); the sentence states 35 without that.
- configuration.md 2051: a stored forecast row measures about 1.1 to 1.8 kB, about 8 to 13 MB on the
  seventh day.
- configuration.md, the duty verdict: *unmeasured* is the word everywhere; only the *unknown* beside
  *unavailable* stays.
- README "writes again every 5 minutes": README 1040 already reads "on an optimization cycle and by
  retries, at most once every 5 minutes". Nothing left.

Unbuilt, ids without a section: round 12's D5-s1-01 to -08, D6-s7-25, D6-s1-91, D6-s9-02, D6-s1-85,
-87, -96, the two zone sentences of the late review, and the seven "act-wrong-first" facts.

## What tests/doc_claims.py says on a tree with these sentences (pins to move with them)
