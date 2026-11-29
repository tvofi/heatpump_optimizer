# Review packet #3968
head: 22fe4b9e6513c46fce730d2f266a22a47d5722bd
base: 456613c0cfa0b800cc1f82488e13e28901cadc49

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
CodeQL id=141405984402 neutral
arch-score / arch-score id=141405449105 queued
arm id=141404344205 skipped
budget-raise-gate / budget-raise-gate id=141405449050 success
cancel-superseded id=141404348934 success
codeql id=141405231351 skipped
codeql / Analyze (actions) id=141405449086 queued
codeql / Analyze (javascript-typescript) id=141405449026 success
codeql / Analyze (python) id=141405449100 queued
governance id=141405231501 skipped
governance / env-matrix id=141405448969 queued
governance / instrument-self-tests id=141405449033 in_progress
governance / policy-docs id=141405449045 queued
governance / record id=141405451229 skipped
governance / wave-script id=141405449009 in_progress
hassfest id=141405231377 skipped
hassfest / hassfest id=141405449016 success
kernel-points id=141405450643 skipped
prelude id=141404348624 success
tests id=141405230814 skipped
tests / briefs id=141405449094 queued
tests / closure-scope id=141405449130 queued
tests / mutation id=141405449077 queued
tests / nightly-status id=141405449098 queued
validate id=141405231700 skipped
validate / validate-hacs id=141405449084 success

## Refusals
introduced-red: unreadable: head governance / instrument-self-tests job 141405449033: in_progress has not concluded: an introduced red cannot be ruled out (fail closed)

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/closure.py select --files <the five files>
             `tests/closure.py` is in the tree at this head
  ok         tests/config_flow_steps.py
             `tests/config_flow_steps.py` is in the tree at this head
  ok         tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/run.sh
             `tests/run.sh` is in the tree at this head

FIGURES: 5 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/config_flow.py b/custom_components/heatpump_optimizer/config_flow.py
index 86a13816d9..b31a642bd3 100644
--- a/custom_components/heatpump_optimizer/config_flow.py
+++ b/custom_components/heatpump_optimizer/config_flow.py
@@ -1794,14 +1794,14 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     _F("comfort", CONF_COMFORT_TEMP_NIGHT, DEFAULT_COMFORT_TEMP_NIGHT, _number(COMFORT_TEMP_NIGHT_SELECTOR_MIN, COMFORT_TEMP_NIGHT_SELECTOR_MAX, 0.5, '°C', slider=True), required=True, group="schedule"),
     _F("comfort", CONF_DAY_START_HOUR, DEFAULT_DAY_START_HOUR, _number(0, 23, 1, slider=True), required=True, group="schedule"),
     _F("comfort", CONF_DAY_END_HOUR, DEFAULT_DAY_END_HOUR, _number(1, 24, 1, slider=True), required=True, group="schedule"),
-    _F("comfort", CONF_COMFORT_TEMP_DAY_WEEKEND, _Computed(lambda cur, hass: cur.get(CONF_COMFORT_TEMP_DAY, DEFAULT_COMFORT_TEMP_DAY)), _number(COMFORT_TEMP_DAY_SELECTOR_MIN, COMFORT_TEMP_DAY_SELECTOR_MAX, 0.5, '°C', slider=True), group="weekend"),
-    _F("comfort", CONF_COMFORT_TEMP_NIGHT_WEEKEND, _Computed(lambda cur, hass: cur.get(CONF_COMFORT_TEMP_NIGHT, DEFAULT_COMFORT_TEMP_NIGHT)), _number(COMFORT_TEMP_NIGHT_SELECTOR_MIN, COMFORT_TEMP_NIGHT_SELECTOR_MAX, 0.5, '°C', slider=True), group="weekend"),
-    _F("comfort", CONF_DAY_START_HOUR_WEEKEND, _Computed(lambda cur, hass: cur.get(CONF_DAY_START_HOUR, DEFAULT_DAY_START_HOUR)), _number(0, 23, 1, slider=True), group="weekend"),
-    _F("comfort", CONF_DAY_END_HOUR_WEEKEND, _Computed(lambda cur, hass: cur.get(CONF_DAY_END_HOUR, DEFAULT_DAY_END_HOUR)), _number(1, 24, 1, slider=True), group="weekend"),
-    _F("comfort", CONF_HOLIDAY_COMFORT_DAY, _Computed(lambda cur, hass: cur.get(CONF_COMFORT_TEMP_DAY, DEFAULT_COMFORT_TEMP_DAY)), _number(COMFORT_TEMP_DAY_SELECTOR_MIN, COMFORT_TEMP_DAY_SELECTOR_MAX, 0.5, '°C', slider=True), group="holiday"),
-    _F("comfort", CONF_HOLIDAY_COMFORT_NIGHT, _Computed(lambda cur, hass: cur.get(CONF_COMFORT_TEMP_NIGHT, DEFAULT_COMFORT_TEMP_NIGHT)), _number(COMFORT_TEMP_NIGHT_SELECTOR_MIN, COMFORT_TEMP_NIGHT_SELECTOR_MAX, 0.5, '°C', slider=True), group="holiday"),
-    _F("comfort", CONF_HOLIDAY_DAY_START_HOUR, _Computed(lambda cur, hass: cur.get(CONF_DAY_START_HOUR, DEFAULT_DAY_START_HOUR)), _number(0, 23, 1, slider=True), group="holiday"),
-    _F("comfort", CONF_HOLIDAY_DAY_END_HOUR, _Computed(lambda cur, hass: cur.get(CONF_DAY_END_HOUR, DEFAULT_DAY_END_HOUR)), _number(1, 24, 1, slider=True), group="holiday"),
+    _F("comfort", CONF_COMFORT_TEMP_DAY_WEEKEND, _Computed(lambda cur, hass: cur.get(CONF_COMFORT_TEMP_DAY_WEEKEND, cur.get(CONF_COMFORT_TEMP_DAY, DEFAULT_COMFORT_TEMP_DAY))), _number(COMFORT_TEMP_DAY_SELECTOR_MIN, COMFORT_TEMP_DAY_SELECTOR_MAX, 0.5, '°C', slider=True), group="weekend"),
+    _F("comfort", CONF_COMFORT_TEMP_NIGHT_WEEKEND, _Computed(lambda cur, hass: cur.get(CONF_COMFORT_TEMP_NIGHT_WEEKEND, cur.get(CONF_COMFORT_TEMP_NIGHT, DEFAULT_COMFORT_TEMP_NIGHT))), _number(COMFORT_TEMP_NIGHT_SELECTOR_MIN, COMFORT_TEMP_NIGHT_SELECTOR_MAX, 0.5, '°C', slider=True), group="weekend"),
+    _F("comfort", CONF_DAY_START_HOUR_WEEKEND, _Computed(lambda cur, hass: cur.get(CONF_DAY_START_HOUR_WEEKEND, cur.get(CONF_DAY_START_HOUR, DEFAULT_DAY_START_HOUR))), _number(0, 23, 1, slider=True), group="weekend"),
+    _F("comfort", CONF_DAY_END_HOUR_WEEKEND, _Computed(lambda cur, hass: cur.get(CONF_DAY_END_HOUR_WEEKEND, cur.get(CONF_DAY_END_HOUR, DEFAULT_DAY_END_HOUR))), _number(1, 24, 1, slider=True), group="weekend"),
+    _F("comfort", CONF_HOLIDAY_COMFORT_DAY, _Computed(lambda cur, hass: cur.get(CONF_HOLIDAY_COMFORT_DAY, cur.get(CONF_COMFORT_TEMP_DAY, DEFAULT_COMFORT_TEMP_DAY))), _number(COMFORT_TEMP_DAY_SELECTOR_MIN, COMFORT_TEMP_DAY_SELECTOR_MAX, 0.5, '°C', slider=True), group="holiday"),
+    _F("comfort", CONF_HOLIDAY_COMFORT_NIGHT, _Computed(lambda cur, hass: cur.get(CONF_HOLIDAY_COMFORT_NIGHT, cur.get(CONF_COMFORT_TEMP_NIGHT, DEFAULT_COMFORT_TEMP_NIGHT))), _number(COMFORT_TEMP_NIGHT_SELECTOR_MIN, COMFORT_TEMP_NIGHT_SELECTOR_MAX, 0.5, '°C', slider=True), group="holiday"),
+    _F("comfort", CONF_HOLIDAY_DAY_START_HOUR, _Computed(lambda cur, hass: cur.get(CONF_HOLIDAY_DAY_START_HOUR, cur.get(CONF_DAY_START_HOUR, DEFAULT_DAY_START_HOUR))), _number(0, 23, 1, slider=True), group="holiday"),
+    _F("comfort", CONF_HOLIDAY_DAY_END_HOUR, _Computed(lambda cur, hass: cur.get(CONF_HOLIDAY_DAY_END_HOUR, cur.get(CONF_DAY_END_HOUR, DEFAULT_DAY_END_HOUR))), _number(1, 24, 1, slider=True), group="holiday"),
     _F("comfort", CONF_MOLD_GUARD_ENABLED, DEFAULT_MOLD_GUARD_ENABLED, bool, group="mold"),
     _F("comfort", CONF_INDOOR_HUMIDITY_ENTITY, _STORED, _entity_of('sensor', 'humidity'), group="mold"),
     _F("comfort", CONF_THERMAL_BRIDGE_FRSI, DEFAULT_THERMAL_BRIDGE_FRSI, _number(0.3, 0.98, 0.01), group="mold"),
@@ -1940,7 +1940,7 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     _F("grid", CONF_PEAK_TARIFF_ENABLED, DEFAULT_PEAK_TARIFF_ENABLED, bool),
     _F("grid", CONF_PEAK_TARIFF_PRICE, DEFAULT_PEAK_TARIFF_PRICE, _number(0, 500, 1)),
     _F("grid", CONF_PEAK_TARIFF_COUNT, DEFAULT_PEAK_TARIFF_COUNT, _number(1, 10, 1, slider=True)),
-    _F("grid", CONF_PEAK_TARIFF_WINDOW, _Computed(lambda cur, hass: str(cur.get(CONF_PEAK_TARIFF_WINDOW, DEFAULT_PEAK_TARIFF_WINDOW))), _select(['15', '60'], 'peak_window')),
+    _F("grid", CONF_PEAK_TARIFF_WINDOW, _Computed(lambda cur, hass: grid_fee.peak_window_shown(cur)), _select(list(grid_fee.PEAK_WINDOW_OPTIONS), 'peak_window')),
     _F("grid", CONF_PEAK_TARIFF_MONTHS, DEFAULT_PEAK_TARIFF_MONTHS, selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.TEXT))),
     _F("grid", CONF_PEAK_TARIFF_HOURS, DEFAULT_PEAK_TARIFF_HOURS, selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.TEXT))),
     _F("grid", CONF_PEAK_TARIFF_WEEKDAYS_ONLY, DEFAULT_PEAK_TARIFF_WEEKDAYS_ONLY, bool),
diff --git a/custom_components/heatpump_optimizer/entry_config.py b/custom_components/heatpump_optimizer/entry_config.py
index 365ee8a8f8..64bee4e7d0 100644
--- a/custom_components/heatpump_optimizer/entry_config.py
+++ b/custom_components/heatpump_optimizer/entry_config.py
@@ -234,7 +234,9 @@ class EntryConfig(Mapping[str, Any]):
     peak_tariff_offpeak_factor: float = _key(const.DEFAULT_PEAK_TARIFF_OFFPEAK_FACTOR, finite_float)
     peak_tariff_peaks_averaged: float = _key(const.DEFAULT_PEAK_TARIFF_COUNT, finite_float)
     peak_tariff_price_per_kw: float = _key(const.DEFAULT_PEAK_TARIFF_PRICE, finite_float)
-    peak_tariff_window_minutes: float = _key(const.DEFAULT_PEAK_TARIFF_WINDOW, finite_float)
+    # Whole minutes, as the grid page's save stores it: a float here would be
+    # rendered by that page's select as text it does not offer.
+    peak_tariff_window_minutes: int = _key(const.DEFAULT_PEAK_TARIFF_WINDOW, _whole)
     price_risk_lambda: float = _key(const.DEFAULT_PRICE_RISK_LAMBDA, finite_float)
     price_weight: float = _key(const.DEFAULT_PRICE_WEIGHT, finite_float)
     pv_export_price: float = _key(const.DEFAULT_PV_EXPORT_PRICE, finite_float)
diff --git a/custom_components/heatpump_optimizer/grid_fee.py b/custom_components/heatpump_optimizer/grid_fee.py
index 5926bbed65..1120f9c180 100644
--- a/custom_components/heatpump_optimizer/grid_fee.py
+++ b/custom_components/heatpump_optimizer/grid_fee.py
@@ -32,7 +32,9 @@ only decides what it means.
 from __future__ import annotations
 
 import logging
+import math
 import re
+from collections.abc import Mapping
 from dataclasses import dataclass, field
 from datetime import datetime
 from typing import Any
@@ -52,6 +54,7 @@ from .const import (
     CONF_PEAK_TARIFF_WEEKDAYS_ONLY,
     CONF_PEAK_TARIFF_WINDOW,
     DEFAULT_PEAK_TARIFF_OFFPEAK_FACTOR,
+    DEFAULT_PEAK_TARIFF_WINDOW,
 )
 from .currency import money_scale
 from .dhw_schedule import (
@@ -94,6 +97,27 @@ MODE_RULES = "rules"
 MODE_ENTITY = "entity"
 MODES = (MODE_NONE, MODE_RULES, MODE_ENTITY)
 
+#: The peak-tariff measurement windows the grid page offers, minutes as text.
+PEAK_WINDOW_OPTIONS = ("15", "60")
+
+
+def peak_window_shown(current: Mapping[str, Any]) -> str:
+    """The stored measurement window as the option text the grid page offers.
+
+    The window is stored as whole minutes, but a migration from v10.1.3 to
+    v10.1.9 stored a float, which ``str`` renders as ``'60.0'``: no option,
+    so the page could not be saved untouched. Any stored whole number is shown
+    as its option; anything else shows the default.
+    """
+    stored = current.get(CONF_PEAK_TARIFF_WINDOW, DEFAULT_PEAK_TARIFF_WINDOW)
+    try:
+        minutes = float(stored)
+    except (TypeError, ValueError):
+        minutes = math.nan
+    shown = str(int(minutes)) if minutes.is_integer() else ""
+    return shown if shown in PEAK_WINDOW_OPTIONS else str(DEFAULT_PEAK_TARIFF_WINDOW)
+
+
 _MONTHS = {
     "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
     "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
diff --git a/dev/programme/delivery/3968.md b/dev/programme/delivery/3968.md
new file mode 100644
index 0000000000..4bd3e68820
--- /dev/null
+++ b/dev/programme/delivery/3968.md
@@ -0,0 +1 @@
+- [#3968](https://github.com/tvofi/heatpump_optimizer/pull/3968) — **open**, hotfix: Nightly grid window red on main; Comfort save keeps weekend and holiday values (R11-CLOSEOUT-CLEANUP)
diff --git a/tests/config_flow_steps.py b/tests/config_flow_steps.py
index 2cd2195e87..a829c1613f 100644
--- a/tests/config_flow_steps.py
+++ b/tests/config_flow_steps.py
@@ -6464,6 +6464,160 @@ async def nightly_a5_resubmits_fit_every_page():
     )
 
 
+async def _migrated_seed_entry():
+    """The nightly lane's seed entry as ``async_migrate_entry`` leaves it.
+
+    The seed is one config-entry version behind, so real Home Assistant runs
+    the migration and its ``number_repairs`` before the a5 walk. The sweep
+    above walks a fresh stub entry that no migration touched, which is how
+    the 11-23 grid red reached only the nightly lane.
+    """
+    import heatpump_optimizer as integration
+
+    seed = _nightly._seed_payload(thermometers=True)
+    hass = FakeHass()
+    entry = FakeEntry(
+        data=dict(seed["data"]), options=dict(seed["options"]),
+        entry_id="a5-migrated", unique_id=seed["unique_id"],
+    )
+    entry.version = seed["version"]
+    hass.config_entries.entries.append(entry)
+    before = {**seed["data"], **seed["options"]}
+    migrated = await integration.async_migrate_entry(hass, entry)
+    return hass, entry, before, migrated
+
+
+def _options_flow_over(hass, entry):
+    flow = config_flow.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry)
+    flow.hass = hass
+    return flow
+
+
+async def nightly_a5_after_migration_fits_every_page():
+    """The nightly seed after its migration: every page takes its untouched
+    resubmit, and the grid page's peak-window select shows one of its options.
+
+    ``number_repairs`` stored the seed's text window ``'60'`` as ``60.0``,
+    which the select (options ``'15'``/``'60'``) rendered as ``'60.0'`` and
+    refused: the Grid page could not be saved untouched (nightly
+    ``a5:pages_ok`` ``grid:InvalidData``, red from 2026-11-23, v10.1.3 on).
+    """
+    R.section("options: the nightly seed after migration saves every page untouched")
+    window = const.CONF_PEAK_TARIFF_WINDOW
+    hass, entry, before, migrated = await _migrated_seed_entry()
+    current = {**dict(entry.data), **dict(entry.options)}
+    R.check(
+        "precondition: the seed stores the window as text and the migration rewrites it",
+        migrated is True and isinstance(before.get(window), str) and current.get(window) != before.get(window),
+        f"migrated={migrated}; stored {before.get(window)!r} -> {current.get(window)!r}",
+    )
+    R.check(
+        "the migration stores the window as the whole number the grid page's save stores",
+        type(current.get(window)) is int and current.get(window) == config_flow._peak_window_as_int(
+            {window: before.get(window)}, {})[window],
+        f"stored {current.get(window)!r}",
+    )
+    shown_pages = []
+    for page in config_flow._OPTION_PAGES:
+        shown_pages.append(
+            (page.step, await getattr(_options_flow_over(hass, entry), f"async_step_{page.step}")(None)))
+    read, refused = _a5_refusals(shown_pages, current)
+    forms = sum(shown.get("type") == "form" for _, shown in shown_pages)
+    R.check(
+        "every options page's shown schema accepts the a5 resubmit of the migrated entry",
+        not refused and read == forms and read >= 20,
+        f"refused {refused[:4]}; read {read} of {forms} form page(s)",
+    )
+    flow = _options_flow_over(hass, entry)
+    await flow.async_step_grid(None)
+    saved = await flow.async_step_grid(_nightly.option_resubmit("grid", current))
+    # The save's own output, never the entry: this flow returns the options it
+    # would store and leaves the write to the manager.
+    after = dict(saved.get("data") or {})
+    R.check(
+        "the migrated entry's untouched grid save stores the window as it was, type included",
+        saved.get("type") == "create_entry" and window in after
+        and repr(after.get(window)) == repr(current.get(window)),
+        f"result {saved.get('type')}; window {current.get(window)!r} -> {after.get(window, '<absent>')!r}",
+    )
+    # v10.1.3 to v10.1.9 persisted the repaired float; those installs migrate
+    # no further, so the page itself must render the stored number as an option.
+    for stored in (60.0, 15.0, 60, "15", 45, float("nan"), True, None):
+        options = {} if stored is None else {window: stored}
+        flow, held, _ = fresh_options(options, entry_id="a5-window")
+        shown = await flow.async_step_grid(None)
+        try:
+            shown["data_schema"]({const.CONF_AFTER_SAVE: const.AFTER_SAVE_CLOSE})
+            fits = None
+        except vol.Invalid as err:
+            fits = str(err)
+        R.check(
+            f"a stored window {stored!r} shows a grid page whose untouched submit is accepted",
+            fits is None,
+            f"refused: {fits}",
+        )
+    # Null control, through the same schema read: a window the select does
+    # not offer, posted explicitly, is refused -- the read can refuse.
+    flow, _, _ = fresh_options({window: 60.0}, entry_id="a5-window-null")
+    shown = await flow.async_step_grid(None)
+    try:
+        shown["data_schema"]({window: "60.0", const.CONF_AFTER_SAVE: const.AFTER_SAVE_CLOSE})
+        null_refused = False
+    except vol.Invalid:
+        null_refused = True
+    R.check(
+        "null control: the grid schema refuses a posted window that is not one of its options",
+        null_refused,
+        "accepted '60.0'",
+    )
+
+
+async def comfort_stored_weekend_survives_untouched_save():
+    """A stored weekend or holiday value is what the Comfort page shows and saves.
+
+    Each of these rows shows a value computed from its weekday key. Before this
+    fix the row computed it even when its own key was stored, so an untouched
+    Save replaced a stored weekend 20.5 with the weekday's 21.0.
+    """
+    R.section("options: a stored weekend or holiday value survives an untouched Comfort save")
+    c = const
+    stored = {
+        c.CONF_COMFORT_TEMP_DAY_WEEKEND: 20.5, c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 20.0,
+        c.CONF_DAY_START_HOUR_WEEKEND: 9, c.CONF_DAY_END_HOUR_WEEKEND: 23,
+        c.CONF_HOLIDAY_COMFORT_DAY: 22.0, c.CONF_HOLIDAY_COMFORT_NIGHT: 20.0,
+        c.CONF_HOLIDAY_DAY_START_HOUR: 8, c.CONF_HOLIDAY_DAY_END_HOUR: 21,
+    }
+    weekday = {c.CONF_COMFORT_TEMP_DAY: 21.0, c.CONF_COMFORT_TEMP_NIGHT: 19.5,
+               c.CONF_DAY_START_HOUR: 7, c.CONF_DAY_END_HOUR: 22}
+    flow, _, _ = fresh_options({**weekday, **stored}, entry_id="comfort-weekend")
+    shown = await flow.async_step_comfort(None)
+    shows = {k: schema_default(shown, k) for k in stored}
+    saved = await flow.async_step_comfort(
+        {**_untouched_post(shown["data_schema"]), c.CONF_AFTER_SAVE: c.AFTER_SAVE_CLOSE})
+    after = dict(saved.get("data") or {})
+    moved = {k: (v, shows[k], after.get(k, "<absent>")) for k, v in stored.items()
+             if shows[k] != v or after.get(k) != v}
+    R.check(
+        "the Comfort page shows each stored weekend and holiday value, and an untouched save keeps it",
+        saved.get("type") == "create_entry" and not moved,
+        f"result {saved.get('type')} {saved.get('errors')}; (stored, shown, saved) {moved}",
+    )
+    # Null control, same read: an unstored weekend row still shows the weekday
+    # value and the save drops it as unstored, so the read tells the two apart.
+    flow, _, _ = fresh_options(dict(weekday), entry_id="comfort-weekday-only")
+    shown = await flow.async_step_comfort(None)
+    saved = await flow.async_step_comfort(
+        {**_untouched_post(shown["data_schema"]), c.CONF_AFTER_SAVE: c.AFTER_SAVE_CLOSE})
+    after = dict(saved.get("data") or {})
+    weekend_shown = schema_default(shown, c.CONF_COMFORT_TEMP_DAY_WEEKEND)
+    R.check(
+        "null control: an unstored weekend row shows the weekday value and the save stores none",
+        saved.get("type") == "create_entry" and weekend_shown == 21.0
+        and not any(k in after for k in stored),
+        f"shown {weekend_shown!r}; stored {sorted(k for k in stored if k in after)}",
+    )
+
+
 # ---------------------------------------------------------------------------
 # #1067 W1067-G7: the Modbus pre-fill page. One step answered three times:
 # the prefix, then the suggestions to edit, then the save. The entity ids are
@@ -8785,6 +8939,8 @@ async def main() -> int:
     await absent_fallbacks_are_proven()
     await untouched_option_pages_do_not_reload()
     await nightly_a5_resubmits_fit_every_page()
+    await nightly_a5_after_migration_fits_every_page()
+    await comfort_stored_weekend_survives_untouched_save()
     await options_modbus_prefill()
     await options_device_prefill()
     await config_flow_quick_setup()
diff --git a/tests/nightly_ha.py b/tests/nightly_ha.py
index 0d860f9dfb..a156b1d573 100644
--- a/tests/nightly_ha.py
+++ b/tests/nightly_ha.py
@@ -1256,6 +1256,12 @@ def option_resubmit(step: str, current: dict) -> dict:
         value = current.get(row.key)
         if value is None:
             continue
+        if isinstance(row.default, cf._Computed):
+            # The frontend posts what the form shows, in the widget's own
+            # shape. The peak-window select shows the stored whole number 60
+            # as the option text '60', and real Home Assistant validates that
+            # text, never the stored int.
+            value = row.default.of(current, None)
         if row.group:
             nested[row.group][row.key] = value
         else:

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
