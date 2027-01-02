# Architecture

For anyone reading or changing the code. If you want to know what the
integration does rather than how it is built, start with
[how-it-works.md](how-it-works.md). To propose a change from a fork, read
[CONTRIBUTING.md](CONTRIBUTING.md) first: it says which paths a fork pull
request may touch and how it is reviewed.

The shape is a thin Home Assistant layer wrapped around a much larger core that
knows nothing about Home Assistant: fewer than half of the modules import the
`homeassistant` package at module level. The rest take numbers in and give
numbers back. The glue reads
entity states, writes actuators and persists learned state. Keeping those two
apart is what lets the model and the optimizer be driven directly by the test
suite, with no Home Assistant running.

## How the pieces fit

```mermaid
flowchart TB
    subgraph outside["Outside the integration"]
        tibber["Tibber or a price entity<br/>published hourly prices"]
        weather["HA weather entity<br/>temperature, wind, rain,<br/>forecast irradiance"]
        meteo["Open-Meteo<br/>15-minute irradiance<br/>+ satellite observation"]
        pump["Heat pump<br/>mode, set-points, power switch"]
        card["Dashboard card<br/>www/"]
    end

    subgraph ha["Home Assistant boundary — side effects live here"]
        states["Entity states<br/>temperatures, power, tank probes,<br/>presence, humidity"]

        subgraph glue["Integration glue — imports homeassistant"]
            entities["Entity layer<br/>84 entities<br/>62 sensors, 6 binary sensors,<br/>7 buttons, 7 switches,<br/>1 climate, 1 datetime"]
            ui["config_flow · services · frontend<br/>repairs · diagnostics · notifier"]
            reader["inputs.py — InputReader<br/>freshness and unit guards"]
            coord["coordinator.py<br/>HeatPumpOptimizerCoordinator<br/>the orchestration seam"]
            arbiter["pump_arbiter.py<br/>pump mode and set-points<br/>on opt-in"]
            store["store.py — QuarantiningStore<br/>the one persistence boundary"]
        end
    end

    subgraph core["Pure core — no homeassistant import"]
        model["thermal_model.py<br/>ThermalModel<br/>house, slab, buffer, DHW tank, COP"]
        opt["optimizer.py · dhw_planner.py<br/>HeatPumpOptimizer.optimize · DhwPlanner<br/>LP for hot water, L-BFGS-B for space"]
        prices["price_model · tariff · grid_fee · ledger<br/>spot price, learned tail,<br/>transfer fee, capacity peak"]
        worker["process_worker.py<br/>one-shot solve interpreter"]
    end

    subgraph learn["Learners — called by the coordinator"]
        learners["accuracy · comfort_learning · curve_learning<br/>defrost · dhw_draws · dhw_learning<br/>drift · snapshots · sysid · thermal_learning"]
    end

    states --> reader
    reader --> coord
    entities -- "entity actions" --> coord
    ui -- "services call in" --> coord

    tibber --> coord
    weather --> coord
    meteo --> coord

    card -- "services: apply_manual_plan,<br/>simulate_plan, assign_entity" --> ui
    entities --> card

    coord --> prices
    coord --> model
    prices --> opt
    model --> opt
    coord -- "SolveInputs" --> worker
    worker --> opt
    opt --> coord

    coord -->|"prediction vs realised"| learners
    learners -->|"learned corrections"| coord
    learners -. "learner state" .-> store
    coord -->|"save"| store
    store -->|"restore"| coord

    coord --> arbiter
    arbiter --> pump
    coord --> pump
    coord --> entities
```

Read the diagram as four regions.

- **Outside the integration** are the things the integration talks to: the
  price source, the weather entity, Open-Meteo, the heat pump's own controls
  and the dashboard card. Each is reached through a Home Assistant entity or
  service, never imported.
- **The Home Assistant boundary** is where side effects live.
  `inputs.InputReader` reads and normalises the sensor inputs it is asked
  for. It is not the only reader of entity state (four examples, not the full
  list). `coordinator.py` reads the price, weather and PV production entities
  itself, and `pump_arbiter` reads each slot before writing plus the pump's
  power switch. `away.py` reads the holiday calendar, and `services.py` refuses
  to assign a stateless entity. `coordinator.HeatPumpOptimizerCoordinator` is
  the orchestration seam that calls the core and then writes. `pump_arbiter`
  writes the pump's mode and set-points and owns the power switch. Every
  command to a device leaves through `write_door`.
  `store.QuarantiningStore` is the persistence boundary, `open_meteo.py` owns
  the network client, and `issues.py` and `repairs.py` own the repair registry.
- **The pure core** — the model, the optimizer, the price and tariff
  arithmetic and the one-shot solve worker — takes plain numbers and returns
  plain numbers. No module there imports `homeassistant`.
- **The learners** consume the coordinator's evidence and return corrections.
  Most are pure; four still import `homeassistant` at module level —
  `accuracy` and `defrost` for the clock, `dhw_learning` and `thermal_learning`
  for the clock and the `HomeAssistant` type. The glue calls them and they never call the
  coordinator; `dhw_learning`, `thermal_learning` and `snapshots` reach persistence through
  `store.py`.

## The module map

```text
custom_components/heatpump_optimizer/
├── __init__.py           # Setup and unload, the 17 services, entry migrations
├── const.py              # Every config key, default and tuning constant
├── entry_config.py       # The entry's configuration, parsed once: one default
│                         #   and one coercion per key
├── store.py              # The store-load boundary: a Store whose loads refuse
│                         #   non-finite numeric leaves
├── store_schema.py       # What each store may hold: the declared domain of
│                         #   every stored field
├── config_flow.py        # Setup flow plus 30 option pages in a three-level menu
├── setting_ranges.py     # Every setting as data: page, default, field, range and unit, what
│                         #   shows it, and which mode reads an assigned entity
├── setting_rules.py      # Which settings contradict each other or switch one another off: one
│                         #   judge for the forms, the wizard, the card's actions and every start
├── settings_index.py     # Every option field across the pages: find a setting, and all
│                         #   settings as redacted text
├── schema_lib.py         # The schema library the form and service modules share, typed as
│                         #   the one Home Assistant runs
├── coordinator.py        # The update loop: read, fetch, solve, actuate, learn, publish
├── payload.py            # The typed contract of the payload the coordinator publishes
├── notifier.py           # The documented events and the owner's messages, told once each, and the cold alarm's state
├── messages.py           # The one table of what the owner is told: urgency, group, button
├── cold_watch.py         # The cold alarm's rule: a measured room that stays too cold, pure
├── thermal_model.py      # Two-zone house + slab + buffer + DHW tank physics
├── cop_law.py            # The COP law's shared pieces: a user performance map
│                         #   (parse, fingerprint, interpolation) and the Carnot lift ratio
├── optimizer.py          # The MPC solve: DHW by LP, space by L-BFGS-B, reason codes
├── comfort_floor.py      # The comfort floor a solve holds, and the steps the
│                         #   room lift holds on it
├── plan_step.py          # The plan step: its width, and which step an instant
│                         #   falls in, for the solve and the pump arbiter
├── duty_legs.py          # The legs a step is served in, the switches between
│                         #   them, and what a stop at one costs the plan
├── runs.py               # What a compressor start is in a plan, which runs of
│                         #   a relaxed plan ship, and the shortest run and pause
├── solve_pipeline.py     # One solve from horizon to action, and the buffer that alone writes what it leaves
├── solve_lead.py         # The steps that are over when a slow solve's plan lands, and what each leg is held to there
├── solve_record.py       # What bounds a solve, read once, and its limits for the plan and every what-if
├── fuse_advisor.py       # The monthly fuse what-if: its verdict and when it is due again
├── published_plan.py     # The solved half of the payload: the plan's horizon, slots and totals
├── plan_rows.py          # The horizon's steps as the row lists the plan sensors publish
├── plan_slots.py         # A channel's step schedule as the heating slots a plan publishes
├── slot_drivers.py       # What the plan would lose without the run going on: the
│                         #   current step's "why now" for the card
├── dhw_planner.py        # The hot-water planner one solve builds: floors, LP, repairs
├── dhw_start.py          # The pump's hot-water start condition: which planned charges it starts
├── dhw_charges.py        # The plan committed as charges that run at the pump's floor or above
├── batchmath.py          # The batched row reduction every batch twin owes its scalar
├── lockstep.py           # A multi-start's descents side by side, their gradient batches
│                         # evaluated as one; same results as one after the other
├── fd_gradient.py        # The solver's finite-difference gradient, one batch per point
├── process_worker.py     # One-shot interpreter for GIL-bound solves
├── work.py               # What one solve may spend, in counted work: the meter, the budget after a killed solve, the houses that never get one
├── worker_pipe.py        # The parent's end of that worker's pipe: a job and a reply, each under a deadline, and its reaping
├── open_meteo.py         # Irradiance forecast and satellite observation client
├── inputs.py             # Guarded state reads with a staleness watchdog
├── room_history.py       # Room history: the half-hour ring, its store document and the per-room identifiability report
├── room_record.py        # One room-history ring per coordinator, its store, saved every 6 h, at unload and when Home Assistant stops
├── day_record.py         # What the pump did, one row per quarter hour for 14 days, its store; kept at a learners reset, deleted on removal, in no diagnostics or bundle
├── fault_log.py          # The pump's fault record: each fault's code, start and end, its store, the diagnostics view
├── rooms.py              # The room thermometer list: its reading record, mean and spread
│                         #   and the lift a cold room gives the planned comfort floor
├── issues.py             # The repair-notice writer: raise, clear, keep over a reload, hand over at an update
├── log_latch.py          # The transition latch for persisting conditions logged at WARNING
├── write_door.py         # The one service call every command to a device leaves through
├── write_record.py       # What became of a command: landed, held or owed; and whether it still stands
├── entry_tasks.py        # One entry's background work: what an unload refuses, cancels and awaits
├── comfort_band.py       # The band's cross-field rules, shared by the config
│                         #   flow, the apply_schedule service and the thermostat
│
│   # Prices, tariffs and money
├── heat_price.py         # Each plan step's price per kWh of heat: price over the planned COP
├── price_model.py        # Learned diurnal price shape for the unpublished tail
├── price_tiles.py        # The what-if price tiles: a degree held, over 30 days
├── driving_grade.py      # The Driving grade's daily fold and the drivers that move it
├── tariff.py             # Monthly capacity (effekt) tariff and peak tracking
├── grid_fee.py           # Time-of-use DSO transfer fees layered on the spot price
├── ledger.py             # Month-keyed ledger of settled energy and money
├── scenario_savings.py   # Pure counterfactual scenario pricing, D1 backfill and D2 coverage merge
├── currency.py           # The one place the display currency is decided
├── wear.py               # Compressor start counting and the wear price it implies
├── running_signal.py     # Whether the compressor runs: one listener per pump
│                         #   in every mode, its debounced edges to the start
│                         #   counter and the duty-switch learner
├── cycle_draw.py         # The meter's mean draw over a cycle: one owner, three readers
├── whatif.py             # The what-if's scratch copies, user slot and steady figure's two branches
├── wood_fuel.py          # Firewood price and the cheaper-than-pump rule
│
│   # Weather, sun and hot water
├── pv.py                 # PV production model and marginal-cost pricing
├── pv_forecast.py        # User-supplied PV production forecast sensors: attribute parsing, grid mapping and fallback
├── defrost.py            # Learned COP and capacity derate in the frosting band
├── dhw_schedule.py       # Demand-window parsing, merging and evaluation
├── dhw_draws.py          # Learned per-window draw quantiles, including heavy days
├── dhw_learning.py       # The hot-water learner: hourly draw profile, day types,
│                         #   standby rate, and the stores that persist them
├── dhw_approach.py       # Learned minutes from a hot-water entry to supply
│                         #   above the tank; raises the hot-water leg minimum
│
│   # Plumbing and layout
├── mixing_valve.py       # The valve that lets a buffer tank actually store heat
├── valve_store.py        # The store behind the valve: circuit draw, charge, a priced source's lift
├── emitters.py           # What the emitters behind a valve take: the nameplate's figure, the house's own, the houses that stay
├── emitter_learning.py   # Per-zone emitter conductance learner: bounded ridge over store and daily balances
├── topology.py           # One description of the configured system, shared by
│                         #   every picture of it
├── setup_slots.py        # Every optional entity role a setup picture may show:
│                         #   place, label, domains; the assign service's list
├── process_plant.py      # The plant as parts, ports and pipes: the process
│                         #   view's vocabulary, published by describe_setup
├── pump_schedule.py      # Hot-water circulation and space pump windows
│
│   # Learning, evidence and self-checks
├── accuracy.py           # Predicted versus realised, recorded per interval
├── learning_freeze.py    # The one freeze predicate: which interval a learner
│                         #   may ingest, by the kind of sample it folds
├── thermal_learning.py   # The learners of the elapsed interval -- house, buffer, COP, sun, gains,
│                         #   capacity, heat curve, frequency and flow -- and the document they are kept in
├── fabric_learning.py    # The fabric learners' folds as functions of interval
│                         #   values: buffer cooling, hourly gains, the house
│                         #   heat-loss step and its re-anchor
├── zone_learning.py      # Each zone group's own loss ratio: who called for heat, what holds a
│                         #   ratio back, and the slabs carried between cycles
├── draw_range.py         # The metered running draw, and the range it clamps a plan to
├── approach.py           # The draw by age after a space run's entry and end (Bankaifan)
├── diagnosis.py          # One-input-at-a-time attribution of the last interval's error
├── drift.py              # The CUSUM primitive shared by every drift detector
├── snapshots.py          # Weekly learner snapshots and the rollback alarm
├── learner_progress.py   # Each thermal learner's phase, progress and wait; a day count only to a counting gate
├── comfort_learning.py   # Revealed-preference comfort-weight tuning
├── curve_learning.py     # Standing cool-only bias on the heat-curve displace
├── sysid.py              # Active step-response identification
├── presets.py            # Building archetypes to thermal parameters
├── external_heat.py      # Wood-furnace detection with hysteresis and decay
├── zone_answers.py       # A zone as a household describes it, and the groups those answers give
├── zone_flow.py          # The zone editor's two pages, in the setup and options flows
├── zone_groups.py        # What a heated zone is: the stored group list, its checks, the
│                         #   one-zone and two-floor house in the same shape
├── zone_learning.py      # Each zone's own share of the house's heat loss, learned from its thermometer
├── zone_physics.py       # The zone groups' step: any number of zones solved together, at any step
│                         #   length; and the older step of two floors
├── zone_solver.py        # The solver's arithmetic per zone: each group's own comfort, the breach cost, the
│                         #   stored heat and the reference thermostat, over one table of zones
├── room_source.py        # Room-side heat sources outside the hydronic loop (#4244)
├── setup_check.py        # Whether what is entered fits what was measured: one verdict per rule, pure
├── setup_history.py      # The one reader of recorded states, the setup check's evidence and its repairs
├── setup_page.py         # The setup check's options page, in the user's words
├── setpoint_check.py     # Disinfection set-point consistency: configured vs live
├── slab_keep.py          # The slab estimate kept across an unload and a setup, its store, saved hourly and at unload
├── slab_seed.py          # Whether a floor-return reading, or a kept estimate, may seed the slab estimate
├── tank_memory.py        # The tank levels a solve starts from, and each tank's last reading, its store
│
│   # The pump's own account of itself
├── pump_mode.py          # Operating-mode vocabulary: can it heat, can it make
│                         #   hot water right now
├── pump_signals.py       # Mode, defrost, online and fault slots read together
│                         #   and resolved to the decisions the rest of the
│                         #   integration asks
├── pump_arbiter.py       # Opt-in: writes the pump's mode and set-points per
│                         #   plan step, and stands down on a manual change
├── pump_slots.py         # The arbiter's slots: entity, reading, difference, writing service
├── arbiter_record.py     # The arbiter's held record per coordinator and
│                         #   its store: what it wrote, reloaded on restart
├── flow_anchor.py        # The space flow floor's inlet: the sensors it reads,
│                         #   and the space loop's own water for a settle span
│                         #   after a hot-water -> space swap
├── duty_ledger.py        # The arbiter's step verdicts: what the pump did
│                         #   over one step against the plan
├── fault_hold.py         # Latches the pump's fault alarm after 10 minutes and
│                         #   suspends every actuator write while it holds
├── supply_hold.py        # The supply switch's minimum run and pause, held
│                         #   across a re-solve, a cycle or a restart
├── frost_hold.py         # Below the frost threshold, or with no outdoor
│                         #   reading, an idle step keeps the switch on
├── duty_switch.py        # Learns per direction whether a duty switch stops
│                         #   the running compressor; its estimate, shrunk
│                         #   until a direction latches, is what the solve
│                         #   prices that switch by; a latched one also orders
│                         #   the legs of a both step the arbiter serves
├── heat_curve.py         # The heat-curve displace's outputs: the MQTT topics
│                         #   and a number entity, kind offset or persistent
├── off_restore.py        # The hold ledger: each entity the optimizer wrote, the
│                         #   value before, and which exit gives it back
├── hold_migration.py     # Reads the ledger as v12.0.0 and earlier stored it
├── circulation.py        # The circulation pumps' one owner: the write, its
│                         #   record and the off restore (ADR-004)
├── number_restore.py     # The off restore of the compressor frequency and
│                         #   the mixing valve's target (ADR-004)
├── early_cutoff.py       # Switches a space-heating pump off inside the
│                         #   interval once the room passes its threshold
├── flow_lift.py          # Supply and return water: how far the real supply
│                         #   sits from the model's own weather curve
├── flow_limit.py         # The space water set-point's high limit: the lower
│                         #   of the maximum set-point sensor and option
├── flow_meter.py         # The water flow sensor: thermal output from flow,
│                         #   supply and return, when no power or frequency
│                         #   signal exists
├── heat_energy.py        # A delivered-heat kWh counter read per span, and
│                         #   the heat/DHW split from the pump's mode dwell
├── silent_mode.py        # The pump's silent-mode schedule as a ceiling on
│                         #   the plan's power
├── plan_breach.py        # What a plan under a floor says: the figure's reader, its
│                         #   cause, when it is worth a notice
├── quiet_windows.py      # The user's silent and off windows: per-step
│                         #   actions, the silent cap, the off mask, and
│                         #   the save-time overlap rules
├── modbus_prefill.py     # Option values a GCHV pump's Modbus registers
│                         #   suggest, for the options flow's pre-fill page
├── device_prefill.py     # The same suggestions from a heat-pump DEVICE's
│                         #   entity-registry records, one table per source
├── name_match.py         # The fallback: the roles a device's entity NAMES
│                         #   can fill where no table proves its model, and
│                         #   the disclaimer that says so on the page
├── prefill_offer.py      # Whether a device is worth OFFERING that pre-fill
│                         #   when the integration is set up: the qualifying
│                         #   minimum, read off the corpus measurement
├── quick_setup.py        # The quick-setup page's answer-to-config mapping:
│                         #   house questions to option keys, through presets
│
│   # People, safety and actuation
├── away.py               # Away state, return time and deadline-driven recovery
├── boost.py              # Timed maximum-heat overlays, hot water or space
├── hybrid_source.py      # The hybrid second source: its two switches, availability, freeze facts
├── manual_plan.py        # Pinned run slots, and what safety may still release
├── power_guard.py        # Live peak protection inside the metering window
├── freq_control.py       # Inverter frequency: observe first, actuate only on opt-in
├── battery.py            # The thermal stores, published as a virtual battery
├── narrative.py          # The plan told in sentences, grouped by reason
├── legionella.py         # The anti-legionella cycle: when it runs, what it refuses
├── legionella_notices.py # The cycle's repair notices: off-step, charge limit, unconfirmed
├── running_cycle.py      # One running cycle's peak and state, and what an unconfirmed close records
├── disinfection.py       # The pump's own disinfection switch: observe first,
│                         #   turned on and off by the cycle only on opt-in
│
│   # Home Assistant entities and frontend
├── entity.py             # The shared entity base every platform builds on
├── sensor.py             # 62 sensors
├── binary_sensor.py      # Away Mode, External Heat Source, Input Problem,
│                         #   Mold Floor Breach, Open Window Detected,
│                         #   Wood Cheaper Than Heat Pump
├── button.py             # Optimize now, run identification, arm the
│                         #   power-response sweep, reset comfort
│                         #   weight, reset heat loss, diagnose last interval;
│                         #   finalize the debug collection while that option
│                         #   is on
├── climate.py            # Virtual climate entity: modes, presets, DHW status
├── switch.py             # Away, Block DHW, Block Space Heating,
│                         #   Boost Space Heating, DHW Boost, Optimizer Active,
│                         #   External Heat Block Override
├── datetime.py           # The away-override return instant, as one datetime entity
├── frontend.py           # Serves and registers the Lovelace card
├── services.py           # The domain's 17 services: schemas, handlers and registration
├── debugger.py           # A week of cycle rows and a minute trace of the inputs
│                         #   for one entry, kept across a reload and carried by
│                         #   Download diagnostics
├── issued_forecasts.py   # The price and weather horizon each committed solve
│                         #   used, one row per solve: encode, check and read
│                         #   it for the debug bundle
├── replay_doc.py         # The replay document's allowlist and sanitiser, one
│                         #   copy for that bundle and the repository's export
├── diagnostics.py        # Redacted config-entry diagnostics, that bundle included
├── repairs.py            # Fix flows Home Assistant loads by name when the user clicks Fix
├── scenario_offer.py     # Optional scenario offer store, external source filtering and D1 LTS backfill
├── solve_gate.py         # When a solve runs: the one in-flight guard, the trailing refresh, the background budget, the pace after a killed solve, the user slot, the run-now path
│
├── www/                  # The dashboard card, one self-contained file
├── brand/                # Icon and logo
├── icon.png              # Integration icon
├── services.yaml         # The 17 service definitions
├── strings.json          # UI strings
├── translations/
│   ├── da.json           # Danish
│   ├── de.json           # German
│   ├── en.json           # English
│   ├── fi.json           # Finnish
│   ├── nb.json           # Norwegian Bokmål
│   └── sv.json           # Swedish
└── manifest.json         # Integration manifest
```

## The Home Assistant boundary

These modules import `homeassistant` at module level: `__init__`,
`config_flow`, `coordinator`, `open_meteo`, `frontend`, the six entity
platforms `sensor`, `binary_sensor`, `button`, `climate`, `switch`, `datetime`,
and the supporting modules `accuracy`, `arbiter_record`, `away`, `boost`, `circulation`, `cycle_draw`, `day_record`, `debugger`, `defrost`,
`dhw_learning`, `diagnostics`, `duty_switch`, `early_cutoff`, `entity`, `fault_hold`, `fault_log`, `frost_hold`, `heat_curve`, `hold_migration`, `issues`, `legionella`, `legionella_notices`, `notifier`, `number_restore`, `off_restore`, `pump_arbiter`, `pump_slots`, `repairs`, `room_record`, `running_signal`, `scenario_offer`, `services`, `settings_index`, `setup_history`, `setup_page`, `slab_keep`,
`store`, `supply_hold`, `tank_memory`, `thermal_learning`, `zone_flow`. No module outside that set imports it on load; `currency` names its `HomeAssistant` type for type checking only. `inputs` takes
its clock from its caller, and falls back to the standard library's UTC now.

Every other module is deliberately free of it, so each can be driven
directly by `tests/features.py` with no Home Assistant running. That matters
because the failure mode of this integration is a *plausible* plan: a detector
that never fires, or a watchdog that lets a flatline through, produces output
that looks entirely normal. Only a mechanism-level test catches it.

## The three big ones

**`coordinator.py`** is the update loop, and the only module that talks to
almost everything else. Each interval it reads the configured entities through `inputs`, fetches
Tibber prices and the weather forecast, and refreshes Open-Meteo irradiance
when selected. It folds any newly complete price day into the learned price
shape, runs the optimization, and applies the first step to the heat pump. It
also compares the last interval's prediction with what actually happened so the
learners have evidence to learn from. What it publishes is
composed from small per-domain views — thermal, DHW, learning, measurement,
grid, ECL110, external heat, health — rather than one long literal.

**`thermal_model.py`** holds the physics: two zones with their own masses and
losses, the slab, the buffer tank, and the mixing valve when configured. It
also models the DHW tank with its draws and standby losses, plus the COP
model and its learned derates. It is a simulator, not a controller — it answers "if this much power
goes in for this long, where does everything end up".

**`optimizer.py`** does the solve. Hot water is planned first as a deferrable on/off load by `DhwPlanner` in
`dhw_planner.py`, built once per solve from that solve's inputs. It uses a
linear program plus a cheapest-first repair against the real tank simulation.
Space heating is then optimized around those fixed blocks by multi-start
L-BFGS-B. One co-optimization pass re-plans hot water where the two competed
for the compressor. Comfort bounds are soft penalties rather than
hard constraints, so a cold morning can never be infeasible.

## How a plan is made

```text
prices ─┐
weather ┼─► coordinator._forecast_arrays() ──► ForecastArrays ──► optimizer.optimize()
solar  ─┘        │                                                    │
                 ├─ learned price shape fills the unpublished tail    ├─ with hot water:
                 ├─ PV surplus replaces the import price              │    plan the tank by LP,
                 └─ Open-Meteo overrides irradiance by timestamp      │    then solve space
                                                                      │    around it, then
                                                                      │    re-plan the tank
                                                                      │    against contention
                                                                      └─ without: solve directly
                                                                             │
   entities ◄── coordinator._build_data_dict() ◄── OptimizationResult ◄──────┘
                     │
                     └─ composed from per-domain views (thermal, dhw, learning,
                        measurement, grid, ECL110, external heat, health)
```

Both optimizer paths share one set of cost terms — the comfort penalty, the
terminal cost, the start and capacity charges — so enabling hot water cannot
change the space-heating objective. That is not hypothetical tidiness: it used
to, and the two objectives had silently drifted apart.

## Why the version floor is where it is

The floor used to be whatever the newest Home Assistant API the integration
provably used demanded — `ConfigEntry.runtime_data`, which put it at 2024.6.0.
That rule left the *Python* range undeclared and untested: 2024.6.0 implied
Python 3.12, CI ran only 3.13, and reported installations run 3.14, so neither
end of the implied range was exercised.

The floor was then chosen by the Python range, which reverses the inference.
**2025.2.0 is the first Home Assistant release whose own `pyproject.toml` says
`requires-python = ">=3.13.0"`** — 2024.12.0 and 2025.1.0 both still say
`>=3.12.0`. So 2025.2.0 is the lowest Home Assistant that can guarantee the
declared Python 3.13, and it is comfortably above the 2024.6.0 that
`runtime_data` needs.

**The floor is now 2025.6.0, set by an API again.** The eight actions that change an
installation's configuration or learned state are registered
admin-only, through
Home Assistant's `async_register_admin_service`. At 2025.2.0 that helper takes no
`supports_response` and drops the handler's return value, so seven of those
eight actions would lose the response an automation reads; at 2025.6.0 it passes
`supports_response` through and returns the response. 2025.6.0's own metadata
says `requires-python = ">=3.13.2"`, still inside the declared Python 3.13.

`tests/entities.py` pins the README's requirement line, its badge and the
`hacs.json` floor to the interpreters CI actually runs, so none of this can rot
away from the measurement.

One consequence: config-flow `section()` grouping was rejected in part because
the floor predated it. Since the 2025.2.0 floor, and so under the current 2025.6.0 one, that objection is gone. The compatibility
shims written for older releases are left in place — removing them is a
separate change.

## Where the architecture is measured

These instruments keep this page honest:

- `tests/entities.py` derives the module count, the importer set, the
  option-page count, the service count and the entity census from the tree,
  and fails a page that disagrees. It also checks that the module map lists
  every module and that the switch and binary-sensor rows name every entity
  their platforms construct.
- `tests/doc_claims.py` scans every count of a tree-measurable set across the
  reader docs, so a stale number here is a red check wherever it is written.
- `tests/doc_claims.py` also checks this page's wiring: every repository path
  it names resolves or carries a marker naming the roster group that lands it,
  and every diagram opens with a known type and names only nodes it declares.
- [`tools/audit/archscore/ABOUT.md`](../tools/audit/archscore/ABOUT.md)
  describes the architecture score, `tools/audit/archscore/`. It prices the coordinator and the
  structures around it; a decomposition elsewhere — the optimizer, for
  example — reads NULL. It is a review trigger, never a target a seat is
  rewarded for moving, and it is a required check on a pull request.

## One owner per concern

Each bullet names the module that owns one rule, and what the rule is.

- **The thermal parameters have one writer.** `_publish_params` in `coordinator.py` builds a new parameter set, which re-runs the divisor floor, and rebinds the coordinator context and the live model to it. A solve or a learner in the middle of an await keeps the set it read. The coordinator context is a frozen dataclass, replaced whole.
- **A long computation works on a snapshot of the live state.** In `coordinator.py` a solve takes its own deep copy of the configuration, the parameters and the thermal state. The away recovery job and the diagnosis each take a copy of the thermal state.
- **One owner per duplicated shape.** `inputs.py` owns the power conversion: `normalize_power_kw` converts by the entity's declared unit and refuses an unknown one, and `state_power_kw` refuses a reading that is not finite before or after conversion. `finite_float` in `const.py` gives a value as a finite float, or a default. Two functions own what the end of the day reads as: `quiet_windows.wall_clock` folds it to 00:00, and `dhw_schedule.format_clock` keeps a window label's 24:00.
- **One payload read on the entity base.** `entity.py` owns the finite scrub, the payload-number rule and the zone set-point attributes. A mixin in `sensor.py` reads the number at one path of the payload.
- **A delivered-heat counter.** `heat_energy.py` owns the span a delivered-heat kWh counter measured and the time the pump spent in each duty. It also owns the one rule splitting an interval between space heating and hot water: the observed shares, else the plan's split. It imports nothing from Home Assistant; the coordinator reads the entities and calls in.
- **An honest COP state.** `accuracy.cop_observability` owns the state: no electric meter, then an electric meter with no measured heat, which reads "not measurable", then estimated inputs or a heat meter.
- **One rule for scores.** `compose_scores` in `coordinator.py` puts the grades on one scale; no evidence is no grade with one reason code, never zero. The insight payload takes the restart advice once and hands the same advice to the scores, and `house_loss_converged` is the convergence rule that both the envelope grade and the learning view's "learned" flag read.
- **Learner progress in the payload.** `learner_progress.py` gives each thermal learner's phase, its progress and what it waits for. A house of zone groups has one more row for every group whose heat loss is learned on its own.
- **One reading of the zone groups in the card.** `withZoneGroups` in the card file joins the groups the setup layout names to any published rows by id (no zone rows are published yet, so the card reads the setup layout alone). The chart, the setup drawing, the process view and the Health page all take the joined list. `tests/zone_rows.py` holds the shape the card is tested with, and `tests/features_surface.py` fails when the integration declares another one.
- **One options page template.** `setting_ranges.py` holds every setting as a row of data, and `config_flow.py` renders the options pages that edit stored fields from it. The actions, the comfort learner and the store's limits take a setting's range from the same row. The setup overview, the factory reset, quick setup and the pre-fill preview build their own forms.

## Where to start reading

- Changing what the optimizer *wants*: `optimizer.py`, then the cost terms in
  its module docstring.
- Changing what the house *does*: `thermal_model.py`.
- Adding a setting: `const.py` for the key and default, `setting_ranges.py` for
  its row (page, field, range), `setting_rules.py` where another setting bounds
  it or switches it off, then wherever it is read.
- Adding an entity: the platform module, plus `strings.json`, `translations/en.json`
  and every other catalogue under `translations/` for its name. Display names come from the translation key, and
  `tests/entities.py` pins the entity counts the README publishes against the
  entities the platforms actually construct.
- Running or extending the test suite: [tests/README.md](../tests/README.md)
  covers the gate, the scoping closures and what each script is for.
