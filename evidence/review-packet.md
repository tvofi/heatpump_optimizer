# Review packet #4847
head: a91a9fd0e25ac68715072be1495e76d569354e33
base: 7aaeca63f4714c93fc586e68efb0b3bde8ec762a

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
CodeQL id=158275197385 success
arch-score / arch-score id=158274792265 queued
budget-raise-gate / budget-raise-gate id=158274792267 success
cancel-superseded id=158253499343 success
codeql id=158274794383 skipped
codeql / Analyze (actions) id=158263134989 success
codeql / Analyze (javascript-typescript) id=158263134927 success
codeql / Analyze (python) id=158263134955 success
governance id=158274794998 skipped
governance / env-matrix id=158263135136 success
governance / instrument-self-tests id=158263135080 success
governance / policy-docs id=158263134947 success
governance / record id=158263137409 skipped
governance / wave-script id=158263135099 success
hassfest id=158274794704 skipped
hassfest / hassfest id=158263134883 success
kernel-points id=158274793883 skipped
prelude id=158253499865 success
tests id=158274794447 skipped
tests / arch-instrument id=158281295410 queued
tests / briefs id=158263134897 success
tests / browser id=158281295492 queued
tests / closure-scope id=158263135124 success
tests / closures id=158281295439 queued
tests / coverage id=158281295393 queued
tests / fast (3.14, 1/4) id=158281295602 queued
tests / fast (3.14, 2/4) id=158281295443 queued
tests / fast (3.14, 3/4) id=158281295498 queued
tests / fast (3.14, 4/4) id=158281295497 queued
tests / mutation id=158263134971 success
tests / mutation-autofix id=158280927362 skipped
tests / mutation-pins id=158280926417 skipped
tests / nightly-ha id=158281297260 skipped
tests / nightly-status id=158263135117 success
tests / replay id=158281298397 skipped
tests / typing id=158281295384 queued
validate id=158274795082 skipped
validate / validate-hacs id=158263135134 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4847's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PYTHONPATH=tests/hastub python3 tests/manual_plan.py
             `tests/manual_plan.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  unverified PYTHONPATH=tests/hastub python3 $EXPORT/harnesses/C/blueprints.py
             the path `$EXPORT/harnesses/C/blueprints.py` is a template or an expansion, not a literal
  unverified PYTHONPATH=tests/hastub python3 $EXPORT/harnesses/bp_manualspam.py
             the path `$EXPORT/harnesses/bp_manualspam.py` is a template or an expansion, not a literal
  unverified PYTHONPATH=tests/hastub python3 $EXPORT/harnesses/bp_stalenull.py
             the path `$EXPORT/harnesses/bp_stalenull.py` is a template or an expansion, not a literal
  unverified PYTHONPATH=tests/hastub python3 $EXPORT/harnesses/bp_woodnote.py
             the path `$EXPORT/harnesses/bp_woodnote.py` is a template or an expansion, not a literal
  unverified PYTHONPATH=tests/hastub python3 $EXPORT/harnesses/bp_refs.py
             the path `$EXPORT/harnesses/bp_refs.py` is a template or an expansion, not a literal
  ok         tests/wood_advisor.py
             `tests/wood_advisor.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7
             `tests/closure.py` is in the tree at this head
  ok         tests/manual_plan.py
             `tests/manual_plan.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/md_tables.mjs
             `tests/md_tables.mjs` is in the tree at this head
  ok         tests/plan_view.py
             `tests/plan_view.py` is in the tree at this head
  ok         tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         tests/class_ratchet.py
             `tests/class_ratchet.py` is in the tree at this head
  ok         tests/layout.py
             `tests/layout.py` is in the tree at this head
  ok         tests/closure.py selftest
             `tests/closure.py` is in the tree at this head
  ok         tests/closure.py check --partial
             `tests/closure.py` is in the tree at this head
  ok         tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         tools/pr/ci_predict.py --base 8178ae9f363ace2c6a66a59ee2322d0c08012cb7
             `tools/pr/ci_predict.py` is in the tree at this head
  ok         node tools/policy/brief_lint.mjs
             `tools/policy/brief_lint.mjs` is in the tree at this head
  unverified git merge-tree --write-tree origin/main HEAD
             `git merge-tree` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals

FIGURES: 16 resolved, 6 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/blueprints/automation/charge_ev_from_grid_headroom.yaml b/blueprints/automation/charge_ev_from_grid_headroom.yaml
index 1d554f5079..6eb1227d1f 100644
--- a/blueprints/automation/charge_ev_from_grid_headroom.yaml
+++ b/blueprints/automation/charge_ev_from_grid_headroom.yaml
@@ -20,7 +20,9 @@ blueprint:
       default: sensor.heat_pump_optimizer_cost_power_headroom
       selector:
         entity:
-          domain: sensor
+          filter:
+            integration: heatpump_optimizer
+            domain: sensor
     start_above_kw:
       name: Start charging above
       description: >-
diff --git a/blueprints/automation/economy_mode_on_price_peak.yaml b/blueprints/automation/economy_mode_on_price_peak.yaml
index 58a8536af9..5346940ff6 100644
--- a/blueprints/automation/economy_mode_on_price_peak.yaml
+++ b/blueprints/automation/economy_mode_on_price_peak.yaml
@@ -21,7 +21,9 @@ blueprint:
       default: sensor.heat_pump_optimizer_cost_current_electricity_price
       selector:
         entity:
-          domain: sensor
+          filter:
+            integration: heatpump_optimizer
+            domain: sensor
     price_high:
       name: Expensive above
       description: >-
diff --git a/blueprints/automation/notifications.yaml b/blueprints/automation/notifications.yaml
index 8e45bc8777..f7916d6471 100644
--- a/blueprints/automation/notifications.yaml
+++ b/blueprints/automation/notifications.yaml
@@ -123,7 +123,7 @@ action:
                 %}less than a plain thermostat would have{% endif %}.
                 {%- if data.saving_sek is not none and data.saving_wood_cost == 'estimated' %}
                 The saving subtracts an estimated firewood cost.
-                {%- elif data.saving_sek is not none and data.saving_includes_wood %}
+                {%- elif data.saving_includes_wood and data.saving_wood_cost == 'not_counted' %}
                 The saving includes heat from wood. Firewood's cost is not counted: its price or the sensors that estimate it are missing.
                 {%- endif %}
                 {%- if data.saving_below_meter_floor %}
@@ -163,9 +163,12 @@ action:
             data:
               title: Heat pump optimizer, input stale
               message: >-
-                The {{ data.input }} input has not updated for
-                {{ data.age_minutes | round(0) }} min (limit
-                {{ data.max_age_minutes | round(0) }} min).
+                {% set age = data.age_minutes %}
+                {%- if age is none %}The {{ data.input }} input reports a time
+                ahead of the clock (limit {{ data.max_age_minutes | round(0) }}
+                min).{% else %}The {{ data.input }} input has not updated for
+                {{ age | round(0, default='?') }} min (limit
+                {{ data.max_age_minutes | round(0) }} min).{% endif %}
       - alias: Plan gone stale
         conditions:
           - "{{ trigger.event.event_type == 'heatpump_optimizer_plan_stale' }}"
diff --git a/blueprints/automation/notify_on_manual_plan.yaml b/blueprints/automation/notify_on_manual_plan.yaml
index 4cc43dd9db..f2adc1acf7 100644
--- a/blueprints/automation/notify_on_manual_plan.yaml
+++ b/blueprints/automation/notify_on_manual_plan.yaml
@@ -1,7 +1,9 @@
 blueprint:
   name: Heat Pump Optimizer - notify when a manual plan takes over
   description: >-
-    Raise a notification while an apply_manual_plan override is active.
+    Raise a notification when an apply_manual_plan override takes effect,
+    once per override: a replacing override notifies again, a solve that
+    changes the released slots does not.
     The optimizer's plan sensors carry a manual_override attribute with
     the expiry time while the override is in force; the attribute is
     null otherwise. The pins constrain timing only: safety still
@@ -24,7 +26,9 @@ blueprint:
       default: sensor.heat_pump_optimizer_plan_space_heating
       selector:
         entity:
-          domain: sensor
+          filter:
+            integration: heatpump_optimizer
+            domain: sensor
     notification_title:
       name: Notification title
       description: The title of the notification.
@@ -39,6 +43,12 @@ trigger:
     attribute: manual_override
 condition:
   - "{{ trigger.to_state.attributes.get('manual_override') is not none }}"
+  # The attribute also changes at every solve that releases a slot; a new
+  # expiry is a new override, so only that notifies again.
+  - >-
+    {{ trigger.from_state is none
+    or (trigger.from_state.attributes.get('manual_override') or {}).get('expires_at')
+    != trigger.to_state.attributes.manual_override.expires_at }}
 action:
   - service: notify.persistent_notification
     data:
diff --git a/blueprints/automation/notify_wood_cheaper_window.yaml b/blueprints/automation/notify_wood_cheaper_window.yaml
index 34e4f549f2..15b9218754 100644
--- a/blueprints/automation/notify_wood_cheaper_window.yaml
+++ b/blueprints/automation/notify_wood_cheaper_window.yaml
@@ -25,7 +25,9 @@ blueprint:
       default: binary_sensor.heat_pump_optimizer_wood_cheaper
       selector:
         entity:
-          domain: binary_sensor
+          filter:
+            integration: heatpump_optimizer
+            domain: binary_sensor
     notify_device:
       name: Phone
       description: >-
diff --git a/dev/programme/delivery/4847.md b/dev/programme/delivery/4847.md
new file mode 100644
index 0000000000..5192c60e7c
--- /dev/null
+++ b/dev/programme/delivery/4847.md
@@ -0,0 +1 @@
+- [#4847](https://github.com/tvofi/heatpump_optimizer/pull/4847) — **open**, R12-SEAM-blueprints: fix manual-plan spam, wood note guard, stale input age and integration filters (R12-SEAM-blueprints)
diff --git a/docs/automations.md b/docs/automations.md
index 75ec824916..6001f75a65 100644
--- a/docs/automations.md
+++ b/docs/automations.md
@@ -106,7 +106,10 @@ loaded entry fails with a validation error rather than doing nothing (see
 
 While an `apply_manual_plan` override is active, the plan sensors carry a
 `manual_override` attribute with the expiry time; the attribute is null
-otherwise. This fires a notification when one appears:
+otherwise. This fires a notification when one appears, and again only when
+another override replaces it. The attribute also changes at every solve that
+releases a slot, so the second condition compares the expiry time rather than
+the whole attribute:
 
 ```yaml
 automation:
@@ -117,6 +120,10 @@ automation:
         attribute: manual_override
     condition:
       - "{{ trigger.to_state.attributes.get('manual_override') is not none }}"
+      - >-
+        {{ trigger.from_state is none
+        or (trigger.from_state.attributes.get('manual_override') or {}).get('expires_at')
+        != trigger.to_state.attributes.manual_override.expires_at }}
     action:
       - service: notify.persistent_notification
         data:
diff --git a/tests/closures.json b/tests/closures.json
index bbde69fd1c..d3905530f5 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -6517,6 +6517,7 @@
    "tests/throwaway_git.py"
   ],
   "tests/manual_plan.py": [
+   "blueprints/automation/notify_on_manual_plan.yaml",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
    "custom_components/heatpump_optimizer/approach.py",
@@ -6641,6 +6642,7 @@
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
+   "docs/automations.md",
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
diff --git a/tests/entities.py b/tests/entities.py
index 383e6c7e93..edbe21407c 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -14850,11 +14850,14 @@ R.check(
 )
 
 
-# The receipt event leaves the package for the notifications blueprint, whose
-# Monthly receipt message states the same saving to the user, so it carries the
-# same statement, guarded by the event's saving_includes_wood and worded as the
-# card's savings.wood_note. A source pin, not a render: CI's interpreter has no
-# jinja2. The guard is the null leg -- a house without wood gets no statement.
+# The notifications blueprint states the receipt event's saving to the user.
+# Guard the wood-not-counted sentence on saving_includes_wood and
+# saving_wood_cost == 'not_counted' (#4460), not saving_sek is not none, which
+# ledger.py nulls under the same unpriced flag. The words match the card's
+# savings.wood_note. The source pin runs where CI's interpreter has no jinja2;
+# the render block below runs wherever jinja2 is installed. The guard is the
+# null leg -- a house without wood, or a priced wood month with saving_sek
+# null, gets no statement.
 class _SavBpLoader(yaml.SafeLoader):
     pass
 
@@ -14888,7 +14891,7 @@ R.check(
     and re.search(
         r"\{%-? if data\.saving_sek is not none and data\.saving_wood_cost == 'estimated' %\}\s*"
         + re.escape(_sav_bp_est)
-        + r"\s*\{%-? elif data\.saving_sek is not none and data\.saving_includes_wood %\}\s*"
+        + r"\s*\{%-? elif data\.saving_includes_wood and data\.saving_wood_cost == 'not_counted' %\}\s*"
         + re.escape(_sav_bp_note) + r"\s*\{%-? endif %\}",
         _sav_bp_msg,
     ) is not None,
@@ -14913,6 +14916,238 @@ R.check(
     _sav_bp_msg,
 )
 
+# #4461: an input_stale event with age_minutes None (future stamp) must render
+# cleanly under Home Assistant's round filter rather than raising.
+_stale_bp_msg = next(
+    option["sequence"][0]["data"]["message"]
+    for step in _sav_bp["action"] if "choose" in step
+    for option in step["choose"] if option.get("alias") == "Input gone stale"
+)
+R.check(
+    "The notifications blueprint's input_stale message branches on unknown age_minutes "
+    "and supplies a default wherever it rounds age",
+    re.search(r"is\s+none", _stale_bp_msg) is not None
+    and re.search(r"\bage(?:_minutes)?\s*\|\s*round\(0\)", _stale_bp_msg) is None
+    and re.search(r"\|\s*round\(0,\s*default=", _stale_bp_msg) is not None,
+    _stale_bp_msg,
+)
+
+try:
+    from jinja2 import Environment as _BpEnv
+except ImportError:
+    _BpEnv = None
+if _BpEnv is not None:
+    from heatpump_optimizer import ledger as _bp_ledger
+    from heatpump_optimizer import wood_fuel as _bp_wood
+    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _BpCoord
+
+    _BP_NO_DEFAULT = object()
+
+    def _bp_round(value, precision=0, method="common", default=_BP_NO_DEFAULT):
+        try:
+            v = round(float(value), int(precision))
+            return int(v) if int(precision) == 0 else v
+        except (TypeError, ValueError):
+            if default is not _BP_NO_DEFAULT:
+                return default
+            raise ValueError(f"round got invalid input {value!r} but no default was specified")
+
+    _bp_env = _BpEnv()
+    _bp_env.filters["round"] = _bp_round
+
+    def _bp_receipt_render(cfg):
+        led = _bp_ledger.MonthlyLedger()
+        start = datetime(2026, 12, 1, tzinfo=UTC)
+        for h in range(31 * 24):
+            when = start + timedelta(hours=h)
+            led.add(when, "spot", kwh=1.5, sek=1.5)
+            pending = {
+                "baseline_kw": 2.0,
+                "power": 1.6,
+                **_bp_wood.wood_settlement(cfg, h % 6 == 0, 3.0),
+            }
+            led.observe_spot_and_settle_savings(when, 1.0, pending, 1.5, 1.0)
+        report = _bp_ledger.freeze_month_report(led, "2026-12", compressor_starts=0, contract_comparison={})
+        rows = led.savings_months(datetime(2027, 1, 2, tzinfo=UTC), wood_configured=_bp_wood.wood_furnace_on(cfg))
+        payload = {
+            "insight": {"monthly_report": report},
+            "savings_months": rows,
+            "currency": "SEK",
+            "wood_fuel": {"show_whatif": _bp_wood.wood_furnace_on(cfg)},
+            **_bp_wood.wood_fuel_price(cfg),
+        }
+        hass = FakeHass()
+        fired = []
+        hass.bus.async_fire = lambda ev, data: fired.append((ev, data))
+        ntf = _sav_notifier.Notifier(hass, "entry1", lambda coro: coro.close())
+        ntf._baseline = False
+        ntf.handle(payload)
+        ev = next(d for e, d in fired if e == _sav_notifier.EVENT_MONTHLY_RECEIPT)
+        return ev, " ".join(_bp_env.from_string(_sav_bp_msg).render(data=ev).split())
+
+    _bp_ev_unp, _bp_txt_unp = _bp_receipt_render({const.CONF_WOOD_FURNACE_ENABLED: True})
+    _bp_ev_est, _bp_txt_est = _bp_receipt_render({
+        const.CONF_WOOD_FURNACE_ENABLED: True,
+        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wt",
+        const.CONF_EXTERNAL_HEAT_ENABLED: True,
+        const.CONF_WOOD_TYPE: "birch",
+        const.CONF_WOOD_PACKING: "packed",
+        const.CONF_WOOD_PRICE_SEK_M3: 800.0,
+        const.CONF_WOOD_FURNACE_EFFICIENCY: 75.0,
+        const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.vo",
+    })
+    _bp_ev_none, _bp_txt_none = _bp_receipt_render({})
+    _bp_txt_est_null = " ".join(
+        _bp_env.from_string(_sav_bp_msg).render(
+            data={**_bp_ev_est, "saving_sek": None, "saving_pct": None, "saving_old_basis": True}
+        ).split()
+    )
+    _bp_ev_norow = {k: v for k, v in _bp_ev_unp.items() if k != "saving_wood_cost"}
+    _bp_txt_norow = " ".join(_bp_env.from_string(_sav_bp_msg).render(data=_bp_ev_norow).split())
+    R.check(
+        "The notifications blueprint renders the wood-not-counted sentence when saving_wood_cost is "
+        "not_counted, the estimated sentence when estimated and stated, and neither otherwise (#4460)",
+        _bp_ev_unp.get("saving_sek") is None
+        and _bp_ev_unp.get("saving_wood_cost") == "not_counted"
+        and _sav_bp_note in _bp_txt_unp and _sav_bp_est not in _bp_txt_unp
+        and _bp_ev_est.get("saving_sek") is not None
+        and _bp_ev_est.get("saving_wood_cost") == "estimated"
+        and _sav_bp_est in _bp_txt_est and _sav_bp_note not in _bp_txt_est
+        and _sav_bp_note not in _bp_txt_est_null and _sav_bp_est not in _bp_txt_est_null
+        and _sav_bp_note not in _bp_txt_none and _sav_bp_est not in _bp_txt_none
+        and _sav_bp_note not in _bp_txt_norow and _sav_bp_est not in _bp_txt_norow,
+        repr((_bp_txt_unp, _bp_txt_est, _bp_txt_est_null, _bp_txt_none, _bp_txt_norow)),
+    )
+
+    _bp_now = datetime(2026, 1, 15, 6, tzinfo=UTC)
+
+    def _bp_stale_event(stamp):
+        hass = FakeHass()
+        hass.states.set("sensor.indoor", FakeState("21.0", last_updated=stamp))
+        hass.states.set("sensor.outdoor", FakeState("-3.0", last_updated=_bp_now - timedelta(minutes=1)))
+        ent = FakeEntry(data={
+            const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
+            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
+        })
+        coord = _BpCoord(hass, ent)
+        dt_util.freeze(_bp_now)
+        try:
+            asyncio.run(coord._update_current_state())
+            payload = coord._build_data_dict()
+        finally:
+            dt_util.freeze(None)
+        fired = []
+        hass.bus.async_fire = lambda ev, d: fired.append((ev, d))
+        ntf = _sav_notifier.Notifier(hass, ent.entry_id, lambda coro: coro.close())
+        ntf.handle(payload)
+        return next(
+            d for e, d in fired
+            if e == _sav_notifier.EVENT_INPUT_STALE and d.get("input") == const.CONF_INDOOR_TEMP_ENTITY
+        )
+
+    def _bp_stale_render(event_data):
+        try:
+            return " ".join(_bp_env.from_string(_stale_bp_msg).render(data=event_data).split())
+        except ValueError as err:
+            return f"<render error: {err}>"
+
+    _bp_stale_old = _bp_stale_event(_bp_now - timedelta(hours=8))
+    _bp_stale_ahead = _bp_stale_event(_bp_now + timedelta(minutes=10))
+    _bp_stale_old_txt = _bp_stale_render(_bp_stale_old)
+    _bp_stale_ahead_txt = _bp_stale_render(_bp_stale_ahead)
+    _bp_stale_bad_txt = _bp_stale_render({**_bp_stale_old, "age_minutes": "unknown"})
+    _bp_stale_zero_txt = _bp_stale_render({**_bp_stale_old, "age_minutes": 0.0})
+    R.check(
+        "The notifications blueprint renders input_stale for a future timestamp (null age), "
+        "a normal stale age, zero age, and a non-numeric age without raising (#4461)",
+        _bp_stale_ahead.get("age_minutes") is None
+        and "ahead of the clock" in _bp_stale_ahead_txt
+        and "limit 360 min" in _bp_stale_ahead_txt
+        and "has not updated for 480 min (limit 360 min)" in _bp_stale_old_txt
+        and "has not updated for 0 min (limit 360 min)" in _bp_stale_zero_txt
+        and "has not updated for ? min (limit 360 min)" in _bp_stale_bad_txt,
+        repr((_bp_stale_ahead_txt, _bp_stale_old_txt, _bp_stale_zero_txt, _bp_stale_bad_txt)),
+    )
+
+# #4428: every blueprint entity input whose default is an entity registered by
+# this integration must filter its picker by integration: heatpump_optimizer.
+def _bp_iter_inputs(inp):
+    for name, spec in (inp or {}).items():
+        if isinstance(spec, dict) and "input" in spec and "selector" not in spec:
+            yield from _bp_iter_inputs(spec.get("input"))
+        else:
+            yield name, spec
+
+
+def _bp_entity_filters(sconf):
+    raw = sconf.get("filter")
+    if isinstance(raw, dict):
+        return [raw]
+    if isinstance(raw, list) and raw:
+        return [item for item in raw if isinstance(item, dict)]
+    return [sconf]
+
+
+_bp_reg_hass = FakeHass()
+_bp_reg_entry = FakeEntry(data={
+    const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
+    const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
+    const.CONF_WOOD_FURNACE_ENABLED: True,
+    const.CONF_MAIN_FUSE_A: 20,
+})
+_bp_reg_entry.runtime_data = FakeCoordinator(_ATTR_RICH)
+_bp_registered_ids: set[str] = set()
+for _bp_plat in integration.PLATFORM_LIST:
+    _bp_mod = _importlib.import_module(f"heatpump_optimizer.{_bp_plat}")
+    _bp_added = []
+
+    def _bp_add(ents, *_a, **_k):
+        for ent in ents:
+            ent.hass = _bp_reg_hass
+        _bp_added.extend(ents)
+
+    asyncio.run(_bp_mod.async_setup_entry(_bp_reg_hass, _bp_reg_entry, _bp_add))
+    _bp_registered_ids.update(ent.entity_id for ent in _bp_added if getattr(ent, "entity_id", None))
+
+_bp_integ_checked: list[str] = []
+_bp_integ_unfiltered: list[str] = []
+_bp_integ_domain_bad: list[str] = []
+_bp_foreign_skipped: list[str] = []
+for _bp_path in sorted((_sav_bp_root / "blueprints/automation").glob("*.yaml")):
+    _bp_doc = yaml.load(_bp_path.read_text(), Loader=_SavBpLoader)
+    for _bp_name, _bp_spec in _bp_iter_inputs(_bp_doc["blueprint"].get("input")):
+        _bp_sel = _bp_spec.get("selector") or {}
+        if "entity" not in _bp_sel:
+            continue
+        _bp_sconf = _bp_sel.get("entity") or {}
+        _bp_dflt = _bp_spec.get("default")
+        if _bp_dflt not in _bp_registered_ids:
+            _bp_foreign_skipped.append(f"{_bp_path.name}:{_bp_name}")
+            continue
+        _bp_integ_checked.append(f"{_bp_path.name}:{_bp_name}")
+        _bp_filters = _bp_entity_filters(_bp_sconf)
+        if not all(f.get("integration") == const.DOMAIN for f in _bp_filters):
+            _bp_integ_unfiltered.append(f"{_bp_path.name}:{_bp_name}")
+        _bp_dflt_dom = str(_bp_dflt).split(".")[0]
+        if not all(
+            (dom := f.get("domain") or _bp_sconf.get("domain")) in (None, _bp_dflt_dom)
+            or (isinstance(dom, list) and _bp_dflt_dom in dom)
+            for f in _bp_filters
+        ):
+            _bp_integ_domain_bad.append(f"{_bp_path.name}:{_bp_name}={_bp_dflt}")
+
+R.check(
+    "Every blueprint entity selector defaulting to an integration entity carries "
+    "integration: heatpump_optimizer and matches its default's domain; foreign entity inputs are left unfiltered (#4428)",
+    len(_bp_integ_checked) >= 4
+    and len(_bp_foreign_skipped) >= 2
+    and not _bp_integ_unfiltered
+    and not _bp_integ_domain_bad,
+    f"checked={_bp_integ_checked} unfiltered={_bp_integ_unfiltered} "
+    f"domain_bad={_bp_integ_domain_bad} foreign_skipped={_bp_foreign_skipped}",
+)
+
+
 
 #: The one publisher whose attribute KEYS are data rather than API:
 #: ``DHWHeavyDaySensor`` republishes ``dhw_draw_stats`` keyed by the
diff --git a/tests/manual_plan.py b/tests/manual_plan.py
index 6cc010f0f0..d91dd07125 100644
--- a/tests/manual_plan.py
+++ b/tests/manual_plan.py
@@ -95,7 +95,10 @@ from heatpump_optimizer.const import (
     DEFAULT_SILENT_MODE_FRACTION,
     MANUAL_PLAN_WINDOW_HOURS,
 )
-from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
+from heatpump_optimizer.coordinator import (
+    HeatPumpOptimizerCoordinator,
+    _record_manual_release,
+)
 from heatpump_optimizer.dhw_planner import (
     _forced_off_with,
     _legionella_charge,
@@ -2003,6 +2006,119 @@ def test_reads_publish_before_slow_solve(R: Results) -> None:
     )
 
 
+def test_notify_blueprint_once_per_override(R: Results) -> None:
+    """The notify_on_manual_plan blueprint fires once per override (#4459).
+
+    Its state trigger watches the whole manual_override attribute, which also
+    changes at every solve while safety releases a slot: released_space carries
+    solve-relative step indices. The transitions below are the attribute the
+    coordinator publishes (``_manual_plan_state``) as an override appears, as two
+    solves fold different releases onto it (``_record_manual_release``), as a
+    second override replaces it, and as it ends. One notification is owed per
+    override, so two over the sequence.
+    """
+    import pathlib
+    import re
+    from types import SimpleNamespace
+
+    import yaml
+
+    R.section("The notify_on_manual_plan blueprint: one notification per override")
+    root = pathlib.Path(__file__).resolve().parent.parent
+
+    class _BpLoader(yaml.SafeLoader):
+        pass
+
+    _BpLoader.add_constructor("!input", lambda loader, node: loader.construct_scalar(node))
+    bp = yaml.load(
+        (root / "blueprints/automation/notify_on_manual_plan.yaml").read_text(),
+        Loader=_BpLoader,
+    )
+    doc = (root / "docs/automations.md").read_text()
+    block = re.search(
+        r"## Automation example: know when a manual plan is pinned.*?```yaml\n(.*?)```",
+        doc,
+        re.S,
+    )
+    doc_conditions = (
+        yaml.safe_load(block.group(1))["automation"][0]["condition"] if block else None
+    )
+    # Source equality, not a render, so it runs where jinja2 is absent (CI's
+    # fast lane): the docs example is the blueprint's own trigger and condition.
+    R.check(
+        "the docs/automations.md example carries the blueprint's conditions verbatim",
+        doc_conditions == bp["condition"],
+        repr((doc_conditions, bp["condition"])),
+    )
+
+    now = dt_util.now()
+    _reset_store_disk()
+    coord = _mk_coordinator()
+    asyncio.run(
+        coord.async_apply_manual_plan(
+            build_override(
+                space_slots=[_slot(1, 2, base=now)],
+                dhw_slots=None,
+                expires_at=now + timedelta(hours=MANUAL_PLAN_WINDOW_HOURS),
+                now=now,
+            )
+        )
+    )
+    states = [None, coord._manual_plan_state()]
+    for released in ([0, 1, 2, 3], [0, 1, 6, 7]):
+        _record_manual_release(
+            SimpleNamespace(manual_released_space=released, manual_released_dhw=[]),
+            coord._manual_override,
+        )
+        states.append(coord._manual_plan_state())
+    asyncio.run(
+        coord.async_apply_manual_plan(
+            build_override(
+                space_slots=[_slot(3, 4, base=now)],
+                dhw_slots=None,
+                expires_at=now + timedelta(hours=MANUAL_PLAN_WINDOW_HOURS - 1),
+                now=now,
+            )
+        )
+    )
+    states.append(coord._manual_plan_state())
+    states.append(None)
+    # Precondition: every transition changes the attribute, so Home
+    # Assistant's attribute state trigger fires on each; the two solves differ
+    # only in released_space.
+    changed = [k for k in states[2] if states[2][k] != states[3][k]]
+    R.check(
+        "the attribute changes at every transition, between solves only in released_space",
+        all(a != b for a, b in zip(states, states[1:])) and changed == ["released_space"],
+        f"keys changed between solves: {changed}",
+    )
+
+    try:
+        from jinja2.nativetypes import NativeEnvironment
+    except ImportError:
+        R.section(
+            "The blueprint's conditions against the published attribute"
+            " -- NOT RENDERED: jinja2 is not installed"
+        )
+        return
+    env = NativeEnvironment()
+
+    # The sensor exists throughout; only its attribute is null outside an override.
+    def _st(attr):
+        return SimpleNamespace(attributes={"manual_override": attr})
+
+    sent = []
+    for k, (old, new) in enumerate(zip(states, states[1:])):
+        trigger = {"from_state": _st(old), "to_state": _st(new)}
+        if all(env.from_string(c).render(trigger=trigger) is True for c in bp["condition"]):
+            sent.append(k)
+    R.check(
+        "the blueprint notifies when an override appears and when another replaces it,"
+        " not when a solve changes its releases or when it ends",
+        sent == [0, 3],
+        f"notified at transitions {sent} of {len(states) - 1}",
+    )
+
 
 def main() -> int:
     _dt_stub.freeze(_TEST_CLOCK)
@@ -2029,6 +2145,7 @@ def _run() -> int:
     test_release_always_resolves(R)
     test_no_override_identical(R)
     test_coordinator(R)
+    test_notify_blueprint_once_per_override(R)
     test_reload_handover_expiry(R)
     test_reload_handover_republish_ages(R)
     test_first_solve_marker(R)

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
