# Configuration reference

Every field the integration asks for: what it means, what it is measured in,
what it defaults to, and when it is worth changing. Nothing here is edited in
YAML — the integration is configured entirely through Home Assistant's UI, and
this page follows the same order the UI does.

- [Initial setup](#initial-setup) — the questions asked once, when you add the integration
- [Changing settings later](#changing-settings-later) — the 31 options pages in a three-level menu
- [The hydronic layout catalog](#the-hydronic-layout-catalog) — which plumbing arrangements are modelled
- [Services](#services) — every service and its fields

Only two answers are genuinely required: a price source — a Tibber API token
by default, or a price sensor entity instead — and a weather entity.
Everything else has a working default. Skipping an optional sensor costs
accuracy, or leaves the one feature that needs it dormant, but it never stops
the integration from planning.

---

## Initial setup

**Settings → Devices & services → Add integration → Heat Pump Cost Optimizer.**

The flow is not a straight line. After the opening screens, a menu asks
how far to go now, and after the temperatures a second branch chooses how the
thermal model gets its starting values. The whole flow is drawn once, under the
[README's Quick start](../README.md#quick-start--the-first-30-minutes).

The menu's **Quick setup (recommended)** first offers to read
the heat pump's own entities off a detected device (see [setup.md](setup.md)),
then asks five house toggles plus the same building questionnaire as *Continue
setup* below, and returns to this same menu; **Finish setup now** moves straight to the review
with shipped defaults for everything past the opening screens;
**Continue setup** walks the numbered screens below. (The same pre-fill page
can also appear right after the optional-sensors screen, before this menu,
when the pre-fill offer is switched on in an existing entry's options (off by
default) and a heat-pump device resolves — see
[Pre-fill from a heat pump device](#pre-fill-from-a-heat-pump-device); a fresh
install with no entry yet has it off, so this never fires on first setup.)
Every route ends on the same read-only review screen, and confirming there is
what actually creates the entry.

### 1 · Basics — Heat Pump Optimizer setup

Where the prices, the forecast and your own measurements come from. A Tibber
token is checked on the page after this one, and a network failure is reported
as a connection problem rather than as a bad token.

| Setting | Default | What it means |
|---|---|---|
| Name for this integration | Heat Pump Optimizer | The title of this entry under Devices & services. Entity display names use this entry's title (default Heat Pump Optimizer); use distinct titles when adding multiple entries (Home Assistant appends _2 to a second entry's entity IDs). |
| Electricity price source | Tibber | Where hourly electricity prices come from: Tibber (needs a token) or a price sensor entity you already have. The next page asks for the one you chose. |
| Weather forecast | — (**required**) | A `weather` entity supplying outdoor temperature, wind and rain for the next 24 hours. The optimizer plans ahead, so a forecast is not optional. |
| Configure optional scenario savings | off | Opens an optional screen after the price source's own page to compare realized savings against a counterfactual price scenario (template or external integration). |

The next page asks for the one thing the chosen price source needs, and only
that.

#### Tibber prices

| Setting | Default | What it means |
|---|---|---|
| Tibber API token | — (**required with the Tibber source**) | Reads your hourly electricity prices. Create one at developer.tibber.com. It is checked against Tibber before the flow continues. |
| Price sensor (Nord Pool or similar) | — | Only on **Reconfigure**, when the entry still holds a price sensor from before: left alone it is kept for later, cleared it is removed. |

#### Price sensor

| Setting | Default | What it means |
|---|---|---|
| Price sensor (Nord Pool or similar) | — (**required with the price-entity source**) | A `sensor` publishing the electricity price series (for example `raw_today` / `raw_tomorrow`), read instead of Tibber. Setup reads it before saving: a sensor that is missing, unavailable or carries no price series is refused with a message on the form. |
| Tibber API token | — | Only on **Reconfigure**, when the entry still holds a token from before: left alone it is kept for later, cleared it is removed. |

### Scenario savings

Shown only when **Configure optional scenario savings** is checked on Screen 1.
Compares realized savings against an alternative electricity price scenario
without affecting optimization, control, or primary savings ledgers; see
[Scenario savings](#scenario-savings-1) under *Changing settings later* for the
full field ranges.

| Setting | Default | What it means |
|---|---|---|
| Enable scenario savings | off | Enables counterfactual scenario tracking for this entry. |
| Scenario source | Template | Chooses a built-in price template or an external integration (`ha-nuclear-whatif`). |
| Template mode | Flat price | Chooses flat price, scaled spot price, or an external sensor when using a template. |
| Flat price | 1.0 per kWh | Constant counterfactual price before grid fees in flat mode. |
| Price scale factor | 1.0 | Spot-price multiplier in scaled mode. |
| Price offset | 0.0 per kWh | Fixed adder in feed currency per kWh after scaling in scaled mode. |
| Scenario price entity | none | Sensor supplying counterfactual prices in sensor or external mode. |
| Currency conversion factor | 1.0 | Multiplier converting the scenario entity's currency into the feed currency. |

### 2 · Optional sensors

Every picker on this second screen is optional; skip any you do not have. Without a sensor the optimizer uses its model, or leaves the one feature that needs the sensor dormant.

| Setting | Default | What it means |
|---|---|---|
| Indoor temperature sensor | none | The real room temperature. Without it the optimizer trusts its own model, which drifts over time — this is the sensor worth finding first. |
| Outdoor temperature sensor | none | A local thermometer beats the forecast for the current hour. |
| Heat pump on/off switch | none | A `switch`, `input_boolean` or `climate` the optimizer may turn off during expensive hours. In *auto* and *economy* mode it is never switched off less than 10 minutes after it came on, nor on less than 10 minutes after it went off, and a run the plan would end within 10 minutes is not started unless the step heats the tank and the tank needs heat now (below its minimum, or a disinfection hold); a held switch is retried every minute and changes once its 10 minutes have passed. The age is the switch's own, whoever switched it; after a Home Assistant restart it counts from the restart. A boost, the other modes and the measurement experiment are not held. Without it — and without the heat-curve or frequency-control paths — the plan is published on sensors for your own automations to act on ([worked examples](automations.md)). If the optimizer turned it off, it is turned back on when Home Assistant stops or restarts, or the integration is unloaded or removed; a switch you turned off yourself stays off. |
| Solar radiation sensor | none | Irradiance in W/m², the sun on the house now, which the learners read. The plan's later steps take the sun from the weather forecast; when no forecast is available, the sensor supplies only the current step and later steps are `0` until a forecast arrives. |
| Solar irradiance source | Weather entity | `Weather entity` reads irradiance from your weather integration, which often does not publish any. `Open-Meteo` fetches a free forecast for the location below; no account needed. |
| Solar irradiance location | your Home Assistant home location | The coordinate Open-Meteo is asked about. Only used when the source is Open-Meteo. |
| Floor or radiator loop return temperature sensor | none | Water coming back from the floor loops (on a lower floor heated by radiators, from the radiator loop). Used to gauge how much heat that loop is holding. Where the lower floor has no floor heating, the reading is shown but does not change the plan. |
| Lower floor temperature sensor | none | Two-zone houses only. Without it the lower zone is modelled from the main room sensor and labelled as modelled on the plan chart; a repair notice says so. |
| Hot water tank temperature sensor | none | Recommended. Lets a manual hot-water boost reset the anti-legionella timer, and unlocks the learned draw quantiles. Without one, a disinfection cycle the plan commands resets the countdown but is recorded as an *attempt* rather than a verified cycle, and a note in Repairs says the cycle cannot be verified. |
| Buffer tank temperature sensor | none | When set, the tank's cooling rate is learned instead of assumed. |
| Heat pump operating mode | none | The pump's own mode selector — cooling, heating, hot water, or a combination of two. Read only, unless **Pump duty control** is set to Control or **No cooling circuit** is on. Left empty, the optimizer assumes the pump can do everything. A mode `select` built in ESPHome or a template: see [A mode select you built yourself](#a-mode-select-you-built-yourself). |
| Defrosting | none | On while the pump reverses to melt frost off the outdoor coil. A sample of defrost activity, not a stopwatch — many pumps are only polled every few minutes. |
| Pump online | none | Strongly recommended for a cloud-connected pump. On while the pump is actually reachable, which a stale cloud republish cannot tell you on its own. |
| Fault alarm | none | On while the pump is reporting a fault. The optimizer pauses its learning while it is on, and discards a duty-switch measurement with a fault in it. Without a Fault text entity (options, Heat pump telemetry), each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex. With *Fault hold* on (the default), a fault on for 10 minutes suspends actuation (see [A pump that reports a fault](#a-pump-that-reports-a-fault)). |

The heat-curve settings (the MQTT topics and the entity, for the three ways
in [heat-curve.md](heat-curve.md)) are not asked during setup. Questions only
owners of such a controller can answer do not belong on everyone's first
screen, so they live on their own options page, where both MQTT topics ship
empty and nothing is published or subscribed until a topic is set; an install
whose controller takes nothing over MQTT never touches the topics.

### 3 · The finish menu — Finish setup now?

After the optional sensors the flow asks **Finish setup now?** with four answers when adding a fresh entry: **Quick setup (recommended)**, **AI setup assistant**, **Continue setup** and **Finish setup now**, and a fifth, **AI setup assistant with an AI Task entity**, when Home Assistant has an AI Task entity that supports Generate data. **Quick setup** and its pre-fill return to this menu; **AI setup assistant** exports a redacted setup brief and parses a pasted `hpo-suggest/1` JSON answer to pre-fill **Quick setup** with suggested values (suggestions may be wrong, you review them before saving, and comfort and hot-water temperatures are never proposed); **Continue setup** runs the screens numbered 4 to 7 below; **Finish setup now** goes to the review. Nothing else on this menu has fields of its own.

### The Quick setup screen

**Quick setup (recommended)** asks the whole house on one page: five yes/no
questions, the two wood-tank probes, and the six building questions from
[Describe your building](#describe-your-building). What each answer means is
in [setup.md](setup.md#quick-setup-recommended).

| Setting | Default | What it means |
|---|---|---|
| Two-zone house | off | Two separately heated floors, balanced against each other. |
| Buffer tank | off | A tank between the pump and the heating circuits large enough to store heat (recorded as 500 L). Changed to off later, it records the 35 L default again; a volume you refined is kept while the answer stays the same. |
| Hot water tank | on | The pump keeps a domestic hot water tank. Off removes hot water from the plan. |
| Wood furnace | off | A wood furnace heats the same water loop. |
| Wood buffer tank | off | A second tank the wood furnace heats. On is kept without a sensor; changed to off later, it clears the tank's volume and both sensors below. |
| Wood tank top sensor (optional) | none | Says how much a fire has left. Alone it is read as 5 °C colder than it shows, because a top probe over-reads a stratified tank; with the bottom sensor the two are averaged. |
| Wood tank bottom sensor (optional) | none | See the top sensor. Alone it gives no remaining-energy estimate. |
| What the house is built from | Timber frame on a concrete slab | As on [Describe your building](#describe-your-building). |
| Roughly when it was built | 1980–2005 | As above. |
| Foundation | Slab on ground | As above. |
| Heated floor area | 140 m² | As above. |
| Upper floor heating | Radiators | As above. |
| Lower floor heating | Floor heating | As above. |

### The Pre-fill from a heat pump device screen

After Quick setup, and on the full path when the offer is switched on, this
screen reads the heat pump's own entities. The first submit names the device;
the second shows what its entities suggest, as ordinary fields you can edit or
clear. Nothing is written until that second submit, and leaving the device
empty skips the screen. The hot water time frames, the anti-legionella interval,
the night-mode schedule and the two set-point types come only from the Modbus
package, so they are on the page under *Changing settings later*, not here. Where each suggestion comes from is listed under
[Pre-fill from a heat pump device](#pre-fill-from-a-heat-pump-device).

| Setting | Default | What it means |
|---|---|---|
| Heat pump device | none | The pump's device. Leave it empty to skip. |
| Highest tank temperature to charge to | read from the device | The pump's own hot water setpoint. |
| Anti-legionella temperature | read from the device | The pump's anti-legionella setpoint. |
| Hot water temperature you need | read from the device | The pump's economy hot water setpoint. |
| Heat pump max power (kW) | read from the device | The unit's capacity divided by the nominal COP. |
| Outdoor temperature sensor | read from the device | Suggested only while the slot is empty. |
| Hot water tank temperature sensor | read from the device | Suggested only while the slot is empty. |
| Supply (flow) water temperature | read from the device | Suggested only while the slot is empty. |
| Return water temperature | read from the device | Suggested only while the slot is empty. |
| Actual frequency sensor (recommended for control) | read from the device | Suggested only while the slot is empty. |
| Capacity limited (night mode) | read from the device | Suggested only while the slot is empty. |
| Fault alarm | read from the device | Suggested only while the slot is empty: the Tuya integration's *Fault Alarm*, the GCHV Modbus package's *HP Alarm*. Keeping it brings the install under the readers of that slot: learning pauses while the pump reports a fault, and a duty-switch measurement with a fault in it is discarded. With *Fault hold* on, a fault on for 10 minutes suspends actuation (see [A pump that reports a fault](#a-pump-that-reports-a-fault)). The GCHV alarm registers also report non-blocking warnings, and *HP Alarm* reads on for those too. |
| Fault text | read from the device | Suggested only while the slot is empty, as a one-entity list: the Tuya integration's *Fault Description*. A GCHV package's four alarm sensors are not suggested; pick them on **Heat pump telemetry**. |

### The AI setup assistant screen

Available from **Finish setup now?** when adding a new entry (see [AI setup assistant](#ai-setup-assistant) for disclaimers, privacy scope, and model guidance).

| Setting | Default | What it means |
|---|---|---|
| Assistant JSON reply | *(empty)* | Paste the `hpo-suggest/1` JSON reply from an external AI assistant to pre-fill **Quick setup** with suggested values, or leave empty to return to **Finish setup now?**. |

### AI setup assistant via an entity

This is the same screen without the pasting: describe your house (optional, not stored), pick an **AI Task entity**, and the reply pre-fills **Quick setup** the same way. Leave the entity empty to go back. The entity is asked once per submit, with a 60-second limit; if it is unavailable or does not answer in time, the screen says so and nothing is saved.

| Setting | Default | What it means |
|---|---|---|
| Describe your house (optional) | *(empty)* | Optional free text added to the prompt shown. Not stored. |
| AI Task entity | *(empty)* | The entity to ask. Only entities that support Generate data are offered. Home Assistant sends the prompt shown and your description to it; its provider, or your own local model, receives it and applies its own retention. |

### 4 · Temperature settings

The gap between your target and your minimum is what makes savings possible:
the wider it is, the further the house may coast through an expensive hour.

| Setting | Default | Range | What it means |
|---|---|---|---|
| Target indoor temperature | 21.0 °C | 15–28, 0.5 steps | As on [Comfort and temperatures](#comfort-and-temperatures). |
| Coldest acceptable temperature | 19.0 °C | 14–25 | As on [Comfort and temperatures](#comfort-and-temperatures). |
| Allowed drop below the minimum at night | 0.5 K | 0–3 K, 0.1 steps | As on [Comfort and temperatures](#comfort-and-temperatures). |
| Warmest acceptable temperature | 23.0 °C | 18–28 | As on [Comfort and temperatures](#comfort-and-temperatures). |
| Daytime comfort temperature | 21.0 °C | 16–26 | As on [Comfort and temperatures](#comfort-and-temperatures). |
| Night-time comfort temperature | 19.5 °C | 15–24 | As on [Comfort and temperatures](#comfort-and-temperatures). |
| Day starts at | 07 | 00–23 | As on [Comfort and temperatures](#comfort-and-temperatures). |
| Day ends at | 22 | 01–24 | As on [Comfort and temperatures](#comfort-and-temperatures). |

Weekend and holiday comfort are not asked here; set them later on
[Comfort and temperatures](#comfort-and-temperatures).

The form refuses the combinations that would leave the plan permanently in
violation: a minimum above the target, a maximum below it, a night temperature
above the day temperature, a day window that never opens (start at or after
end), a daytime comfort temperature outside the coldest-to-warmest band, and a
night comfort temperature above that band or under the night limit (the minimum
less *Allowed drop below the minimum at night*). The same checks run on the options page later, where the weekend and
holiday pairs get them too, except that a holiday pair may sit below the
coldest acceptable temperature.

### 5 · Your building — two ways to answer

#### Describe your building

**Describe my building (recommended)** opens this screen. Six questions with answers a homeowner
knows, from which the thermal masses, the heat-loss coefficient and the slab
parameters are derived. These are starting values; the self-learning model
corrects them from how the house actually behaves, so they need not be exact.

| Setting | Default | Choices / range | What it means |
|---|---|---|---|
| What the house is built from | Timber frame on a concrete slab | Timber frame, crawl space or suspended floor · Timber frame on a concrete slab · Concrete or brick on a slab · Stone or masonry | Heavy materials inside the insulation store heat — which is exactly what lets the optimizer buy heat cheaply and spend it later. |
| Roughly when it was built | 1980–2005 | Before 1960 · 1960–1980 · 1980–2005 · After 2005 · Low-energy or passive house | A proxy for insulation standard, and a far better starting point than one global default. |
| Foundation | Slab on ground | Slab on ground · Crawl space · Heated basement | A crawl space adds heat loss; a heated basement adds both loss area and mass. |
| Heated floor area | 140 m² | 20–1000 | Everything is scaled by this, so it is the number worth getting closest to right. |
| Upper floor heating | Radiators | Radiators · Floor heating | Used only when the house is derived as two-zone: floor heating adds slab mass to the upper zone, and the share of the pump's output that goes to radiators follows it. A one-zone house ignores it. |
| Lower floor heating | Floor heating | Radiators · Floor heating | A heated slab is a large store that gets actively charged, which makes pre-heating both more valuable and more necessary. |

#### Your heat pump

Then three numbers off the heat pump's nameplate:

| Setting | Default | Range | What it means |
|---|---|---|---|
| Heat pump nominal COP | 3.5 | 1.5–6.0 | Units of heat per unit of electricity under normal conditions. 3 to 4 is typical for air-to-water, 4 to 5 for ground source. |
| Heat pump max power | 5.0 kW | 1–20 | Electrical input at full output. Caps how much cheap electricity can be stored per hour. |
| Heat pump min power | 1.0 kW | 0–10 | The lowest input the pump can hold without cycling. Must not exceed the maximum. |

A pump that cannot run below its min power at all, only on or off, is
declared on **Thermal model (expert)** as *Compressor runs below min power:
No: on/off*; otherwise the plan may book steps below the minimum as averages
the pump would reach by modulating.

That is the whole questionnaire path — the two-zone and solar pages are skipped
deliberately. Their fields, once written, are what switches the two-zone model
on, and a fresh install should not be given a two-zone model it did not ask
for. If your house does have two independently modelled floors, turn it on
afterwards on **Heating system & building → Thermal model & zones (expert) → Two-zone model**.

#### Thermal model & optimization

**Enter thermal values directly** opens this screen. It is for someone holding a real energy
declaration, and asks the model's own numbers:

| Setting | Default | Range | What it means |
|---|---|---|---|
| House thermal mass | 10.0 kWh/°C | 0.5–80 | Heat stored per degree by the room air, furnishings and light fabric — roughly 0.02 kWh/°C per m² of heated area for timber, 0.05 or more for stone. Where the house is derived from its description, a heated slab's heavy floor is counted under the slab mass below, so this is not the whole building; with radiators on a one-zone house the heavy floor is counted here. |
| Heat loss coefficient | 0.15 kW/°C | 0.01–1.0 | Heat lost per degree of indoor-outdoor difference. 0.25 kW/°C across a 20-degree gap means about 5 kW of demand. |
| Slab floor thermal mass | 5.0 kWh/°C | 0.1–60 | Heat stored per degree by whatever the heat is delivered through: the slab of a floor-heated house — the buffer that lets it be switched off through a price peak — or, with radiators, the water and steel of the radiator circuit, which is far smaller (about 0.2 kWh/°C for 100 m²). |
| Slab-to-room heat transfer | 0.8 kW/°C | 0.02–5.0 | How fast that store gives its heat to the room. Lower means a sluggish floor that must be charged further in advance; radiators sit lower, but their small store still responds fast. |
| Heat pump nominal COP | 3.5 | 1.5–6.0 | As above. |
| Heat pump max power | 5.0 kW | 1–20 | As above. |
| Heat pump min power | 1.0 kW | 0–10 | As above. |
| Buffer tank size | 35 L | 10–1500 | The tank between the pump and the heating circuits. Below 100 L it is modelled but not planned around as a store. |
| Recalculate every | 30 min | 10–120, 5 steps | How often the plan is re-solved against fresh prices and weather. The learners take one sample per interval at every setting; a measurement experiment recalculates at least every 30 minutes while it runs. |
| How hard to chase low prices | 1.0 | 0.1–10 | Higher moves more heating into cheap hours, at the cost of more temperature swing. |
| How strictly to hold the temperature | 5.0 | 0.1–20 | The counterweight. Around 5 lets the house drift freely inside your allowed range; 10 keeps it noticeably closer to target; 20 (the maximum) holds it closest. |

#### Two-zone & solar configuration

The direct path continues on the two-zone and solar screen:

| Setting | Default | Range | What it means |
|---|---|---|---|
| The house has two zones (two floors heated separately) | unticked | on/off | On: the two-zone model runs and the zone fields below apply. Off: the house is modelled as one zone whatever the fields say. An untouched screen answers no. |
| Set up more than two zones | unticked | on/off | Opens the zone editor after this screen. |
| Upper floor thermal mass | 3.0 kWh/°C | 0.25–60 | Heat stored in the upper zone. Usually much lower than a heated slab, so the zone reacts faster. |
| Lower floor thermal mass | 8.0 kWh/°C | 0.25–60 | Heat stored in the lower zone. |
| Upper floor heat loss | 0.08 kW/°C | 0.001–1.0 | The upper zone's own loss coefficient. |
| Lower floor heat loss | 0.07 kW/°C | 0.001–1.0 | The lower zone's own loss coefficient. |
| Inter-zone heat transfer | 0.5 kW/°C | 0.01–3.0 | How much heat drifts between floors. Higher suits an open stairwell. |
| Share of heat going to radiators | 0.4 | 0.0–1.0, 0.05 steps | 0 sends everything to the slab, 1 everything to the radiators. |
| Upper floor area ratio | 0.5 | 0.1–0.9 | The share of floor area upstairs. 0.5 means two equal floors. |
| Window area facing the sun | 10 m² | 0.01–50 | Glazing that gets direct sun, used to predict free solar heat. |
| Solar orientation factor | 0.7 | 0.0–1.0 | How well the glazing faces the sun over a day. 1.0 suits mostly south-facing windows. |
| How much sunlight the windows let through | 0.7 | 0.1–1.0 | The glazing's solar heat gain coefficient. About 0.6 for modern triple glazing. |

The tick box at the top decides the two-zone model; the zone fields only apply
while it is on. The questionnaire path skips this screen, so a fresh install
is single-zone until you turn two-zone on.

#### Zone groups

The zone editor's list, opened by **Set up more than two zones**. It works as
*Zone groups* under Configure does.

| Setting | Default | Range | What it means |
|---|---|---|---|
| Room thermometers | none | up to 32 | The thermometers you can then place in zones. |
| What next? | Save the zones | a zone, add, save or remove all | Pick a zone to change it. Nothing is stored until you save the zones. |

#### One zone

| Setting | Default | Range | What it means |
|---|---|---|---|
| Name | none | up to 40 characters | Your own name for the zone. |
| Room thermometers in this zone | none | from the list's thermometers | A thermometer can be in one zone only. |
| What heats it | Radiators or fan coils | radiators or fan coils, underfloor heating, no emitter | Choose **No emitter** for a room that only gets warmth from the rooms around it. |
| Floor area | 20 m² | 1–1000 m² | Only the proportions between the zones count. |
| Heat loss compared with the rest of the house | 1.0 | 0.1–5 | Per square metre. |
| Target by day | empty | 5–28 °C | Empty follows the house. A zone with no emitter needs it. |
| Target at night | empty | 5–28 °C | Empty keeps the day target. No higher than the day target. |
| Remove this zone | unticked | on/off | Shown when you change a zone. |

### 6 · Hot water — Domestic hot water (DHW) configuration

Tell the optimizer when you actually need hot water. It then aims to have
a usable tank temperature ready during those periods and heats in the cheapest hours
beforehand. Outside them the tank is *meant* to cool — that is where much of
the saving comes from.

| Setting | Default | Range | What it means |
|---|---|---|---|
| The house has a hot water tank | unticked, or your Quick setup answer | on/off | On: hot water is planned and the tank charged. Leave it off unless the heat pump really heats a tank; the other fields only apply while it is on. |
| Hot water tank size | 200 L | 50–1500 | As on [Hot water tank and inlet](#hot-water-tank-and-inlet). |
| Highest tank temperature to charge to | 55 °C | 40–65 | As on [Hot water](#hot-water). |
| Hot water temperature you need | 45 °C | 35–55 | What the plan aims to reach inside the time frames below. Must be at least 5 °C below the charge limit, or the plan sits in permanent slight violation. |
| Hot water used per day | 150 L/day | 50–1500 | As on [Hot water tank and inlet](#hot-water-tank-and-inlet). |
| Tank heat loss (learned) | 0.3 °C/h | 0.05–3.0 | As on [Hot water tank and inlet](#hot-water-tank-and-inlet). |
| Only plan hot water for set times | on | on/off | As on [Hot water](#hot-water). |
| When you need hot water | `06:00-08:30, 17:00-22:00` | 24-hour times, comma separated | The tank is heated in the cheapest hours before each period. Each period must be at least 15 minutes, and one starting between quarter hours applies from the quarter hour before it. A set time is written as a short period, as on [Hot water](#hot-water). Leave empty to let the integration learn your habits from actual usage. |
| Let the tank cool to | 20 °C | 10–55 | As on [Hot water](#hot-water). |
| Run an anti-legionella cycle | on | on/off | As on [Hot water](#hot-water). |
| Anti-legionella temperature | 60 °C | 55–70 | The temperature each cycle heats the tank to; 60 °C is the default, not a recommendation. Take the value from local guidance or your installer. This applies only while a cycle is running: if it is above the charge limit above, the tank goes above that limit for the cycle and at no other time. |
| Anti-legionella interval | 7 days | 1–30 | As on [Hot water](#hot-water). |

Per-weekday windows are an options-page feature (see
[Hot water](#hot-water) under *Changing settings later*); the setup wizard's
single field takes the same grammar, including day selectors such as
`weekdays 06:00-08:30, weekend 08:00-09:30`.

### 7 · Weather sensitivity parameters

| Setting | Default | Range | What it means |
|---|---|---|---|
| Wind sensitivity | 0.03 | 0.0–0.5 | Extra heat loss per m/s of wind — 0.03 means 3 % more loss per m/s. Raise it if the house noticeably cools on windy days. |
| Rain sensitivity | 1.15 | 1.0–1.5 | Loss multiplier from 2 mm/h of rain; lighter rain takes a proportional part (0.1 mm/h or less applies none). 1.0 means rain makes no difference. |

Saving this page moves to the review screen.

### The review screen — Your system, as configured

Every route ends here: a read-only picture of what you described, the zones,
the tanks and every sensor slot with what is assigned to it, then the other
settings that hold an entity, under *Also assigned*. Confirming it is
what creates the entry. All 84 entities appear at once and the first plan is
solved within one optimization interval.

### Reauthenticate Tibber

When Tibber refuses the stored token, Home Assistant asks you to
re-authenticate the integration under **Settings → Devices & services**, which
opens this screen. Enter a valid token and price updates resume.

| Setting | Default | What it means |
|---|---|---|
| Tibber API token | none | A new token from developer.tibber.com. |

---

## Changing settings later

**Settings → Devices & services → Heat Pump Optimizer → Configure.**

There are **31 pages** in a three-level menu whose first level has seven
entries: six groups and *Find a setting*. A group opens a menu of its pages,
and three groups hold a further group, so a page can sit two levels down; every
menu below the first ends with a *Back* entry. Four of the pages save
nothing — *Your system, as configured*, *Set-up check* and *All settings as text* are
read-only, and *Find a setting* only opens another page — and one more,
*Reset to factory defaults*, is an action behind a confirmation rather than
settings. Each page saves on its own, so changing one setting never touches
another page's values. Every page that saves settings also ends with one shared navigation
control, described once here:

| Setting | Default | Choices | What it means |
|---|---|---|---|
| After saving | Menu | Menu / Close | Saving writes through immediately; this chooses where the dialog goes next. *Menu* returns to the menu the page belongs to, so you can change settings on several pages without reopening the dialog. *Close* saves and closes. The choice itself is never stored. |

Each first-level entry and the pages it opens (a page two levels down is noted in its description as sitting under its group):

| System overview & setup | What lives there |
|---|---|
| Your system, as configured | A read-only picture of your setup, drawn from the same description the card's setup tab uses |
| Set-up check | What ten days of your sensors' history say about what is entered: what does not fit, what fits, and what cannot be judged and why |
| Quick setup | The one-page house questions from [initial setup](#initial-setup), pre-filled with this entry's own answers: change one and submit to re-derive the thermal model; untouched, nothing is written |
| Pre-fill from a heat pump device | Suggested values read from the pump's own device entities or a GCHV pump's Modbus package, edited before they are saved |
| AI setup assistant | Copy a redacted brief to an external assistant, or ask an AI Task entity directly, and review the `hpo-suggest/1` suggestions before saving |
| All settings as text | Every current setting, one line each, to read or copy |

| Find a setting | What lives there |
|---|---|
| Find a setting | Opens the page a setting lives on, picked from a list or matched from a word of its name or description |

| Comfort & hot water | What lives there |
|---|---|
| Comfort and temperatures | The temperature band, the heating day, weekend and holiday profiles, and the mold guard |
| Away and holiday mode | An occupancy source, a holiday calendar, and the two setback temperatures |
| Room thermometers | Optional room thermostats or temperature sensors: their average and spread, and whether a cold room raises the planned minimum |
| Hot water | Time frames, the temperatures the tank is held to, and anti-legionella |
| Hot water tank and inlet | Under **Hot water tank & circulation**. Volume, daily draw, inlet water, greywater, disinfection extras |
| Hot water circulation | Under **Hot water tank & circulation**. The DHW loop pump and its lead time |

| Savings, grid & solar | What lives there |
|---|---|
| Savings vs comfort | The weights, the interval, what a compressor start costs, and caution with guessed prices |
| Grid peak tariff | Under **Grid tariffs & fuse protection**. The monthly capacity charge and the clock it is measured on |
| Transfer fees and contract | Under **Grid tariffs & fuse protection**. DSO product, per-kWh fees, the fixed-contract comparison |
| Fuse and peak guards | Under **Grid tariffs & fuse protection**. Main fuse, the fuse cap, the live peak guard, the heat pump's silent mode |
| Solar panels | Array size, efficiency, export compensation |
| Scenario savings | Optional counterfactual savings comparison against a built-in template or external price integration |

| Heating system & building | What lives there |
|---|---|
| Heating system and heat storage | Mixing valve, buffer tank, the room the tanks stand in, combi tank, wood furnace, a second heat source, the heating circulation pump, and up to two room heat sources |
| Building type and emitters | The questionnaire again, plus windows and weather sensitivity |
| Heat curve control | MQTT topics, the offset entity, displace limits and the controller response time |
| Thermal model (expert) | Under **Thermal model & zones (expert)**. The raw single-zone masses, losses, COP and power limits |
| Two-zone model | Under **Thermal model & zones (expert)**. The two-zone switch and the per-floor numbers |
| Zone groups | Under **Thermal model & zones (expert)**. More than two zones, each with its own rooms, emitter, floor area and optional target |

| Sensors & heat pump | What lives there |
|---|---|
| Sensors and entities | Room and tank sensors, the on/off switch |
| Power and solar sensors | Irradiance, the five power/energy meters (heat pump power, thermal power, energy, heat energy, whole-house power), the COP sensor, compressor frequency |
| Heat pump telemetry | Mode, defrost, online, fault |

| Learning, diagnostics & reset | What lives there |
|---|---|
| Self-learning and diagnostics | The staleness watchdog, comfort learning, identification, the price prior and a week of debug data |
| Advanced learning features | Outage recovery, weather/plant learners, curve learning |
| Reset to factory defaults | The settings, the learned values, or both, back to a fresh installation; undone by `restore_learned_snapshot` |

### Your system, as configured

No fields. It renders what the optimizer believes your system is: the zones,
the tanks, the valve, and every sensor slot with what is assigned to it. Empty
slots are shown as empty on purpose — the point is to reveal what is missing.
An entity assigned to a setting the picture has no slot for is listed after it,
under *Also assigned*.

### Set-up check

No fields on the first screen, and nothing is changed unless you confirm a
suggested figure. It compares what is entered with the last ten days of your
sensors' history, on your own computer. **Questions** names what does not fit,
**Fits** and **Not judged, and why** list the rest, and **Suggested figures**
lists up to four settings whose measured value differs clearly from what is
entered: highest heat pump power (upward only; a lower mild-weather ceiling is
shown as status only), lowest heat pump power (upward only), highest outlet
temperature, and whole-house heat loss (single-zone only, once 200 samples
have been learned with measured heat or a COP sensor). *Submit* opens the pages
a question is about plus one action for each actionable suggestion. Each action
opens a confirmation screen with **Yes, save this value** (off by default);
submitting it unticked saves nothing, and accepting a heat-loss suggestion
turns off deriving from the building answers. The same check runs after each
start and once a week, and raises one repair notice per sensor it asks about. A
notice goes once the entry is changed or the readings fit; an ignored one stays
ignored until then.

It needs Home Assistant's recorder. It asks about: one sensor chosen for two
different waters; two sensors that look swapped; a sensor that does not react to
hot water as its place should; a loop return that never parts from the pump's
own return behind a tank; hot water runs that end under the set-point at the same
water temperature, with a higher or no highest water temperature entered; a floor loop warmer than floor heating gets; a hot
water sensor far under your minimum in the hours you ask for hot water; a learned
heat loss the building answers cannot give; and a power draw over the entered
highest power. Where the entries do not say enough it stays silent and says why.
The hot water hours are counted since the last change of any setting, a changed
thermostat included.

### Find a setting

One field. Pick a setting from its list — each entry names the setting, its
page and its section — or type a word: the list narrows as you type, and a
typed word is also matched against each setting's description and its
internal key. A pick or a word lists the pages holding a match, each with the
matching settings named; choosing one opens that page, the same page its menu
opens. A word no setting holds says so. Leaving the field empty returns to the menu. It lists a
setting exactly when its page shows it for this installation, in the server's
language. It cannot scroll to the field on the page it opens or open a
collapsed section: the list entry names the section to open. Nothing here is
saved.

### All settings as text

No fields. Every setting the pages show for this installation, one line each
as `label [key]: value`, grouped under a heading per page and per section, in
the server's language. A slot with nothing assigned reads empty; a value the
page pre-fills but nobody saved prints that default. A text you
emptied yourself reads empty. Select the block to copy
it, for instance into a support request. The price token, the entry name, the
location — stored or the Home Assistant home the solar field defaults to — and
person and calendar entities are hidden, by the same redaction as
**Download diagnostics**, which is also the way to copy everything where
selecting text is awkward. The `[key]` is the option's internal name, the one
diagnostics uses. Nothing here is saved, and settings cannot be written back
from text: each page validates and saves its own fields.

### Comfort and temperatures

The eight weekday fields are the same ones asked on the
[Temperature settings](#4--temperature-settings) setup screen, with the same
defaults, ranges and cross-checks. The weekend and holiday schedules live here
too, and each of their fields starts as a copy of the weekday value it mirrors;
leave every one at that default and weekends and holidays simply follow the
weekday plan.

| Setting | Default | Range | What it means |
|---|---|---|---|
| Target indoor temperature | 21.0 °C | 15–28, 0.5 steps | The temperature the thermostat entity shows and sets; it must lie between the coldest and warmest acceptable temperatures. The plan aims at the daytime and night-time comfort temperatures below, and only drifts from them to avoid expensive hours. |
| Coldest acceptable temperature | 19.0 °C | 14–25 | The coldest the plan will take the house in the daytime; the night limit is below it by the next setting. Priced, not fenced (see [how it works](how-it-works.md#the-objective-term-by-term)), but firm at any real price. |
| Allowed drop below the minimum at night | 0.5 K | 0–3 K, 0.1 steps | How much colder than the coldest acceptable temperature the house may get at night. The night-time comfort temperature is what the plan aims for; this is how far it may fall. 0 keeps the minimum at night too. Economy, an open window, away and a holiday move the night limit as they did, never below 15 °C where that floor applies. |
| Warmest acceptable temperature | 23.0 °C | 18–28 | A limit on pre-heating during cheap hours, never a target. Priced less firmly than the coldest limit; free solar gain can still carry a room past it. |
| Daytime comfort temperature | 21.0 °C | 16–26 | Preferred temperature during waking hours. |
| Night-time comfort temperature | 19.5 °C | 15–24 | Preferred temperature overnight. A degree or two lower saves money and usually sleeps better. To reach a lower night target on time, the plan may begin coasting down during the final evening hours, especially with slow underfloor heating. |
| Day starts at | 07 | 00–23 | Hour the daytime temperature takes over. |
| Day ends at | 22 | 01–24 | Hour the night temperature takes over. Must be after the start; 24 keeps the daytime temperature until midnight. |
| Weekend daytime comfort | weekday daytime value | 16–26, 0.5 steps | Preferred temperature during weekend waking hours. |
| Weekend night-time comfort | weekday night-time value | 15–24, 0.5 steps | Preferred temperature overnight on Saturday and Sunday. |
| Weekend day starts at | the weekday start | 00–23 | Hour the weekend daytime temperature takes over. |
| Weekend day ends at | the weekday end | 01–24 | Hour the weekend night temperature takes over. 24 keeps the daytime temperature until midnight. |
| Holiday daytime comfort | weekday daytime value | 16–26, 0.5 steps | Daytime comfort on days the holiday-profile calendar is on. Away setback still wins if away is active. A value below your minimum temperature lowers the floor to it on those days. |
| Holiday night-time comfort | weekday night-time value | 15–24, 0.5 steps | Overnight comfort on holiday-calendar days. A value below your minimum temperature lowers the floor to it on those days. |
| Holiday day starts at | the weekday start | 00–23 | Hour the holiday daytime temperature takes over. |
| Holiday day ends at | the weekday end | 01–24 | Hour the holiday night temperature takes over. |

Four mold-guard fields complete the page:

| Setting | Default | Range | What it means |
|---|---|---|---|
| Keep cold surfaces below mold humidity | off | on/off | The coldest spot in the house sits well below room temperature, and mold starts where its surface humidity stays above 80 %. With this on, the plan will not coast below the temperature that keeps that spot safe. It never heats past your comfort target. |
| Indoor humidity sensor | none | a `humidity` sensor | Required for the guard: without a live reading it stays off regardless of the switch. |
| Worst thermal bridge factor (fRsi) | 0.75 | 0.3–0.98 | How cold your worst surface gets: surface = outdoor + fRsi × (room − outdoor). 0.75 is the Swedish building-code guidance; lower means a colder spot and a more cautious guard. |
| Mold floor breach warning margin | 0.5 °C | 0–5 °C | How far below the mold floor the measured room may fall before the Mold Floor Breach binary sensor turns on. The warning exists because a hot-water-only mode cannot hold the floor, so the room can free-cool below it while the plan still promises the floor. |

### Hot water

This page, under **Comfort & hot water**, is the schedule and the temperatures
the tank is held to. Tank size, inlet water and the circulation pumps live on
their own pages under **Comfort & hot water → Hot water tank & circulation**.

| Setting | Default | Range | What it means |
|---|---|---|---|
| Only plan hot water for set times | on | on/off | Off keeps the tank hot around the clock, which costs noticeably more. |
| When you need hot water | `06:00-08:30, 17:00-22:00` | 24-hour times, comma separated | The tank is heated in the cheapest hours before each period, so it is at the hot water temperature you need, plus what the period is expected to use, when the period starts. The plan works in 15-minute steps: a period starting between two, such as 10:40, applies from the step it falls in (10:30), so the tank is ready by the time typed. Each period must be at least 15 minutes, one planning step. For hot water by a set time, write a short period starting on the quarter hour at or before it, such as `Fr 10:30-10:45` for a 10:40 shower on Fridays: the tank must be ready when it starts, and outside the periods only *Let the tank cool to* applies. Leave empty to let the integration learn your habits from actual usage. |
| Holiday hot-water windows | empty | same grammar | Used on days the holiday calendar is on, instead of weekday/weekend. Leave empty to keep the ordinary schedule. |
| Customize by weekday | off | on/off | Reveals seven fields, one per weekday, below the ordinary ones. |
| Monday | empty | 24-hour times, comma separated | Hot-water times for Mondays only. Leave empty to inherit. |
| Tuesday | empty | 24-hour times, comma separated | Hot-water times for Tuesdays only. Leave empty to inherit. |
| Wednesday | empty | 24-hour times, comma separated | Hot-water times for Wednesdays only. Leave empty to inherit. |
| Thursday | empty | 24-hour times, comma separated | Hot-water times for Thursdays only. Leave empty to inherit. |
| Friday | empty | 24-hour times, comma separated | Hot-water times for Fridays only. Leave empty to inherit. |
| Saturday | empty | 24-hour times, comma separated | Hot-water times for Saturdays only. Leave empty to inherit. |
| Sunday | empty | 24-hour times, comma separated | Hot-water times for Sundays only. Leave empty to inherit. |

**Per-weekday windows, and how the layers stack.** One schedule rarely fits
a week with early workdays, a late Saturday and a Sunday that starts at
noon. You can already type day selectors into the ordinary field
(`weekdays 06:00-08:30, weekend 08:00-09:30`); *Customize by weekday* is
the form version — switch it on, save, reopen the page, and seven fields
appear, each holding one weekday's times in the same comma-separated
format (`12:00-24:00` for "nothing until noon"). An empty field does not
mean "no hot water that day"; it means *inherit*.

![The Hot water options page with the Customize by weekday switch on: the ordinary windows field above, then seven weekday fields, Monday and Saturday filled, the rest empty to inherit](img/card/options-hot-water-by-day.png)

*The page as the flow renders it, two weekdays answered and the rest
inheriting. A generated render of the integration's own form definitions
and English texts — the same kind of picture [setup.md](setup.md) uses, of
this options page.*

The layers resolve in a fixed order, per day:

1. **A weekday field that has times** wins for its weekday — including over
   the holiday windows. If you say Sundays are always the same, a Sunday
   that happens to be a public holiday keeps your Sunday schedule.
2. Otherwise, on a day the [holiday calendar](#away-and-holiday-mode) is
   on, the **holiday windows** apply.
3. Otherwise the **ordinary windows** — flat, or with their own day
   selectors — apply.

Switching *Customize by weekday* off suspends the weekday fields without
erasing them: the holiday/ordinary schedule runs, and switching it back on
restores what you had typed. Each field takes plain times only — day
selectors belong in the ordinary field, and the form refuses one here
because the field already names its day.

The dashboard card follows the same resolution. Its plan tab's hot-water
band is drawn from the schedule the plan actually resolved against — with
weekday fields in force, from their folded result — while the what-if
editor still edits the *ordinary* windows: editing those is editing the
default layer, and a weekday field set for that day keeps winning over an
edit made in the card.

The temperatures the schedule holds the tank to:

| Setting | Default | Range | What it means |
|---|---|---|---|
| Hot water temperature you need | 45 °C | 35–55 | What the plan aims to reach inside the time frames. Must be at least 5 °C below the charge limit, or the plan sits in permanent slight violation. |
| Let the tank cool to | 20 °C | 10–55 | How cold the tank may get between periods. The default is roughly room temperature — nothing is spent at all. |
| Highest tank temperature to charge to | 55 °C | 40–65 | An upper limit on charging, not a target. The tank is only filled this high when storing extra cheap heat pays. A disinfection cycle goes above it while the cycle runs. On a combi store it is the limit of the hot-water part only, and it gives way where *Hot water temperature you need* takes a hotter tank: with an internal coil, 45 °C at the tap takes about 51 °C in the tank, and the plan holds up to 56 °C, never above *Maximum buffer tank temperature* or the pump's maximum outlet temperature. The heating part may be charged to those two. |
| Heat pump DHW set-point entity | none | `number` / `input_number` / `climate` / `water_heater` | Optional. The pump's own DHW set-point, used to notice when it cannot be read and, with **Pump duty control** at Control, written with the hot water set-point above. A `climate` is read and written for its set-point only ([A mode select you built yourself](#a-mode-select-you-built-yourself)). |
| Run an anti-legionella cycle | on | on/off | Because the tank spends long stretches cool, it is periodically heated to the anti-legionella temperature. Whether to run this cycle follows local guidance; ask your installer. |
| Anti-legionella temperature | 60 °C | 55–70 | The temperature each cycle heats the tank to; 60 °C is the default, not a recommendation. Take the value from local guidance or your installer. |
| Anti-legionella interval | 7 days | 1–30 | Placed in the cheapest hour before each deadline. |

### Savings vs comfort

The trade-off between a cheap bill and a rock-steady temperature. If the house
feels cool during price peaks, raise **How strictly to hold the temperature**
or raise your minimum temperature; both work, and both trade savings for
warmth.

| Setting | Default | Range | What it means |
|---|---|---|---|
| How hard to chase low prices | 1.0 | 0.1–10 | Higher moves more heating into cheap hours and allows more swing. |
| How strictly to hold the temperature | 5.0 | 0.1–20 | The most effective knob you have. It is weighed against the range you allow, so widening that range makes the optimizer bolder. The same number buys about the same warmth in every currency. |
| Recalculate every | 30 min | 10–120, 5 steps | More often reacts quicker and does more work. Above 72 minutes, a silence counts as a power outage only after one and a quarter intervals. |
| Cost of one compressor start | 0.0 | 0–10, scaled up for a small-unit currency | In the same currency as your prices. Discourages plans that switch on and off repeatedly: above 0, the plan runs the pump in whole runs at or above its minimum power instead of averaging a lower level within a step. At 0 on an install that cannot run below its minimum power (it cannot duty-cycle), the plan prices each start at what 0.1 SEK is worth in your currency instead, so committing the plan to whole runs does not add starts; any value above 0 is used as set, unless *Let realised wear tune the cycling cost* raises it. The **Compressor Starts** sensor counts *realised* starts and needs a power meter; the plan's own projected start count is not published on any entity. |
| Caution with guessed prices | 0.0 | 0.0–2.0 | Beyond the published horizon prices come from your learned daily shape. This adds a premium proportional to how wrong those guesses have tended to be. 0 trusts them at face value. |
| Hold a safety margin where the model is unsure | off | on/off | Raises the comfort floor by the model's own expected error at that horizon, capped at 0.8 °C and shrinking as accuracy improves. |
| Compressor replacement cost | 0 | 0–100 000, scaled up for a small-unit currency | What a compressor swap costs including labour, in your price currency. Divided by the rated starts below it prices each realised start. 0 keeps the start counter pure observation. |
| Compressor rated starts | 100 000 | 1 000–1 000 000 | What the manufacturer rates the compressor for. |
| Let realised wear tune the cycling cost | off | on/off | Makes the wear price a floor under the cycling cost above. The only insight feature that changes plans. |
| Refresh price tiles after each solve | off | on/off | Prices one what-if tile after each scheduled optimization — the comfort schedule one degree lower, one higher, power capped at 75 %, in rotation, each averaged over 30 days. Off by default because each tile costs extra solves: one for a degree tile, up to three for the power-cap tile. |

### Grid peak tariff

The monthly capacity charge. Many grid companies bill on your highest hours,
which means stacking hot water and space heating into the same cheap hour can
cost more than it saves. Transfer fees, the main fuse and the live peak guard
are on their own pages under **Savings, grid & solar → Grid tariffs & fuse protection**.

| Setting | Default | Range | What it means |
|---|---|---|---|
| My grid bill has a capacity charge | off | on/off | Adds the monthly power-peak fee to the objective, so flattening peaks is worth actual money. |
| Capacity charge per kW per month | 45 | 0–500, scaled up for a small-unit currency | Take it from your grid invoice; it varies a lot between companies. |
| Number of peak hours averaged | 3 | 1–10 | Most Swedish tariffs average the three highest hours of the month. |
| Measurement window | hourly | 15 minutes / 1 hour | Swedish DSOs move to 15-minute settlement through 2026–27. Pick 15 when your bill averages the highest 15-minute windows; 60 keeps the older hourly clock. Hourly prices are smeared evenly across the four quarters — a 15-minute sauna spike is billed in full only when the window is 15. |
| Months the capacity tariff applies | empty | e.g. `Nov-Mar` | Empty means every month. Outside these months a peak contributes nothing, and the plan knows it. |
| Peak hours | empty | e.g. `07:00-19:00` | Empty means every hour counts in full. Outside these hours a peak counts at the factor below. |
| Weekends are off-peak | off | on/off | Many tariffs only bill weekday peaks. |
| What off-peak hours count at | 1.0 | 0.0–1.0, 0.05 steps | 1.0 treats every hour alike. 0.5 is the common half-rate night; 0 makes off-peak peaks free. |
| Peaks on different days | on | on/off | Most Swedish tariffs count the highest hour of each of three different days, so a cold morning with three high hours is one peak, not three. Turn off only if your invoice averages the highest hours regardless of day. |

### Away and holiday mode

This page has four fields. The **Away** switch and the **Away Expected Return**
datetime are their own entities, not options — they are on the integration's
device page and on the card, not here.

| Setting | Default | Range | What it means |
|---|---|---|---|
| Away indicator | none | `person`, `device_tracker`, `calendar`, `binary_sensor` | Polarity is handled for you: a person being *not home* still means away when the Plan-page toggle is off. |
| Holiday-profile calendar | none | a `calendar` | When this calendar is on, holiday comfort and holiday hot-water windows replace the weekday/weekend pair for that day. Away setback still wins if away is active. |
| Temperature while away | 16.0 °C | 5–21, 0.5 steps | Low enough to save, high enough to protect the house and its plumbing. With the mold guard on, the mold-safe temperature outranks it and can hold the room near the comfort target in a humid house, so away then saves little space-heating energy ([Away and the mold guard](how-it-works.md#away-and-holiday-mode)). |
| Hot water minimum while away | 20.0 °C | 10–55 | The anti-legionella cycle still runs on its usual interval; it is not timed to your return. |

### Quick setup

The one-page house questions of [the Quick setup screen](#the-quick-setup-screen),
pre-filled with this entry's own recorded answers. A question never answered
suggests what the model runs now. Change an answer and submit, and the thermal
model is re-derived from the questionnaire; the tanks and hot water are written
only where their own answer changed, and a cleared wood tank sensor is removed.
Submit without changing anything and nothing is written. The device pre-fill is not offered
here: an existing entry's sensor slots are already answered, and that read
stays on [Pre-fill from a heat pump device](#pre-fill-from-a-heat-pump-device).

### Pre-fill from a heat pump device

The pump keeps several of the answers the other pages ask for, and this page
reads them. Two sources reach them: the pump's own device — any integration
that publishes a heat pump device, with
[tuya_heat_pump](https://github.com/tvofi/tuya_heat_pump) the reference — and,
for a Rotenso Windmi or another GCHV-built heat pump, that project's Modbus
package (`docs/modbus/rotenso_windmi_gchv.yaml` in the tuya_heat_pump
repository, generated by its `tools/gen_gchv_package.py`; neither file lives
in this repository). For an example of a Modbus setup through ESPHome, see the
experimental, AI-assisted
[esphome-heating-monitor](https://github.com/tvofi/esphome-heating-monitor)
(a Rotenso Windmi; not an official or supported part of this project).

It takes two submits. The first says where to read the pump from — either its
own device, or the Modbus package's entity prefix; the second shows what that
source suggests, as ordinary fields you can edit or clear, and saves what you
keep. Nothing is written until that second submit, a field you clear is left
as it was, and if nothing is found, nothing is written at all.

Both routes stay because they answer different installs. A Modbus YAML package
gives its sensors a unique id and no device, so only the prefix reaches them.
A pump integrated through `tuya_heat_pump` has a device and no package.

| Setting | Default | Range | What it means |
|---|---|---|---|
| Heat pump device (optional) | — | device | The pump's own device. Its entities are mapped to settings by a table derived from that integration's published definitions where one exists, and the settings the table leaves empty, or every setting of a device with no table, by each entity's type, unit and name — not from a reading of your unit — so check the suggestions before saving. A device from which nothing can be read is refused, and you can name a prefix instead. This pick is never stored. |
| Modbus package entity prefix | `hp` | text | The start of the package's entity ids — `hp` for `sensor.hp_outdoor_air_temperature`. Used when no device is picked, and saved only when the package was found under it. A prefix with nothing to suggest is refused on this page. |
| Offer this pre-fill at setup | off | on/off | When on, creating a new entry offers this page while you are setting up, if a heat-pump device that has been added to the install can fill any of these settings. Nothing is written until you submit the offered page, leaving the device empty skips it, and the wizard is unchanged while this is off. Stored, so it applies to every entry and survives a restart. |

What the second form can suggest, and where each value comes from:

| Suggested setting | Read from | How |
|---|---|---|
| Highest tank temperature to charge to | DHW normal setpoint (register 0194H) | register × 0.1 |
| Anti-legionella temperature | DHW anti-legionella setpoint (0195H) | register × 0.1 |
| Hot water temperature you need | DHW economic setpoint (0196H) | register × 0.1 |
| When you need hot water | DHW schedule start and stop (02C8H, 02C9H) | each register is hour × 256 + minute; only while the DHW schedule (02C7H) has a day set. Saving it turns hot water planning on. |
| Anti-legionella interval | Anti-legionella schedule days (02CAH) | 7 days divided by the number of days set, rounded down |
| Pump's own night-mode schedule | Night mode start and end (0206H, 0207H) | hour × 256 plus minute |
| Heat pump max power (kW) | Unit capacity (1006H) | the unit's thermal capacity divided by the nominal COP in force |
| What that set-point entity expects | Control mode (100DH) | *flow* when the unit runs on water temperature control |
| What the control entity expects | Control mode (100DH) | *flow* on water temperature control, and only where the two-zone model the **Heating system and heat storage** page requires for it is configured |
| Outdoor temperature sensor, Hot water tank temperature sensor, Supply (flow) water temperature, Return water temperature, Actual frequency sensor (recommended for control), Capacity limited (night mode), Fault alarm (*HP Alarm*) | the package's own sensors | suggested only while that slot is empty |

A register that is missing or unreadable suggests nothing, a value equal to the
one already in force is not suggested, and a value outside its field's own
range is left out rather than offered. The raw register sensors are found under
either spelling an install may hold, `sensor.hp_gchv_r404_0194h` or
`sensor.hp_gchv_r404`. The form also shows how many of the package's entities
were read, and the backup heater type register: any value but 7 means the pump
has electric heat of its own, which the heater slots on *Heat pump telemetry*
are there to watch. The same refusals as on the pages these settings live on
apply to what you save — a hot water minimum too close to its setpoint, a time
frame shorter than a planning step, a maximum power below the minimum.

Nothing about the house, its emitters or its thermal model can be read this
way; those stay yours to describe.

The same page is offered during setup, when the pre-fill offer is switched on
and a heat-pump device added to the install resolves through one of those
sources: the wizard asks which device to read and shows the same suggestions,
and what you keep lands in the new entry's own configuration. Leave the device
empty to skip it.

### Sensors and entities

Price sensor, room and tank sensors, and the on/off switch. Clearing a
field genuinely clears it. The electricity price source, Tibber API token and
weather forecast are stored in the entry's connection data and changed via
**Reconfigure** (or **Reauthenticate** for an expired token). Meters, solar
irradiance and compressor frequency are on **Power and solar sensors**; mode /
defrost / online / fault are on **Heat pump telemetry**. The two frost hold
fields have a **Frost hold** group of their own. A sensor on a field the page
did not show, because its switch was off, is kept when the switch is turned on.

| Setting | Default | Range | What it means |
|---|---|---|---|
| Price sensor | none | a price sensor | Required when the source is an entity. Typical attributes are `raw_today` and `raw_tomorrow`. A newly chosen sensor is read before saving and refused if it carries no price series; an unchanged one is not re-read. |
| VAT multiplier | 1.0 | 0–2 | Applied to entity-sourced prices as value × VAT + surcharge. 1.0 leaves the values unchanged; Tibber prices are used as delivered. |
| Surcharge per kWh | 0 | 0–2, scaled up for a small-unit currency | Added on top after the multiplier, in the same currency as your prices. 0 leaves the values unchanged. |
| Indoor temperature sensor | the setup value | a temperature `sensor` or `number`, or an `input_number` | As on [Optional sensors](#2--optional-sensors). Clearing it leaves the plan on its own model. |
| Outdoor temperature sensor | the setup value | a temperature `sensor` or `number`, or an `input_number` | As on Optional sensors. |
| Hot water tank temperature sensor | the setup value | a temperature `sensor` or `number`, or an `input_number` | As on Optional sensors. |
| Buffer tank temperature sensor | the setup value | a temperature `sensor` or `number`, or an `input_number` | As on Optional sensors. |
| Floor or radiator loop return temperature sensor | the setup value | a temperature `sensor` or `number`, or an `input_number` | As on Optional sensors. |
| Lower floor temperature sensor | the setup value | a temperature `sensor` or `number`, or an `input_number` | As on Optional sensors. Two-zone houses only. |
| Heat pump on/off switch | the setup value | a `switch`, `input_boolean` or `climate` | As on Optional sensors. |
| Space-heating set-point entity | none | `number` / `input_number` / `climate` | Optional. Used to notice when the entity cannot be read. Written only with **Pump duty control** at Control, and then with the plan's own number, or during a space boost or Boost mode on a flow or return set-point the entity's own maximum (see below), never a recommended optimum. |
| What that set-point entity expects | Indoor temperature | Indoor temperature / Flow temperature / Return temperature | A declaration, not a write. Pointing an indoor target at a flow entity would command roughly 21 °C to something expecting 35–45 °C. *Return temperature* is a controller that takes the number as its return-water target (see [Pump duty control](#pump-duty-control)). |
| Minimum lift above the inlet water (`flow_min_lift_k`) | 5 K | 0.5–15 K | Shown when the unit above is *Flow* or *Return temperature*. The heating value at the plan's lowest power is the measured inlet water plus this (see [Pump duty control](#pump-duty-control)). |
| Heating flow ceiling (`flow_heat_c`) | 55 °C | 30–70 °C | Shown when the unit above is *Flow* or *Return temperature*. The heating value at full planned power, and the highest heating value written while the plan is in charge. A space boost or Boost mode writes the set-point entity's own maximum instead (up to 70 °C), capped by a value here other than 55 °C. A stored value at or below the 25 °C gate is read as 55 °C. |
| Frost hold: keep the pump on when cold or without an outdoor reading (`frost_hold`) | On | on / off | Shown when a heat pump power switch is configured. An idle step below the threshold below, or with the outdoor reading stale or missing, leaves the power switch on instead of switching it off, so the pump can defrost; with *Pump duty control* at Control the space set-point is held at the pump's own minimum. Off keeps switching the pump off on idle steps ([Frost hold](how-it-works.md#frost-hold)). **Warning:** off, the pump can stay off for hours in freezing weather, and the heat pump and water-filled pipework can freeze. |
| Frost hold below (`frost_hold_below_c`) | +2 °C | −15–10 °C | Shown when a heat pump power switch is configured. The hold ends 1 K above it. |
| Follow the planned power on the measured draw (`space_setpoint_power_feedback`) | On | on / off | Shown when the unit above is *Flow* or *Return temperature*; acts only when a heat-pump power sensor is configured too. Closes the heating value on the measured draw (see [Pump duty control](#pump-duty-control)). Off follows the planned power from the inlet plus the lift up to the ceiling (inlet plus lift only at the modulation floor). |
| Controller's minimum set-point sensor (`space_setpoint_low_limit_entity`) | none | a temperature sensor | Shown when the unit above is *Flow* or *Return temperature*. Optional: the lowest value the controller accepts for the set-point entity (for example a Luxtronik through ha-luxtronik-shi: “Temperature: return target minimum”, input 10104). *Follow the planned power* then stays at or above it while running and raises the stopped start-hold lift to it without going above the open-loop value (see [Pump duty control](#pump-duty-control)). Empty changes nothing. |
| Controller's maximum set-point sensor (`space_setpoint_high_limit_entity`) | none | a temperature sensor | Shown when the unit above is *Flow* or *Return temperature*. Optional: the highest value the controller accepts (for example a Luxtronik: “Temperature: return limit”, input 10103). No space water set-point above it is written: *Follow the planned power*, a boost and every heating step stay under it. With a maximum set-point typed in the next row as well, the lower of the two applies. Empty changes nothing. |
| Controller's maximum set-point (`space_setpoint_high_limit_c`) | none | 30–70 °C | Shown when the unit above is *Flow* or *Return temperature*. Optional: the highest value the pump accepts, typed by hand, for a set-point entity whose own maximum is higher than what the pump takes. No space water set-point above it is written, a boost's included. With the sensor in the row above as well, the lower of the two applies; one below the lowest heating value (the gate plus one step of the set-point entity) is left out and logged, and so is one below the entity's own minimum, which the gate already sits above. Empty: the entity's own maximum applies. |

### Power and solar sensors

The four flow-meter fields are in the **Water flow meters** group, apart from
the compressor's frequency.

| Setting | Default | Range | What it means |
|---|---|---|---|
| Solar radiation sensor | the setup value | an irradiance `sensor`, `number` or `input_number` | As on [Optional sensors](#2--optional-sensors). |
| Solar irradiance source | Weather entity | Weather entity / Open-Meteo | As on Optional sensors. |
| Solar irradiance location | your Home Assistant home location | a coordinate | As on Optional sensors. Only used with Open-Meteo. |
| Heat pump power meter | none | a `power` `sensor` or `number`, or an `input_number` | Actual electrical draw. A figure the pump estimates for itself trains the learners the same way as a meter, so prefer a real one ([why](how-it-works.md#the-house-heat-loss-coefficient)); it never makes a measured COP (the next row). With it, predicted cost gets a real counterpart, and a wood fire is detected reliably. Several sensors stay unavailable without it. |
| Heat pump thermal power meter | none | a `power` sensor in W or kW | The heat the pump delivers, from a heat meter. Published as `measured_heat_output_kw` on the Recommended Power sensor. With the power meter, COP is measured (heat over electricity) rather than inferred from the commanded draw, and the efficiency scale is judged at the supply temperature the pump actually ran at when a supply sensor is mapped, so it stops absorbing weather-driven lift as wear. The house heat-loss and lower-floor learners replay the measured heat for a space-heating interval, and the capacity curve takes it at every load as a floor (it may raise a bucket; only near-nameplate intervals count towards capping). When set it replaces the water flow sensor's estimate, also in a cycle where its own reading is unusable, and an unusable reading pauses the learners that read it. |
| Heat pump power meter: meter or estimate (`heat_pump_power_source`) | auto | auto, meter or estimate | Whether the power meter measures or is the pump's own estimate (an "Estimated Power Draw" sensor). Auto reads an entity whose id contains `estimat` as an estimate. An estimate trains every learner as a meter does, but heat over estimated power is the vendor model's COP, so no COP is shown as measured and the heat pump is not graded. |
| Heat pump thermal power meter: meter or estimate (`heat_pump_thermal_power_source`) | auto | auto, meter or estimate | The same answer for the thermal power meter (an "Estimated Heating Output" sensor is an estimate). |
| Heat pump energy meter | none | an `energy` `sensor` or `number`, or an `input_number` | A cumulative kWh meter of the pump's electricity: the electricity side of the efficiency measured with the heat energy meter, and the `energy_meter` attribute of the Measured Power sensor. On its own it changes no plan. |
| Heat pump heat energy meter | none | an `energy` `sensor`, in Wh, kWh or MWh | A cumulative kWh meter of the heat the pump delivers. It is read over each span of about an hour, so short compressor runs count, and when set it is used instead of the thermal power meter and the water flow sensor. With the energy meter on the same read instants, efficiency is measured as heat over electricity for the span; the house heat-loss learner replays the heat that was delivered. A span whose counter went backwards (a meter reset), jumped past the pump's nameplate, or whose counter resolution is too coarse for the heat expected in it is not learned from. A meter that also counts hot water is split by the operating mode entity, by the time the pump spent in each mode; without that entity, or in a combined mode, the split falls back to the plan's, and an hour that heated the tank is not read as space heating. |
| Heat reading (meter or flow sensor) covers hot water (`heat_meter_sees_dhw`) | off | on or off | Turn on only if the heat reading also measures the heat sent to the hot-water tank: the heat energy meter, else the thermal power meter, else the water flow sensor, placed ahead of the diverter valve. Off, a hot-water interval records no measured COP. A measured COP, and the heat pump grade, need metered heat over metered power; without a heat reading at all the Health tab says COP cannot be measured on this install. |
| Heat pump COP sensor (`heat_pump_cop_entity`) | empty (off) | any sensor | A sensor carrying the pump's instantaneous COP, such as a helper dividing a heat meter by a power meter. It must be the COP right now, not a daily or cumulative figure. See [COP sensor](#cop-sensor) below. |
| Heat pump COP sensor: meter or estimate (`heat_pump_cop_source`) | auto | auto, meter or estimate | Shown with a COP sensor set. Whether its figure comes from real meters or is the pump's own estimate; an estimate still trains the COP correction but is not graded as a measured COP. |
| COP sensor covers hot water (`heat_pump_cop_sees_dhw`) | the heat reading's setting | on or off | Shown with a COP sensor set. Turn on only if its figure also covers hot-water runs; off, a hot-water interval records no measured COP. |
| Whole-house power meter | none | a `power` `sensor` or `number`, or an `input_number` | A capacity tariff is billed on the whole house, so without this the peak being avoided is only part of the real one. |
| Compressor frequency entity | none | a `number` entity | Typically from Modbus or ESPHome. With it the optimizer learns a kW-per-Hz map and recommends a frequency. Control is refused for a compressor declared on/off, and such an install only observes. |
| Actual frequency sensor | none | a `frequency` sensor | Many number entities are setpoint registers that echo the last written value. Read from an echo, the watchdog can never see divergence. Leave empty only if the number entity genuinely tracks the machine. Without a number entity, this sensor alone is enough to observe. |
| Water flow sensor | none | a `sensor` in L/min, L/s, m³/h or kg/s | The water flow in the heat pump's own loop: the same water as the heat pump's supply and return temperature sensors, upstream of any mixing valve, buffer-to-house circuit or wood tank. Both of those sensors are required; saving the flow sensor without them is refused. With a hot-water diverter valve there are two valid places: after the valve on the space-heating side (recommended; it never sees hot water, and *Heat reading (meter or flow sensor) covers hot water* stays off), or on the common leg before the valve, with *Heat reading (meter or flow sensor) covers hot water* on. It gives the measured heat the pump delivers (flow × the water's heat capacity × the drop), published as `measured_heat_output_kw` on the Recommended Power sensor, beside any power or frequency signal; a heat energy meter or a thermal power meter outranks it. While the compressor is stopped the reading is 0 kW at any circulation; while it runs on a duty the sensor sees, a flow under 1.2 L/min (0.02 kg/s) is reported on the Health tab as *no flow while the compressor runs* (pump off, air lock or a dead sensor) and the reading is skipped; a hot-water run past a space-side sensor is skipped without a report. An unavailable, negative or unknown-unit reading is ignored. It is the heat the two interval learners replay the elapsed period with — the house heat-loss scale and the lower-floor ratio — for an interval the plan gave to space heating alone; a hot-water interval carries no usable space figure, so that replay falls back to the commanded draw. |
| House circuit flow sensor | none | a `sensor` in L/min, L/s, L/h, m³/h, m³/s, kg/s, kg/min or kg/h | The water flow in the house circuit: on the radiators' or floor's own water, after any mixing valve or buffer tank. It needs both house circuit temperature sensors below; saving it without them is refused, and so is saving it where the floor takes tank water past the valve (only the radiators' water would pass it). With both, it gives the heat the emitters received (flow × the water's heat capacity × the drop). The house heat-loss and lower-floor learners replay each elapsed interval with that heat delivered to the radiators or floor, in place of the delivery the model works out from the valve; the pump's own heat reading, if any, still charges the tank. It is never read as the pump's output, so it does not make COP measurable. A flow under 1.2 L/min (0.02 kg/s) reads 0 kW (the circuit pump is off); a drop of zero or less, a cooling mode, an unavailable, stale or unknown-unit reading is ignored. Without a valve the pump's heat already reaches the emitters, so it changes nothing there. |
| House circuit supply temperature | none | a `sensor` entity | The water going out to the radiators or floor, after any valve. Pre-filled from a sensor already on that water: behind a valve the valve outlet; with a probed buffer and no valve, the buffer sensor; otherwise the heat pump's own supply sensor. The pre-fill is only a suggestion: nothing is stored unless the house circuit flow sensor is set. A heat pump loop sensor here while a valve or buffer separates the two loops is logged as a warning. |
| House circuit return temperature | none | a `sensor` entity | The water coming back from the radiators or floor. Pre-filled, behind a valve on one zone, from the floor return sensor; on a direct plant from the heat pump's own return sensor; otherwise left empty. Stored, and warned about, as the supply temperature is. |
| Frequency mode | Observe | Observe / Control | Observe learns and recommends but never writes. Switch to Control only after validating the entity against your hardware: writes go through `number.set_value`, at most one per five minutes, clamped to the entity's own range, and three ticks of divergence stand the controller back down to Observe. Control needs the number entity; with only the sensor the page refuses it. |
| Lowest compressor frequency | 20 Hz | 1–250 | The bottom of the compressor's frequency range, used when only the sensor is configured or when the number entity does not publish its own minimum. The learned map is divided across this range. |
| Highest compressor frequency | 120 Hz | 1–250 | The top of that range. It must be above the lowest: an empty or reversed range is refused, because the map would learn nothing. A number entity's own maximum always wins over this. |

### Heat pump telemetry

| Setting | Default | Range | What it means |
|---|---|---|---|
| Heat pump operating mode | from setup | the pump's mode entity | Read only, unless **Pump duty control** is set to Control or **No cooling circuit** is on. Left empty, the optimizer assumes the pump can do everything. A mode `select` built in ESPHome or a template: see [A mode select you built yourself](#a-mode-select-you-built-yourself). |
| No cooling circuit (`no_cooling_circuit`) | Off | on / off | Shown once an operating mode entity is set. Turn it on only if the install has no cooling circuit, so a cooling mode is never meant, as when a pump comes back from a power cut in *Cooling*. While the mode entity reads *Cooling* or *Cooling + DHW*, the optimizer writes *Heating* (*Heating + DHW* for *Cooling + DHW*, or the other heating mode where the entity offers only one) to it, under every *Pump duty control* setting — including *Off* and *Observe* — on an optimization cycle and by retries, at most once every 5 minutes. After a pump is switched off by hand, it returns after its minimum pause (10 minutes) at the next planning cycle asking for it, or earlier where the plan goes from off to on. Nothing is written while the optimizer is off, while the [fault hold](#a-pump-that-reports-a-fault) holds, while the mode entity is unavailable, or to a mode entity that is a `sensor`. If the mode still reads cooling 20 seconds after a write, the repair *The heat pump stays in cooling after the optimizer wrote a heating mode* is raised, and it clears when the mode leaves cooling. Off (the default), a cooling mode is left alone (see [Pump duty control](#pump-duty-control)). |
| Pump duty control | Off | Off / Observe / Control | Whether the optimizer tells the pump which duty to serve on each plan step. See [Pump duty control](#pump-duty-control) below. |
| Shortest heating leg between hot-water legs (`mode_leg_heat_min_minutes`) | 10 min | 0–15 | With **Pump duty control** at Control, the pump stays in heating at least this long between two hot-water legs; a shorter heating stretch is served as hot water. 0 turns it off. See [Pump duty control](#pump-duty-control) below. |
| Shortest hot-water leg (`mode_leg_dhw_min_minutes`) | 10 min | 0–15 | With **Pump duty control** at Control, a hot-water leg is at least this long; one of 5 minutes or more is lengthened, and a shorter share is served as heating. 0 turns it off. |
| Heating start hysteresis | none | `sensor` / `number` / `input_number`, K | Optional. The pump's own heating start hysteresis, a temperature difference; the heating floor's lift is never below it. With it, a flow or return set-point in steps over 0.3 K does not follow the water up when the pump draws more than planned. Without such a sensor, a number helper (`input_number`) holding the value serves. Enter the pump's real value. If you do not know it, leave the field empty: nothing then changes. One that is too low can keep a stopped pump off for hours, unless the lift setting covers it; one that is too high makes some pumps start more often and use more energy. |
| Hot water start hysteresis | none | `sensor` / `number` / `input_number`, K | Optional. The pump's own hot water start hysteresis, a temperature difference; the plan places no charge on a tank at or above the hot water target less this. |
| Defrosting | from setup | a binary sensor | On while the pump reverses to melt frost off the outdoor coil. |
| Pump online | from setup | a binary sensor | On while the pump is actually reachable. |
| Fault alarm | from setup | a binary sensor | On while the pump is reporting a fault. The optimizer pauses its learning while it is on, and discards a duty-switch measurement with a fault in it. Without a Fault text entity, each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex. With *Fault hold* on, a fault on for 10 minutes suspends actuation (see [A pump that reports a fault](#a-pump-that-reports-a-fault)). |
| Fault text | none | 1 to 4 `sensor` / `text` / `input_text` entities | The pump's fault description: `OK`, or a comma list of codes such as `E5, P3`. Each fault's codes, start and end are kept for the last 200 faults, across restarts, and appear under `fault_log` in Download diagnostics; a fault that clears inside a minute is still recorded. A state of `OK`, `normal`, `none`, `no fault`, empty, or an off or idle word is no fault; **any other text is recorded as a code**, whatever the entity is, a status sensor or your own `input_text` included, so pick a fault description. On the Tuya integration this is the *Fault Description* sensor (pre-filled). On the GCHV Modbus package pick its four *HP Alarm bitmap 1–4* sensors: each reads `OK` or the names of its set bits, ending in the code, such as `IPM protection (P6)`. |
| Fault hold (`fault_hold`) | On | on / off | Once the fault alarm has been on for 10 minutes, the optimizer stops changing the pump's mode, set-points, compressor frequency and heat-curve offset and never switches it off, until the alarm clears. A fault entity that also reports non-blocking warnings holds too: turn this off to keep writing through them. |
| Space backup heater | none | a flag entity | On while the pump's own electric backup heater runs in the space heating circuit. Those kilowatts are not the compressor, so the optimizer stops reading the meter as an efficiency measurement while it is on — but the heat still counts, because it is real heat into the house. Worth filling in mainly on a pump that publishes no power meter, where there is otherwise no way to notice the element at all. |
| Electric heater on the power meter | not answered | Yes / No | Is an electric heater without a signal of its own on this meter? The set-up check compares the meter with the highest power you entered only when no such heater can be on it. It changes no plan. |
| Hot water tank booster | none | a flag entity | On while the electric heater in the hot water tank runs. Treated like the backup heater above, and each switch-on is also recorded as a hot water rescue: if those recur and you have turned on immersion feedback, the plan starts heating the tank a little earlier. |
| Capacity limited (night mode) | none | a flag entity | On while the pump runs at a reduced compressor speed — night or silent mode on most units. Efficiency and capacity are not learned from those intervals, because what the machine shows then is the cap's. Cost and heat accounting still use the measured power: a speed-capped compressor draws exactly what the meter says. |
| Duty under way | none | a `sensor` / `select` / `input_select` | The pump's operating-state sensor: the duty it serves this minute — heating, hot water (`hot_water`), defrost or idle (`no_request`). With **Pump duty control** at Control and hot water planned, a hot-water charge the pump started on its own (after a restart, say) is kept for the shortest hot-water leg instead of being cut by the next heating write, and is let go as soon as the sensor leaves hot water. It also decides what the duty ledger counts as a hot-water run (see *A mode select that shows its own write*). Left empty, the optimizer judges the duty from the mode it wrote. |
| Supply (flow) water temperature | none | a `temperature` sensor | The water the pump is sending out to the heating system. The optimizer learns how far your system's supply runs from the model's own weather curve (an installer offset, or a curve set steeper or flatter than the model's). Even with *Price the supply temperature lift* off, assigning this sensor changes planned hot-water efficiency and cost through its charging offset priors (and then the learned offset). For space heating, that offset changes plans and costs only when *Price the supply temperature lift* on **Heating system and heat storage** is on; otherwise the learned COP scale still absorbs the extra lift of hotter water. With a throttling valve and a buffer, the charging offset also changes what filling the buffer costs. Most useful on a system with no buffer tank, where the pump feeds the radiators or floor loops directly. |
| Return water temperature | none | a `temperature` sensor | The water coming back to the pump. **Check which pipe this is.** See the note below. |

**The return slot is the pump loop's return, not necessarily the floor's.**
If the pump feeds your floor loops directly, with no buffer tank and no mixing
valve in between, the two are the same water and the same sensor may go in both
this field and *Floor or radiator loop return temperature sensor* on the **Sensors and entities** page. Behind a buffer
tank or a mixing valve they are **different water**: the pump's return comes
back from the tank, the floor's from the slab, and they can differ by ten
degrees or more. *Floor or radiator loop return temperature sensor* is what the optimizer estimates
your slab temperature from, so filling it with the pump's return on such a
system tells it the slab is far hotter or colder than it is, and it will
under- or over-heat the lower floor accordingly.

#### Pump duty control

A pump left on its own serves whichever demand its two thermostats see, so a
step the plan meant for hot water only can turn into space heating in a house
that is already warm. With **Pump duty control** at *Control* the optimizer
writes, at every 15-minute plan step:

| Plan step | Operating mode | Heat pump DHW set-point | Space-heating set-point |
|---|---|---|---|
| Hot water only | *DHW (Hot Water)*, when the mode entity offers it | the **hot water set-point** on the hot water page | the space gate (below) |
| Space heating only | *Heating*, when the mode entity offers it | the same, or the hot water gate (below) | the heating value |
| Both | split: *DHW (Hot Water)* for the step's hot-water share of its 15 minutes and *Heating* for the rest, hot water first unless a switch learned to stop the compressor orders them otherwise (see below) | as in those two rows | as in those two rows |
| Neither (idle) | left as it is | the same | the space gate |
| Every fallback | *Heating + DHW* | the same | the hold value |

- **For a *Flow temperature* entity** (and a *Return temperature* one,
  below) the heating value follows the planned power. At full power it is 55 °C (the `flow_heat_c` option, when set), or
  the entity's maximum if that is lower. A lower planned level moves the
  target toward the return-water temperature, or toward 35 °C when no return
  sensor is configured, so the pump's own water thermostat can deliver that
  level. A fixed 55 °C never cycles, and a slot the plan priced below the
  pump's minimum then runs at that minimum. The supply only gets as hot as
  your radiators or floor can take the pump's output, so in mild weather it
  stays below the ceiling. The space gate is the entity's minimum, never
  below 25 °C. The hold value, for when the plan is not in charge, is 35 °C
  (the flow the pump's rated COP assumes), or the model's weather curve where
  that is higher. The hold is capped at the heating ceiling whenever the weather curve
  returns a value (every finite outdoor temperature, so 30 °C is written
  under a 30 °C ceiling); only when the curve has no value does a *Flow
  temperature* entity write the uncapped 35 °C.
  The model's weather curve is a pricing curve, not a set-point: written
  as one, it held the pump at 25 °C and underheated the house.
  For the first 5 minutes after the pump turns from hot water to heating,
  the return still holds the tank coil's water, so the lowest level is
  measured from the space loop's own water instead: the return read on the
  last running space-heating pass before the swap (up to 90 minutes old), else
  the buffer, floor return or valve outlet, else 35 °C, and never higher than
  the usual value. Without this the first minutes of every heating step after
  hot water wrote the ceiling. Not on a *Return temperature* entity, nor
  during system identification. The diagnostics download lists the heating
  passes of each such span, and the first one after it, under
  `swap_passes`: the write, the level and the temperatures it was set from.
  The lift at the lowest level is 5 K over the inlet (`flow_min_lift_k`)
  and the ceiling 55 °C (`flow_heat_c`); both are on **Sensors and
  entities**, once the unit is *Flow* or *Return temperature* (the two
  fields appear once that unit is saved). Those defaults suit a controller
  that holds its **supply** at the set-point.
- **For a *Return temperature* entity** — a controller that takes the
  number as its **return-water** target, as, for example, a Luxtronik
  (alpha innotec, Novelan) through its Smart Home Interface is assumed to — everything above
  applies, with these differences:
  - The values derived from a supply temperature — the 35 °C hold, the
    weather curve and the 25 °C gate — are written 5 K lower (the rated
    supply-over-return spread, an assumption from the W35 rating point), and
    so is the 35 °C floor used when no inlet sensor reads. The hold is
    always capped at the heating ceiling. The gate a step that does not heat
    writes is therefore 20 °C (or the entity's minimum, if higher): a
    25 °C return target sits above a floor return cooled overnight, and a
    controller that modulates on target minus return would heat on a step
    meant to be off. The lift at the lowest level is taken from the measured
    return or this 20 °C gate, whichever is higher.
  - The lift is taken only from the heat pump's return, the buffer tank or
    the floor return, never from the valve outlet, which is house-side
    supply. With none of them reading, the floor is the 30 °C hold. Map the
    heat pump's return sensor.
  - A ceiling write counts as "the pump may draw its maximum" for the
    learned power range and the ceiling probe only while the measured
    return sits at least 5 K below the ceiling. Closer than that, the pump
    is assumed to modulate down, so those draws do not teach the range a
    lower top.
  - The lift and the ceiling are written as you set them, and their
    defaults stay 5 K and 55 °C. Those are assumed to be too high for such
    a controller: on the install this was written for, a 5 K lift ran the
    compressor near full speed at the plan's lowest level, and a 55 °C
    return target would overheat the system water. Choose the lift small
    enough that the compressor runs near its minimum at the plan's lowest
    level; check it against the measured frequency and power. Choose the
    ceiling above the highest return you see in normal heating plus the
    lift (otherwise a heating step writes a target below the return, and
    such a controller presumably stops), and no higher than the controller accepts: a Luxtronik, for example,
    clamps the target to its own minimum return target and return limit, so a ceiling above the
    limit is written but not followed. A controller that starts heating only once the target sits
    its hysteresis above the return is not started by a smaller lift;
    it only keeps a running compressor near its minimum. That hysteresis is a setting of the
    controller, not a fixed 2 K: a Luxtronik, for example, accepts 0.5 K at the least, and the start threshold in
    effect (the return target less the hysteresis) is input 10107 of its Smart Home Interface, which
    ha-luxtronik-shi publishes as its *Demand border* sensor
    ([the contributor's answers](https://github.com/tvofi/heatpump_optimizer/pull/3372#issuecomment-6756915104)).
    The *Heating start hysteresis* option above takes the hysteresis itself; for a controller that publishes only this threshold, give it a template sensor of the return target minus the threshold. On the install this was written for, a
    0.5 K lift held 26–31 Hz once running, 1–1.5 K ramped to 73–81 Hz. For a low-temperature floor
    heating, 0.5–2 K and 30–40 °C may be a starting point; check them against the compressor's
    frequency and power.
  - The integration that exposes the controller must poll it at least
    every 10 minutes and restore its heating mode after a controller
    restart, since a controller can drop what was set through it: a Luxtronik
    Smart Home Interface, for one, drops every value set through it after 600 s without access and after each restart. Any access
    re-arms those 600 s, a read as much as a write, so polling alone keeps
    a written value; ha-luxtronik-shi polls every 30 s by default and
    offers 10–300 s, and restores what it wrote after a controller restart
    only where its restore-after-device-reset option is on
    ([the contributor's answers](https://github.com/tvofi/heatpump_optimizer/pull/3372#issuecomment-6756915104)). A reverted
    set-point is noticed and written again; a reverted heating mode is not
    visible to this integration. No second tool may write the same
    registers: a Luxtronik, for one, then silently discards writes (error 816).
  - Downgrading: a version before this option reads *Return temperature* as
    *Indoor temperature* and writes the planned room temperature to the
    entity. Switch the unit back to *Flow temperature* before downgrading.
- **Power feedback (*Flow* or *Return temperature*, with a heat-pump power
  sensor).** A controller that integrates on target minus inlet keeps
  speeding up for as long as the target sits above the water, and the
  inlet-plus-lift value above rises with the inlet, so the planned level is
  never reached: on the install that reported it, a planned 0.53 kW drew
  1.1–1.6 kW. With **Follow the planned power on the measured draw** on (the
  default), a space-only step below full power holds the heating value at the
  controlled temperature (return on a *Return temperature* unit, supply on a
  *Flow temperature* unit; unread supply turns the loop off) plus an in-memory
  sensor offset plus 1 K per kW the measured draw is under the planned level
  (floored at 10 % above the pump's minimum power, and summed with hot water
  on a split two-leg step), rounded up on the entity's step.
  It goes no lower than 0.3 K below the controlled temperature (plus offset), no
  higher than the ceiling or controller limit, and never to the gate. On a step
  coarser than 0.3 K that rounding asks a pump over its level for no less and
  follows the water up. Name the pump's own *Heating start hysteresis
  (optional)* to stop that: while the draw is over the level the loop then keeps
  its last value as the water rises, up to that hysteresis less 0.5 K past it.
  With none named, or one no larger than the step or 1 K, the value is rounded
  up as described. Keeping a value needs a power meter that reports at least
  every 2 minutes and does not lag: while its reports come further apart the
  value is rounded up, and with a lag the pump may start more often. In the first 3 minutes of a run it
  is rounded up too. A draw at the level or under it gets a higher value after
  8 minutes, or at once when it is over 0.3 kW under, so that a pump is not
  written to each minute. A pump may still draw more than its level on such a
  step, but its set-point does not climb with the water. After a stop on a value
  kept this way the loop keeps none for 24 hours, since the pump stops nearer
  its set-point than it starts.
  A stopped pump asks for the inlet-plus-lift start value for the first 5
  minutes of a run (the controller's start programme), then falls back to the
  open-loop value. A gap longer than 3 minutes starts the run over while
  keeping the offset, which moves by at most 0.3 K per 5 minutes (within
  ±1.5 K) when the draw does not follow the target or the pump stops; a target
  the set-point entity never got, as while it is unavailable, moves nothing. Hot water, both duties, a boost, a defrost, the
  system-identification experiment and full power write the value above
  unchanged and start the loop over. Heating that runs on a step the plan
  books no heating power for keeps the last value a planned level gave. Where the controller cuts a written
  value to its own limits, that cut is taken as the run's limit and no
  repair is raised. Preconditions on the controller:
  - its heating hysteresis is at most the lift (on a Luxtronik, for
    example, 0.5 K, its minimum), or the first write of a run does not start a stopped
    compressor — the same limitation as without the loop;
  - its minimum return target sits below the return during the heating
    season, or the loop cannot wind the compressor down past it. A
    Luxtronik, for example, cuts the set-point to its minimum return target (input 10104
    of its Smart Home Interface, parameter 979) and its return limit (input
    10103, parameter 87), both of which ha-luxtronik-shi publishes as
    sensors ([the contributor's answers](https://github.com/tvofi/heatpump_optimizer/pull/3372#issuecomment-6756915104)).
    Name them as the two optional limit sensors on **Sensors and
    entities** (`space_setpoint_low_limit_entity`,
    `space_setpoint_high_limit_entity`) and the loop stays inside them, so
    no write is cut. A limit sensor is read whatever its age, since a
    setting reports only when it changes; one that is unavailable, not a
    number or outside −20 to 100 °C is left out, and so are both when the
    lower is not below the upper. An upper limit below the lowest heating
    value (the gate plus one step of the set-point entity) is left out
    too: the gate is the value that means off, and no heating step writes
    it. The upper limit caps every heating write; the lower limit bounds the
    running loop and raises the stopped start-hold lift to it without going
    above the open-loop value. Without them the
    two limits are taken from the value the controller reports back after
    a write.
- **For an *Indoor temperature* entity** each of the three is the step's
  planned room temperature, clamped to the entity's range (5 °C as the gate
  where the mode offers no hot-water-only option). An entity whose own
  minimum is above the planned room temperature cannot be an indoor
  set-point, so it is not written at all and a warning is logged: set its
  unit to *Flow temperature*.
- **Space heating steps are heating only.** The cheapest hours to heat the
  house need not be the ones that keep the tank ready for its next hot water
  window, so the pump's own tank thermostat is kept out of them. The
  exception: while the optimizer holds your **disinfection switch** on, a space
  step is *Heating + DHW*, so the planned anti-legionella cycle can run. A
  heating-only mode the optimizer wrote does not stop the next plan from making
  hot water, and the "set-point below the disinfection temperature" notice does
  not fire on the optimizer's own hot water gate (see below).
- **Idle steps leave the mode alone.** The mode on the pump served the duty
  that just finished, whose thermostat the plan has just satisfied, so it is
  the least likely to start anything; *Heating + DHW* would arm both.
- **Tuya or Modbus, the same logic.** The entities decide. The tuya_heat_pump
  mode select offers *DHW (Hot Water)* and *Heating*, so the mode is the gate.
  The GCHV Modbus package's *HP Setting mode* (register 44) offers only Off /
  Cool + DHW / Heat + DHW — no single-duty heating mode either way — so the
  other duty's set-point is the gate: the space set-point (for example *HP
  Occupied heating water setpoint*, register 401) is lowered to the entity's
  minimum (never below 25 °C) on hot-water-only steps, and the DHW set-point
  (*HP DHW normal setpoint*, register 404) to its minimum (never below 30 °C, or the tank temperature plus the pump's start hysteresis if that is lower)
  on space-only steps.
- **A step the plan gives both duties is split**, so the optimizer rather
  than the pump's two thermostats decides which runs: hot water for the
  step's hot-water power over its total power, times 15 minutes, and heating
  for the rest. A share under 5 minutes goes to the other duty for the whole
  step. Hot water runs first, unless the switch from hot water to heating has
  been learned to stop the compressor (see below) and the switch the other
  way has not: then heating runs first. Where the switch into the second duty
  has been learned to stop it and the next step serves that duty too, a second share shorter than 5 minutes plus that
  switch's median measured off time is not split off: the first duty keeps
  the whole step and the other follows in the next one. On a pump with no single-duty mode, each part is *Heating
  + DHW* with the other duty's set-point lowered to its gate. A boost or a
  disinfection cycle keeps *Heating + DHW* for the whole step.
- **Legs have a shortest length.** A hot-water leg shorter than *Shortest
  hot-water leg* is lengthened to it and the step's heating shrinks; a step
  left with under 5 minutes of heating is served as hot water. A heating leg
  shorter than *Shortest heating leg between hot-water legs* with hot water on
  both sides is served as hot water. An idle step keeps the mode before it, so
  a leg counts the idle steps after it. When a re-plan changes the step being
  served, the pump leaves neither a hot-water leg nor a heating leg entered
  from hot water before its shortest length, and enters no duty the plan gives
  less than that duty's shortest leg. A leg the plan made long enough starts
  however late the plan came, and its shortest length then carries it into the
  next step. A limit or an order that leaves the step no hot water ends the leg
  at once: the main fuse, a power limit, an off window, a hand-set plan, or hot
  water blocked or switched off. Heating that is kept on while the plan asks
  for hot water alone is asked for at its lowest level, not at the heating
  ceiling. A boost, a block, a disinfection cycle and a mode the plan does not
  command are never held. The plan prices the heating minutes this moves to hot
  water as heat the house does not get.
  Both default to 10 minutes; 0 turns either off.
- **A switch that stops the compressor is priced.** Some pumps stop the
  compressor when the mode changes between hot water and heating. The
  optimizer counts only some of the switches it writes, among the conditions
  the compressor running, the new duty asking for heat and the plan keeping
  that duty; a stop within 3 minutes of a counted switch counts against its
  direction, and a switch a person's own mode change explains is not
  counted. From the first counted stop the plan charges that switch a share of
  the **Cost of one compressor start**: the stops over the counted switches
  plus 5, so three stops in three switches are charged 3/8 of a start, and
  tries to place hot water where no such switch follows it. Once a direction has
  stopped the compressor on at least half of a weighted 5 or more switches,
  seen on at least two calendar days (a switch weighs half after 14 days), the
  share is the stops over the switches, and it is learned: only then does it
  change the order of a split step (above). For a switch from hot water
  to heating a learned direction also expects the median measured off time as heat not
  delivered in the heating that follows; a switch the other way is priced
  but costs no heat. With the start cost at 0 only that lost heat is planned
  for. The counts per direction are attributes of the
  **Compressor Starts** sensor (`duty_switch_dhw_space_p`, `_n`, `_stopped`,
  `_kept`, `_median_off_s` and so on; `dhw_space` is hot water to heating).
- **The mode goes first when the pump is switched on.** When the on/off switch
  turns the pump on, the step's operating mode is written just before it, so
  the pump does not start on the duty its old mode named. The set-points
  follow as soon as the switch reads on. For its first 45 seconds on, a pump
  may still show the numbers it reports while off. So nothing read then is
  taken as a write the pump refused. The very first write to the space-heating
  set-point waits until the pump shows another number, or those seconds are
  over; the number shown then is the one kept as yours.
- **Rails.** A hot-water-only stretch lasts at most 90 minutes (30 below
  -10 °C outdoors), idle steps after it included, and so does the hot-water
  share of a step planned for both. Then *Heating + DHW*
  returns — unless the room is already at or above the step's planned room
  temperature, when a warm house needs no space heat. A stale plan, comfort
  mode, a system-identification experiment and unloading the integration
  all get the fallback row, the space set-point apart, and an unload after a
  short wait (see below). A boost switch adds its own duty to the plan's
  step: *Boost Space Heating* alone writes *Heating*, *DHW Boost* alone
  writes *DHW (Hot Water)*, and a step that also wants the other duty
  writes *Heating + DHW*. Boost mode writes *Heating + DHW*, and a
  heating set-point rather than the fallback's.
  On a flow or return set-point, *Boost Space Heating* and Boost mode both
  write the set-point entity's own maximum on every step they cover,
  whatever power the plan booked for the step, capped by a heating flow
  ceiling set to anything but its 55 °C default and by the controller's
  maximum set-point, its sensor or the value typed by hand, the lower where both are set. An entity whose maximum it cannot read, or one above
  70 °C (a generic number helper), keeps the planned level instead. A boost
  lasts the length chosen for it (two hours from the switch, up to eight from
  the card) and is not trimmed on the room temperature, so on a
  low-temperature floor heating set the heating flow ceiling to bound it.
- **While Optimizer active is on, the optimizer holds what it wrote.** A
  reading of those three entities that differs from what the optimizer wrote —
  a change made on the pump, in an app, by a schedule, or the pump's own reset —
  is written back at once. To change the pump by hand, turn **Optimizer
  active** off first: from then on nothing is written to the pump, not even
  the fallback row, until you turn it back on — except the space set-point,
  restored once as described next. Readings in the first
  20 seconds after a write are not counted: the tuya_heat_pump integration
  shows the value it sent for about 8 seconds whatever the pump reports.
- **Turning it off restores your space set-point.** Before its first write
  to the space-heating set-point entity, the optimizer reads the value there
  and keeps it, across restarts too. Turning **Optimizer active** off, and
  every unload (a reload after an options change, or a disable), writes that
  value back. Home Assistant stopping or restarting leaves the pump with the
  last values it was sent, and your own value is kept for the next time you turn
  the optimizer off or it unloads. The power switch is the one exception: if the
  optimizer turned it off, it is turned back on. The stop waits at most 10
  seconds for this, and after the restart the first plan decides anew. A switch
  that did not answer stays off until that plan commands it. Before a long planned stop,
  turn **Optimizer active** off first. A value you set on the pump while the
  optimizer is on becomes the one restored, though the optimizer still writes
  over it until you turn it off (outside the entity's own minimum and
  maximum, the nearest value it takes); a value set while it is off is read again
  when it next writes. A reading equal to the optimizer's own last write is
  never taken as yours: after an upgrade from a version without this, the value
  restored is the one the optimizer holds when the plan is not in charge (35 °C
  or the weather curve for a water set-point, the planned room temperature for
  an indoor one), and the optimizer writes the set-point from its first pass.
  Set it on the pump once while the optimizer is on to have your own
  value restored instead.
- **Turning it off hands the rest back too.** Turning **Optimizer active** off,
  and every unload, sets the pump's mode back to heating both circuits and the
  hot-water set-point back to the one you configured, switches the heat pump's
  power switch back on, and returns the circulation pumps, the pump's own
  night-mode switch and its night-mode schedule, the compressor frequency and
  the mixing-valve target to what they read before the optimizer's first write.
  A frequency or valve target that read nothing then is still written, and is
  left as the optimizer set it; a circulation pump that reads neither on nor
  off is not switched at all until it does. Clearing the silent windows hands
  the night-mode switch and schedule back too. An unload waits five minutes
  before it writes the mode, the hot-water set-point and the night mode back: when the integration is set up
  again within them (a reload, or the next start when Home Assistant stops
  inside them), in any mode but Off and with pump duty on control, they stay as the last plan set them until
  the first new plan takes over, so a reload does not switch the pump to
  heating both circuits for the minutes before that plan. Removing or disabling
  the integration writes them back at once, and so does a setup in observe or
  duty off, or one in Off by its first update. Only what the optimizer wrote is written back, once;
  a write-back that fails is tried again every cycle while the optimizer stays
  off. When the plan goes stale and the optimizer stops actuating, the power
  switch, the frequency, the valve target and the space circulation pump are
  handed back the same way.
- **A write the pump does not hold is retried.** If the value written back
  still does not hold, a warning repair notice is raised and the value is sent
  again every 5 minutes; the notice clears on the first write that holds, or
  when *Control* is left. An unavailable mode entity is no reading at all.
- **A pump in cooling is left alone.** While the mode reads *Cooling* or
  *Cooling + DHW*, nothing is written: not the mode, not the set-points, not
  the silent switch, and not the heat pump power switch, which is switched
  neither on nor off, by the plan, a boost or the early cut-off. Cooling is
  your season, so the optimizer never writes a heating mode back over it.
  When the plan or a boost asks for heat while the mode reads cooling, a
  warning repair notice is raised once, and it clears when the mode leaves
  cooling. The power switch is left alone with *Pump duty control* on Observe
  too. So, under every *Pump duty control* setting, are the space circulation
  pump, the mixing valve target and the heat curve displace (the ECL110 topics
  and the heat curve entity). What the optimizer had written to them is handed
  back once when the mode turns to cooling: the pump switched on, the displace
  to 0 or the curve's own value, the valve to the value read before its first
  write; while the [fault hold](#a-pump-that-reports-a-fault) holds, once it
  clears. The one exception is **No cooling circuit** on the Heat pump telemetry
  page: with it on, a cooling mode is written back to heating, and the
  switch-on follows.
- **A pump switched off is left alone.** While the heat pump power switch
  reads off, nothing is compared or written: switched off, a pump can report
  set-points of its own (a Tuya pump reads 25 °C). Once it is on, a reset that
  is still there is written back like any other difference. This covers the
  mode and the set-points, not the power switch: a plan step that runs the
  pump switches it on, and below the frost hold's threshold an idle step
  switches it back on too, including a switch a person turned off while the
  optimizer is active ([Frost hold](how-it-works.md#frost-hold)). Turn the
  optimizer off to keep the pump off.
- **A disinfection cycle writes its own temperature.** While the plan's step
  runs the anti-legionella cycle, or the integration holds the pump's
  disinfection switch on, the hot water set-point written is the disinfection
  temperature, or the everyday set-point where that is higher, on the
  entity's step at or below that temperature, never above 70 °C or the
  entity's maximum: on a 5 °C step a 62 °C cycle writes 60 °C. Because the
  optimizer writes the cycle's temperature itself, the "set-point below the
  disinfection temperature" notice does not fire on any hot water set-point
  the optimizer wrote (a separate notice says when the entity's maximum is
  under the disinfection temperature); it still fires on a value set by anybody else, and,
  with *Control* off, on the pump's own set-point.
- **The pump's start hysteresis, if you name it.** *Hot water start hysteresis*
  (K): the pump starts a charge only once the tank is below its target less
  this, so the plan places no charge on a warmer tank and buys what the hot
  water minimum still needs at a step the pump will start; the step's target is
  the disinfection temperature on a disinfection step and the hot water
  set-point on any other. A charge already under way at the current step is
  kept. A hot water minimum above the start temperature
  cannot be held by such a pump: the plan shows the tank under it and a repair
  notice says so. *Heating start hysteresis* (K): on a flow or return set-point
  the lift over the measured water at the lowest planned level is never below
  it, and a set-point in steps over 0.3 K does not follow the water up when the
  pump draws more than planned. Both are temperature differences (K or °C as they stand, °F scaled, 0 to
  20 K); left empty, nothing changes.
- **Its own mode is not a pump limit.** A mode the optimizer wrote does not
  stop the next plan from heating the house or making hot water, even when the
  pump has not shown it yet or after a restart; one set by anybody else
  does.

**Observe** writes nothing. In *Observe* and *Control* the optimizer keeps a
ledger of the last 24 hours: per 15-minute step, the duty the plan wanted
against what the pump did, and a verdict — *delivered*, *no-rise* (a hot-water
run, read from the operating mode, on a tank that rose less than 0.5 °C from
the step's start to its end), *space-instead*, *dhw-instead*, *idle-instead*,
*not-startable* (a hot-water step left idle on a tank at or above the pump's own start temperature), *device-fault* (a step in which the pump's fault alarm held actuation; the step in which a long fault began keeps its own verdict, because a row is closed when its step ends), *frost-hold*, *incomplete* (the optimizer did not
watch the whole step: Home Assistant restarted, or the step's first or last
reading is more than 2 minutes from its edge), *unmeasured* (sensor label
"Unmeasured") or *baseline* (no plan duty). What the
pump did is read from what the integration already reads: the **power
entity** (running or not), the operating mode (*DHW (Hot Water)*) and the
**tank temperature** (a rise of 0.5 °C over the step counts as hot water).
Without a power entity only hot water can be seen, and other steps are
*unmeasured*; without a tank temperature a hot-water run read from the mode is
*delivered* (and so on a mode select that shows what was written, [above](#a-mode-select-you-built-yourself)); a Heating + DHW run reads as hot water, and a large draw can hide a
tank rise. Each step also records the tank temperature at its start and end,
the minutes the mode read hot water, and, on a step that did something other
than its plan, the power-switch and mode writes made in it with their reason
(the plan, a boost, the early cut-off, a supply hold, a frost hold). The
**Pump Duty Step** sensor shows the last step's verdict, with its record and
today's counts as attributes, so Home Assistant's history keeps every step.
The counts and the steps are also in the diagnostics download under
`pump_duty` → `ledger`. A restart or a reload keeps them (the step running at
the time is lost), and so does a factory reset. Their use is to decide
whether *Control* is worth turning on: the share of *delivered* steps is how
often the pump already does what the plan wanted. *Off* (the default) does
neither.

#### A mode select you built yourself

Some pumps reach Home Assistant with no ready-made mode entity, through
ESPHome or a template, and the **Heat pump operating mode** is a `select`
someone wrote. *Pump duty control* drives it like any other. Four things
decide how well.

- **The words it reads.** The select's options and its state are matched,
  ignoring case, spaces and punctuation, against *Heating + DHW*, *Heating*,
  *DHW (Hot Water)*, *Cooling* and *Cooling + DHW*, and against near spellings
  such as *Hot water*, *Heat + DHW* or the device words `HEATDHW` and
  `COOLDHW`. A select whose options use those words needs nothing else. A
  mode the select does not offer is never written (the table above), and a
  state that matches none of them is read as a pump that can do everything.
- **Space heating through a room thermostat.** A pump whose space heating is
  a `climate` entity taking a room temperature (a zone thermostat) is not
  limited to on and off. Set that entity as the **Space-heating set-point
  entity** on *Sensors and entities*, with **What that set-point entity
  expects** at *Indoor temperature*. At *Control* the optimizer writes the
  step's planned room temperature to it (see *For an Indoor temperature
  entity* above), and the pump's own weather curve sets the water temperature
  from that. Only its target temperature is written, never its HVAC mode, and
  such an entity gives no handle on the water temperature itself.
- **Cooling stays yours.** With **No cooling circuit** off (the default), a
  pump in *Cooling* or *Cooling + DHW* is left alone (*A pump in cooling is
  left alone*, above). Turn it on only on an install with no cooling circuit.
- **A select that shows what was written.** A template select set to
  `optimistic`, in Home Assistant or in ESPHome, shows the option last
  selected, not the mode the pump reports. The optimizer then reads its own
  write back in two places:
  - The ledger above takes a hot-water run from the **Duty under way**
    sensor first: while it reads, *hot water* is a hot-water run and heating,
    defrost or idle is not, whatever the select or the thermostat shows. A
    sensor that is stale, unavailable or reads a word the optimizer does not
    know is not read. Next comes the pump's own hot-water thermostat: a
    `climate` set as the **Heat pump DHW set-point
    entity** that reports what it is doing (*heating*, *idle* or *off*) says
    whether hot water is being made, and one whose mode is *off* says it is
    not, whatever the select shows. With neither reading, a select that Home
    Assistant marks as showing an assumed state (a Home Assistant template
    select set to `optimistic`) is not taken as a sign either way: a
    hot-water step on which the pump ran then closes *unmeasured*, or *no-rise*
    when the **Hot water tank temperature sensor** read the tank at the
    step's start and end and it did not rise, and its minutes are not
    counted as hot-water minutes. Heating and idle steps are scored from
    the select as it shows.
  - An ESPHome select set to `optimistic` is not marked that way, so with no
    duty sensor or hot-water thermostat reading, a hot-water step with the tank missing at
    either end still closes *delivered* whenever the power entity read the
    pump running, whatever the pump made. A tank that rose decides either
    way.
  - Holding what it wrote compares the select with the write, so a mode the
    pump did not take is not written again, and the repair *The heat pump does
    not hold a setting the optimizer wrote* is never raised for the mode. A
    change made on the select itself still shows, and is written back.

  The remedy is a **Duty under way** sensor, a hot-water thermostat that
  reports what it is doing, set as the **Heat pump DHW set-point entity**,
  or a tank sensor that reads at every step's edges. Only the thermostat's set-point is ever written; its
  mode and what it reports are read, never changed.

#### A pump that reports a fault

With a **Fault alarm** entity configured and *Fault hold* on (the default),
an alarm that has been on for 10 minutes suspends actuation until it reads
off: no mode, set-point, silent-switch or night-schedule write, no compressor
frequency, no heat-curve offset on either the MQTT topics or the entity, no
early cut-off, and no switch-off (a switch-on still passes; a switch-off the
plan wanted is written once the alarm clears). The plan keeps being made. A
repair, *The heat pump reports a fault; the plan is suspended*, is raised for
the duration and clears itself. Faults that clear within 10 minutes change
nothing. The alarm is read at any age, so a fault a source reported once and
never again still holds; *unavailable*, *unknown* and a word that is not a
flag neither start a hold nor end one. A stale plan hands nothing back while
the hold lasts (it does once the alarm clears), and an unload under the hold
leaves the pump's mode and hot-water set-point as they are, owed to the next
Off, unload or stale plan. Turning the optimizer Off
ends the hold and hands everything back at once, and turning it On again holds
at once on a fault that is still old. The
diagnostics download shows the latch under `fault_hold`; the heat-curve
displace the diagnostics report under the hold is the one computed, which was
not sent. To switch the pump by hand while it is faulted, turn **Optimizer
active** off first.

### Room thermometers

| Setting | Default | Range | What it means |
|---|---|---|---|
| Room thermometers | none | up to 32 `climate` entities or `temperature` sensors | Optional, one per room. A room thermostat's own room temperature (its `current_temperature`) is read, not its HVAC mode; a temperature sensor's state is read as it is. Three sensors appear once the list is saved: **Room Average Temperature**, the mean over the rooms that read, **Room Temperature Spread**, the warmest room less the coldest, in K, and **Room Separability**, the number of rooms whose own history shows how their calling for heat warms them, apart from every other room. That history keeps each room's temperature, target and share of time calling for heat, every half hour for 14 days, beside the outdoor and floor-return temperatures and the measured power; the sensor's `rooms` attribute gives each room's verdict (`separable` with its heat-loss rate `a_per_h` and calling gain `b_k_per_h`, or why not: `no_action` for a sensor with no calling state, `short_history` under three days, `never_calling` or `always_calling`, `collinear` with the room named in `with`, `no_response`), and `house` whether the power reading follows how many rooms call. Nothing in the plan reads it yet. The history is saved every six hours and when the integration stops, and a factory reset keeps it. A room that is unavailable, older than six hours (times the staleness scale) or outside -30 to 60 °C is left out and listed under the average's `dropped` attribute; it never raises an input problem. With fewer than half the rooms readable, Room Average Temperature and Room Temperature Spread read unknown. The indoor temperature sensor on **Sensors and entities** is still the one the model runs on, and the plan uses the rooms only with the setting below. Clearing the list removes it; a factory reset keeps it, as it keeps every sensor. |
| Let a cold room raise the planned minimum | off | on / off | Off, a room list changes nothing in the plan. On, a room thermostat that reads further below its own target than the house reads below yours raises the minimum temperature the plan holds. Only a `climate` in `heat` or `auto` mode counts: a room switched off or cooling, a plain temperature sensor (it has no target) and a dropped room do not. The raise is the coldest such room's shortfall less the house's own, at most 1 °C, and it never lifts the minimum above your comfort target for that hour — so the plan holds the house at its target while a room is short; raise the target for more. The minimum is not held back below the target, so the plan may store heat above the target, and its warmest planned temperature can be higher than it would be with the setting off. It rises from where the house is now by 0.25 °C an hour, moves only when the rooms ask for 0.2 °C more or less, and drops at once when it yields: in Economy mode, while a window is detected open, while away, on a holiday, while a heating slot is planned by hand, and in two-zone mode (the list does not say which floor a room is on). Heating that only the raise holds is named as such: the plan narrative and the plan's slot reasons say *lifting the floor for a room below its target*, apart from *holding the minimum temperature*. **Room Temperature Spread**'s `lift` attribute shows the size asked for, the room that set it and, when it yielded, to what. |

### Heating system and heat storage

Everything between the heat sources and the emitters. Leave the valve at *No
mixing valve* if you do not have one — the model is already correct for that
case. A **throttling valve** is any mode other than *No mixing valve* — Set by
hand, Read from a sensor or Commanded by the optimizer — where a real valve
exists and limits delivery to the emitters, which is what the hydronic layout
catalog below keys off.

| Setting | Default | Range | What it means |
|---|---|---|---|
| Mixing valve | No mixing valve | No mixing valve · Set by hand · Read from a sensor · Commanded by the optimizer | *Set by hand* is a valve you set yourself and tell the integration about. *Read from a sensor* means it can see the target but not change it. *Commanded* writes the recommended target through the control entity below. |
| Room temperature the mixing circuit holds | 0 °C | 0–30 | This is the indoor temperature, not a water temperature: never enter a flow temperature here. A value above the top of your comfort band raises a repair notice (it can be deliberate, for example slab charging, so nothing is refused or changed). **0 means "use the top of your comfort band"**, which is the recommended setting: the building charges first at no efficiency cost, and the tank takes only the surplus. |
| Valve target sensor | none | a temperature `sensor` or `number`, or an `input_number` | Reads the valve's target instead of using the fixed value above, which takes over while the sensor is missing or unavailable. |
| Valve control entity | none | `number`, `input_number` or `climate` | Required for *Commanded by the optimizer*. Written after each planning cycle, and only when the answer changes. |
| What the control entity expects | Indoor temperature | Indoor temperature / Flow temperature | A declaration, not a write. *Indoor temperature* — a room set-point — is what has always been written, and the safe default. *Flow temperature* is for a valve or heat-pump controller whose set-point is a water temperature, derived from the same flow curve the model already uses for a dumb valve. Choosing *Flow temperature* requires the two-zone model; *Indoor temperature* works with one zone or two. Pointing an indoor target at a flow entity would command roughly 21 °C to something expecting 35–45 °C. |
| Price the supply temperature lift (no mixing valve) | off | on/off | For a plant with **no** mixing valve, where the pump feeds the emitters directly. When on, every plan and cost accounts for the pump working harder to make hotter water: the supply temperature is the model's own weather curve plus the offset learned from the *Supply (flow) water temperature* sensor, if you set one. With that sensor the efficiency health watch also judges the pump at a common water temperature, so a hotter supply is not reported as a failing compressor, and it skips any interval where the sensor has no fresh reading — **so while that sensor is dead the watch does not judge space heating at all**. Readings judged this way keep their own baseline, so switching the option or the sensor on or off starts that baseline afresh rather than comparing unlike numbers. **The learned offset lowers the supply at most 15 K below the modelled curve and raises it at most to a 75 °C supply**; a reading above 75 °C is not learned from. The lift is only charged above a 35 °C supply. Refused together with a throttling valve, whose tank temperature already sets the price. |
| Temperature after the mixing valve (optional) | none | a `sensor`, `number` or `input_number` | Shown behind a throttling valve without a wood furnace (with one, the field is under the wood settings). The water leaving the valve towards the emitters: with the tank sensor and the heat pump's heat or power it shows how much heat the radiators or floor loops really take, so the plan can keep the tank warm enough when a floor is cold. A house with two floors also answers both emitter questions under **Building type and emitters**; without them nothing changes. |
| Buffer tank size | 35 L | 10–1500 | The tank between pump and circuits. It is only planned around as a store when a throttling valve exists and the volume is at least 100 L; below that it holds less than one optimizer step of heat. |
| Maximum buffer tank temperature | 70 °C | 40–90 | A hard ceiling. The tank is never charged above this, however cheap electricity is. On a combi store it holds for both parts, and it has to allow the temperature your hot water takes: see *Combi store* below. |
| Tank room temperature | 20 °C | −10–35 | The average air temperature around the storage tanks: the hot-water tank, the buffer, the wood tank and a combi store alike lose their standing heat to it. Keep 20 °C for tanks indoors. For tanks in an unheated cellar, garage or outbuilding, enter that room's yearly average: a 55 °C tank in a 10 °C cellar loses heat across 45 °C, not the 35 °C an indoor tank does. A learned cooling rate is kept as it is when you change this. |
| Buffer room temperature sensor | — | — | Optional. A temperature sensor in the air around the buffer tank, for a buffer outdoors or in an unheated space where a yearly average misprices its standing loss in every season. When set, its live reading takes the place of the tank room temperature for the buffer, and for both parts of a combi store; a separate hot-water tank and the wood tank keep the number. While the sensor is unavailable, stale (no report for 6 hours) or reads outside −70–70 °C, the number is used. |
| Combi store (shared tank for heating and hot water) | Two separate tanks | select | For one tank of heating water that serves both heating and hot water: a multifunction or hygiene store, a tank-in-tank, or a fresh-water station on the buffer. It is planned as two parts, hot water on top and heating water below. *Buffer tank size* and *Hot water tank size* are together the whole tank: enter half in each if you do not know. Choose whether the water at the top is clearly warmer than at the bottom, usually by more than 10 degrees. **Yes** (`layered`): a hot-water charge warms the upper part only. **No clear difference** (`uniform`): 70 % of a hot-water charge warms the lower part. **Tank in tank** (`tank_in_tank`): a smaller hot-water tank inside the larger one, charged like the first. A combi tank set up before this question existed is stored as `unasked` and planned as `layered` until you answer the notice under Repairs. The page refuses a combi store that cannot work: it needs a throttling mixing valve, at least 100 L in its two parts together, hot water turned on and no wood coil heating the hot water. It also refuses a save that leaves *Maximum buffer tank temperature* further below what the hot water takes, which is *Highest tank temperature to charge to*, or more where *Hot water temperature you need* does, and the message names that temperature. The hot-water pages and the pre-fill apply the same rule. A store that already stands so can still save its other settings. If the store is held too cool for the tap, by that maximum or by *Heat pump maximum outlet temperature*, the pages say so and name both temperatures. |
| How the tank makes hot water | Internal coil | Internal coil / Tank-in-tank / Fresh-water station / Custom | Changing it fills in the two numbers below (coil 0.85 and 30 L, tank-in-tank 0.95 and 150 L, station 0.75 and 0 L); edit them afterwards, or choose Custom. A multifunction store with a 40 L coil is Internal coil with 40 L. |
| Exchanger effectiveness | 0.85 | 0.1–1 | (tap − cold inlet) / (tank − cold inlet) at your usual draw flow. It moves the tank temperature a tap minimum needs (45 °C at the tap from a 10 °C inlet needs 51.2 °C in the tank at 0.85); the legionella target stays a tank temperature. A station's effectiveness falls with flow (one table: 0.88 at 16 L/min, 0.58 at 38 L/min), so read it at your typical flow; manufacturers recommend at most 60 °C on the primary side. **To measure yours:** charge the tank, then let hot water run at full flow for a few minutes with a thermometer in the stream, until the tap temperature stops changing; read the tank sensor the optimizer uses at the same moment (the ratio belongs to that sensor, wherever it sits in the tank); then let the cold tap run until it settles and enter that reading as *Cold water inlet temperature* (Hot water tank and inlet), or fit a sensor on the cold pipe and set *Cold water inlet sensor*. Divide as above. Do this with a fully charged tank: when the tank is warmer at the top than at the sensor, as after a few showers, the same install read 1.10–1.15 against 0.96 when full. Read the tap value in the stream, not on the pipe, and a hot tank (50 °C and up) gives a larger difference to divide by and so a steadier result than a cool one. |
| Drinking water held inside the tank | 30 L | 0–500 | The coil's content or the inner tank (about 100–250 L); 0 for a station. It adds to the store's heat capacity. |
| Run the legionella cycle anyway | off | on/off | With 3 L or less of drinking water in the tank there is none standing to disinfect, so the cycle defaults off there; this forces it on. Whether a tank this small needs the cycle follows local guidance; ask your installer. |
| Wood furnace | off, unless a wood tank, coil or flue sensor or external-heat detection is already set | on/off | Off hides the wood probes, tank volume, wood coil toggle, external-heat detection and the four fuel-price fields below; stored values are kept. A lone 500 L tank volume does not turn this on. |
| Temperature after the mixing valve (optional) | none | a `sensor`, `number` or `input_number` | With the tank sensors, this says how much of the heating a fire is covering right now, so electric heat can stand down by that much instead of all-or-nothing. |
| Wood tank top sensor | none | a `sensor`, `number` or `input_number` | Either wood tank sensor, top or bottom, switches the two-tank model on behind a throttling valve with two zones. Together with the bottom sensor it says how much a fire has left: a hot top over a cold bottom means the charge is nearly spent. |
| Wood tank bottom sensor | none | a `sensor`, `number` or `input_number` | With the top sensor the two are averaged for the remaining-energy estimate; the top alone is read as 5 °C colder than it shows, and the bottom alone gives no estimate. |
| Wood tank volume | 500 L | 50–3000, 50 steps | Bounds how much free heat a fire can still deliver. The Quick setup question **Wood buffer tank** answers this with one toggle. |
| Hot water refilled through the wood tank | off | on/off | The hot water tank's cold inlet passes through a coil in the wood tank, so refill water arrives preheated. Only takes effect when the wood tank is modelled as its own store. |
| Detect a wood furnace or other heat source | off | on/off | Watches the hot-water and buffer tanks for warming the heat pump cannot explain: rising while the heat pump power meter or the compressor-frequency sensor shows the compressor off, or faster than the pump could deliver. With neither sensor, only the second counts, because the heat pump may be running on its own. While a source is believed active, planned electric hot water is held back — paying to heat water already being heated for free is the most expensive mistake available. Two consecutive confirming samples are needed before it acts. |
| Stove or flue sensor (optional) | none | a `sensor`, `binary_sensor`, `switch` or `input_boolean` | A flue thermostat or stove switch you already have. Trusted over the automatic detection in both directions — it can say a fire is lit, and it can say one is not. A switch stays trusted until you change it; a temperature probe is trusted for an hour after its last report, so one stuck reading hot on a flat battery cannot hold heating back forever. A number is read by its unit: a temperature means a fire above 30 °C; a power sensor (W or kW) means one above 100 W, so a boiler's standby draw reads off; a number with no unit reads 1 as on and is otherwise taken as a flue temperature, so a power sensor must carry its unit. |
| Temperature rise that counts as evidence | 1.5 °C/h | 0.5–10 | The tank-warming rate above which something is judged to be heating the tank, with the compressor off or faster than the pump could deliver. Below it, sensor quantisation and thermosiphon drift dominate. Raise it if normal operation triggers detection. |
| How long to keep assuming it after it stops | 90 min | 15–360, 15 steps | After the evidence fades, the assumption decays over this window rather than clearing — re-planning a full charge the instant a fire burns down is the wrong move. A sensed wood tank can shorten the window, never extend it. |
| Wood type | Mixed | Birch · Pine · Mixed | The billed species. Used with packing and the price below to get a SEK/kWh figure for the cheaper-than-pump sensor. |
| Packing | Packed (stacked) | Packed (stacked) · Loose (dumped) | Packed is stacked (travad); loose is dumped (stjälpt) and billed at 0.60 of packed. |
| Price per cubic metre | none | 0–10 000, scaled up for a small-unit currency | What you pay per billed cubic metre. **Empty keeps the cheaper-than-pump sensor unavailable — there is no silent default.** |
| Furnace efficiency | 75 % | 10–95 | Share of the wood's energy that reaches the tank. |
| Light the furnace this long before a cheaper window | 60 min | 0–240, 15 steps | How far ahead of today's first cheaper window the recommended lighting window opens: a batch boiler spends roughly half an hour to an hour going from kindling to a full burn with its water hot enough for the load valve to charge the tank. The window closes as the cheaper window opens, and never opens before now. |
| Heating circulation pump switch | none | `switch` / `input_boolean` | Paused in slots that are provably idle and warm. Behind a mixing valve with a buffer tank of 100 litres or more, whose volume you have entered and which does not also make your hot water, it is also paused while the rooms are warm, even when heat is planned: from the top of your comfort band until any room is back at the day's highest target, so the heat stays in the tank. A tank that a fire or another outside source heats ends that pause within 3 °C of its maximum (above 67 °C by default). It always runs when it is freezing outside, or when any room is within 0.3 °C of the floor the plan currently holds (your minimum, or a lower away or holiday setback while one applies). With zone groups, or with a wood tank in any layout but two tanks with a 4-way valve, it is only paused in idle slots. Use a relay that switches on again after a power cut. |
| Upper floor fan convectors: running | none | on/off entity | Shown once that floor lists fan convectors. While it reads off, the heat of those emitters is not used for learning; the plan still counts on the fans, since many start only on warm water. Unread or not picked, the fans count as running. |
| Lower floor fan convectors: running | none | on/off entity | As above, for the lower floor and a one-zone house. |

The wood probes, tank volume, wood coil toggle, external-heat detection group
and four fuel-price fields render only while **Wood furnace** is on. The
*Wood Cheaper Than Heat Pump* sensor stays unavailable until the furnace is
on, a wood-tank probe is set, external-heat detection or the DHW wood coil
is on, type and packing are set, the billed price is greater than 0, and
efficiency is between 10 and 95. A usable wood tank alone is not enough.
While it is available it also carries today's cheaper windows — each run of
planned heat-pump steps whose heat costs more than wood's, as `start` and
`end` in the `cheaper_windows` attribute — and the recommended lighting
window ahead of the first of them in `lighting_start` and `lighting_end`.
Both are empty on a day with no cheaper window. The
[wood notification blueprint](automations.md#blueprints) sends them to a phone.

**Second heat source (boiler).** For a boiler, pellet stove or district-heat exchanger in series on the heating
flow after the buffer tank. The plan then buys heat from the heat pump only
where that heat is cheaper than the source's, and leaves the rest to the
source. The integration never switches the source: it plans the pump, and the
source tops the flow up as it does today. The settings below render once the
first is on and saved.

| Setting | Default | Range | What it does |
|---|---|---|---|
| A priced second heat source heats the house | off | on/off | Refused, with its own message, without a throttling mixing valve, with the floor slab fed straight from the tank, on the two-tank layout, with a shunt on the slab circuit, and together with the wood furnace: the source's heat is modelled on one tank behind a valve only. A stored source that a later change refuses plans nothing. Turning it on adds the *Second Heat Source* and *Manual Control* switches. |
| Its cost per kWh of heat | none | 0–10 per kWh, in your price currency | The fuel price per kWh of heat delivered, the source's efficiency included: oil at 15 per litre, about 10 kWh per litre and 90 % efficiency is 15 / (10 × 0.9) ≈ 1.67 per kWh. With neither this nor a fresh cost entity, the source is not planned. |
| Cost entity (optional) | none | a `sensor` or `input_number` | Wins over the number above while fresh: a sensor that re-reports its value goes stale 26 hours after its last report, and the number then prices the source; a helper that reports only when the price changes stays in force however long it holds. |
| Season switch (optional) | none | a `binary_sensor`, `switch` or `input_boolean` | On means the source is enabled for the season, not that the burner is firing; how long it has held its state does not matter. Not set means always available. Off, unavailable or unknown means not available, and the plan is the heat pump's alone. |
| Its most heat output | 0 kW | 0–100 kW | 0 means the source covers any demand. |
| Temperature it holds its section at | 0 °C | 0–90 °C | 0: the source only tops the flow up to the heating curve. Set it when the source keeps its part of the circuit at a fixed temperature; the pump's share then falls at the same tank temperature. A source that heats the whole tank leaves the pump nothing to plan. |
| Emitters' design flow-to-return spread | 5 K | 2–30 K | Flow minus return at the design point: about 5 K for floor heating, 10 K for radiators. It sets how much of the emitters' heat the tank can supply before the source lifts the rest. |
| It makes the hot water | off | on/off | On when the source, not the heat pump, heats the hot water while it is available. |

The source is not an external heat source: do not map the boiler as the stove
or flue sensor above, which would read its heat as free. While the source
may be heating unmodelled (manual control on, or the season switch unknown)
and while it delivers heat, the learners that read the house's response
hold their values, so on a house the boiler heats most of the winter they
learn only in the hours the heat pump carries alone. Under cooling the source
is not planned.

**Room heat sources.** Up to two heat sources that warm room air directly outside the hydronic loop — a masonry or soapstone heater, wood stove, fireplace, air-to-air heat pump or electric panel. Stored kinds integrate firing heat and exponentially decay over time (pre-filled defaults: masonry `10 h` decay / `30 kWh` / `2 h` burn / `0.08 kW/°C`, stove `1.5 h` / `8 kWh` / `1.5 h`, fireplace `0.5 h` / `5 kWh` / `1.5 h`, other stored `4 h` / `15 kWh` / `1.5 h`), bounded to `80 %` of remaining stored heat and at most the shorter of `3` time constants or `24 h` (saved across restarts with decay). Instantaneous kinds (`air-to-air` factor `3.0` / `2.0 kW`, `electric-panel` or `other-instant` factor `1.0` / `1.0 kW`) project at most `1 h` ahead from the power meter or rated output. A room source never heats hot water, projects `0 kW` under cooling, and pauses learning as `room_source_unmodelled` if its numeric sensor goes stale past `60 min` or an on/off flag stays on past `12 h`. While a healthy release runs, the house and lower-floor heat-loss learners and lead-time accuracy continue folding using the modelled room heat; occupancy internal-gains learning folds only while all releasing slots are power-metered; heat-curve bias learning and active system identification stand down and hold their last values until release ends, because neither model has a room-heat term. A stored source can learn two of its own numbers when you leave them empty: the surface heat-release coefficient, on a slot with a surface sensor and no firing sensor, from the part of the house's temperature error that rises and falls with the surface excess (about a week of daily firings settles it); and the decay time constant, on a slot with both a surface sensor and a firing sensor, from how fast the surface cools while the flag is off. With a firing sensor the coefficient is not learned: the firing energy then fixes how much heat the model releases, so the house's response says nothing about the coefficient. An entered value is always used as given, and the learned values are saved across restarts. Picking a kind for a slot set to None stores its preset in each field you left empty, and keeps a value you typed in the same save. Changing the kind of a slot already in use writes the new kind's preset over all of its numbers, a value typed in that same save included, so enter your own numbers in a later save. Empty either of those two fields and save again to have it learned; an emptied field of another number falls back to the kind's preset. Because the savings baseline excludes room-source heat (matching the wood furnace reference rule), the reported saving includes the heat-pump electricity displaced by the stove, fireplace or panel rather than isolating optimiser-only scheduling gains.

| Setting | Default | Range | What it does |
|---|---|---|---|
| Room heat source A | None (off) | None · Masonry · Stove · Fireplace · Other stored · Air-to-air · Electric panel · Other instant | Picks slot A's kind and reveals its fields once selected. Pre-fills slot numbers from the chosen kind. |
| Source A heated zone | Both floors | Both floors · Upper floor · Lower floor | Assigns slot A's release to a zone in two-zone houses; ignored on single-zone layouts. |
| Source A surface temperature sensor (optional) | none | `sensor` (`temperature`) | Reads a masonry or stove surface probe to estimate stored heat and track releases. |
| Source A electrical power sensor (optional) | none | `sensor` (`power`) | Reads power draw of an air-to-air unit or panel; multiplied by the factor below as measured heat. |
| Source A firing or on/off sensor (optional) | none | `binary_sensor`, `switch`, `input_boolean` or `sensor` | Signals an active fire or run; trusted for up to `12 h` continuously before failing closed. |
| Source A surface heat-release coefficient | preset default, learned when empty | 0–2.0 kW/°C | Converts surface-to-room temperature excess into thermal output (`kW`). Left empty on a slot with a surface sensor and no firing sensor, it is learned from the house's response. |
| Source A typical firing energy | preset default | 0.5–200 kWh | Typical batch heat energy added per firing when using a flag or core-lead compensation. |
| Source A burn duration | preset default | 0.1–12 h | Typical combustion length of one firing batch while the flag stays on. |
| Source A decay time constant | preset default, learned when empty | 0.1–48 h | Stored-heat decay constant `tau` (`10 h` for masonry, `1.5 h` for stove, `0.5 h` for fireplace). Left empty on a slot with both a surface and a firing sensor, it is learned from the surface's cooling while the flag is off. |
| Source A COP or heat multiplier | preset default | 0.1–10 | Multiplies measured electrical power (`3.0` for air-to-air, `1.0` for resistance panels). |
| Source A rated heat output | preset default | 0–50 kW | Heat output while on without a power sensor, and step ceiling on stored releases. |
| Room heat source B | None (off) | Same kinds as slot A | Independent second room-side heat source slot. |
| Source B heated zone | Both floors | Both floors · Upper floor · Lower floor | Assigns slot B's release in two-zone houses. |
| Source B surface temperature sensor (optional) | none | `sensor` (`temperature`) | Surface temperature probe for slot B. |
| Source B electrical power sensor (optional) | none | `sensor` (`power`) | Electrical power meter for slot B. |
| Source B firing or on/off sensor (optional) | none | `binary_sensor`, `switch`, `input_boolean` or `sensor` | Firing or run switch for slot B. |
| Source B surface heat-release coefficient | preset default, learned when empty | 0–2.0 kW/°C | Surface heat-release coefficient for slot B. |
| Source B typical firing energy | preset default | 0.5–200 kWh | Typical firing batch energy for slot B. |
| Source B burn duration | preset default | 0.1–12 h | Typical burn duration for slot B. |
| Source B decay time constant | preset default, learned when empty | 0.1–48 h | Exponential decay time constant for slot B. |
| Source B COP or heat multiplier | preset default | 0.1–10 | Power multiplier for slot B. |
| Source B rated heat output | preset default | 0–50 kW | Rated output for slot B. |

### Building type and emitters

The same six questions as the setup questionnaire, plus the structural
properties the preset does not derive — so a hand-set window area survives
turning the preset on.

| Setting | Default | Range | What it means |
|---|---|---|---|
| Upper floor: what gives off the heat | none | Radiators · Floor heating · Fan convectors, any number | For a floor with more than one kind of emitter, or with fan convectors. With none picked, the floor's one answer applies. Floor heating is in both this list and that answer, or in neither. With one kind picked, the per-zone emitter learner starts at the nameplate figure the plan uses and adapts the floor's strength from the store balance and daily zone use, each sample by the evidence it carries; a floor with several kinds stays at its nameplate. |
| Lower floor: what gives off the heat | none | Radiators · Floor heating · Fan convectors, any number | The same for the lower floor, and for a one-zone house. |
| Upper floor radiators: total output at 75/65/20 °C | none | 0–1000 kW | The sum of the radiators' rated output. Their heat grows faster than the water's temperature (the power 1.3), which the plan counts on once the house's own tank has shown how strong the emitters are. Empty: worked out from the heat loss. |
| Lower floor radiators: total output at 75/65/20 °C | none | 0–1000 kW | As above, for the lower floor. |
| Upper floor: heated floor area | none | 0–1000 m² | The area with heating pipes in it, counted at 0.010 kW/K per m². Empty: worked out from the heat loss. |
| Lower floor: heated floor area | none | 0–1000 m² | As above, for the lower floor. |
| Upper floor fan convectors: total output at 75/65/20 °C | none | 0–1000 kW | The sum of the fan convectors' rated output. A fan that stands still is read as running unless its entity is picked under *Heating system and heat storage*. |
| Lower floor fan convectors: total output at 75/65/20 °C | none | 0–1000 kW | As above, for the lower floor. |
| Derive thermal values from the building type | off | on/off | While this is on, **every save of this page** recalculates the ten derived values on *Thermal model (expert)* from your answers below and overwrites whatever is there. It never runs at any other time. Changing one of those values to a different number on *Thermal model (expert)* switches this back off, so your own number stays; re-saving *Thermal model (expert)* unchanged does not. |
| The six questionnaire fields | as setup | see setup step 5 | Identical questions and choices; one field list serves both flows. |
| Window area facing the sun | 10 m² | 0.01–50 | Glazing that gets direct sun. Not derived by the preset. When solar aperture learning is on, changing it restarts the learned solar factor. |
| How much sunlight the windows let through | 0.7 | 0.1–1.0 | The glazing's solar heat gain coefficient. When solar aperture learning is on, changing it restarts the learned solar factor. |
| Wind sensitivity | 0.03 | 0.0–0.5 | As setup step 7. |
| Rain sensitivity | 1.15 | 1.0–1.5 | As setup step 7. |

### Thermal model (expert)

The raw single-zone numbers, otherwise only asked at setup. **A number
left empty keeps its current value and is never saved.** The COP map is the
exception: empty its field and save, and the map is removed. Buffer tank size
lives on *Heating system and heat storage*; window area and the glazing
coefficient live on *Building type and emitters*; the two-zone switch and
the per-floor numbers live on **Two-zone model**.

| Setting | Default | Range | What it means |
|---|---|---|---|
| House thermal mass | the setup value | 0.5–80 kWh/°C | Heat stored per degree by the room air, furnishings and light fabric. Not shown while the two-zone model is on, which uses each zone's own mass instead. |
| Heat loss coefficient | the setup value | 0.01–1.0 kW/°C | Heat lost per degree of indoor-outdoor difference. Not shown while the two-zone model is on, which uses each zone's own heat loss instead. Changing it re-anchors the learned heat-loss factor by collected evidence, here and in `set_thermal_parameters`. |
| Slab floor thermal mass | the setup value | 0.1–60 kWh/°C | Heat stored per degree by the slab or the radiator circuit. |
| Slab-to-room heat transfer | the setup value | 0.02–5.0 kW/°C | How fast that store gives its heat to the room. |
| Heat pump nominal COP | the setup value | 1.5–6.0 | Units of heat per unit of electricity under normal conditions. Without a COP map, changing it restarts the learned COP factor. |
| Heat pump max power | the setup value | 1–20 kW | Electrical input at full output. |
| Heat pump min power | the setup value | 0–10 kW | The lowest input the pump can hold without cycling. |
| Heat pump maximum outlet temperature | empty | 40–85 °C | The hottest water the pump delivers. Leave it empty if you do not know it. When set, a hot-water charge slows as the tank nears this temperature and stops there, in the plan and in every refresh, and the pump charges a buffer tank behind a mixing valve no hotter. |
| Compressor runs below min power | Automatic | Automatic, No: on/off, Yes: modulating | **No: on/off** plans every step at 0 or between min and max power, hot water and space heating together. **Yes: modulating** plans a level below min power as an average the pump reaches by running part of the step. **Automatic** counts a power switch plus a setpoint with no frequency entity as on/off, anything else as modulating. |
| Heat pump COP loss at max power | zero (no loss) | 0–0.5 | The share of efficiency lost running at max power rather than at min power, as a fraction (0.1 = 10 %). Larger heat flows need larger temperature differences across the heat exchangers, so the compressor's COP falls with its power; the model prices that as a linear fall across the modulation band, on the space-heating and the hot-water schedules alike. 0 leaves power out of the COP entirely, which is the default because no install without a heat meter can measure the slope; typical air-to-water units lose 0.05 to 0.15. The value must stay below band / (band + max power), band being max minus min power (0.44 for a 1–5 kW pump, about 0.167 for a 4–5 kW one): at or above it more power would deliver less heat at the top of the band, so this page refuses it and a stored one is read as 0. |
| Heat pump performance map (COP) | empty (off) | 2–16 outdoor × 2–16 supply points | Your heat pump's own COP figures, which replace the nominal COP curve. See [Performance map](#performance-map) below. |
| The map's values include defrost | on | on/off | On when the figures already carry defrost losses; then the learned defrost loss is not applied on top of the map. |
| Learn the COP correction from measurements | on | on/off | Off: nothing is learned, and the plan prices the map, or the nominal COP, at the configured COP scale. Turning it back on starts the correction again from the configured value. |

**Changing a derived value turns the derivation off.** These fields are what
*Building type and emitters* works out from the questionnaire. If that switch
stayed on, the next save of that page would take your edit back — so changing
any of them to a different value switches it off instead, and the page says so
while it is still armed. Only a real change counts: pressing Submit without
touching anything, re-typing a value that was already there, or editing a
field the questionnaire does not own all leave it on.

**A stored value outside a field's normal range widens that field rather than
blocking the page.** The ranges cover the physics of a 40–400 m² building; a
20 m² cabin or a 1000 m² block can derive something outside them. The one
field holding such a value stretches to show it and is flagged with a
warning; every other field keeps its normal limits.

#### Performance map

Without a map, COP is priced from the nominal COP: a straight line in outdoor
temperature, with a Carnot correction for supply temperatures above 35 °C.
A performance map replaces both with the figures from your heat pump's data
sheet (EN 14511 tables) or from your own measurements. The learned COP
correction still multiplies the map, and the price never falls below 1.0,
the electric heater's own figure.

Enter the map as text. The first line lists the outdoor temperatures in °C.
Each following line starts with a supply temperature in °C, followed by one
COP for each outdoor temperature. Spaces, tabs or semicolons separate the
numbers, a decimal comma works as well as a point, and a line starting with
`#` is ignored. For example, an air-to-water unit rated at four outdoor and
three supply temperatures:

```
# outdoor:  -15   -7    2    7
-15 -7 2 7
35  2.3  2.8  3.4  4.1
45  1.9  2.3  2.8  3.4
55  1.6  1.9  2.3  2.7
```

Both axes must increase, outdoor between -40 and 40 °C, supply between 20 and
80 °C, and every COP between 1.0 and 10.0 and no higher than physics allows
between its supply and outdoor temperature (the Carnot limit). A map whose hottest
row has a higher COP than its coolest in every column is upside down. The page
refuses a map that breaks any of these and names the problem. Between the points
the COP is interpolated in both directions (bilinear), and no figure, the learned
scale included, is ever above the Carnot limit.

Outside the map:

- **Colder or warmer than the outdoor range**, the COP at the nearest edge is
  held, up to the Carnot limit. In deep cold that is optimistic, so include your design outdoor
  temperature in the map.
- **Above the highest supply temperature**, as a hot-water tank often is, the
  top row's COP is reduced by the Carnot ratio of the two supply temperatures,
  taken at 7 °C outdoor.
- **Below the lowest supply temperature**, the lowest row is used. A tank
  colder than 35 °C is priced at 35 °C, because the store is not the
  condenser's flow and earns no boost; a direct system whose heat curve calls
  for less than 35 °C reads the map's own lower rows.

**The defrost switch.** EN 14511 figures in the frosting band and measured
figures both include defrost losses, so the switch defaults to on, and the
derate learned from defrost cycles is then not applied on top. Turn it off for
a steady-state table; the learned derate then multiplies the map in the
frosting band as it multiplies the nominal curve.

**Changing the map restarts the learned COP correction.** The correction is a
ratio to the curve it was learned against. Adding, editing or clearing the
map, or flipping the defrost switch, starts it again from the configured
value with no samples; it then re-learns from your meter as it did at
install. While a map is in force, diagnostics show `cop_basis: map`
beside the learned correction.

#### COP sensor

A COP sensor is an alternative to letting the optimizer work out the COP from
its meters, for when you already have a better figure, such as a helper that
divides a calibrated heat meter's reading by a power meter's. Set it on the
*Power and solar sensors* page. It needs the heat pump power meter or a heat
energy meter beside it, which the page checks.

- **It answers alone.** With a COP sensor set, the learned COP correction and
  the COP health watch read the sensor, ahead of any heat meter, thermal power
  meter or water flow sensor. Those keep every other use (the heat-loss
  learners, the capacity envelope). An interval where the sensor gives no
  reading, or one outside 0.5 to 10 (an idle pump's 0, a start-up spike), is
  skipped and never filled in from another source.
- **With a heat energy meter**, the correction is learned once per meter span,
  from the sensor's readings over the span weighted by the electricity of each
  cycle: the power meter's reading over the cycle, else the energy meter's
  step. That is the sensor's own heat over the span's electricity.
- **It must be instantaneous.** A daily or cumulative COP lags the intervals
  it is compared with and teaches the correction the wrong thing.
- **Turning off learning.** *Learn the COP correction from measurements* on
  the thermal model page stops the correction altogether, for example when a
  measured performance map is the better figure. The plan then prices the map,
  or the nominal COP, at the configured COP scale, and the Health tab says the
  learning is off.

### Two-zone model

| Setting | Default | Range | What it means |
|---|---|---|---|
| Two-zone model | Automatic | Automatic · On · Off | *Automatic* means two-zone as soon as any zone value has ever been saved — which can only ever turn it on. **Off is the only way back to single-zone**, because values written during setup live where the options flow cannot erase them. *On* forces two-zone using the values below or their defaults. |
| Upper floor thermal mass | the setup value | 0.25–60 kWh/°C | Heat stored in the upper zone. |
| Lower floor thermal mass | the setup value | 0.25–60 kWh/°C | Heat stored in the lower zone. |
| Upper floor heat loss | the setup value | 0.001–1.0 kW/°C | The upper zone's own loss coefficient. Changing it re-anchors the learned heat-loss factor and zone ratio by collected evidence. |
| Lower floor heat loss | the setup value | 0.001–1.0 kW/°C | The lower zone's own loss coefficient. Changing it re-anchors the learned heat-loss factor and zone ratio by collected evidence. |
| Inter-zone heat transfer (kW/°C) | see setup | kW/°C | How fast heat moves between the two floors. |
| Share of heat going to radiators | see setup | 0–1 | Share of heat delivered through radiators rather than the slab. |
| Upper floor area ratio | see setup | 0.1–0.9 | Splits the solar gain between the floors. |
| Solar orientation factor | the setup value | 0.0–1.0 | How well the glazing faces the sun over a day. When solar aperture learning is on, changing it restarts the learned solar factor. |

### Zone groups

*Heating system & building → Thermal model & zones (expert) → Zone groups.* For a
house that one zone or two floors describe badly: a warm bathroom, an annex, a
store room. The full setup wizard opens the same editor when you tick **Set up
more than two zones** on its zone page.

Choose **Add a zone**, describe it, and repeat. Nothing is stored until you
choose **Save the zones**.

| Zone field | Range | What it means |
|---|---|---|
| Name | up to 40 characters | Your own name for the zone. |
| Room thermometers in this zone | from *Room thermometers* | A thermometer can be in one zone only. |
| What heats it | radiators or fan coils, underfloor heating, no emitter | Choose **No emitter** for a room that only gets warmth from the rooms around it. |
| Floor area | 1–1000 m² | Only the proportions between the zones count. |
| Heat loss compared with the rest of the house | 0.1–5, default 1 | Per square metre. 1.5 suits a corner room with large windows. |
| Target by day, target at night | 5–28 °C, or empty | Empty by day follows the house; empty at night keeps the day target. The night target can be no higher than the day target. |

A zone with no emitter must have its own day target. The only way to warm such a
room is to overheat the rooms around it, so holding it at the house's target
would do exactly that.
Give it the temperature it needs at least: it may get as warm as your house's own
highest temperature, and nothing is spent on cooling it.

A zone stores only what you answer here. Everything else follows the house and
needs no new save: a changed comfort band, heat storage, slab, heat exchange
between zones, layout, mixing valve or wood tank reaches the stored zones at once.
The heat storage and slab are divided by floor area. A zone with its own target may
move as far below and above it as your house may below its night target and above
its day target.

While zones are stored they replace the one-zone or two-zone choice, which is
then hidden on *Two-zone model*. **Remove all zones** brings it back, with its
earlier settings.

The AI setup assistant in the options can propose zones once room thermometers
are configured. The prompt gives it your rooms and zones as numbers, never their
names or entity ids, so tell it yourself which room is which. You approve or
refuse the proposed zones as a whole on the review page.

### Hot water tank and inlet

Tank size, daily draw, inlet water, heavy hot water days and the disinfection extras. The
**Comfort & hot water → Hot water** page is the schedule and the hold temperatures.

| Setting | Default | Range | What it means |
|---|---|---|---|
| Hot water tank size | 200 L | 50–1500 | A larger tank stores more cheap electricity and can skip more expensive hours. Changing it restarts the learned tank heat loss from the configured rate. |
| Hot water used per day | 150 L/day | 50–1500 | Roughly your household's daily draw. Used to size what to store before each period. |
| Tank heat loss (learned) | 0.3 °C/h | 0.05–3.0 | Standby cooling at 45 °C in a 20 °C room. A starting point only: the real rate is measured and refined. Changing it restarts the learning from the new value. |
| Cold water inlet temperature | 10.0 °C | 2–25 | Yearly average temperature of the water refilling the tank. Change it only if you have measured yours. |
| Seasonal inlet swing | 0.0 °C | 0–8 | How far the incoming water swings around that average over the year. 0 treats it as constant. |
| Cold water inlet sensor | none | a temperature sensor | When set, its live reading replaces the model above. |
| Greywater heat recovery effectiveness | 0.0 | 0–0.9, 0.05 steps | The fraction of drain heat a drain-water recovery unit returns. 0 means none installed. |
| Learn heavy-day hot water targets | off | on/off | Makes the tank ready for a heavy day rather than an average one. Needs a tank sensor, configured time frames, and a couple of weeks of evidence. |
| Credit disinfection from any heat source | off | on/off | A wood boiler, solar coil or immersion heater that gets the tank to the anti-legionella temperature counts as a completed cycle either way. Off, it counts the moment the tank is within 1 °C of that temperature; on, only after the tank has spent 20 minutes within 0.5 °C of it, so a short peak credits nothing. |
| Let the anti-legionella cycle pick a cheap day | off | on/off | Allows the cycle to run on any day after the earliest re-run (default 5 days; with a 14-day interval, up to 9 days early) when electricity is unusually cheap. The deadline is still always honoured. |
| Earliest anti-legionella re-run | 5 days | 1–14 | A floor on how close together cycles may run, however cheap the day. |
| Pump's disinfection switch | none | `switch` / `input_boolean` | A switch or helper that starts the heat pump's own anti-legionella program. Observe only reads the switch; its state is kept in coordinator data rather than published as a hot-water sensor attribute. |
| Disinfection switch mode | observe | observe / control | **Observe** reads the switch and never writes it. **Control** turns it on when the plan's anti-legionella boost starts and off when that boost ends — including when the boost is cut off after 12 hours or disinfection is switched off mid-cycle. It never turns the switch on while the pump's mode makes no hot water, read on the same update rather than from the last plan. It only turns off a switch it turned on itself: a switch that was already on when the cycle began is left alone. A switch the optimizer has read as on during a cycle, and that then goes off by itself, is not turned on again in that cycle: the cycle goes on asking for hot water without the pump's program, and the next cycle may turn it on again. **One limit:** if you turn the switch on by hand while a cycle the optimizer started is running, it is turned off when that cycle ends, because the two cannot be told apart. What the optimizer turned on is remembered across restarts and turned off again from the switch's real state — after a restart or reload mid-cycle, after switching this setting to observe, to another switch or to none, and when the integration is unloaded (a switch whose unload OFF the switch itself read back as off is forgotten, so a program you start while the integration is unloaded is left alone; one whose OFF failed is remembered and turned off at the next start). OFF is re-sent on each update while that switch still reads on. A switch it turned on that cannot be read for half an hour after being renamed, removed or replaced here is given up with a repair notice saying it may still be on. Once that switch reads on or off again the notice clears, and if it reads on, the optimizer turns it off. Every write waits for Home Assistant to finish the service call, for at most 10 seconds, and counts only when the switch reads back the state it was asked for; a switch with no state at all is never written to, and its record is kept. A write that fails, times out or does not read back raises a repair notice, is retried on the next update, and the notice clears on the first write that goes through. Control without a switch is refused when you save. |
| Shower flow rate | 8.0 L/min | 4–20 | Only used to translate the tank's contents into shower minutes on the DHW Mixed Water sensor (`sensor.heat_pump_optimizer_dhw_mixed_water`). |

### Hot water circulation

The DHW loop pump. The heating-circuit circulation pump lives on
**Heating system and heat storage**.

| Setting | Default | Range | What it means |
|---|---|---|---|
| Hot water circulation pump switch | none | `switch` / `input_boolean` | When set, the circulation loop pump runs only during your hot water time frames plus the lead time below. With hot water off or no time frames, it is left on. |
| Start circulation before a time frame | 20 min | 0–120, 5 steps | So the loop is already hot when the time frame opens. |

### Solar panels

If you have solar, heating hot water or the buffer from surplus beats exporting
it at the compensation rate. Told about the array, the plan prices each hour at
what consuming actually costs you.

| Setting | Default | Range | What it means |
|---|---|---|---|
| I have solar panels | off | on/off | Lets the plan run the heat pump on your own surplus instead of selling it for less than bought power costs. |
| Installed capacity | 0.0 kWp | 0–100 | The array's rated peak, used to scale the production forecast. |
| Overall system efficiency | 0.80 | 0.3–1.0, 0.01 steps | Everything between sunlight and the meter: inverter losses, panel temperature, dirt, orientation. |
| Export compensation per kWh | 0.0 | 0–10, scaled up for a small-unit currency | What you are paid for an exported kWh. While you have surplus, that is what an extra kWh of heating really costs. |
| Export compensation entity | none | a sensor | Use this instead if your compensation follows the spot price. A newly chosen sensor with no readable price is refused. |
| Solar production sensor | none | a `power` `sensor` or `number`, or an `input_number` | Replaces the forecast's current step with what the roof delivers now, capped at the installed capacity; later steps stay modelled. |
| Solar production forecast sensors | none | up to 8 sensors | Replaces the built-in irradiance forecast on covered steps with your own production forecast. State-only sensors are refused; missing, stale (over 1440 min) or uncovered steps fall back to the built-in model. *Overall system efficiency* and roof-snow damping apply only to modelled steps. House passive solar gain still needs solar irradiance from your weather entity or Open-Meteo. |

Accepted attribute shapes per sensor (first that parses wins; earlier sensor in the list wins overlapping steps):

1. **Canonical `forecast` attribute** (recommended for templates): a list of `{start, value}` mappings with optional `end` (ISO 8601). Declare the unit in `forecast_unit`, `unit` or `unit_of_measurement` (`W`, `kW`, `MW`, `mW`, or energy `Wh`, `kWh`, `MWh` divided by period length in hours) and optional `forecast_kind` (`period`, default, or `sample`).
2. **Solcast** `detailedForecast` or `detailedHourly` (`period_start`, `pv_estimate` in kW).
3. **Open-Meteo Solar Forecast** `watts` (`{ISO timestamp: W}`, instantaneous samples; only steps wholly inside `[first, last]` are covered).

```yaml
template:
  - sensor:
      - name: "PV production forecast"
        state: "{{ 0 }}"
        attributes:
          forecast_unit: "kW"
          forecast_kind: "period"
          forecast:
            - start: "2026-06-15T08:00:00+02:00"
              end: "2026-06-15T09:00:00+02:00"
              value: 3.4
```

### Self-learning and diagnostics

The sensor watchdog and the price estimate past the published horizon are on
by default. Comfort learning, the measurement experiment and debug collection
are off until you turn them on. External-heat detection lives
on **Heating system and heat storage** with the wood group. The remaining
opt-in learners are on **Advanced learning features**.

| Setting | Default | Range | What it means |
|---|---|---|---|
| Ignore sensors that stop updating | on | on/off | A dead battery leaves a normal-looking value in place forever. With this on, an old value is treated as missing and learning pauses instead of learning the flatline. |
| Allow this much extra age | 1.0 | 0.5–10.0, 0.5 steps | Raise it if sensors that deliberately report rarely are being flagged. |
| Learn my comfort preference from overrides | off | on/off | Every temperature override says the plan went too far one way. This adjusts the comfort weight from that, shows the result on its own sensor, and has a reset button. |
| Allow a one-off measurement experiment | off | on/off | Lets the optimizer run deliberate heating experiments on a mild, cheap night, and only after you press one of their buttons: a heating step that measures your house directly instead of inferring it over weeks, a probe that runs the heat pump at its top to measure its real maximum, and a sweep that holds it at up to five levels across its power range. The house step is kept too small to notice. The probe and the sweep drive the heat pump to the ends of its range for up to two and a half hours and pause hot water meanwhile. Each stops if the room temperature drifts. |
| Collect a week of debug data | off | on/off | Records one small row per optimization cycle, one full snapshot a day, and once a minute the readings of the sensors and switches this entry reads, for seven days, then stops by itself. Download diagnostics then carries the week for a bug report. The `debug_collect` service and the Learning Finalize Debug Collection button drive the same collection. |
| Estimate prices past the published horizon | on | on/off | Tomorrow's prices arrive around 13:00. Until then this uses your learned daily price shape instead of a flat repeat, and the plan marks which hours are estimated. |

### Advanced learning features

| Setting | Default | Range | What it means |
|---|---|---|---|
| Staggered recovery after a power cut | off | on/off | After an outage everything restarts at once, which is exactly when a new monthly peak gets set. This opens a two-hour recovery window where hot water queues 45 minutes behind space heating unless the tank is genuinely low. A restart that finds the last saved heartbeat ahead of the clock (the clock was set back, so the gap cannot be known) counts as an outage too. |
| Ease heating while a window is open | off | on/off | The detector always pauses the learners that read room air; this additionally lowers the coldest temperature the plan accepts by 1 °C, never below 15 °C, while a window appears open. Off by default because it moves real heat. |
| Plan around immersion heater use | off | on/off | Repeated immersion use raises the hot-water planning margin so the heat pump gets there first. It also declares the immersion element: when the power meter reads more than the compressor's nameplate can draw, the excess books as its own ledger line. With this off and neither pump heater flag on, nothing books as resistive heat, because the meter alone cannot tell an element from a compressor over its configured nameplate. |
| Tell snow from rain in the forecast | off | on/off | Rain soaks the envelope and raises heat loss; snow does not. Needs the Open-Meteo connection. |
| Assume less sun after heavy snowfall | off | on/off | Halves modelled solar gain for two days after heavy snowfall. Deliberately crude. |
| Plan within measured heat pump capacity | off | on/off | Learns how much heat the pump has actually delivered at each outdoor temperature. It can only trim optimism — at least 60 % of nameplate always stays available. On an on/off compressor whose minimum power is above that ceiling the pump cannot run under it, so the plan keeps the pump off at those steps and reports the shortfall. |
| Learn how much sun the windows really admit | off | on/off | Scales solar gain against sunny-hour prediction errors, clamped between 0.3× and 2× the configured value. |
| Learn the household's daily heat rhythm | off | on/off | Learns a per-hour internal-gains profile from dark-hour prediction errors, tethered to the configured value. |
| Learn a correction to the heat curve | off | on/off | Shown when *Heat curve control* stores an *Offset command topic*, a *Legacy JSON command topic* or a *Heat-curve offset entity*: without one, nothing would apply the correction. Learns a standing correction from days that held comfort with room to spare — clamped, and snapping back to the installer's curve on any comfort miss. It can only cool an over-hot curve, never heat. |

### Fuse and peak guards

| Setting | Default | Range | What it means |
|---|---|---|---|
| Main fuse size | 0 A | 0–125 | From your grid contract. Entering it caps nothing by itself: switch on *Keep the plan under the main fuse* below to hold the plan under it. **0 means unconfigured**, which keeps the fuse advisor and the fuse guard dormant; the headroom sensor then follows the capacity-tariff peak alone and is unavailable without a capacity tariff — there is no safe default to guess. |
| Phases | 3 | 1–3 | Nearly every Swedish house is 3-phase. |
| Keep the plan under the main fuse | off | on/off | Caps planned power at what the fuse leaves after the rest of the house. If a cap would make the comfort floor unreachable, the plan says so instead of silently going cold: `floor_breach_c` on the plan sensor is the worst planned shortfall, `floor_breach_causes` the limits behind it, and past 0.5 °C a repair notice names them. All three are given only in the Auto and Economy modes, the ones that plan. Quiet Off windows and a pump mode that blocks heating report the same way, for the hot water too. On an on/off compressor whose minimum power is above the cap, the plan keeps the pump off at those steps and reports the shortfall the same way. |
| Live peak guard | off | on/off | Watches the power meter and, when the current metering window is projected to set a new billed peak, holds back what it can for the rest of that window: electric hot water when the plan heats water, and a nudge down of the heat curve when a heat-curve output (an ECL110 topic or a heat-curve entity) is configured. Offered only where at least one of the two exists. Needs a power meter. |
| Peak guard margin | 0.5 kW | 0.0–3.0, 0.1 steps | How far below the billed threshold the guard starts acting. Larger catches more peaks and intervenes more often. |
| Pump's own night-mode schedule | empty | time frames, like the hot water ones | When the pump's own silent or night mode caps the compressor, for example `22:00-06:00`; day selectors such as `weekend 23:00-08:00` work too. The schedule lives in the pump's controller, where the optimizer cannot read it, so without this the plan counts on full power in those hours and may buy cheap night quarters the pump will not use. Distinct from the card's Silent windows, which are your wish about noise. On an on/off compressor those windows drop their power ceiling where the pump cannot run under it, so the plan still heats inside them; the pump's silent switch is still held on. A frame shorter than one 15-minute planning step is refused. Leave empty to plan without it. |
| Power kept in silent mode | 1.0 | 0.6–1.0, 0.05 steps | The share of the pump's maximum electrical power it still runs at inside that schedule. Inside those hours the plan's power ceiling is this share of the maximum; where the fuse cap or the measured capacity limit is lower, the lower one applies. 1.0 caps nothing. The range stops at 0.6, the same floor as *Plan within measured heat pump capacity*, so on a pump that can run below its minimum this can trim the plan but never leave the house without heat. On an on/off compressor whose minimum power is above the ceiling the pump stays off inside those hours: the plan reports the shortfall and heats hot water outside them. The *Capacity limited (night mode)* sensor slot is the other half: it keeps the learners off the capped intervals, while this schedule tells the plan about the hours ahead. |

### Transfer fees and contract

Fee amounts are in the same currency as your electricity prices; where a label
reads SEK, that is a label, not a constraint.

| Setting | Default | Range | What it means |
|---|---|---|---|
| Swedish DSO tariff | None | Ellevio — villa effekt (to 2026-05-31) / Göteborg Energi — villa elnätsavgift (2026) | Writes transfer-fee rules, sets the grid transfer fee to Time-of-use rules, switches the peak tariff on and fills its fields. You can still edit them: the values are written when you choose the product, and a later save keeps your edits. They stay in place after the product's end date. To take a newer row of the same product, choose *None*, save, and choose the product again. Dated Sweden-only table — verify against your bill. |
| Grid transfer fee | None | None / Time-of-use rules / Live sensor | The fee your grid company adds per kWh. Spot prices do not include it, so with it configured the plan finally sees the whole marginal price. |
| Fixed transfer fee | 0.0 per kWh | 0–5, scaled up for a small-unit currency | A flat fee added in every hour, on top of the rules or the live sensor. Ignored while the grid transfer fee is None. |
| Time-of-use fee rules | empty | one rule per line | For example `Nov-Mar Mon-Fri 06:00-22:00 = 0.25`. Month, weekday and time parts are each optional; overlapping rules add together. A rate must be zero or above and at most 10 per kWh — a negative rate or one that size is refused when the page is saved, since the first is a sign slip and the second is öre typed where whole units were meant. |
| Live fee sensor | none | a sensor | For grids with dynamic fees. Its value is added to every planned hour. A newly chosen sensor with no readable value is refused. |
| Fixed contract price to compare | 0.0 per kWh | 0–10, scaled up for a small-unit currency | If you could have a fixed-price contract, its price per kWh. The Cost Contract Comparison sensor then shows what this month would have cost on it. 0 leaves that column out. |

### Scenario savings

Optional counterfactual savings comparison against an alternative electricity
price scenario (a built-in template or an external hypothetical price integration
such as `ha-nuclear-whatif`). Leaving it off keeps optimization, control, primary
savings ledgers, and store files unchanged.

| Setting | Default | Choices / range | What it means |
|---|---|---|---|
| Enable scenario savings | off | on/off | Turns counterfactual scenario booking, D1 analytical/LTS backfill, and the optional card column on or off. |
| Scenario source | Template | Template / External integration (`ha-nuclear-whatif`) | Selects a built-in price template or a separate counterfactual price integration (`nuclear_whatif`). |
| Template mode | Flat price | Flat price / Scaled spot price / Price sensor | Selects how the Template source derives the counterfactual energy price before grid transfer fees. |
| Flat price | 1.0 per kWh | 0–10, scaled up for a small-unit currency | Constant counterfactual energy price in feed currency before grid fees when Template mode is Flat price. |
| Price scale factor | 1.0 | 0–10 | Multiplier applied to the spot price when Template mode is Scaled spot price. |
| Price offset | 0.0 per kWh | -10–10, scaled up for a small-unit currency | Fixed adder in feed currency per kWh added after scaling when Template mode is Scaled spot price. |
| Scenario price entity | none | sensor entity | Price sensor providing counterfactual prices for the Price sensor template or the External integration source. A newly chosen sensor that publishes no price series is refused. |
| Currency conversion factor | 1.0 | 0.001–1000 | Multiplier converting the scenario entity's currency into the feed currency when they differ. |

### Heat curve control

For a weather-compensated controller whose heat curve the optimizer shifts,
three ways: over MQTT topics (a Danfoss ECL110 through an MQTT bridge, for
example), to a volatile offset `number` entity, or to a stored curve
parameter. The topics have no shipped default: each is exactly what you
store, an empty or absent topic leaves that arm off, and nothing is published
or subscribed until a topic is set — an install whose controller takes
nothing over MQTT never touches these topics. See
[heat-curve.md](heat-curve.md) for the full picture.

| Setting | Default | Range | What it means |
|---|---|---|---|
| Offset command topic | *(empty)* | MQTT topic | Where the parallel heat-curve offset is published. |
| Legacy JSON command topic | *(empty)* | MQTT topic | Only for a setup expecting a JSON payload. |
| Status topic | *(empty)* | MQTT topic | Where the controller reports its state. |
| MQTT quality of service | 1 | 0–2 | 0 is fine for almost everyone. |
| Retain MQTT messages | off | on/off | Keeps the last offset on the broker so the controller picks it up after a restart. |
| Largest downward offset | −20 °C | −30–0 | How far the curve may be shifted down during expensive hours. |
| Largest upward offset | 20 °C | 0–30 | How far it may be shifted up when storing cheap heat. |
| Controller response time | 1.5 h | 0.25–6.0 | Roughly how long the controller takes to act on a new offset, so the optimizer does not ask for changes faster than the system can follow. |
| Heat-curve offset entity | *(empty)* | a `number` or `input_number` | The same offset written to an entity instead of, or as well as, MQTT. Kind offset: a whole-curve offset, 0 neutral, that the controller forgets on a restart; turning the optimizer off, or unloading it, writes 0; refused when its own range excludes 0. Kind persistent: a curve setting the controller stores; off and unload write back the value it held before the first write; refused when it reads no value or one outside its own range. Refused when it is an entity the optimizer already writes. |
| What the entity is | Offset | Offset, Persistent | Offset: a temperature difference, not stored by the controller; prefer it where the controller has one. Persistent: a stored curve setting, displaced from its own value with a daily write cap; see [heat-curve.md](heat-curve.md#kind-persistent-a-stored-curve-parameter). |
| Largest offset written to the entity | 3 K | 0.5–5 | The entity's offset stays within this many kelvin either way, whatever the MQTT range allows. 3 K is an estimate; see [heat-curve.md](heat-curve.md#without-mqtt-a-number-entity). |
| Largest displacement of a stored parameter | 3 K | 0.5–5 | Kind persistent only: the stored setting stays within this many kelvin of its value before the first write, or of your own later edit. 3 K is an estimate. |
| Most writes a day to a stored parameter | 12 | 0–48 | Kind persistent only: writes in one local day, the write back on off included, one always kept for it; 0 or 1 writes nothing. 12 rests partly on forum figures and estimates; see [heat-curve.md](heat-curve.md#kind-persistent-a-stored-curve-parameter). |
| Least time between writes to a stored parameter | 60 min | 15–360, 15 steps | Kind persistent only: after a write, the next waits at least this long. 60 min is an estimate of three radiator response times. |

### AI setup assistant

Copies a redacted configuration brief and prompt for an external AI assistant and lets you paste back up to 12 `hpo-suggest/1` JSON suggestions. Suggestions are reviewed individually before saving, and every page's own validation and save sequence runs atomically before any option changes.

- **Suggestions may be wrong.** Verify every proposed value against your house and plant before saving.
- **You review every change.** Leaving the review form unchanged or clearing proposed fields writes nothing.
- **What leaves Home Assistant (copy/paste).** Only the redacted brief and prompt leave Home Assistant to whichever assistant you paste them into — never your Tibber token, entry name, coordinates, entity IDs, or personal entities.
- **What leaves Home Assistant (AI Task entity).** Home Assistant sends the text shown here to the AI Task entity you choose; its provider, or your own local model, receives it and applies its own retention. Nothing is sent unless you pick an entity and submit.
- **No comfort or hot-water temperatures.** Comfort temperatures and domestic hot-water temperature set-points are never proposed (`not-suggestible`).

| Setting | Default | What it means |
|---|---|---|
| Assistant JSON reply | *(empty)* | Paste the `hpo-suggest/1` JSON object from your external AI assistant (at most 12 items) and submit to review each proposed change. Submitting with both this field and the AI Task entity empty is refused with an error; close the dialog to leave. |
| AI Task entity | *(empty)* | Shown only when Home Assistant has an AI Task entity that supports Generate data. Pick one instead of pasting to ask it directly; with a single capable entity it is preselected, and a reply you paste beside it is used instead; choosing a different entity as well as pasting a reply is refused. The same review follows. |

As cited capability guidance (estimated, not a measured floor in this repository): any assistant producing one `hpo-suggest/1` JSON object works for copy/paste; for local or self-hosted models, size at least an 8k-token context window (estimated at ~3 bytes per token for the 12 kB prompt-plus-brief cap) and ~7B-parameter class or larger for JSON schema reliability. An AI Task entity must support Generate data and honour a structured output, and each request has a 60-second limit; the context and model-size figures remain estimates.

### Reset to factory defaults

Returns the entry to the state of a fresh installation. Pick the scope and
tick the confirmation; submitted unticked, the menu comes back and nothing
changes, and closing the dialog cancels.

| Setting | Default | Choices | What it means |
|---|---|---|---|
| What to reset | Settings and learned values | Settings · Learned values · Settings and learned values | Which half of the entry goes back to a fresh installation, or both. |
| Yes, reset | off | on/off | The confirmation. Nothing changes unless it is ticked. |

- **Settings**: every setting on these pages returns to its default. Kept, so
  the optimizer stays connected to the house: every assigned entity, the zone
  and emitter topology (the two-zone switch is written as the settings in force
  imply it), the hot-water tank (including combi tank layout and buffer
  volume), room-source kinds and zones, valve and wood-furnace layout, the
  price and solar-forecast sources and the Tibber token, the plant diagram,
  the heat-curve MQTT wiring, the pre-fill device and the main fuse.
- **Learned values**: every learner starts again from the settings: the heat
  loss scale and lower-floor ratio, the comfort weight, COP, buffer and hot
  water cooling, the hot water profile and draws, defrost, the heat curve, the
  price shape, the plant learners and the prediction accuracy history. The
  billed peaks, the energy ledger, the operating mode, the frequency
  watchdog's stand-down and any manual plan or override are kept.
- **Both**.

A snapshot of every learned store and of the settings the reset drops is taken
first. Until the next weekly snapshot, about a week, `restore_learned_snapshot`
undoes the reset, with the sensors as they are now, and puts the two-zone,
hot-water and wood-furnace switches back as they were stored. The entry then
reloads and plans again straight away. If Home Assistant refuses to unload the
entry, the dialog says the reset was not applied, and nothing is changed.

---

## The hydronic layout catalog

The optimizer models a named arrangement of pipes, not a free-form drawing. A
layout is only ever stored as a catalog key, and only when your configuration
can actually honour it — so the picture on the card's setup tab, the physics in
the model and the settings on the pages above can never drift apart.

Most people never touch this. The layout is derived from what you configured:

- no throttling mixing valve → **No mixing valve**;
- a throttling valve, two zones **and** a wood tank sensor, top or bottom → **Two tanks, one 4-way valve**;
- any other throttling valve → **One tank behind a valve**.

The layout editor on the card's Setup tab is where you override that, and
*Valve on the radiators, slab fed direct* is only reachable that way — nothing
derives it. If the configuration later stops supporting your stored choice —
the valve mode changed, the probe was removed — the derived default quietly
takes over again rather than erroring.

```mermaid
flowchart TB
    subgraph L1["No mixing valve (no_valve)"]
        direction LR
        hp1["Heat pump"] --> t1["Buffer tank<br/>(pass-through)"] --> z1["Emitters"]
    end
    subgraph L2["One tank behind a valve (single_tank_valve)"]
        direction LR
        hp2["Heat pump"] --> t2["Buffer tank"] --> v2["Mixing valve"] --> z2["All circuits"]
    end
    subgraph L3["Two tanks, one 4-way valve (two_tank_4way)"]
        direction LR
        hp3["Heat pump"] --> t3["Heat pump tank"]
        w3["Wood tank<br/>(drawn wood-first)"] --> v3["4-way valve"]
        t3 --> v3
        v3 --> u3["Upper floor"]
        v3 --> lo3["Lower floor"]
    end
    subgraph L4["Valve on the radiators, slab fed direct (valve_upper_direct_slab)"]
        direction LR
        hp4["Heat pump"] --> t4["Buffer tank"]
        t4 --> v4["Mixing valve"] --> r4["Radiators"]
        t4 --> s4["Slab<br/>(raw tank water)"]
    end
```

On every layout the heat pump also feeds the hot water tank directly whenever
hot water is modelled; that pipe is left out above to keep the sketches
readable. On a single-tank layout a wood tank, if you have one, is drawn
feeding the buffer tank — its heat is folded in rather than stored separately.

| Layout | What it is | Requires | Selectable |
|---|---|---|---|
| No mixing valve | Everything the pump makes reaches the emitters, up to what its heating flow ceiling can push into them; the tank is a pass-through with a standing loss | no throttling mixing valve | yes |
| One tank behind a valve | The valve regulates one shared flow to every circuit; wood heat, if any, is folded into the heat-pump tank | a throttling mixing valve | yes |
| Two tanks, one 4-way valve | A wood tank beside the heat-pump tank; the valve draws wood-first while usable and feeds both floors in parallel. With the DHW coil option, the hot water tank is drawn off the wood tank too | a throttling valve, two zones and a wood-tank probe, top or bottom | yes |
| Valve on the radiators, slab fed direct | Only the radiator circuit sits behind the valve; the slab drinks raw tank water | a throttling valve, two zones, and no wood-tank probe | yes |
| Separate slab shunt | A second shunt on the slab circuit | — | **no** — recorded as a known layout, not selectable until physics exists for it |

On **Two tanks, one 4-way valve**, the setup tab also asks how the tanks are
plumbed, saved by the `apply_topology` service with the layout:

| Answer | Values | Default | Effect |
|---|---|---|---|
| How the tanks are joined (`tank_coupling`) | `separate`, `joined` (a top and a bottom pipe) | separate | With `joined` and the inlet on the joining pipe, the pump's flow charges the wood tank too ([how it works](how-it-works.md)) |
| Where the heat pump draws its inlet (`pump_inlet`) | `buffer_bottom`, `joining_pipe` | buffer bottom | Only the bottom joining pipe couples the tanks |

Both are refused on every other layout. Unset, the two tanks are modelled as
separate.

On any layout with a separate hot-water tank (not a combi store), the setup tab
also asks how that tank is heated: `dhw_exchanger` is `coil` (a coil inside the
tank, the default) or `jacket` (a jacket around it). It is drawn on the Process
view and refused while hot water is off or is the combi store. The setup tab's Process view shows an administrator each unanswered answer as
its typical value and sends only the answers you change, with **Save plumbing**.

---

## Services

19 services are registered under the `heatpump_optimizer` domain. The fifteen
that act on a specific config entry also accept an `entry_id`: optional on
fourteen, where omitting it applies the call to every loaded entry (or requires
`entry_id` on `export_tuning_brief` and `suggest_settings` when multiple entries
are loaded), and required on `factory_reset`. Of those fifteen,
`assign_entity`, `apply_topology`, `apply_schedule`, `debug_collect`,
`factory_reset` and `set_thermal_parameters` write configuration back into the entry —
`debug_collect`'s start turns the collection option on, which reloads the
entry — `export_tuning_brief` and `suggest_settings` are read-only AI setup
assistant actions (staging at most an in-memory proposal), `get_messages`
only answers, and the other six act on the running coordinator. `run_optimization`, `set_away`, `set_mode` and
`simulate_plan` always act on every loaded entry.

Ten services need an administrator: `set_thermal_parameters`,
`apply_schedule`, `apply_topology`, `assign_entity`, `factory_reset`,
`debug_collect` (all three of its actions, `status` included),
`reset_heat_loss_learners`, `restore_learned_snapshot`,
`export_tuning_brief` and `suggest_settings`. A call from a
logged-in user who is not an administrator fails with *Unauthorized* and
changes nothing; a call with no user — an automation, a script — runs as
before. The other nine are open to every user.

The services are registered when the integration loads and stay registered
while every entry is unloaded, so an automation that names one still validates.
A call that finds no loaded entry — or names an `entry_id` that does not exist
or is not loaded — fails with a validation error rather than doing nothing.

| Service | Fields | Returns |
|---|---|---|
| `run_optimization` | none | — |
| `set_away` | `active`, `return_time` (at least one required) | — |
| `set_mode` | `mode` (required) | — |
| `set_thermal_parameters` | 31 optional model fields + `entry_id` | — |
| `simulate_plan` | 19 optional comfort, wood and quiet-window fields | always |
| `apply_schedule` | 10 optional schedule fields + `entry_id` | optional |
| `assign_entity` | `key`, `entity_id` (both required) + `manual_setpoint`, `entry_id` | optional |
| `apply_topology` | `layout`, `positions`, `dhw`, `wood`, `tank_coupling`, `pump_inlet`, `dhw_exchanger`, `entry_id` | optional |
| `apply_manual_plan` | `space_slots`, `dhw_slots`, `expires_at`, `entry_id` | optional |
| `clear_manual_plan` | `entry_id` | optional |
| `restore_learned_snapshot` | `entry_id`, `source` (`snapshot` or `refit`, default `snapshot`) | optional |
| `reset_heat_loss_learners` | `learners`, `entry_id` | optional |
| `factory_reset` | `entry_id`, `scope` (both required) | optional |
| `diagnose_interval` | `entry_id` | optional |
| `debug_collect` | `action` (required), `entry_id` | optional |
| `set_boost` | `channel` (required), `duration` or `extend`, `active`, `block`, `entry_id` | — |
| `export_tuning_brief` | `entry_id` | always |
| `suggest_settings` | `answer`, `ai_task_entity` (exactly one of the two), `stage`, `entry_id` | always |

**`run_optimization`** fetches prices and weather and re-solves the 24-hour plan
immediately. The **Optimize Now** button does the same thing. A run that cannot
happen fails with an error — too few price steps available, or the solve
itself failed — instead of acknowledging the call while the old plan stands.

**`set_away`** writes the Plan-page away override. At least one field is
required. `active` turns the override on or off; omit it to leave on/off
unchanged. Turning it off also clears the return time. `return_time` is an ISO
datetime, or empty to clear; omit it to leave the stored time. Setting a time
while the override is off stores it without turning away on. The Away switch
and the Away Expected Return datetime call this service; they are not a second
store.

**`set_mode`** takes `mode`: `auto` (full optimization), `comfort` (hold the
comfort temperature and ignore prices), `economy` (allow up to 1.5 °C below your
comfort floor to ride out expensive hours, never below 15 °C), `boost` (maximum
heating power) or `off`.

**`set_boost`** starts, extends or stops one boost; the dashboard card's boost
row calls it. `channel` (required) is `dhw` for hot water or `space` for space
heating. `duration` starts a boost of that many minutes, `extend` adds minutes
to the running one, and a call naming neither starts the switch's two hours;
the two fields cannot be given together. Both lengths run from 15 minutes to
8 hours, and an extension never takes a boost past 8 hours from its start.
`active` set to false stops the boost. A hot-water boost that targets an entry
with no tank is refused before anything is written. `block` set to true blocks
instead: with `channel` `all` (accepted only with `block`) it blocks space
heating, cooling and hot water for `duration` minutes, `extend` adds to it and
`active` false clears it, as the card's block panel does; a single channel's
block takes no length and is its switch's two hours.

**`set_thermal_parameters`** writes model parameters at runtime. All 31 model
fields are optional and anything omitted is left alone; `entry_id` names the
entry, and omitting it applies the call to every loaded entry — or refuses the entire call before writing anything if any loaded entry fails a check below (for example, one entry without hot water when a hot-water presence key is passed). Unparseable `dhw_windows`
frames are rejected — the call refuses rather than silently keeping the old
windows. On an entry with no hot water, a call naming `dhw_windows` or
`dhw_tank_volume` is refused with an error naming the entry, and nothing is
written, so the call never switches hot water on; that is
`apply_topology`'s `dhw` field. A field the entry's zone layout does not read is
refused the same way: the per-floor thermal masses, the inter-zone transfer and the radiator share where the entry would
still run one zone with them, and the whole-house thermal mass or heat loss on
an entry running two zones. The three quiet-window fields (`quiet_silent_windows`,
`quiet_off_windows`, `silent_mode_power_fraction`) are configuration rather
than physics: they are stored and take effect on the next solve. Naming them
or `dhw_windows` is refused where an off window, given or stored, would overlap
a hot-water window, the same rule `apply_schedule`, `simulate_plan` and the
**Hot water** options page apply. An entry without hot water has no such window. The ranges below are the
ones the options pages offer, and a value outside its range is refused:

- **House and slab:** `house_thermal_mass` and `slab_thermal_mass` (0.5–80 and
  0.1–60), `house_heat_loss_coefficient` (0.01–1), `slab_heat_transfer`
  (0.02–5).
- **Heat pump:** `heat_pump_cop_nominal` (1.5–6).
- **Two zones:** `upper_floor_thermal_mass`, `lower_floor_thermal_mass`
  (0.25–60), `inter_zone_heat_transfer` (0.01–3), `radiator_power_fraction`
  (0–1).
- **Solar:** `window_area` (0.01–50), `solar_heat_gain_coefficient` (0.1–1).
- **Hot water:** `dhw_tank_volume` (50–1500), `dhw_setpoint` (40–65),
  `dhw_min_temperature` (35–55), `dhw_daily_consumption` (50–1500),
  `dhw_cooling_rate` (0.05–3), `buffer_cooling_rate` (0.01–50),
  `dhw_schedule_enabled`, `dhw_windows`, `dhw_idle_min_temperature` (10–55),
  `dhw_legionella_enabled`, `dhw_legionella_temperature` (55–70),
  `dhw_legionella_interval_days` (1–30).
- **Weather:** `wind_sensitivity_factor` (0–0.5),
  `rain_heat_loss_multiplier` (1–1.5).
- **Heat curve:** `ecl110_pid_time_constant_hours` (0.25–6),
  `ecl110_displace_min` (−30–0), `ecl110_displace_max` (0–30).

**`simulate_plan`** prices a hypothetical comfort choice against the current
forecast without disturbing operation, and returns the answer directly. Fields,
all optional: `target_temp`, `min_temp`, `max_temp`, `comfort_weight`,
`comfort_temp_day`, `comfort_temp_night`, `dhw_setpoint`,
`dhw_min_temperature`, `day_start_hour` (0–23), `day_end_hour` (1–24),
`dhw_windows`, `quiet_silent_windows`, `quiet_off_windows`,
`silent_mode_power_fraction` (0.6–1), `wood_type`, `wood_packing`,
`wood_price_sek_m3`, `wood_furnace_efficiency`, `wood_slots`. An empty
`dhw_windows` string is meaningful: it simulates having
no guaranteed hot water periods at all. The underlying solve is rate-limited,
so dragging a slider cannot trigger one solve per pixel — this is what the
card's what-if panel calls. A what-if that cannot run fails with an error
rather than returning an error entry inside the response: there is nothing to
compare against before the first plan exists, and not enough price data is the
same failure the live solve would report.

**`apply_schedule`** is the save counterpart: it writes `day_start_hour`,
`day_end_hour`, `comfort_temp_day`, `target_temperature`, `dhw_setpoint`,
`dhw_min_temperature`, `dhw_windows`,
`quiet_silent_windows`, `quiet_off_windows` and `silent_mode_power_fraction`
into your configuration and reloads the entry, so the next plan uses them. The
windows are parsed and canonicalised before storing, and a day window that
would never open is rejected — checked against the values that *would* be
stored, not only against the ones in the call. A `silent_mode_power_fraction`
of 1.0 replaces a stored lower fraction; leave the field out to keep it.
On an entry with no hot water, `dhw_windows`, `dhw_min_temperature` and
`dhw_setpoint` are validated but not stored, so a schedule never switches hot
water on; that is `apply_topology`'s `dhw` field.

**`assign_entity`** assigns or clears one optional slot: `key` is one of the 48
assignable configuration keys (`outdoor_temp_entity`, `solar_radiation_entity`,
`pv_production_entity`, `indoor_temp_entity`, `lower_floor_temp_entity`,
`floor_return_temp_entity`, `heat_pump_switch_entity`, `heat_pump_power_entity`,
`heat_pump_energy_entity`, `house_power_entity`, `heat_pump_mode_entity`,
`heat_pump_defrost_entity`, `heat_pump_online_entity`, `heat_pump_fault_entity`,
`flow_meter_entity`, `heat_pump_supply_temp_entity`,
`heat_pump_return_temp_entity`, `heat_pump_thermal_power_entity`,
`heat_pump_duty_entity`, `house_flow_meter_entity`, `house_supply_temp_entity`,
`house_return_temp_entity`, `space_circulation_pump_entity`,
`buffer_tank_temp_entity`, `mixing_valve_target_entity`,
`mixing_valve_write_entity`, `dhw_temp_entity`, `vvc_pump_entity`,
`external_heat_entity`, `wood_tank_top_entity`, `wood_tank_bottom_entity`,
`valve_outlet_temp_entity`, `heat_pump_cop_entity`,
`heat_pump_heat_energy_entity`, `compressor_freq_sensor`,
`heat_pump_backup_heater_entity`, `heat_pump_capacity_limited_entity`,
`heat_pump_dhw_booster_entity`, `dhw_inlet_entity`,
`dhw_disinfection_switch_entity`, `buffer_room_temp_entity`,
`indoor_humidity_entity`, and the room heat sources'
`room_source_a_surface_entity`, `room_source_a_power_entity`,
`room_source_a_flag_entity`, `room_source_b_surface_entity`,
`room_source_b_power_entity`, `room_source_b_flag_entity`) and `entity_id` is the
entity to put there — an empty string clears the slot. `manual_setpoint` is an
optional number, 0–30, stored as the valve's indoor target when the slot is
`mixing_valve_target_entity` and ignored on any other slot. The entity must
exist and its domain must be one the slot accepts. A value that would make two
entries describe the same heat pump is refused, and nothing is changed. This is what clicking a
sensor on the card's Setup tab calls; it writes exactly what the options pages
write.

**`apply_topology`** stores the hydronic layout the setup editor snapped to:
`layout` is one of the four selectable catalog keys above; leave it out to keep
the stored choice, as the setup tab's tank buttons do, so switching a tank off
and on again brings back the same layout. A layout you name is checked against
the system as this same call's `dhw` and `wood` leave it. `positions` is an
optional `{place: [x, y]}` map of cosmetic box coordinates. `dhw` and `wood`
are optional booleans that set the hot-water and wood-furnace toggles alongside
the layout. `tank_coupling` and `pump_inlet` are the two-tank plumbing answers
above, accepted with `two_tank_4way` only; `dhw_exchanger` is accepted only for a
separate hot-water tank. Free-form edge sets
are never stored — the editor matches a drawing against the catalog and saves
only the key.

**`apply_manual_plan`** pins exact run slots. `space_slots` and `dhw_slots` are
lists of `{start, end}` ISO datetimes; an empty list means *forced off* for that
channel, and omitting one leaves it automatic. Slots in `dhw_slots`
are refused where an entry has no hot water, as `set_boost` refuses a boost there. `expires_at` defaults to 20 hours
from now and must be in the future; a later time is shortened to those 20 hours,
with a warning in the log and the time you asked for in the response as
`requested_expires_at`. Slots are validated in full before any
coordinator is touched, so a rejected call leaves an existing pin untouched.
Safety still wins: a forced-off slot is released if the house or the tank would
breach a hard floor, and the legionella clock is never skipped. A slot pinned on
runs only where the pump has power left for it; the steps that could not run are
listed as `not_run_space` and `not_run_dhw` in the plan sensors'
`manual_override` attribute. In `comfort`
and `boost` modes the pins still hold the pump off unless a safety floor
releases the step; `off` leaves the optimizer disabled and reports no active
override. In those two modes a pin is read at each optimization cycle,
so a slot that starts or ends between two cycles takes effect at the next one.

**`clear_manual_plan`** drops the pins immediately.
**`restore_learned_snapshot`** rolls every learner back to the last healthy
weekly snapshot — the manual counterpart of the drift watchdog. When no
snapshot qualifies (healthy inputs and in-band accuracy at capture time are
required) the call fails with an error instead of answering with an empty
restore. With `source: refit` it instead accepts the drift advisor's refit of
the house heat-loss scale, offered while the drift alarm is raised and three
settled days of evidence exist. Until the next weekly snapshot after a factory reset, it undoes that
reset instead: every learned store and the dropped settings come back.
**`reset_heat_loss_learners`** returns the learned house heat loss scale and the
learned lower floor loss ratio to 1.0, so the plan uses the heat loss values in
the settings as they stand, and the learners start collecting evidence again
from there; the plan is recalculated straight away. `learners` names which:
`house_heat_loss_scale`, `lower_floor_loss_ratio`, or both when left empty. The
comfort weight and the hot-water, COP and defrost learners are left alone. The
**Learning Reset Heat Loss** button resets both. Replacing or adding a sensor or
meter a learner is fitted on resets that learner, because evidence fitted
against one sensor says nothing about another. A sensor that is moved or
recalibrated keeps its name and cannot be noticed: use this service, or the
button, after moving the indoor or lower floor sensor. One exception: a room heat source keeps its learned
surface coefficient and decay time when the indoor sensor changes.
**`factory_reset`** returns one entry's `scope` — `settings`, `learners` or
`both` — to its defaults, exactly as
[Reset to factory defaults](#reset-to-factory-defaults) does, and answers with
the entry and the scope; if Home Assistant refuses to unload the entry, the call
fails and nothing is changed. Within a week of it, `restore_learned_snapshot` undoes it.
**`diagnose_interval`** attributes the last interval's temperature error
input by input and publishes the result on the Prediction Accuracy sensor.
**`debug_collect`** takes `action`: `start`, `stop` or `status`. Collect a week of debug data is the **Self-learning and diagnostics** page's option that turns the collection on. `start` turns
the **Self-learning and diagnostics** page's debug-collection option on, which reloads the entry and
begins the week (or clears a collection that has already finished and begins
again). `stop` ends it now, which is what the Finalize Debug Collection button
does. `status` reports how many cycles it holds and how large it is, and that
report is the service response. The collection also stops itself after seven
days. However it ends, five self-tests then run once in the background, read
only and within 15 minutes together: the stored documents against their
declared domains, the accuracy monitor re-derived from its store, one what-if
solve with no change, the inputs' missing and unchanged readings, and the price
and forecast feeds across the week — with the longest gap between published
payloads (a price feed that is failing publishes nothing, so the gap is the
only record of it) and the outage streak the collection ended in. Turning the
option off deletes what was collected. Download diagnostics on the entry
carries the week and those
results. While the collection runs it also records, once a minute, the reading
of every sensor and switch the entry is set up to read. Each reading is stored
under the entry's own setting name, such as `indoor_temp_entity`, never under
an entity's name or id. A number is kept to two decimals, and the only text
kept is an on/off or selector state; anything else is left blank, and so is
any value the download's own redaction removes. Each plan also leaves one row
with the prices, grid fee and weather forecast it was made from. The diagnostics
file is kept within 8 MiB by dropping, in this order, all but the first and the
newest daily snapshot, then hours of the recorded-history part, then the oldest
days of minute readings, then the oldest of those forecast rows, then the
recorded-history part itself; the file lists what it dropped. A week still over 8 MiB is carried as its summary and the name of
the store file under `.storage/` that holds the rows. The minute readings make
the stored collection larger, and the whole collection is rewritten once an
hour: on an entry reading about 27 sensors that is roughly 11 to 17 MB written
on its seventh day, against under 2 MB without the minute readings. The forecast
rows come on top: about 1.1 to 1.8 kB for each plan, which at 48 plans a day is roughly
8 to 13 MB more written on the seventh day. So leave the option off when no bug report
needs it.

**`export_tuning_brief`** (administrator only, returns response) builds and returns the redacted configuration brief and prompt (`brief`, `prompt`, `entry_id`) for an entry without modifying any option, entity, or store. Accepts an optional `entry_id` (required when more than one entry is loaded).

**`suggest_settings`** (administrator only, returns response) parses and validates an `hpo-suggest/1` JSON answer against the entry's active suggestible catalog and plant-shape guard without writing options or store files. Accepts exactly one of `answer` and `ai_task_entity` (an AI Task entity asked with the same prompt `export_tuning_brief` returns, 60-second limit, the reply then validated as a pasted `answer` would be), optional `entry_id`, and `stage` (boolean, default `false`); when `stage` is `true` and accepted changes exist, holds them in memory for 5 minutes for one single-use review upon opening **Configure**.

**`get_messages`** (returns response) answers with `messages`: what the `heatpump_optimizer_message` event has told from `since` until `until` (now, if left out), as far as it still applies and did not need you at once. Each has the event's own data ([docs/automations.md](automations.md)). `groups` and `entry_id` limit it. A named `reader` is given each message once; without one nothing is changed.

---

## Where else to look

- [../README.md](../README.md) — what the integration does, the entity list, and the first 30 minutes
- [../README.md#removal](../README.md#removal) — removing the integration: what deleting the entry does, and what it leaves behind
- [how-it-works.md](how-it-works.md) — the mechanisms behind these settings
- [dashboard-card.md](dashboard-card.md) — the card, its own configuration keys, and the Setup tab
- [heat-curve.md](heat-curve.md) — heat-curve control in full, all three ways: MQTT topics (a Danfoss ECL110, for example), an offset `number` entity, and a stored curve parameter
