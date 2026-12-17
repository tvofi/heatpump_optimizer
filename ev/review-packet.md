# Review packet #4328
head: 8f60f0ab1b29b5ce271b5d4209116ce963479e7f
base: 173db73555bcffc771bffa235a073468fe63deec

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=154159115892 success
arch-score / arch-score id=154216733890 success
budget-raise-gate / budget-raise-gate id=154216654371 success
cancel-superseded id=154216733063 success
codeql id=154216725711 skipped
codeql / Analyze (actions) id=154158974754 success
codeql / Analyze (javascript-typescript) id=154158974655 success
codeql / Analyze (python) id=154158974717 success
gate id=154216652845 failure
governance id=154216747161 skipped
governance / env-matrix id=154158974781 success
governance / instrument-self-tests id=154158974765 success
governance / policy-docs id=154158974787 success
governance / record id=154158977827 skipped
governance / wave-script id=154158975037 success
hassfest id=154216717070 skipped
hassfest / hassfest id=154158974809 success
kernel-points id=154216718452 skipped
pr-contract id=154216653924 skipped
pr-contract / pr-contract id=154214580462 failure
prelude id=154216652648 success
sweep-self id=154218067160 skipped
tests id=154216725970 skipped
tests / arch-instrument id=154159719953 success
tests / briefs id=154158974836 success
tests / browser id=154159719816 success
tests / ci-ratchet id=154213683504 skipped
tests / claims-autofix id=154170706997 skipped
tests / closure-scope id=154158974949 success
tests / closures id=154159719985 success
tests / closures-autofix id=154187846689 skipped
tests / coverage id=154159719721 cancelled
tests / coverage-ratchet id=154213679741 failure
tests / fast (3.14, 1/4) id=154159720015 success
tests / fast (3.14, 2/4) id=154159719782 success
tests / fast (3.14, 3/4) id=154159719809 success
tests / fast (3.14, 4/4) id=154159720152 success
tests / graders-head-copy id=154213679754 success
tests / lane-proofs id=154213679701 success
tests / mutation id=154158974940 success
tests / mutation-autofix id=154159580439 skipped
tests / mutation-pins id=154159578590 skipped
tests / nightly-ha id=154159723482 skipped
tests / nightly-status id=154158975056 failure
tests / replay id=154159722699 skipped
tests / typing id=154159719758 success
validate id=154216706477 skipped
validate / validate-hacs id=154158974678 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4328's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
red-unanswered: concluded red check `pr-contract / pr-contract` is not named in ## Red checks
red-unanswered: concluded red check `tests / coverage` is not named in ## Red checks
red-unanswered: concluded red check `tests / coverage-ratchet` is not named in ## Red checks
required-red: required context `gate` concluded failure at 8f60f0ab1b29b5ce271b5d4209116ce963479e7f (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4328's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
none

## carry_audit at the head
NOTE body item a9eca258: R11-AI-SETUP-ASSISTANT-P3: R11-AI-SETUP-ASSISTANT-P3 resolved on origin/handoff/audit-r11-roster
NOTE body item d4dc0a54: R11-DOCS-TRUTH-AUDIT: R11-DOCS-TRUTH-AUDIT resolved on origin/handoff/audit-r11-roster
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PYTHONPATH=tests/hastub:tests:custom_components python3 tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py
             `dev/audit/rounds/round4/D6/claims.py` is in the tree at this head
  ok         tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/md_tables.mjs
             `tests/md_tables.mjs` is in the tree at this head
  ok         tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         tests/plan_view.py
             `tests/plan_view.py` is in the tree at this head
  ok         tests/wood_advisor.py
             `tests/wood_advisor.py` is in the tree at this head
  ok         tests/card_drift.mjs
             `tests/card_drift.mjs` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)
             `tests/closure.py` is in the tree at this head

FIGURES: 12 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/README.md b/README.md
index 69d8f0df9d..41d60f6c59 100644
--- a/README.md
+++ b/README.md
@@ -244,7 +244,8 @@ Control goes through ordinary Home Assistant entities, in three kinds: the
 on/off switch, the heat curve (reached one of three ways, a row each below) and
 the compressor frequency. Each kind is optional, the three kinds are independent
 of each other, and with none of them configured "the plan is published on sensors for your own automations to
-act on" — pricing and planning without actuating anything.
+act on" — pricing and planning without actuating anything, as long as *Pump duty
+control*, below, stays Off.
 
 | Control path | You provide | The optimizer writes |
 |---|---|---|
@@ -254,6 +255,10 @@ act on" — pricing and planning without actuating anything.
 | **Heat curve, stored parameter** | a controller with no volatile offset, whose stored curve setting is a `number` entity (kind *persistent*) | its value before the first write plus the displace, within ±3 K and at most 12 writes a day by default; that value written back when the optimizer is turned off or unloaded |
 | **Compressor frequency** | the compressor frequency exposed as a `number` entity (typically from Modbus or ESPHome) | the recommended frequency via `number.set_value` — but only once you switch the mode to Control |
 
+Beside these, *Pump duty control* on the **Heat pump telemetry** page (Off by
+default; Off, Observe or Control) writes the pump's own operating-mode entity
+and space-heating set-point entity on every plan step once it is set to Control.
+
 Which features each install gets — by its hot-water tank, mixing valve,
 buffer, wood or other secondary heat, cooling circuit, indoor sensor, room
 list, zones and control path —
@@ -290,7 +295,7 @@ list below is what no install gets, and the limits of each path:
   states, and it may turn the pump off during expensive hours. It is the
   broadest path — any on/off `switch` will do, and the only kind of control
   that needs nothing from the pump's electronics — but any control finer than
-  on-and-off needs the heat curve or the compressor frequency.
+  on-and-off needs the heat curve, the compressor frequency or pump duty control.
 - **Heat-curve control needs MQTT or a `number` entity on your controller.**
   Over MQTT, publishing goes through Home Assistant's own `mqtt.publish`
   service, "so the MQTT integration has to be set up"; the two command topics
@@ -397,9 +402,9 @@ things are left behind on purpose, because deleting them is your call:
   removal: a heat-curve entity is the one exception, written back when the
   integration unloads (0 for an offset, the value it held before the first
   write for a stored parameter).
-- **The learned state.** Every entry keeps its learners and ledgers in thirteen files
-  under `.storage/` in your configuration directory, and Home Assistant does not
-  delete an integration's store files with the entry:
+- **The learned state.** Every entry keeps its learners and ledgers in 21 files under `.storage/`
+  in your configuration directory, and Home Assistant does not delete an
+  integration's store files with the entry:
   `heatpump_optimizer_<entry id>_thermal_learning`,
   `heatpump_optimizer_<entry id>_price_model`,
   `heatpump_optimizer_<entry id>_accuracy`,
@@ -411,9 +416,25 @@ things are left behind on purpose, because deleting them is your call:
   `heatpump_optimizer_<entry id>_dhw_legionella`,
   `heatpump_optimizer_<entry id>_manual_plan`,
   `heatpump_optimizer_<entry id>_away`,
-  `heatpump_optimizer_<entry id>_boost` and
+  `heatpump_optimizer_<entry id>_boost`,
   `heatpump_optimizer_<entry id>_hybrid_source` (written only with a hybrid
-  second heat source configured). Delete them by hand for a clean
+  second heat source configured),
+  `heatpump_optimizer_<entry id>_pump_duty` (which commands the integration
+  wrote to the pump and its duty log),
+  `heatpump_optimizer_<entry id>_duty_switch` (what it learned about the pump's
+  duty switching),
+  `heatpump_optimizer_<entry id>_off_restore` (the values to put back on
+  devices it overrode while Off, stale or cooling),
+  `heatpump_optimizer_<entry id>_notifier` (the notifications already sent, so a
+  restart does not repeat them),
+  `heatpump_optimizer_<entry id>_slab_state` (the last floor-slab temperature
+  estimate),
+  `heatpump_optimizer_<entry id>_room_history` (14 days of room temperatures,
+  written only with room sensors configured),
+  `heatpump_optimizer_<entry id>_fault_log` (the heat pump's faults, written
+  only with a fault sensor configured) and
+  `heatpump_optimizer_<entry id>_debug` (the debug collector's week of records,
+  written only while debug collection is on). Delete them by hand for a clean
   slate; a re-added entry gets a new id and never reads them.
 - **The dashboard card.** The Lovelace resource the integration registered,
   `/heatpump_optimizer_static/heatpump-optimizer-card.js`, stays in
@@ -521,7 +542,9 @@ radiator power fraction and the orientation factor — is on **Advanced settings
 → Two-zone model**; buffer tank volume is on **Heating system and heat
 storage**; window area and SHGC are on **Building type and emitters**.
 
-**6 · Hot water.** Tank volume, setpoint and minimum, daily consumption, and the
+**6 · Hot water.** First tick **The house has a hot water tank**: left unticked,
+the default, no hot water is planned and the rest of the page is ignored. Then
+tank volume, setpoint and minimum, daily consumption, and the
 demand time frames — the periods when hot water must be available (`06:00-08:30,
 17:00-22:00` by default). Outside them the tank is *meant* to cool down; that is
 where most of the savings come from. The frames can name different days
@@ -550,7 +573,7 @@ Every field and its range is documented in
 - **Day one.** If you want the commissioning step test, first switch on *Allow a
   one-off measurement experiment* under **Advanced settings → Self-learning and
   diagnostics**: it is off on a fresh install, and until it is on, **Run System
-  Identification** does nothing but log that identification is disabled. With the
+  Identification** refuses a press with an error telling you to turn it on. With the
   option enabled, press the button and the test arms itself and runs on the next
   mild, cheap night.
 - **The first days.** The heat-loss scale, tank cooling rates and the COP curve
@@ -562,10 +585,15 @@ Every field and its range is documented in
 
 ## Entities
 
-All entities are created on every install. Where a feature is not configured, the
-entity is either disabled by default or reports itself unavailable — waiting for
-its configuration or its first evidence, and saying which — so nothing appears
-and disappears under your dashboards. Twenty entities (nineteen sensors and
+The entities in the tables below are created on every install. Where a feature
+is not configured, such an entity is either disabled by default or reports
+itself unavailable — waiting for its configuration or its first evidence, and
+saying which — so it does not appear and disappear under your dashboards. Seven
+more exist only while their feature is configured, and changing that option
+reloads the entry: Room Average Temperature, Room Temperature Spread and Room
+Separability (a room thermometer list), Pump Duty Step (Pump duty control not
+Off), and the Second Heat Source sensor with the Second Heat Source and Second
+Heat Source Manual Control switches (a hybrid second heat source). Twenty entities (nineteen sensors and
 the wood binary sensor) are disabled by default because the ordinary install
 cannot light them: optional probes and meters, the capacity tariff, PV, the
 wood furnace, niche hardware, and the one compatibility duplicate (Upper Floor
@@ -583,7 +611,8 @@ used only where no currency is readable — a normal Home Assistant instance alw
 has one, defaulting to EUR.
 
 The groups below are for reading. Home Assistant knows nothing about them:
-every sensor is created on every install regardless of which group it is in.
+every sensor in these tables is created on every install regardless of which
+group it is in.
 
 #### What the plan is doing right now
 
@@ -724,7 +753,7 @@ Heating Schedule, DHW Setpoint Advisor and Plan DHW Heating (next 24 h).
 | Button | What it does |
 |---|---|
 | Optimize Now | Force an optimization run. Unavailable while one is in flight |
-| Learning Run System Identification | Arm the commissioning step test for the next mild, cheap night. Inert until *Allow a one-off measurement experiment* is enabled on Advanced settings → Self-learning and diagnostics, which is off by default |
+| Learning Run System Identification | Arm the commissioning step test for the next mild, cheap night. Refuses a press with an error until *Allow a one-off measurement experiment* is enabled on Advanced settings → Self-learning and diagnostics, which is off by default |
 | Learning Measure Power Response | Arm the power-response sweep for the next mild, cheap night: after an hour's settle the heat pump is held at up to five levels across its power range, half an hour each, and the metered draw at each held set-point is recorded. Hot water pauses meanwhile unless the tank falls below the pump's own start temperature. Needs Pump duty control set to Control, a flow or return set-point and a power meter, and the same option as the step test. It changes no setting; the result is in Download diagnostics |
 | Learning Reset Comfort Weight | Undo the revealed-preference tuning |
 | Learning Reset Heat Loss | Return the learned house heat loss scale and lower floor loss ratio to 1.0, so the plan uses the heat loss values in the settings; learning starts again from there. The other learners are left alone |
@@ -851,7 +880,7 @@ EV charger following the Cost Power Headroom sensor, mode switching on price —
 | `apply_schedule` | Write an edited heating and hot-water schedule into your configuration and reload the entry | Optional |
 | `apply_manual_plan` | Pin exact run slots for up to 20 hours; the optimizer plans around them, and safety still releases any it cannot honour | Optional |
 | `clear_manual_plan` | Drop the manual plan and return to fully automatic planning | Optional |
-| `restore_learned_snapshot` | Roll every learner back to the last weekly snapshot taken with healthy inputs | Optional |
+| `restore_learned_snapshot` | Roll every learner back to the last weekly snapshot taken with healthy inputs (`source: snapshot`, the default), or apply the Model Restart Advisor's refitted heat-loss scale (`source: refit`) | Optional |
 | `reset_heat_loss_learners` | Return the learned house heat loss scale, the lower floor loss ratio, or both to 1.0 and re-plan; the other learners are left alone | Optional |
 | `factory_reset` | Return one entry's settings, learned values or both to a fresh installation, keeping the sensors and the house's wiring; `restore_learned_snapshot` undoes it | Optional |
 | `diagnose_interval` | Attribute the last interval's temperature error input by input | Optional |
@@ -909,7 +938,7 @@ hard-coded to the entity ids the examples assume.
 What the coordinator does in one interval, in order, is drawn step by step in
 [The planning cycle](./docs/how-it-works.md#the-planning-cycle).
 
-The prices come from Tibber, and the horizon is longer than the published one.
+The prices come from Tibber or your price sensor, and the horizon is longer than the published one.
 For the unpublished tail the integration uses a diurnal shape learned from your
 own history, kept separate for weekdays and weekends, and it never displaces a
 published price with an estimate — the card shades the estimated stretch so you
@@ -1005,7 +1034,10 @@ Savings tab settles the months so far in one table, and an Advisor tab ranks the
 temperature sensors you have not configured by how much they would tighten the
 model — clicking a row opens the picker that assigns that sensor.
 
-The integration serves and registers the card automatically. Add it with:
+The integration serves the card file and, with dashboards in the default
+storage mode, registers it as a dashboard resource automatically; in YAML mode
+add `/heatpump_optimizer_static/heatpump-optimizer-card.js` as a `module`
+resource yourself. Add it with:
 
 ```yaml
 type: custom:heatpump-optimizer-card
@@ -1151,7 +1183,7 @@ What leaves your Home Assistant, and what stays:
   [Removal](#removal).
 - **Diagnostics are yours to share or not.** *Download diagnostics* writes a
   file on your own machine. The Tibber token, the entry name, coordinates and
-  `person.*` and `calendar.*` entity ids are redacted from it; other entity
+  `person.*`, `device_tracker.*` and `calendar.*` entity ids are redacted from it; other entity
   ids, MQTT topics, building and tariff settings and sensor readings are
   kept. Read the file before attaching it to a public issue.
 
diff --git a/ROADMAP.md b/ROADMAP.md
index fcb5f6a343..bf8de1e3fe 100644
--- a/ROADMAP.md
+++ b/ROADMAP.md
@@ -15,8 +15,10 @@ it needs.
 
 **Needs first:**
 
-- Room-level temperature history, so each group's thermal behaviour can be
-  learned from its own measurements.
+- Learning each group's thermal behaviour from its own room-level history: the
+  integration already keeps 14 days of half-hour room readings on an install
+  with a room list and reports them in diagnostics, but nothing learns a
+  group's behaviour from them yet.
 - Evidence from the room phases planned in round 11 that each group's thermal
   parameters can be told apart from the others' using that history.
 
diff --git a/blueprints/automation/charge_ev_from_grid_headroom.yaml b/blueprints/automation/charge_ev_from_grid_headroom.yaml
index 00582d595b..1d554f5079 100644
--- a/blueprints/automation/charge_ev_from_grid_headroom.yaml
+++ b/blueprints/automation/charge_ev_from_grid_headroom.yaml
@@ -4,9 +4,10 @@ blueprint:
     Start a simple EV charger whenever the optimizer's Cost Power Headroom
     sensor opens up enough room on the grid, and stop it again when the
     headroom shrinks. The sensor is min(main fuse, capacity threshold)
-    minus the current house draw, clamped at zero, in kW. It stays
-    unavailable while nothing bounds the house: set a main fuse size in
-    the options, or enable a capacity tariff, and it appears.
+    minus the current house draw, clamped at zero, in kW. The sensor is
+    disabled by default: enable it on the integration's device page. It
+    stays unavailable while nothing bounds the house: set a main fuse size
+    in the options, or enable a capacity tariff, and it reports.
   domain: automation
   author: tvofi
   source_url: https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/charge_ev_from_grid_headroom.yaml
diff --git a/blueprints/automation/notify_on_manual_plan.yaml b/blueprints/automation/notify_on_manual_plan.yaml
index 00cccda823..4cc43dd9db 100644
--- a/blueprints/automation/notify_on_manual_plan.yaml
+++ b/blueprints/automation/notify_on_manual_plan.yaml
@@ -4,7 +4,7 @@ blueprint:
     Raise a notification while an apply_manual_plan override is active.
     The optimizer's plan sensors carry a manual_override attribute with
     the expiry time while the override is in force; the attribute is
-    absent otherwise. The pins constrain timing only: safety still
+    null otherwise. The pins constrain timing only: safety still
     releases any slot the tank minimum, the legionella clock or the
     comfort floor cannot honour, and released slots are reported in the
     same manual_override attribute.
@@ -16,7 +16,7 @@ blueprint:
       name: Plan Space Heating sensor
       description: >-
         The optimizer's space heating plan sensor, whose manual_override
-        attribute appears while a manual plan is pinned. Entity ids are
+        attribute is set (not null) while a manual plan is pinned. Entity ids are
         fixed at `sensor.heat_pump_optimizer_*` regardless of the entry name.
         An install upgraded from before the id moved
         to its current form keeps the older
diff --git a/blueprints/automation/notify_wood_cheaper_window.yaml b/blueprints/automation/notify_wood_cheaper_window.yaml
index 9a2ce98980..34e4f549f2 100644
--- a/blueprints/automation/notify_wood_cheaper_window.yaml
+++ b/blueprints/automation/notify_wood_cheaper_window.yaml
@@ -7,8 +7,8 @@ blueprint:
     Wood Cheaper Than Heat Pump sensor carries today's windows in its
     cheaper_windows attribute and the lighting window in lighting_start and
     lighting_end; the lead time is the "Light the furnace this long before a
-    cheaper window" option on the wood page. One notification at the send
-    time, and optionally a follow-up later the same day, until a configured
+    cheaper window" option on the Heating system and heat storage page.
+    One notification at the send time, and optionally a follow-up later the same day, until a configured
     time, when a replan brings a window that is not yet open and overlaps no
     window the plan had before. A day with no cheaper window sends nothing.
   domain: automation
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index d6f28397c2..50d2034b42 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -263,18 +263,18 @@
  {
   "id": "C30",
   "source": "docs/configuration.md",
-  "claim": "every documented Default (98 rows) is the default the rendered options page actually carries",
+  "claim": "every documented Default (100 rows) is the default the rendered options page actually carries",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "98 compared, mismatches=[]",
+  "result": "100 compared, mismatches=[]",
   "verdict": "true",
   "truth": ""
  },
  {
   "id": "C31",
   "source": "docs/configuration.md",
-  "claim": "every documented Range (105 rows) is the NumberSelector min/max the rendered options page actually carries",
+  "claim": "every documented Range (107 rows) is the NumberSelector min/max the rendered options page actually carries",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "105 compared, mismatches=[]",
+  "result": "107 compared, mismatches=[]",
   "verdict": "true",
   "truth": ""
  },
@@ -731,18 +731,18 @@
  {
   "id": "C82",
   "source": "README.md:Removal",
-  "claim": "every entry keeps its learners and ledgers in thirteen files under .storage/, named",
+  "claim": "the integration keeps its learners and ledgers in 21 files under .storage/, named",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented=['accuracy', 'away', 'boost', 'dhw_draws', 'dhw_legionella', 'dhw_profile', 'energy', 'hybrid_source', 'ledger', 'manual_plan', 'price_model', 'snapshots', 'thermal_learning'] measured=['accuracy', 'away', 'boost', 'dhw_draws', 'dhw_legionella', 'dhw_profile', 'energy', 'hybrid_source', 'ledger', 'manual_plan', 'price_model', 'snapshots', 'thermal_learning']",
+  "result": "documented=(['accuracy', 'away', 'boost', 'debug', 'dhw_draws', 'dhw_legionella', 'dhw_profile', 'duty_switch', 'energy', 'fault_log', 'hybrid_source', 'ledger', 'manual_plan', 'notifier', 'off_restore', 'price_model', 'pump_duty', 'room_history', 'slab_state', 'snapshots', 'thermal_learning'], False) measured=(['accuracy', 'away', 'boost', 'debug', 'dhw_draws', 'dhw_legionella', 'dhw_profile', 'duty_switch', 'energy', 'fault_log', 'hybrid_source', 'ledger', 'manual_plan', 'notifier', 'off_restore', 'price_model', 'pump_duty', 'room_history', 'slab_state', 'snapshots', 'thermal_learning'], False)",
   "verdict": "true",
   "truth": ""
  },
  {
   "id": "C83",
   "source": "README.md:Removal",
-  "claim": "the count in that sentence is thirteen",
+  "claim": "the count in that sentence is 21",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented=13 measured=13",
+  "result": "documented=21 measured=21",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index bbdddc4df6..2d4b91734f 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -33,8 +33,8 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C27 | `docs/configuration.md` | There are 28 pages | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=28 measured=28 | **true** |  |
 | C28 | `docs/configuration.md` | ten on the first menu and eighteen more behind Advanced settings | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=(10, 18) measured=(10, 18) | **true** |  |
 | C29 | `docs/architecture.md:module map` | config_flow.py -- Setup flow plus 28 option pages behind two menus | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=28 measured=28 | **true** |  |
-| C30 | `docs/configuration.md` | every documented Default (98 rows) is the default the rendered options page actually carries | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 98 compared, mismatches=[] | **true** |  |
-| C31 | `docs/configuration.md` | every documented Range (105 rows) is the NumberSelector min/max the rendered options page actually carries | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 105 compared, mismatches=[] | **true** |  |
+| C30 | `docs/configuration.md` | every documented Default (100 rows) is the default the rendered options page actually carries | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 100 compared, mismatches=[] | **true** |  |
+| C31 | `docs/configuration.md` | every documented Range (107 rows) is the NumberSelector min/max the rendered options page actually carries | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 107 compared, mismatches=[] | **true** |  |
 | C32 | `docs/architecture.md` | fewer than half of the modules import the `homeassistant` package at module level | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | sentence present=True, the module-level importers are fewer than half the package=True | **true** |  |
 | C33 | `docs/architecture.md` | the module map is the package's module list | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | missing=[], phantom=[] | **true** | 0 modules are absent from the map:  |
 | C34 | `docs/architecture.md:The Home Assistant boundary` | the boundary sentence names each module once, and only modules on disk | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | named twice=[], not on disk=[] | **true** |  |
@@ -85,8 +85,8 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C79 | `docs/ecl110.md` | the published displace is rounded to a whole number | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=True measured=True | **true** |  |
 | C80 | `docs/ecl110.md` | comfort commands +4 °C or your maximum if lower; boost your maximum; off your minimum | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=True measured=True | **true** |  |
 | C81 | `docs/ecl110.md` | both ECL110 sensors are disabled by default and diagnostic | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | [('Heat-Curve Displace', False, 'diagnostic'), ('Heat-Curve Effective Displace', False, 'diagnostic')] | **true** |  |
-| C82 | `README.md:Removal` | every entry keeps its learners and ledgers in thirteen files under .storage/, named | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['accuracy', 'away', 'boost', 'dhw_draws', 'dhw_legionella', 'dhw_profile', 'energy', 'hybrid_source', 'ledger', 'manual_plan', 'price_model', 'snapshots', 'thermal_learning'] measured=['accuracy', 'away', 'boost', 'dhw_draws', 'dhw_legionella', 'dhw_profile', 'energy', 'hybrid_source', 'ledger', 'manual_plan', 'price_model', 'snapshots', 'thermal_learning'] | **true** |  |
-| C83 | `README.md:Removal` | the count in that sentence is thirteen | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=13 measured=13 | **true** |  |
+| C82 | `README.md:Removal` | the integration keeps its learners and ledgers in 21 files under .storage/, named | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=(['accuracy', 'away', 'boost', 'debug', 'dhw_draws', 'dhw_legionella', 'dhw_profile', 'duty_switch', 'energy', 'fault_log', 'hybrid_source', 'ledger', 'manual_plan', 'notifier', 'off_restore', 'price_model', 'pump_duty', 'room_history', 'slab_state', 'snapshots', 'thermal_learning'], False) measured=(['accuracy', 'away', 'boost', 'debug', 'dhw_draws', 'dhw_legionella', 'dhw_profile', 'duty_switch', 'energy', 'fault_log', 'hybrid_source', 'ledger', 'manual_plan', 'notifier', 'off_restore', 'price_model', 'pump_duty', 'room_history', 'slab_state', 'snapshots', 'thermal_learning'], False) | **true** |  |
+| C83 | `README.md:Removal` | the count in that sentence is 21 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=21 measured=21 | **true** |  |
 | C84 | `README.md:Removal` | the registered Lovelace resource is /heatpump_optimizer_static/heatpump-optimizer-card.js | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='/heatpump_optimizer_static/heatpump-optimizer-card.js' measured='/heatpump_optimizer_static/heatpump-optimizer-card.js' | **true** |  |
 | C85 | `docs/dashboard-card.md` | series keys: price, dhw_slots, space_slots, outdoor, dhw_temp, house_temp, solar | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['actioned', 'dhw_slots', 'dhw_temp', 'heat_dhw', 'heat_source', 'heat_space', 'house_temp', 'outdoor', 'price', 'quiet_off', 'quiet_silent', 'solar', 'space_slots'] measured=['actioned', 'dhw_slots', 'dhw_temp', 'heat_dhw', 'heat_source', 'heat_space', 'house_temp', 'outdoor', 'price', 'quiet_off', 'quiet_silent', 'solar', 'space_slots'] | **true** |  |
 | C86 | `docs/dashboard-card.md` | hours defaults to 24, must be >0 and at most 168 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=(True, True, True) measured=(True, True, True) | **true** |  |
diff --git a/dev/audit/rounds/round4/D6/claims.py b/dev/audit/rounds/round4/D6/claims.py
index c52cfc863c..7f58103097 100644
--- a/dev/audit/rounds/round4/D6/claims.py
+++ b/dev/audit/rounds/round4/D6/claims.py
@@ -51,8 +51,8 @@ against a document that is CORRECT.
     RESULT claims_false=0
     RESULT claims_stale=0
     RESULT claims_unverifiable=2    (1 with --links; the checker runs the default)
-    RESULT config_defaults_compared=98
-    RESULT config_ranges_compared=105
+    RESULT config_defaults_compared=100
+    RESULT config_ranges_compared=107
     RESULT arch_map_missing=0
     RESULT arch_map_phantom=0
     RESULT ha_importers_unnamed=0
@@ -1035,20 +1035,17 @@ claim("C81", "docs/ecl110.md", "both ECL110 sensors are disabled by default and
           for n in _ecl_sensors) and len(_ecl_sensors) == 2 else "false")
 
 # --- C82..C95 storage, removal, card ---------------------------------------
-_STORE_SRC = "\n".join(
-    (PKG / f).read_text()
-    for f in ("away.py", "boost.py", "dhw_learning.py", "coordinator.py", "legionella.py")
-)
-_store_suffixes = sorted(
-    set(re.findall(r'f"\{DOMAIN\}_\{(?:coord\.entry\.entry_id|entry\.entry_id|entry_id)\}_([a-z_]+)"',
-                   _STORE_SRC))
-)
+from heatpump_optimizer import store as _store  # noqa: E402
+_store_suffixes = sorted(set(_store.DOMAINS) - {"scenario_offer"})
 _readme_stores = sorted(set(re.findall(r"heatpump_optimizer_<entry id>_([a-z_]+)", README)))
 _readme_count = re.search(r"learners and ledgers in (\w+) files", README).group(1)
-eq("C82", "README.md:Removal", f"every entry keeps its learners and ledgers in {_readme_count} "
-   "files under .storage/, named", CMD, _readme_stores, _store_suffixes)
+eq("C82", "README.md:Removal", "the integration keeps its learners and ledgers in "
+   f"{_readme_count} files under .storage/, named", CMD,
+   (_readme_stores, bool(re.search(r"\bheatpump_optimizer_scenario_offer\b", README))),
+   (_store_suffixes, "scenario_offer" in _store.DOMAINS))
 eq("C83", "README.md:Removal", f"the count in that sentence is {_readme_count}", CMD,
-   _NUM_WORD[_readme_count], len(_store_suffixes))
+   int(_readme_count) if _readme_count.isdigit() else _NUM_WORD[_readme_count],
+   len(_store.DOMAINS))
 _frontend_src = (PKG / "frontend.py").read_text()
 from heatpump_optimizer import frontend as _frontend  # noqa: E402
 eq("C84", "README.md:Removal", "the registered Lovelace resource is "
diff --git a/dev/programme/delivery/4328.md b/dev/programme/delivery/4328.md
new file mode 100644
index 0000000000..87d0debc49
--- /dev/null
+++ b/dev/programme/delivery/4328.md
@@ -0,0 +1 @@
+- [#4328](https://github.com/tvofi/heatpump_optimizer/pull/4328) — **open**, R11-DOCS-TRUTH-AUDIT: docs claims re-verified against the tree (R11-DOCS-TRUTH-AUDIT)
diff --git a/docs/architecture.md b/docs/architecture.md
index f3976efc76..a053bd9334 100644
--- a/docs/architecture.md
+++ b/docs/architecture.md
@@ -8,8 +8,8 @@ request may touch and how it is reviewed.
 
 The shape is a thin Home Assistant layer wrapped around a much larger core that
 knows nothing about Home Assistant: fewer than half of the modules import the
-`homeassistant` package at module level, one more touches it inside a single
-function, and the rest take numbers in and give numbers back. The glue reads
+`homeassistant` package at module level, and the rest take numbers in and give
+numbers back. The glue reads
 entity states, writes actuators and persists learned state. Keeping those two
 apart is what lets the model and the optimizer be driven directly by the test
 suite, with no Home Assistant running.
@@ -299,7 +299,8 @@ custom_components/heatpump_optimizer/
 ├── binary_sensor.py      # Away Mode, External Heat Source, Input Problem,
 │                         #   Mold Floor Breach, Open Window Detected,
 │                         #   Wood Cheaper Than Heat Pump
-├── button.py             # Optimize now, run identification, reset comfort
+├── button.py             # Optimize now, run identification, arm the
+│                         #   power-response sweep, reset comfort
 │                         #   weight, reset heat loss, diagnose last interval;
 │                         #   finalize the debug collection while that option
 │                         #   is on
diff --git a/docs/automations.md b/docs/automations.md
index cc68601d99..75ec824916 100644
--- a/docs/automations.md
+++ b/docs/automations.md
@@ -13,9 +13,10 @@ install.
 
 The Cost Power Headroom sensor (`sensor.heat_pump_optimizer_cost_power_headroom`) is
 `min(main fuse, capacity threshold) − current house draw`, clamped at zero, in
-kW — a number an EV charger can follow. It stays unavailable only while
-nothing bounds the house: set a main fuse size in the options, or enable a
-capacity tariff, and it appears — the fuse is unset by default, so a
+kW — a number an EV charger can follow. The sensor is disabled by default:
+enable it on the integration's device page. Once enabled, it stays unavailable
+only while nothing bounds the house: set a main fuse size in the options, or
+enable a capacity tariff, and it reports — the fuse is unset by default, so a
 tariff-only install has the sensor too. Until the month's first metering
 window closes there is no reference peak yet, so a tariff-only install then
 reads 0.0 kW — no kW is free while the month's peak is being set — and the
@@ -104,7 +105,7 @@ loaded entry fails with a validation error rather than doing nothing (see
 ## Automation example: know when a manual plan is pinned
 
 While an `apply_manual_plan` override is active, the plan sensors carry a
-`manual_override` attribute with the expiry time; the attribute is absent
+`manual_override` attribute with the expiry time; the attribute is null
 otherwise. This fires a notification when one appears:
 
 ```yaml
diff --git a/docs/configuration.md b/docs/configuration.md
index 9fa7543ce4..9c584f5601 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -266,7 +266,7 @@ the saving comes from.
 | Highest tank temperature to charge to | 55 °C | 40–65 | As on [Hot water](#hot-water). |
 | Hot water temperature you need | 45 °C | 35–55 | What the plan aims to reach inside the time frames below. Must be at least 5 °C below the charge limit, or the plan sits in permanent slight violation. |
 | Hot water used per day | 150 L/day | 50–1500 | As on [Hot water tank and inlet](#hot-water-tank-and-inlet). |
-| Tank heat loss | 0.3 °C/h | 0.05–3.0, 0.05 steps | As on [Hot water tank and inlet](#hot-water-tank-and-inlet). |
+| Tank heat loss (learned) | 0.3 °C/h | 0.05–3.0, 0.05 steps | As on [Hot water tank and inlet](#hot-water-tank-and-inlet). |
 | Only plan hot water for set times | on | on/off | As on [Hot water](#hot-water). |
 | When you need hot water | `06:00-08:30, 17:00-22:00` | 24-hour times, comma separated | The tank is heated in the cheapest hours before each period. Each period must be at least 15 minutes, and one starting between quarter hours applies from the quarter hour before it. A set time is written as a short period, as on [Hot water](#hot-water). Leave empty to let the integration learn your habits from actual usage. |
 | Let the tank cool to | 20 °C | 10–55 | As on [Hot water](#hot-water). |
@@ -1265,11 +1265,11 @@ turning the preset on.
 | Setting | Default | Range | What it means |
 |---|---|---|---|
 | Derive thermal values from the building type | off | on/off | While this is on, **every save of this page** recalculates the ten derived values on *Thermal model (expert)* from your answers below and overwrites whatever is there. It never runs at any other time. Changing one of those values to a different number on *Thermal model (expert)* switches this back off, so your own number stays; re-saving *Thermal model (expert)* unchanged does not. |
-| The six questionnaire fields | as setup | see setup step 3 | Identical questions and choices; one field list serves both flows. |
+| The six questionnaire fields | as setup | see setup step 5 | Identical questions and choices; one field list serves both flows. |
 | Window area facing the sun | 10 m² | 0.01–50, 0.5 steps | Glazing that gets direct sun. Not derived by the preset. |
 | How much sunlight the windows let through | 0.7 | 0.1–1.0 | The glazing's solar heat gain coefficient. |
-| Wind sensitivity | 0.03 | 0.0–0.5 | As setup step 5. |
-| Rain sensitivity | 1.15 | 1.0–1.5 | As setup step 5. |
+| Wind sensitivity | 0.03 | 0.0–0.5 | As setup step 7. |
+| Rain sensitivity | 1.15 | 1.0–1.5 | As setup step 7. |
 
 ### Thermal model (expert)
 
@@ -1281,7 +1281,7 @@ the per-floor numbers live on **Two-zone model**.
 
 | Setting | Default | Range | What it means |
 |---|---|---|---|
-| House thermal mass | the setup value | 0.5–80 kWh/°C | Heat stored per degree by the room air, furnishings and light fabric. |
+| House thermal mass | the setup value | 0.5–80 kWh/°C | Heat stored per degree by the room air, furnishings and light fabric. Not shown while the two-zone model is on, which uses each zone's own mass instead. |
 | Heat loss coefficient | the setup value | 0.01–1.0 kW/°C | Heat lost per degree of indoor-outdoor difference. Not shown while the two-zone model is on, which uses each zone's own heat loss instead. |
 | Slab floor thermal mass | the setup value | 0.1–60 kWh/°C | Heat stored per degree by the slab or the radiator circuit. |
 | Slab-to-room heat transfer | the setup value | 0.02–5.0 kW/°C | How fast that store gives its heat to the room. |
@@ -1412,7 +1412,7 @@ Tank size, daily draw, inlet water and the disinfection extras. The first-menu
 |---|---|---|---|
 | Hot water tank size | 200 L | 50–1500, 10 steps | A larger tank stores more cheap electricity and can skip more expensive hours. |
 | Hot water used per day | 150 L/day | 50–1500 | Roughly your household's daily draw. Used to size what to store before each period. |
-| Tank heat loss | 0.3 °C/h | 0.05–3.0, 0.05 steps | Standby cooling at 45 °C in a 20 °C room. A starting point only: the real rate is measured and refined. |
+| Tank heat loss (learned) | 0.3 °C/h | 0.05–3.0, 0.05 steps | Standby cooling at 45 °C in a 20 °C room. A starting point only: the real rate is measured and refined. |
 | Cold water inlet temperature | 10.0 °C | 2–25, 0.5 steps | Yearly average temperature of the water refilling the tank. Change it only if you have measured yours. |
 | Seasonal inlet swing | 0.0 °C | 0–8, 0.5 steps | How far the incoming water swings around that average over the year. 0 treats it as constant. |
 | Cold water inlet sensor | none | a temperature sensor | When set, its live reading replaces the model above. |
@@ -1473,8 +1473,9 @@ template:
 
 ### Self-learning and diagnostics
 
-The sensor watchdog is on by default and protects everything else. The three
-core learners are off until you turn them on. External-heat detection lives
+The sensor watchdog and the price estimate past the published horizon are on
+by default. Comfort learning, the measurement experiment and debug collection
+are off until you turn them on. External-heat detection lives
 on **Heating system and heat storage** with the wood group. The remaining
 opt-in learners are on **Advanced learning features**.
 
@@ -1520,7 +1521,7 @@ reads SEK, that is a label, not a constraint.
 
 | Setting | Default | Range | What it means |
 |---|---|---|---|
-| Swedish DSO tariff | None | Ellevio / Vattenfall / E.ON / Göteborg Energi (2026) | Writes transfer-fee rules, sets the grid transfer fee to Time-of-use rules, switches the peak tariff on and fills its fields. You can still edit the generated text. Dated Sweden-only table — verify against your bill. |
+| Swedish DSO tariff | None | Ellevio — villa effekt (to 2026-05-31) / Göteborg Energi — villa elnätsavgift (2026) | Writes transfer-fee rules, sets the grid transfer fee to Time-of-use rules, switches the peak tariff on and fills its fields. You can still edit the generated text. Dated Sweden-only table — verify against your bill. |
 | Grid transfer fee | None | None / Time-of-use rules / Live sensor | The fee your grid company adds per kWh. Spot prices do not include it, so with it configured the plan finally sees the whole marginal price. |
 | Fixed transfer fee | 0.0 per kWh | 0–5, 0.01 steps | A flat fee added in every hour, on top of the rules or the live sensor. Ignored while the grid transfer fee is None. |
 | Time-of-use fee rules | empty | one rule per line | For example `Nov-Mar Mon-Fri 06:00-22:00 = 0.25`. Month, weekday and time parts are each optional; overlapping rules add together. A rate must be zero or above and at most 10 per kWh — a negative rate or one that size is refused when the page is saved, since the first is a sign slip and the second is öre typed where whole units were meant. |
@@ -1705,7 +1706,7 @@ or is not loaded — fails with a validation error rather than doing nothing.
 | `apply_topology` | `layout` (required), `positions`, `dhw`, `wood`, `entry_id` | optional |
 | `apply_manual_plan` | `space_slots`, `dhw_slots`, `expires_at`, `entry_id` | optional |
 | `clear_manual_plan` | `entry_id` | optional |
-| `restore_learned_snapshot` | `entry_id` | optional |
+| `restore_learned_snapshot` | `entry_id`, `source` (`snapshot` or `refit`, default `snapshot`) | optional |
 | `reset_heat_loss_learners` | `learners`, `entry_id` | optional |
 | `factory_reset` | `entry_id`, `scope` (both required) | optional |
 | `diagnose_interval` | `entry_id` | optional |
@@ -1845,7 +1846,9 @@ breach a hard floor, and the legionella clock is never skipped.
 weekly snapshot — the manual counterpart of the drift watchdog. When no
 snapshot qualifies (healthy inputs and in-band accuracy at capture time are
 required) the call fails with an error instead of answering with an empty
-restore. Until the next weekly snapshot after a factory reset, it undoes that
+restore. With `source: refit` it instead accepts the drift advisor's refit of
+the house heat-loss scale, offered while the drift alarm is raised and three
+settled days of evidence exist. Until the next weekly snapshot after a factory reset, it undoes that
 reset instead: every learned store and the dropped settings come back.
 **`reset_heat_loss_learners`** returns the learned house heat loss scale and the
 learned lower floor loss ratio to 1.0, so the plan uses the heat loss values in
diff --git a/docs/dashboard-card.md b/docs/dashboard-card.md
index e96942aaf3..fb8f57b65f 100644
--- a/docs/dashboard-card.md
+++ b/docs/dashboard-card.md
@@ -21,7 +21,7 @@ each panel with its own scale:
     for steps the plan assumed as silent or off, from the plan sensor's
     resolved actions. The chips appear only while those steps exist.
 - **Temperatures** (°C)
-  - **Outdoor temperature** (smooth dashed-blue line)
+  - **Outdoor temperature** (smooth blue line)
   - **DHW tank temperature** (smooth line, with the prediction's expected
     error drawn as a dashed pair around it)
   - **House temperature** (smooth line; upper/lower zones drawn as dashed
@@ -368,10 +368,11 @@ yourself and yours wins in every language.
 
 Prices are labelled with the first currency the card can find:
 
-1. `currency:` in the card config.
+1. A figure's own declared unit (the savings sensor's).
 2. The `currency` attribute the plan sensors publish.
-3. Home Assistant's own configured currency.
-4. `SEK`, as a last resort.
+3. `currency:` in the card config, used only where the plan sensors publish none.
+4. Home Assistant's own configured currency.
+5. `SEK`, as a last resort.
 
 That currency labels the price axis, the tooltip and the slot editor's running
 total. It relabels; it does not convert.
@@ -911,7 +912,7 @@ figure of its own.* The page shows, top to bottom:
   opens the integration's page in Home Assistant, whose menu has the same
   download. The file holds the last diagnosis, the input states, a plan
   summary (counts and totals, no per-step series) and the learning view, with
-  the token, the entry name, every `person.*` and `calendar.*` entity id and
+  the token, the entry name, every `person.*`, `device_tracker.*` and `calendar.*` entity id and
   the location removed.
 - **Debug collection.** Off until a bug report asks for one: **Start**
   records a week of cycles and minute readings into the diagnostics file, and the row counts the
@@ -1109,7 +1110,8 @@ The form offers every documented option:
 - **The three plan sensors**, as entity pickers filtered to this integration's
   own sensors rather than to every sensor in the house.
 - **Hours to show**, as a number box stepping whole hours from 1 to 168.
-- **Show the schedule editor** and **Show the headline stats**, as toggles.
+- **Show the schedule editor**, **Show the headline stats** and **Show the boost
+  controls**, as toggles.
 - **Currency**, as a dropdown of the likely codes that still accepts any other
   ISO code typed in.
 - **Series shown by default**, as an expandable group of one toggle per
@@ -1141,7 +1143,7 @@ hours: 24                                # optional, hours forward to plot, defa
 what_if: true                            # optional, schedule editor in the enlarged view
 show_stats: true                         # optional, headline row under the header
 show_boost: true                         # optional, the boost row under the tiles
-currency: SEK                            # optional, overrides the resolved currency
+currency: SEK                            # optional, used only where the plan sensors publish none
 series:                                  # optional, initial per-series visibility
   price: true
   dhw_slots: true
@@ -1167,7 +1169,7 @@ series:                                  # optional, initial per-series visibili
 | `solar_entity` | string  | `sensor.heat_pump_optimizer_solar_irradiance`, else auto-detected | Entity id of the solar irradiance sensor (its `forecast` attribute supplies `ghi`). |
 | `hours`        | number  | `24`                           | How many hours forward to plot. Must be from `1` to `168`: the visual editor's box steps whole hours from that same floor, and a YAML value below or above the range is refused rather than plotted. |
 | `what_if`      | boolean | `true`                         | Show the slot lanes and schedule editor in the enlarged view. Editing is local to the card; only the Simulate, Save and Apply buttons reach Home Assistant. |
-| `currency`     | string  | plan sensor's, else HA's, else `SEK` | Unit shown on the price axis and cost figures. The card first uses the currency the integration publishes on the plan sensors, then Home Assistant's configured currency, then `SEK`. Only override this if your price feed disagrees with all of them. It relabels rather than converts, and it does not relabel a savings figure: the headline and the savings page keep the unit their own sensor declares. |
+| `currency`     | string  | plan sensor's, else HA's, else `SEK` | Unit shown on the price axis and cost figures. The card first uses the currency the integration publishes on the plan sensors, then this key, then Home Assistant's configured currency, then `SEK`. This key fills in only where the plan sensors publish no currency, before Home Assistant's and `SEK`. It relabels rather than converts, and it does not relabel a savings figure: the headline and the savings page keep the unit their own sensor declares. |
 | `show_stats`   | boolean | `true`                         | Show the headline row (projected savings, optimization score, plan narrative) under the card header. It hides itself, entirely, when the backend publishes none of those sensors. |
 | `show_boost`   | boolean | `true`                         | Show the boost row under the tiles and on the Plan page. It is drawn only for the boost switches of this card's heat pump. |
 | `series`       | map     | all `true` but `heat_space`, `heat_dhw`, and `heat_source` | Initial visibility per series key. Keys: `price`, `dhw_slots`, `space_slots`, `actioned`, `quiet_silent`, `quiet_off`, `outdoor`, `dhw_temp`, `house_temp`, `solar`, `heat_space`, `heat_dhw`, `heat_source`. The three heat price series start hidden. |
diff --git a/docs/how-it-works.md b/docs/how-it-works.md
index ad88323195..1b650a4157 100644
--- a/docs/how-it-works.md
+++ b/docs/how-it-works.md
@@ -1273,8 +1273,8 @@ comfort is a hard constraint (it aborts if the room drifts too far), and it will
 not repeat on a house that has already converged. It is off on a fresh install:
 switch on *Allow a one-off measurement experiment* under Advanced settings →
 Self-learning and diagnostics, and then trigger it with the **Run System
-Identification** button — until the option is on, that button does nothing but
-log that identification is disabled.
+Identification** button — until the option is on, a press on that button is
+refused with the message that system identification is turned off.
 
 **The ceiling probe.** While the pump's maximum is not learned yet, and after
 that once the house has converged or while the fit waits for its 30-day gap,
diff --git a/docs/index.html b/docs/index.html
index 62c56f4592..75d93e0202 100644
--- a/docs/index.html
+++ b/docs/index.html
@@ -433,7 +433,7 @@ footer a { padding-block: 9px }
     <div class="sec-head" style="margin:0"><span class="eyebrow">The dashboard card</span><h2 id="card-h">See what it intends to do, and change it</h2>
       <p data-src="README.md#dashboard-card">Each series has a legend chip in the enlarged view that toggles it, the plan's breakdown by reason and the reasons behind the current hour fold open under the headline, hovering a slot shows why it was planned, and the stretch of the horizon whose prices are estimated rather than published is shaded. Click the card to enlarge it: the plan becomes two editable lanes you can drag, stretch, add to and remove from, with a running total and an Apply this plan button that pins your arrangement.</p></div>
     <div style="display:grid;gap:10px">
-      <p class="muted" data-src="README.md#dashboard-card">The integration serves and registers the card automatically. Add it with:</p>
+      <p class="muted" data-src="README.md#dashboard-card">The integration serves the card file and, with dashboards in the default storage mode, registers it as a dashboard resource automatically.</p>
       <pre class="yaml" data-copy><span class="k">type</span>: custom:heatpump-optimizer-card</pre>
       <p class="muted" data-copy>Options and interactions: <a href="dashboard-card.html">the dashboard card documentation</a></p>
     </div>
diff --git a/docs/setup.md b/docs/setup.md
index 34613fd5f2..737a3dcec7 100644
--- a/docs/setup.md
+++ b/docs/setup.md
@@ -162,11 +162,12 @@ optimizer trusts its own model of the room, which drifts over time.
 ## The choice: three ways to finish
 
 After the two required screens the flow asks **Finish setup now?** — a menu
-with three answers:
+with up to four answers (Quick setup and the AI setup assistant are offered only
+until the house has been described):
 
 ![The finish-setup menu: Quick setup (recommended), Continue setup, Finish setup now](img/setup/03-menu.png)
 
-*Three answers, all of which end with a working entry.*
+*Every answer ends with a working entry; the AI setup assistant pre-fills Quick setup first.*
 
 | Menu entry | What it does |
 |---|---|
diff --git a/tests/doc_claims.py b/tests/doc_claims.py
index ba55b36868..6d3fb8d167 100644
--- a/tests/doc_claims.py
+++ b/tests/doc_claims.py
@@ -1276,6 +1276,9 @@ _PROSE_COUNT_SHAPES: tuple[tuple[str, re.Pattern[str], tuple[tuple[str, str], ..
     ("the module total",
      re.compile(r"\b(?P<n>\d+) modules\b"),
      (("n", "modules"),)),
+    ("the .storage file count",
+     re.compile(r"\b(?P<n>\d+)\s+files\s+under\s+`?\.storage/`?"),
+     (("n", "store_domains"),)),
 )
 
 # FG-1 (2026-11-26): the shapes whose count the reader corpus must NOT state.
@@ -1343,7 +1346,7 @@ def tree_count_facts() -> dict[str, int]:
     ``_OPTION_PAGES`` table with the pages the translation catalog actually
     renders a field on.
     """
-    from heatpump_optimizer import config_flow
+    from heatpump_optimizer import config_flow, store
 
     module_level = {
         name for name, tree in _PKG_TREES.items()
@@ -1363,6 +1366,7 @@ def tree_count_facts() -> dict[str, int]:
         "services": len(services),
         "options_pages": len(pages),
         "editable_options_pages": sum(1 for step in pages if step in rendering),
+        "store_domains": len(store.DOMAINS),
         **{f"fields_of_{name}": len(keys - {"entry_id"}) for name, keys in services.items()},
     }
 
@@ -1429,7 +1433,7 @@ def check_prose_tree_counts() -> None:
     claims, unread = prose_count_census(CORPUS, facts)
     tree_wide = ("modules", "modules_importing_homeassistant",
                  "modules_free_of_homeassistant", "services",
-                 "options_pages", "editable_options_pages")
+                 "options_pages", "editable_options_pages", "store_domains")
     print("  derived: " + ", ".join(f"{key}={facts[key]}" for key in tree_wide))
     R.check(
         "every tree-wide quantity a count shape names measured positive "
diff --git a/tests/entities.py b/tests/entities.py
index 01e462e923..c9d8f6a7b2 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -1700,7 +1700,7 @@ _store_holders = (
     _removal_coord._dhw_learner,
     _removal_coord._legionella,
 )
-_store_suffixes = {
+_walked_suffixes = {
     value._key.removeprefix(_store_prefix)
     for holder in _store_holders
     for value in vars(holder).values()
@@ -1712,24 +1712,41 @@ _store_suffixes = {
 # check enforce the README's omission (#837).
 from heatpump_optimizer import away as _away_mod
 from heatpump_optimizer import boost as _boost_mod
-_store_suffixes |= {
+_walked_suffixes |= {
     _away_mod._away_store(_removal_coord)._key.removeprefix(_store_prefix),
     _boost_mod._store(_removal_coord)._key.removeprefix(_store_prefix),
     _boost_mod._hybrid_store(_removal_coord)._key.removeprefix(_store_prefix),
 }
+# R11-DOCS-TRUTH-AUDIT: the census is store.DOMAINS, the registry each store's
+# load is checked against, not the walk above, which reaches only the stores the
+# coordinator binds or a factory builds (13 of 21: it let the README omit 8).
+# The walk stays as the registry's null control: every key it does build is
+# registered. scenario_offer, when registered, is integration-wide: no entry id.
+from heatpump_optimizer import store as _store_mod
+_store_suffixes = set(_store_mod.DOMAINS) - {"scenario_offer"}
 _listed_suffixes = set(
     _re.findall(r"heatpump_optimizer_<entry id>_(\w+)", _removal_text)
 )
 R.check(
-    "the store files it says are left under .storage are exactly the ones the coordinator keeps",
+    "the store files it says are left under .storage are exactly the ones the store registers",
     _store_suffixes and _listed_suffixes == _store_suffixes,
     f"documented {sorted(_listed_suffixes)}, code keeps {sorted(_store_suffixes)}",
 )
-_store_count_word = {10: "ten", 12: "twelve", 13: "thirteen"}.get(len(_store_suffixes), str(len(_store_suffixes)))
 R.check(
-    "the README's store-file count is the census, not a carried ten",
-    f"in {_store_count_word} files" in _removal_text,
-    f"census is {len(_store_suffixes)}, README does not say '{_store_count_word}'",
+    "every store key the coordinator and its factories build is one store.DOMAINS registers",
+    _walked_suffixes and _walked_suffixes <= _store_suffixes,
+    f"built but unregistered: {sorted(_walked_suffixes - _store_suffixes)}",
+)
+R.check(
+    "the README names the integration-wide scenario-offer file exactly when the store registers it",
+    bool(_re.search(r"\bheatpump_optimizer_scenario_offer\b", _removal_text))
+    == ("scenario_offer" in _store_mod.DOMAINS),
+    f"registered: {'scenario_offer' in _store_mod.DOMAINS}",
+)
+R.check(
+    "the README's store-file count is the census, not a carried word",
+    f"in {len(_store_mod.DOMAINS)} files" in _removal_text,
+    f"census is {len(_store_mod.DOMAINS)}, README does not say 'in {len(_store_mod.DOMAINS)} files'",
 )
 _hacs_floor = json.loads(Path("hacs.json").read_text())["homeassistant"]
 R.check(

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
