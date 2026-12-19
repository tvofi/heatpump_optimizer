# D17 slice 3, seat `bp`: blueprints (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674)

Enumerator: `python3 tools/audit/enumerate.py d17-features --kind blueprint` gives 5 lines. Examined 5, not reached 0.
Exposure: read README.md (Blueprints section), docs/automations.md, docs/configuration.md:1281, the blueprints, and tests/entities.py / tests/wood_advisor.py for their builders (not used as oracle).
Worktree: `$S/wt-bp` (detached at baseline; no on-disk edits, `git status` clean). Every harness is run from the repo root as `PYTHONPATH=tests/hastub python3 $S/out/harnesses/<name>.py`. Jinja2 is not installed on this box, so each harness pip-installs it into its own `tempfile.mkdtemp` (network needed). Home Assistant's `round` filter is emulated as HA's `forgiving_round`: it raises on a non-number when no default is given and returns an int at precision 0.

Shared evidence harness: `bp_refs.py` checks every reference the five blueprints make against a real coordinator: main fuse 16 A, a house meter, a priced wood house, one solve, all platforms through `async_setup_entry`, and an `apply_manual_plan` through the registered schema. It checks against `notifier.EVENT_DATA` and the events `Notifier.handle` actually fires, and against the registered service schemas. Baseline: `RESULT references_checked=37 unresolved=0`. `--perturb` renames the wood sensor's `lighting_start`: `unresolved=1`, `wood_daily_sends=0`.

## 1. charge_ev_from_grid_headroom.yaml
- **Documented effect** (blueprint description; README.md:936; docs/automations.md:12-56): it starts the charger switch when the Cost Power Headroom sensor rises above the start threshold and stops it when the sensor falls below the stop threshold. The sensor is min(fuse, capacity threshold) minus the house draw, clamped at 0, in kW, and needs a fuse or a capacity tariff.
- **Oracle:** with a 16 A fuse and a house meter at 2.0, then 9.5, then 2.0 kW, the sensor reads in kW above 5, then below 2, then above 5. The blueprint's numeric_state triggers and choose then call turn_on, turn_off, turn_on.
- **Ran:** `bp_refs.py`. The series was [9.04, 1.54, 9.04] kW, unit kW, giving `['switch.turn_on','switch.turn_off','switch.turn_on']`, so `RESULT ev_on_off_on=1`. The default entity id resolves.
- **Verdict:** non-finding.

## 2. economy_mode_on_price_peak.yaml
- **Documented effect** (blueprint description; README.md:937; docs/automations.md:58-104): when the current price crosses the threshold it calls `heatpump_optimizer.set_mode` with the selected mode (auto, comfort, economy, boost or off), and with the normal mode when the price falls back. It acts on every loaded entry and requests a fresh solve straight away.
- **Oracle:** the price sensor publishes a number in `<currency>/kWh`. Each of the five selectable modes passes `SERVICE_SCHEMA_SET_MODE` and sets the coordinator's mode. Each call requests a refresh, and the payload `mode` follows.
- **Ran:** `bp_refs.py`. The price was 0.3 SEK/kWh. The modes after the calls were [economy, auto, comfort, boost, off]. There were 6 refresh requests for 6 calls, and payload mode was economy, so `RESULT economy_set_mode=1`.
- **Verdict:** non-finding for the blueprint. See lead L1 on the size of economy's effect in the plan.

## 3. notifications.yaml
- **Documented effect** (blueprint description and inputs; README.md:939; docs/automations.md:133-182): it sends each of the five documented events to one notify target, with a switch per event. Quiet hours hold back everything but the comfort alert, and an event inside quiet hours is dropped. For a wood house the receipt says the saving subtracts an estimated firewood cost, or that it includes wood's heat and firewood's cost is not counted.
- **Oracle and ran:**
  - All 5 event types and every `data.X` the messages read are in `EVENT_DATA` (`bp_refs.py`, unresolved=0).
  - The real `comfort_at_risk` and `manual_plan_released` events render (`notify_events_render=1`).
  - The quiet-hours template is right on 7 cases, including past midnight and equal times meaning none (`quiet_hours=1`).
- **Verdict:** two findings.
  - **D17-k3-bp-2:** the wood "not counted" sentence can never be reached. In `bp_woodnote.py` the not-counted arm gives 0 at baseline and 1 under `--perturb`.
  - **D17-k3-bp-3:** an input_stale event with a null `age_minutes` (an input stamped ahead of the clock) breaks rendering, and no notification is sent. In `bp_stalenull.py` the "ahead" arm renders 0 at baseline and 1 under `--perturb`. The null control (an input 8 h old) renders 1.

## 4. notify_on_manual_plan.yaml
- **Documented effect** (blueprint description; README.md:938; docs/automations.md:106-131, "This fires a notification when one appears"): one persistent notification when an apply_manual_plan override takes effect, naming its expiry.
- **Oracle:** one notification per override over the solves while it is in force.
- **Ran:** `bp_manualspam.py`, 8 solves 30 min apart. The cold house, where safety releases slots, sent `notifications_cold=8`. The mild house, where nothing is released, sent `notifications_mild=1`. Under `--perturb` the cold house sent `notifications_cold=1`. `released_space` step indices are relative to each solve, so the attribute changes at every solve.
- **Verdict:** finding **D17-k3-bp-1**. The references resolve: the `manual_override.expires_at` row in bp_refs passes.

## 5. notify_wood_cheaper_window.yaml
- **Documented effect** (blueprint description; README.md:940; docs/automations.md:183; docs/configuration.md:1281): one phone notification at the send time on a day with a cheaper window, naming today's windows and the lighting window. It sends an optional follow-up when a replan brings a not-yet-open window that overlaps none before. It sends nothing on a day with none.
- **Oracle:** on a real priced wood house at 06:00, the binary sensor carries `cheaper_windows`, `lighting_start` and `lighting_end`, and the daily path sends a message with those times. Across closed-loop replans (06:00 to 15:00, every 30 min), a follow-up goes only for a new non-overlapping window that has not opened yet.
- **Ran:** `bp_refs.py`. The daily message was "Firewood is cheaper than the heat pump 13:00–15:15. Light the furnace between 12:00 and 13:00." through `notify.mobile_app_pixel_8` (`wood_daily_sends=1`). The attribute changed 11 times over the replans and sent 1 follow-up, for the 11:00 replan's new 17:45-18:00 window. That one overlaps no earlier window and is in the documented case.
- **Verdict:** non-finding. A caveat goes to lead L3.

## Leads for other seats (not findings, no harness of record)
- **L1** (D17 seat for `set_mode` / economy, or D0). File `coordinator.py:6184` `_floor_widening`; `away.py:435`. In 6 open-loop solves at -8 to +5 °C the coldest planned room in economy was only 0.1 to 0.17 °C below auto's, and never under the 19 °C floor. The docs promise "up to 1.5 °C below the comfort floor", which is an upper bound, so this is not measured as a defect. Separately, `notifier._comfort` compares against the published `min_temperature`, which away mode folds (`_fold_away`) and economy does not. A plan that used economy's widening would raise comfort_at_risk, sent through quiet hours. It was not observed to fire, because the plans never used the widening.
- **L2** (D16 / notifier owner). File `notifier.py:136-157` `_comfort`. The state `bp_refs.py` reaches (manual plan with safety-released slots, re-solved at 06:00) had a coldest step of 18.9917 against a floor of 19.0. The comfort alert fired and the blueprint rendered "The plan expects 19.0 °C at 04:30, below your 19.0 °C minimum." The comparison is strict and has no tolerance, and the message rounds the value. In ordinary closed-loop runs without a manual plan the plan kept a margin of at least 0.15 °C (0 occurrences), so the cell was not isolated.
- **L3** (D17 wood seat / D5). File `blueprints/automation/notify_wood_cheaper_window.yaml` follow-up condition. The input text says a window "which still overlaps one already announced, sends nothing", but the template compares only with the immediately previous attribute. If windows go to [] and back, an announced window is announced again: an open-loop replay with the room held fixed sent 5 follow-ups in 9 h. It did not reproduce in closed loop.
- **L4** (D4 wording). File `notifications.yaml:166-168` "Input gone stale". `data.input` is the config key (e.g. "The indoor_temp_entity input has not updated for 480 min"), not a sensor name.
- **L5** (D17 manual-plan / card). File `coordinator.py:2528-2533`. The `released_space`/`released_dhw` step numbers in the attribute and in the `manual_plan_released` event's `steps` are relative to the solve that made them. They are stale (shifted by 2 per 30-min solve) as soon as the next solve runs. The event table documents them as "the released step numbers when it fired".

## Counts
Examined 5 of 5. Findings 3 (bp-1 medium, bp-2 low, bp-3 low). Non-findings: items 1, 2 and 5 in full, and item 3's other references, rendering and quiet hours. Not reached 0.
