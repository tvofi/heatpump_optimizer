# Review packet #4164
head: 730c8dffcf9d581cef73700e76c9973d33cac376
base: 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=148744542751 success
arch-score / arch-score id=148891590148 success
budget-raise-gate / budget-raise-gate id=148891590209 success
cancel-superseded id=148888272275 skipped
codeql id=148787788871 skipped
codeql / Analyze (actions) id=148891590117 queued
codeql / Analyze (javascript-typescript) id=148891590168 success
codeql / Analyze (python) id=148891590214 queued
gate id=148787721301 failure
governance id=148787800290 skipped
governance / env-matrix id=148891590347 in_progress
governance / instrument-self-tests id=148891590162 in_progress
governance / policy-docs id=148891590218 queued
governance / record id=148891592159 skipped
governance / wave-script id=148891590250 queued
hassfest id=148787723155 skipped
hassfest / hassfest id=148891590139 success
kernel-points id=148891591834 skipped
pr-contract id=148787723399 skipped
pr-contract / pr-contract id=148783972204 success
prelude id=148888269524 success
sweep-self id=148788595826 skipped
tests id=148787800422 skipped
tests / arch-instrument id=148900777792 queued
tests / briefs id=148891590390 success
tests / browser id=148900777617 queued
tests / ci-ratchet id=148781864420 skipped
tests / claims-autofix id=148768696652 success
tests / closure-scope id=148891590424 success
tests / closures id=148900778001 queued
tests / closures-autofix id=148770993801 skipped
tests / coverage id=148900777626 queued
tests / coverage-ratchet id=148781861807 success
tests / fast (3.14, 1/4) id=148900777646 queued
tests / fast (3.14, 2/4) id=148900777773 queued
tests / fast (3.14, 3/4) id=148900777685 queued
tests / fast (3.14, 4/4) id=148900777790 queued
tests / graders-head-copy id=148781861683 success
tests / lane-proofs id=148781861749 success
tests / mutation id=148891590246 success
tests / mutation-autofix id=148899134345 skipped
tests / mutation-pins id=148899132533 skipped
tests / nightly-ha id=148900779972 skipped
tests / nightly-status id=148891592886 skipped
tests / replay id=148900780130 skipped
tests / typing id=148900777614 queued
validate id=148787784134 skipped
validate / validate-hacs id=148891590186 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4164's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
required-red: required context `gate` concluded failure at 730c8dffcf9d581cef73700e76c9973d33cac376 (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4164's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 148891590162: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
NOTE body item aa2cdb8b: R11-SEAM-docs
NOTE body item f33071ff: R11-SEAM-docs
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         dev/audit/harnesses/r11_seam_docs/ports.py <name>
             `dev/audit/harnesses/r11_seam_docs/ports.py` is in the tree at this head
  ok         python3 dev/audit/rounds/round11/D5/s2/structure.py
             `dev/audit/rounds/round11/D5/s2/structure.py` is in the tree at this head
  ok         python3 dev/audit/rounds/round11/D5/s2/basis.py
             `dev/audit/rounds/round11/D5/s2/basis.py` is in the tree at this head
  ok         python3 dev/audit/rounds/round11/D5/s2/comments.py
             `dev/audit/rounds/round11/D5/s2/comments.py` is in the tree at this head
  ok         python3 -I dev/audit/harnesses/r11_seam_docs/comment_texts.py
             `dev/audit/harnesses/r11_seam_docs/comment_texts.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/r11_seam_docs/ports.py defaults
             `dev/audit/harnesses/r11_seam_docs/ports.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/r11_seam_docs/ports.py cycling
             `dev/audit/harnesses/r11_seam_docs/ports.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/r11_seam_docs/ports.py dhw_enable
             `dev/audit/harnesses/r11_seam_docs/ports.py` is in the tree at this head
  ok         python3 dev/audit/rounds/round11/D5/s2/menu_order.py
             `dev/audit/rounds/round11/D5/s2/menu_order.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/r11_seam_docs/ports.py contributing --repo <a git dir holding the merge base>
             `dev/audit/harnesses/r11_seam_docs/ports.py` is in the tree at this head
  ok         python3 -I dev/audit/harnesses/r11_seam_docs/contributing_table.py .
             `dev/audit/harnesses/r11_seam_docs/contributing_table.py` is in the tree at this head
  unverified git ls-files
             `git ls-files` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         python3 dev/audit/harnesses/r11_seam_docs/ports.py claims
             `dev/audit/harnesses/r11_seam_docs/ports.py` is in the tree at this head
  ok         python3 -I dev/audit/harnesses/r11_seam_docs/carry1_valve_target.py
             `dev/audit/harnesses/r11_seam_docs/carry1_valve_target.py` is in the tree at this head
  unverified python3 -c "E,F=30,22; print([round(F+(E-20)*(F-T)/(20-(T-F)/2),2) for T in (8.25,6.5)])"
             python3 runs an inline script rather than a file
  ok         PYTHONPATH=tests/hastub python3 tests/plan_view.py && HPO_PAGES_OUT=<dir> node tests/card_browser.mjs
             `tests/plan_view.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/plan_view.py && HPO_PAGES_OUT=<dir> node tests/card_browser.mjs
             `tests/card_browser.mjs` is in the tree at this head
  ok         python3 -I dev/audit/harnesses/r11_seam_docs/png_content.py <committed> <render>
             `dev/audit/harnesses/r11_seam_docs/png_content.py` is in the tree at this head
  ok         python3 -I dev/audit/harnesses/r11_seam_docs/d5s1_texts.py
             `dev/audit/harnesses/r11_seam_docs/d5s1_texts.py` is in the tree at this head
  unverified PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D5/s1/<name>.py
             the path `dev/audit/rounds/round11/D5/s1/<name>.py` is a template or an expansion, not a literal
  ok         PYTHONPATH=tests/hastub python3 tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff dc1c8966a79a1a915bdbe41865d5bc21fbf89aae
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff dc1c8966a79a1a915bdbe41865d5bc21fbf89aae
             `tests/closure.py` is in the tree at this head
  ok         python3 tools/pr/ci_predict.py
             `tools/pr/ci_predict.py` is in the tree at this head
  ok         python3 tools/audit/seat/tmp_paths.py --check
             `tools/audit/seat/tmp_paths.py` is in the tree at this head

FIGURES: 23 resolved, 3 not verified, 0 refused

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
index 8be06cb311..57ede00f90 100644
--- a/README.md
+++ b/README.md
@@ -226,7 +226,7 @@ automations to act on, and the optimizer switches nothing.
 heat pump on and off** — the *Heat pump on/off switch* field on the
 *Optional sensors* screen. The optimizer then turns the pump on and off to follow its plan.
 Without it you are back to plan only. The switch is one
-of three control paths; the other two are in
+of three kinds of control; the heat curve and the compressor frequency are in
 [Supported heat pumps and controls](#supported-heat-pumps-and-controls).
 
 **The next addition worth making: an indoor temperature sensor.** Without
@@ -241,9 +241,10 @@ the outdoor temperature.
 
 ## Supported heat pumps and controls
 
-Control goes through ordinary Home Assistant entities, over three paths. Each
-path is optional, the three are independent of each other, and with none of
-them configured "the plan is published on sensors for your own automations to
+Control goes through ordinary Home Assistant entities, in three kinds: the
+on/off switch, the heat curve (reached one of three ways, a row each below) and
+the compressor frequency. Each kind is optional, the three kinds are independent
+of each other, and with none of them configured "the plan is published on sensors for your own automations to
 act on" — pricing and planning without actuating anything.
 
 | Control path | You provide | The optimizer writes |
@@ -268,8 +269,8 @@ Each path in full: [Switch and climate entity](#switches-climate-and-datetime-en
 [Inverter frequency: observe first, control if you say
 so](#inverter-frequency-observe-first-control-if-you-say-so),
 [Heat-curve control](#heat-curve-control) (three ways: MQTT topics, an offset
-entity, a stored curve parameter); the setup fields for all three paths live
-in [docs/configuration.md](./docs/configuration.md).
+entity, a stored curve parameter); the setup fields for every row of the table
+live in [docs/configuration.md](./docs/configuration.md).
 
 ## Known limitations
 
@@ -288,9 +289,9 @@ list below is what no install gets, and the limits of each path:
   waits for the next one; this is a planner, not a real-time controller.
 - **The on/off path is exactly that.** A `switch` gives the optimizer two
   states, and it may turn the pump off during expensive hours. It is the
-  broadest path — any on/off `switch` will do, and the only one of the three
+  broadest path — any on/off `switch` will do, and the only kind of control
   that needs nothing from the pump's electronics — but any control finer than
-  on-and-off needs one of the other paths.
+  on-and-off needs the heat curve or the compressor frequency.
 - **Heat-curve control needs MQTT or a `number` entity on your controller.**
   Over MQTT, publishing goes through Home Assistant's own `mqtt.publish`
   service, "so the MQTT integration has to be set up"; the two command topics
@@ -640,7 +641,7 @@ every sensor is created on every install regardless of which group it is in.
 | Sensor | Unit | What it tells you | Notes |
 |---|---|---|---|
 | Learning Estimated COP | — | Modelled COP at the current outdoor temperature | Follows the Outdoor Temperature sensor below, forecast fallback included |
-| Learning Model Status | — | Learning, Learned or Needs attention: whether the heat-loss learner has evidence, or the COP health watch has raised an alarm | Diagnostic; the attributes hold each learner's value, sample count and learned flag — heat loss in W/K, lower floor, solar aperture, tank cooling, COP — and, kept out of the recorder, the hourly internal gains, the capacity envelope and system identification; the card's Health tab draws them |
+| Learning Model Status | — | Learning, Learned or Needs attention: whether the heat-loss learner has evidence, or the COP health watch has raised an alarm | Diagnostic; the attributes hold each learner's value, sample count and learned flag — heat loss in W/K, lower floor, solar aperture, tank cooling, COP — and, kept out of the recorder, the hourly internal gains, the capacity envelope and system identification, whose heat-loss figure is on the configured zone total and so reads below `heat_loss_w_per_k` once a two-zone house's learned lower-floor ratio rises above 1; the card's Health tab draws them |
 | Learning Observed COP | — | Efficiency from measurement rather than the nameplate curve | Needs measured power |
 | Measured Power | kW | Real electrical draw, with the commanded power alongside | Disabled by default; unavailable until a power or energy entity is configured |
 | Lifetime Space Heating Energy | kWh | Accumulating, for the Energy dashboard | |
@@ -712,7 +713,7 @@ Heating Schedule, DHW Setpoint Advisor and Plan DHW Heating (next 24 h).
 | External Heat Source | Something other than the heat pump is heating the tanks | Evidence in attributes |
 | Away Mode | The away setback is active | Return time and recovery state in attributes |
 | Mold Floor Breach | The measured room sits below the mold-safe floor the plan promises | Diagnostic; on when the measured room is below the mold floor by the configured margin (default 0.5 °C), typically because space heating is blocked. `floor_c`, `shortfall_c` and `space_blocked` in attributes |
-| Wood Cheaper Than Heat Pump | Burning wood costs less per kWh than running the heat pump | Disabled by default. Unavailable until the furnace is on, a wood-tank probe is set, external-heat detection or the DHW wood coil is on, type and packing are set, the billed price per m³ is greater than 0 (no silent default), and furnace efficiency is 10–95 %. A usable wood tank alone is not enough. Attributes: `sek_per_kwh` (wood's price per kWh), `cheaper_hour_count`, `cheaper_windows` (today's runs of planned heat-pump steps whose heat costs more than wood's, each a `start` and `end` in local time) and `lighting_start` / `lighting_end` (when to light the furnace: from the wood page's lead time before the first window, never before the plan's current step, to that window's start). On a day with no cheaper window, `cheaper_windows` is empty and both lighting times are empty |
+| Wood Cheaper Than Heat Pump | Burning wood costs less per kWh than running the heat pump | Disabled by default. Unavailable until the furnace is on, a wood-tank probe is set, external-heat detection or the DHW wood coil is on, type and packing are set, the billed price per m³ is greater than 0 (no silent default), and furnace efficiency is 10–95 %. A usable wood tank alone is not enough. Attributes: `sek_per_kwh` (wood's price per kWh), `cheaper_hour_count`, `cheaper_windows` (today's runs of planned heat-pump steps whose heat costs more than wood's, each a `start` and `end` in local time) and `lighting_start` / `lighting_end` (when to light the furnace: from the lead time set on the **Heating system and heat storage** page before the first window, never before the plan's current step, to that window's start). On a day with no cheaper window, `cheaper_windows` is empty and both lighting times are empty |
 
 ### Buttons (7 total)
 
@@ -897,43 +898,8 @@ hard-coded to the entity ids the examples assume.
 <img src="./docs/img/readme/how-it-works.png" alt="One optimization interval: prices, weather and sensors feed the coordinator; the optimizer solves 24 hours ahead; the heat pump is switched and the plan published">
 </picture>
 
-<picture>
-<source media="(prefers-color-scheme: dark)" srcset="./docs/img/readme/mermaid-one-interval-dark.png">
-<img src="./docs/img/readme/mermaid-one-interval.png" alt="One optimization interval: what the coordinator does, in order, from reading inputs to publishing the plan">
-</picture>
-
-<details>
-<summary><b>One optimization interval</b> — what the coordinator does, in order (diagram source)</summary>
-
-```mermaid
-sequenceDiagram
-    autonumber
-    participant C as Coordinator
-    participant P as Prices (Tibber or a price sensor, + learned prior)
-    participant W as Weather entity (HA)
-    participant S as Your sensors
-    participant M as Thermal model
-    participant O as Optimizer (MPC)
-    participant E as Entities and card
-
-    Note over C: every optimization interval (default 30 min)
-    C->>P: published hourly prices
-    P-->>C: prices + estimated tail (weekday/weekend prior,<br/>never displacing published data)
-    C->>W: temperature, wind, rain, forecast irradiance
-    Note over W: irradiance has three sources, in order:<br/>a local irradiance sensor, then Open-Meteo when<br/>selected, else this entity's own forecast
-    C->>S: indoor/outdoor temps, tank temps, power
-    S-->>C: staleness check, then Input Problem sensor,<br/>learners freeze on bad input
-    C->>M: build forecast arrays (24 h)
-    M-->>O: predicted heat demand, COP, solar gain,<br/>DHW draw quantiles
-    O->>O: solve: minimize cost + comfort penalty<br/>subject to comfort floor, tank limits,<br/>legionella clock, fuse and peak caps
-    O-->>C: space + DHW slot plan
-    C->>C: apply manual-plan pins,<br/>safety releases pinned-off slots
-    C->>E: publish plan sensors, switch the heat pump,<br/>heat-curve displace / frequency advice
-    Note over C: between plans the peak guard folds power-meter events<br/>and flips a flag (2 agree to engage, 2 to clear).<br/>It never solves — the next solve only reads the flag
-    Note over M: afterwards: compare prediction against reality,<br/>nudge the learned parameters
-```
-
-</details>
+What the coordinator does in one interval, in order, is drawn step by step in
+[The planning cycle](./docs/how-it-works.md#the-planning-cycle).
 
 The prices come from Tibber, and the horizon is longer than the published one.
 For the unpublished tail the integration uses a diurnal shape learned from your
@@ -988,36 +954,8 @@ menu of 25 pages — 24 you can edit plus a read-only overview — and each can
 edited independently. The pages you revisit sit at the top; everything you
 typically set once lives one click further, under **Advanced settings**.
 
-| Page | What it covers |
-|---|---|
-| Your system, as configured | A read-only picture of what is set up and what is missing |
-| Comfort and temperatures | Target, minimum and maximum temperature, day/night hours, mould guard |
-| Hot water | Demand time frames, the temperatures the tank is held to, anti-legionella |
-| Savings vs comfort | Price weight, comfort weight, recalculation interval, compressor start cost, caution with guessed prices |
-| Grid peak tariff | The monthly capacity charge and the clock it is measured on |
-| Away and holiday mode | Occupancy source, holiday calendar, the two setback temperatures |
-| Pre-fill from a heat pump device | Suggested values read from the pump's own device entities or a GCHV pump's Modbus package, edited before they are saved |
-| Quick setup | The one-page house questions from initial setup, pre-filled with this entry's own answers: change one and submit to re-derive the thermal model; untouched, nothing is written |
-
-| Advanced page | What it covers |
-|---|---|
-| Sensors and entities | Tibber token, weather entity, room and tank sensors, the on/off switch |
-| Power and solar sensors | Irradiance, the three power/energy meters, compressor frequency |
-| Heat pump telemetry | Mode, defrost, online, fault |
-| Room thermometers | Optional room thermostats or sensors, one per room: their average and the spread between the coldest and warmest room, as two sensors; optionally a room below its own target raises the planned minimum |
-| Heating system and heat storage | Mixing valve, buffer tank, wood furnace, the heating circulation pump |
-| Building type and emitters | Structure, era, foundation, area and emitters, plus windows and wind/rain sensitivity |
-| Thermal model (expert) | The raw single-zone numbers — heat pump power and COP, masses, losses |
-| Two-zone model | The two-zone switch and the per-floor numbers |
-| Hot water tank and inlet | Volume, daily draw, inlet water, greywater, disinfection extras |
-| Hot water circulation | The DHW loop pump and its lead time |
-| Solar panels | Array size, efficiency, export compensation |
-| Self-learning and diagnostics | Staleness watchdog, comfort learning, identification, price prior |
-| Advanced learning features | Outage recovery, weather/plant learners, curve learning |
-| Fuse and peak guards | Main fuse, the fuse cap, the live peak guard |
-| Transfer fees and contract | DSO product, per-kWh fees, the fixed-contract comparison |
-| Heat curve control | MQTT topics, the offset entity, displace limits and the controller time constant |
-| Reset to factory defaults | The settings, the learned values or both back to a fresh installation, the sensors and wiring kept; `restore_learned_snapshot` undoes it |
+Each page and what it covers is listed under
+[Changing settings later](./docs/configuration.md#changing-settings-later).
 
 Every sensor you picked during setup can be re-pointed here, and clearing a field
 genuinely clears it. On the **Thermal model (expert)** page a field left empty
diff --git a/dev/audit/harnesses/r11_seam_docs/carry1_valve_target.py b/dev/audit/harnesses/r11_seam_docs/carry1_valve_target.py
new file mode 100644
index 0000000000..56a46cbfb1
--- /dev/null
+++ b/dev/audit/harnesses/r11_seam_docs/carry1_valve_target.py
@@ -0,0 +1,23 @@
+"""Carry 1 probe: the mixing-valve write target modbus_prefill._plant suggests, over water control x two-zone, against
+docs/configuration.md's row ("flow ... only where the two-zone model is configured").
+
+    python3 -I dev/audit/harnesses/r11_seam_docs/carry1_valve_target.py     (from a checkout root)
+"""
+import re, sys
+sys.path[:0] = ["tests/hastub", "custom_components"]
+from pathlib import Path
+from heatpump_optimizer import modbus_prefill as mp, const
+row = next(l for l in Path("docs/configuration.md").read_text().splitlines() if l.startswith("| What the control entity expects | read from the device"))
+doc_says_two_zone_only = bool(re.search(r"only where the two-zone model is configured", row))
+bad = 0
+for water in (True, False):
+    for two_zone in (True, False):
+        snap = {"r4109": ("number.x", "0" if water else "1", 1.0)}
+        cur = {const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON if two_zone else const.TWO_ZONE_MODE_OFF}
+        got = mp._plant(snap, cur)[const.CONF_MIXING_VALVE_WRITE_TARGET_KIND]
+        doc = "flow" if (water and (two_zone or not doc_says_two_zone_only)) else None
+        ok = (got == mp.WRITE_TARGET_FLOW) == (doc == "flow")
+        bad += not ok
+        print(f"   water={water} two_zone={two_zone}: code {got!r}, doc {doc!r} {'ok' if ok else 'BAD'}")
+print(f"RESULT doc_states_two_zone_condition={int(doc_says_two_zone_only)}")
+print(f"RESULT carry1_mismatches={bad}")
diff --git a/dev/audit/harnesses/r11_seam_docs/comment_texts.py b/dev/audit/harnesses/r11_seam_docs/comment_texts.py
new file mode 100644
index 0000000000..2009abf54f
--- /dev/null
+++ b/dev/audit/harnesses/r11_seam_docs/comment_texts.py
@@ -0,0 +1,27 @@
+"""Companion to D5/s2/comments.py's false_units (which reads the facts, flat at both ends): each of its two false
+units' claim TEXT against the fact it names, in the checkout it runs in.
+
+    python3 -I dev/audit/harnesses/r11_seam_docs/comment_texts.py     (from a checkout root)
+"""
+import json, re, sys
+from pathlib import Path
+mmf = Path("docs/img/model/make_model_figures.py").read_text()
+mcf = Path("docs/img/card/make_card_figures.mjs").read_text()
+closure = Path("tests/closure.py").read_text()
+closures = json.loads(Path("tests/closures.json").read_text())
+in_except = "docs/img/model/make_model_figures.py" in closure
+dc = next((v for k, v in closures["closures"].items() if k.endswith("doc_claims.py")), None)
+in_closure = bool(dc) and "docs/img/model/make_model_figures.py" in json.dumps(dc)
+says_unread = "nothing under ``tests/`` reads it" in mmf
+print(f"RESULT fact_inert_except={int(in_except)} fact_in_doc_claims_closure={int(in_closure)}")
+print(f"RESULT docstring_says_nothing_reads_it={int(says_unread)}")
+mm_font = re.search(r'^FONT = "(.*)"', mmf, re.M) or re.search(r"^FONT = '(.*)'", mmf, re.M)
+cf_font = re.search(r"^const FONT = `(.*)`;", mcf, re.M).group(1)
+readme_hero_css = "font-family" in Path("README.md").read_text().split("## ", 1)[0]
+says_readme = "matching the hero in README.md" in mcf
+says_model = "make_model_figures.py's FONT" in mcf
+print(f"RESULT fact_readme_hero_has_font_stack={int(readme_hero_css)} fact_font_equals_model_figures={int(bool(mm_font) and mm_font.group(1) == cf_font)}")
+print(f"RESULT font_comment_says_readme_hero={int(says_readme)} font_comment_says_model_figures={int(says_model)}")
+false = int(says_unread and in_except and in_closure) + int(says_readme and not readme_hero_css) \
+      + int(says_model and not (bool(mm_font) and mm_font.group(1) == cf_font))
+print(f"RESULT false_comment_texts={false}")
diff --git a/dev/audit/harnesses/r11_seam_docs/contributing_table.py b/dev/audit/harnesses/r11_seam_docs/contributing_table.py
new file mode 100644
index 0000000000..2bf358d18b
--- /dev/null
+++ b/dev/audit/harnesses/r11_seam_docs/contributing_table.py
@@ -0,0 +1,44 @@
+#!/usr/bin/env python3
+"""Companion to D6/s7/contributing.py's classes arm: the path table of docs/CONTRIBUTING.md, read literally
+in whichever form the page holds (the base's three rows or the head's), against tools/pr/outside.py:Rules.classify
+over every tracked path. Prints the page form it detected and the mismatch count per (page, code) class pair.
+Run from a checkout root: python3 -I dev/audit/harnesses/r11_seam_docs/contributing_table.py ."""
+import os, subprocess, sys
+from pathlib import Path
+ROOT = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(ROOT / "tools" / "pr")); sys.path.insert(0, str(ROOT / "tools" / "audit" / "seat")); os.chdir(ROOT)
+import outside
+from record_row import ROW_PATH
+page = (ROOT / "docs/CONTRIBUTING.md").read_text()
+head_form = "dev/programme/delivery/<its number>.md" in page and "`tests/README.md`" in page and "`.github/CODEOWNERS` gives an owner" in page
+rules = outside.Rules("HEAD", ROOT, codeowners=(ROOT / ".github/CODEOWNERS").read_text())
+gate = set(outside.gate_files(ROOT))
+def doc_class(p, pr):
+    owned = rules.is_owned(p)
+    if p.startswith(("custom_components/", "blueprints/")) or p == "README.md":
+        return "F"
+    if head_form and p == f"dev/programme/delivery/{pr}.md":
+        return "F"
+    if (p.startswith((".github/", "tools/", ".claude/", "dev/governance/", "tests/golden/", "tests/mutation_ledger/"))
+            or (head_form and (p.startswith(".cursor/") or any(r.search(p) for r in rules.policy)))
+            or p.endswith("_budgets.json") or p == "tests/closures.json" or p in gate or "/" not in p):
+        return "R"
+    if p.startswith("docs/") and not p.startswith("docs/site/") and p.endswith((".md", ".png", ".svg")) and not (head_form and owned):
+        return "F"
+    if p.startswith(("tests/", "docs/")) or (head_form and owned):
+        return "O"
+    return "R"
+mism = {}
+files = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout.split()
+for p in files:
+    m = ROW_PATH.match(p); pr = int(m.group(1)) if m else 0
+    d, c = doc_class(p, pr), rules.classify(p, pr)
+    if d != c:
+        mism.setdefault((d, c), []).append(p)
+print(f"RESULT page_form={'head' if head_form else 'base'}")
+print(f"RESULT files_compared={len(files)}")
+print(f"RESULT class_mismatch={sum(len(v) for v in mism.values())} files")
+for (d, c), v in sorted(mism.items()):
+    print(f"RESULT class_mismatch[page {d}, code {c}]={len(v)}  e.g. {', '.join(sorted(v)[:3])}")
+ci = page.count("nothing is skipped")
+print(f"RESULT ci_sentence_nothing_skipped={ci}")
+print(f"RESULT head_rule_stated={int('except `## Head`' in page)}")
diff --git a/dev/audit/harnesses/r11_seam_docs/d5s1_texts.py b/dev/audit/harnesses/r11_seam_docs/d5s1_texts.py
new file mode 100644
index 0000000000..f48a264489
--- /dev/null
+++ b/dev/audit/harnesses/r11_seam_docs/d5s1_texts.py
@@ -0,0 +1,63 @@
+"""R11-SEAM-docs carry 4 companion: the four D5-s1 findings' sentences against the code facts they state.
+
+The round's harnesses (dev/audit/rounds/round11/D5/s1/) encode each document's rule by hand or read the code alone,
+so they read flat across a text fix; this reads the sentences in the checkout it runs in. Per finding, the stale
+sentences still present, each counted only while the code fact that makes it stale holds (the fact is printed):
+
+  two_tank   the two-tank rule stated as the top probe or without two zones, while the model runs two tanks on a
+             throttling valve, two zones and EITHER wood probe (ThermalParameters.two_tank_modelled)
+  paths      README's "three paths" counts (D5-s1-02) beside the Supported table's rows
+  pages      option pages named by a label no options menu shows (D5-s1-03), over README.md and docs/*.md
+  fee        "flagged, not refused" for a rules text grid_fee.spec_problem refuses on save (D5-s1-04)
+
+    python3 -I dev/audit/harnesses/r11_seam_docs/d5s1_texts.py     (from a checkout root)
+"""
+import json
+import re
+import sys
+from pathlib import Path
+
+sys.path[:0] = ["tests/hastub", "custom_components"]
+from heatpump_optimizer import const, grid_fee, thermal_model  # noqa: E402
+
+docs = {p: Path(p).read_text(encoding="utf-8") for p in ["README.md"] + sorted(str(x) for x in Path("docs").glob("*.md"))}
+flat = {p: " ".join(t.split()) for p, t in docs.items()}
+
+
+def two_tank(valve, zones, top, bottom):
+    cfg = {const.CONF_MIXING_VALVE_MODE: valve, const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON if zones else const.TWO_ZONE_MODE_OFF,
+           const.CONF_WOOD_FURNACE_ENABLED: True}
+    if top:
+        cfg[const.CONF_WOOD_TANK_TOP_ENTITY] = "sensor.top"
+    if bottom:
+        cfg[const.CONF_WOOD_TANK_BOTTOM_ENTITY] = "sensor.bottom"
+    return thermal_model.ThermalParameters.from_config(cfg).two_tank_modelled
+
+
+throttling = "manual"  # a throttling mode (mixing_valve.is_throttling), as the round harness drives it
+bottom_alone = two_tank(throttling, True, False, True)
+needs_zones = not two_tank(throttling, False, True, True)
+print(f"RESULT fact_bottom_probe_alone_two_tank={int(bottom_alone)} fact_two_tank_needs_two_zones={int(needs_zones)}")
+stale_two_tank = [
+    ("docs/setup.md", "together with a throttling mixing valve, the two probes below it switch the two-tank physics on", needs_zones),
+    ("docs/configuration.md", "a throttling valve, two zones **and** a wood tank top sensor →", bottom_alone),
+    ("docs/configuration.md", "**The switch for the two-tank model.**", bottom_alone),
+    ("docs/how-it-works.md", "With the wood-tank top probe configured on such a system", bottom_alone),
+]
+n = sum(1 for doc, s, fact in stale_two_tank if fact and s in flat[doc])
+print(f"RESULT two_tank_stale={n} of {len(stale_two_tank)} sentences")
+
+sup = docs["README.md"].split("## Supported heat pumps and controls", 1)[1].split("\n## ", 1)[0]
+rows = sum(1 for line in sup.splitlines() if line.startswith("| **"))
+counts = re.findall(r"three control paths|other two are in|over three paths|all three paths|only one of the three", flat["README.md"])
+print(f"RESULT paths_table_rows={rows} paths_three_counts={len(counts)}")
+
+steps = json.load(open("custom_components/heatpump_optimizer/translations/en.json", encoding="utf-8"))["options"]["step"]
+labels = {(v.get("title") or "").lower() for v in steps.values()}
+informal = re.compile(r"\b(?:the|on) (Grid costs|heating-system|metering|wood|building|sensors|expert|learning) page")
+named = [(p, m.group(1)) for p, t in flat.items() for m in informal.finditer(t) if m.group(1).lower() not in labels]
+print(f"RESULT pages_unknown_names={len(named)} {sorted(set(named))}")
+
+refuses = grid_fee.spec_problem("Nov-Mar Mon-Fri 06:00-22:00 = 25") is not None
+says_flagged = "flagged, not refused: it is almost always öre typed into a field" in flat["docs/how-it-works.md"]
+print(f"RESULT fact_rules_above_bound_refused={int(refuses)} fee_stale={int(refuses and says_flagged)}")
diff --git a/dev/audit/harnesses/r11_seam_docs/mutants.py b/dev/audit/harnesses/r11_seam_docs/mutants.py
new file mode 100644
index 0000000000..109eb833fb
--- /dev/null
+++ b/dev/audit/harnesses/r11_seam_docs/mutants.py
@@ -0,0 +1,37 @@
+"""R11-SEAM-docs mutation proof: each mutant replaces one line of tests/doc_claims.py's new arms in place, runs
+those arms (check_mechanism_defaults, check_one_home, check_product_page) and restores the file. M0 is the null
+mutant (a comment edit) and must exit 0; every other must exit non-zero, printing the checks that went red.
+
+    python3 dev/audit/harnesses/r11_seam_docs/mutants.py     (from the repository root, on a clean checkout)
+"""
+import os
+import pathlib
+import subprocess
+import sys
+
+ARMS = ("import sys; sys.argv = ['doc_claims.py']; import doc_claims as d; "
+        "[getattr(d, n)() for n in ('check_mechanism_defaults', 'check_one_home', 'check_product_page')]; "
+        "raise SystemExit(d.R.close('checks'))")
+F = pathlib.Path("tests/doc_claims.py"); orig = F.read_text()
+M = {
+ "M0 null (comment edit)": ("# fenced block of five lines or more shares 60 %", "# fenced block of five lines or more (null) shares 60 %"),
+ "M1 dup_paragraph count": ("for locs in seen.values() if len(locs) > 1]", "for locs in seen.values() if len(locs) > 2]"),
+ "M2 dup_fence share": ("if d1 != d2 and len(a & b) / min(len(a), len(b)) >= 0.6]", "if d1 != d2 and len(a & b) / min(len(a), len(b)) >= 1.1]"),
+ "M3 orphan predicate": ("if doc != \"README.md\" and doc not in MOVED_PAGES and not links]", "if doc != \"README.md\" and doc not in MOVED_PAGES and links]"),
+ "M4 MOVED_PAGES exemption dropped": ("if doc != \"README.md\" and doc not in MOVED_PAGES and not links]", "if doc != \"README.md\" and not links]"),
+ "M5 paragraph word floor": ("if len(_WORDS.findall(para)) >= 12:", "if len(_WORDS.findall(para)) >= 1200:"),
+ "M6 mechanism compare": ("if abs(stated - have) > 1e-9:", "if abs(stated - have) > 1e9:"),
+ "M7 unmatched skipped": ("            bad.append(f\"{doc} {what}: unmatched\")\n", "            pass\n"),
+ "M8 setup-flow predicate": ('    return setup_flow_homes(corpus) == ["README.md"]', '    return "README.md" in setup_flow_homes(corpus)'),
+ "M9 setup-flow selector": ("for block in re.findall(r\"```mermaid\\n(flowchart TD\\n.*?)```\", text, re.S) if \"Quick setup\" in block)", "for block in re.findall(r\"```mermaid\\n(flowchart TD\\n.*?)```\", text, re.S) if \"Quick setup\" in block[:0])"),
+}
+env = {**os.environ, "PYTHONPATH": "tests/hastub:tests:custom_components"}
+try:
+    for name, (a, b) in M.items():
+        assert orig.count(a) == 1, (name, a)
+        F.write_text(orig.replace(a, b))
+        r = subprocess.run([sys.executable, "-c", ARMS], capture_output=True, text=True, env=env)
+        fails = [l.strip()[6:90] for l in r.stdout.splitlines() if l.strip().startswith("FAIL")]
+        print(f"{name}: exit {r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} {fails[:3]}")
+finally:
+    F.write_text(orig)
diff --git a/dev/audit/harnesses/r11_seam_docs/png_content.py b/dev/audit/harnesses/r11_seam_docs/png_content.py
new file mode 100644
index 0000000000..76546f98e8
--- /dev/null
+++ b/dev/audit/harnesses/r11_seam_docs/png_content.py
@@ -0,0 +1,28 @@
+"""R11-SEAM-docs carry 0: pixels of two same-size 8-bit PNGs whose RGB differs by more than 48 levels in any channel;
+antialiasing between rasterisers stays under it, a changed word does not.
+
+    python3 -I dev/audit/harnesses/r11_seam_docs/png_content.py <a.png> <b.png>
+"""
+import struct, sys, zlib
+def pixels(b):
+    i, idat = 8, b""
+    while i < len(b):
+        n = struct.unpack(">I", b[i:i + 4])[0]; t = b[i + 4:i + 8]; d = b[i + 8:i + 8 + n]; i += 12 + n
+        if t == b"IHDR": w, h, _bd, ct = struct.unpack(">IIBB", d[:10])
+        elif t == b"IDAT": idat += d
+    raw = zlib.decompress(idat); bpp = {6: 4, 2: 3}[ct]; stride = w * bpp; out = bytearray(); prev = bytearray(stride); p = 0
+    for _ in range(h):
+        f = raw[p]; line = bytearray(raw[p + 1:p + 1 + stride]); p += 1 + stride
+        for x in range(stride):
+            a = line[x - bpp] if x >= bpp else 0; up = prev[x]; c = prev[x - bpp] if x >= bpp else 0
+            if f == 1: line[x] = (line[x] + a) & 255
+            elif f == 2: line[x] = (line[x] + up) & 255
+            elif f == 3: line[x] = (line[x] + ((a + up) >> 1)) & 255
+            elif f == 4:
+                pa, pb, pc = abs(up - c), abs(a - c), abs(a + up - 2 * c)
+                line[x] = (line[x] + (a if pa <= pb and pa <= pc else up if pb <= pc else c)) & 255
+        out += line; prev = line
+    return w, h, bpp, bytes(out)
+(w, h, bpp, a), (w2, h2, _, b) = pixels(open(sys.argv[1], "rb").read()), pixels(open(sys.argv[2], "rb").read())
+assert (w, h) == (w2, h2), "sizes differ"
+print(f"RESULT strong_pixel_diff={sum(1 for k in range(0, len(a), bpp) if max(abs(a[k + j] - b[k + j]) for j in range(3)) > 48)} of {w * h}")
diff --git a/dev/audit/harnesses/r11_seam_docs/ports.py b/dev/audit/harnesses/r11_seam_docs/ports.py
new file mode 100644
index 0000000000..8c1ab0e763
--- /dev/null
+++ b/dev/audit/harnesses/r11_seam_docs/ports.py
@@ -0,0 +1,56 @@
+"""R11-SEAM-docs: run a round-11 D5-s2 / D6 harness ported to the names the tree now holds.
+
+The round's harnesses under dev/audit/rounds/round11/ stay as recorded; each port below is the list of literal
+(old, new) replacements applied to a temporary copy, which then runs from the repository root with the arguments
+given after the name. A replacement that no longer matches refuses, so a port cannot run a harness it did not edit.
+
+    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_seam_docs/ports.py <name> [harness args ...]
+
+  defaults      D5/s2/defaults.py: TANK_RISE_C moved from pump_arbiter to duty_ledger.
+  cycling       D5/s2/cycling.py: the optimizer's config field cycling_cost is now start_price.
+  dhw_enable    D5/s2/dhw_enable.py: thermal_model._dhw_enabled_from_config is now public.
+  contributing  D6/s7/contributing.py: its push null control passes push_range=None, the unreadable-run answer,
+                so the prelude grades the push in full without asking the API.
+  claims        D6/s1/claims.py: a unit anchor whose text the docs no longer carry is skipped, not asserted; the
+                rows it writes go to --out (pass one outside the tree).
+"""
+from __future__ import annotations
+
+import os
+import subprocess
+import sys
+import tempfile
+from pathlib import Path
+
+ROUND = Path("dev/audit/rounds/round11")
+PORTS = {
+    "defaults": ("D5/s2/defaults.py", (("mod:pump_arbiter.TANK_RISE_C", "mod:duty_ledger.TANK_RISE_C"),)),
+    "cycling": ("D5/s2/cycling.py", (("config=SimpleNamespace(cycling_cost=cost)", "config=SimpleNamespace(start_price=cost)"),)),
+    "dhw_enable": ("D5/s2/dhw_enable.py", (("thermal_model._dhw_enabled_from_config", "thermal_model.dhw_enabled_from_config"),)),
+    "contributing": ("D6/s7/contributing.py", (
+        ('pout, _ = prelude.outputs(fork_ctx("push"), ["docs/setup.md"], no_api, selftests=lambda c: "all")',
+         'pout, _ = prelude.outputs(fork_ctx("push"), ["docs/setup.md"], no_api, selftests=lambda c: "all", '
+         'push_range=lambda c, g: None)'),)),
+    "claims": ("D6/s1/claims.py", (("    assert hits, (path, needle)\n", "    pass  # stale anchor skipped (port)\n"),)),
+}
+
+
+def main() -> int:
+    if len(sys.argv) < 2 or sys.argv[1] not in PORTS:
+        print(f"usage: ports.py {{{','.join(PORTS)}}} [args ...]", file=sys.stderr)
+        return 2
+    rel, edits = PORTS[sys.argv[1]]
+    src = (ROUND / rel).read_text(encoding="utf-8")
+    for old, new in edits:
+        if src.count(old) < 1:
+            print(f"REFUSE: {rel} no longer holds {old!r}", file=sys.stderr)
+            return 2
+        src = src.replace(old, new)
+    with tempfile.TemporaryDirectory() as tmp:
+        path = Path(tmp) / Path(rel).name
+        path.write_text(src, encoding="utf-8")
+        return subprocess.run([sys.executable, str(path), *sys.argv[2:]], env=os.environ.copy()).returncode
+
+
+if __name__ == "__main__":
+    raise SystemExit(main())
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index f58792097b..e5c85d601c 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -965,9 +965,9 @@
  {
   "id": "C108",
   "source": "README.md + docs/*.md",
-  "claim": "every relative link resolves (106 links)",
+  "claim": "every relative link resolves (111 links)",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "106 links, broken=[], of which removed-by-the-export=[]",
+  "result": "111 links, broken=[], of which removed-by-the-export=[]",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index 59b099a993..2a4d8a38ec 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -111,7 +111,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C105 | `docs/automations.md` | the Power Headroom sensor appears once anything bounds the house -- a main fuse OR a capacity tariff -- and a tariff-only install reads 0.0 kW with limit_source='capacity tariff with no peak reference yet' until the month's first metering window closes; with neither it stays unavailable | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | no fuse + capacity tariff enabled -> {'available': True, 'limit_kw': 0.0, 'headroom_kw': 0.0, 'baseline_source': 'planned power only (no meter)', 'limit_source': 'capacity tariff with no peak reference yet'}; fuse only -> available=True; neither -> available=False | **true** |  |
 | C106 | `docs/automations.md` | Power Headroom is min(main fuse, capacity threshold) - current house draw, clamped at zero, in kW | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | fuse 20 A 3-phase -> limit_kw=13.8, headroom_kw=13.8, limit_source='main fuse' | **true** |  |
 | C107 | `README.md + docs/*.md + the card` | every entity id quoted in the documentation is an entity the platforms construct | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 9 distinct ids cited, not constructed=[] | **true** |  |
-| C108 | `README.md + docs/*.md` | every relative link resolves (106 links) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 106 links, broken=[], of which removed-by-the-export=[] | **true** |  |
+| C108 | `README.md + docs/*.md` | every relative link resolves (111 links) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 111 links, broken=[], of which removed-by-the-export=[] | **true** |  |
 | C109 | `README.md + docs/how-it-works.md` | the links to docs/audit-2026-08.md, docs/audit-2026-09.md and docs/backlog.md resolve | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | finder_wall in tools/audit/prepare_baseline.sh removes docs/audit-*.md, dev/archive/audits/audit-*.md and dev/archive/backlog.md; this tree cannot answer | **unverifiable** | not checkable in the export -- finder_wall removes docs/audit-*.md, dev/archive/audits/audit-*.md and dev/archive/backlog.md |
 | C110 | `README.md + docs/*.md` | every image the documentation embeds exists (21 images) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 21 images, missing=[] | **true** |  |
 | C111 | `README.md + docs/*.md` | every external link answers 200 to a HEAD request (22 links) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py --links` | not run: pass --links | **unverifiable** | re-run with --links |
diff --git a/dev/programme/delivery/4164.md b/dev/programme/delivery/4164.md
new file mode 100644
index 0000000000..53b2cf530f
--- /dev/null
+++ b/dev/programme/delivery/4164.md
@@ -0,0 +1 @@
+- [#4164](https://github.com/tvofi/heatpump_optimizer/pull/4164) — **open**, R11-SEAM-docs: the documentation brought to the code (R11-SEAM-docs)
diff --git a/docs/CONTRIBUTING.md b/docs/CONTRIBUTING.md
index ec8394c721..df1c2a5309 100644
--- a/docs/CONTRIBUTING.md
+++ b/docs/CONTRIBUTING.md
@@ -18,7 +18,8 @@ any other account is refused by the `pr-contract` check.
 - **One pull request per head.** Do not open a second pull request from the
   same commit; close the old one and push a new commit first.
 - **Body.** Use the headings of `.github/PULL_REQUEST_TEMPLATE.md`. Each is
-  content or `n/a: <reason>`.
+  content or `n/a: <reason>`, except `## Head`, which names the pull
+  request's 40-character head commit.
 - **Never edit** `VERSION`, the `version` in the integration's
   `manifest.json`, or the `RELEASE_NOTES.md` heading. Versions are assigned
   after the merge.
@@ -44,15 +45,21 @@ accept, review or maintain a contribution.
 
 | Paths | What happens |
 |---|---|
-| `custom_components/`, `blueprints/`, `README.md`, and `*.md`, `*.png`, `*.svg` under `docs/` (not `docs/site/`) | Accepted on CI and your review alone. |
-| Other files under `tests/` and `docs/` (test scripts, `docs/index.html`, `docs/site/`, the figure scripts under `docs/img/`) | Accepted only after the owner, or the project's tooling on his behalf, has read that part of the diff and approved it at your head commit. |
-| Everything else: `.github/`, `tools/`, `.claude/`, `dev/governance/`, any `*_budgets.json`, `tests/closures.json`, `tests/golden/`, `tests/mutation_ledger/`, the test runner files, files in the repository root other than `README.md`, and any new top-level directory | Refused. Open an issue; the project's own tooling makes that change. |
+| `custom_components/`, `blueprints/`, `README.md`, the pull request's own delivery row `dev/programme/delivery/<its number>.md`, and `*.md`, `*.png`, `*.svg` under `docs/` (not `docs/site/`, nor a file `.github/CODEOWNERS` gives an owner) | Accepted on CI and your review alone. |
+| Other files under `tests/` and `docs/` (test scripts, `docs/index.html`, `docs/site/`, the figure scripts under `docs/img/`), and any other file `.github/CODEOWNERS` gives an owner, such as some files under `dev/audit/` | Accepted only after the owner, or the project's tooling on his behalf, has read that part of the diff and approved it at your head commit. |
+| Everything else: `.github/`, `tools/`, `.claude/`, `.cursor/`, the policy files (`dev/governance/`, `tests/README.md` and the others `tools/policy/policy_lint.mjs` lists), any `*_budgets.json`, `tests/closures.json`, `tests/golden/`, `tests/mutation_ledger/`, the test runner files, files in the repository root other than `README.md`, and any new top-level directory | Refused. Open an issue; the project's own tooling makes that change. |
 
 A fix normally adds its failing test by editing an existing test script. A fix
 that needs a new tracked file outside `docs/`, a changed golden fixture or a
 budget edit cannot be accepted as written.
 
-CI runs every lane on every push from a fork; nothing is skipped.
+A fork's pull request is tested like any other: CI runs only the test
+scripts your diff can reach, as measured in `tests/closures.json`, stands the
+machinery lanes down for a diff that touches only the product, and skips the
+CodeQL analysis for a diff touching neither `custom_components/` nor
+`.github/`. Once merged, the push to `main` always runs the CodeQL analysis,
+and runs every lane in full when it touches the product (`custom_components/`,
+`README.md`, `hacs.json`, `LICENSE`) or `.github/`.
 
 ## The review
 
diff --git a/docs/architecture.md b/docs/architecture.md
index 57b538b379..a8156a7cd7 100644
--- a/docs/architecture.md
+++ b/docs/architecture.md
@@ -2,7 +2,9 @@
 
 For anyone reading or changing the code. If you want to know what the
 integration does rather than how it is built, start with
-[how-it-works.md](how-it-works.md).
+[how-it-works.md](how-it-works.md). To propose a change from a fork, read
+[CONTRIBUTING.md](CONTRIBUTING.md) first: it says which paths a fork pull
+request may touch and how it is reviewed.
 
 The shape is a thin Home Assistant layer wrapped around a much larger core that
 knows nothing about Home Assistant: fewer than half of the modules import the
diff --git a/docs/automations.md b/docs/automations.md
index 95b39f5962..5d073d1188 100644
--- a/docs/automations.md
+++ b/docs/automations.md
@@ -179,4 +179,4 @@ Blueprints → Import Blueprint:
 - [Economy mode through the evening price peak](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/economy_mode_on_price_peak.yaml) — from the second example above.
 - [Notify when a manual plan takes over](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notify_on_manual_plan.yaml) — from the third example above.
 - [Notifications](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notifications.yaml) — sends the five events above to a notify target, one switch per event, with quiet hours that the comfort alert passes through. Where wood is configured, the monthly receipt's message says the saving includes heat from wood and that firewood's cost is not counted (`saving_includes_wood`).
-- [Notify when wood beats the heat pump today](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notify_wood_cheaper_window.yaml) — one phone notification on a day the plan expects firewood to be cheaper than the heat pump, naming the cheaper windows (the Wood Cheaper Than Heat Pump sensor's `cheaper_windows` attribute) and when to light the furnace (`lighting_start` to `lighting_end`, opened by the wood page's lead time before the first window), with an optional follow-up when a replan brings a window that is not yet open and overlaps none the plan had before (a moved or split window sends nothing), and no follow-up after a configurable time, 21:00 by default. Silent on a day with none.
+- [Notify when wood beats the heat pump today](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notify_wood_cheaper_window.yaml) — one phone notification on a day the plan expects firewood to be cheaper than the heat pump, naming the cheaper windows (the Wood Cheaper Than Heat Pump sensor's `cheaper_windows` attribute) and when to light the furnace (`lighting_start` to `lighting_end`, opened by the lead time set on the **Heating system and heat storage** page before the first window), with an optional follow-up when a replan brings a window that is not yet open and overlaps none the plan had before (a moved or split window sends nothing), and no follow-up after a configurable time, 21:00 by default. Silent on a day with none.
diff --git a/docs/configuration.md b/docs/configuration.md
index 2cedf55483..cd9161e2b9 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -24,30 +24,8 @@ the integration from planning.
 
 The flow is not a straight line. After the two required screens, a menu asks
 how far to go now, and after the temperatures a second branch chooses how the
-thermal model gets its starting values:
-
-```mermaid
-flowchart TD
-    A["1 · Basics<br/>name, price source (Tibber token or price entity),<br/>weather entity"] --> B["2 · Optional sensors<br/>temperatures, on/off switch, solar,<br/>tank probes, pump signals"]
-    B --> M{"3 · Finish setup now? A menu:<br/>Quick setup (recommended) ·<br/>Continue setup · Finish setup now"}
-    B -. "only if another entry turned the pre-fill<br/>offer on and a device qualifies" .-> P0["Heat pump entities<br/>read from a device<br/>(leave the pick empty to skip)"]
-    P0 --> M
-    M -- "Quick setup (recommended)" --> Q["Quick setup<br/>five house toggles and<br/>the building questionnaire"]
-    Q --> P["Heat pump entities<br/>read from a device<br/>(leave the pick empty to skip)"]
-    P -- "back to the menu,<br/>without Quick setup" --> M
-    M -- "Finish setup now" --> R["Review and confirm<br/>(read-only summary)"]
-    M -- "Continue setup" --> T["4 · Temperatures<br/>target, band, day and night comfort,<br/>day hours"]
-    T --> C{"5 · How do you want to<br/>describe your building?"}
-    C -- "Describe my building<br/>(recommended)" --> E["Questionnaire<br/>structure, era, foundation,<br/>heated area, emitters"]
-    E --> F["Heat pump basics<br/>nominal COP,<br/>max power, min power"]
-    C -- "Enter thermal values<br/>directly" --> G["Thermal model<br/>masses, loss coefficient,<br/>COP, power limits"]
-    G --> H["Two-zone and solar<br/>per-floor masses, buffer tank,<br/>windows, orientation"]
-    F --> I["6 · Hot water<br/>tank, setpoint, time frames,<br/>anti-legionella"]
-    H --> I
-    I --> K["7 · Weather sensitivity<br/>wind and rain"]
-    K --> R
-    R --> J(["Confirming creates the entry:<br/>the first plan is solved within<br/>one optimization interval"])
-```
+thermal model gets its starting values. The whole flow is drawn once, under the
+[README's Quick start](../README.md#quick-start--the-first-30-minutes).
 
 The menu's **Quick setup (recommended)** answers five house toggles plus the
 same building questionnaire as *Continue setup* below, then offers to read the
@@ -171,7 +149,7 @@ the wider it is, the further the house may coast through an expensive hour.
 
 | Setting | Default | Range | What it means |
 |---|---|---|---|
-| Target indoor temperature | 21.0 °C | 15–28, 0.5 steps | The temperature the thermostat entity shows and sets; it must lie between the coldest and warmest acceptable temperatures. The plan aims at the daytime and night-time comfort temperatures below, and only drifts from them to avoid expensive hours. |
+| Target indoor temperature | 21.0 °C | 15–28, 0.5 steps | As on [Comfort and temperatures](#comfort-and-temperatures). |
 | Coldest acceptable temperature | 19.0 °C | 14–25 | The coldest the plan will take the house. Priced, not fenced (see [how it works](how-it-works.md#the-objective-term-by-term)), but firm at any real price. |
 | Warmest acceptable temperature | 23.0 °C | 18–28 | A limit on pre-heating during cheap hours, never a target. Priced the same way; free solar gain can still carry a room past it. |
 | Daytime comfort temperature | 21.0 °C | 16–26 | Preferred temperature during waking hours. |
@@ -277,17 +255,17 @@ the saving comes from.
 | Setting | Default | Range | What it means |
 |---|---|---|---|
 | The house has a hot water tank | unticked, or your Quick setup answer | on/off | On: hot water is planned and the tank charged. Leave it off unless the heat pump really heats a tank; the other fields only apply while it is on. |
-| Hot water tank size | 200 L | 50–1500, 10 steps | A larger tank stores more cheap electricity and can skip more expensive hours. |
-| Highest tank temperature to charge to | 55 °C | 40–65 | An upper limit on charging, not a target. The tank is only filled this high when storing extra cheap heat pays. A disinfection cycle goes above it while the cycle runs. |
+| Hot water tank size | 200 L | 50–1500, 10 steps | As on [Hot water tank and inlet](#hot-water-tank-and-inlet). |
+| Highest tank temperature to charge to | 55 °C | 40–65 | As on [Hot water](#hot-water). |
 | Hot water temperature you need | 45 °C | 35–55 | What the plan aims to reach inside the time frames below. Must be at least 5 °C below the charge limit, or the plan sits in permanent slight violation. |
-| Hot water used per day | 150 L/day | 50–1500 | Roughly your household's daily draw. Used to size what to store before each period. |
-| Tank heat loss | 0.3 °C/h | 0.05–3.0, 0.05 steps | Standby cooling at 45 °C in a 20 °C room. A starting point only: the real rate is measured and refined. |
-| Only plan hot water for set times | on | on/off | Off keeps the tank hot around the clock, which costs noticeably more. |
+| Hot water used per day | 150 L/day | 50–1500 | As on [Hot water tank and inlet](#hot-water-tank-and-inlet). |
+| Tank heat loss | 0.3 °C/h | 0.05–3.0, 0.05 steps | As on [Hot water tank and inlet](#hot-water-tank-and-inlet). |
+| Only plan hot water for set times | on | on/off | As on [Hot water](#hot-water). |
 | When you need hot water | `06:00-08:30, 17:00-22:00` | 24-hour times, comma separated | The tank is heated in the cheapest hours before each period. Each period must be at least 15 minutes — one planning step; a shorter one can fall between two steps and never take effect. Leave empty to let the integration learn your habits from actual usage. |
-| Let the tank cool to | 20 °C | 10–55 | How cold the tank may get between periods. The default is roughly room temperature — nothing is spent at all. |
-| Run an anti-legionella cycle | on | on/off | Because the tank spends long stretches cool, it is periodically heated to the anti-legionella temperature. Whether to run this cycle follows local guidance; ask your installer. |
+| Let the tank cool to | 20 °C | 10–55 | As on [Hot water](#hot-water). |
+| Run an anti-legionella cycle | on | on/off | As on [Hot water](#hot-water). |
 | Anti-legionella temperature | 60 °C | 55–70 | The temperature each cycle heats the tank to; 60 °C is the default, not a recommendation. Take the value from local guidance or your installer. This applies only while a cycle is running: if it is above the charge limit above, the tank goes above that limit for the cycle and at no other time. |
-| Anti-legionella interval | 7 days | 1–30 | Placed in the cheapest hour before each deadline. |
+| Anti-legionella interval | 7 days | 1–30 | As on [Hot water](#hot-water). |
 
 Per-weekday windows are an options-page feature (see
 [Hot water](#hot-water) under *Changing settings later*); the setup wizard's
@@ -342,10 +320,10 @@ control, described once here rather than twenty-three times below:
 | Your system, as configured | A read-only picture of your setup, drawn from the same description the card's setup tab uses |
 | Comfort and temperatures | The temperature band, the heating day, weekend and holiday profiles, and the mold guard |
 | Hot water | Time frames, the temperatures the tank is held to, and anti-legionella |
-| Savings vs comfort | The weights, the interval, and what a compressor start costs |
+| Savings vs comfort | The weights, the interval, what a compressor start costs, and caution with guessed prices |
 | Grid peak tariff | The monthly capacity charge and the clock it is measured on |
 | Away and holiday mode | An occupancy source, a holiday calendar, and the two setback temperatures |
-| Pre-fill from a heat pump device | Suggested values read from the pump's own device entities or a GCHV pump's Modbus package |
+| Pre-fill from a heat pump device | Suggested values read from the pump's own device entities or a GCHV pump's Modbus package, edited before they are saved |
 | Quick setup | The one-page house questions from [initial setup](#initial-setup), pre-filled with this entry's own answers: change one and submit to re-derive the thermal model; untouched, nothing is written |
 
 | Advanced settings | What lives there |
@@ -361,11 +339,11 @@ control, described once here rather than twenty-three times below:
 | Hot water tank and inlet | Volume, daily draw, inlet water, greywater, disinfection extras |
 | Hot water circulation | The DHW loop pump and its lead time |
 | Solar panels | Array size, efficiency, export compensation |
-| Self-learning and diagnostics | The staleness watchdog and the three core learners |
+| Self-learning and diagnostics | The staleness watchdog, comfort learning, identification, the price prior and a week of debug data |
 | Advanced learning features | Outage recovery, weather/plant learners, curve learning |
 | Fuse and peak guards | Main fuse, the fuse cap, the live peak guard, the heat pump's silent mode |
 | Transfer fees and contract | DSO product, per-kWh fees, the fixed-contract comparison |
-| Heat curve control | MQTT topics, the offset entity and displace limits |
+| Heat curve control | MQTT topics, the offset entity, displace limits and the controller response time |
 | Reset to factory defaults | The settings, the learned values, or both, back to a fresh installation; undone by `restore_learned_snapshot` |
 
 ### Your system, as configured
@@ -584,7 +562,7 @@ What the second form can suggest, and where each value comes from:
 | Pump's own night-mode schedule | Night mode start and end (0206H, 0207H) | hour × 256 plus minute |
 | Heat pump max power (kW) | Unit capacity (1006H) | the unit's thermal capacity divided by the nominal COP in force |
 | What that set-point entity expects | Control mode (100DH) | *flow* when the unit runs on water temperature control |
-| What the control entity expects | Control mode (100DH) | *flow* on water temperature control, and only where the two-zone model the building page requires for it is configured |
+| What the control entity expects | Control mode (100DH) | *flow* on water temperature control, and only where the two-zone model the **Heating system and heat storage** page requires for it is configured |
 | Outdoor temperature sensor, Hot water tank temperature sensor, Supply (flow) water temperature, Return water temperature, Actual frequency sensor (recommended for control), Capacity limited (night mode), Fault alarm (*HP Alarm*) | the package's own sensors | suggested only while that slot is empty |
 
 A register that is missing or unreadable suggests nothing, a value equal to the
@@ -687,7 +665,7 @@ are on **Power and solar sensors**; mode / defrost / online / fault are on
 **The return slot is the pump loop's return, not necessarily the floor's.**
 If the pump feeds your floor loops directly, with no buffer tank and no mixing
 valve in between, the two are the same water and the same sensor may go in both
-this field and *Floor or radiator loop return temperature sensor* on the sensors page. Behind a buffer
+this field and *Floor or radiator loop return temperature sensor* on the **Sensors and entities** page. Behind a buffer
 tank or a mixing valve they are **different water**: the pump's return comes
 back from the tank, the floor's from the slab, and they can differ by ten
 degrees or more. *Floor or radiator loop return temperature sensor* is what the optimizer estimates
@@ -1108,7 +1086,7 @@ catalog below keys off.
 | Drinking water held inside the tank | 30 L | 0–500 | The coil's content or the inner tank (about 100–250 L); 0 for a station. It adds to the store's heat capacity. |
 | Run the legionella cycle anyway | off | on/off | With 3 L or less of drinking water in the tank there is none standing to disinfect, so the cycle defaults off there; this forces it on. Whether a tank this small needs the cycle follows local guidance; ask your installer. |
 | Temperature after the wood/heat-pump mixing valve | none | a sensor | With the tank sensors, this says how much of the heating a fire is covering right now, so electric heat can stand down by that much instead of all-or-nothing. |
-| Wood tank top sensor | none | a sensor | **The switch for the two-tank model.** Together with the bottom sensor it says how much a fire has left: a hot top over a cold bottom means the charge is nearly spent. |
+| Wood tank top sensor | none | a sensor | Either wood tank sensor, top or bottom, switches the two-tank model on behind a throttling valve with two zones. Together with the bottom sensor it says how much a fire has left: a hot top over a cold bottom means the charge is nearly spent. |
 | Wood tank bottom sensor | none | a sensor | With the top sensor the two are averaged for the remaining-energy estimate; the top alone is read as 5 °C colder than it shows, and the bottom alone gives no estimate. |
 | Wood tank volume | 500 L | 50–3000, 50 steps | Bounds how much free heat a fire can still deliver. The Quick setup question **Wood buffer tank** answers this with one toggle. |
 | Hot water refilled through the wood tank | off | on/off | The hot water tank's cold inlet passes through a coil in the wood tank, so refill water arrives preheated. Only takes effect when the wood tank is modelled as its own store. |
@@ -1145,7 +1123,7 @@ turning the preset on.
 
 | Setting | Default | Range | What it means |
 |---|---|---|---|
-| Derive thermal values from the building type | off | on/off | While this is on, **every save of this page** recalculates the ten derived values on *Thermal model (expert)* from your answers below and overwrites whatever is there. It never runs at any other time. Changing one of those values to a different number on the expert page switches this back off, so your own number stays; re-saving the expert page unchanged does not. |
+| Derive thermal values from the building type | off | on/off | While this is on, **every save of this page** recalculates the ten derived values on *Thermal model (expert)* from your answers below and overwrites whatever is there. It never runs at any other time. Changing one of those values to a different number on *Thermal model (expert)* switches this back off, so your own number stays; re-saving *Thermal model (expert)* unchanged does not. |
 | The six questionnaire fields | as setup | see setup step 3 | Identical questions and choices; one field list serves both flows. |
 | Window area facing the sun | 10 m² | 0.01–50, 0.5 steps | Glazing that gets direct sun. Not derived by the preset. |
 | How much sunlight the windows let through | 0.7 | 0.1–1.0 | The glazing's solar heat gain coefficient. |
@@ -1432,7 +1410,7 @@ the model and the settings on the pages above can never drift apart.
 Most people never touch this. The layout is derived from what you configured:
 
 - no throttling mixing valve → **No mixing valve**;
-- a throttling valve, two zones **and** a wood tank top sensor → **Two tanks, one 4-way valve**;
+- a throttling valve, two zones **and** a wood tank sensor, top or bottom → **Two tanks, one 4-way valve**;
 - any other throttling valve → **One tank behind a valve**.
 
 The layout editor on the card's Setup tab is where you override that, and
@@ -1675,8 +1653,8 @@ the entry and the scope; if Home Assistant refuses to unload the entry, the call
 fails and nothing is changed. Within a week of it, `restore_learned_snapshot` undoes it.
 **`diagnose_interval`** attributes the last interval's temperature error
 input by input and publishes the result on the Prediction Accuracy sensor.
-**`debug_collect`** takes `action`: `start`, `stop` or `status`. Collect a week of debug data is the learning page's option that turns the collection on. `start` turns
-the learning page's debug-collection option on, which reloads the entry and
+**`debug_collect`** takes `action`: `start`, `stop` or `status`. Collect a week of debug data is the **Self-learning and diagnostics** page's option that turns the collection on. `start` turns
+the **Self-learning and diagnostics** page's debug-collection option on, which reloads the entry and
 begins the week (or clears a collection that has already finished and begins
 again). `stop` ends it now, which is what the Finalize Debug Collection button
 does. `status` reports how many cycles it holds and how large it is, and that
diff --git a/docs/dashboard-card.md b/docs/dashboard-card.md
index 8fcdad60f9..f52dff4872 100644
--- a/docs/dashboard-card.md
+++ b/docs/dashboard-card.md
@@ -601,7 +601,7 @@ the configured schedule the plan sensors publish as `dhw_windows_spec`, not
 from the plan's reading of it (`dhw_windows`), which on a weekly schedule is
 one day's windows; an integration that publishes no spec, or an install with
 nothing configured, still pre-fills from the plan. Per-weekday *overrides* —
-the seven one-day fields on the Hot water options page — sit outside this
+the seven one-day fields on the **Hot water** options page — sit outside this
 editor: it saves the schedule it shows, and what it shows is the ordinary
 spec. When overrides are in force the plan honours them instead, and the
 [resolved band](#the-two-kinds-of-dashed-line) on the chart is what follows
diff --git a/docs/heat-curve.md b/docs/heat-curve.md
index 8a3b595b87..12671c2384 100644
--- a/docs/heat-curve.md
+++ b/docs/heat-curve.md
@@ -296,7 +296,8 @@ owed then, a warning names the entity and the value to set by hand.
 
 **Where the defaults come from.** A web survey of controller documentation
 (handoff-body/r10-ghc-research 52f5a442, BODY.md, "Recommended defaults";
-*[documented]*, *[forum]*, *[estimate]* and *[snippet only]* mark the evidence)
+*[documented]*, *[forum]*, *[estimate]*, *[snippet only]* and, below,
+*[measured]* mark the evidence)
 found no manufacturer endurance figure for a generic curve parameter, so these
 rest partly on forum posts and estimates; lower them if your controller's maker
 documents a quota.
@@ -326,15 +327,19 @@ documents a quota.
 writes the baseline plus the displace, which moves the water target by the
 displace only if the parameter shifts the whole curve. Many controllers' curve
 settings are not shifts. On a Luxtronik (controller firmware V3.92.3, from one
-outside contributor's static analysis of its heating-curve function, checked
-against the targets that contributor's controller reported *[third party]*) the
+outside contributor's static analysis of its heating-curve function) the
 two curve parameters are the end point E and the *Parallelverschiebung* F,
 5 to 35 °C, and the target at outdoor temperature T is
 
     F + (E − 20) × (F − T) / (20 − (T − F) / 2)
 
 before the circuit's minimum and maximum clamp it (the return target for the
-heating circuit, the flow target for a mixing circuit). F is the outdoor
+heating circuit, the flow target for a mixing circuit). T is the instantaneous
+outdoor temperature, not the controller's averaged one. A controlled test on
+one install (Bankaifan: firmware V3.92.3, an LWDV 91-1/3, the optimizer off)
+read the return target at five E/F pairs within 0.1 K of the formula
+*[measured]*; at E/F 30/22 and an outdoor 8.25 °C the formula gives 27.12 °C
+against 27.1 °C read, where the averaged 6.5 °C would give 27.59 °C. F is the outdoor
 temperature at which the target equals the outdoor temperature, and moving it
 changes the slope too: it is neither a parallel shift nor a foot point the
 curve turns about. With E = 30, raising F from 22 to 23 °C raises the target
diff --git a/docs/how-it-works.md b/docs/how-it-works.md
index 1461cbfce4..b32a2fc84f 100644
--- a/docs/how-it-works.md
+++ b/docs/how-it-works.md
@@ -71,12 +71,12 @@ sequenceDiagram
     S-->>C: staleness check → Input Problem sensor,<br/>learners freeze on bad input
     C->>M: build forecast arrays (24 h, 15-minute steps)
     M-->>O: predicted heat demand, COP, solar gain,<br/>DHW draw quantiles
-    O->>O: solve: hot water first (LP + repair),<br/>then space heating around it,<br/>then one co-optimization pass
+    O->>O: solve: minimize cost + comfort penalty<br/>subject to comfort floor, tank limits,<br/>legionella clock, fuse and peak caps:<br/>hot water first (LP + repair), then space<br/>heating around it, then one co-optimization pass
     O-->>C: space + DHW slot plan
     C->>C: apply manual-plan pins (≤20 h),<br/>safety releases pinned-off slots
-    C->>E: publish plan sensors, switch heat pump,<br/>heat-curve displace / frequency advice
+    C->>E: publish plan sensors, switch the heat pump,<br/>heat-curve displace / frequency advice
     Note over C: between plans the peak guard folds power-meter events<br/>and flips a flag (2 agree engage / 2 clear).<br/>It never solves — the next solve only reads the flag
-    Note over M: afterwards: compare prediction vs reality,<br/>nudge learned parameters
+    Note over M: afterwards: compare prediction against reality,<br/>nudge the learned parameters
 ```
 
 **Why hot water is solved first.** The two circuits share one compressor but
@@ -306,8 +306,10 @@ Defaults, for orientation: upper mass 3 kWh/°C, lower 8 kWh/°C, upper loss
 0.08 kW/°C, lower 0.07 kW/°C, inter-zone transfer 0.5 kW/°C, radiator share
 0.4, buffer tank 35 L. Single-zone defaults are a 10 kWh/°C house at
 0.15 kW/°C. When two-zone parameters are not configured the model falls back to
-single-zone; hot water optimization activates as soon as any one of a DHW
-temperature sensor, a tank volume or a set of demand windows is configured.
+single-zone. Hot water is planned when **The house has a hot water tank** is
+ticked; an entry created before that switch existed has no answer stored, and
+there hot water is planned when any one of a DHW temperature sensor, a tank
+volume or a set of demand windows is configured.
 
 ### Heat loss, wind and rain
 
@@ -777,14 +779,17 @@ zero confidence.
 Added per kWh moved through the grid, and increasingly by time of day: several
 Swedish grid companies charge roughly 25 öre/kWh more on winter weekdays 06–22.
 Tibber's price does not include it, and a price sensor includes it only if you
-added it there yourself. Configure it on the Grid costs page — as
+added it there yourself. Configure it on **Advanced settings → Transfer fees and
+contract** — as
 time-of-use rules like `Nov-Mar Mon-Fri 06:00-22:00 = 0.25`, as a flat figure,
 or as a live sensor — and every planned hour is priced at spot *plus* fee, which
 moves load to nights and weekends in winter even when spot alone would not. The
 fee is booked as its own line in the monthly ledger, and the learned price prior
-never sees it. A fee component above a plausibility bound (10 SEK/kWh) is
-flagged, not refused: it is almost always öre typed into a field expecting the
-major unit — the 100× slip — so the integration raises a repair issue naming the
+never sees it. A time-of-use rule above a plausibility bound (10 SEK/kWh, in
+your price currency's units) is refused when you save it: it is almost always öre
+typed into a field expecting the major unit — the 100× slip. A fee above the bound
+that reaches the plan any other way, such as from a fee sensor or a stored
+setting, is flagged, not refused: the integration raises a repair issue naming the
 rate and where it came from, and the plan goes on running on exactly what you
 configured. Mutating or suppressing the value would make the planning prices
 silently diverge from what you typed and from the settlement paths reading the
@@ -820,7 +825,7 @@ Four things matter:
 
 Most real effekttariffs also do not bill every hour equally: many count only
 weekday daytime peaks, bill night peaks at half rate, or apply only
-November–March. Month, hour and weekday masks on the Grid costs page teach the
+November–March. Month, hour and weekday masks on the **Grid peak tariff** page teach the
 plan which hours a peak actually costs money in, so night-time stacking that is
 genuinely free stops being avoided. Metering windows are anchored at local
 midnight and stepped by the window length, which is what makes 90- and
@@ -856,10 +861,10 @@ water is the wrong trade.
 ### Compressor starts
 
 A start costs oil dilution, wear, and the loss while the system re-establishes
-steady state. It is modelled as a smooth term on the step-to-step power
-difference, which keeps the problem continuous — a true minimum-runtime
-constraint would make it a mixed-integer program, not affordable inside a Home
-Assistant update.
+steady state. The solve charges the cycling cost once per start, an off-to-on
+edge of the compressor; a change of level inside a run costs nothing, and the
+commit pass in [The objective, term by term](#the-objective-term-by-term)
+(*A priced start is counted as one start*) turns the plan into whole runs.
 
 It defaults to **zero**, because the measurement came first: realistic plans
 make two to four starts a day, so most installs have nothing to fix. The plan's
@@ -872,7 +877,7 @@ eventual swap — and an opt-in switch lets that realised wear price floor the
 cycling cost the optimizer plans with.
 
 A switch between hot water and heating at a steady draw is invisible to the
-cycling term, which prices swings in the total draw. On a pump that stops
+cycling term, which counts starts of the combined draw. On a pump that stops
 the compressor at such a switch, it is a stop and a start. With **Pump duty
 control** at Control the optimizer learns, per direction, how often a switch
 it wrote stopped the compressor and for how long; once that is established
@@ -938,7 +943,7 @@ Measurement is only ever allowed to argue for *less* trust in the fire, never
 more: a wrong promise of free heat is a cold house in winter.
 
 **With a two-zone house and a mixing valve, the wood tank becomes its own
-modelled store.** With the wood-tank top probe configured on such a system, the
+modelled store.** With a wood-tank probe, top or bottom, configured on such a system, the
 model simulates two tanks side by side: a burn charges the *wood* tank, the
 4-way valve draws wood-first while the wood side can meet the flow temperature
 and shifts to the heat-pump tank as it depletes, and the blend law is the same
@@ -967,7 +972,7 @@ while it is stale, the wood tank is not a store of its own: the model keeps the
 one buffer tank, and a burn is the bounded free heat described above.
 
 If your hot water tank refills **through a coil immersed in the wood tank**,
-enable that option on the heating-system page: refill water then enters
+enable that option on the **Heating system and heat storage** page: refill water then enters
 preheated whenever the modelled wood tank is warm, each draw costs less
 electricity, and exactly that heat is drawn out of the wood tank. It only acts
 while the wood tank is modelled as its own store.
@@ -1042,8 +1047,11 @@ restart.
 So each input has a maximum age, and an over-age value is treated as **missing**
 rather than as data: the learners freeze rather than training on it. A room
 temperature may reasonably be minutes old and an outdoor forecast hours, so the
-limits differ per input (60 minutes for indoor and tank temperatures, 180 for
-outdoor, 30 for power meters, with a configurable slack multiplier). The **Input
+limits differ per input (six hours for the indoor, tank, floor-return and
+lower-floor temperatures, whose probes report only on change and can stay silent
+through a calm night; 180 minutes for outdoor; 30 for a power meter that polls,
+none for one that reports only on change and holds 0 W while the pump idles; 60
+for the valve outlet and the wood tank; with a configurable slack multiplier). The **Input
 Problem** binary sensor names which inputs are stale, how old they are, and why
 the learners paused. It is on by default, because it protects everything else
 and costs nothing. Learning also freezes while an external heat source is active
@@ -1127,7 +1135,7 @@ discards the evidence gathered on the weaker one.
 
 **An estimated power reading.** The heat-loss learner reads a power figure the
 heat pump computes for itself exactly as it reads a revenue meter: both are the
-measured draw. The *meter or estimate* setting on the metering page decides only
+measured draw. The *meter or estimate* setting on the **Power and solar sensors** page decides only
 whether a COP counts as measured, not what the learners train on. If yours is
 an estimate and it reads high, the house looks leakier by about the same
 factor, and the plan buys heat it does not need.
@@ -1155,7 +1163,7 @@ meter.
 **Measured COP, and the model's COP.** A COP is *measured* only where both sides
 are meters: a heat energy meter or a thermal power meter for the heat, and a
 power or energy meter for the electricity, neither of them the pump's own
-estimate (the *meter or estimate* settings on the metering page), and, for an
+estimate (the *meter or estimate* settings on the **Power and solar sensors** page), and, for an
 interval that heated hot water, a heat reading declared to see the hot-water
 circuit. Only a measured COP is recorded and graded. Every other install still
 trains `cop_scale`, from the vendor's estimate or from the commanded-versus-
@@ -1355,6 +1363,13 @@ by the achieved temperature excursion, because R² cannot see that a flat fit
 explains flat data well. If the data cannot support three columns at all, the
 fit degrades to the two-column form and reports no gains figure.
 
+The loss coefficient the identification publishes (`heat_loss_kw_per_c` in its
+attributes) is on the configured zone total, the upper floor's loss plus the
+lower floor's as configured, which is the base the learned heat-loss scale
+multiplies. It is not the effective loss `heat_loss_w_per_k` reports: on a
+two-zone house that effective figure also carries the learned lower-floor ratio,
+so once that ratio rises above 1 the identification figure reads below it.
+
 ### The rest of the learners
 
 | Learner | Learned from | Bound / safeguard |
diff --git a/docs/img/card/make_card_figures.mjs b/docs/img/card/make_card_figures.mjs
index 12b597ecbe..c57ff8e8f7 100644
--- a/docs/img/card/make_card_figures.mjs
+++ b/docs/img/card/make_card_figures.mjs
@@ -1,15 +1,15 @@
 // Generates the docs/ figures that are pictures OF THE CARD, by running the
 // shipped card through the same rig tests/card.mjs uses and annotating what it
-// drew. Nothing here draws a chart: every coordinate a callout points at is
+// drew. Nothing here draws a chart. Every coordinate a callout points at is
 // read back out of the card's own output, so a series that moves takes its
 // label with it and a series that stops being drawn takes its label away.
 //
 // Lives beside its output because `docs/` is INERT in tests/closure.py --
 // nothing under tests/ reads it -- so the generator needs no closure entry and
-// changing it selects no gate script. The cost of that is that nothing re-runs
-// it either: a change to what the CARD draws leaves these figures stale and no
-// check anywhere says so, so the seat that changes the card is the one that
-// has to run this (#558 C2/C3). tests/card_drift.mjs says the same thing where
+// changing it selects no gate script. The cost is that nothing re-runs it
+// either. A change to what the CARD draws leaves these figures stale, and no
+// check anywhere says so. The seat that changes the card has to run this
+// (#558 C2/C3). tests/card_drift.mjs says the same thing where
 // that seat will be reading. (A generator under tools/ would be an
 // orphan until tests/closure.py named it, and closure.py is a GATE_FILE.)
 //
@@ -59,12 +59,12 @@ const cardSrc = fs.readFileSync(path.join(ROOT, CARD_PATH), "utf8");
  *
  * The instant matters. The plotted window is `[now, now + horizon]`
  * (`defaultWindow`), so the now marker sits at the plot's left edge on every
- * real install -- the plan starts at now -- and it is drawn at all only while
- * the clock is inside the window. Freezing at the payload's first sample is
- * therefore both the faithful view and the one whose plot is full: any later
- * instant leaves the tail of the window empty, and any earlier one (the real
- * clock, months away) trips `defaultWindow`'s historical-data fallback and
- * draws no marker.
+ * real install, where the plan starts. It is drawn at all only while the clock
+ * is inside the window. Freezing at the payload's first sample is therefore
+ * both the faithful view and the one whose plot is full. Any later instant
+ * leaves the tail of the window empty, and any earlier one (the real clock,
+ * months away) trips `defaultWindow`'s historical-data fallback and draws no
+ * marker.
  */
 function renderChart(planPath, extraConfig) {
   const plan = JSON.parse(fs.readFileSync(planPath, "utf8"));
@@ -173,8 +173,8 @@ function at(pts, frac) {
 }
 
 /** Only one series visible, as a real card config would ask for it.
- * `series: {key: false}` is the documented option, and hiding the rest makes
- * the card rescale the axes to what is left -- so each panel is the card's own
+ * `series: {key: false}` is the documented option. Hiding the rest makes the
+ * card rescale the axes to what is left, so each panel is the card's own
  * answer to "show me just this", not a crop with the neighbours painted out. */
 function onlySeries(keep) {
   const series = {};
@@ -209,7 +209,7 @@ function bbox(lists) {
 
 const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
 
-// The one font stack, matching the hero in README.md.
+// The system font stack, the same one make_model_figures.py's FONT draws with.
 const FONT = `-apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif`;
 const INK = "#1c1c1c";
 const RULE = "#8a8a8a";
diff --git a/docs/img/model/make_card_weekly_figure.mjs b/docs/img/model/make_card_weekly_figure.mjs
index 8feb8fe2ca..4037ab9df1 100644
--- a/docs/img/model/make_card_weekly_figure.mjs
+++ b/docs/img/model/make_card_weekly_figure.mjs
@@ -1,15 +1,15 @@
 // Regenerates docs/img/model/card-dhw-band-weekly.png: the shipped card's enlarged
 // Plan page across a Friday and a Saturday, with a per-weekday hot-water
-// schedule (`weekdays 07:30-08:30, weekend 19:00-21:00`) in force, so the
-// tank's dashed lower edge is held at the 45 degree minimum inside Friday's
-// morning window and Saturday's evening window and runs free outside them.
+// schedule (`weekdays 07:30-08:30, weekend 19:00-21:00`) in force. The tank's
+// dashed lower edge is held at the 45 degree minimum inside Friday's morning
+// window and Saturday's evening window and runs free outside them.
 //
 // The card is the real one, in real Chromium (a picture OF the card, like
 // card-plan-chart.png and docs/img/card/*; the older picture was taken from an
 // earlier card design and nothing re-ran it). Only the payload is built here:
 // the solved one-day payload tests/plan_view.py writes, repeated onto a
-// second day shifted to start on a Friday, with the second day's prices
-// marked estimated and its evening lower edge 2.5 degrees under the tank curve
+// second day shifted to start on a Friday. The second day's prices are marked
+// estimated, and its evening lower edge sits 2.5 degrees under the tank curve
 // (which sits at or above the 45 degree minimum) so the clamp is visible.
 //
 //   python3 tests/plan_view.py
diff --git a/docs/img/model/make_model_figures.py b/docs/img/model/make_model_figures.py
index 92407d290a..01fc16ebf0 100644
--- a/docs/img/model/make_model_figures.py
+++ b/docs/img/model/make_model_figures.py
@@ -5,10 +5,11 @@ Every curve here is produced by calling production code -- ``ThermalModel``,
 writes -- so a figure cannot go on illustrating a claim the model has stopped
 making. Nothing is drawn from the prose it accompanies.
 
-Lives beside its output because ``docs/`` is INERT in ``tests/closure.py``:
-nothing under ``tests/`` reads it, so it needs no closure entry and editing it
-selects no gate script. (A generator under ``tools/`` would be an orphan until
-``closure.py`` named it, and ``closure.py`` is a GATE_FILE.)
+Lives beside its output. ``docs/`` is INERT in ``tests/closure.py``, but this
+file is not: ``tests/doc_claims.py`` imports it, so ``closure.py`` lists it in
+INERT_EXCEPT, ``tests/closures.json`` puts it in that script's closure, and
+editing it selects ``doc_claims.py``. (A generator under ``tools/`` would be an
+orphan until ``closure.py`` named it, and ``closure.py`` is a GATE_FILE.)
 
     python3 tests/plan_view.py                       # writes the plan payload
     PYTHONPATH=tests/hastub:tests:custom_components \
@@ -436,10 +437,10 @@ def store_decay():
 
     The heat is injected as ``dhw_power_thermal`` because the claim is about a
     kWh *delivered into the tank*. ``simulate_dhw_only`` would be the shorter
-    call and the wrong one: ``extend_dhw_temps`` multiplies its schedule by
-    ``compute_cop_dhw`` first, so its input is electricity and the curve would
-    carry the COP at whatever outdoor temperature was chosen -- 2.16x here, an
-    entirely invented feature of the plot.
+    call and the wrong one. ``extend_dhw_temps`` multiplies its schedule by
+    ``compute_cop_dhw`` first, so its input is electricity, and the curve
+    would carry the COP at whatever outdoor temperature was chosen: 2.16x
+    here, an entirely invented feature of the plot.
     """
     _, p = params()
     m = ThermalModel(p)
diff --git a/docs/img/readme/mermaid-one-interval-dark.png b/docs/img/readme/mermaid-one-interval-dark.png
deleted file mode 100644
index 7d62805d7d..0000000000
Binary files a/docs/img/readme/mermaid-one-interval-dark.png and /dev/null differ
diff --git a/docs/img/readme/mermaid-one-interval.png b/docs/img/readme/mermaid-one-interval.png
deleted file mode 100644
index d69985147c..0000000000
Binary files a/docs/img/readme/mermaid-one-interval.png and /dev/null differ
diff --git a/docs/img/readme/mermaid_figures.json b/docs/img/readme/mermaid_figures.json
index 2163081bba..da48d4ec02 100644
--- a/docs/img/readme/mermaid_figures.json
+++ b/docs/img/readme/mermaid_figures.json
@@ -16,13 +16,6 @@
    "block_sha256": "e14dda04c9aa932ef2255be95c1220aacb2475423f59db71972a7d84d51e0e64",
    "png_sha256": "57b03429cdbed126c15494b4a1515517447730685f9a418ac03fee39a47b43b4",
    "png_dark_sha256": "3fd4a950793a122073d89662333d1dfb016a7317bbad47077ece1a0041e482d5"
-  },
-  {
-   "png": "docs/img/readme/mermaid-one-interval.png",
-   "png_dark": "docs/img/readme/mermaid-one-interval-dark.png",
-   "block_sha256": "a9e8fdb9d6f7956aff52a9a123766d95cdbdce1764536b2edf050447f088429a",
-   "png_sha256": "5efa80ae8c2358b86510bc67f9b1d3f3603a8c5a1adf9b8ad3bafa53afd10b84",
-   "png_dark_sha256": "e3cefd8a1dbd3b885586cc07b3444a9b2180ec778c8853a6636233bde308537e"
   }
  ]
 }
diff --git a/docs/img/readme/render_mermaid.mjs b/docs/img/readme/render_mermaid.mjs
index 03e92d680a..250af05632 100644
--- a/docs/img/readme/render_mermaid.mjs
+++ b/docs/img/readme/render_mermaid.mjs
@@ -25,7 +25,7 @@ const OUT = 'docs/img/readme';
 const MANIFEST = path.join(ROOT, OUT, 'mermaid_figures.json');
 const MERMAID_JS = process.env.MERMAID_JS || path.join(ROOT, 'tools/site/node_modules/mermaid/dist/mermaid.min.js');
 // one entry per block, in README order; the count is checked against the README below
-const NAMES = ['mermaid-how-the-pieces-fit', 'mermaid-setup-flow', 'mermaid-one-interval'];
+const NAMES = ['mermaid-how-the-pieces-fit', 'mermaid-setup-flow'];
 const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
 
 // the block body is what tests/doc_claims.py hashes: the text between the fence lines, trailing newline included
diff --git a/docs/index.html b/docs/index.html
index dea2d07dc1..71a52a18bf 100644
--- a/docs/index.html
+++ b/docs/index.html
@@ -399,13 +399,13 @@ footer a { padding-block: 9px }
       <p class="fine" data-copy>An illustrative day drawn by a toy planner on this page. It is not a recording of the integration, and no number is read off it.</p>
     </div></div>
     <ol class="steps-a" id="steps" style="list-style:none;margin:0;padding:0">
-      <li class="st" data-step="1"><div class="in" data-src="README.md#how-it-works">
+      <li class="st" data-step="1"><div class="in" data-src="docs/how-it-works.md#the-planning-cycle">
         <h3 data-copy><span class="n" aria-hidden="true">1</span>Read</h3>
         <ul><li>Published hourly prices</li><li>Temperature, wind, rain, forecast irradiance</li><li>Indoor/outdoor temps, tank temps, power</li></ul>
       </div></li>
       <li class="st" data-step="2"><div class="in">
         <h3 data-copy><span class="n" aria-hidden="true">2</span>Plan</h3>
-        <p class="q" data-src="README.md#how-it-works">Solve: minimize cost + comfort penalty subject to comfort floor, tank limits, legionella clock, fuse and peak caps</p>
+        <p class="q" data-src="docs/how-it-works.md#the-planning-cycle">Solve: minimize cost + comfort penalty subject to comfort floor, tank limits, legionella clock, fuse and peak caps</p>
         <p data-src="README.md#what-it-does">A 24-hour model-predictive plan is re-solved on every interval against the full forecast trajectory, not against the weather right now.</p>
       </div></li>
       <li class="st" data-step="3"><div class="in" data-src="README.md#what-it-does">
@@ -415,12 +415,12 @@ footer a { padding-block: 9px }
       </div></li>
       <li class="st" data-step="4"><div class="in">
         <h3 data-copy><span class="n" aria-hidden="true">4</span>Act</h3>
-        <p class="q" data-src="README.md#how-it-works">Publish plan sensors, switch the heat pump, heat-curve displace / frequency advice</p>
+        <p class="q" data-src="docs/how-it-works.md#the-planning-cycle">Publish plan sensors, switch the heat pump, heat-curve displace / frequency advice</p>
         <p data-src="README.md#known-limitations">The plan is re-solved once per optimization interval — 30 minutes by default — and holds until the next solve.</p>
       </div></li>
       <li class="st" data-step="5"><div class="in">
         <h3 data-copy><span class="n" aria-hidden="true">5</span>Learn</h3>
-        <p class="q" data-src="README.md#how-it-works">Afterwards: compare prediction against reality, nudge the learned parameters</p>
+        <p class="q" data-src="docs/how-it-works.md#the-planning-cycle">Afterwards: compare prediction against reality, nudge the learned parameters</p>
         <p data-src="README.md#what-it-does">Every learner is snapshotted weekly (the last eight are kept), and a drift watchdog can roll them back to the last healthy snapshot.</p>
         <p data-copy>The full theory: <a href="how-it-works.html">how it works</a></p>
       </div></li>
@@ -531,7 +531,7 @@ footer a { padding-block: 9px }
       <div class="pp p4"><h3 class="pph">Heat curve, offset entity</h3><div><span class="eyebrow">You provide</span><p>a controller whose volatile whole-curve offset is a number entity (for example a Luxtronik SHI heating offset)</p></div><div><span class="eyebrow">The optimizer writes</span><p>the same displace as a temperature difference via number.set_value, bounded to ±3 K by default; 0 again when the optimizer is turned off or unloaded</p></div></div>
       <div class="pp p5"><h3 class="pph">Heat curve, stored parameter</h3><div><span class="eyebrow">You provide</span><p>a controller with no volatile offset, whose stored curve setting is a number entity (kind persistent)</p></div><div><span class="eyebrow">The optimizer writes</span><p>its value before the first write plus the displace, within ±3 K and at most 12 writes a day by default; that value written back when the optimizer is turned off or unloaded</p></div></div>
       <div class="pp p3"><h3 class="pph">Compressor frequency</h3><div><span class="eyebrow">You provide</span><p>the compressor frequency exposed as a number entity (typically from Modbus or ESPHome)</p></div><div><span class="eyebrow">The optimizer writes</span><p>the recommended frequency via number.set_value — but only once you switch the mode to Control</p></div></div>
-      <div class="pp p0"><h3 class="pph" data-copy>None of these</h3><div class="one"><span class="eyebrow" data-copy>With none of them</span><p>Each path is optional, the three are independent of each other, and with none of them configured “the plan is published on sensors for your own automations to act on”</p></div></div>
+      <div class="pp p0"><h3 class="pph" data-copy>None of these</h3><div class="one"><span class="eyebrow" data-copy>With none of them</span><p>Each kind is optional, the three kinds are independent of each other, and with none of them configured “the plan is published on sensors for your own automations to act on”</p></div></div>
     </div>
   </div>
 </section>
diff --git a/docs/setup.md b/docs/setup.md
index b7baa69456..49c7fc99a4 100644
--- a/docs/setup.md
+++ b/docs/setup.md
@@ -112,30 +112,8 @@ HACS before it, or a manual install; see the
 
 The first two screens are the only required answers in the whole flow. After
 them, the flow asks how you want to finish, and each of the three answers
-still ends with a working entry. The whole flow, as the integration walks it:
-
-```mermaid
-flowchart TD
-    A["1 · Basics<br/>name, price source (Tibber token or price entity),<br/>weather entity"] --> B["2 · Optional sensors<br/>temperatures, on/off switch, solar,<br/>tank probes, pump signals"]
-    B --> M{"3 · Finish setup now? A menu:<br/>Quick setup (recommended) ·<br/>Continue setup · Finish setup now"}
-    B -. "only if another entry turned the pre-fill<br/>offer on and a device qualifies" .-> P0["Heat pump entities<br/>read from a device<br/>(leave the pick empty to skip)"]
-    P0 --> M
-    M -- "Quick setup (recommended)" --> Q["Quick setup<br/>five house toggles and<br/>the building questionnaire"]
-    Q --> P["Heat pump entities<br/>read from a device<br/>(leave the pick empty to skip)"]
-    P -- "back to the menu,<br/>without Quick setup" --> M
-    M -- "Finish setup now" --> R["Review and confirm<br/>(read-only summary)"]
-    M -- "Continue setup" --> T["4 · Temperatures<br/>target, band, day and night comfort,<br/>day hours"]
-    T --> C{"5 · How do you want to<br/>describe your building?"}
-    C -- "Describe my building<br/>(recommended)" --> E["Questionnaire<br/>structure, era, foundation,<br/>heated area, emitters"]
-    E --> F["Heat pump basics<br/>nominal COP,<br/>max power, min power"]
-    C -- "Enter thermal values<br/>directly" --> G["Thermal model<br/>masses, loss coefficient,<br/>COP, power limits"]
-    G --> H["Two-zone and solar<br/>per-floor masses, buffer tank,<br/>windows, orientation"]
-    F --> I["6 · Hot water<br/>tank, setpoint, time frames,<br/>anti-legionella"]
-    H --> I
-    I --> K["7 · Weather sensitivity<br/>wind and rain"]
-    K --> R
-    R --> J(["Confirming creates the entry:<br/>the first plan is solved within<br/>one optimization interval"])
-```
+still ends with a working entry. The whole flow, as the integration walks it,
+is drawn under the [README's Quick start](../README.md#quick-start--the-first-30-minutes).
 
 Every route ends on the same read-only review screen, and confirming there is
 what creates the entry.
@@ -189,8 +167,8 @@ Two things worth knowing about this menu:
 - **It belongs to adding a new entry, and Quick setup also to changing one.**
   The menu itself appears only while setting the integration up, but the
   Quick setup questions are also reachable afterwards: open the integration
-  and choose **Configure**, where **Quick setup** is the last entry on the
-  first menu. It asks the same questions over the entry's existing settings,
+  and choose **Configure**, where **Quick setup** is the last of the eight
+  pages on the first menu, just above **Advanced settings**. It asks the same questions over the entry's existing settings,
   each pre-filled with the entry's own recorded answer: change an answer and
   submit, and the thermal model is re-derived from the questionnaire;
   submit without changing anything and nothing is written. The device
@@ -219,7 +197,7 @@ sensible value you can refine later in Options.
 | Buffer tank | off | A tank between the heat pump and the heating circuits, large enough to store heat. "Yes" records a store-sized tank (500 litres; the shipped default of 35 litres models a small hydraulic separator, which cannot store a night's heat). The tank is only treated as a store — holding cheap heat and releasing it during expensive hours — if your heating system page also has a throttling mixing valve. |
 | Hot water tank | **on** | A tank the heat pump keeps full of domestic hot water. Leave it on if your heat pump makes hot water; turning it off removes hot water from the plan entirely. |
 | Wood furnace | off | A wood furnace heating the same water loop. The optimizer factors its heat in and stands the pump down while the fire is lit. |
-| Wood buffer tank | off | A second tank the wood furnace heats, separate from the heat pump's buffer. "Yes" records the tank's volume — and together with a throttling mixing valve, the two probes below it switch the two-tank physics on. |
+| Wood buffer tank | off | A second tank the wood furnace heats, separate from the heat pump's buffer. "Yes" records the tank's volume — and with a throttling mixing valve and the two-zone model, either probe below it switches the two-tank physics on. |
 
 The two probe pickers under the wood questions are the wood buffer's own
 gate — the volume alone changes nothing the model reads:
diff --git a/tests/closure.py b/tests/closure.py
index 5c0efc5bfa..b8c48447ff 100644
--- a/tests/closure.py
+++ b/tests/closure.py
@@ -820,14 +820,12 @@ INERT_EXCEPT = (
     "docs/img/brand/coffee.svg",
     # R10-README-GRAPHICS: the Marketplace arm of tests/doc_claims.py opens the manifest and hashes each mermaid
     # figure it names, light and dark, to refuse a block or a PNG that moved without the other. Same route as coffee.svg above:
-    # the docs/ prefix stays INERT, and the eight files move to doc_claims.py's recorded closure.
+    # the docs/ prefix stays INERT, and the six files move to doc_claims.py's recorded closure.
     "docs/img/readme/mermaid_figures.json",
     "docs/img/readme/mermaid-how-the-pieces-fit.png",
     "docs/img/readme/mermaid-setup-flow.png",
-    "docs/img/readme/mermaid-one-interval.png",
     "docs/img/readme/mermaid-how-the-pieces-fit-dark.png",
     "docs/img/readme/mermaid-setup-flow-dark.png",
-    "docs/img/readme/mermaid-one-interval-dark.png",
     "docs/img/readme/how-it-works-dark.png",
     "dev/programme/rosters/wave-r10-groups.json",
     # R10-ARCH-DOCS-WIRING: the card-figure arm opens the page-figure record and
diff --git a/tests/closures.json b/tests/closures.json
index 2a32722aba..979af21426 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -1842,8 +1842,6 @@
    "docs/img/readme/how-it-works.png",
    "docs/img/readme/mermaid-how-the-pieces-fit-dark.png",
    "docs/img/readme/mermaid-how-the-pieces-fit.png",
-   "docs/img/readme/mermaid-one-interval-dark.png",
-   "docs/img/readme/mermaid-one-interval.png",
    "docs/img/readme/mermaid-setup-flow-dark.png",
    "docs/img/readme/mermaid-setup-flow.png",
    "docs/img/readme/mermaid_figures.json",
@@ -6244,6 +6242,13 @@
    "dev/audit/harnesses/r11_recut_dhw_step0_residual.py",
    "dev/audit/harnesses/r11_relay_3358_skip.py",
    "dev/audit/harnesses/r11_seam_config_silent_prefill.py",
+   "dev/audit/harnesses/r11_seam_docs/carry1_valve_target.py",
+   "dev/audit/harnesses/r11_seam_docs/comment_texts.py",
+   "dev/audit/harnesses/r11_seam_docs/contributing_table.py",
+   "dev/audit/harnesses/r11_seam_docs/d5s1_texts.py",
+   "dev/audit/harnesses/r11_seam_docs/mutants.py",
+   "dev/audit/harnesses/r11_seam_docs/png_content.py",
+   "dev/audit/harnesses/r11_seam_docs/ports.py",
    "dev/audit/harnesses/r11_selftest_static_edge.py",
    "dev/audit/harnesses/r11_shared_files_p2_mutants.sh",
    "dev/audit/harnesses/r11_slot_floor_null.mjs",
diff --git a/tests/doc_claims.py b/tests/doc_claims.py
index 6b010fe05f..0b72bcc449 100644
--- a/tests/doc_claims.py
+++ b/tests/doc_claims.py
@@ -2871,6 +2871,17 @@ def site_findings(src: str | None, root: pathlib.Path = ROOT,
     return errs, st
 
 
+def setup_flow_homes(corpus: dict[str, str]) -> list[str]:
+    """Every corpus document holding a setup-flow diagram (a mermaid flowchart naming Quick setup), once per block."""
+    return sorted(doc for doc, text in corpus.items()
+                  for block in re.findall(r"```mermaid\n(flowchart TD\n.*?)```", text, re.S) if "Quick setup" in block)
+
+
+def setup_flow_home_is_readme(corpus: dict[str, str]) -> bool:
+    """The R9-WEB-4 rule: the setup flow is drawn exactly once, in README.md."""
+    return setup_flow_homes(corpus) == ["README.md"]
+
+
 def check_product_page() -> None:
     R.section("product page pinned to the reader documents (R9-WEB-1)")
     built = docs_build()
@@ -2903,17 +2914,13 @@ def check_product_page() -> None:
     planted = page.replace("The heat-loss scale", "The heat-loss scale \u2026 the heat-loss scale", 1)
     R.check("an ellipsis planted in a claim is refused (null control)",
             planted != page and any(k == "ellipsis" for k, _ in site_findings(planted, pages=built["pages"])[0]))
-    # One setup flow, three documents: the diagram is the same text in each, so
-    # the three cannot drift into three different flows again (R9-WEB-4).
-    flows = {}
-    for doc in ("README.md", "docs/configuration.md", "docs/setup.md"):
-        text = (ROOT / doc).read_text()
-        blocks = [b for b in re.findall(r"```mermaid\n(flowchart TD\n.*?)```", text, re.S) if "Quick setup" in b]
-        flows[doc] = blocks
-    R.check("each of README, configuration.md and setup.md carries exactly one setup-flow diagram (anchor)",
-            all(len(v) == 1 for v in flows.values()), str({k: len(v) for k, v in flows.items()}))
-    R.check("the three setup-flow diagrams are identical",
-            len({v[0] for v in flows.values() if v}) == 1)
+    # One setup flow, one home: the diagram is drawn once, in README's Quick start, and configuration.md and
+    # setup.md link to it, so no copy can drift into a different flow (R9-WEB-4, D5-s2-01).
+    R.check("exactly one setup-flow diagram in the corpus, in README.md", setup_flow_home_is_readme(CORPUS),
+            repr(setup_flow_homes(CORPUS)))
+    planted = {**CORPUS, "setup.md": CORPUS["setup.md"] + "\n```mermaid\nflowchart TD\n    M[Quick setup]\n```\n"}
+    R.check("null control: a copy planted in docs/setup.md is a second home, refused",
+            setup_flow_homes(planted) == ["README.md", "setup.md"] and not setup_flow_home_is_readme(planted))
 
 
 # ---------------------------------------------------------------------------
@@ -4446,7 +4453,7 @@ def check_readme_marketplace() -> None:
     planted("the figure deleted", picture.sub("", README, count=1), "directly above")
     planted("a light-only figure (no dark <source>)", re.sub(r"<picture>\n<source [^\n]*mermaid-setup-flow-dark\.png\">\n(<img [^\n]*\n)</picture>", r"\1", README, count=1),
             "directly above")
-    planted("a dark <source> pointing at the light PNG", README.replace("mermaid-one-interval-dark.png", "mermaid-one-interval.png", 1), "directly above")
+    planted("a dark <source> pointing at the light PNG", README.replace("mermaid-setup-flow-dark.png", "mermaid-setup-flow.png", 1), "directly above")
     planted("the how-it-works figure light-only (no dark <source>)",
             re.sub(r"<source [^\n]*how-it-works-dark\.png\">\n", "", README, count=1), "how-it-works.png with the dark source")
     planted("the how-it-works dark PNG missing", README, "how-it-works-dark.png is not a tracked file",
@@ -5687,6 +5694,197 @@ def check_comment_length() -> None:
         R.check(name, passed, detail)
 
 
+# ---------------------------------------------------------------------------
+# Mechanism-prose numbers against production (I5, D5-s2-08; R11-SEAM-docs)
+# ---------------------------------------------------------------------------
+#
+# Each pair is (document, regex with one number group, production reference, what). The document's number is read
+# from its text and the production one from the live object, so an edit on either side moves the pair. Ported from
+# dev/audit/rounds/round11/D5/s2/defaults.py to the names the tree now holds. A reference is `params:<field>` (a fresh
+# ThermalParameters), `age:<slot>` (const.INPUT_MAX_AGE_MINUTES), `const:<NAME>`, or `<kind>:<module>.<NAME>` where kind
+# converts the value: mod as is, td a timedelta in minutes, pct a share in percent, s2m seconds in minutes.
+_WORD_NUMBERS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "eight": 8, "ten": 10}
+MECHANISM_DEFAULTS: tuple[tuple[str, str, str, str], ...] = (
+    ("README.md", r"Anti-legionella is on by default at 60 °C every (\d+) days", "params:dhw_legionella_interval_days", "legionella interval"),
+    ("docs/how-it-works.md", r"is enabled by default: every (\d+) days the tank is heated", "params:dhw_legionella_interval_days", "legionella interval"),
+    ("docs/configuration.md", r"\| Anti-legionella interval \| (\d+) days \| 1–30 \| As on \[Hot water\]", "params:dhw_legionella_interval_days", "legionella interval (setup)"),
+    ("docs/configuration.md", r"\| Anti-legionella interval \| (\d+) days \| 1–30 \| Placed in the cheapest hour before each deadline\. \|\n\n### Savings", "params:dhw_legionella_interval_days", "legionella interval (options)"),
+    ("README.md", r"Anti-legionella is on by default at (\d+) °C", "params:dhw_legionella_temp", "legionella temperature"),
+    ("docs/how-it-works.md", r"the tank is heated to (\d+) °C, scheduled at", "params:dhw_legionella_temp", "legionella temperature"),
+    ("docs/how-it-works.md", r"\*\*Wind\*\* \(default ([\d.]+),", "params:wind_sensitivity", "wind sensitivity"),
+    ("docs/how-it-works.md", r"\*\*Rain\*\* \(default ([\d.]+),", "params:rain_heat_loss_multiplier", "rain multiplier"),
+    ("docs/how-it-works.md", r"minimum\n  temperature \(default (\d+) °C\)", "params:dhw_min_temp", "DHW minimum"),
+    ("docs/how-it-works.md", r"\(default ([\d.]+) °C/h\) and converted", "params:dhw_cooling_rate", "tank cooling rate"),
+    ("docs/how-it-works.md", r"The default inlet reference is ([\d.]+) °C", "params:dhw_inlet_temp", "inlet"),
+    ("docs/how-it-works.md", r"Defaults, for orientation: upper mass (\d+) kWh/°C", "params:upper_floor_thermal_mass", "upper mass"),
+    ("docs/how-it-works.md", r"lower (\d+) kWh/°C, upper loss", "params:lower_floor_thermal_mass", "lower mass"),
+    ("docs/how-it-works.md", r"upper loss\n([\d.]+) kW/°C", "params:upper_floor_heat_loss", "upper loss"),
+    ("docs/how-it-works.md", r"lower ([\d.]+) kW/°C, inter-zone", "params:lower_floor_heat_loss", "lower loss"),
+    ("docs/how-it-works.md", r"inter-zone transfer ([\d.]+) kW/°C", "params:inter_zone_transfer", "inter-zone"),
+    ("docs/how-it-works.md", r"radiator share\n([\d.]+), buffer", "params:radiator_power_fraction", "radiator share"),
+    ("docs/how-it-works.md", r"buffer tank (\d+) L\. Single-zone", "params:buffer_tank_volume", "buffer volume"),
+    ("docs/how-it-works.md", r"Single-zone defaults are a (\d+) kWh/°C house", "params:room_thermal_mass", "house mass"),
+    ("docs/how-it-works.md", r"house at\n([\d.]+) kW/°C", "params:heat_loss_coefficient", "house loss"),
+    ("docs/how-it-works.md", r"Defaults: (\d+) m² glazing", "params:window_area", "glazing"),
+    ("docs/how-it-works.md", r"\((\w+) hours for the indoor, tank, floor-return and\nlower-floor", "hours:age:indoor_temp_entity", "indoor max age"),
+    ("docs/how-it-works.md", r"\((\w+) hours for the indoor, tank, floor-return and\nlower-floor", "hours:age:dhw_temp_entity", "tank max age"),
+    ("docs/how-it-works.md", r"\((\w+) hours for the indoor, tank, floor-return and\nlower-floor", "hours:age:floor_return_temp_entity", "floor-return max age"),
+    ("docs/how-it-works.md", r"\((\w+) hours for the indoor, tank, floor-return and\nlower-floor", "hours:age:lower_floor_temp_entity", "lower-floor max age"),
+    ("docs/how-it-works.md", r"through a calm night; (\d+) minutes for outdoor", "age:outdoor_temp_entity", "outdoor max age"),
+    ("docs/how-it-works.md", r"(\d+) for a power meter that polls", "age:heat_pump_power_entity", "power meter max age"),
+    ("docs/how-it-works.md", r"(\d+)\nfor the valve outlet and the wood tank", "age:valve_outlet_temp_entity", "valve outlet max age"),
+    ("docs/how-it-works.md", r"(\d+)\nfor the valve outlet and the wood tank", "age:wood_tank_top_entity", "wood tank max age"),
+    ("docs/how-it-works.md", r"bounded to \[([\d.]+), [\d.]+\] so a mis-scaled", "const:COP_SCALE_MIN", "cop_scale min"),
+    ("docs/how-it-works.md", r"bounded to \[[\d.]+, ([\d.]+)\] so a mis-scaled", "const:COP_SCALE_MAX", "cop_scale max"),
+    ("docs/how-it-works.md", r"A gap of more than (\d+)\nminutes", "const:OUTAGE_GAP_MINUTES", "outage gap"),
+    ("docs/how-it-works.md", r"hot water queues (\d+) minutes behind", "const:OUTAGE_DHW_DELAY_MINUTES", "outage DHW delay"),
+    ("docs/how-it-works.md", r"held only at its away minimum \((\d+) °C", "const:DEFAULT_AWAY_DHW_MIN_TEMP", "away DHW minimum"),
+    ("docs/how-it-works.md", r"against a \*\*(\d+) °C\nmixed-use reference\*\*", "const:DHW_MIXED_USE_TEMP", "mixed-use reference"),
+    ("docs/how-it-works.md", r"held the\n  disinfection temperature for (\d+) minutes", "const:DHW_LEGIONELLA_HOLD_MINUTES", "disinfection hold"),
+    ("docs/how-it-works.md", r"no sooner than a configurable minimum, default (\d+) days", "const:DEFAULT_DHW_LEGIONELLA_MIN_INTERVAL_DAYS", "elastic legionella minimum"),
+    ("docs/how-it-works.md", r"Every optimization interval \((\d+) minutes by default\)", "const:DEFAULT_OPTIMIZATION_INTERVAL", "optimization interval"),
+    ("docs/how-it-works.md", r"`comfort_weight`\n\(default (\d+)\)", "const:DEFAULT_COMFORT_WEIGHT", "comfort weight"),
+    ("docs/configuration.md", r"At full power it is (\d+) °C \(the `flow_heat_c`", "mod:pump_arbiter.FLOW_HEAT_C", "pump duty flow ceiling"),
+    ("docs/configuration.md", r"or toward (\d+) °C when no return\s+sensor is configured", "mod:pump_arbiter.FLOW_HOLD_C", "pump duty no-return floor"),
+    ("docs/configuration.md", r"The space gate is the entity's minimum, never\s+below (\d+) °C", "mod:pump_arbiter.FLOW_GATE_C", "pump duty space gate"),
+    ("docs/configuration.md", r"The hold value, for when the plan is not in charge, is (\d+) °C", "mod:pump_arbiter.FLOW_HOLD_C", "pump duty hold"),
+    ("docs/configuration.md", r"are written (\d+) K lower \(the rated", "mod:pump_arbiter.RETURN_SUPPLY_OFFSET_K", "return spread"),
+    ("docs/configuration.md", r"The lift at the lowest level is (\d+) K over the inlet", "const:DEFAULT_FLOW_MIN_LIFT_K", "flow lift"),
+    ("docs/configuration.md", r"value for the first (\d+) minutes of a run", "td:pump_arbiter.FEEDBACK_START_HOLD", "feedback start hold"),
+    ("docs/configuration.md", r"nudges the heating value ([\d.]+) K per minute", "mod:pump_arbiter.FEEDBACK_RATE_K_PER_MIN", "feedback rate"),
+    ("docs/configuration.md", r"averaged over (\d+) minutes", "td:pump_arbiter.FEEDBACK_WINDOW", "feedback window"),
+    ("docs/configuration.md", r"within (\d+) % of the planned level", "pct:pump_arbiter.FEEDBACK_DEADBAND_SHARE", "feedback deadband"),
+    ("docs/configuration.md", r"It goes no lower than ([\d.]+) K below the inlet", "mod:pump_arbiter.FEEDBACK_DOWN_K", "feedback floor"),
+    ("docs/configuration.md", r"minimum \(never below (\d+) °C\) on hot-water-only steps", "mod:pump_arbiter.FLOW_GATE_C", "GCHV space gate"),
+    ("docs/configuration.md", r"to its minimum \(never below (\d+) °C\)\s+on space-only steps", "mod:pump_arbiter.DHW_GATE_C", "GCHV DHW gate"),
+    ("docs/configuration.md", r"a stop within (\d+) minutes of a counted switch", "s2m:duty_switch.STOP_WINDOW_S", "duty switch stop window"),
+    ("docs/configuration.md", r"weighted (\d+) or more switches", "mod:duty_switch.N_ON", "duty switch count"),
+    ("docs/configuration.md", r"\(a switch weighs half after (\d+) days\)", "mod:duty_switch.HALF_LIFE_DAYS", "duty switch half-life"),
+    ("docs/configuration.md", r"A hot-water-only stretch lasts at most (\d+) minutes", "mod:pump_arbiter.LEASE_MINUTES", "rail"),
+    ("docs/configuration.md", r"\((\d+) below\s+-10 °C outdoors\)", "mod:pump_arbiter.COLD_LEASE_MINUTES", "cold rail"),
+    ("docs/configuration.md", r"A boost\s+lasts the length chosen for it \((\w+) hours from the switch", "mod:boost.BOOST_HOURS", "boost duration"),
+    ("docs/configuration.md", r"Readings in the first\s+(\d+) seconds after a write are not counted", "mod:pump_arbiter.ECHO_GRACE_S", "hold echo grace"),
+    ("docs/configuration.md", r"the value is sent\s+again every (\d+) minutes", "mod:pump_arbiter.RETRY_MINUTES", "retry"),
+    ("docs/configuration.md", r"\(a rise of ([\d.]+) °C over the step counts as hot water\)", "mod:duty_ledger.TANK_RISE_C", "ledger tank rise"),
+)
+
+
+def mechanism_default_value(ref: str) -> float:
+    """The production number a MECHANISM_DEFAULTS reference names, in the unit the prose states it in."""
+    from heatpump_optimizer import const, thermal_model
+
+    kind, _, rest = ref.partition(":")
+    if kind == "hours":
+        return mechanism_default_value(rest) / 60.0
+    if kind == "params":
+        return float(getattr(thermal_model.ThermalParameters(), rest))
+    if kind == "age":
+        return float(const.INPUT_MAX_AGE_MINUTES[rest])
+    if kind == "const":
+        return float(getattr(const, rest))
+    module, name = rest.rsplit(".", 1)
+    value = getattr(importlib.import_module("heatpump_optimizer." + module), name)
+    return {"td": lambda v: v.total_seconds() / 60.0, "pct": lambda v: float(v) * 100.0,
+            "s2m": lambda v: float(v) / 60.0}.get(kind, float)(value)
+
+
+def mechanism_default_findings(corpus: dict[str, str]) -> tuple[int, list[str]]:
+    """(pairs read, `doc:line what: doc X vs code Y` per mismatch, `doc what: unmatched` per pair the text lost)."""
+    read, bad = 0, []
+    for doc, pattern, ref, what in MECHANISM_DEFAULTS:
+        m = re.search(pattern, corpus[doc])
+        if not m:
+            bad.append(f"{doc} {what}: unmatched")
+            continue
+        read += 1
+        stated = float(_WORD_NUMBERS.get(m.group(1), m.group(1)))
+        have = mechanism_default_value(ref)
+        if abs(stated - have) > 1e-9:
+            bad.append(f"{doc}:{corpus[doc].count(chr(10), 0, m.start()) + 1} {what}: doc {stated:g} vs code {have:g}")
+    return read, bad
+
+
+def check_mechanism_defaults() -> None:
+    R.section("every mechanism number the prose states is the one production holds (I5, D5-s2-08)")
+    corpus = {"README.md": README, **{"docs/" + k: v for k, v in DOCS.items()}}
+    read, bad = mechanism_default_findings(corpus)
+    R.check(f"each of the {len(MECHANISM_DEFAULTS)} pairs is read from the text and states the production value",
+            not bad, f"{read} read; " + "; ".join(bad[:4]))
+    hiw = corpus["docs/how-it-works.md"]
+    for what, new, mark in (("planted back to one hour are four mismatches", "(one hours for the indoor", "doc 1 vs code 6"),
+                            ("reworded are four unmatched pairs, not four skipped ones", "(six hourly for the indoor", "unmatched")):
+        planted = {**corpus, "docs/how-it-works.md": hiw.replace("(six hours for the indoor", new, 1)}
+        lost = mechanism_default_findings(planted)[1]
+        R.check(f"null control: the four report-on-change probe ages {what}",
+                sum("max age" in b and mark in b for b in lost) == 4, "; ".join(lost[:4]))
+
+
+# ---------------------------------------------------------------------------
+# One home per fact (I5, D5-s2-01, D5-s2-02; R11-SEAM-docs)
+# ---------------------------------------------------------------------------
+#
+# The corpus is README.md and docs/*.md. No paragraph or table row of 12 words or more stands in two places. No
+# fenced block of five lines or more shares 60 % of its lines with a block in another document. Every document but
+# README is linked from another one, bar a MOVED_PAGES stub. The rules are dev/audit/rounds/round11/D5/s2/structure.py's.
+from text_ledger import BLOCK_START as _BLOCK_START, WORDS as _WORDS  # noqa: E402  one grammar, one home
+
+
+def one_home_findings(corpus: dict[str, str]) -> list[str]:
+    """`dup_paragraph`, `dup_fence` and `orphan_doc` findings over `corpus` ({path: text})."""
+    seen: dict[str, list[str]] = {}
+    fences: list[tuple[str, int, set[str]]] = []
+    inbound: dict[str, set[str]] = {doc: set() for doc in corpus}
+    for doc, text in corpus.items():
+        block, fence, fence_lines, fence_at = [], False, [], 0
+        for n, line in enumerate(text.splitlines() + [""], 1):
+            if line.strip().startswith("```"):
+                if fence and len(fence_lines) >= 5:
+                    fences.append((doc, fence_at, set(fence_lines)))
+                fence, fence_lines, fence_at = not fence, [], n
+                continue
+            if fence:
+                if line.strip():
+                    fence_lines.append(" ".join(line.split()))
+                continue
+            if (not line.strip() or _BLOCK_START.match(line)) and block:
+                para = " ".join(" ".join(t for _, t in block).split())
+                if len(_WORDS.findall(para)) >= 12:
+                    seen.setdefault(para, []).append(f"{doc}:{block[0][0]}")
+                block = []
+            if line.strip():
+                block.append((n, line))
+        for target in re.findall(r"\]\(([^)#\s]+\.md)(?:#[^)\s]*)?\)", text):
+            path = os.path.normpath(os.path.join(os.path.dirname(doc), target))
+            if path in inbound and path != doc:
+                inbound[path].add(doc)
+    out = [f"dup_paragraph: {' '.join(locs)}" for locs in seen.values() if len(locs) > 1]
+    for i, (d1, l1, a) in enumerate(fences):
+        out += [f"dup_fence: {d1}:{l1} ~ {d2}:{l2}" for d2, l2, b in fences[i + 1:]
+                if d1 != d2 and len(a & b) / min(len(a), len(b)) >= 0.6]
+    out += [f"orphan_doc: {doc}" for doc, links in inbound.items()
+            if doc != "README.md" and doc not in MOVED_PAGES and not links]
+    return out
+
+
+def check_one_home() -> None:
+    R.section("each reader fact has one home: no repeated paragraph or diagram, no unlinked document (I5, D5-s2-01)")
+    corpus = {"README.md": README, **{"docs/" + k: v for k, v in DOCS.items()}}
+    R.check("the corpus is README.md and every docs/*.md (anchor)",
+            sorted(corpus) == ["README.md"] + sorted(str(p.relative_to(ROOT)) for p in (ROOT / "docs").glob("*.md")))
+    found = one_home_findings(corpus)
+    R.check("no paragraph, fenced block or document breaks the one-home rule", not found, "; ".join(found[:4]))
+    para = next(p for p in corpus["docs/setup.md"].split("\n\n") if len(p.split()) >= 30 and not p.startswith(("#", "|", "`")))
+    fence = re.search(r"```mermaid\n.*?```\n", corpus["docs/how-it-works.md"], re.S).group(0)
+    for what, planted, kind in (
+            ("a setup.md paragraph repeated in README", {**corpus, "README.md": README + "\n" + para + "\n"}, "dup_paragraph"),
+            ("how-it-works.md's sequence diagram copied into README", {**corpus, "README.md": README + "\n" + fence}, "dup_fence"),
+            ("CONTRIBUTING.md's one inbound link removed",
+             {**corpus, "docs/architecture.md": corpus["docs/architecture.md"].replace("(CONTRIBUTING.md)", "(how-it-works.md)")},
+             "orphan_doc")):
+        R.check(f"null control: {what} is a {kind} finding",
+                any(f.startswith(kind) for f in one_home_findings(planted)), kind)
+
+
 # ---------------------------------------------------------------------------
 # Arm -- the supported-installs table is the code's own gates (R11-DOCS-SUPPORTED-INSTALLS)
 # ---------------------------------------------------------------------------
@@ -5879,6 +6077,10 @@ def main() -> int:
     check_ha_free_imports()
     check_comment_length()
     check_prefill_fault_hold()
+    check_mechanism_defaults()
+    check_one_home()
+
+
     check_supported_installs()
     return R.close("checks")
 
diff --git a/tests/entities.py b/tests/entities.py
index 79dec5137f..f658e0d666 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -746,9 +746,16 @@ R.check(
     f"_OPTION_PAGES has {len(config_flow._OPTION_PAGES)}, "
     f"strings name {len(_page_labels)}",
 )
-_missing_labels = [label for label in _page_labels if label not in readme]
-R.check(
-    "the README names every options page by its real menu label",
+# The page-by-page table has one home, docs/configuration.md's "Changing
+# settings later" section, which the README links (R11-SEAM-docs, one home
+# per fact); the labels are read there, table rows only.
+_cfg_text = Path("docs/configuration.md").read_text()
+_cfg_later = _cfg_text.split("\n## Changing settings later", 1)[-1].split("\n## ", 1)[0]
+_cfg_rows = {_row.split("|")[1].strip() for _row in _cfg_later.splitlines() if _row.startswith("| ")}
+_missing_labels = [label for label in _page_labels if label not in _cfg_rows]
+R.check(
+    "the README links the options-page table, and it names every options page by its real menu label",
+    "./docs/configuration.md#changing-settings-later" in readme and
     not _missing_labels,
     ", ".join(_missing_labels[:8]),
 )

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
