![Heat Pump Cost Optimizer: model-predictive heating control for Home Assistant](./docs/img/readme/banner.png)

# Heat Pump Cost Optimizer for Home Assistant

Model-predictive heating control for Home Assistant. It plans your heat pump and your hot water 24 hours ahead against hourly electricity prices, the weather forecast, and a thermal model of your own house that it keeps correcting from your own sensors. The house stays as warm as you asked, bought in better hours.

[![HACS: custom](https://img.shields.io/badge/HACS-custom-026aa8.svg)](https://hacs.xyz)
[![Home Assistant: 2025.6.0+](https://img.shields.io/badge/Home%20Assistant-2025.6.0%2B-026aa8.svg)](https://www.home-assistant.io)
[![Python: 3.13+](https://img.shields.io/badge/Python-3.13%2B-026aa8.svg)](https://www.python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-d2601f.svg)](https://github.com/tvofi/heatpump_optimizer/blob/main/LICENSE)

[![Buy me a coffee](./docs/img/brand/coffee.svg)][coffee]

[coffee]: https://buymeacoffee.com/rpgshcwb2tp

> [!WARNING]
> **An experimental hobby project.** This is experimental software and a
> personal hobby project. It is not a commercial offering, it is provided as
> is, and it comes with no support obligation. It switches real heating
> equipment: there is no warranty of any kind, any use is entirely at your own
> risk, and it is not a safety device. Read the
> [Disclaimer](./DISCLAIMER.md) before installing.

[Product page](https://tvofi.github.io/heatpump_optimizer/): the project at a glance, every sentence of it quoted from this README and the docs.

![The dashboard card's plan chart: 24 hours of spot price, space-heating heat price, forecast temperature and solar, over the heating and hot-water slots the optimizer chose](./docs/img/card/card-plan-chart.png)

*The next 24 hours as the optimizer sees them — price, forecast, solar, and the
slots it picked for heating and for hot water. Screenshot of the shipped card
against a solved plan; [docs/dashboard-card.md](./docs/dashboard-card.md) reads
every mark on it.*

## Acknowledgement

This project began as a fork of
[**strutsfarm/heatpump_optimizer**](https://github.com/strutsfarm/heatpump_optimizer)
at version 2.2.0. The MPC formulation, the two-zone thermal model with its slab and buffer tank, the Tibber and weather integration, the config flow and the ECL110 heat-curve path are all originally strutsfarm's work. The companion [**strutsfarm/ecl110**](https://github.com/strutsfarm/ecl110) project provides the MQTT interface this integration drives. Versions 2.3.0 onward were developed
in this fork. Both projects are MIT licensed. The formal attribution is recorded
in [NOTICE](./NOTICE), and [LICENSE](./LICENSE) is kept as the verbatim MIT text.

## At a glance

| Plans ahead | Learns your house | Knows what power costs |
|---|---|---|
| A 24-hour model-predictive plan, re-solved every interval | Heat loss, tank cooling, COP and more, estimated from your own sensors | Spot prices, grid fees and the capacity tariff |
| **Handles real plumbing** | **Shows its work** | **You stay in charge** |
| Buffer tank, mixing valve and wood tank modelled | Every planned slot carries a reason code on the card | Pin exact run slots from the card editor |

## What it does

**Plans ahead instead of reacting.** A 24-hour model-predictive plan is re-solved
on every interval against the full forecast trajectory, not against the weather
right now. Space heating and hot water share one compressor, so they are planned
against each other rather than one after the other, and every planned slot
carries a reason code you can read off the card.

**Learns your house.** The heat-loss scale, tank cooling rates, the COP curve and
its defrost derate, the solar aperture, and internal gains are all estimated from
your own house. So are how the loss splits between floors, your hot-water draw
statistics, your revealed comfort preference, and a cool-only heat-curve correction. Every learner is snapshotted weekly (the last eight are
kept), and a drift watchdog can roll them back to the last healthy snapshot.

**Knows what your electricity actually costs.** It prices spot prices from Tibber
or a price sensor, time-of-use grid transfer fees, and the monthly capacity
(*effekt*) tariff with its billing clock. PV self-consumption is priced at what
consuming actually costs you, and a learned diurnal price prior fills the
unpublished part of the horizon.
A live peak guard and a main-fuse headroom advisor act inside the metering window
the plan never saw, and a contract comparison settles the month three ways so you
can see what your tariff choice is worth. Optional scenario savings sets your
cost beside an alternative price scenario — a flat price, a scaled or offset
copy of your prices, or a price sensor you pick.

One such price sensor comes from
[ha-nuclear-whatif](https://github.com/tvofi/ha-nuclear-whatif), a separate
integration that publishes hypothetical, counterfactual Nordic day-ahead prices.
Once it is installed, a repair offers to connect it to Scenario savings.

**Handles real plumbing.** A mixing valve is what lets a buffer tank store
anything, so it is modelled explicitly. A wood furnace tank is a store of its
own, drawn wood-first while it is usable, with an optional hot-water inlet coil.
Up to two room heat sources — a masonry heater, stove or fireplace, an
air-to-air pump or an electric panel — can be declared, and the heat they give
the room is counted. Your hydronic layout is picked from a catalog of drawn
arrangements rather than described in prose, and circulation pumps — the hot-water loop and the space
pump — are scheduled instead of left running.

**Hot water that fits your household.** Hot water is guaranteed inside demand
time frames rather than kept permanently hot, which is where most of the saving
comes from. The frames can differ by weekday — early on workdays, later on weekends — typed as `weekdays 06:00-08:30, weekend 08:00-09:30` or set one day at a time on the options page. The card's chart follows the resolved per-day schedule across midnight. Draw statistics are learned per window, with
a heavy-day (90th
percentile) target so the second shower is not the one that runs cold. A setpoint advisor proposes the cheapest setpoint that still covers those days, and a mixed-water sensor translates the tank into litres and shower minutes. Anti-legionella can be elastic and takes free disinfection when a burn or cheap hour delivers it anyway.

**Shows its work.** The plan is published as sentences grouped by reason, and
graded 0–100 across envelope, machine and operation. Energy and cost accumulate
into the Energy dashboard split by hot water versus space heating. Prediction
accuracy carries a signed bias, and a one-shot diagnosis attributes the last
interval's temperature error input by input. An advisor ranks the temperature
sensors you have not added by how much they would tighten the model — an
estimate, labelled as one — and a click assigns the sensor. Compressor starts
are counted from the meter, and the wear they imply is priced rather than
assumed.

**You stay in charge.** The card's editor pins exact run slots for up to 20 hours
and the optimizer plans around them. A what-if simulator prices a comfort change
before you commit to it, and a climate entity and a switch give you the ordinary
Home Assistant controls. Compressor frequency control is deliberately two-stage:
it observes and advises until you explicitly turn writing on.

**Stays out of trouble.** A staleness watchdog treats a sensor that stopped
updating as missing and pauses learning rather than training on a flatline. Open
windows are detected and freeze the learners that read room air. Away mode sets
back deeply. Within the 24-hour horizon it plans recovery in the cheapest hours
before you get home; past the horizon it holds setback until return minus
the estimated ramp minus 1 h. A holiday
calendar switches to its own comfort band and hot-water windows instead. An
optional mould guard watches surface humidity. Safety — tank minimums, the
legionella clock, the comfort floor — releases pinned slots it cannot honour and
tells you which.

**Fits your Home Assistant.** Entity names are translated into 6 languages (English, Swedish, German, Finnish, Norwegian Bokmål and Danish) and follow your Home Assistant language, without touching entity ids
or history. Monetary units follow the price feed's declared currency, or your
instance currency when the feed declares none.

<picture>
<source media="(prefers-color-scheme: dark)" srcset="./docs/img/readme/mermaid-how-the-pieces-fit-dark.png">
<img src="./docs/img/readme/mermaid-how-the-pieces-fit.png" alt="How the pieces fit: price, weather and sensor inputs feed the coordinator's price and thermal models, the optimizer and the safety layer; self-learning tunes the models; outputs are entities, the heat pump and the dashboard card">
</picture>

<details>
<summary><b>How the pieces fit</b> — inputs, coordinator, self-learning, outputs (diagram source)</summary>

```mermaid
flowchart LR
    subgraph inputs["Inputs"]
        tibber["Tibber API or a price sensor<br/>hourly prices"]
        weather["HA weather entity<br/>temperature, wind,<br/>rain, irradiance"]
        meteo["Open-Meteo<br/>optional irradiance"]
        ha["Your HA sensors<br/>temps, power, presence"]
    end

    subgraph brain["Coordinator (every interval)"]
        pm["Price model<br/>learned prior + tariffs<br/>+ grid fees"]
        tm["Thermal model<br/>house, slab, tanks,<br/>two zones, DHW"]
        opt["Optimizer<br/>24 h MPC plan"]
        guard["Safety layer<br/>peak guard, fuse,<br/>manual-plan pins"]
    end

    subgraph learn["Self-learning (background)"]
        acc["Prediction accuracy<br/>+ drift watchdog"]
        learners["Loss scale, COP,<br/>solar aperture, DHW draws,<br/>comfort weight, heat curve"]
        snap["Weekly snapshots<br/>(last 8 kept)"]
    end

    subgraph out["Outputs"]
        ent["Entities<br/>sensors, binary sensors,<br/>buttons, switches,<br/>climate, datetime"]
        card["Dashboard card<br/>plan chart + editor"]
        ctl["Heat pump switch /<br/>heat-curve displace /<br/>frequency advisor"]
    end

    tibber --> pm
    weather --> tm
    meteo -. "irradiance override" .-> tm
    ha --> tm
    pm --> opt
    tm --> opt
    opt --> guard
    guard --> ent
    guard --> ctl
    ent --> card
    card -- "services:<br/>apply_manual_plan,<br/>simulate_plan, assign_entity" --> brain
    acc --> learners
    learners --> tm
    learners --> snap
    snap -- "restore on drift" --> learners
    ha --> acc
```

</details>

## Requirements

- Home Assistant 2025.6.0 or newer (its admin-only action registration
  answers with a response; its own `requires-python` is `>=3.13.2`)
- Python 3.13 or newer. The suite is tested on 3.14.
- Electricity prices: a Tibber account with an API token
  ([developer.tibber.com](https://developer.tibber.com)), or a price entity — a
  Home Assistant price sensor such as Nord Pool exposing `raw_today` /
  `raw_tomorrow`
- A weather integration with hourly forecasts (Met.no or similar)
- `numpy` and `scipy`, installed automatically from the
  integration manifest

Everything else — indoor and outdoor thermometers, tank probes, a power meter —
is optional. The optimizer runs without them and gets steadily better with each
one you add.

## Minimal working setup

The two smallest setups that work, and what each piece is for. Every entity
below is picked in the setup flow — see
[Quick start](#quick-start--the-first-30-minutes).

**Plan only — nothing is switched.** Two things, and setup will not finish
without either:

- **A price source:** a Tibber token, or a price entity exposing `raw_today` /
  `raw_tomorrow` (Nord Pool or similar). Prices are what the plan is optimized
  against. Setup asks again until you give one, and checks a Tibber token
  with Tibber before it continues. If prices later stop arriving, the
  optimizer skips planning until they are back rather than plan on invented
  prices.
- **A weather entity with hourly forecasts.** The forecast outdoor
  temperature, wind and rain set how much heat the plan has to deliver hour
  by hour. If a forecast fetch fails, plans continue on the last forecast,
  marked stale.

With only these two, the plan is published on sensors for your own
automations to act on, and the optimizer switches nothing.

**The smallest setup that controls the pump.** Add **a `switch` that turns the
heat pump on and off** — the *Heat pump on/off switch* field on the
*Optional sensors* screen. The optimizer then turns the pump on and off to follow its plan.
Without it you are back to plan only. The switch is one
of three kinds of control; the heat curve and the compressor frequency are in
[Supported heat pumps and controls](#supported-heat-pumps-and-controls).

**The next addition worth making: an indoor temperature sensor.** Without one (and with no room thermometer list), only the first plan after each start or reload starts from an assumed 21 °C. Later plans carry the previous plan's predicted room temperature at the current time, while the Indoor Temperature sensor and the thermostat's current temperature stay unavailable. With one, every plan starts from the room as it actually is, and the house's heat-loss estimate is corrected against what the room really did. With the switch configured, a heating run is also cut short if the room runs past what the plan expected within an interval. An outdoor
temperature sensor matters less: without one, the weather forecast supplies
the outdoor temperature.

## Supported heat pumps and controls

Control goes through ordinary Home Assistant entities, in three kinds: the
on/off switch, the heat curve (reached one of three ways, a row each below) and
the compressor frequency. Each kind is optional, the three kinds are independent of each other, and with none of them configured "the plan is published on sensors for your own automations to act on". That gives pricing and planning without actuating anything, as long as *Pump duty control*, below, stays Off.

| Control path | You provide | The optimizer writes |
|---|---|---|
| **On/off switch** | a `switch` that turns the heat pump on and off | may turn it off during expensive hours |
| **Heat curve, over MQTT** | a weather-compensated controller that takes its curve offset over MQTT (for example a Danfoss ECL110 through an MQTT bridge) | an integer parallel shift (*displace*) onto the controller's own heat curve on the offset command topic, and a heat-pump on/off flag alongside it on the optional legacy JSON topic |
| **Heat curve, offset entity** | a controller whose volatile whole-curve offset is a `number` entity (for example a Luxtronik SHI heating offset) | the same displace as a temperature difference via `number.set_value`, bounded to ±3 K by default; 0 again when the optimizer is turned off or unloaded |
| **Heat curve, stored parameter** | a controller with no volatile offset, whose stored curve setting is a `number` entity (kind *persistent*) | its value before the first write plus the displace, within ±3 K and at most 12 writes a day by default; that value written back when the optimizer is turned off or unloaded |
| **Compressor frequency** | the compressor frequency exposed as a `number` entity (typically from Modbus or ESPHome) | the recommended frequency via `number.set_value` — but only once you switch the mode to Control |

Beside these, *Pump duty control* on the **Heat pump telemetry** page (Off by
default; Off, Observe or Control) writes the pump's own operating-mode entity
and space-heating set-point entity on every plan step once it is set to Control.

Which features each install gets is one table generated from the code: [What works on your install](./docs/setup.md#before-you-start-what-works-on-your-install). It covers hot-water tank, mixing valve, buffer, wood or other secondary heat, cooling circuit, indoor sensor, room list, zones and control path.

The boundaries of each path — what it can reach and what it cannot — are
collected in [Known limitations](#known-limitations) below, along with the
limitations that apply to the integration as a whole.

Each path is detailed below: [Switch and climate entity](#switches-climate-and-datetime-entities), [Inverter frequency: observe first, control if you say so](#inverter-frequency-observe-first-control-if-you-say-so), and [Heat-curve control](#heat-curve-control) (MQTT topics, offset entity, or stored curve parameter). The setup fields for every row live in [docs/configuration.md](./docs/configuration.md).

## Known limitations

What this integration will not do, in one place, so you can read it before
installing rather than discover it after. Which feature needs which part of
your install is in [What works on your
install](./docs/setup.md#before-you-start-what-works-on-your-install); the
list below is what no install gets, and the limits of each path:

- **Heating, not cooling.** The whole model assumes heating; an interval that
  drew power while the house got colder "is not a noisy heating sample, it is
  a sign-inverted one". There is no cooling mode and no cooling plan.
- **It plans on a cycle, not in real time.** The plan is re-solved once per
  optimization interval — 30 minutes by default — and holds until the next
  solve. A price spike or a weather change that lands between two solves
  waits for the next one; this is a planner, not a real-time controller.
- **The on/off path is exactly that.** A `switch` gives the optimizer two
  states, and it may turn the pump off during expensive hours. It is the broadest path — any on/off `switch` will do, and it needs nothing from the pump's electronics. Any control finer than on-and-off needs the heat curve, the compressor frequency or pump duty control.
- **Heat-curve control needs MQTT or a `number` entity on your controller.** Over MQTT, publishing goes through Home Assistant's own `mqtt.publish` service, "so the MQTT integration has to be set up". The two command topics ship empty, so an install without MQTT has nothing to clear on the options page. Without MQTT, the displace reaches a
  controller only through a `number` entity: a volatile offset, 0 neutral, or
  a curve setting the controller stores, which wears its memory and is capped
  at a few writes a day. An absolute curve point (an entity whose range
  excludes 0) is refused as an offset. Details in
  [Heat-curve control](#heat-curve-control) and
  [docs/heat-curve.md](./docs/heat-curve.md).
- **Frequency control needs a `number` entity and your explicit say-so.** The
  path exists only if the compressor frequency is exposed as a `number`
  entity (Modbus, ESPHome). The default Observe mode "learns and recommends
  but never writes"; writing starts only when you switch the mode to Control
  yourself, at most one `number.set_value` per five minutes and clamped to
  the entity's own limits.
- **Prices come from Tibber or a price entity — nothing else.** Either a
  Tibber token, or a Home Assistant price sensor (Nord Pool, ENTSO-E,
  similar) exposing `raw_today` / `raw_tomorrow`. There is no built-in way to
  feed prices from any other source.
- **One service device, statically.** The integration publishes exactly one
  service device per config entry, every entity sits on it, and its lifetime
  is the entry's: devices are never added or removed while it runs. Per-room
  or per-pump devices are not this integration's shape.
- **No discovery.** Nothing announces itself on your network and nothing is
  discovered for you. You add the integration yourself and pick every entity
  it reads.
- **The tariff model is Swedish/Nordic in shape.** The monthly capacity
  tariff models the *effekttariff* Swedish and increasingly Nordic DSOs bill
  — the mean of the three highest hourly consumption peaks, priced per kW
  (typically 30–90 SEK/kW). Other markets' tariff structures are not
  modelled.
- **The step-response experiment trusts the configured slab constants and checks uncertainty.** The arm check refuses a house with more than one configured zone group (`zone_groups` in `seed_from_plant()`), or a slab-to-room coupling of zero. A slow Nordic slab still arms. The fit runs a two-state slab model over the five-hour window using the configured slab mass and coupling as fixed inputs, never trying to separate them from the window. It refuses the fitted heat-loss coefficient when its 95 % confidence half-width on `log UA` exceeds ±10 % (`log(1.10)`). There is no ~0.02 °C residual-noise gate; the
  one-state fast-mode check applies only to the cadence-gap fallback.

Where the integration is heading, by what it will do, is in
[ROADMAP.md](./ROADMAP.md).

## Installation

> [!IMPORTANT]
> **Home Assistant 2025.6.0 and Python 3.13 are the minimum.** An installation
> on an older Home Assistant is not offered updates through the Marketplace or
> HACS. Why the floor sits exactly there is in
> [docs/architecture.md](./docs/architecture.md).

[![Open your Home Assistant instance and open this repository.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=tvofi&repository=heatpump_optimizer&category=integration)

### Home Assistant Marketplace (2026.11 and later)

The Marketplace replaces HACS in Home Assistant itself from 2026.11. Each
release carries `heatpump_optimizer.zip`, the integration folder alone, and
the Marketplace installs from that asset. The button above is the short way
to open this repository in your own Home Assistant: it does steps 1 and 2 for
you, in the Marketplace from 2026.11 and in HACS before it.

1. Add this repository to the Marketplace as a custom repository: `https://github.com/tvofi/heatpump_optimizer`, category **Integration**.
2. Install **Heat Pump Cost Optimizer**.
3. Restart Home Assistant.
4. Go to **Settings → Devices & services → Add integration → Heat Pump Cost
   Optimizer**.

### HACS (before 2026.11)

Before 2026.11 the same four steps run in HACS:

1. Add this repository to HACS as a custom repository: `https://github.com/tvofi/heatpump_optimizer`, category **Integration**.
2. Install **Heat Pump Cost Optimizer**.
3. Restart Home Assistant.
4. Go to **Settings → Devices & services → Add integration → Heat Pump Cost
   Optimizer**.

### Manual

1. Copy `custom_components/heatpump_optimizer` into your Home Assistant
   `custom_components` folder.
2. Restart Home Assistant.
3. Add the integration from the UI as above.

### Removal

The integration follows Home Assistant's standard removal: **Settings →
Devices & services → Heat Pump Cost Optimizer → ⋮ → Delete**, once per entry
if you set up more than one heat pump. Deleting the entry removes its device
and every one of its entities and ends the optimizer's control of the heat pump. Two
things are left behind on purpose (while actuators are restored on unload),
because deleting them is your call:

- **Actuators are restored on unload.** Unloading or deleting the entry runs every registered restorer: the heat pump's power switch, operating mode, space and hot-water set-points, circulation pumps, compressor frequency, mixing valve, and disinfection switch. It also restores the heat-curve entity (0 for an offset, or the stored baseline for a persistent parameter) and MQTT displace (0). Any
  entity that does not answer is tried again every five minutes until Home Assistant stops, and a value that
  cannot be restored when you delete the entry is logged as a warning to reset by hand.
- **The learned state.** Every entry keeps its learners and ledgers in 25 files under `.storage/` in your configuration directory. Home Assistant does not delete an integration's store files with the entry. Core stores are `heatpump_optimizer_<entry id>_thermal_learning`, `heatpump_optimizer_<entry id>_price_model`, `heatpump_optimizer_<entry id>_accuracy`, `heatpump_optimizer_<entry id>_ledger`, `heatpump_optimizer_<entry id>_energy`, `heatpump_optimizer_<entry id>_snapshots`, `heatpump_optimizer_<entry id>_dhw_profile`, `heatpump_optimizer_<entry id>_dhw_draws`, `heatpump_optimizer_<entry id>_dhw_legionella`, `heatpump_optimizer_<entry id>_manual_plan`, `heatpump_optimizer_<entry id>_away`, and `heatpump_optimizer_<entry id>_boost`. Actuation and notification stores are `heatpump_optimizer_<entry id>_pump_duty` (commands written and duty log), `heatpump_optimizer_<entry id>_duty_switch` (learned duty switching), `heatpump_optimizer_<entry id>_notifier` (sent notifications so restarts do not repeat them), `heatpump_optimizer_<entry id>_slab_state` (last slab estimate), and `heatpump_optimizer_<entry id>_tank_memory` (last real reading of the hot-water and buffer tanks). `heatpump_optimizer_<entry id>_off_restore` holds values to put back on devices overridden while Off, stale or cooling. It is deleted on entry removal, after unload restores what it can and logs warnings for the rest. `heatpump_optimizer_<entry id>_day_record` holds what the heat pump did in each quarter hour of the last 14 days: running time, energy, cost, price, temperatures, sun and the reason. It tells when someone was home, so it is deleted on entry removal too; resetting the learned values keeps it. For these two, removal also deletes set-aside copies of a damaged file: when Home Assistant cannot read a store file, it renames the file to the same name followed by `.corrupt.` and the time. Optional stores are `heatpump_optimizer_<entry id>_hybrid_source` (hybrid second heat source), `heatpump_optimizer_<entry id>_solve_pace` (written only once a plan took this computer too long), `heatpump_optimizer_<entry id>_room_history` (14 days of room temperatures), `heatpump_optimizer_<entry id>_room_source` (stored room heat source), `heatpump_optimizer_<entry id>_fault_log` (fault sensor), and `heatpump_optimizer_<entry id>_debug` (debug collector). An integration-wide `heatpump_optimizer_scenario_offer` store is also written when optional scenario offers are answered. Delete them by hand for a clean
  slate; a re-added entry gets a new id and never reads them.
- **The dashboard card.** The Lovelace resource the integration registered,
  `/heatpump_optimizer_static/heatpump-optimizer-card.js`, stays in
  **Settings → Dashboards → ⋮ → Resources**. Remove it there once no dashboard
  uses the card; a card left on a dashboard shows "Custom element doesn't
  exist" afterwards.

Then uninstall the code: in the Marketplace (HACS before 2026.11), open
**Heat Pump Cost Optimizer** and choose
**Remove** (for a manual install, delete `custom_components/heatpump_optimizer`),
and restart Home Assistant. Nothing needs doing on Tibber's side — the token was
only ever stored in the entry — though you can revoke it at
[developer.tibber.com](https://developer.tibber.com) if you like. Recorded
history of the entities stays until the recorder purges it, as for any removed
integration.

## Quick start — the first 30 minutes

Have your price source to hand — a Tibber token, or a price entity such as
Nord Pool — and the entity id of your weather integration. Everything else can
be added later from the options pages.

<picture>
<source media="(prefers-color-scheme: dark)" srcset="./docs/img/readme/mermaid-setup-flow-dark.png">
<img src="./docs/img/readme/mermaid-setup-flow.png" alt="The setup flow: basics, optional sensors, then a menu with Quick setup, Continue setup and Finish setup now, ending in a read-only review and confirm">
</picture>

<details>
<summary><b>The setup flow</b> — the opening screens, then a menu (diagram source)</summary>

```mermaid
flowchart TD
    A["1 · Basics<br/>name, price source (Tibber token or price entity),<br/>weather entity"] --> B["2 · Optional sensors<br/>temperatures, on/off switch, solar,<br/>tank probes, pump signals"]
    B --> M{"3 · Finish setup now? A menu:<br/>Quick setup (recommended) ·<br/>Continue setup · Finish setup now"}
    B -. "only if another entry turned the pre-fill<br/>offer on and a device qualifies" .-> P0["Heat pump entities<br/>read from a device<br/>(leave the pick empty to skip)"]
    P0 --> M
    M -- "Quick setup (recommended)" --> Q["Quick setup<br/>five house toggles and<br/>the building questionnaire"]
    Q --> P["Heat pump entities<br/>read from a device<br/>(leave the pick empty to skip)"]
    P -- "back to the menu,<br/>without Quick setup" --> M
    M -- "Finish setup now" --> R["Review and confirm<br/>(read-only summary)"]
    M -- "Continue setup" --> T["4 · Temperatures<br/>target, band, day and night comfort,<br/>day hours"]
    T --> C{"5 · How do you want to<br/>describe your building?"}
    C -- "Describe my building<br/>(recommended)" --> E["Questionnaire<br/>structure, era, foundation,<br/>heated area, emitters"]
    E --> F["Heat pump basics<br/>nominal COP,<br/>max power, min power"]
    C -- "Enter thermal values<br/>directly" --> G["Thermal model<br/>masses, loss coefficient,<br/>COP, power limits"]
    G --> H["Two-zone and solar<br/>per-floor masses, buffer tank,<br/>windows, orientation"]
    F --> I["6 · Hot water<br/>tank, setpoint, time frames,<br/>anti-legionella"]
    H --> I
    I --> K["7 · Weather sensitivity<br/>wind and rain"]
    K --> R
    R --> J(["Confirming creates the entry:<br/>the first plan is solved within<br/>one optimization interval"])
```

</details>

**1 · Basics.** A name, your price source and your weather entity; the next
page asks for that source's own field, a Tibber token (it is validated before
the flow continues) or a price entity such as Nord Pool. Those are the only required
answers in the whole flow.

**2 · Optional sensors.** Add indoor and outdoor temperature sensors, a heat pump on/off switch, and a solar irradiance sensor or Open-Meteo location. You can also add the floor-heating return temperature, a lower-floor thermometer, and hot-water or buffer tank probes. Every picker here is
optional — skip any you do not have. The flow offers to read the heat pump's
entities off its device here only when another entry has switched the pre-fill
offer on (off by default) and a device qualifies; Quick setup reads them in any
case, in step 3.

**3 · The finish menu: Quick setup, Continue setup or Finish setup now.**

After those screens the flow asks **Finish setup now?** — three choices when you add an entry, all of which end with a working install. **Quick setup (recommended)** asks one page of house questions, reads the heat pump's entities automatically, and returns to this menu. **Continue setup** walks the wizard screens below. **Finish setup now** goes straight to the review with shipped defaults you refine later in Options.

**4 · Temperatures.** Your target (21 °C), the band you allow around it, and the
comfort temperatures for day (21 °C) and night (19.5 °C) with the hours the day
runs (07:00–22:00). The width of the band is the single biggest lever you have:
a wide one gives the optimizer room to shift heating into cheap hours, a narrow
one keeps the house near the setpoint.

**5 · How to describe your building.** This is a choice, not a step.

- **Describe my building (recommended)** asks what your house is made of —
  structure, era, foundation, heated area, and what each floor is heated by —
  and derives the physics from building archetypes. Then it asks for three
  numbers off the heat pump's nameplate: nominal COP, maximum power, minimum
  power. That is the whole path.
- **Enter thermal values directly** is the expert branch, for someone holding a
  real energy declaration. It asks for thermal masses, the heat-loss coefficient, the slab parameters and the power limits. It then asks for the two-zone and solar values: per-floor masses and losses, inter-zone transfer, radiator power fraction, buffer tank volume, window area, orientation factor and SHGC.

Both paths land on the same model, and every value either one sets can be edited
afterwards — though not all on one page. Single-zone masses, losses and power limits live on **Heating system & building → Thermal model & zones (expert) → Thermal model (expert)**. The two-zone split — per-floor masses and losses, inter-zone transfer, radiator power fraction and orientation factor — lives on **Heating system & building → Thermal model & zones (expert) → Two-zone model**. Buffer tank volume lives on **Heating system and heat storage**, and window area and SHGC live on **Building type and emitters**.

**6 · Hot water.** First tick **The house has a hot water tank**: left unticked,
the default, no hot water is planned and the rest of the page is ignored. Then
tank volume, setpoint and minimum, daily consumption, and the
demand time frames — the periods when hot water must be available (`06:00-08:30,
17:00-22:00` by default). Outside them the tank is *meant* to cool down; that is
where most of the savings come from. The frames can name different days
(`weekdays 06:00-08:30, weekend 08:00-09:30`), and the options page later offers
one field per weekday on top. Leave the field empty to let the optimizer
learn the frames from observed usage, or turn the toggle off to require hot water
around the clock. Anti-legionella is on by default at 60 °C every 7 days; that
temperature applies only during a cycle, so the rest of the week the tank is
never charged above the limit you set.

**7 · Weather sensitivity.** How much wind and rain raise your heat loss.
The defaults (3 % per m/s of wind, 15 % while raining) are a reasonable
starting point for a detached house.

**Review and confirm.** Every route ends on the same read-only summary of what
will be created; confirming there creates the entry.

Every field and its range is documented in
[docs/configuration.md](./docs/configuration.md).

### Your first week

- **Immediately.** All 84 entities appear and the first plan is solved within one
  optimization interval (30 minutes by default). Add the dashboard card and you
  can see what it intends to do.
- **Day one.** If you want the commissioning step test, first switch on *Allow a one-off measurement experiment* under **Learning, diagnostics & reset → Self-learning and diagnostics**. It is off on a fresh install, and until it is on, **Run System Identification** refuses a press with an error telling you to turn it on. With the
  option enabled, press the button and the test arms itself and runs on the next
  mild, cheap night.
- **The first days.** The heat-loss scale, tank cooling rates and the COP curve
  start correcting themselves as soon as there is data to correct them with.
  Watch **Prediction Accuracy** and **Input Problem**.
- **The first weeks.** Hot-water draw quantiles need weeks of observation
  before they settle; the heavy-day demand sensor (disabled by default) becomes
  available once the first hot-water window has closed.

## Entities

The entities in the tables below are created on every install. Where a feature
is not configured, such an entity is either disabled by default or reports
itself unavailable — waiting for its configuration or its first evidence, and
saying which — so it does not appear and disappear under your dashboards. Eight
more exist only while their feature is configured, and changing that option
reloads the entry: Room Average Temperature, Room Temperature Spread and Room
Separability (a room thermometer list), Pump Duty Step (Pump duty control not
Off), Slab Temperature, Upper Floor (floor heating on both floors; the model's
estimate, disabled by default since no probe reads it), and the Second Heat Source Status sensor with the Second Heat Source and Second
Heat Source Manual Control switches (a hybrid second heat source).

Some entities are disabled only until what they need is set up, and are turned on
when you set it up in Options: Lower Floor Temperature, Floor Heating Return
Temperature, Slab Temperature (Estimated), Buffer Tank Temperature, DHW
Temperature, DHW Mixed Water, Heat-Curve Displace, Heat-Curve Effective Displace
and Valve Target Recommendation, and, when you add a hot water tank, the sensors
and switches named below as disabled without one. About half a minute later Home
Assistant reloads the integration once more for them. Every other entity that is
disabled by default stays off until you enable it. One you turned off yourself
stays off, and none is turned on where you switched off *Enable newly added
entities* for the integration.
Twenty of the entities below (nineteen sensors and the wood binary sensor) are disabled by default because the ordinary install
cannot light them. They cover optional probes and meters, the capacity tariff, PV, the
wood furnace, niche hardware, and the one compatibility duplicate (Upper Floor
Temperature). They can be enabled from the entity registry,
and an entity enabled later starts collecting from that moment.

The display names are translated (English, Swedish, German, Finnish, Norwegian Bokmål and Danish) and follow
your Home Assistant language; the tables below show the English names. Entity ids
and history are unaffected by the language.

### Sensors (62 total)

`CUR` is your Home Assistant instance currency. The code's own fallback is SEK,
used only where no currency is readable — a normal Home Assistant instance always
has one, defaulting to EUR.

The groups below are for reading. Home Assistant knows nothing about them:
every sensor in these tables is created on every install regardless of which
group it is in.

#### What the plan is doing right now

| Sensor | Unit | What it tells you | Notes |
|---|---|---|---|
| Optimization Mode | — | Current mode: auto, comfort, economy, boost or off | |
| Heat Pump Action | — | What the plan is doing now: `off` (neither circuit runs), `hot_water` (only the tank heats), `eco`, `normal`, `pre_heat` or `boost`, `comfort` while comfort mode holds, unknown before the first plan, `idle` when the plan is empty or has not started (or while both channels are blocked), and `system_identification` while the step-response experiment drives the pump | |
| Optimal Setpoint | °C | The current plan step's heating power, written as a temperature: the coldest acceptable temperature at no heat, the warmest acceptable at full power, linear between. It is not the room temperature the plan aims for; the comfort settings are | Read Recommended Power for the power itself |
| Recommended Power | kW | The electrical power the current plan step asks for | |
| Cost Electricity Price (now) | CUR/kWh | The price the plan is being made against right now | |
| Plan Narrative | — | The plan told in sentences, grouped by reason | Card headline |
| Plan Optimization Score | — | Envelope, machine and operation graded 0–100 | Card headline; unknown until the machine or operation score has evidence, and says why in attributes (`waiting_for`, and `reasons` for each part with no grade) |
| Predictive Optimization Insight | — | What the forecast is making the plan do | Diagnostic |
| Optimization Status | — | Solver result for the current plan | Diagnostic |

#### The whole plan, and when it was made

A plan is too old once no new one has come for three runs, and never sooner than
90 minutes. That also happens in Off, Comfort and Boost, where no plan is made.
Every sensor that tells you something of the plan is then unavailable, as it is
after a restart until the first plan: its money, its schedules, the narrative, the
forecast insight, the solar surplus and the wood advice. A sensor that also tells
you something else, such as the month's peak power, the power headroom or the second
heat source, drops what came from the plan. The two *Plan* sensors that back the card
read `no plan` instead and keep your settings in their attributes. Optimization
Status, Learning Model Status and the Optimizer Active switch still tell how the last
run went.

In Auto and Economy the heat pump is given back to its own control once the plan is
too old. Optimal Setpoint, Recommended Power and Heat Pump Action are then
unavailable, and the thermostat shows no heating action.

| Sensor | Unit | What it tells you | Notes |
|---|---|---|---|
| Optimization Schedule | — | The whole 24 h schedule, in attributes | Diagnostic; not recorded |
| Optimization Schedule Steps | — | How many steps that schedule has, as a number | Diagnostic; `0` for an empty schedule |
| Plan Space Heating (next 24 h) | — | Planned space-heating slots plus the full-horizon forecast | Backs the card; forecast not recorded |
| Plan DHW Heating (next 24 h) | — | Planned hot-water slots plus the full-horizon forecast | Backs the card; forecast not recorded |
| DHW Heating Schedule | — | The whole 24 h of planned hot-water heating periods | Not recorded |
| Next Optimization | — | When the next run is due | Diagnostic; timestamp |
| Last Optimization | — | When the last run finished | Diagnostic; timestamp; `plan_stale` says whether that plan is too old, and `plan_stale_limit_minutes` from what age |

#### What it costs, and what it saves

| Sensor | Unit | What it tells you | Notes |
|---|---|---|---|
| Plan Predicted Savings | CUR | Saving over 24 h against a simulated conventional thermostat following the same comfort schedule, with no wood: heat from wood counts in the saving, less an estimated firewood cost when price, wood type, packing, the valve-outlet and wood-tank-top sensors are set and **Detect a wood furnace or other heat source** is on | Only the hot-water half of the baseline is always-on |
| Plan Savings Percentage | % | The same saving as a percentage; unknown when the thermostat's cost is near zero | |
| Cost Predicted | CUR | Cost of the optimized 24 h plan | |
| Cost Baseline | CUR | Cost of the baseline over the same 24 h | |
| DHW Heating Cost (next 24 h) | CUR | Estimated cost of the planned hot water | On a combi store: the electricity of its hot-water charges, the heat they leave in the heating part included |
| Plan Monthly Savings | CUR | Estimated savings for the open month, with the settled and in-progress months in attributes; `saving_includes_wood` is `true` where wood is configured, because the saving then includes wood's heat and `saving_wood_cost` says whether an estimated firewood cost was subtracted (`estimated`, when price, wood type, packing, the valve-outlet and wood-tank-top sensors are set and **Detect a wood furnace or other heat source** is on) or left uncounted (`not_counted`) | Unavailable until at least one month row exists; while the open month states no saving the state is unknown and `waiting_for` names why |
| Cost Contract Comparison | CUR/kWh | How far below the month's flat-consumer average the shifting landed; the three settled totals — hourly spot, monthly-average spot, fixed price — ride in attributes | Diagnostic; disabled by default; needs a configured contract comparison |
| Lifetime Space Heating Cost | CUR | Accumulating cost | |
| DHW Cost (lifetime) | CUR | Accumulating cost | On a combi store: the electricity of its hot-water charges, the heat they leave in the heating part included |
| Lifetime Total Heating Cost | CUR | Accumulating cost | |

#### The temperatures the optimizer works in

| Sensor | Unit | What it tells you | Notes |
|---|---|---|---|
| Indoor Temperature (Optimizer) | °C | Indoor temperature as the optimizer sees it | |
| Indoor Temperature (Predicted) | °C | What the running plan predicts the room will be at the next interval — the figure Prediction Accuracy later scores | Diagnostic; recorded, so history holds the prediction beside the measurement; unavailable while no plan governs the room (comfort, boost or off mode) |
| Outdoor Temperature (Optimizer) | °C | Outdoor temperature as the optimizer sees it | Falls back to the forecast step the plan is solved on when no outdoor thermometer is configured; the `source` attribute says which |
| Upper Floor Temperature | °C | The radiator zone | Compatibility duplicate of Indoor Temperature — the stated two-zone convention makes the indoor thermometer the upper floor, so this ships disabled by default; enable it only to keep an existing card, and its `source` attribute names what it reads |
| Lower Floor Temperature | °C | The slab zone | Disabled by default unless the lower-floor probe is configured; unavailable without it |
| Floor Heating Return Temperature | °C | The return-water reading the slab estimate uses | Disabled by default unless the floor-return probe is configured; unavailable without it |
| Slab Temperature (Estimated) | °C | Modelled slab temperature: the lower floor's, or the upper's where only that floor has floor heating | Disabled by default unless the floor-return probe is configured; unavailable until it feeds the model |
| Buffer Tank Temperature | °C | Measured buffer tank temperature | Disabled by default unless the buffer-tank probe is configured; unavailable without it |
| DHW Temperature | °C | Tank temperature, with the demand-window state and the learned cooling rate in attributes | Disabled by default unless the tank thermometer is configured; unavailable without it |

#### Energy, power and efficiency

| Sensor | Unit | What it tells you | Notes |
|---|---|---|---|
| Learning Estimated COP | — | Modelled COP at the current outdoor temperature | Follows the Outdoor Temperature sensor below, forecast fallback included |
| Learning Model Status | — | Learning, Learned or Needs attention: whether the heat-loss learner has evidence, or the COP health watch has raised an alarm | Diagnostic; the attributes hold each learner's value, sample count and learned flag — heat loss in W/K, lower floor, solar aperture, tank cooling, COP — and, kept out of the recorder, the hourly internal gains, the capacity envelope and system identification, whose heat-loss figure is on the configured zone total and so reads below `heat_loss_w_per_k` once a two-zone house's learned lower-floor ratio rises above 1; the card's Health tab draws them |
| Learning Observed COP | — | Efficiency from measurement rather than the nameplate curve | Needs measured power |
| Measured Power | kW | Real electrical draw, with the commanded power alongside | Disabled by default; unavailable until a power or energy entity is configured |
| Lifetime Space Heating Energy | kWh | Accumulating, for the Energy dashboard | |
| DHW Energy (lifetime) | kWh | Accumulating, for the Energy dashboard | On a combi store: the electricity of its hot-water charges, the heat they leave in the heating part included |
| Lifetime Total Energy | kWh | Accumulating, for the Energy dashboard | |
| Cost Monthly Peak Power | kW | The peak the capacity tariff is billed on, and the headroom left | Disabled by default; unavailable unless the capacity tariff is enabled |
| Cost Power Headroom | kW | What the house can draw right now without new cost — a number an EV charger's dynamic limit can follow | Disabled by default; unavailable until a main fuse or capacity tariff bounds the house |
| Compressor Starts | — | Realised starts counted from the meter, immersion events excluded; with **Pump duty control** at Control, how often a duty switch stopped the compressor rides in `duty_switch_*` attributes | Diagnostic; disabled by default; needs measured power |
| Compressor Frequency Advisor | Hz | The frequency the plan's power asks for, from the learned kW-per-Hz map | Diagnostic; disabled by default; needs a compressor frequency number or sensor |

#### The sun, and what the house is storing

| Sensor | Unit | What it tells you | Notes |
|---|---|---|---|
| Solar Irradiance | W/m² | The irradiance the plan uses, with the forecast horizon in attributes | |
| Solar Heat Gain | kW | Passive solar gain through the windows right now | |
| Solar Surplus Forecast | kWh | Forecast PV surplus the heat pump could absorb | Disabled by default; unavailable unless PV is enabled and a plan is in force |
| Thermal Battery Charge | % | State of charge of house and tanks against the comfort band | Unavailable when no store is sensed at all; `components[].measured` and `modelled_components` say which stores are estimated |
| Thermal Battery Energy | kWh | Stored energy available above the comfort floor | Unavailable when no store is sensed at all; `modelled_components` says which are estimated |

#### Hot water, beyond the tank temperature

| Sensor | Unit | What it tells you | Notes |
|---|---|---|---|
| DHW Setpoint Advisor | °C | The cheapest hot-water setpoint that still covers your heavy days | Diagnostic; unavailable until there is a recommendation |
| DHW Mixed Water | L | Litres of 40 °C water the tank holds now, with shower minutes alongside | Disabled by default unless the tank thermometer is configured; unavailable without it |
| DHW Heavy Day Demand | kWh | The learned 90th-percentile draw per demand window | Diagnostic; disabled by default; available after one draw occurrence; needs weeks of data to settle |

#### How well it is doing, and what it has learned

| Sensor | Unit | What it tells you | Notes |
|---|---|---|---|
| Prediction Accuracy | °C | Mean indoor-temperature error, with the signed bias and the last diagnosis in attributes | Diagnostic; unavailable until an interval has been scored |
| Learning Comfort Weight | — | The comfort weight in force, learned or configured | Diagnostic |
| Heat-Curve Displace | °C | The parallel shift commanded to the controller's heat curve, over MQTT or to the heat-curve entity | Diagnostic; disabled by default until the heat curve is set up in Options; unavailable without a command topic or entity |
| Heat-Curve Effective Displace | °C | The shift the controller has actually reached, after its own lag | Diagnostic; disabled by default until the heat curve is set up in Options; unavailable without a topic or entity |
| Valve Target Recommendation | °C | What to set a manual mixing valve to, and why | Diagnostic; disabled by default and unavailable until a throttling mixing-valve mode is configured (manual, smart read or smart write) — a valve-less install gets neither a hidden sensor nor one stuck at unknown |
| Sensor-Gap Advisor | CUR | Estimated extra cost per month, in your currency, from the highest-value empty sensor slot | Diagnostic; outdoor, house meter, DHW probe |
| Wood-Burn Night Advisor | — | 48 h light/skip advice when the wood furnace is on | Diagnostic; disabled by default; advisory only — never lights the stove |
| Model Restart Advisor | — | A refitted house heat-loss scale, and the last known-good snapshot, while predictions are drifting | Diagnostic; the Advisor tab offers both; nothing is applied until you accept one; the refit's own uncertainty is about ±7-10 % |

Disabled by default: Buffer Tank Temperature, Compressor Frequency
Advisor, Compressor Starts, Cost Contract Comparison, Cost Monthly Peak Power,
Cost Power Headroom, DHW Heavy Day Demand, DHW Mixed Water, DHW Temperature,
Floor Heating Return Temperature, Heat-Curve Displace, Heat-Curve Effective
Displace, Lower Floor Temperature, Measured Power, Slab Temperature (Estimated), Solar
Surplus Forecast, Upper Floor Temperature, Valve Target Recommendation,
Wood-Burn Night Advisor and Wood Cheaper Than Heat Pump.

That list is every entity the ordinary install cannot light — the
machinery advisories, the optional probes and meters, the capacity tariff, PV
and the wood furnace.
It also carries the one compatibility duplicate: Upper Floor
Temperature republishes Indoor Temperature, so it ships off even though the
ordinary install can produce its number.
That list assumes hot water itself is configured. Without a hot water tank
(Finish setup now, or Quick setup with no tank) six more are disabled by
default too, there being no hot-water plan, cost or schedule to report: DHW
Cost (lifetime), DHW Energy (lifetime), DHW Heating Cost (next 24 h), DHW
Heating Schedule, DHW Setpoint Advisor and Plan DHW Heating (next 24 h).

### Binary Sensors (6 total)

| Binary sensor | On when | Notes |
|---|---|---|
| Input Problem | An optimizer input is stale or missing. Its `waiting_for` attribute names each unavailable entity of the integration and what it waits for | Diagnostic; `problem_inputs` names the failing entities and `problem_messages` carries one readable line per failure (e.g. `sensor.tank: stale (last report 600 min)`); the structured evidence and which learners are frozen are in attributes |
| Open Window Detected | The house is losing heat as if a window were open | Diagnostic; learning from room air pauses while it is on |
| External Heat Source | Something other than the heat pump is heating the tanks | Evidence in attributes |
| Away Mode | The away setback is active | Return time and recovery state in attributes |
| Mold Floor Breach | The measured room sits below the mold-safe floor the plan promises | Diagnostic; on when the measured room is below the mold floor by the configured margin (default 0.5 °C), typically because space heating is blocked. `floor_c`, `shortfall_c` and `space_blocked` in attributes |
| Wood Cheaper Than Heat Pump | Burning wood costs less per kWh than running the heat pump | Disabled by default. Unavailable until the furnace is on, a wood-tank probe is set, and external-heat detection or the DHW wood coil is on. Type and packing must be set, billed price per m³ must exceed 0 (no silent default), and furnace efficiency must be 10–95 %. A usable wood tank alone is not enough. Attributes include `sek_per_kwh` (wood's price per kWh), `cheaper_hour_count`, and `cheaper_windows` (today's runs of planned heat-pump steps dearer than wood, with local `start` and `end`). `lighting_start` and `lighting_end` show when to light the furnace: from the lead time on **Heating system and heat storage** before the first window (never before the current step) to that window's start. On a day with no cheaper window, `cheaper_windows` is empty and both lighting times are empty |

### Buttons (7 total)

| Button | What it does |
|---|---|
| Optimize Now | Force an optimization run. Unavailable while one is in flight |
| Learning Run System Identification | Arm the commissioning step test for the next mild, cheap night. Refuses a press with an error until *Allow a one-off measurement experiment* is enabled on Learning, diagnostics & reset → Self-learning and diagnostics, which is off by default |
| Learning Measure Power Response | Arm the power-response sweep for the next mild, cheap night: after an hour's settle the heat pump is held at up to five levels across its power range, half an hour each, and the metered draw at each held set-point is recorded. Hot water pauses meanwhile unless the tank falls below the pump's own start temperature. Needs Pump duty control set to Control, a flow or return set-point and a power meter, and the same option as the step test. It changes no setting; the result is in Download diagnostics |
| Learning Reset Comfort Weight | Config. Undo the revealed-preference tuning |
| Learning Reset Heat Loss | Config. Return the learned house heat loss scale and lower floor loss ratio to 1.0, so the plan uses the heat loss values in the settings; learning starts again from there. The other learners are left alone |
| Learning Finalize Debug Collection | Diagnostic. End the week of debug data now, so Download diagnostics carries it final. Unavailable unless *Collect a week of debug data* is on and the collection has not already stopped |
| Prediction Accuracy Diagnose Last Interval | Explain the last interval's temperature error input by input, on the Prediction Accuracy sensor |

### Switches, climate and datetime entities

| Entity | Platform | What it does |
|---|---|---|
| Optimizer Active | switch | Turns the optimizer on and off |
| Away | switch | Turns the away setback on and off |
| Away Expected Return | datetime | When you expect to be back; the recovery heat is bought before it |
| DHW Boost | switch | Maximum hot water heat, two hours from the switch or the length chosen on the card |
| Boost Space Heating | switch | Maximum space heat, two hours from the switch or the length chosen on the card |
| Block DHW | switch | Holds hot water heating at zero for two hours |
| Block Space Heating | switch | Holds space heating at zero for two hours |
| External Heat Block Override | switch | Lets the plan heat while external heat is detected |
| Heat Pump Optimizer | climate | A virtual thermostat for your comfort target |

### Conditional hybrid entities

Created only when **A priced second heat source heats the house** is turned on (changing it reloads the entry):

| Entity | Platform | What it tells you / does |
|---|---|---|
| Second Heat Source Status | sensor | Diagnostic `enum` reporting the hybrid source state: `active`, `standby`, `no_cost`, `disabled`, `manual`, `cooling`, `off`, `availability_unknown`, `stale`, or `refused`. Attributes carry any `refusal`, `freeze_reason` and `space_learning_frozen` fields plus unrecorded cost diagnostics (`pump_heat_cost`, `cheaper_steps`, `step_cheaper`). |
| Second Heat Source | switch | Marks the second heat source available to the plan; turning it off sets the source definitively unavailable (`disabled`). |
| Second Heat Source Manual Control | switch | Suspends automated planning for the second heat source (`manual`) while keeping it in place. |

**Optimizer Active** turns the optimizer on and off. Turning it on only acts from
*off* — it never clobbers a comfort or economy mode you selected deliberately.

**Away** turns the away setback on and off, and **Away Expected Return** is the
datetime entity holding when you expect to be back — the optimizer buys the
recovery heat in the cheapest hours before it. Both are also driven by the
`set_away` service.

**DHW Boost** and **Boost Space Heating** each apply maximum heat on that
channel: the planner's DHW ceiling, or nameplate space heat with the comfort
ceiling and full curve displace. Turned on from the switch, a boost lasts two hours. The dashboard card's boost row starts a 2-, 4-, 6- or 8-hour boost, adds an hour, or stops it via `set_boost` (15 minutes to 8 hours, never past 8 hours from start). While on, each
switch publishes `started_at`, `finishes_at` and `duration`. They expire on
their own and do not switch the optimizer into the global boost mode. A space
boost pauses the house learners for a settling tail after it ends: 12 hours
after a two-hour boost, less after a shorter one, and up to about 20 hours
after one of eight hours. Without hot water
configured, DHW Boost and Block DHW are unavailable and disabled by default,
and apply no heat.

**Block DHW** and **Block Space Heating** are the opposite, for two hours: the blocked duty is held at zero and the pump arbiter drops it. The
later press wins when a block and a boost share a channel. A safety floor holds the block off while it acts, and the switch says why. That covers a due anti-legionella cycle or disinfection hold, the tank at its minimum inside a demand window, or the room at the economy floor. It also covers the house below plan in cold weather, a measurement experiment, or a stale plan. The block then resumes for
what is left of its period. Frost hold, fault hold and the supply minimum
run/pause keep acting over a block. A block of one duty does not switch the heat pump's supply off. Blocking every duty the install has (both switches, or the card's block panel) does switch supply off. That is the only way it stops cooling, so cooling stops only through a configured supply switch. The `set_boost` service with `block: true` and `channel: all`
blocks heating, cooling and hot water together for 15 to 480 minutes (`extend`
adds to it, `active: false` clears it); the switches stay two-hour switches per
channel.

**External Heat Block Override** keeps the plan from holding back while
external heat (a wood fire) is detected: the fire stays detected and shown, but
hot water and space heating are planned as if there were none. It stays on
until you turn it off, survives a restart, and does nothing while external heat
detection is off. See [How it works](./docs/how-it-works.md#wood-furnaces-and-other-external-heat).

The **climate entity** is a virtual thermostat with HVAC modes (off, heat, auto)
and presets (auto, comfort, economy, boost). Its target temperature is *your*
comfort target, not the per-step setpoint the optimizer is currently commanding,
and setting it records a comfort-weight observation. Zone temperatures, hot-water
status and the predictive factors ride in its attributes.

### Inverter frequency: observe first, control if you say so

If your heat pump's compressor frequency is exposed as a `number` entity (Modbus,
ESPHome), configure it and the optimizer learns a **kW-per-Hz map** from the
meter. The **Compressor Frequency Advisor** sensor then shows what frequency the
current plan's power would ask for. That is the whole observe stage: no actuation
of any kind, just evidence for your go/no-go.

For an example of a heat pump read over Modbus through ESPHome, see the experimental,
AI-assisted [esphome-heating-monitor](https://github.com/tvofi/esphome-heating-monitor)
(a Rotenso Windmi; not an official or supported part of this project).

Switching the frequency mode to **control** is a deliberate, separate step. The optimizer then writes the recommendation via `number.set_value` — at most one write per five minutes, clamped to the entity's own limits. A watchdog watches the result: if reported frequency diverges from commanded for three active ticks, it stands the controller back down to observe, sets the entity back to the value it read before the first write and raises a repair issue. Idle
periods, defrost pauses and a pump fault that holds the optimizer are not divergence. The stand-down survives restarts,
and you re-arm it by switching the mode back explicitly. When the plan asks for
more than the map has evidence for, control runs at the entity's own maximum and
says so in an `evidence_exhausted` attribute.

**One hardware caveat that matters:** many `number` entities are setpoint
registers that simply echo the last written value. Read from an echo, the
watchdog can never see divergence and the map learns the setpoint instead of the
machine. If your integration exposes the *actual* compressor frequency as a
separate sensor, configure that as well — the watchdog and the map then read
reality, and the number entity is used only for writing.

If there is no writable register and the frequency is only a sensor (as in some Modbus packages), configure the sensor alone. Observe works from it, over the lowest and highest compressor frequency set on the same options page.
Control needs the number entity, and the page refuses it without one.

The learned map never feeds the optimizer's plans in either mode. Plans stay
power-denominated; control only translates the planned kilowatts into the hertz
that deliver them.

## Services

17 services are registered under the `heatpump_optimizer` domain. Field-level
detail for each — including all 31 fields of `set_thermal_parameters` — is in
[docs/configuration.md](./docs/configuration.md). Worked automation examples — an
EV charger following the Cost Power Headroom sensor, mode switching on price — are in
[docs/automations.md](./docs/automations.md).

| Service | What it does | Returns |
|---|---|---|
| `run_optimization` | Fetch prices and weather and re-solve the 24 h plan now | — |
| `set_away` | Turn the Plan-page away override on or off, and optionally set or clear the expected return | — |
| `set_mode` | Set the operating mode: auto, comfort, economy, boost or off | — |
| `set_boost` | Start a hot-water or space-heating boost of a chosen length (15 minutes to 8 hours), add time to the running one, or stop it; optionally for one heat pump | — |
| `set_thermal_parameters` | Tune the thermal model directly at runtime | — |
| `simulate_plan` | Price a hypothetical comfort choice against the current forecast without disturbing operation. Rate-limited, so rapid repeats return the previous answer | Always |
| `apply_schedule` | Write an edited heating and hot-water schedule into your configuration and reload the entry | Optional |
| `apply_manual_plan` | Pin exact run slots for up to 20 hours; the optimizer plans around them, and safety still releases any it cannot honour | Optional |
| `clear_manual_plan` | Drop the manual plan and return to fully automatic planning | Optional |
| `restore_learned_snapshot` | Roll every learner back to the last weekly snapshot taken with healthy inputs (`source: snapshot`, the default), or apply the Model Restart Advisor's refitted heat-loss scale (`source: refit`) | Optional |
| `reset_heat_loss_learners` | Return the learned house heat loss scale, the lower floor loss ratio, or both to 1.0 and re-plan; the other learners are left alone | Optional |
| `factory_reset` | Return one entry's settings, learned values or both to a fresh installation, keeping the sensors and the house's wiring; `restore_learned_snapshot` undoes it | Optional |
| `diagnose_interval` | Attribute the last interval's temperature error input by input | Optional |
| `debug_collect` | Start, stop or read the week of debug data that Download diagnostics carries | Optional |
| `assign_entity` | Assign or clear one optional sensor slot | Optional |
| `apply_topology` | Store the hydronic layout and the box positions from the setup editor | Optional |
| `get_messages` | Return the messages sent since a given time that still apply and did not need you at once; the *Notifications* blueprint asks for them when quiet hours end | Always |

**Nine of them need an administrator**: `set_thermal_parameters`,
`apply_schedule`, `apply_topology`, `assign_entity`, `factory_reset`,
`debug_collect`, `reset_heat_loss_learners`, `restore_learned_snapshot`
(the eight that change the configuration or what the integration has learned),
and `get_messages` (what was told on past days).
A logged-in user who is not an administrator gets an *Unauthorized* error, and
the card hides the buttons that would call them; automations and scripts,
which run with no user, can call them. The other eight — running the
optimizer, mode, away, boost, the manual plan, the simulation and the interval
diagnosis — are open to every user, like the entities they mirror.

`assign_entity` and `apply_topology` are what the card's Setup page calls when
you click a sensor or move a box. They write the same configuration the options
pages do; you should not need to call them by hand.

`apply_manual_plan` deserves one note. A channel you leave out stays fully
automatic, but an explicit empty list means "do not run this at all until the
override expires" — so `dhw_slots: []` switches hot water off for the whole
pinned window. The pins constrain *timing only*: tank minimums, the legionella
clock and the house comfort floor still override them, and any slot that had to
be released is reported in the `manual_override` attribute of the plan sensors,
as `released_space` and `released_dhw`. A slot pinned on that could not run,
because the pump's mode, a quiet window, a power limit, the other channel or a
full tank left it no power, is reported there as `not_run_space` and
`not_run_dhw`.
In `comfort` and `boost` modes the pins still hold the pump off unless a safety
floor releases the step; `off` leaves the optimizer disabled and reports no
active override.
In those two modes a pin is read at each optimization cycle, so a slot that starts
or ends between two cycles takes effect at the next one.

### Blueprints

The worked examples and events in [docs/automations.md](./docs/automations.md) are also
shipped as importable Home Assistant blueprints. Import them
from Settings → Automations & Scenes → Blueprints → Import Blueprint:

- [Charge an EV from grid headroom](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/charge_ev_from_grid_headroom.yaml) — starts a charger switch while the Cost Power Headroom sensor sits above your start threshold and stops it below your stop threshold.
- [Economy mode through the evening price peak](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/economy_mode_on_price_peak.yaml) — switches the optimizer's mode when the current electricity price crosses your expensive threshold, and back when it falls.
- [Notify when a manual plan takes over](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notify_on_manual_plan.yaml) — raises a persistent notification while an `apply_manual_plan` override pins the heating slots.
- [Notifications](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notifications.yaml) — sends the optimizer's messages to your phone: a cold house, a heat pump fault, silent sensors, missing prices, the monthly receipt and the other notices. Which urgency is sent and the hours when the rest waits are chosen under **System overview & setup → Messages to your phone** (`22:00-07:00` by default). Requires the release that adds those settings; on earlier releases it has no hold hours.
- [Notify when wood beats the heat pump today](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notify_wood_cheaper_window.yaml) — a morning phone notification naming today's cheaper-than-pump windows and when to light the furnace, with an optional follow-up after a replan; silent on a day with none.

Each blueprint takes the sensor and thresholds as inputs, so nothing is
hard-coded to the entity ids the examples assume.

## How it works

<picture>
<source media="(prefers-color-scheme: dark)" srcset="./docs/img/readme/how-it-works-dark.png">
<img src="./docs/img/readme/how-it-works.png" alt="One optimization interval: prices, weather and sensors feed the coordinator; the optimizer solves 24 hours ahead; the heat pump is switched and the plan published">
</picture>

What the coordinator does in one interval, in order, is drawn step by step in
[The planning cycle](./docs/how-it-works.md#the-planning-cycle).

The prices come from Tibber or your price sensor, and the horizon is longer than the published one.
For the unpublished tail the integration uses a diurnal shape learned from your own history, kept separate for weekdays and weekends. It never displaces a published price with an estimate, and the card shades the estimated stretch so you can see what rests on a guess.

The weather comes from the Home Assistant weather entity you pick at setup — the
one field the config flow will not proceed without. Its hourly forecast supplies
temperature, wind and precipitation: wind raises convective loss and rain raises
the envelope's U-value. Irradiance is the exception because most weather integrations never publish it. Three sources are tried in priority order: a configured local irradiance sensor, then Open-Meteo if you opt into it, and finally the weather entity's own forecast (the default).
Whichever wins is turned into solar gain through your window area, orientation
factor and SHGC — so a sunny afternoon reduces the pre-heating bought for it.

The thermal model carries the house, the slab, the buffer tank and the hot-water
tank, with two zones when you have them. Where you have a real floor-return
sensor the slab estimate leans on it rather than on the model alone, and where
you have a lower-floor thermometer the zone is measured instead of inferred.

The optimizer solves one problem for both circuits. The objective is cost plus a
comfort penalty, subject to the comfort floor, tank minimums and maximums, the
legionella clock, and the fuse and capacity-tariff caps. With hot water enabled the tank is planned first, space heating is solved around it, and then the tank is re-planned against the resulting contention. Both paths share one set of cost terms, so enabling hot water cannot silently change the space-heating objective.

What comes out is then checked before it is applied. Manual pins are honoured
where they are safe and released where they are not. The peak guard needs two
agreeing samples to engage and two to clear, so a single spike does not throttle
the house. Afterwards the prediction is compared against what actually happened,
and the learners are nudged.

The self-learning is bounded on purpose. In a closed-loop test where the house loses 35 % more heat than configured, the learned correction converges toward the true loss over three simulated days without oscillating or overshooting. It strictly cuts the comfort breach it exists to fix. The test asserts less breach with learning than without, not a specific figure, because exact degree-hours vary across solver and BLAS builds. A model
that is already correct is left alone (within ±12 %).

Full theory, with every mechanism and its defaults:
[docs/how-it-works.md](./docs/how-it-works.md).

## Changing settings after setup

Open the integration and choose **Configure**. Instead of one long form you get a menu of 31 pages: 26 settings pages, three read-only pages (system overview, setup check, and all settings as text), one search page (**Find a setting**), and one action page (**Reset to factory defaults**). The three-level menu has seven first-level entries — six groups and **Find a setting** — and each settings page saves independently. **Find a setting** opens the page a setting
lives on from a word of its name, so you need not know which page holds it.

Each page and what it covers is listed under
[Changing settings later](./docs/configuration.md#changing-settings-later).

Every sensor you picked during setup can be re-pointed here, and clearing a field
genuinely clears it. On the **Thermal model (expert)** page, an empty number keeps its current value and is never saved, while an emptied COP map is removed. The explicit **Two-zone model** switch is the only way to genuinely return to single-zone, because values saved during setup cannot be un-saved.

The single most useful setting is **How strictly to hold the temperature**
(`comfort_weight`, default 5) on the **Savings vs comfort** page. It is weighed
against the range you allow, so it interacts directly with your minimum
temperature. If the house feels cooler than you want, raise this value or raise
your minimum temperature; both work, and both trade savings for warmth.

Every field, default and range:
[docs/configuration.md](./docs/configuration.md).

## Dashboard card

`custom:heatpump-optimizer-card` charts electricity price, planned hot water and
space heating slots, outdoor temperature, solar irradiance and the predicted tank
and house temperatures on one shared time axis. Each series has a legend chip
in the enlarged view that toggles it, and the plan's breakdown by reason and the
reasons behind the current hour fold open under the headline. Hovering a slot
shows why it was planned, and the stretch of the
horizon whose prices are estimated rather than published is shaded. Click the
card to enlarge it: the plan becomes two editable lanes you can drag, stretch,
add to and remove from, with a running total and an **Apply this plan** button
that pins your arrangement. Below that, a panel lets you move the heating day,
the hot-water windows and silent or off windows, price the change with **Simulate these slots**, and commit
it with **Save as my schedule**. A Setup tab draws your configured system with live sensor readings in place, where clicking a sensor assigns or clears it. Its Process switch (**BETA**) draws the plant as a process mimic with live flows and every tank scaled to its volume. A Savings tab settles the months so far in one table. An Advisor tab ranks unconfigured temperature sensors by how much they would tighten the model, and clicking a row opens the picker that assigns that sensor.

The integration serves the card file and, with dashboards in the default
storage mode, registers it as a dashboard resource automatically; in YAML mode
add `/heatpump_optimizer_static/heatpump-optimizer-card.js` as a `module`
resource yourself. Add it with:

```yaml
type: custom:heatpump-optimizer-card
# Optional: set to false to hide the schedule editor AND the editable plan
# lanes in the enlarged view, leaving a read-only chart.
what_if: true
```

Every option, the keyboard and pointer interactions, and the editing limits are
documented in [docs/dashboard-card.md](./docs/dashboard-card.md).
The process view can also be placed on a dashboard as
[its own card](./docs/dashboard-card.md#the-process-view-as-its-own-card).

## Troubleshooting

**Temperature swings between zones.** Raise `inter_zone_heat_transfer` for open
layouts, lower it for a well-separated upstairs.

**Solar over-heating in summer.** Reduce `window_area` or
`solar_heat_gain_coefficient`, and consider seasonal shading.

**Floor heating responds slowly.** That is the slab, and it is expected. The
optimizer plans around it by pre-heating during cheap periods.

**Hot water is cold, or heats too often.** Check the demand time frames first —
hot water is only guaranteed inside them, and outside them the tank is meant to
cool down.

- Cold when you need it? Widen the frame, or start it earlier.
- Cold at the very start of a frame? Raise `dhw_min_temperature`.
- Still heating during expensive hours? The tank probably cannot store enough to
  bridge the peak. Raise `dhw_setpoint` so more cheap energy fits, or shorten the
  frame.
- Warmer than you need? Lower `dhw_daily_consumption`.

The **DHW Temperature** sensor exposes `dhw_in_demand_window`,
`dhw_next_window_in_hours` and `dhw_required_temperature`, so you can see exactly
what the optimizer is being asked to deliver right now. It also exposes
`dhw_cooling_rate`, `dhw_cooling_rate_learned`, `dhw_cooling_samples` and
`dhw_hold_hours`. If the learned rate looks far too high, the tank sensor is
probably seeing draws the model reads as standby loss; set the rate explicitly
with `set_thermal_parameters` to reset the estimate.

**Hot water can run short: the floor is piped straight to the tank.**

One tank makes the hot water and also feeds a floor circuit with no mixing valve between, so water hot enough for the tap goes into the floor as well. The plan can seldom
give both hot water and rooms under their maximum there, and it holds the rooms
back. Install a mixing valve in the floor circuit, then choose a layout where the
valve also feeds the floor.

**Predictive optimization is not doing anything.** Check that your weather entity
provides hourly forecasts, and read the **Predictive Optimization Insight**
sensor. Solar anticipation needs irradiance, and wind and rain anticipation need
`wind_speed` and `precipitation` in the forecast.

**Something looks wrong in the numbers.** Check **Input Problem** first — a stale
sensor freezes the learners and is the usual cause, and its `problem_messages`
attribute says which entity and why (e.g. `sensor.tank: stale (last report 600
min)`). Then press **Prediction Accuracy Diagnose Last Interval** and read the attribution on
**Prediction Accuracy**.

### Repair notices

Some problems are raised as notices under **Settings → System → Repairs**.
Each clears itself once the cause is gone. The *Notifications* blueprint
([Blueprints](#blueprints)) sends them to your phone.

- **The house is too cold: N °C** — a thermometer has read more than 2 °C below your minimum for over 4 hours and the room is not getting warmer. Check that the heat pump is on and shows no fault, that the house has power, and that no window is open. It is raised as an error, and a message about it is repeated after an hour and then every 12 hours while it lasts, from the third on outside quiet hours; ignore the notice to end that. After an absence or a holiday date with a lower temperature the house gets time to warm up first: as long as it is getting warmer, at most five days.
- **You get no message if the house gets cold** — the alarm above cannot work in this house. Either no thermometer tells it how warm the heated rooms are (a list of rooms is enough, but not in a house with two floors, and a thermometer in a zone without an emitter does not count), or the Off windows leave too few hours in a row to tell a stopped heat pump from an Off window. Ignore the notice if you want no alarm.
- **No indoor temperature is being read** — none of the indoor thermometers has given a usable reading for over an hour, so the alarm above has nothing to go by. Check the sensor's battery and radio link, and that the entity still exists.
- **Heat pump efficiency has dropped** — the pump delivers noticeably less heat per kWh than it did under the same conditions, with the monthly cost once the month holds a day of data. Check the filter, the refrigerant and defrost.
- **Learned model is drifting** — predictions have been off for several days. Check that the sensors read sensibly; the `restore_learned_snapshot` service rolls the learners back to the last healthy weekly snapshot.
- **Learned model was restored from a snapshot** — the drift above happened while every input looked healthy, so the learners were rolled back automatically. Nothing is required.
- **Frequency control stood down** — the compressor frequency kept diverging from the commanded value, so frequency control fell back to observe and set the entity back to the value it had before control. Check the entity, then switch the frequency mode to observe, save, and back to control.
- **An entity was not set back** — the optimizer stopped using an entity but could not set it back for seven days, because it did not answer. Set the named value by hand if you still have the device.
- **Optimization keeps failing; the plan is going stale** — several solves in a row failed. Once the plan is a few intervals old the pump is handed back to its own heating curve. Look for a lost price or weather connection, or a solver error in the log.
- **No heating plan N minutes after the start** — the first plan is not ready two update intervals after a start, so the pump follows its own heating curve. On a slow device the first calculation can take this long. The notice goes when the first plan is out; if it stays, look in the log for an optimization error.
- **New electricity prices are not arriving** — a price fetch failed, and the optimizer keeps planning on the last published prices while they still cover the current time. Once they run out it becomes unavailable until prices arrive again. Check the price source, its token or the price entity.
- **Tibber does not accept the saved token** — no new plan is made and the cold alarm stands still until you sign in again. Follow Home Assistant's request under **Settings → Devices & services**.
- **Floor return temperature sensor is not reporting** — the slab temperature is carried forward from the plan's prediction until the sensor reads again. Check the entity, or clear the slot.
- **Heat pump operating mode entity is not reporting** — the plan stops being held to the last mode it read. Check the entity, or clear the slot.
- **The pump's disinfection switch may still be on** — a disinfection switch the optimizer turned on cannot be read any more. Check the pump and turn the switch off by hand.
- **The pump's disinfection switch could not be set** — Home Assistant refused the write. It is retried on every update; check the entity, or set the switch mode back to observe.
- **Heat pump refuses the disinfection switch** — the optimizer turned the switch on for an anti-legionella cycle and the pump switched it back off or refused it, twice in that cycle. Many pumps accept their disinfection program only while their operating mode makes hot water; check the mode during the cycle. The next cycle tries again.
- **Hot water disinfection is overdue: the heat pump's mode blocks it** — the pump reports a mode that makes no hot water, so the cycle cannot be scheduled. Change the pump's mode.
- **No hot water disinfection confirmed for N days** — no cycle has been confirmed at temperature within the interval. The cycle is tried again by itself; the notices below say what ended the last try. A dismissed notice comes back after another whole interval.
- **No hot water disinfection confirmed yet** — the optimizer has not seen the tank at the disinfection temperature since it began counting. Nothing before that is on record. It clears with the first confirmed cycle.
- **Hot water is not reaching the disinfection temperature** — the cycle ran and the tank stayed under the temperature it was asked for. The notice names both. An immersion heater can take the last degrees, or lower the disinfection temperature to one the system can hold.
- **The heat pump stopped before the disinfection temperature** — hot water was still asked for, but the tank stopped warming. Check the pump's own highest hot water temperature; its own disinfection program, an immersion heater or a disinfection temperature it can reach are the alternatives.
- **The disinfection cycle ended early** — the plan moved on, or a cut-off, a fault or the pump's mode stopped the cycle. It is tried again; nothing needs changing for this alone.
- **The disinfection cycle ran out of time** — the tank was still warming after 12 hours. Draw less hot water during the cycle, or add an immersion heater for the last degrees.
- **The pump's own disinfection program switched off** — the pump's disinfection switch went back to off by itself during the cycle. Check the pump's settings for that program; the optimizer does not turn it on again against the pump.
- **The heat pump's maximum outlet temperature is below the disinfection temperature** — the configured maximum outlet temperature is too low for the cycle to reach its disinfection temperature. Raise the setting if the pump can go higher, use the pump's own disinfection program or an immersion heater for the last degrees, or lower the disinfection temperature. The next try is a whole interval later.
- **The buffer tank maximum temperature is below the disinfection temperature** — the configured maximum buffer tank temperature for the combi store is too low for the cycle to reach its disinfection temperature. Raise the setting if the store can safely hold higher temperatures, or lower the disinfection temperature. The next try is a whole interval later.
- **The disinfection temperature is between the hot water set-point's steps** — the set-point entity only takes coarse steps, and the cycle never writes above the disinfection temperature you chose, so it writes the step below, too low to count. Raised before the cycle runs, in place of the notice above: no hardware is needed. Set the disinfection temperature to one of the two on-step values the notice names.
- **The disinfection cycle cannot be verified** — no tank temperature sensor confirms the cycle. Assign the *Hot water tank temperature sensor* to a real probe.
- **Disinfection goes above your hot water charge limit** — the disinfection temperature is above the charge limit. That is allowed; the notice says so, so the one hot day per interval is no surprise.
- **Tell us how your combi store behaves** — raised once after an upgrade, for a combi tank set up before this question existed. Combi stores are planned as two parts, hot water on top and heating water below, and yours is planned so until you say whether its top is clearly warmer than its bottom. The answer reloads the integration and clears the notice; *Combi store* under Heating system and heat storage changes it later.
- **The price feed and Home Assistant name different currencies** — costs are published in the feed's currency. Set Home Assistant's currency to match, or choose a price sensor in it.
- **An emitter kind is not known** — the settings name a kind of emitter this version does not have, and it counts as radiators. Pick the right kind on *Building type and emitters* and save, or update the integration.
- **The house does not lose heat as the building answers say** — the learned heat loss disagrees with the area, era, foundation and structure entered under *Building type and emitters*; check those answers on *Set-up check*.
- **A sensor does not react to hot water as its place should** — a tank or pump temperature sensor did not move as expected during hot-water runs; check the sensor assignment on *Set-up check*.
- **A floor loop is warmer than floor heating gets** — the loop return stays well above the room; if the loop feeds radiators, switch its emitter kind under *Building type and emitters*.
- **Two temperature sensors look swapped** — while the pump heats, the supply and return (or paired) sensors read in the opposite order; check their assignments on *Set-up check*.
- **Hot water stops below the planned temperature** — the pump ends hot-water runs before the tank reaches the planned set-point; check the pump's own outlet limit on *Set-up check*.
- **The heat pump draws more than its entered highest power** — measured electrical power exceeded the configured maximum; verify the power entity and *Heat pump maximum power* on *Set-up check*.
- **One sensor is chosen for two different waters** — the same sensor entity is assigned to two distinct water or air places; assign separate sensors on *Set-up check*.
- **The loop return sensor follows the heat pump's own return** — the loop return tracks the heat pump return despite a buffer tank between them; verify the sensor placement on *Set-up check*.
- **The hot water sensor reads far under your minimum** — the tank probe stays well below your hot-water minimum during demand hours; check the tank sensor assignment on *Set-up check*.
- **A price entity reports a unit the optimizer cannot read** — the number is used as published. Choose a sensor that prices per kWh, MWh or Wh in a currency or its hundredth.
- **A configured grid fee looks 100× too large** — almost always öre or cents entered where whole currency was meant. Correct it on **Transfer fees and contract**.
- **A configured grid fee is negative** — almost always a sign slip. Correct it on **Transfer fees and contract**.
- **The transfer fee has no sensor to read** — the fee is set to come from a sensor and none is chosen, so the plan leaves it out. Choose the sensor or another kind of fee on **Transfer fees and contract**.
- **The mixing valve has no entity to command** — the valve is set to be commanded by the optimizer and the entity it writes to is not chosen, so it is never set. Choose it, or *Set by hand*, on **Heating system and heat storage**.
- **The VAT multiplier cuts the electricity price** — the multiplier is under 0.5, so the plan reckons with less than half the price. 25 % VAT is entered as 1.25. Correct it on **Sensors and entities**.
- **The downstairs temperature is modelled, not measured** — two-zone planning without a lower-floor thermometer. Assign the *Lower floor temperature sensor* to remove it.
- **Your comfort temperatures contradict each other** — the stored band cannot all be met at once, for example a target above the warmest acceptable temperature. Fix the band on **Comfort and temperatures**.
- **The pump return and the floor loop return are the same sensor** — one sensor is set as both, on a plant with a buffer tank or a mixing valve between the heat pump and the floor. Clear the floor loop return, or pick a sensor in the floor loop itself; a pump that feeds the floor loops directly is right to use one sensor.
- **The buffer tank's sensor is also chosen for the heating loop** — one sensor stands for two waters. It is used for the tank only, and the floor's temperature is worked out instead. Choose the loop's own sensor, or empty that field.
- **The floor return sensor reads far warmer than any floor loop** — the floor return field reads more than 12 K above the room, almost always the heat pump's own return or a buffer-tank sensor. The reading is ignored and the slab is estimated as with no sensor; pick a sensor in the floor loop itself, after any buffer tank or mixing valve, or leave the field empty. A loop that heats radiators has no such limit when **Lower floor heating** is set to radiators and the thermal values are derived from the building type, except with radiators on both floors of a two-zone house: leave the field empty there.
- **Valve target above comfort** — the mixing-valve target is read as the room temperature the circuit holds, not a water temperature, and it is above the top of your comfort band. Nothing is changed (it can be deliberate, for example slab charging); if it is a flow temperature, set the room temperature or 0 on **Mixing valve**.
- **The heat pump's hot water set-point is below the configured temperature** — the pump's own set-point stops it reaching the disinfection or minimum temperature. The notice's fix writes that temperature to the pump's entity, on the entity's step and within its maximum, and says which value it writes.
- **The heat pump's hot water set-point cannot reach the configured temperature** — the set-point entity's own maximum is below the disinfection or minimum temperature, so no write can reach it. Raise the maximum on the pump or its integration, or lower the configured temperature.
- **The space-heating set-point entity is not reporting** — the set-point entity is missing or unreadable. Check it, or clear the slot.
- **The heat pump reports a fault; the plan is suspended** — the pump's fault alarm has been on for 10 minutes. The optimizer stops changing its mode and set-points and does not switch it off until the alarm clears, when the notice clears itself. Read the code on the pump's own display or app.
- **The heat pump's mode reads cooling while the plan asks for heat** — the pump is in Cooling or Cooling + DHW while the plan or a boost asks for heat. A power cut, a reconnect or a fault reset can leave it there. The optimizer leaves a cooling pump alone, its power switch included, and never changes the mode back. Set a heating mode on the pump; the notice clears when the mode leaves cooling. On an install with no cooling circuit, turn on **No cooling circuit** on the Heat pump telemetry page, and the optimizer writes a heating mode back itself.
- **The heat pump stays in cooling after the optimizer wrote a heating mode** — **No cooling circuit** is on and the optimizer wrote a heating mode, but the pump's mode still reads cooling. It writes again on an optimization cycle and by retries, at most once every 5 minutes. Check that the pump takes mode changes from Home Assistant, or set a heating mode on the pump; the notice clears when the mode leaves cooling.
- **The heat pump does not hold a setting the optimizer wrote** — the pump reads back something else after two writes. To change the pump by hand, turn **Optimizer Active** off first.
- **Stored learning could not be read** — stored data from another version could not be read, so that part of what was learned starts again from defaults. The integration keeps running.
- **Silent windows are not enforced** — the capacity-limited slot is not a switch the integration can hold. Assign the pump's own night-mode switch, or remove the silent windows.
- **The heat pump cannot hold the hot water minimum** — You named a *Hot water start hysteresis* entity. The hot water minimum sits above the pump's charge start temperature (its hot water target less that hysteresis). The plan places no charge the pump would not start, so it shows the tank falling under the minimum before each charge. Lower the minimum to the start temperature or less, raise the hot water set-point, or reduce the hysteresis on the pump.
- **The plan lets the house fall below the comfort floor** — within the planned hours the house goes more than 0.5 °C under the floor while a limit holds. That limit can be the main-fuse guard, silent hours, measured capacity, an Off window or the pump's mode. The notice names the limit when only one applies, and clears when the plan recovers or you choose a mode that does not plan (Comfort, Boost or Off).
- **The plan lets the hot water fall below its minimum** — the same, for the temperature the tank has to hold.
- **Optional scenario source detected: ha-nuclear-whatif** — raised at start-up while `ha-nuclear-whatif` is installed, no entry has optional Scenario savings enabled and the offer has not yet been answered; until you answer it, it is raised again at each start. Its repair flow lets you connect a hypothetical price sensor directly or decline the offer permanently.

## Heat-curve control

<a id="ecl110-heat-curve-control"></a>

The integration can shift a weather-compensated controller's own heat curve:
up in cheap hours, down in expensive ones, as an integer parallel shift
(*displace*). It reaches the controller one of three ways:

- **Over MQTT**, to a controller that takes its offset there — for example a
  Danfoss ECL110 through the strutsfarm/ecl110 bridge — with a heat-pump
  on/off decision beside the displace;
- **to an offset entity**, a volatile whole-curve offset Home Assistant
  exposes as a `number` (for example a Luxtronik SHI heating offset), written
  back to 0 when the optimizer is turned off or unloaded;
- **to a stored curve parameter**, a `number` the controller keeps in memory,
  displaced from its own value at most a few times a day and written back on
  off.

The settings live only on the **Heat curve control** options page, not in
initial setup, and both heat-curve sensors are disabled by default. The MQTT
topics ship empty; nothing is published or subscribed until you set a topic,
so an install whose controller takes nothing over MQTT never touches the
topics at all. The three ways, their options, payloads and the PI/PID lag
handling are documented in [docs/heat-curve.md](./docs/heat-curve.md).

## Data and privacy

What leaves your Home Assistant, and what stays:

- **Tibber, if it is your price source.** Your Tibber token is sent to
  Tibber's API (`api.tibber.com`) to fetch prices, when setup checks it and
  on each price refresh. With a price entity as the source, nothing
  is sent to Tibber.
- **Open-Meteo, if you select it.** The solar irradiance location — your Home
  Assistant home location unless you change it — is sent to Open-Meteo
  (`api.open-meteo.com` and `satellite-api.open-meteo.com`) as a coordinate.
  Nothing is sent while the source is the weather entity.
- **Nothing else by default.** The integration makes no other outbound request
  of its own, and has no telemetry, analytics or usage reporting. Heat-curve
  commands go to your own MQTT broker through Home Assistant, and notifications
  are Home Assistant events that your own automations deliver.
- **Stored locally.** The token and your settings live in the config entry;
  learned state and ledgers live in the files under `.storage/` listed in
  [Removal](#removal). One of them, the day record, shows when the heat pump ran
  and when hot water was made over the last 14 days. It is part of a Home
  Assistant backup, and is left out of the diagnostics file and the debug bundle.
- **Diagnostics are yours to share or not.** *Download diagnostics* writes a
  file on your own machine. Redacted fields include the Tibber token, entry name, coordinates, away indicator, expected-return entity, holiday-profile calendar (any domain), and any `person.*`, `device_tracker.*` or `calendar.*` entity ids. Other entity ids, MQTT topics, building and tariff settings and sensor readings are kept. Read the file before attaching it to a public issue.

Those services have their own terms and privacy policies, which this project
does not control.

## Project status

Finished plans, the August 2026 audit, the backlog and the closed wave
rosters are in [dev/archive/README.md](./dev/archive/README.md).

## Written with AI, and what that costs

Most of this codebase was written by large language models under human
direction and review. That is worth stating plainly rather than leaving to be
inferred from the commit log.

**The characteristic failure mode is not bad code — it is confident wrong claims about code.**

A model will report a measurement it did not take, quote a number without the rule that produced it, or write a check whose name states something it does not verify. Those defects pass review by reading well. Nearly
every one caught here was caught by re-measuring rather than by re-reading.

So the test suite and the contribution policy are built around that failure
mode rather than around ordinary human error. A fix must arrive with a test that fails before it and passes after, plus a mutation proof showing named checks break when reverted. It also needs a null control stating what would falsify the claim, with any quoted figure re-derived at the merge base. A
structural ratchet refuses growth in every metric it measures. Solver fixtures
are *claimed* with their direction rather than re-recorded, because
floating-point results do not reproduce across machines.
[tests/README.md](./tests/README.md) documents the gate; `CLAUDE.md` and
`.cursor/rules/` document the policy.

**This makes a hand-written pull request harder than it would otherwise be.**

None of it is arbitrary — every rule exists because something got through without it — but a small manual fix can still owe a mutation proof, a claim file entry and a closure recording. If you are contributing by hand and the
gate refuses you, the refusal message names the rule and usually the remedy.

**Using an LLM to prepare a contribution is a reasonable shortcut**, and the repository is arranged to make that work. Point it at `CLAUDE.md` and the relevant contract in `dev/governance/roles/`, which describe the required evidence the gate checks for. That is a convenience, not a
requirement, and it does not lower the bar — the evidence is verified
mechanically either way.

**Developing here** starts at [dev/README.md](./dev/README.md): the order the work
runs in, what a branch owes before it is pushed, the CI shape and the
orchestration machinery, drawn.

**The limits are real.** Review here is adversarial by design and much of it is also performed by models. This is not a claim that the code is correct — it is a claim that assertions about it are recomputable, and that a wrong one is more likely to be caught than believed. Read the [Disclaimer](#disclaimer)
before installing; it applies with full force.

## Documentation

| Document | What is in it |
|---|---|
| [docs/index.html](https://tvofi.github.io/heatpump_optimizer/) | The product page: what the project does, quoted from this README and the docs, with the card and the setup in pictures |
| [docs/how-it-works.md](./docs/how-it-works.md) | The full theory: planning, the thermal model, weather, wood and external heat, grid and tariffs, and every learner with its bounds |
| [docs/configuration.md](./docs/configuration.md) | Every setup field and options page, every service field, and the hydronic layout catalog |
| [docs/setup.md](./docs/setup.md) | The setup flow screen by screen, with pictures: quick setup, the device pre-fill, and the full wizard |
| [docs/dashboard-card.md](./docs/dashboard-card.md) | The card: options, interactions, editing limits |
| [docs/automations.md](./docs/automations.md) | Complete automation examples built around the integration's entities, services and events (with placeholder charger and notify targets) |
| [docs/architecture.md](./docs/architecture.md) | Module map and how a plan is made, for anyone reading or changing the code |
| [docs/heat-curve.md](./docs/heat-curve.md) | Heat-curve control, three ways: MQTT topics (for example a Danfoss ECL110), an offset entity, a stored curve parameter |
| [DISCLAIMER.md](./DISCLAIMER.md) | The full disclaimer |

## Disclaimer

This is experimental software and a personal hobby project. It is not a
commercial offering, it is provided as is, and it comes with no support
obligation. This software controls real heating equipment and makes claims
about money. It comes with no warranty of any kind, and any use of it is
entirely at your own risk. The authors and contributors accept no
responsibility or liability for anything arising from it, including damage to
equipment or the building, loss of heating or hot water, illness or injury,
and energy costs. **It is not a safety device**: keep your heat pump's own thermostats, limits
and safety controls active, and treat the anti-legionella cycle as a convenience
rather than as compliance with your local rules for hot water hygiene. Every cost
and saving it reports is the output of a model, not an accounting record.
Where this documentation says "guaranteed", "safe" or "supported", it describes
what the plan is solved to achieve or what the integration can interoperate
with, never a warranty or a commitment to provide support. If the integration
or Home Assistant stops, the heat pump stays wherever it was last told to be,
except that a normal stop turns a power switch the optimizer turned off back on.

This project is not affiliated with, endorsed by, or supported by Home
Assistant, HACS, Tibber, or any heat pump or controller manufacturer; their
names are used only to describe what the integration interoperates with. The
"Buy me a coffee" link is a way to say thanks: a donation is a voluntary gift
and does not purchase support or any other service.

Read [DISCLAIMER.md](./DISCLAIMER.md) in full before installing.

## License

MIT. See [LICENSE](./LICENSE).

This project is a fork of
[strutsfarm/heatpump_optimizer](https://github.com/strutsfarm/heatpump_optimizer),
which is also MIT licensed; the upstream copyright is retained alongside this
project's own. See the [Acknowledgement](#acknowledgement) above and
[NOTICE](./NOTICE).
