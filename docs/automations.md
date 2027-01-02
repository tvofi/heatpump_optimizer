# Automations

Without a heat pump on/off switch — and without the heat-curve or
frequency-control paths — the optimizer's plan is published on sensors for
your own automations to act on ([configuration.md](configuration.md) says
exactly that where the trade-off is made). The examples below are complete and
use the entities, services and events this integration creates alongside
placeholder targets of your own (such as `switch.ev_charger` and `notify.*`).
Entity ids are fixed at `sensor.heat_pump_optimizer_*` on a first entry
regardless of the name you gave it, so they read `sensor.heat_pump_optimizer_cost_power_headroom`
there (a second entry's ids end in `_2`, unless renamed).

## Automation example: charge an EV from the Cost Power Headroom sensor

The Cost Power Headroom sensor (`sensor.heat_pump_optimizer_cost_power_headroom`) is
`min(main fuse, capacity threshold) − current house draw`, clamped at zero, in
kW — a number an EV charger can follow. The sensor is disabled by default:
enable it on the integration's device page. Once enabled, it stays unavailable
only while nothing bounds the house. Set a main fuse size in the options, or
enable a capacity tariff, and it reports; the fuse is unset by default, so a
tariff-only install has the sensor too. Until the month's first metering
window closes there is no reference peak yet, so a tariff-only install reads
0.0 kW because no kW is free while the peak is being set. Its `limit_source`
attribute then reads `capacity tariff with no peak reference yet`, telling that
state apart from a measured limit. With no fuse and no
capacity tariff it stays unavailable (a tariff alone reports only in the months
it bills), and without a whole-house meter it only sees the heat pump itself,
which the `baseline_source` attribute says out loud. Do not drive a charger from
it without a house meter.

This automation starts a 7.4 kW charger once the headroom is above its draw
plus 2 kW, and stops it below 2 kW or without a house meter. A running charger
takes its own draw out of the headroom, so a start threshold closer to the stop
threshold than that would switch it on and off all day:

```yaml
automation:
  - alias: Charge the EV while the grid has headroom
    mode: queued
    trigger:
      - platform: state
        entity_id: sensor.heat_pump_optimizer_cost_power_headroom
    action:
      - choose:
          - conditions:
              - >-
                {{ is_state('switch.ev_charger', 'on')
                and is_number(trigger.to_state.state)
                and (trigger.to_state.state | float < 2
                or trigger.to_state.attributes.get('baseline_source') != 'house meter') }}
            sequence:
              - service: switch.turn_off
                target:
                  entity_id: switch.ev_charger
          - conditions:
              - >-
                {% set old = trigger.from_state %}{% set new = trigger.to_state %}
                {{ is_state('switch.ev_charger', 'off')
                and new.attributes.get('baseline_source') == 'house meter'
                and is_number(new.state) and new.state | float > 9.4
                and not (old is not none and is_number(old.state)
                and old.attributes.get('baseline_source') == 'house meter'
                and old.state | float > 9.4) }}
            sequence:
              - service: switch.turn_on
                target:
                  entity_id: switch.ev_charger
```

A charger with a dynamic current limit can instead follow the number directly,
writing it to the charger's current entity with `number.set_value`.

## Automation example: economy mode when electricity is expensive

The Cost Electricity Price (now) sensor
(`sensor.heat_pump_optimizer_cost_current_electricity_price`) publishes the
current electricity price (spot plus any configured DSO transfer fee,
quarter-hourly or hourly) in your currency per kWh. `set_mode` accepts `auto`, `comfort`,
`economy`, `boost` and `off`: economy lets the plan ride out expensive hours up
to 1.5 °C below the comfort floor (never below 15 °C), and `auto` hands full
optimization back. The sensor's `day_rank` attribute says where the current
price stands among today's published prices (0 for the day's cheapest, up to 1,
equal prices counting half), which needs no threshold in your currency:

```yaml
automation:
  - alias: Economy mode through the evening price peak
    trigger:
      - platform: state
        entity_id: sensor.heat_pump_optimizer_cost_current_electricity_price
    action:
      - variables:
          now_rank: "{{ trigger.to_state.attributes.get('day_rank') }}"
          was_rank: >-
            {{ trigger.from_state.attributes.get('day_rank') if trigger.from_state
            else none }}
      - choose:
          - conditions:
              - >-
                {{ now_rank is not none and now_rank >= 0.75
                and (was_rank is none or was_rank < 0.75) }}
            sequence:
              - service: heatpump_optimizer.set_mode
                data:
                  mode: economy
          - conditions:
              - >-
                {{ now_rank is not none and now_rank <= 0.65
                and (was_rank is none or was_rank > 0.65) }}
            sequence:
              - service: heatpump_optimizer.set_mode
                data:
                  mode: auto
```

`set_mode` acts on every loaded entry at once and requests a fresh solve
immediately, so the new mode shows up in the plan straight away. The services
stay registered while every entry is unloaded; a call that then finds no
loaded entry fails with a validation error rather than doing nothing (see
[configuration.md](configuration.md)).

## Automation example: know when a manual plan is pinned

While an `apply_manual_plan` override is active, the plan sensors carry a
`manual_override` attribute with when it was applied (`created_at`) and when it
ends (`expires_at`); the attribute is null otherwise. This fires a notification
when one appears, and again only when another override replaces it. A solve that
releases a slot changes the attribute too, and a reload makes the sensor
unavailable for a moment, so the condition compares the override's own identity:

```yaml
automation:
  - alias: Notify when a manual plan takes over
    trigger:
      - platform: state
        entity_id: sensor.heat_pump_optimizer_plan_space_heating
        attribute: manual_override
    condition:
      - "{{ trigger.to_state.attributes.get('manual_override') is not none }}"
      - >-
        {% set new = trigger.to_state.attributes.manual_override %}
        {% set old = trigger.from_state %}
        {% if old is none %}{{ true }}
        {% elif old.state in ['unavailable', 'unknown'] %}{{
        as_timestamp(new.get('created_at'), 0) > as_timestamp(old.last_changed) }}
        {% else %}{% set was = old.attributes.get('manual_override') or {} %}{{
        [was.get('created_at'), was.get('expires_at')]
        != [new.get('created_at'), new.get('expires_at')] }}{% endif %}
    action:
      - service: notify.persistent_notification
        data:
          title: Manual plan active
          message: >-
            {% set plan = trigger.to_state.attributes.manual_override %}
            {%- if plan.space_slots is not none and plan.dhw_slots is not none
            %}Heating and hot water{% elif plan.dhw_slots is not none %}Hot
            water{% else %}Heating{% endif %} slots are pinned until {{
            as_timestamp(plan.expires_at) | timestamp_custom('%H:%M') }}.
```

The pins constrain timing only — safety still releases any slot the tank
minimum, the legionella clock or the comfort floor cannot honour, and released
slots are reported in the same `manual_override` attribute.

## Events: what the optimizer tells you

The integration tells an automation what you may want to know, in two ways:

- The message event is a finished message in Home Assistant's language, about
  any of the five events below and every notice in Repairs. Use it to send
  messages. The *Notifications* blueprint does.
- Five events carry the figures behind one kind of message each. Use them to
  act on one.

### The message event

| Event | Fires when | Data |
|---|---|---|
| `heatpump_optimizer_message` | there is something to tell you | the keys below |

| Data | What it is |
|---|---|
| `entry_id` | the config entry it is about |
| `id` | the notice or event it is about; where a message holds several, the first one's |
| `urgency` | `act_now`: heat or hot water is failing now and the optimizer cannot end it. `look`: all else |
| `group` | `house`, `hot_water`, `pump`, `prices`, `plan`, `sensors`, `settings`, `money` or `manual` |
| `title` | the config entry's name |
| `message` | the text, a line for each thing it is about |
| `url`, `button` | the page that says more, and a label for a button that opens it |

What needs you now is told at once, in a message of its own. Everything else is
told when it has lasted an hour, so a sensor that is away for a moment sends
nothing, and what is new at the same moment comes as one message per group. Each
thing is told once, and again only after it has ended and come back. One message is
repeated: a house that is measured to be too cold is told again after an hour
and then every 12 hours while it lasts, three messages in its first day. To end
that, ignore the notice in Repairs. A notice you ignored is never sent.

Nothing is sent before Home Assistant has started, because no automation would
hear it: the first messages come a minute later. What already stood when this
event first came to your installation is not announced.

The `heatpump_optimizer.get_messages` action returns what was sent from `since`
until `until` (now, if left out), still applies and did not need you at once.
Limit it with `groups` and `entry_id`. An automation that keeps quiet hours asks
it in the morning, so what was held back is sent then, and nothing that has
ended. Name a `reader`, such as the automation, and it is given each message
once. After a restart some checks need time to find again what stood before it,
up to three hours: a message the reader asks for before that is sent as a new
one when it is found.

```yaml
automation:
  - alias: Wake me when heat or hot water fails
    trigger:
      - platform: event
        event_type: heatpump_optimizer_message
        event_data:
          urgency: act_now
    action:
      - action: notify.mobile_app_phone
        data:
          title: "{{ trigger.event.data.title }}"
          message: "{{ trigger.event.data.message }}"
```

### The five events with figures

Each is fired once per occurrence. Every event carries `entry_id`, the
config entry that fired it. What has been sent is remembered across restarts,
so a condition that is still true after a restart is not announced again, and an
unchanged refresh fires nothing. A condition that clears and comes back fires
again. That includes a manual plan whose released slots lapse
for one solve and return, which fires again, and a plan that crosses your minimum
temperature and back on successive refreshes, which fires at each crossing.

| Event | Fires when | Data |
|---|---|---|
| `heatpump_optimizer_monthly_receipt` | a month has closed and its receipt is published | `entry_id`, `month` (`YYYY-MM`), `total_sek`, `saving_sek` and `saving_pct` (against a plain thermostat with no wood, `null` when the month has no savings row, was booked on an older reference, is under the meter floor, had hours wood heated without a firewood cost estimate, or was booked on a wood house before firewood's cost was counted), `currency`, `saving_old_basis` (`true` for that older reference), `saving_includes_wood` (`true` where wood is configured: the saving includes its heat), `saving_below_meter_floor` (`true` when the month's baseline used under half the energy the meter recorded, so no saving is stated), `saving_wood_cost` (the month's own: `"estimated"` when its saving subtracts an estimated firewood cost, `"not_counted"` when firewood's price or the sensors that estimate it were missing, so its cost is not counted and no saving is stated; absent without wood) |
| `heatpump_optimizer_comfort_at_risk` | the coldest step of the plan is below your minimum temperature | `entry_id`, `predicted_min_c`, `at` (the step's time), `floor_c`, `peak_guard_suppressing` (the peak guard is holding back electric hot water or nudging the heat curve down; never true on an install with neither, where the guard is not offered), `cause` (the coldest step's published reason, for example `idle_fuse`, or null when the plan has none) |
| `heatpump_optimizer_input_stale` | a tracked input (required or optional) has not updated within its limit; once per input | `entry_id`, `input`, `age_minutes`, `max_age_minutes` |
| `heatpump_optimizer_plan_stale` | the plan is older than three solve cycles (at least 90 minutes) | `entry_id`, `age_minutes` |
| `heatpump_optimizer_manual_plan_released` | safety released slots of a manual plan; once per channel for each release | `entry_id`, `channel` (`space` or `dhw`), `steps` (the released step numbers when it fired), `reason`, `expires_at` |

A receipt that already exists when the integration is updated to the release
that adds these events is not announced; the next month's is.

```yaml
automation:
  - alias: Tell me when the house may get cold
    trigger:
      - platform: event
        event_type: heatpump_optimizer_comfort_at_risk
    action:
      - action: notify.mobile_app_phone
        data:
          message: >-
            The plan expects {{ trigger.event.data.predicted_min_c }} °C,
            below your {{ trigger.event.data.floor_c }} °C minimum.
```

The blueprint below sends the message event, which speaks of all five.

Import a blueprint again to take up its current version.

## Blueprints

The three examples above, and the events, are also shipped as importable Home Assistant blueprints,
taking the sensor and thresholds as inputs instead of the
hard-coded entity ids. Import them from Settings → Automations & Scenes →
Blueprints → Import Blueprint:

- [Charge an EV from grid headroom](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/charge_ev_from_grid_headroom.yaml) — from the first example above; set the charger's power.
- [Economy mode through the evening price peak](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/economy_mode_on_price_peak.yaml) — from the second example above, with optional fixed prices instead of the day's level.
- [Notify when a manual plan takes over](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notify_on_manual_plan.yaml) — from the third example above.
- [Notifications](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notifications.yaml) — sends the message event to a notify target, one switch for each kind of message. During quiet hours only what needs you now is sent; the rest comes as one message when they end, or a quarter of an hour after a start if Home Assistant was off then. A measured cold house gets through quiet hours; a cold the plan only expects waits for the morning. Name your phone's own notify action to get a button that opens the right page. Import it again to get a new version: your automation keeps its choices. Do not add a second automation beside it, or each message comes twice.
- [Notify when wood beats the heat pump today](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notify_wood_cheaper_window.yaml) — one phone notification on a day the plan expects firewood to be cheaper than the heat pump. It names the cheaper windows (`cheaper_windows` on the Wood Cheaper Than Heat Pump sensor) and when to light the furnace (`lighting_start` to `lighting_end`, opened by the lead time on **Heating system and heat storage**). An optional follow-up fires when a replan adds a new non-overlapping window that is not yet open; a moved or split window sends nothing. No follow-up is sent after a configurable cutoff, 21:00 by default. Silent on a day with none.
