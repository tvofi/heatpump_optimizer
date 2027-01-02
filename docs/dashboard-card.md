# Heat Pump Optimizer dashboard card

`custom:heatpump-optimizer-card` is a self-contained Lovelace card that plots the
optimizer's planning series in three panels stacked on one shared time axis,
each panel with its own scale:

- **Price** (per kWh in your currency)
  - **Electricity price** (stepped filled area)
  - **Solar irradiance** (dashed stepped area): a relative curve behind the
    price, with no axis of its own; the tooltip gives it in W/m²
- **Heating power** (kW)
  - **DHW heating** power (stepped filled band)
  - **Space heating** power (stepped filled band)
  - **Actioned power** — what the heat pump actually did, left of "now" when you pan back. A mode band runs along the panel base for heating hours (from the action sensor's state history, which every install has). Commanded power in kW sits above it when the action sensor publishes `power_kw`.
  - **Silent window** and **Off window** — a band along the top of the panel
    for steps the plan assumed as silent or off, from the plan sensor's
    resolved actions. The chips appear only while those steps exist.
- **Temperatures** (°C)
  - **Outdoor temperature** (smooth blue line)
  - **DHW tank temperature** (smooth line, with the prediction's expected
    error drawn as a dashed pair around it)
  - **House temperature** (smooth line; upper/lower zones drawn as dashed
    lines when the house is configured as two-zone, one dashed line per zone
    group in a house of zone groups)

Every series has one clickable legend chip in the enlarged view, including the house-temperature series when it draws both zone lines. Visibility is per series, so hiding one line of a series alone is not supported. The chip's hover text names the extra traces that ride on it; the
crosshair tooltip is where they are told apart, with a row per line. Toggling a
chip hides/shows the series and rescales its panel to the visible data; a
panel with nothing visible gives its height to the others.

The chart is drawn as hand-written inline SVG — there is **no** dependency on
Chart.js, ApexCharts, npm or any CDN.

A vertical "now" marker marks the current time across all three panels. Hovering or touching the chart shows a crosshair and a tooltip with every visible series at the nearest sample. The tooltip also explains **why** the plan is heating, or why it left an idle step off.

The colours are chosen per panel, with a light and a dark set, so that every
pair of series in one panel stays apart for readers with deuteranopia,
protanopia or tritanopia, and every series reads at 3:1 against its panel.

## The card at a glance

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/card/tile-dark.png">
  <img alt="The dashboard tile: the dusk mark and title with a Heating space+DHW status pill, a two-by-two grid of tiles reading price now, planned heating, plan cost and indoor temperature, the savings and score tiles, the folded Plan by reason and Why now headers with their one-line summaries, and the plan chart" src="img/card/tile-light.png">
</picture>

The screenshots on this page are the shipped card, rendered in a headless
browser against the solved plan the chart figures use, in the theme your
browser prefers. `HPO_PAGES_OUT=docs/img/card node tests/card_browser.mjs`
re-takes all of them, light and dark.

### The header and its status pill

The title sits after the integration's mark: a dusk line falling through the
cheap hours of the night with the heat it plans pooled under it. After the
title, a pill says in one word what the plan is doing, in this order of
precedence:

| Pill | When |
|---|---|
| **Manual plan until HH:MM** | You applied a plan by hand; it holds until the time shown. |
| **Comfort** or **Boost: running without a plan** | Neither plan sensor has a plan, but a supply switch is assigned, and comfort mode, boost mode or a running boost still switches the pump on. |
| **Fallback: pump's own curve** | Neither plan sensor has a plan and nothing above applies, so the optimizer actuates nothing and the pump follows its own heating curve. |
| **Planning…** | Setup has finished and the first plan is still being calculated, for at most one optimization interval. Without that wait the pill would treat it as having no plan. |
| **Plan stale** | No new plan for longer than three solve intervals, and never less than 90 minutes: the integration's own rule to stop acting on an old plan. The chart gives way to a line that says so, and the plan's figures go until a new one is made. |
| **External heat detected** | The External Heat Source sensor is on: something other than the heat pump, such as a stove, is warming the tanks, and planned heating is held back while they stay warm enough. |
| **Heating space**, **Heating DHW** or **Heating space+DHW** | A space heating step, a hot water step, or both, is heating right now. |
| **Idle** | The plan is current and nothing is heating at this moment. |

Hovering the stale, fallback or external heat pill says what the pump does meanwhile. With no
plan sensor at all the pill is left out, because the card's diagnostics already
say why.

While Home Assistant is still starting and the plan sensor is missing or only
restored, the card says "Home Assistant is starting…" in place of its no-plan message. Once setup has finished and the
first plan is being calculated, it says "Calculating the first plan…" instead,
for at most one optimization interval. If the plan has not landed by then, or
Home Assistant is already running with the sensor missing or unavailable, the
card returns to its diagnostic message.

### The stat tiles

Four tiles sit under the header: **price now**, **planned heating** (expected heat-pump electricity draw over the plotted plan, in kWh), **plan cost**, and **indoor temperature** from the history sensor. Each is drawn only when
its source publishes a value, and the indoor tile redraws whenever that sensor
reports. The tiles sit two across at every width, so a narrow dashboard
column never breaks a unit mid-word, and the same tiles head the enlarged
view's Plan page.

### The boost row

Under the tiles, and again on the enlarged view's Plan page after the away
strip, a row per boost switch this card's heat pump has: **Hot water boost**
and **Heating boost**. While a boost is off the row offers four lengths,
`2 h`, `4 h`, `6 h` and `8 h`; one tap starts a boost of that length (the
pressed pill reads *Starting…* until the switch turns on). While it runs the
row shows the time left and when it ends ("1 h 42 min left · until 16:30"), a
bar that empties as it runs, **+1 h** and **Stop**. **+1 h** adds an hour to
the running boost, its start kept, and is disabled within an hour of the
eight-hour maximum; once the end has passed the row reads *Ending…* until the
next cycle turns the switch off. A refused call shows its reason in the row.
The row says so when that duty is blocked (a boost lifts the block) and, on the
heating row, while Boost mode is selected for the whole plan. Every tap calls
the `set_boost` service for this card's heat pump only, and never opens the
enlarged view. With no boost switch the row is not drawn; `show_boost: false`
hides it.

A third panel under the two boosts, **Block**, has the same `2 h`, `4 h`, `6 h` and `8 h` pills and blocks heating, cooling and hot water together. While running, it offers **+1 h** and **Stop** like a boost. It
calls `set_boost` with `channel: all` and `block: true`. Frost hold, fault hold and supply minimum run/pause keep acting over a block. A safety floor also holds the block off while active: a room at floor, cold weather below plan, due anti-legionella or disinfection, a cold tank in a demand window, an experiment, or a stale plan. The block then resumes for its remaining time. Cooling can only be stopped through a
configured supply switch. The block switches stay two-hour switches per
channel.

### The legend

The legend is a row of compact chips, one per series; on a phone it is a
single row you scroll sideways. Under it, a one-line footnote names what the
dashed lines mean, with the full explanation further down this page.

The chips and the footnote appear only in the enlarged view, on its Plan
page: the dashboard tile shows the chart without them, drawn with the series
you last left switched on there. Open the enlarged view to change which
series are shown.

### Heat price

Two series start hidden, plus a third when a second heat source has a cost:
**Heat price, heating**, **Heat price, hot water**, and **Heat price, second
source** (keys `heat_space`, `heat_dhw`, and `heat_source`). Each is the electricity price the
plan priced a step at divided by the COP the plan expects for that step, so it
reads in your currency per kWh of heat, on the same axis as the electricity
price. Turn one on with its chip, or with `series` in the config. The COP is the one the plan prices with at the start of the step, using whichever COP source you configured (nameplate curve, performance map, or learned scale). Behind a mixing valve it reads the planned tank temperature as flow.
Where *Heat pump COP loss at max power* is set, the COP carries that part-load loss at the step's planned draw, space heating and hot water together where both run, and never falls below 1. At 0 it is the bare COP. Space heating and hot water get a series each
because they run at different COPs in the same hour; a step the pump is not
planned to run still has a value, what heat would cost there.

The hot-water chip is absent on an install with no hot-water channel. The second-source
chip appears only when a modelled second heat source is enabled, automatic, and
priced. While the pump's mode reads cooling, these heat-price series have no
value and their chips do not show.

## Reading the chart

![The plan chart with every series, the now marker, the editable slot lanes and the time axis numbered, and a key naming each one](img/card/chart-anatomy.svg)

Every figure on this page is the card's own drawing, not an artist's: the chart
figures come from `docs/img/card/make_card_figures.mjs` and the schematics further
down from `tests/setup_qa_render.mjs`, both run against a plan
`tests/plan_view.py` solved. The two photographs further down — the weekly
band and the Advisor page — are the shipped card itself, rendered in a
headless browser against the same solved plan. Every picture here is the card
this release ships.

### The two kinds of dashed line

Two series draw a dashed pair beside their solid curve, and they mean entirely
different things.

![Two chart details side by side: the house temperature's dashed pair is the upper and lower floor, two real predicted temperatures with the whole-house curve between them; the hot-water tank's dashed pair is one expected-error band that widens with lead time, its lower edge floored at the window minimum inside a demand window](img/card/chart-dashed-lines.svg)

The **house temperature**'s dashed lines are the **upper and lower floor**: two
real predicted temperatures, one per zone, drawn whenever the house is
configured as two-zone. They are not error bars. The solid line between them is
the whole-house temperature the optimizer plans against. Both are named in the
series chip's hover text and each gets its own tooltip row, and the lower one
reads *Lower floor (modelled)* when no sensor measures it.

In a house of zone groups there is instead one dashed line per group, under the
group's name, with *(modelled)* where no thermometer reads it. The tooltip lists
up to eight of them and counts the rest.

The **DHW tank temperature**'s dashed lines are the **prediction's expected
error** — how far the tank curve has historically been out at that distance
ahead. The published band is `dhw_temp` ∓ the average error the model has
actually made for a promise that far in advance, so it widens the further into
the plan you look. It is absent entirely until there is history to draw it
from: a fresh install, or a house with no tank temperature sensor configured,
publishes no band rather than a zero-width one.

The card then overlays two display-only rules without rewriting the plan sensor. First, when the live tank sensor is available, the first visible sample shows that reading with no envelope (there is no σ(0); the nearest bucket is 1 h). Second, inside a demand window the lower dashed edge is floored at the window minimum so it cannot read as missing a guaranteed window. Outside the windows the published lower edge
is left alone. A planned heat is not treated as a new measurement.

The windows that band follows are the *resolved* schedule the plan was
actually made against. A weekly hot-water schedule — different windows per
weekday — resolves to one day's windows at a time, so the floored stretch
follows each timestamp's own weekday across midnight instead of repeating
one day's pattern:

![The enlarged chart across a Friday and a Saturday: the hot-water tank's dashed lower edge is held at the 45-degree minimum inside Friday's 07:30-08:30 morning window and clamped flat to it across Saturday's 19:00-21:00 evening window, while Friday's evening edge runs free below it; Saturday's prices are shaded as estimates](img/model/card-dhw-band-weekly.png)

*One resolved schedule — `weekdays 07:30-08:30, weekend 19:00-21:00` — two
days of it. Friday's dashed edge stays at or above 45 °C through its morning window, pinned to 45 °C where the band dipped below. Saturday's evening window clamps its edge to 45 °C for all two hours, while Friday's evening — outside any window — runs free. No flat,
every-day schedule draws this picture. The [schedule
editor](#schedule-editor-and-what-if-simulator) still edits the
configuration itself, not this resolved view.*

Unlike the two floors, the band's two edges are **one** thing. They are named
once — *Hot water, expected error* — in the tank chip's hover text, and they
produce a single tooltip row stating one ± figure rather than two absolute
temperatures. That hover text also carries the sentence explaining what the
dashes mean, which is the one place a puzzled reader looks. Where the band has no value the dashed lines stop rather than bridging the gap. A zero-width band is not drawn either, because an envelope lying on the curve would claim unearned precision.

### The headline row

Under the stat tiles sits a second row of tiles: **projected savings** for the current plan (with percentage when published) and the **optimization score** out of 100. Two sections that start folded follow:

- **Plan by reason** lists every line of the **plan narrative**: the energy
  and money spent for each reason, ordered by spend, then the hours the plan
  leaves idle. The lines are the narrative sensor's own, already in Home
  Assistant's language. Folded, its header shows the total kWh and cost of
  those rows, or the first line when the sensor publishes no figures to add.
- **Why now** says why the heat pump heats now, for example *Heating now so
  the upper floor stays above 18 °C at 15:00 tomorrow*, and lists what the
  plan would lose or save without the run going on. Folded, its header shows
  the reason alone.

Click a header, or focus it and press Enter or Space, to open or fold that
section; each opens on its own, and screen readers hear whether it is
expanded. Both start folded when the page loads. Set `show_stats: false` to
leave out both rows.

Clicking the score opens its breakdown: one row per score part, each followed by the drivers that moved it in points. For the heat pump, that is COP below its own history, or *matches its own COP history*. For driving, it is energy bought below or above the day's mean price, or *bought at the day's mean price or above*. For the house, it compares configured heat loss against typical values for its type and era, and learned heat loss against configured. A heat pump part that has no grade yet shows its evidence
instead: the COP samples per outdoor temperature band against the number
needed, and how many were refused while learning was frozen. *No evidence
yet — not a zero.* marks a part with nothing to grade. Hovering a row repeats
its line and says what that part measures. The drivers come from the score
sensor's `machine_drivers`, `operation_drivers` and `envelope_drivers`
attributes, and the evidence from `machine_evidence`.

The row also carries **Why now**, read from the space-heating plan sensor's
`why_now` attribute. After each solve the optimizer takes the run going on (or
the next one) out of the plan, plays the rest again without solving, and
compares the two on every point the plan is judged by. Room heating and hot
water are judged apart, each with its own reason. Where the run keeps a zone or tank above its floor, a line says how cold it would get without the run and when. Where that floor is higher than your minimum temperature, the line also names what raised it (the mold guard, a room below its target, or the margin for forecast error) and the value it was raised from. In the attribute these are `raised_by` (`mold_guard`, `room_lift`, `forecast_margin` or `none`) and `configured_c`, beside `limit_c`. Where the plan itself misses that floor (as with an undersized pump on the coldest day), the reason says it falls less far below, not that it stays above. Then one line per point, largest first: **Minimum
temperature** (one per zone, and one for the hot water), **Closeness to the
target**, **Too warm**, **Heat left at the end**, **Starts and peaks** and
**Energy cost**. The arrow is ↑ where the plan would be worse off without the
run, ↓ where it would save, and · where nothing changes; the percentage is that
line's share of all the differences; hovering a line explains it. A circuit at
rest shows its reason and no lines. *No data* means the optimizer has no plan
for this hour yet, before the first solve or while the price forecast is
missing.

Every part is optional, because every source sensor is. The score has no
value until enough history exists, the savings sensors go blank between
optimizer runs. A row with nothing
to say draws no chrome at all rather than an empty strip.

The card finds those sensors from the plan sensor it has already resolved: it
takes that entity id's prefix and appends `_plan_predicted_savings`,
`_plan_savings_percentage`, `_plan_optimization_score` and `_plan_narrative`. If you have
renamed one individually, it falls back to scanning for any `sensor` whose id
ends in the suffix it wants. A savings or score sensor registered with the
suffix that has no `_plan` in it (`_predicted_savings`, `_savings_percentage`,
`_optimization_score`) is covered too: the card tries that form after the
`_plan_` one. The savings figure is labelled with the unit the
savings sensor itself declares — nothing here converts, so a `currency:` in the
card config does not relabel it.

### The solar irradiance curve

Irradiance is a fourth unit. It is drawn in the price panel as a dashed relative curve whose scale tops out just above half height. It shows when the sun is up without competing with the price line, costing no axis width. Hovering gives its value in W/m².

### Reason codes and estimated prices

Hovering a planned slot shows why it was chosen: cheapest hours, holding the minimum, heating ahead of a later minimum, pre-heating before colder weather, solar surplus, or anti-legionella. An ordinary slot simply says it keeps the house at target; it never borrows the weather pre-heat label. Without this an unexpected slot is indistinguishable from a
bug.

### Why a step is idle

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/card/plan-why-dark.png">
  <img alt="The enlarged Plan tab with the pointer on an expensive afternoon quarter hour: the tooltip lists the step's values, among them the house and outdoor temperatures, then says space heating and hot water are off and gives the likely reasons: the price rank, the night run the house is coasting on, the next heating run, when the tank was last heated and the next hot-water run" src="img/card/plan-why-light.png">
</picture>

Hovering a step where a channel is not heating says why the plan left it
idle. A channel counts as heating only when combined space and hot-water draw exceeds 0.1 kW and that channel's own share exceeds 0.05 kW. A smaller planned draw is idle, not a slow run. When the plan publishes an exact reason for that step, the heading says *Because* and lists it. Exact reasons are: the other channel has capacity, fuse limit, silent mode, or learned capacity caps heating, waiting for solar, a dearer hour than hours used, or coasting above the floor.
Otherwise the heading says *Likely because*, and each line
comes from what the plan sensors publish for that step and nothing else:

- the step's price, when it is among the more expensive half of the plan's
  horizon, with the share of the horizon that is at least as dear and the
  cheapest price in it;
- the last run before it, which the house is coasting on, or when the tank
  was last heated;
- the next run of that channel, with its time and price;
- on a hot-water step, the planned tank temperature, when it is above the
  hot-water minimum the integration publishes;
- a solar surplus expected later in the horizon.

When both channels are idle at that step they share one list. An exact reason
is said once, the most specific first, and on a small card the list drops its
last line rather than clipping it. The inferred list says the price once.
A step none of these fits gets no explanation rather than a guessed one.

The tooltip stays inside the chart: past the middle of the chart it opens to
the left of the crosshair, and it is never taller than the chart. Where the box
is too wide for that side, its labels wrap and each value stays on one line with
its unit, so the crosshair stays in view. On a small
dashboard card the list is shortened, last reason first, to what fits; the
enlarged view has room for all of it.

The stretch of the horizon whose prices have not been published yet — Nord Pool
and Tibber release tomorrow around 13:00 — is shaded and labelled *estimated
prices*. Those hours rest on the integration's learned daily price shape rather
than on market data, and a plan that looks identical either way cannot be
audited.

### Language and currency

Every string the card draws lives in one table inside the card file, in English,
Swedish, German, Finnish, Norwegian Bokmål and Danish — the same keys in every language, with no translated entry
missing.
The active language follows `hass.language`: `sv-SE` selects Swedish, `de-DE` (`de-AT`, `de-CH`) German, `fi-FI` Finnish, `nb-NO` Norwegian Bokmål, and `da-DK` Danish. Any language without a dictionary renders in English, and any missing key falls back to English rather than blank. Switching the Home Assistant
language re-renders the card without a reload.

Numbers and clock times follow the number format and time format of your Home Assistant profile, like Home
Assistant's own cards: `0,95` and `13:00` for a Swedish reader, `0.95` and `01:00 PM` for an American one. A price
under 0.20 per kWh is written with three decimals, any other with two.

Deliberately not translated: entity ids, config keys, service and attribute
names, reason codes, and the messages the card writes to the browser console.
Those are contracts, not prose.

The default title is localized too, so a Swedish install shows
*Värmepumpsplan* and a German one *Wärmepumpenplan* where an English one shows
*Heat pump plan*. Set `title:`
yourself and yours wins in every language.

Prices are labelled with the first currency the card can find:

1. A figure's own declared unit (the savings sensor's).
2. The `currency` attribute the plan sensors publish.
3. `currency:` in the card config, used only where the plan sensors publish none.
4. Home Assistant's own configured currency.
5. `SEK`, as a last resort.

That currency labels the price axis, the tooltip and the slot editor's running
total. It relabels; it does not convert.

## Enlarging the chart

A dashboard card is usually too small to read a 48-hour plan comfortably.
Clicking anywhere on the card, or the expand button in its header, opens the
same chart in a large modal overlay, drawn at a larger font.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/card/plan-dark.png">
  <img alt="The enlarged view on its Plan tab: the plan chart drawn wide in its three panels, price, heating power and temperatures, with the slot lanes and the schedule editor under it" src="img/card/plan-light.png">
</picture>

The time axis is labelled as often as a label fits, comparing label width against room per hour. The spacing snaps to an interval dividing 24 hours — 1, 2, 3, 4, 6, 8, 12 or 24 hours — so labels stay on fixed clock times rather than drifting across midnight. Each labelled
hour also gets a vertical gridline in every panel. Zoom in, or plot fewer
hours, and more of them are labelled. The editor, panning and zooming all work
on that one time axis, whichever panel the pointer is over.

Clicking a legend chip only toggles that series. The chips live in the
overlay, and the visibility state is shared with the card underneath. Close it with the X, the Escape key, or by clicking outside it.

The chart and the chrome around it scale differently, because they are
different kinds of thing.

The chart is drawn in a fixed 900x380 coordinate system and scaled to fill its container, with text boosted at narrow widths so labels stay readable. The same label renders around 8px in a 540 px dashboard column (rather than raw 6px stretching) and around 20px in a dialog. Its size
is *not* a free preference, though: the margins, tick spacing and legend rows
are authored in those same units against a font of about 10, so raising the
font without moving everything else makes labels collide.

The header, legend, tooltip and schedule editor are plain HTML and cannot scale
by themselves. They are sized in `em`, and the card sets the single font size
they derive from once the dialog has been laid out, from its measured width and
clamped at both ends. Container query units would say this in CSS alone, but
`container-type: inline-size` also applies inline-axis containment, which is a
large side effect for a font size.

### Panning and zooming the plan window

Pinch to zoom, or hold Ctrl and scroll. Swipe sideways with two fingers to pan,
hold Shift and scroll, or drag the chart background.

A small row of buttons belongs to the chart: zoom out, zoom in, and back to the
whole plan. In the enlarged view they stand above the chart at its right edge.
On the dashboard they overlay its top, and where the chart is drawn too small for the buttons to
clear the *now* label (touch screens, and narrower charts with a mouse), they
sit in a row of their own above it. In a row of their own they are always shown. There is no pan button — panning is a drag or a
sideways gesture only — and the reset button stays disabled until the view has
actually been changed. Over the chart the row fades in when you hover it or focus one
of its buttons, and is permanently visible on touch devices, where there is no
hover and the buttons are the only way to zoom without a trackpad. It is drawn
at all only when the plan is long enough to be worth zooming into.

A plain vertical scroll is deliberately left alone. The card sits in a dashboard
people scroll, and a chart that swallowed the wheel would trap the page the
moment the pointer crossed it.

It is **forward-only over the plan**. There is no history of past plans to
scroll back into: both plan sensors keep their `forecast` attribute out of the
recorder, so nothing stores what an earlier plan said. The window
therefore stays between now and the end of the plan, and zooming out stops at
the plan's real extent rather than at the configured plot width — past the
optimizer's horizon there is empty chart, not more plan. The reset button
returns to the window the card was configured for.

Panning **back** through now is different: that is the recorded past, not the
plan's, and the card does scroll back into it — up to 48 hours. Left of the "now" marker you see what actually happened, drawn to match the plan. Measured indoor, lower-floor, outdoor and tank temperatures, spot price, and solar irradiance ride the same series as their forecasts on the right, using 15-minute steps, the same style, and the same axes. A
recorded value holds until the sensor next changes, so a stable stretch is a
continuous line rather than a gap; the line breaks only where a sensor was
unavailable for at least a whole step. The heating slots draw from the action
sensor's `power_kw`, each step the average of what was commanded across it:
on the hot-water series while the pump was in hot-water mode, on the
space-heating series in every other heating mode. The Hot water and Heating lanes show the runs the pump actually made, drawn like the plan's own slots. While the view reaches into the past, the axes also span the live window so past and plan share one scale. The **Actioned power** series draws a band along the plot base for hours the pump executed heating, using the action sensor's state history (every install has it). The power bars are an overlay, never a prerequisite. Hovering the past names the
mode the pump was in. The
history is fetched from Home Assistant's recorder lazily, one 12-hour window
per stretch you pan into, so a quick glance back costs one small request
rather than the whole span. If the recorder answers nothing (off, or no past recorded), the card shows a notice above the chart. It then snaps the window back to now rather than showing an unevidenced past. If a request is refused instead, the same notice and snap-back last a
minute, after which panning back asks again. Panning back needs the recorder's history API, so a frontend without it
keeps the forward-only pan.

Zooming changes the axis the lanes are drawn against, not just their appearance,
so dragging a slot keeps hitting the time under the pointer at any zoom level.
Your draft arrangement is read from the published plan rather than from what is
on screen, so zooming in cannot quietly drop the slots you cannot see.

### Rearranging today's slots

The enlarged view draws today's plan a second time as two editable lanes, hot
water above heating. Drag a block to move it, drag either edge to stretch it.
Tap or click a lane without moving — or right-click it — and a small menu
offers to add a slot at that time, or to remove the one already there. The tap
form is not a duplicate: iOS synthesises no right-click of any kind, so without
it a touch user could not add or remove a slot at all.

The past is shaded and locked, because it cannot be rescheduled. So is everything past the earliest of three limits where an arrangement stops having effect. First is 20 hours from now (`apply_manual_plan`'s window, read from `manual_plan_window_hours` on the plan sensors rather than hard-coded). The other two are the end of the published plan and the right edge of the current view. When zoom (rather than the plan or the 20-hour cap) cuts editing short, a `»` marks the end of the lane. A line underneath explains why, with a **show the whole plan** button beside it. Dragging a
slot against the edge pans the window along with it.

Underneath, a running total prices the arrangement against the plan currently in
force, in the currency resolved above. It updates as you drag, so the cost of
moving the tank reheat out of the evening peak is visible before you commit to
it.

**Apply this plan** sends the arrangement to `apply_manual_plan`, which pins it
for the next 20 hours. The optimizer keeps re-solving as prices and weather
move, but it must schedule around your slots rather than through them. **Undo**
throws the draft away, and once an override is in force a banner reports when it
expires and offers **Back to automatic**.

The 20 hours run from the moment you apply, and applying again restarts them —
so a plan made at nine in the evening lasts until five the next afternoon rather
than expiring three hours later. That is why the chart stops you dragging a slot
beyond the window: past it the pin has no effect, and showing a slot as pinned
when it does nothing would be worse than not offering the gesture.

It is deliberately 20 rather than 24. The optimizer plans 24 hours ahead, so a
full-day override would cover every step it was looking at, and re-applying each
day would leave it nothing to decide — switching it off while appearing to leave
it on. At 20 there is always a few hours' tail the optimizer still owns.

One thing the card is deliberately honest about: applying a plan does not
guarantee every slot runs exactly as drawn. You control *timing*; the safety
limits still win. If your arrangement would let the tank fall below its minimum,
miss a legionella cycle, or take the house under its comfort floor, the
integration releases just the slots it has to and says so in the banner. Silently
freezing the house to honour a drag would be the wrong trade.

### Editing without a pointer

The lanes, and the editable slots on them, are real focus stops: each is a
`role="button"` element carrying a spoken label — "Heating lane. Press Enter to
add a slot", or a slot's own start and end times. Tab to one and:

- **Enter** or **Space** opens the same add/remove menu the pointer gets.
- **Delete** or **Backspace** removes the focused slot outright.
- **Escape** dismisses the menu, however it was opened, and returns focus to
  where the menu came from.

Dragging has no keyboard form; add and remove cover the same edits in more
steps. Every edit redraws the chart and destroys the focused element, since the acted-on slot is gone or re-indexed. Focus is therefore moved back to the edited lane rather than dropped to the top of the document. Escape puts it back on the slot the menu was
opened from.

Locked slots are left out of the tab order and stay presentational: there is
nothing to do with them. The chart itself is `role="img"` while it is only a
picture, and `role="group"` once the lanes put focusable slots inside it, so
those slots stay in the accessibility tree instead of being flattened away.

### Schedule editor and what-if simulator

The enlarged view also carries an editor for the heating day, the hot water
windows and two temperatures. It is shown by default and hidden with
`what_if: false`, which hides the slot lanes too.

The money line a simulation answers with is a **steady-state monthly
estimate**, worked out in one of two ways by what the change moves.

A change to a comfort temperature or heating day hours is priced as **an estimate at the day's average weather and average price**. It compares the electricity a thermostat holding the new schedule would use over the average coming-week day against the current schedule, priced at the day's average price. Weekend temperatures count for two days in seven regardless of when you ask. It **leaves out the optimiser's load shifting**, which buys energy in cheaper hours than the average. Whenever the two differ, the line shows a range from the simulated plan's average purchase price to the average-price figure. When one of the two is
a saving and the other a cost, the line reads *between so much less and so much
more per month*. On a day of sharp
price peaks the two ends can be a factor of two to three apart. Where the
lowest allowed temperature stops the plan following a cooler schedule, the
saving is smaller than either end. Solar surplus is not in the average price:
on a house with panels the lower end of the range, priced at what the
simulated plan pays, is the closer one. Where heating cannot reach the comfort temperature (the pump at maximum, or a mixing valve holding rooms below it), a thermostat draws the same under either schedule. The estimate then reads at or near zero, on either side. A hot water, quiet-hours or wood change
sent together with a comfort change adds nothing to this figure: it prices
the heating energy alone.

Any other change (hot water or its windows, quiet hours, a wood slot, comfort weight, or floor) is priced as the difference of two plans. The current and simulated plans are each re-solved from a house started on that schedule. The spend difference — with unstored horizon-end heat bought back — is scaled to a month.

Either way the figure does not move with where the rooms and the floor
happen to be when you ask, and it leaves out the one-off coast (a cooler
schedule) or heat-up (a warmer one) a change starts with. It is not unmoved
by a tank no schedule holds. The two-plan figure for a hot water change varies with current tank temperature and the hour you ask, because both plans start from the measured tank and end at different points in its cycle. A few degrees on the setpoint can read as a saving at one hour and a cost at another, so treat it as an indication for the coming day. The two-plan figure for every other change
moves with the hour you ask at too: each plan is one day's, so the figure
carries how that day's prices fall from that hour. A lighter weight, lower floor (with or without a tank), or quiet-hours row can read as a saving at one hour, a cost at another, or many times larger at some hours. A hot water window change can vary severalfold across hours. A wood slot keeps its sign but still shifts by a share of its size. Ask at a few hours before acting on its sign or its size.
On a two-zone house the schedule estimate
keeps a few tenths a month of the buffer tank's temperature. The Advisor's price tile for a degree
prices the same thermostat at each hour's own price, so the two differ by
how the day's prices fall on its heating hours. On an install with a wood
tank the two-plan figure is unmoved by where the rooms and the slab start
but not by the wood tank's charge, which no schedule holds: both plans start
from the tank as measured. A simulation whose steady estimate could not be worked out shows
the comfort consequence and no money.

The temperatures live in a section of their own: the **comfort temperature** the
house is held at during the heating day, and the **minimum hot water**
temperature the tank may fall to inside a demand window. They are grouped because
a lone temperature slider inside a section about scheduling reads as a stray
control with no context. The hot water minimum is capped a few degrees below your setpoint so the tank keeps a working band, and the cap moves with the setpoint. A saved value above the cap is shown lowered with a visible note; the stored value changes only if you move the slider. A value you
chose that the cap has since dropped below is lowered with a note as well.

Each hot water window carries a day selector — *Every day*, *Weekdays* or
*Weekend* — so a household whose mornings differ can say so from the card, in
the grammar the integration's weekly windows use. A schedule typed in
the options flow with specific days (`Tu-Fr 06:00-08:00`) shows that day list
as the row's own choice and is saved back unchanged. The editor pre-fills from `dhw_windows_spec` on the plan sensors rather than `dhw_windows`, which on a weekly schedule holds only one day's windows. An integration publishing no spec, or an unconfigured install, still pre-fills from the plan. Per-weekday *overrides* —
the seven one-day fields on the **Hot water** options page — sit outside this
editor: it saves the schedule it shows, and what it shows is the ordinary
spec. When overrides are in force the plan honours them instead, and the
[resolved band](#the-two-kinds-of-dashed-line) on the chart is what follows
that.

Directly under those hot-water rows sits a **Silent windows** list. Each row
is the same day selector, start, end and remove, plus an action: **Silent**
or **Off**. Silent caps the compressor in those hours using the power-fraction slider shown whenever any row is Silent. It pre-fills from `silent_mode_power_fraction` (0.6 to 1.0) on the plan sensor; any lower stored value runs and displays as 0.6.
Off means the plan schedules no space heating and no hot water in the window;
nothing extra is written, and those steps are ordinary idle. An Off row may
not overlap a hot-water window on the same day; Silent may. Silent and Off
may not overlap each other. The card refuses those overlaps before it calls
the host. A Silent row the backend cannot enforce (no writable silent
control) is marked on the row. Switching the optimizer off inside a window
undoes nothing.

The heating-power panel draws the resolved silent and off steps as a band
along the top of the panel, from the plan sensor's `quiet_actions`.

Editing only builds a draft inside the card. Two buttons act on it: **Simulate
these slots** prices the draft against the plan currently in force, and **Save
as my schedule** writes it into the configuration through `apply_schedule`,
after a confirming second press. Both send only the settings you changed, so a
save leaves every other stored value as it is, and with nothing changed it
saves nothing. A day that ends at 00:00 is saved as hour 24; a stored end of 0,
which gives no hour the day temperature, is shown as an empty field with a
note. On an install whose setup says it has no hot
water, the hot-water lane, the hot-water windows and the hot-water minimum are
not shown, and neither button sends them.

Setpoints are otherwise chosen blind: the optimizer can price a plan, but you
never see the price of your own comfort choices. This turns "I set 21 because it
sounds about right" into an informed decision.

Each answer is a real optimization solve on the Home Assistant host. Both temperature sliders are debounced in the card on one shared timer, so two drags cannot race and report a stale price. The solve is also rate-limited in the integration, so dragging cannot trigger one per pixel. It
runs against a *copy* of your configuration, so an exploratory drag never
disturbs actual operation.

The overlay is a native `<dialog>` shown with `showModal()`, so it renders in
the browser's top layer and cannot be clipped by a dashboard column or hidden
behind another card.

It is laid out as a column bounded by the viewport: the title and legend keep
their place, and everything below them scrolls when it does not fit. All of it
stands between one left edge and one right edge. A table that is too wide for a
phone scrolls in a box of its own, and a line above it says so. The chart
keeps its exact aspect ratio rather than being squeezed to fill the space, since
it is drawn with `preserveAspectRatio="none"` and constraining its height would
stretch every axis label sideways.

Nothing in the sizing guesses how tall the surrounding chrome is, so a panel
that does not fit costs a scrollbar, never content spilling outside the
dialog's own background.

## The savings page

The **Savings** tab opens on the last closed month's **receipt**, showing its total, saving against a plain thermostat, and one row per billed line with its pricing basis. Lines cover spot energy and grid energy fee in kWh, capacity charge at the billed peak, and compressor wear in starts. Another line covers resistive kWh drawn beyond compressor capacity (tank booster or backup heater when flagged, or a declared immersion heater). The total sums those lines and nothing else, with a note stating which lines it covers and what the saving compares. The plan and the thermostat baseline are both priced at spot plus the per-kWh grid fee, with solar surplus priced at export compensation. Wear reads "not priced" until you set a
compressor replacement cost. Beside it, **Where the money went** splits the
spot line by the plan's reason for each kWh, largest first; the bars add up
to the spot line. Every receipt the integration keeps (24 months) is on the
**Plan Monthly Savings** sensor's `receipts` attribute.

**Yesterday: the plan against reality** follows. The integration keeps the
first plan it solves after midnight as that day's promise. The next day the
page draws that promise dashed and the measurement solid on a shared time
axis: indoor temperature in the house colour, and cumulative cost in the
price colour. One sentence gives the average gap and the cost against what
was promised for the same intervals, and says how many of the 24 hours were
measured when some are missing. On the first day after an update, when some
intervals have no recorded length, it states the measured cost alone.
Without a power meter the cost is not measured, and the page
says so. An interval the accuracy record skipped, such as an open window,
leaves a gap in the measured lines. A restart that misses the midnight hour
leaves that day without a promise, so the next day shows no replay.

Under both, the table settles each month so far: conventional baseline, metered energy cost, difference, and percentage. It reads the same `savings_months` rows that **Plan Monthly Savings** publishes, so the page cannot disagree with the entity. Every column
is on one basis: the intervals a plan covered, at spot price plus the grid
energy fee, and with solar panels the covered kWh at the export compensation. The baseline is a plain thermostat over the same prices, hot water
kept hot around the clock, run at the power levels your heat pump's meter
recorded rather than the model's; capacity and wear are the receipt's, in
neither column. At one flat price the difference is energy alone. The savings column
carries a bar scaled to the biggest month in the table, which answers "compared
with the others" without quoting a target the page does not show. The open
month is an estimate until it closes, and is badged as one; a month with no
settled rows yet says so in words rather than drawing an empty table. The baseline has no wood, so where wood is configured the saving subtracts an estimated firewood cost: attributed wood heat times the firewood price per kWh of useful heat. Receipt and table label it estimated because burned firewood is unmeasured. Where firewood price or required sensors (valve outlet and wood-tank top temperature) are missing, firewood cost is uncounted. Receipt and table then note that the saving includes wood heat without counting its cost. Any month where wood heated without a usable estimate states no saving and is badged "firewood not counted". Each month's note follows that month's own
row, not the price in force today. On a wood house the baseline is scaled to the meter over the hours
wood did not heat, and only where too few of those were metered is it scaled
by the whole month, upwards only. A month whose booked baseline used under
half the energy the meter recorded (`METER_FLOOR` in `ledger.py`, over at least
1 kWh metered) keeps its two columns and states no saving, with the reason in
the table and on the receipt. So does a month booked partly or wholly against an earlier baseline (`REFERENCE_BASIS` in `ledger.py`), badged *old basis*. When an update changes baseline booking, every month up to that update stops stating a saving. That is a low-side check, not a validation of
the figure: a baseline above it can still be wrong.

Under the table, the newest month that states a saving is shown in parts that add up to it to the cent:

| Line | What it is |
|---|---|
| Cheaper hours | The energy your meter recorded, at the plain thermostat's average price, less what it cost. Your own solar counts here |
| Less electricity, or More electricity | Energy not bought for the same warmth, for example because hot water is not kept hot around the clock. Below zero the house bought more than the thermostat would have |
| Cooler rooms, or Warmer rooms | What keeping the rooms under, or over, the plain thermostat's target is worth. Cooler rooms are never worth more than the energy not bought and the heat kept in the house, together. Warmer rooms never cost more than the room heat bought, so a house the sun warms in summer shows 0 |
| Heat left in, or taken from, the house | The heat each plan expected to add to the house or take from it, added up over the month. It is not measured |
| Wood, Second heat source | Their estimated fuel cost, taken off |

With a pump too small for the house **Cooler rooms** can read 0 for weeks and appear late in a month. While the house cools down, the plan is living on the heat taken from it. In one simulated house the line read 0 after five days and 74 SEK stood under **Less electricity**; the first cooler rooms showed on day 22. A house that buys more energy than the thermostat to use cheaper hours, and keeps its rooms cooler too, can also show 0 there.

When optional **Scenario savings** is configured, a **Show scenario** chip toggles a sixth column (**Scenario savings**), persisted per card in browser storage. A counterfactual disclaimer below the table names the scenario source, citing `ha-nuclear-whatif` when selected. A month with at least 50% and below 100% scenario coverage carries a *partial* badge. Under 50% coverage it shows a dash, and a month booked under another scenario is marked *other scenario* with no figure. Entity or currency-conversion problems render a
status banner above the table.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/card/savings-dark.png">
  <img alt="The Savings tab: a table of months with the baseline, what was paid, the difference and its percentage, and a bar per month; under it, the newest month's saving in parts" src="img/card/savings-light.png">
</picture>

## The advisor page

The **Advisor** tab is an inbox: what the integration would change to make
your plan cheaper, ranked by what each change is worth per month.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/card/advisor-dark.png">
  <img alt="The Advisor tab: a Worth doing section with a price-of-a-degree row with a Try in what-if button, a hot-water setpoint row with an Apply button, a sensor-gap row with an Assign sensor button and a valve-target row with an Apply button; below it a More advice, once turned on section with wood-stove timing, fuse size and compressor frequency rows, each with an Open settings button; then the ranking of sensors that would tighten the model" src="img/card/advisor-light.png">
</picture>

*Every figure is an estimate (it reads "≈") and comes from the integration's
own advisor sensors, not from the card.*

**Worth doing** reads the advisors that are on by default:

- **A missing sensor.** Shows the costliest unconfigured slot and its monthly cost, priced at the mean kWh cost (spot plus grid fee) over this month and last. That way the hour you look does not move it. **Assign sensor** opens the Setup page's assign picker for that
  exact slot.
- **The hot-water setpoint.** Proposes the cheapest setpoint covering your heaviest draw (or the closest in range, noted in the row), priced against your current setpoint. It uses the same recent kWh price as the missing-sensor row, or the current price list on a fresh install. The advisor sweeps
  setpoints two degrees apart, so a setpoint between two of them (the default
  55 °C) is priced by interpolating between its neighbours. **Apply** writes
  the recommended setpoint, not that interpolated price, through
  `apply_schedule`, which stores it in the configuration so a reload keeps it.
- **The price of a degree.** Shows what one degree cooler saves per month and one degree warmer costs, from the score sensor's price tiles. It reflects moving the whole comfort schedule by one degree of room temperature, not just the setting (a moved setting may shift room temperature by less). Figures average the last 30 days so one unusual day moves them by a thirtieth. The figures are checked
  before they are shown: a degree cooler must save and a degree warmer must
  cost. The two need not match: each is averaged over the solves that priced
  it, and they are priced in turn, so they differ by a few units either way. A
  pair that fails is shown without money, as not settled yet; a degree cooler
  that saves nothing (no heating) is no row. **Try in what-if** opens the Plan tab's what-if panel on the cooler target and runs the simulation. That panel estimates the change at the day's average weather and price, omitting load shifting and any initial coast or heat-up. The tiles exist only while
  the integration's price-tiles option is on; with it off the row is offered
  under **More advice, once turned on** instead.
- **The valve target.** The mixing valve's recommended target, which carries no
  money figure and so follows the priced rows. **Apply** appears only when the
  valve holds a manual setpoint, and calls `assign_entity` with it.
- **A feedback sensor.** Shown only with no heat pump power (`heat_pump_power_entity`), energy (`heat_pump_energy_entity`), compressor frequency (`compressor_freq_entity`, `compressor_freq_sensor`), or water flow sensor (`flow_meter_entity`). Without one, the planner cannot see actual draw. The row names the four classes and the config key each
  would use; any one is enough. The row names the options step that holds
  them (Configure → Sensors & heat pump → Power and solar sensors); **Open
  settings** opens this integration's entry, whose **Configure** starts that
  flow, and **Dismiss** hides the row in this browser.

A row reads its own state: an advisor still learning says what it is waiting
for, and one that is unavailable says "This advice is unavailable right now".
Home Assistant hides an entity's attributes while it is unavailable, so that
row has no reason to show. While the first plan is still being calculated, this
row, the empty advisor text, the Health tab's Plan and Still learning rows and
the savings page's empty text all read "Waiting for the first plan." When there is nothing to do, the page says "Nothing
to do: the plan is already as cheap as your settings allow." While
the monthly savings sensor is unavailable, the savings page says that.

On a device too slow to calculate the price of a degree after every plan, the row says
when its figure was calculated, or that it is being calculated.

**More advice, once turned on** offers the price of a degree (while its tiles are off), wood-stove timing,
fuse size and compressor frequency, and the mixing valve's setting if you have such a valve and turned its sensor off. The first four are off by default, so the card never
reads their advice. A row goes once its advisor is there (for the fuse size,
once the monthly peak sensor publishes its advice), and a wood furnace or
compressor frequency sensor that is already configured is asked only to turn
the sensor on. Home Assistant cannot link straight to an options step, so each row names the step that enables it (for example Configure → Savings, grid & solar → Savings vs comfort for the price of a degree). **Open settings** opens this integration's entry, where **Configure** starts the flow.

Below the inbox, the page still ranks the temperature sensors you have *not*
configured, the way it did before:

- **Each ranked row carries its spread and an *estimated* badge.** The spread
  is in degrees the model's predictions can move — one unit, comparable
  between sensors. The line under the heading names what drove the replay:
  the mean electrical power your heat pump has measured where there is
  history, half its configured maximum otherwise.
- **Unpriced sensors appear below the ranked rows with reasons.** They cover the outdoor probe (weather entity), floor-return probe (feeds a state estimate, not a learned parameter), and hot-water probe (no estimate band). Listed rather than hidden, so a sensor you know is real
  cannot look forgotten.
- **Clicking a row acts.** The row opens the Setup page's assign picker for
  that exact slot, pre-opened — the one editing lane the card already owns.
  Adding the sensor is still your choice; the picker can be closed empty.

With no ranking to show, that part of the page says so, and that the ranking is
left out when every optional temperature sensor is configured; no empty table
is drawn.

## The health page

The **Health** tab answers "is the plan running on good data?" in one screen. The dialog header carries a matching pill on every tab: **All inputs fresh**, or **1 input problem** / **N input problems** in the warn colour. It counts every input the **Input Problem** sensor lists,
whatever the problem (stale, unavailable, out of range, ...); the input's row
on the Health page names which. The pill appears once that sensor has a state.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/card/health-dark.png">
  <img alt="The Health tab: a Plan column solved 12 minutes ago with the next solve, its 96 steps and the solve time, and a Still learning column with savings waiting for the first month with a booked saving; an Inputs row with a stale outdoor temperature sensor (its age and its limit) and fresh indoor and hot-water sensors; a What the model has learned block whose rows each carry a value, their evidence in words and a bar: house heat loss 142 W/K, not observable without a power or heat meter, solar gain at a window scale of 1.15 and still learning, hot-water tank cooling at 0.9 °C per hour, heat pump efficiency normal at a COP scale of 0.97, and a 24-bar internal-gains strip peaking around 18:00; a Something looks wrong? row with a Download diagnostics button, a Debug collection row with a Start button, and the six-item first-plan checklist, three ticked, with Assign on the power meter and Show on the insight sensors" src="img/card/health-light.png">
</picture>

*Everything here is read from the integration's sensors; the card computes no
figure of its own.* The page shows, top to bottom:

- **Plan**, beside **Still learning**. The plan row says when the plan was
  solved, when the next solve is due, how many steps it holds and how long the
  solve took (the Optimization Status sensor's `solve_time_ms`). Its pill reads
  **Stale** once the plan is past the limit the header's own status pill uses.
  **Still learning** lists default-enabled sensors waiting for evidence, with reasons in words. They cover savings (first month with a booked saving), heat pump COP (power meter plus runtime), prediction accuracy (first scored interval), and optimization score (first scored day). Home Assistant hides an unavailable entity's attributes, so the
  card cannot read the sensor's own `waiting_for` code and the reason is keyed
  by the sensor. The Input Problem sensor's `waiting_for` attribute lists them all. A sensor that has a value is not listed; with nothing waiting
  the block is absent.
- **Inputs.** One row per input the integration has read, with its age. A failing input states what is wrong in words: stale, unavailable, entity not found, not a number, outside its plausible range, unrecognised state, or not a yes/no flag. It also shows age and limit, so "2 h 10 min ago, limit 1 h" reads at a glance. A healthy input says how long ago it reported. The rows
  come from the Input Problem sensor's `problems` and `input_ages_minutes`
  attributes. The integration does not publish which fallback the plan uses
  for a failing input, so the page does not say.
- **What the model has learned.** Read from the **Learning Model Status**
  sensor's attributes, one row per learner with its value, its evidence in
  words and a bar:
  - **House heat loss** in W/K and how much faster or slower the house loses
    heat than the settings estimated. Without a power meter on the heat pump
    or a heat meter the row says *Not observable without a power or heat
    meter.* and its bar stays empty.
  - **Solar gain** as a window scale, with where its learning stands until
    the learner has the evidence it needs.
  - **Lower floor**, once learned: its share of the house-wide estimate, and
    how its own loss compares with the settings.
  - **Hot-water tank cooling** in °C per hour, on a plant with a tank.
  - **Heat pump efficiency**: shows *Normal* with COP scale and *No sign of degradation.* while the watch is quiet, plus *Measured by the heat meter.* when metered. When the watch alarms, it shows **Below its own history** in the warn colour. When COP cannot be measured, the value is a dash and the row says why: no heat reading, a pump-estimated heat or power reading, or no power meter. See [COP, and the tracking-error gate](how-it-works.md#cop-and-the-tracking-error-gate).
  - With internal-gains learning on, **Internal gains by hour**, a 24-bar
    strip of the learned gains per hour that names the peak.

  The block is absent while the sensor is unavailable. The counts are
  samples, not days: the learners count accepted observations. A learner still gathering evidence (house heat loss, solar gain, lower floor, internal gains) reports its progress. It shows whether it is waiting for suitable weather, its sample progress with estimated days left, or settling on its value. It reports a pause while held. After a space boost it names when learning resumes (12 hours after a two-hour boost, less after shorter ones, up to ~20 hours after eight hours), and Boost mode holds it while active. An open window or unusable input holds it until inputs recover.
- **Something looks wrong?** **Download diagnostics** saves the integration's
  diagnostics file for a bug report; if the card cannot fetch it, the button
  opens the integration's page in Home Assistant, whose menu has the same
  download. Home Assistant gives the file to administrators only, so any other
  user reads that an administrator can download it, in place of the button. The file holds the last diagnosis, the input states, a plan
  summary (counts and totals, no per-step series) and the learning view, with
  the token, the entry name, every `person.*`, `device_tracker.*` and `calendar.*` entity id and
  the location removed.
- **Debug collection.** Off until a bug report asks for one: **Start**
  records a week of cycles and minute readings into the diagnostics file, and the row counts the
  records and the days left. Once it has finished, the first press of
  **Start** only warns that starting again discards the finished collection;
  download the diagnostics first, then press it again.
- **First-plan checklist.** Ticks price source connected, weather forecast available (from Optimization Status counts), indoor temperature sensor, and heat pump control connected (switch, set-point, or frequency) from what the card can read. **Assign** on the power meter opens the Setup page's picker. The insight sensors that are off by default are mentioned
  without a count, because the card cannot see which are disabled; **Show**
  opens this integration's entity list, disabled entities included, where
  they can be turned on.

## The setup page

The enlarged view's **Setup** tab draws your heating system as a schematic:
each component is a flat card in the dashboard's own surface, border and
radius, titled with what it is and listing its sensors. A small disc on each card's top-right corner identifies its component type. Outside air shows a thermometer, the heat pump a fanned cabinet, and the mixing valve a bowtie. Tanks show a domed cylinder (with a drop for hot water), upper floor or house a radiator, and lower floor a slatted slab. Pipes carry small connection dots at their endpoints and a chevron
showing flow direction.

A house of zone groups has one box per zone instead of the floor boxes, with its
temperature, whether a thermometer measured it, and its target and lowest.

When a hot-water coil is configured in the wood furnace tank, the wood tank's disc is a spring, and the hot water tank names one of three states. It reads *refilled through a wood tank coil* when modelled, *coil configured, not modelled* when enabled outside the two-tank layout (dimmed spring, dashed pipe), and *no hot-water coil* otherwise. The coil's pipe — mains water on its way
into the hot water tank, not heating water — is the one pipe drawn in the
accent colour.

Every card ends with a **Configure** button naming a primary options page for
its inputs, for example *Heating system and heat storage*. Some sensor slots on
a box live on a different options page (for example *Sensors and entities* or
*Power and solar sensors*). Home Assistant cannot link straight to one options page, so the button opens this integration in **Settings → Devices & services**. From there, **Configure → Find a setting** (or the matching group) reaches both the named page and slots elsewhere; the line above the drawing notes this once.

These are three real layouts, drawn by the card's own renderer rather than by
hand — `HPO_QA_OUTDIR=docs/img/model HPO_QA_PREFIX=hydronic- node tests/setup_qa_render.mjs`,
the same script designers use to review the schematic.

**One buffer, wood furnace feeding it.** The wood tank charges the buffer; the
mixing valve serves both zones from there.

![The setup schematic for a single buffer tank: heat pump and wood furnace tank both feed the buffer, a mixing valve feeds the upper floor and the slab, and the heat pump also feeds a separate hot water tank](img/model/hydronic-single-buffer.svg)

**Two tanks on a four-way valve.** The wood tank feeds the valve directly
instead of the buffer, so the valve blends two sources and gains its own target
and outlet-temperature slots.

![The same house with the wood furnace tank feeding the four-way mixing valve directly rather than the buffer, and the valve carrying target and outlet temperature slots](img/model/hydronic-two-tank.svg)

**…and the wood tank pre-heating hot water through a coil.**

The wood tank's disc is a spring, the coil's pipe to the hot water tank is the accent pipe, and the hot water tank says it is refilled through the coil.

![The two-tank layout with an additional immersed coil connecting the wood furnace tank to the hot water tank: the wood tank's corner disc is a spring and the coil's pipe is drawn in the accent colour](img/model/hydronic-coil.svg)

Each card stretches with the sensor rows inside it, and every row is an
assignment slot: click a row — or tab to it and press
Enter or Space — to pick the entity that feeds it. Each row is a
`role="button"` target with a spoken label, and a picker opened from the
keyboard takes focus, so the whole page is usable without a pointer. An
empty slot is a sensor this setup could use and does not have; it is shown
on purpose.

Where the dialog is too narrow for three columns, as on a phone, the cards stack in one column with the pipes down its left side. A layout you have arranged yourself, and the layout editor, keep three columns and scroll sideways.

The layout editor works unchanged: dragging boxes and drawing or removing connections re-renders the schematic live. Decorations get out of the way while editing, hiding pipe dots and flow chevrons so pipes are easier to grab. Only a drawing that matches a supported
layout can be saved, and the page says which one it matched, or what the
closest one is missing. Colors follow your Home Assistant theme in both
light and dark mode.

### The process view

**BETA:** The Process (Process Flow) schematic view is currently **BETA**:
its drawing can still change between releases. The same drawing can also be
placed on a dashboard, see
[The process view as its own card](#the-process-view-as-its-own-card).

A **Setup | Process** switch sits at the top of the Setup tab; Setup is the
default and unchanged. **Process** draws the configured plant as a process mimic. Tanks appear as temperature-tinted domed vessels alongside the heat pump, wood boiler, charging pump, circulation pumps, and 3-way, 4-way and diverter valve symbols. The house sits on the right with one floor per zone and its radiators or underfloor loop. The drawing is derived from your configuration to fit any supported install. A missing buffer appears as a dashed header captioned "no buffer configured", and two tanks show top and bottom joining pipes only when set. While any plumbing answer is unset and drawn in its typical form, the legend adds "typical plumbing (not configured)". On two-tank layouts the card offers up to four plumbing controls under the drawing. They are **How the tanks are joined** (`separate` or `joined top and bottom`), **Heat pump inlet** (`buffer bottom` or `bottom joining pipe`), **Hot-water exchanger** (`coil` or `jacket`), and **Save plumbing**.

Every tank is drawn at one scale from its configured volume, printed at its
foot: two 750 L tanks are the same size, and a 300 L tank is visibly smaller.
Below 200 L and above 1000 L the drawing stops at the smallest and largest
readable size; the legend names those two volumes. An external hot-water station stores nothing, so it has no
litres. The column inside a tank is a gauge of its
temperature, the mean of the top and bottom sensors where it has both.

The figure on the heat pump is the same heat output as in the strip above the
plant, and its electricity is written under it as `electric`. When the heat
pump's operating mode reads as cooling, its status says `cooling`, the Cooling
box is marked as running and the strip names the figure "Cooling output". A mode
the integration cannot read is never shown as cooling.

A house circulation pump with no sensor of its own (neither a pump entity nor a
house flow meter) is taken as always on: it draws as running and its flow is
marked `assumed`. A pump you monitor keeps its reading: the flow meter's where
there is one, else the state its entity reports.

Pipes are thin solid cased lines coloured by sensor temperature (neutral grey without one, except blue cold mains). They use rounded elbows, tee dots at connecting junctions, and bridge cutouts at non-connecting crossings.
Each valve is drawn as one triangle per way, meeting in the middle: three for a
3-way valve or a diverter, four for a 4-way valve. A **filled** triangle marks an open way in the meeting pipe's colour, so a mixing valve shows a warm inlet, a cooler one and their mix. Without a temperature reading, both pipe and way stay neutral grey. An **outlined** triangle is closed or has
no water moving through it. The valve and its pipes are read from the same flow, so a filled way always has a
moving pipe on it. A mixing valve that is part-way open has both inlets filled;
an inlet that carries less than 0.6 L/min counts as closed. The line under the
drawing says the same in words, for example `Diverter: Open AB + A`, with
`(assumed)` where no sensor confirms the flow or the valve's position. So a
mixing valve that no sensor places is still filled while water is taken to move
through it, and marked. A valve at rest reads `no flow`, and one whose pump's
sensors give nothing reads `no reading` or `not configured`, with every way
outlined.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/card/process-valves-dark.png">
  <img src="img/card/process-valves-light.png" alt="Four close-ups of valves from the process view. The diverter while heating: the ways AB and A are filled in their pipes' colours, B is an outline. The diverter while charging hot water: AB and B are filled, A is an outline. The 4-way valve on the wood tank: A, C and AB are filled, B is an outline. The 4-way valve with the pumps stopped: all four ways are outlines.">
</picture>

Subtle animated dashes and static arrowheads show flow direction and speed, stopping when nothing flows, while a standing pipe is pale with a thin outline. An open ring marks where cold water enters and hot water leaves. With reduced motion enabled, the dashes stay still. A strip of figures above the plant shows outdoor temperature, heat output, and live COP (from a direct COP sensor when assigned, or calculated where heat output is not assumed). It also shows buffer and wood-tank heat stored above house return, hot water with its set-point, and indoor temperature.
A temperature ramp bar and compact mass-balance readout strip below the diagram
show the flow provenance (`measured`, `set`, `assumed`, or `calculated`) and
confirm tee conservation. An unassigned sensor shows "—" and "not configured", and an unreadable assigned one shows "—" and "no reading", never a made-up value. The stored-heat tile hides without a house return sensor or sized store, and the COP tile hides without a COP or electrical power sensor. No COP is calculated while cooling or while the heat
pump gives no heat, as in a defrost. On desktop the diagram scales cleanly to fit the
dialog; on tablet and phone viewports it keeps a legible minimum width and
scrolls sideways, with a hint above the drawing while it does.

## The process view as its own card

This card is optional: it puts the process view on a dashboard in addition to
its place on the [Setup tab](#the-process-view), which stays as it is. You have
the card only if you add it. Like the view on the Setup tab it is **BETA**.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/card/process-card-dark.png">
  <img src="img/card/process-card-light.png" alt="The process card on a dashboard. A strip of six figures shows outdoor temperature, heat output, COP, stored heat, hot water and indoor temperature. Under it the plant is drawn from left to right: wood boiler, wood tank, 4-way valve, buffer tank, heat pump, diverter, hot-water tank and a house with two floors. Below are the temperature ramp, the flow figures and the legend.">
</picture>

It shows a title with the BETA mark, the strip of figures, the drawing, the
temperature ramp, the flow figures and the legend. It is the same drawing as on
the Setup tab, so everything in [The process view](#the-process-view) holds here
too.

### Adding it

1. Open the dashboard and choose **Edit dashboard**.
2. Choose **Add card**, open the **By card** tab and type `heat pump` in the
   search box.
3. Pick **Heat Pump Optimizer Process Card**.
4. Change the title or the figures if you like, then choose **Save**.

![Home Assistant's card picker with "heat pump" in the search box. It lists two cards, Heat Pump Optimizer Card and Heat Pump Optimizer Process Card, each with a preview.](img/card/process-card-picker.png)

There is nothing more to install: the card comes in the same file as the main
card. If the picker does not list it, reload the browser without its cache.

In YAML:

```yaml
type: custom:heatpump-optimizer-process-card
title: Boiler room      # optional
show_stats: true        # optional
```

| Option | Type | Default | Description |
|---|---|---|---|
| `type` | string | — | Must be `custom:heatpump-optimizer-process-card`. |
| `title` | string | localized | Header text. Left out, it reads `Process` in the language of your Home Assistant. An empty string shows no text. |
| `space_entity` | string | found by itself | The space-heating plan sensor, which carries the description of your system. Set it only if you run the integration for more than one heat pump. |
| `show_stats` | boolean | `true` | Show the strip of figures above the drawing. |

### Size

In a **sections** view the card takes a full section and is as tall as the
drawing. You can make it narrower in the card's **Layout** tab, down to half a
section, or wider by giving its section more columns. In a **panel** view it
uses the whole width. Where the card is narrower than the drawing can be read,
as on a phone, the drawing keeps its size and scrolls sideways, with a hint above it.

### What it does not do

The card only shows. It changes no setting, starts nothing and has no
buttons. Assigning sensors and the plumbing answers stay on
the Setup tab of the main card. It redraws when a value it shows has changed.
The flow dashes stand still while the card is scrolled out of sight, and always
when your system asks for reduced motion.

Until the integration has published a description of your system, the card says so
and names the sensor it is waiting for.

## Keyboard and screen readers

Everything clickable is a real button: legend chips, expandable Plan by reason and Why now headers, and the header expand button. So are the overlay close button, its **Plan**, **Setup**, **Savings**, **Advisor** and **Health** tabs, zoom controls, and schedule editor buttons. They
take focus in reading order and carry spoken labels rather than relying on
their glyphs — the zoom controls announce themselves as "Zoom out", "Zoom in"
and "Show the whole plan". The time and temperature inputs in the schedule
editor are labelled the same way.

The overlay is a native `<dialog>` opened with `showModal()`, so the browser traps focus and closes it on Escape. It is labelled with the card's title, and its five pages (Plan, Setup, Savings, Advisor, Health) form a `role="tablist"` with `aria-selected`. An open slot menu
or sensor picker takes the first Escape itself and leaves the view open.

The plan's editable slots and the setup page's assignment rows are covered
above, under [Editing without a pointer](#editing-without-a-pointer) and
[The setup page](#the-setup-page).

The process view's drawing carries one spoken label, which names the open ways of
each valve.

The zoom controls' fade-in and the process view's moving dashes are dropped
entirely when the browser reports `prefers-reduced-motion: reduce`.

## Installation

### Automatic (recommended)

When you install the integration through the Home Assistant Marketplace (HACS
before 2026.11) and add a config entry, the card is
served and registered automatically:

1. The integration exposes the JS at `/heatpump_optimizer_static/heatpump-optimizer-card.js`.
2. If your dashboards use **storage mode** (the default UI-managed dashboards),
   the Lovelace resource is registered for you on setup.
3. Reload your browser (hard refresh) so the new resource is loaded, then add a
   card and pick **Heat Pump Optimizer Card**. The picker previews it, and
   picking it opens the card's own visual editor — see [Configuring the card in
   the UI](#configuring-the-card-in-the-ui). You can also paste one of the YAML
   examples below.

If you don't see the card in the picker, hard-refresh the browser (the resource
is cache-busted by integration version, but the browser may still hold an old
module).

### Manual resource registration (fallback)

If your dashboards are in **YAML mode**, or automatic registration failed for any
reason, add the resource yourself.

**UI (storage mode):** Settings → Dashboards → ⋮ → Resources → Add resource

- URL: `/heatpump_optimizer_static/heatpump-optimizer-card.js`
- Resource type: **JavaScript Module**

**YAML mode:** add to your `configuration.yaml` / dashboard YAML:

```yaml
lovelace:
  mode: yaml
  resources:
    - url: /heatpump_optimizer_static/heatpump-optimizer-card.js
      type: module
```

Restart or reload the dashboard afterwards.

### If an upgrade seems to change nothing

Only one copy of the card can be active: a custom element name can be claimed
once per page, and the first copy to load keeps it. A second copy — usually a
manual install left under `/local/` — therefore wins
permanently, and every upgrade after it loads and is ignored. New features
appear to be missing even though the files on disk are current.

To check, open the browser console and reload the dashboard. The card prints
its version on load:

```
 heatpump-optimizer-card  v<version>
```

where `<version>` is the card's own version. It is rewritten to match on every
release the integration stamps — the release step edits the card file itself,
so the banner and the integration version move together. If the banner is older than
the integration version you installed, a stale copy of the card is loading.

If it is older than that, or an error mentions a duplicate registration, go to
Settings → Dashboards → ⋮ → Resources and remove every entry for this card
except the one under `/heatpump_optimizer_static/`. The card logs an error naming both versions when a second copy wins registration. The integration also logs a warning when it finds a second Lovelace resource pointing at another copy of this card file.

## Configuring the card in the UI

The card ships its own visual editor, so **Edit dashboard → the card's pencil**
gives you a form rather than raw YAML. It lives in the same file as the card — one resource, no build step, and no second chunk that can fail alone. Built on Home Assistant's `ha-form`, its pickers, toggles and number boxes match the rest of the frontend.

The form offers every documented option:

- **Title**, as free text.
- **The three plan sensors**, as entity pickers filtered to this integration's
  own sensors rather than to every sensor in the house.
- **Hours to show**, as a number box stepping whole hours from 1 to 168.
- **Show the schedule editor**, **Show the headline stats** and **Show the boost
  controls**, as toggles.
- **Show scenario savings column**, as a toggle, offered only when scenario
  savings is active or the key is already set in the card's config.
- **Currency**, as a dropdown of the likely codes that still accepts any other
  ISO code typed in.
- **Series shown by default**, as an expandable group of one toggle per
  series, labelled with the same names the legend uses.

Field labels follow the frontend language, like the rest of the card. An
**Hours to show** or **Currency** value the card would refuse stays in the form
with the error under it, and is not saved.

What it writes back is deliberately the leanest config that means what you
chose. The form displays every default filled in so each toggle reads as its effective value, but keys matching defaults and emptied fields are dropped before saving. Only non-default series choices are stored: a series turned *off*, or a heat price series turned *on*. Switch to the YAML view afterwards and you see what you actually
changed, not a transcript of every default. The one exception is `title`: an
empty title is a legitimate setting (it renders no header text), so an
explicitly configured empty title survives edits to other fields.

## Configuration options

Everything the editor offers can also be written by hand.

```yaml
type: custom:heatpump-optimizer-card
title: Heat pump plan                    # optional, default is localized
space_entity: sensor.heat_pump_optimizer_plan_space_heating  # optional, auto-detected
dhw_entity: sensor.heat_pump_optimizer_plan_dhw_heating      # optional, auto-detected
solar_entity: sensor.heat_pump_optimizer_solar_irradiance    # optional, auto-detected
hours: 24                                # optional, hours forward to plot, default 24
what_if: true                            # optional, schedule editor in the enlarged view
show_stats: true                         # optional, headline row under the header
show_boost: true                         # optional, the boost row under the tiles
show_scenario_savings: true              # optional, scenario column when enabled
currency: SEK                            # optional, used only where the plan sensors publish none
series:                                  # optional, initial per-series visibility
  price: true
  dhw_slots: true
  space_slots: true
  actioned: true
  quiet_silent: true
  quiet_off: true
  outdoor: true
  dhw_temp: true
  house_temp: true
  solar: true
  heat_space: false
  heat_dhw: false
  heat_source: false
```

| Option         | Type    | Default                        | Description |
|----------------|---------|--------------------------------|-------------|
| `type`         | string  | —                              | Must be `custom:heatpump-optimizer-card`. |
| `title`        | string  | localized                      | Card header text. Left out, it is the built-in default for the frontend language (`Heat pump plan`, `Värmepumpsplan`, `Wärmepumpenplan`). An explicit empty string renders no header text. |
| `space_entity` | string  | `sensor.heat_pump_optimizer_plan_space_heating`, else auto-detected | Entity id of the space-heating plan sensor (its `forecast` attribute supplies `price`, `outdoor`, `space_power`, `room`, `upper`, `lower`, `heat_price`, `heat_source_price`; with zone groups also its `zones` rows and `zone_forecast` series). If set to an existing sensor that is not a space plan sensor, the card warns naming `space_entity` and falls back to discovery when available. |
| `dhw_entity`   | string  | `sensor.heat_pump_optimizer_plan_dhw_heating`, else auto-detected | Entity id of the DHW plan sensor (its `forecast` attribute supplies `dhw_power`, `dhw_temp`, the `dhw_temp_lo`/`dhw_temp_hi` expected-error band, its own `heat_price`, and `price`/`outdoor` fallbacks). If set to an existing sensor that is not a DHW plan sensor, the card warns naming `dhw_entity` and falls back to discovery when available. |
| `solar_entity` | string  | `sensor.heat_pump_optimizer_solar_irradiance`, else auto-detected | Entity id of the solar irradiance sensor (its `forecast` attribute supplies `ghi`). If set to an existing sensor that is not a solar plan sensor, the card warns naming `solar_entity` and falls back to discovery when available. |
| `hours`        | number  | `24`                           | How many hours forward to plot. Must be from `1` to `168`: the visual editor's box steps whole hours from that same floor, and a YAML value below or above the range is refused rather than plotted. |
| `what_if`      | boolean | `true`                         | Show the slot lanes and schedule editor in the enlarged view. Editing is local to the card; only the Simulate, Save and Apply buttons reach Home Assistant. |
| `currency`     | string  | plan sensor's, else HA's, else `SEK` | Three-letter ISO-4217 currency code (case-insensitive, normalized to uppercase; invalid values are refused by `setConfig`). Unit shown on the price axis and cost figures. The card first uses the currency the integration publishes on the plan sensors, then this key, then Home Assistant's configured currency, then `SEK`. This key fills in only where the plan sensors publish no currency, before Home Assistant's and `SEK`. It relabels rather than converts, and it does not relabel a savings figure: the headline and the savings page keep the unit their own sensor declares. |
| `show_stats`   | boolean | `true`                         | Show the stat tiles strip above the drawing and the headline row (projected savings, optimization score, plan narrative) under the card header. It hides itself, entirely, when the backend publishes none of those sensors. |
| `show_boost`   | boolean | `true`                         | Show the boost row under the tiles and on the Plan page. It is drawn only for the boost switches of this card's heat pump. |
| `show_scenario_savings` | boolean | `true` (when scenario enabled) | Default visibility of the optional **Scenario savings** column on the Savings page; omitted from the visual editor unless scenario savings is active or explicitly configured. |
| `series`       | map     | all `true` but `heat_space`, `heat_dhw`, and `heat_source` | Initial visibility per series key. Keys: `price`, `dhw_slots`, `space_slots`, `actioned`, `quiet_silent`, `quiet_off`, `outdoor`, `dhw_temp`, `house_temp`, `solar`, `heat_space`, `heat_dhw`, `heat_source`. The three heat price series start hidden. |

### Entity discovery

The plan sensors pin the object id `sensor.heat_pump_optimizer_*`, so the
prefix is fixed regardless of the device name. A stock install produces
`sensor.heat_pump_optimizer_plan_space_heating` and
`sensor.heat_pump_optimizer_plan_dhw_heating`. Home Assistant keeps an
entity's registry id once it is assigned, so an entry registered with the other
suffix order, ending `_space_heating_plan` and `_dhw_heating_plan`, keeps those
ids; the card resolves both.

You normally do not need to configure either option. The card resolves entities
in this order:

1. The id you configured, if that entity exists.
2. Any `sensor` whose `plan_kind` attribute is `space`, `dhw` or `solar`. This
   is a stable marker published by the integration, so renaming an entity does
   not break the card.
3. Any `sensor` whose id ends in `plan_space_heating` / `plan_dhw_heating` /
   `solar_irradiance`, or in the other suffix order, `space_heating_plan` /
   `dhw_heating_plan`.

If nothing is found the card names the id it looked for, so check
**Developer Tools → States** and set the option explicitly.

Toggle state is remembered in the browser's `localStorage`, so it survives page
reloads. The key combines the config's space and hot-water entity ids (or defaults) with the card's `title` and `hours` — its config identity, not just data sources. A 24-hour wall-panel card and a 48-hour card for the same sensors thus keep separate toggles. Toggles stored under a key of the entity ids alone
are read once as a fallback, so they are kept.
Writes always go to the full key.

The `series` option only sets the *initial* visibility the first time the card
is shown.

Invalid configuration — an out-of-range `hours`, non-string entity ids or
`title`, a non-boolean `what_if`, `show_stats` or series visibility, an unknown
series key — raises a descriptive error, as Lovelace expects. Those messages are
localized like the rest of the card.

## Example configs

### Minimal

```yaml
type: custom:heatpump-optimizer-card
```

### Custom entities and a shorter horizon

```yaml
type: custom:heatpump-optimizer-card
title: Heating plan (next 12 h)
space_entity: sensor.villa_space_heating_plan
dhw_entity: sensor.villa_dhw_heating_plan
hours: 12
```

### Price and power focus (temperatures hidden by default)

```yaml
type: custom:heatpump-optimizer-card
title: When will it heat?
hours: 24
series:
  price: true
  dhw_slots: true
  space_slots: true
  outdoor: false
  dhw_temp: false
  house_temp: false
```

## Behaviour when data is missing

If a sensor is missing, `unavailable`, or its `forecast` is empty, the card shows
a friendly message instead of throwing. Series whose sensor has no data are
rendered as disabled (greyed-out) legend chips.
