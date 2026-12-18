# Review packet #4341
head: 6bde7428e9d11b084e009c266ccc202686d7aed8
base: 88962284d8fda02333bde8b3f56a22a9222710ce

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=154983643332 success
arch-score / arch-score id=154982548007 success
budget-raise-gate / budget-raise-gate id=154982548094 success
cancel-superseded id=154981885988 success
codeql / Analyze (actions) id=154982547947 success
codeql / Analyze (javascript-typescript) id=154982547954 success
codeql / Analyze (python) id=154982548011 success
gate id=155033635944 success
governance / env-matrix id=154982547996 success
governance / instrument-self-tests id=154982548036 success
governance / policy-docs id=154982548000 success
governance / record id=154982551028 skipped
governance / wave-script id=154982547911 success
hassfest / hassfest id=154982547851 success
kernel-points id=154982549884 skipped
pr-contract / pr-contract id=155032251899 success
prelude id=154981886279 success
sweep-self id=155034476583 success
tests / arch-instrument id=154984325250 success
tests / briefs id=154982547919 success
tests / browser id=154984325803 success
tests / ci-ratchet id=155032252940 skipped
tests / claims-autofix id=155000985812 skipped
tests / closure-scope id=154982548052 success
tests / closures id=154984325171 success
tests / closures-autofix id=155032252899 skipped
tests / coverage id=154984325164 success
tests / coverage-ratchet id=155019184615 success
tests / fast (3.14, 1/4) id=154984325375 success
tests / fast (3.14, 2/4) id=154984325350 success
tests / fast (3.14, 3/4) id=154984325212 success
tests / fast (3.14, 4/4) id=154984325251 success
tests / graders-head-copy id=155019184659 success
tests / lane-proofs id=155019184628 success
tests / mutation id=154982547922 success
tests / mutation-autofix id=155021606843 skipped
tests / mutation-pins id=155021606720 skipped
tests / nightly-ha id=154984326873 skipped
tests / nightly-status id=154982547978 failure
tests / replay id=154984325456 success
tests / typing id=154984325139 success
validate / validate-hacs id=154982547952 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4341's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item b95dc5a8: dismissed:an owner-install capture no seat can run; the card renders both outcomes, each pinned by fixture, so neither outcome changes the build
NOTE body item 0278f13d: dismissed:the design (§6) already routes docs-verify after this group
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/structure.py --record
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff origin/main
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/manual_plan.py
             `tools/audit/seat/cloud-setup.sh` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/manual_plan.py
             `tests/manual_plan.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/features_surface.py
             `tests/features_surface.py` is in the tree at this head
  ok         node tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         node tests/card_browser.mjs
             `tests/card_browser.mjs` is in the tree at this head
  ok         tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         python3 tools/audit/enumerate.py d12-cells
             `tools/audit/enumerate.py` is in the tree at this head

FIGURES: 12 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_first_refresh_light.RETURN_DEL.14d4d0b1.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_first_refresh_light.RETURN_DEL.14d4d0b1.json
new file mode 100644
index 0000000000..3b14a21272
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_first_refresh_light.RETURN_DEL.14d4d0b1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_first_refresh_light RETURN_DEL 14d4d0b1",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "            return solve_gate.mark_first_solve_pending(payload, self.update_interval)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_first_refresh_light.RETURN_DEL.fd0988d6.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_first_refresh_light.RETURN_DEL.fd0988d6.json
deleted file mode 100644
index 1b9d963477..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_first_refresh_light.RETURN_DEL.fd0988d6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_first_refresh_light RETURN_DEL fd0988d6",
-  "killed_by": "tests/features.py",
-  "old": "            return payload",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/solve_gate.py/mark_first_solve_pending.RETURN_DEL.cda77299.json b/tests/mutation_ledger/killed_by/solve_gate.py/mark_first_solve_pending.RETURN_DEL.cda77299.json
new file mode 100644
index 0000000000..c9c062a161
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/solve_gate.py/mark_first_solve_pending.RETURN_DEL.cda77299.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/solve_gate.py:mark_first_solve_pending RETURN_DEL cda77299",
+  "killed_by": "tests/manual_plan.py",
+  "old": "    return {**payload, \"first_solve_pending_since\": datetime.now(UTC), \"first_solve_pending_bound_s\": bound.total_seconds() if bound else 0.0}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 4dd687308b..3a9f2a1c42 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -5977,21 +5977,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # below, because on the inline path it is the CALLER's task (#533).
         self._refresh_task = asyncio.current_task()
         try:
-            await self._update_current_state()
-
-            # Raises UpdateFailed once no published price covers now -- see _fetch_tibber_prices.
-            await self._fetch_tibber_prices()
-
-            await self._fetch_weather_forecast()
-
-            # Refresh Open-Meteo irradiance, if that is the selected source.
-            # Deliberately after the weather fetch: it overrides whatever
-            # irradiance the weather entity did or did not supply.
-            await self._fetch_solar_forecast()
-
-            # Fold any newly complete price day into the learned diurnal shape,
-            # which is what fills the horizon past the published data.
-            await self._async_learn_price_shape()
+            await self._async_read_inputs()
 
             if self._mode in (MODE_AUTO, MODE_ECONOMY):
                 solve_gate.gate_for(self).reason = await self.async_run_optimization()
@@ -6072,6 +6058,19 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         if not solve_gate.absorb_request(solve_gate.gate_for(self), self._refresh_task is not None):
             await super().async_request_refresh()
 
+    async def _async_read_inputs(self) -> None:
+        """Every refresh's reads, in order: sensors, prices, weather, irradiance, price shape."""
+        await self._update_current_state()
+        # Raises UpdateFailed once no published price covers now -- see _fetch_tibber_prices.
+        await self._fetch_tibber_prices()
+        await self._fetch_weather_forecast()
+        # Open-Meteo irradiance, if selected. Deliberately after the weather
+        # fetch: it overrides whatever irradiance the weather entity supplied.
+        await self._fetch_solar_forecast()
+        # Fold any newly complete price day into the learned diurnal shape,
+        # which is what fills the horizon past the published data.
+        await self._async_learn_price_shape()
+
     async def _async_first_refresh_light(self) -> Payload:
         """The setup-time refresh: publish something valid without solving.
 
@@ -6084,7 +6083,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
           away override than the restored one: the reload cancelled that solve.
         * Otherwise the cheap reads run (sensors, prices, weather) and the payload
           is built without a plan, so the solve's dependents (actuation, accuracy
-          pairing, drift heartbeat) wait for the background refresh.
+          pairing, drift heartbeat) wait for the background refresh. It carries
+          the first-solve marker, bounded by one update interval (``solve_gate``).
         """
         handover, self._reload_handover = self._reload_handover, None
         await boost.session_restored(self)
@@ -6096,18 +6096,14 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             return _republish_handover_ages(self, handover)
 
         try:
-            await self._update_current_state()
-            await self._fetch_tibber_prices()
-            await self._fetch_weather_forecast()
-            await self._fetch_solar_forecast()
-            await self._async_learn_price_shape()
+            await self._async_read_inputs()
             _LOGGER.debug(
                 "First refresh completed without a solve; the real solve "
                 "follows in the background"
             )
             payload = self._build_data_dict()
             log_held(self.entry, _UPDATE_FAILED, False)
-            return payload
+            return solve_gate.mark_first_solve_pending(payload, self.update_interval)
         except (UpdateFailed, ConfigEntryAuthFailed):
             # #216, same as _async_update_data's wrapper: this path also
             # runs _fetch_tibber_prices, whose latch has already logged the
diff --git a/custom_components/heatpump_optimizer/payload.py b/custom_components/heatpump_optimizer/payload.py
index ca135499e8..133bf13ae8 100644
--- a/custom_components/heatpump_optimizer/payload.py
+++ b/custom_components/heatpump_optimizer/payload.py
@@ -821,6 +821,9 @@ class AssemblerSlice(TypedDict, total=False):
     # where not estimable (``wood_fuel.wood_fuel_price``); absent without wood.
     wood_fuel_sek_per_kwh: NotRequired[float | None]
     manual_plan: ManualPlan
+    # Only on the setup-time refresh's payload (``solve_gate.mark_first_solve_pending``).
+    first_solve_pending_since: NotRequired[datetime]
+    first_solve_pending_bound_s: NotRequired[float]
 
 
 class PlanSettingsView(TypedDict, total=False):
diff --git a/custom_components/heatpump_optimizer/sensor.py b/custom_components/heatpump_optimizer/sensor.py
index b8d2021e5e..bb29bb3e59 100644
--- a/custom_components/heatpump_optimizer/sensor.py
+++ b/custom_components/heatpump_optimizer/sensor.py
@@ -22,7 +22,7 @@ from homeassistant.helpers.dispatcher import async_dispatcher_connect
 from homeassistant.helpers.entity import EntityCategory
 from homeassistant.helpers.entity_platform import AddEntitiesCallback
 
-from . import duty_ledger, duty_switch, hybrid_source, narrative, pump_arbiter, room_history, room_record
+from . import duty_ledger, duty_switch, hybrid_source, narrative, pump_arbiter, room_history, room_record, solve_gate
 from . import topology
 from .accuracy import COP_ESTIMATED, COP_NOT_MEASURABLE, COP_REFUSED_LEARNING_OFF
 from .const import (
@@ -1505,6 +1505,15 @@ def _next_slot_start(plan: dict[str, Any], slots: list[Any]) -> str | None:
     return slots[1 if opens else 0].get("start") if len(slots) > opens else None
 
 
+#: Projection, not history: what the CURRENT plan is expected to use and cost
+#: over the horizon, so the plan sensors and the lifetime accumulators (DHW Cost
+#: (lifetime) and friends) cannot be read as one number with two magnitudes.
+_PROJECTION = (
+    "planned for the optimization horizon ahead; recomputed on "
+    "every replan. Not a measurement and not accumulated."
+)
+
+
 class _PlanSensorBase(HeatPumpOptimizerSensorBase):
     """Shared behaviour for the two full-horizon plan sensors.
 
@@ -1612,14 +1621,13 @@ class _PlanSensorBase(HeatPumpOptimizerSensorBase):
                 # The projection statement rides the empty path too: the
                 # period question is about what the numbers MEAN, and it has
                 # the same answer before the first plan as after it.
-                "projection": (
-                    "planned for the optimization horizon ahead; recomputed "
-                    "on every replan. Not a measurement and not accumulated."
-                ),
+                "projection": _PROJECTION,
                 "horizon_hours": float(
                     (self._data()).get("horizon_hours", 24.0)
                 ),
                 "wood_fuel": (self._data()).get("wood_fuel"),
+                # The card's "calculating the first plan", only while the payload carries it.
+                **{key: v for key in solve_gate.FIRST_SOLVE_PENDING_KEYS if (v := self._data().get(key)) is not None},
             }
         slots = plan.get("slots", [])
         next_slot = _next_slot_start(plan, slots)
@@ -1637,15 +1645,7 @@ class _PlanSensorBase(HeatPumpOptimizerSensorBase):
             "forecast": plan.get("forecast", []),
             "slots": slots,
             "slot_count": len(slots),
-            # Projection, not history: these are what the CURRENT plan is
-            # expected to use and cost over the horizon, recomputed on every
-            # replan. Stated so the plan sensors and the lifetime
-            # accumulators (DHW Cost (lifetime) and friends) cannot be
-            # read as the same number with different magnitudes.
-            "projection": (
-                "planned for the optimization horizon ahead; recomputed on "
-                "every replan. Not a measurement and not accumulated."
-            ),
+            "projection": _PROJECTION,
             "horizon_hours": float((self._data()).get("horizon_hours", 24.0)),
             "total_energy_kwh": plan.get("total_energy_kwh", 0.0),
             "total_cost": plan.get("total_cost", 0.0),
diff --git a/custom_components/heatpump_optimizer/solve_gate.py b/custom_components/heatpump_optimizer/solve_gate.py
index 83cb44d1dd..b8401e394e 100644
--- a/custom_components/heatpump_optimizer/solve_gate.py
+++ b/custom_components/heatpump_optimizer/solve_gate.py
@@ -29,6 +29,11 @@ ordinary request, which trails what runs (N-solve-recompute).
 
 THE RUN-NOW PATH. The Optimize Now button and the ``run_optimization``
 action are one refresh, fetch to publish (D17-s3-01): ``async_optimize_now``.
+
+THE FIRST SOLVE. The setup-time refresh publishes without solving; its payload
+says so, with the instant and the bound past which the card stops reading it
+as "calculating the first plan". A full cycle builds a fresh payload without
+it, so nothing latches.
 """
 from __future__ import annotations
 
@@ -36,10 +41,12 @@ import asyncio
 from collections.abc import AsyncIterator, Mapping
 from contextlib import asynccontextmanager
 from dataclasses import dataclass, field
+from datetime import UTC, datetime, timedelta
 from typing import Any
 from weakref import WeakKeyDictionary
 
 from .const import DOMAIN, MODE_AUTO, MODE_ECONOMY
+from .payload import Payload
 
 #: ``hass.data`` key, set when Home Assistant stops: a solve the reap breaks is
 #: neither a worker fault nor a solve failure (D1-s1-01).
@@ -72,6 +79,14 @@ class SolveGate:
 
 _GATES: WeakKeyDictionary[Any, SolveGate] = WeakKeyDictionary()
 
+#: The two payload keys :func:`mark_first_solve_pending` adds, read by the plan sensors.
+FIRST_SOLVE_PENDING_KEYS = ("first_solve_pending_since", "first_solve_pending_bound_s")
+
+
+def mark_first_solve_pending(payload: Payload, bound: timedelta | None) -> Payload:
+    """``payload`` plus the first-solve marker: due since now, for at most ``bound`` (none: a zero bound, which holds for nothing)."""
+    return {**payload, "first_solve_pending_since": datetime.now(UTC), "first_solve_pending_bound_s": bound.total_seconds() if bound else 0.0}
+
 
 def gate_for(owner: Any) -> SolveGate:
     """``owner``'s gate, created on first use."""
diff --git a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
index 9f370586d5..9c923f9a5f 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -860,6 +860,11 @@ const STRINGS = {
     "errors.diag_space": "Space heating",
     "errors.diag_dhw": "DHW",
     "errors.no_plan_data": "No plan data available yet.",
+    "startup.ha_starting": "Home Assistant is starting…",
+    "startup.first_solve": "Calculating the first plan…",
+    "startup.pill_planning": "Planning…",
+    "startup.pill_planning_title": "The first plan is being calculated; it normally lands within one optimization interval.",
+    "startup.page_waiting": "Waiting for the first plan.",
     "errors.diag_not_found":
       "{label}: no entity found. Looked for <code>{id}</code>. Check the " +
       "entity id in Developer Tools &gt; States and set " +
@@ -1825,6 +1830,11 @@ const STRINGS = {
     "errors.diag_space": "Uppvärmning",
     "errors.diag_dhw": "Varmvatten",
     "errors.no_plan_data": "Ingen plandata tillgänglig ännu.",
+    "startup.ha_starting": "Home Assistant startar…",
+    "startup.first_solve": "Beräknar den första planen…",
+    "startup.pill_planning": "Planerar…",
+    "startup.pill_planning_title": "Den första planen beräknas; den kommer normalt inom ett optimeringsintervall.",
+    "startup.page_waiting": "Väntar på den första planen.",
     "errors.diag_not_found":
       "{label}: ingen entitet hittades. Letade efter <code>{id}</code>. " +
       "Kontrollera entitets-id:t under Utvecklarverktyg &gt; Tillstånd " +
@@ -2650,6 +2660,11 @@ const STRINGS = {
     "errors.diag_space": "Raumheizung",
     "errors.diag_dhw": "Warmwasser",
     "errors.no_plan_data": "Noch keine Plandaten verfügbar.",
+    "startup.ha_starting": "Home Assistant startet…",
+    "startup.first_solve": "Der erste Plan wird berechnet…",
+    "startup.pill_planning": "Plane…",
+    "startup.pill_planning_title": "Der erste Plan wird berechnet; er liegt normalerweise innerhalb eines Optimierungsintervalls vor.",
+    "startup.page_waiting": "Warte auf den ersten Plan.",
     "errors.diag_not_found": "{label}: keine Entität gefunden. Gesucht wurde <code>{id}</code>. Prüfe die Entitäts-ID unter Entwicklerwerkzeuge &gt; Zustände und setze <code>{kind}_entity</code> in der Kartenkonfiguration.",
     "errors.diag_unavailable": "{label}: <code>{id}</code> ist {state}.",
     "errors.diag_no_forecast": "{label}: <code>{id}</code> hat noch kein Prognose-Attribut. Es erscheint nach dem ersten Optimierungslauf.",
@@ -3414,6 +3429,11 @@ const STRINGS = {
     "errors.diag_space": "Tilojen lämmitys",
     "errors.diag_dhw": "Käyttövesi",
     "errors.no_plan_data": "Suunnitelmatietoja ei ole vielä saatavilla.",
+    "startup.ha_starting": "Home Assistant käynnistyy…",
+    "startup.first_solve": "Lasketaan ensimmäistä suunnitelmaa…",
+    "startup.pill_planning": "Suunnitellaan…",
+    "startup.pill_planning_title": "Ensimmäistä suunnitelmaa lasketaan; se valmistuu yleensä yhden optimointivälin kuluessa.",
+    "startup.page_waiting": "Odotetaan ensimmäistä suunnitelmaa.",
     "errors.diag_not_found": "{label}: entiteettiä ei löytynyt. Etsittiin tunnusta <code>{id}</code>. Tarkista entiteetin tunnus kohdassa Kehittäjätyökalut &gt; Tilat ja aseta <code>{kind}_entity</code> kortin asetuksissa.",
     "errors.diag_unavailable": "{label}: <code>{id}</code> on {state}.",
     "errors.diag_no_forecast": "{label}: kohteella <code>{id}</code> ei ole vielä forecast-attribuuttia. Se ilmestyy ensimmäisen optimointiajon jälkeen.",
@@ -4171,6 +4191,11 @@ const STRINGS = {
     "errors.diag_space": "Romoppvarming",
     "errors.diag_dhw": "Varmtvann",
     "errors.no_plan_data": "Ingen plandata tilgjengelig ennå.",
+    "startup.ha_starting": "Home Assistant starter…",
+    "startup.first_solve": "Beregner den første planen…",
+    "startup.pill_planning": "Planlegger…",
+    "startup.pill_planning_title": "Den første planen beregnes; den kommer normalt innen ett optimeringsintervall.",
+    "startup.page_waiting": "Venter på den første planen.",
     "errors.diag_not_found": "{label}: ingen entitet funnet. Lette etter <code>{id}</code>. Sjekk entitets-ID-en under Utviklerverktøy &gt; Tilstander og sett <code>{kind}_entity</code> i kortets konfigurasjon.",
     "errors.diag_unavailable": "{label}: <code>{id}</code> er {state}.",
     "errors.diag_no_forecast": "{label}: <code>{id}</code> har ingen forecast-attributt ennå. Den vises etter den første optimaliseringskjøringen.",
@@ -4928,6 +4953,11 @@ const STRINGS = {
     "errors.diag_space": "Rumopvarmning",
     "errors.diag_dhw": "Varmt brugsvand",
     "errors.no_plan_data": "Der er endnu ingen plandata.",
+    "startup.ha_starting": "Home Assistant starter…",
+    "startup.first_solve": "Beregner den første plan…",
+    "startup.pill_planning": "Planlægger…",
+    "startup.pill_planning_title": "Den første plan beregnes; den kommer normalt inden for ét optimeringsinterval.",
+    "startup.page_waiting": "Venter på den første plan.",
     "errors.diag_not_found": "{label}: ingen entitet fundet. Ledte efter <code>{id}</code>. Tjek entitets-id'et under Udviklerværktøjer &gt; Tilstande, og angiv <code>{kind}_entity</code> i kortets konfiguration.",
     "errors.diag_unavailable": "{label}: <code>{id}</code> er {state}.",
     "errors.diag_no_forecast": "{label}: <code>{id}</code> har endnu ingen prognoseattribut. Den vises efter den første optimeringskørsel.",
@@ -9442,6 +9472,47 @@ function bandRow(s, t, unit) {
 // they publish, and the memos that make asking cheap. Reads `host.hass` and
 // `host.config` and nothing else on the host; owns no DOM and renders
 // nothing. The first collaborator out of the god class (PR 1 of #136).
+/** Where the card is in start-up, from the space plan sensor alone: "first_solve"
+ * (setup done, the first plan due within the marker's bound), "ha_starting"
+ * (Home Assistant itself is not running yet) or null (today's output). Every
+ * doubt is null. `host` is the PlanSource. */
+function startupPhase(host) {
+  const st = host.stateOf(host.resolveEntity("space"));
+  if (st && st.state === "no plan") {
+    const a = st.attributes || {};
+    const since = typeof a.first_solve_pending_since === "string" ? Date.parse(a.first_solve_pending_since) : NaN;
+    const bound = a.first_solve_pending_bound_s;
+    return Number.isFinite(since) && finiteNum(bound)
+      && Math.abs(Date.now() - since) < bound * 1000 ? "first_solve" : null;
+  }
+  const core = host.hass && host.hass.config && host.hass.config.state;
+  return (!st || (st.attributes && st.attributes.restored === true))
+    && (core === "NOT_RUNNING" || core === "STARTING") ? "ha_starting" : null;
+}
+
+/** `L(key)`, or the "waiting for the first plan" line while the first solve is due. */
+function startupText(plan, key) {
+  return L(startupPhase(plan) === "first_solve" ? "startup.page_waiting" : key);
+}
+
+/** The instant the first-solve marker stops holding, or null. */
+function startupDeadline(host) {
+  if (startupPhase(host) !== "first_solve") return null;
+  const a = host.stateOf(host.resolveEntity("space")).attributes;
+  return Date.parse(a.first_solve_pending_since) + a.first_solve_pending_bound_s * 1000;
+}
+
+/** In the first-solve phase, one re-render at the marker's bound, so the text
+ * falls back to today's without any state change. Re-armed on every hass. */
+function armStartupTimer(card) {
+  clearTimeout(card._startupTimer);
+  card._startupTimer = null;
+  const at = card.plan && card._hass && card._config ? startupDeadline(card.plan) : null;
+  if (at !== null) {
+    card._startupTimer = setTimeout(() => card._maybeRender(false), Math.max(0, at - Date.now()) + 1);
+  }
+}
+
 class PlanSource {
   constructor(host) {
     this.host = host;
@@ -9782,6 +9853,14 @@ class PlanSource {
    * kind. One owner, because the two call sites used to spell the same three
    * lines twice (ARCH2-s5 C4). */
   noPlanHtml() {
+    const phase = startupPhase(this);
+    if (phase) {
+      const dhw = this.stateOf(this.resolveEntity("dhw"));
+      const hideDhw = phase === "ha_starting"
+        && (!dhw || (dhw.attributes && dhw.attributes.restored === true));
+      return `<div class="empty">${L(`startup.${phase}`)}${hideDhw ? "" : `<br>
+      ${this.diagnose("dhw")}`}</div>`;
+    }
     return `<div class="empty">${L("errors.no_plan_data")}<br>
       ${this.diagnose("space")}<br>
       ${this.diagnose("dhw")}</div>`;
@@ -12922,6 +13001,10 @@ function statusPill(plan, now) {
   const plans = [space, dhw].filter(Boolean);
   if (!plans.length) return null;
   if (plans.every((st) => st.state === "no plan")) {
+    if (startupPhase(plan) === "first_solve") {
+      return { key: "planning", tone: "idle", text: L("startup.pill_planning"),
+        title: L("startup.pill_planning_title") };
+    }
     return { key: "fallback", tone: "crit", text: L("status.fallback"),
       title: L("status.fallback_title") };
   }
@@ -13470,7 +13553,7 @@ function advisorRowHtml(host, row) {
   if (row.status !== "ready") {
     const text = row.status === "waiting"
       ? L("advisor.waiting", { reason: row.reason })
-      : L("advisor.unavailable");
+      : startupText(host.plan, "advisor.unavailable");
     return `<div class="fact-inbox-row fact-${row.status}"><span class="fact-text">${esc(text)}</span></div>`;
   }
   const value = row.value === null ? L("advisor.no_value")
@@ -13531,7 +13614,7 @@ function advisorInboxHtml(host) {
   return `<div class="fact-head"><span class="fact-title">${esc(L("advisor.inbox_heading"))}</span></div>
     ${(rows.length ? rows.map((r) => advisorRowHtml(host, r)).join("")
       : feedback.length ? ""
-        : `<div class="empty">${esc(L("advisor.inbox_empty"))}</div>`)
+        : `<div class="empty">${esc(startupText(host.plan, "advisor.inbox_empty"))}</div>`)
       + (feedback.length ? feedbackRowHtml(feedback) : "")}
     <div class="fact-head"><span class="fact-title">${esc(L("advisor.optin_heading"))}</span></div>
     ${optIn}`;
@@ -13739,7 +13822,11 @@ function healthInputsHtml(plan) {
 
 function healthPlanHtml(plan) {
   const age = planAge(plan, Date.now());
-  if (!age) return "";
+  if (!age) {
+    return startupPhase(plan) === "first_solve"
+      ? `<h3 class="health-h">${esc(L("health.plan"))}</h3><div class="health-plan">${healthRow("", L("startup.page_waiting"), "", "")}</div>`
+      : "";
+  }
   const next = plan.statEntity("_next_optimization");
   const due = next ? (Date.parse(next.state) - Date.now()) / 60000 : NaN;
   const steps = plan.forecast(plan.resolveEntity("space")) || plan.forecast(plan.resolveEntity("dhw"));
@@ -13792,7 +13879,8 @@ function healthWaitingWhy(plan, id) {
 
 function healthLearningHtml(plan) {
   const rows = HEALTH_WAITING.filter(([, sfx]) => healthWaiting(plan.statEntity(sfx)))
-    .map(([id]) => healthRow("", L(`health.learn_${id}`), healthWaitingWhy(plan, id), ""));
+    .map(([id]) => healthRow("", L(`health.learn_${id}`),
+      startupPhase(plan) === "first_solve" ? L("startup.page_waiting") : healthWaitingWhy(plan, id), ""));
   return rows.length ? `<div class="health-learning"><h3 class="health-h">${esc(L("health.learning"))}</h3>${rows.join("")}</div>` : "";
 }
 
@@ -14259,7 +14347,7 @@ function advisorPageHtml(host) {
     // sensor is configured. Same shape as the savings page's empty copy
     // -- a page that explains itself rather than drawing an empty table.
     return `<div class="setup-page advisor-page">${inbox}<div class="empty">
-      ${esc(L("advisor.empty"))}</div>
+      ${esc(startupText(host.plan, "advisor.empty"))}</div>
       <div class="setup-result" role="status"></div></div>`;
   }
   const spread = (row) => {
@@ -18930,6 +19018,7 @@ class HeatpumpOptimizerCard extends HTMLElement {
       Promise.resolve(hass.loadBackendTranslation("exceptions", "heatpump_optimizer"))
         .catch(() => {});
     }
+    armStartupTimer(this);
     this._maybeRender(false);
   }
 
@@ -19061,6 +19150,8 @@ class HeatpumpOptimizerCard extends HTMLElement {
   }
 
   disconnectedCallback() {
+    clearTimeout(this._startupTimer);
+    this._startupTimer = null;
     // Nothing of this card may outlive it on the document.
     this._teardown();
     // A slot drag or a pan in flight parked handlers on `window`, and the
@@ -19124,6 +19215,8 @@ class HeatpumpOptimizerCard extends HTMLElement {
       // plan data changing, so both belong in the signature.
       ACTIVE_LANG,
       this.plan.currency(),
+      startupPhase(this.plan),
+      this._hass && this._hass.config ? this._hass.config.state : "-",
       // The headline reads its own sensors; leaving them out would freeze
       // the row at whatever the first render saw. The tile row reads the
       // indoor sensor and the clock, and the pill the clock (R9-UI-3).
@@ -19520,7 +19613,7 @@ class HeatpumpOptimizerCard extends HTMLElement {
       // The one empty-state shape the no-plan, setup and advisor pages
       // use (H3c).
       const emptyBanner = scenStatus ? `<style>${SCENARIO_SAVINGS_CSS}</style>${scenarioBannerHtml(scenStatus)}` : "";
-      return `${emptyBanner}<div class="empty">${esc(L("savings.empty"))}</div>`;
+      return `${emptyBanner}<div class="empty">${esc(startupText(this.plan, "savings.empty"))}</div>`;
     }
     // The rows come from the monthly savings sensor, so the unit they are
     // denominated in is that sensor's own declaration -- the rule the
diff --git a/dev/programme/delivery/4341.md b/dev/programme/delivery/4341.md
new file mode 100644
index 0000000000..31afe47b76
--- /dev/null
+++ b/dev/programme/delivery/4341.md
@@ -0,0 +1 @@
+- [#4341](https://github.com/tvofi/heatpump_optimizer/pull/4341) — **open**, fix: the card shows a loading state while the integration starts (R11-OWNER-CARD-STARTUP-LOADING)
diff --git a/docs/dashboard-card.md b/docs/dashboard-card.md
index bac9a13807..523978a9da 100644
--- a/docs/dashboard-card.md
+++ b/docs/dashboard-card.md
@@ -71,6 +71,7 @@ precedence:
 |---|---|
 | **Manual plan until HH:MM** | You applied a plan by hand; it holds until the time shown. |
 | **Fallback: pump's own curve** | Neither plan sensor has a plan, so the optimizer actuates nothing and the pump follows its own heating curve. |
+| **Planning…** | Setup has finished and the first plan is still being calculated, for at most one optimization interval. Without that wait the pill would read Fallback. |
 | **Plan stale** | No new plan for longer than three solve intervals, and never less than 90 minutes: the same rule the integration uses to stop acting on an old plan. |
 | **External heat detected** | The External Heat Source sensor is on: something other than the heat pump, such as a stove, is warming the tanks, and planned heating is held back while they stay warm enough. |
 | **Heating space**, **Heating DHW** or **Heating space+DHW** | A space heating step, a hot water step, or both, is heating right now. |
@@ -80,6 +81,13 @@ Hovering the stale, fallback or external heat pill says what the pump does meanw
 plan sensor at all the pill is left out, because the card's diagnostics already
 say why.
 
+While Home Assistant is still starting, the card says "Home Assistant is
+starting…" in place of its no-plan message. Once setup has finished and the
+first plan is being calculated, it says "Calculating the first plan…" instead,
+for at most one optimization interval. If the plan has not landed by then, or
+Home Assistant is already running with the sensor missing or unavailable, the
+card returns to its diagnostic message.
+
 ### The stat tiles
 
 Four tiles sit under the header: the **price now**, the **planned heating**
@@ -815,7 +823,9 @@ own advisor sensors, not from the card.*
 A row reads its own state: an advisor still learning says what it is waiting
 for, and one that is unavailable says "This advice is unavailable right now".
 Home Assistant hides an entity's attributes while it is unavailable, so that
-row has no reason to show. When there is nothing to do, the page says "Nothing
+row has no reason to show. While the first plan is still being calculated, this
+row, the empty advisor text, the Health tab's Plan and Still learning rows and
+the savings page's empty text all read "Waiting for the first plan." When there is nothing to do, the page says "Nothing
 to do: the plan is already as cheap as your settings allow."
 
 **More advice, once turned on** offers the price of a degree (while its tiles are off), wood-stove timing,
diff --git a/tests/card.mjs b/tests/card.mjs
index e290335425..7d55d31d1c 100644
--- a/tests/card.mjs
+++ b/tests/card.mjs
@@ -2,13 +2,14 @@ import fs from "fs";
 import vm from "vm";
 import path from "path";
 import crypto from "crypto";
+import { execFileSync } from "child_process";
 import { fileURLToPath } from "url";
 import { makeCardContext, CLAIM_FILE, parseClaims, claimVersionError, frozenDateClass,
          CARD_PATH as CLAIMED_CARD_PATH, CAPTURE_SOURCES,
          justifiesSolverClaim, justifiesCardClaim, movesClaimable,
          threeDotFiles, claimsAreThisBranchs, sameClaimMap, judgeCardClaims,
          historyApi, historyFixture, HISTORY_IDS, flushHistory, AD_PRONE_NAME, cardNames,
-         withActuals, realisticHistory, haStamp, HA_HISTORY_ROW_KEYS, namesSlotTarget } from "./card_rig.mjs";
+         withActuals, buildCard, realisticHistory, haStamp, HA_HISTORY_ROW_KEYS, namesSlotTarget } from "./card_rig.mjs";
 
 // Plan payload written by tests/plan_view.py earlier in the run. The path is
 // argv[2], or HPO_PLANDATA, or a default derived from this checkout's tests/
@@ -16194,5 +16195,282 @@ console.log("\n-- R11-OUTSIDE-HYBRID-SOURCE-P3C: card-equal and price-panel thir
     ap2.length === 2 && ap2[1][2].answer === c._asstAnswer && !("ai_task_entity" in ap2[1][2]));
 }
 
+// R11-OWNER-CARD-STARTUP-LOADING: the card says "loading" instead of an error
+// while Home Assistant starts (phase 1) and while the first plan is solved
+// (phase 3). Every doubt renders today's text byte for byte; the null
+// controls assert that text exactly and the absence of every startup.* string.
+{
+  const SP = DEFAULT_SPACE, DH = DEFAULT_DHW;
+  const START = {
+    ha_starting: "Home Assistant is starting…", first_solve: "Calculating the first plan…",
+    pill: "Planning…", pill_title: "The first plan is being calculated; it normally lands within one optimization interval.",
+    waiting: "Waiting for the first plan.",
+  };
+  const noStartup = (d) => Object.values(START).every((t) => !d.includes(t));
+  const iso = (ms) => new Date(ms).toISOString().replace("Z", "+00:00");
+  const mk = (over) => ({ first_solve_pending_since: iso(FROZEN - 60e3), first_solve_pending_bound_s: 1800, ...over });
+  const np = (kind, attrs) => ({ state: "no plan", attributes: { plan_kind: kind, friendly_name: kind,
+    ...(kind === "space" ? { setup_topology: setupTopo() } : {}), ...attrs } });
+  const restored = () => ({ state: "unavailable", attributes: { restored: true, supported_features: 0 } });
+  const stOf = (space, dhw) => ({ ...(space ? { [SP]: space } : {}), ...(dhw ? { [DH]: dhw } : {}) });
+  const dumpOf = (c) => collect(c.shadowRoot).join("\n");
+  const cardOf = (states, coreState, hassExtra) => buildCard(Card, states, {},
+    { ...(coreState === undefined ? {} : { config: { state: coreState } }), ...(hassExtra || {}) });
+  // Today's strings, spelled out.
+  const SPACE_NF = `Space heating: <code>${SP}</code> has no forecast attribute yet. It appears after the first optimization run.`;
+  const DHW_NF = `DHW: <code>${DH}</code> has no forecast attribute yet. It appears after the first optimization run.`;
+  const SPACE_MISSING = `Space heating: no entity found. Looked for <code>${SP}</code>. Check the entity id in Developer Tools &gt; States and set <code>space_entity</code> in the card config.`;
+  const DHW_MISSING = `DHW: no entity found. Looked for <code>${DH}</code>. Check the entity id in Developer Tools &gt; States and set <code>dhw_entity</code> in the card config.`;
+  const unavail = (label, id, s = "unavailable") => `${label}: <code>${id}</code> is ${s}.`;
+  const today = (space, dhw) => `<div class="empty">No plan data available yet.<br>\n      ${space}<br>\n      ${dhw}</div>`;
+  const pillOf = (d) => { const m = d.match(/<span class="status-pill tone-(\w+)" data-status="(\w+)"[^>]*>([^<]*)</);
+    return m ? { tone: m[1], key: m[2], text: m[3] } : null; };
+  const isToday = (name, d, space, dhw) => check(`startup null control ${name}: today's text, no startup text`,
+    d.includes(today(space, dhw)) && noStartup(d), (/<div class="empty">[\s\S]{0,300}/.exec(d) || [d.slice(0, 200)])[0]);
+  const phase3 = (over, dhw) => stOf(np("space", mk(over)), dhw === null ? null : (dhw || np("dhw", {})));
+  const page = (c, name) => { if (!c.dialog.expanded) c.dialog.open(); c.dialog.page = name; c._render(); return dumpOf(c); };
+  const count = (d, t) => d.split(t).length - 1;
+
+  // Phase 1: Home Assistant itself is starting.
+  for (const core of ["NOT_RUNNING", "STARTING"]) {
+    const d = dumpOf(cardOf(stOf(restored(), restored()), core));
+    check(`startup phase 1 (${core}, both restored): the body says Home Assistant is starting, DHW line suppressed`,
+      d.includes(`<div class="empty">${START.ha_starting}</div>`) && !d.includes("No plan data") && !d.includes("<code>")
+      && !pillOf(d), d.slice(0, 300));
+  }
+  const d1 = dumpOf(cardOf({}, "STARTING"));
+  check("startup phase 1: no plan entity yet reads Home Assistant is starting", d1.includes(`<div class="empty">${START.ha_starting}</div>`), d1.slice(0, 200));
+  const d1b = dumpOf(cardOf(stOf(restored(), np("dhw", {})), "STARTING"));
+  check("startup phase 1: a live DHW sensor keeps today's DHW line",
+    d1b.includes(`<div class="empty">${START.ha_starting}<br>\n      ${DHW_NF}</div>`), d1b.slice(0, 300));
+
+  // Phase 3: the first plan is being solved.
+  for (const core of ["RUNNING", "STARTING", "NOT_RUNNING", undefined]) {
+    const c = cardOf(phase3(), core);
+    const d = dumpOf(c), p = pillOf(d);
+    check(`startup phase 3 (${core}): body says calculating, DHW line is today's, pill is Planning`,
+      d.includes(`<div class="empty">${START.first_solve}<br>\n      ${DHW_NF}</div>`) && !d.includes("No plan data")
+      && !!p && p.key === "planning" && p.tone === "idle" && p.text === START.pill && d.includes(START.pill_title)
+      && !d.includes(START.ha_starting), JSON.stringify(p));
+  }
+  check("startup phase 3: a marker up to one bound in the future (clock skew) still holds",
+    dumpOf(cardOf(phase3({ first_solve_pending_since: iso(FROZEN + 60e3) }), "RUNNING")).includes(START.first_solve));
+  check("startup phase 3: a marker one bound-ish old but inside the bound holds",
+    dumpOf(cardOf(phase3({ first_solve_pending_since: iso(FROZEN - 1799e3) }), "RUNNING")).includes(START.first_solve));
+  const noDhw = dumpOf(cardOf(phase3({}, null), "RUNNING"));
+  check("startup phase 3: with no DHW sensor the DHW line is today's not-found line, never loading",
+    noDhw.includes(`<div class="empty">${START.first_solve}<br>\n      ${DHW_MISSING}</div>`) && count(noDhw, START.first_solve) === 1);
+
+  // Phase 3 dialog pages. Phase 1 never opens the dialog (it cannot be opened there).
+  const gapId = SP.replace("_plan_space_heating", "") + "_sensor_gap_advisor";
+  const pageStates = (extra, marker) => ({ ...(marker === false ? stOf(np("space", {}), np("dhw", {})) : phase3()), ...extra });
+  const SAV = SP.replace("_plan_space_heating", "") + "_plan_monthly_savings";
+  const pageProbe = (marker) => {
+    const mkc = (extra) => cardOf(pageStates(extra, marker), "RUNNING");
+    return {
+      row: page(mkc({ [gapId]: { state: "unavailable", attributes: {} } }), "advisor"),
+      inbox: page(mkc({}), "advisor"),
+      health: page(mkc({ [SAV]: { state: "unavailable", attributes: {} } }), "health"),
+      savings: page(mkc({}), "savings"),
+    };
+  };
+  const ph = pageProbe(true);
+  check("startup phase 3 dialog: an unavailable advisor row reads waiting",
+    /<div class="fact-inbox-row fact-error"><span class="fact-text">Waiting for the first plan\.<\/span>/.test(ph.row)
+    && !ph.row.includes("This advice is unavailable right now"));
+  check("startup phase 3 dialog: advisor inbox-empty and the page's empty text read waiting",
+    count(ph.inbox, `<div class="empty">${START.waiting}`) === 1 && count(ph.inbox, START.waiting) >= 2
+    && !ph.inbox.includes("Every optional temperature sensor"), String(count(ph.inbox, START.waiting)));
+  check("startup phase 3 dialog: Health Plan block and Still-learning rows read waiting",
+    count(ph.health, START.waiting) >= 2 && ph.health.includes("Still learning") && ph.health.includes("Savings this month")
+    && !ph.health.includes("Needs a few settled days"), String(count(ph.health, START.waiting)));
+  check("startup phase 3 dialog: savings empty text reads waiting",
+    ph.savings.includes(`<div class="empty">${START.waiting}</div>`) && !ph.savings.includes("No settled savings months yet."));
+
+  // Unconfigured-keys null control: no marker, RUNNING -> today's output on body, pill and every dialog page.
+  const nm = pageProbe(false);
+  const nmBody = dumpOf(cardOf(pageStates({}, false), "RUNNING"));
+  check("startup unconfigured null control: no marker, RUNNING renders today's body and pill",
+    nmBody.includes(today(SPACE_NF, DHW_NF)) && noStartup(nmBody) && pillOf(nmBody).key === "fallback" && pillOf(nmBody).tone === "crit");
+  check("startup unconfigured null control: every dialog page is today's",
+    nm.row.includes("This advice is unavailable right now") && nm.inbox.includes("Every optional temperature sensor")
+    && nm.savings.includes("No settled savings months yet.") && nm.health.includes("Still learning")
+    && [nm.row, nm.inbox, nm.health, nm.savings].every(noStartup));
+
+  // Null controls (a)-(h) of the design.
+  isToday("(a) RUNNING, restored", dumpOf(cardOf(stOf(restored(), restored()), "RUNNING")),
+    unavail("Space heating", SP), unavail("DHW", DH));
+  for (const core of ["STOPPING", "FINAL_WRITE", "STOPPED", undefined, "running", "BOGUS"]) {
+    isToday(`(b) ${core} with restored states`, dumpOf(cardOf(stOf(restored(), restored()), core)),
+      unavail("Space heating", SP), unavail("DHW", DH));
+  }
+  isToday("(b) restored flag not exactly true", dumpOf(cardOf(
+    stOf({ state: "unavailable", attributes: { restored: "true" } }, restored()), "STARTING")),
+    unavail("Space heating", SP), unavail("DHW", DH));
+  for (const core of ["RUNNING", "STARTING"]) {
+    isToday(`(c) space unavailable, not restored, ${core}`, dumpOf(cardOf(
+      stOf({ state: "unavailable", attributes: {} }, { state: "unavailable", attributes: {} }), core)),
+      unavail("Space heating", SP), unavail("DHW", DH));
+  }
+  for (const core of ["RUNNING", "STARTING", undefined]) {
+    const d = dumpOf(cardOf(stOf(np("space", {}), np("dhw", {})), core));
+    isToday(`(d) no plan, no marker, ${core}`, d, SPACE_NF, DHW_NF);
+    check(`startup null control (d) ${core}: the crit fallback pill remains`, pillOf(d).key === "fallback" && pillOf(d).tone === "crit");
+  }
+  isToday("(f) space entity absent, RUNNING", dumpOf(cardOf({}, "RUNNING")), SPACE_MISSING, DHW_MISSING);
+  const bad = [["since in the past beyond the bound", { first_solve_pending_since: iso(FROZEN - 1801e3) }],
+    ["since in the future by the bound", { first_solve_pending_since: iso(FROZEN + 1801e3) }],
+    ["since malformed", { first_solve_pending_since: "not a date" }],
+    ["since empty", { first_solve_pending_since: "" }],
+    ["since missing", { first_solve_pending_since: undefined }],
+    ["since a number", { first_solve_pending_since: FROZEN }],
+    ["bound 0", { first_solve_pending_bound_s: 0 }], ["bound negative", { first_solve_pending_bound_s: -5 }],
+    ["bound NaN", { first_solve_pending_bound_s: NaN }], ["bound a string", { first_solve_pending_bound_s: "1800" }],
+    ["bound missing", { first_solve_pending_bound_s: undefined }], ["bound null", { first_solve_pending_bound_s: null }]];
+  for (const [what, over] of bad) {
+    const d = dumpOf(cardOf(phase3(over), "RUNNING"));
+    isToday(`(e) ${what}`, d, SPACE_NF, DHW_NF);
+    check(`startup null control (e) ${what}: the crit fallback pill remains`, pillOf(d).key === "fallback" && pillOf(d).tone === "crit");
+  }
+  // (g) STARTING + restored, then Home Assistant reaches RUNNING.
+  {
+    const states = stOf(restored(), restored());
+    const c = cardOf(states, "STARTING");
+    const before = dumpOf(c).includes(START.ha_starting);
+    c.hass = { states, config: { state: "RUNNING" } };
+    const after = dumpOf(c);
+    check("startup null control (g): STARTING then RUNNING re-renders to today's text",
+      before && after.includes(today(unavail("Space heating", SP), unavail("DHW", DH))) && noStartup(after));
+  }
+  // (h) the bound elapses with no new state: the armed timer re-renders to today's text.
+  {
+    const live = new Map();
+    const realST = ctx.setTimeout, realCT = ctx.clearTimeout, realDate = ctx.Date;
+    ctx.setTimeout = (fn, ms) => { const id = realST(fn, ms); live.set(id, { fn, ms }); return id; };
+    ctx.clearTimeout = (id) => { live.delete(id); realCT(id); };
+    try {
+      const states = phase3();
+      const c = cardOf(states, "RUNNING");
+      const armed = [...live.entries()].filter(([, t]) => t.ms > 1000e3 && t.ms < 1900e3);
+      const wantMs = (FROZEN - 60e3) + 1800e3 - FROZEN + 1;
+      check("startup (h): exactly one re-render timer is armed, at since + bound",
+        armed.length === 1 && armed[0][1].ms === wantMs, JSON.stringify([...live.values()].map((t) => t.ms)));
+      check("startup (h): before the bound the text is the first-solve text", dumpOf(c).includes(START.first_solve));
+      ctx.Date = frozenDateClass(RealDate, FROZEN + 1801e3);
+      if (armed.length) armed[0][1].fn();
+      const d = dumpOf(c);
+      check("startup (h): the timer's re-render at the bound shows today's text and the fallback pill",
+        d.includes(today(SPACE_NF, DHW_NF)) && noStartup(d) && pillOf(d).key === "fallback");
+      ctx.Date = realDate;
+      const c2 = cardOf(states, "RUNNING");
+      c2.hass = { states, config: { state: "RUNNING" } };
+      const mine = () => [...live.values()].filter((t) => t.ms > 1000e3 && t.ms < 1900e3).length;
+      const before = mine();
+      c2.hass = { states, config: { state: "RUNNING" } };
+      check("startup (h): re-arming on a new hass leaves the count of live timers unchanged", mine() === before, `${before} -> ${mine()}`);
+      c2.disconnectedCallback();
+      check("startup (h): disconnecting the card clears its armed timer", mine() === before - 1, `${before} -> ${mine()}`);
+    } finally { ctx.setTimeout = realST; ctx.clearTimeout = realCT; ctx.Date = realDate; }
+  }
+
+  // D12: every axis tools/audit/enumerate.py prints maps to a DESIGN §4 row, and each row's cell holds.
+  {
+    const out = execFileSync("python3", ["tools/audit/enumerate.py", "d12-cells"], { cwd: path.join(testsDir, ".."), encoding: "utf8" });
+    const ROWS = {
+      buffer: ["layout", "BUFFER_TANK_TEMP_ENTITY", "BUFFER_ROOM_TEMP_ENTITY"],
+      extra_heat: ["EXTERNAL_HEAT_ENTITY", "HEAT_PUMP_BACKUP_HEATER_ENTITY", "HYBRID_SOURCE_AVAILABILITY_ENTITY",
+        "HYBRID_SOURCE_COST_ENTITY", "wood_type", "wood_packing", "WOOD_TANK_TOP_ENTITY", "WOOD_TANK_BOTTOM_ENTITY"],
+      valve: ["mixing_valve_mode", "valve_write_target", "MIXING_VALVE_TARGET_ENTITY", "MIXING_VALVE_WRITE_ENTITY", "VALVE_OUTLET_TEMP_ENTITY"],
+      dhw: ["combi_tank", "tank_volume", "DHW_TEMP_ENTITY", "DHW_SETPOINT_ENTITY", "DHW_INLET_ENTITY", "DHW_HYSTERESIS_ENTITY",
+        "DHW_DISINFECTION_SWITCH_ENTITY", "HEAT_PUMP_DHW_BOOSTER_ENTITY", "VVC_PUMP_ENTITY"],
+      two_zone: ["two_zone_mode", "LOWER_FLOOR_TEMP_ENTITY", "FLOOR_RETURN_TEMP_ENTITY"],
+      prices: ["price_source", "PRICE_ENTITY", "price_shape", "grid_fee_mode", "GRID_FEE_ENTITY", "PV_EXPORT_PRICE_ENTITY", "SCENARIO_ENTITY"],
+      operation_mode: ["operation_mode"], language: ["language"], ha_version: ["ha_version_floor", "ha_version_typed"],
+      physics: ["climate", "compressor_modulation", "emitter", "energy_unit", "era", "flow_unit", "foundation",
+        "heat_curve_target_kind", "house_size", "power_unit", "pump_duty_mode", "solar_source", "space_setpoint_unit",
+        "structure", "temperature_unit"],
+    };
+    const rowOf = (axis) => {
+      const bare = axis.replace(/^CONF_/, "");
+      for (const [row, names] of Object.entries(ROWS)) if (names.includes(bare)) return row;
+      return /_ENTITY$|_ENTITIES$/.test(bare) ? "other_entity" : null;
+    };
+    const axes = new Set(), surfaces = [], unparsed = [];
+    for (const line of out.split("\n").filter(Boolean)) {
+      let m;
+      if ((m = /^level (\S+?)=(\S+)\t.+$/.exec(line))) axes.add(m[1]);
+      else if ((m = /^surface (card|blueprint) (\S+)\t.+$/.exec(line))) surfaces.push([m[1], m[2]]);
+      else unparsed.push(line);
+    }
+    check("D12 startup: every line of d12-cells parses", unparsed.length === 0 && axes.size > 0, unparsed.join(" | "));
+    const unmapped = [...axes].filter((a) => !rowOf(a));
+    check(`D12 startup: all ${axes.size} axes map to a DESIGN §4 row`, unmapped.length === 0, unmapped.join(", "));
+    const rows = new Set([...axes].map(rowOf).filter(Boolean));
+    const asBuffer = (name) => {
+      const c = cardOf(phase3(), "RUNNING"); const d = dumpOf(c), p = pillOf(d);
+      const g = page(cardOf({ ...phase3(), [gapId]: { state: "unavailable", attributes: {} } }, "RUNNING"), "advisor");
+      check(`D12 startup row ${name}: body first_solve, pill planning, unavailable advisor row reads waiting`,
+        d.includes(START.first_solve) && !!p && p.key === "planning" && g.includes("fact-error\"><span class=\"fact-text\">" + START.waiting));
+    };
+    const FIX = {
+      buffer: () => asBuffer("buffer"), extra_heat: () => asBuffer("extra_heat"), other_entity: () => asBuffer("other_entity"),
+      physics: () => asBuffer("physics"), two_zone: () => asBuffer("two_zone"),
+      valve: () => {
+        const v = SP.replace("_plan_space_heating", "") + "_valve_target_recommendation";
+        const g = page(cardOf({ ...phase3(), [v]: { state: "unavailable", attributes: {} } }, "RUNNING"), "advisor");
+        const none = page(cardOf(phase3(), "RUNNING"), "advisor");
+        check("D12 startup row valve: the valve advisor row reads waiting; with no valve sensor no such row exists",
+          g.includes("fact-error\"><span class=\"fact-text\">" + START.waiting) && !none.includes("fact-error"));
+      },
+      dhw: () => {
+        const w = dumpOf(cardOf(phase3(), "RUNNING"));
+        const dId = SP.replace("_plan_space_heating", "") + "_dhw_setpoint_advisor";
+        const g = page(cardOf({ ...phase3(), [dId]: { state: "unavailable", attributes: {} } }, "RUNNING"), "advisor");
+        const wo = dumpOf(cardOf(phase3({}, null), "RUNNING"));
+        check("D12 startup row dhw: with DHW the line is no-forecast and the advisor row waits; without, not-found, never loading",
+          w.includes(START.first_solve) && w.includes(DHW_NF) && pillOf(w).key === "planning"
+          && g.includes("fact-error\"><span class=\"fact-text\">" + START.waiting)
+          && wo.includes(START.first_solve) && wo.includes(DHW_MISSING) && count(wo, START.first_solve) === 1 && pillOf(wo).key === "planning");
+      },
+      prices: () => {
+        const d = dumpOf(cardOf(stOf({ state: "unavailable", attributes: {} }, np("dhw", {})), "RUNNING"));
+        check("D12 startup row prices: a price outage leaves the space sensor unavailable, not restored: today's text",
+          d.includes(`<div class="empty">No plan data available yet.<br>\n      ${unavail("Space heating", SP)}<br>`) && noStartup(d));
+        asBuffer("prices");
+      },
+      operation_mode: () => {
+        const d = dumpOf(cardOf(stOf(np("space", {}), np("dhw", {})), "RUNNING"));
+        check("D12 startup row operation_mode: after the first full cycle (no marker) today's output returns",
+          d.includes(today(SPACE_NF, DHW_NF)) && pillOf(d).key === "fallback" && noStartup(d));
+        asBuffer("operation_mode");
+      },
+      language: () => {
+        const T = { en: ["Calculating the first plan…", "Planning…"], sv: ["Beräknar den första planen…", "Planerar…"],
+          de: ["Der erste Plan wird berechnet…", "Plane…"], fi: ["Lasketaan ensimmäistä suunnitelmaa…", "Suunnitellaan…"],
+          nb: ["Beregner den første planen…", "Planlegger…"], da: ["Beregner den første plan…", "Planlægger…"] };
+        const bad2 = Object.entries(T).filter(([lang, [body, pill]]) => {
+          const d = dumpOf(cardOf(phase3(), "RUNNING", { language: lang }));
+          return !(d.includes(`<div class="empty">${body}<br>`) && pillOf(d).text === pill);
+        }).map(([l]) => l);
+        check("D12 startup row language: all six tables carry the first-solve body and pill", bad2.length === 0, bad2.join(","));
+      },
+      ha_version: () => {
+        const bad3 = ["NOT_RUNNING", "STARTING", "RUNNING"].filter((core) => {
+          const d = dumpOf(cardOf(phase3(), core)); return !(d.includes(START.first_solve) && pillOf(d).key === "planning");
+        });
+        check("D12 startup row ha_version: first_solve holds at every config.state", bad3.length === 0, bad3.join(","));
+      },
+    };
+    for (const row of rows) {
+      if (!FIX[row]) check(`D12 startup row ${row} has a fixture`, false);
+      else FIX[row]();
+    }
+    const card = surfaces.filter(([k]) => k === "card"), bps = surfaces.filter(([k]) => k === "blueprint");
+    check("D12 startup surfaces: the card is the subject, and no blueprint reads a marker key",
+      card.length === 1 && bps.length > 0 && bps.every(([, p]) =>
+        !/first_solve_pending/.test(fs.readFileSync(path.join(testsDir, "..", p), "utf8"))), JSON.stringify(surfaces.length));
+  }
+}
+
 console.log(fails ? `\n${fails} CARD CHECK(S) FAILED` : "\nALL CARD CHECKS PASSED");
 process.exit(fails?1:0);
diff --git a/tests/card_browser.mjs b/tests/card_browser.mjs
index 3ea5f84a88..6de8286e8a 100644
--- a/tests/card_browser.mjs
+++ b/tests/card_browser.mjs
@@ -768,6 +768,30 @@ async function themeLiveSwitch({ browser, check, plan }) {
  * same sweep without the rules. The static class-name check in
  * tests/card.mjs is the cheap barrier; this is the rendered proof. */
 const BLOCKER_HIDE_RULES = ["##.adv-text", "##.adv-label"];
+// R11-OWNER-CARD-STARTUP-LOADING (N4): the card re-renders when only
+// hass.config.state changes. Home Assistant's own event is not simulated.
+async function startupRerender({ browser, check }) {
+  const page = await (await browser.newContext({ viewport: { width: 900, height: 700 } })).newPage();
+  await page.setContent("<!doctype html><html><head></head><body></body></html>");
+  await page.addScriptTag({ path: CARD_SRC });
+  const [before, after] = await page.evaluate(() => {
+    const gone = { state: "unavailable", attributes: { restored: true } };
+    const states = { "sensor.heat_pump_optimizer_plan_space_heating": gone, "sensor.heat_pump_optimizer_plan_dhw_heating": gone };
+    const card = document.createElement("heatpump-optimizer-card");
+    document.body.appendChild(card);
+    card.setConfig({ type: "custom:heatpump-optimizer-card" });
+    card.hass = { states, language: "en", config: { state: "STARTING" } };
+    const text = () => card.shadowRoot.querySelector(".empty").textContent;
+    const first = text();
+    card.hass = { states, language: "en", config: { state: "RUNNING" } };
+    return [first, text()];
+  });
+  check("startup: the card re-renders when hass.config.state goes STARTING -> RUNNING",
+    before.includes("Home Assistant is starting") && !after.includes("starting") && after.includes("No plan data"),
+    JSON.stringify([before, after]));
+  await page.context().close();
+}
+
 async function blockerHide({ browser, check, plan }) {
   const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
   const st = pageStates(plan);
@@ -3482,6 +3506,7 @@ try {
   // Carry 0: the default theme switched live, both directions, dialog open.
   await themeLiveSwitch({ browser, check, plan });
   await blockerHide({ browser, check, plan });
+  await startupRerender({ browser, check });
 
   // R9-UX-8: the narrative rows lay out on a phone and on a desktop.
   await narrativeLayout({ browser, check, plan, out: process.env.HPO_NL_OUT });
diff --git a/tests/closure.py b/tests/closure.py
index b68adc0d77..a5210628f9 100644
--- a/tests/closure.py
+++ b/tests/closure.py
@@ -644,6 +644,10 @@ INERT_EXCEPT = (
     # INERT READS UNDER-APPROXIMATED, and inert_reads alone leaves it UNDER-SCOPED.
     # It moves to the recorded closure, so a scopes edit selects tests/entities.py.
     "dev/audit/config/scopes.json",
+    # R11-OWNER-CARD-STARTUP-LOADING: tests/card.mjs runs `enumerate.py d12-cells`,
+    # whose population_axes reads this file. dev/audit/ is INERT by prefix, so the
+    # file moves to the recorded closure (an edit selects tests/card.mjs).
+    "dev/audit/config/objective.json",
     # ... and that file's own readers: tests/entities.py loads the two new
     # R10-CI-PRIORITY-PAUSE modules (ci_priority.py, ci_pause.py) and runs
     # their self-tests, so the tools/audit/seat/ INERT prefix must not hide them.
diff --git a/tests/closures.json b/tests/closures.json
index 1c2b385d2e..218505f879 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -1006,6 +1006,11 @@
   ],
   "tests/card.mjs": [
    "VERSION",
+   "blueprints/automation/charge_ev_from_grid_headroom.yaml",
+   "blueprints/automation/economy_mode_on_price_peak.yaml",
+   "blueprints/automation/notifications.yaml",
+   "blueprints/automation/notify_on_manual_plan.yaml",
+   "blueprints/automation/notify_wood_cheaper_window.yaml",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
    "custom_components/heatpump_optimizer/approach.py",
@@ -1019,6 +1024,7 @@
    "custom_components/heatpump_optimizer/comfort_band.py",
    "custom_components/heatpump_optimizer/comfort_floor.py",
    "custom_components/heatpump_optimizer/comfort_learning.py",
+   "custom_components/heatpump_optimizer/config_flow.py",
    "custom_components/heatpump_optimizer/const.py",
    "custom_components/heatpump_optimizer/coordinator.py",
    "custom_components/heatpump_optimizer/cop_law.py",
@@ -1121,6 +1127,8 @@
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
    "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js",
+   "dev/audit/config/objective.json",
+   "hacs.json",
    "tests/card.mjs",
    "tests/card_rig.mjs",
    "tests/dom_stub.mjs",
@@ -1157,7 +1165,13 @@
    "tests/hastub/homeassistant/util/__init__.py",
    "tests/hastub/homeassistant/util/dt.py",
    "tests/plan_view.py",
-   "tests/profiles.py"
+   "tests/profiles.py",
+   "tests/requirements-typing.txt",
+   "tools/audit/check_scopes.py",
+   "tools/audit/enumerate.py",
+   "tools/audit/seat/roster_lib.py",
+   "tools/audit/seat/topic_grammar.py",
+   "tools/audit/text_ledger.py"
   ],
   "tests/card_drift.mjs": [
    ".gitattributes",
@@ -2561,6 +2575,7 @@
    "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js",
    "dev/audit/README.md",
    "dev/audit/config/ci_priority.json",
+   "dev/audit/config/objective.json",
    "dev/audit/config/scopes.json",
    "dev/audit/harnesses/dependabot_stale_hash.py",
    "dev/audit/harnesses/features_freeze.py",
@@ -5728,6 +5743,7 @@
    "custom_components/heatpump_optimizer/price_model.py",
    "custom_components/heatpump_optimizer/price_tiles.py",
    "custom_components/heatpump_optimizer/process_plant.py",
+   "custom_components/heatpump_optimizer/process_worker.py",
    "custom_components/heatpump_optimizer/pump_arbiter.py",
    "custom_components/heatpump_optimizer/pump_mode.py",
    "custom_components/heatpump_optimizer/pump_schedule.py",
diff --git a/tests/doc_claims.py b/tests/doc_claims.py
index a11f1b9b34..2def371028 100644
--- a/tests/doc_claims.py
+++ b/tests/doc_claims.py
@@ -4648,7 +4648,7 @@ def surface_sources(services: dict | None = None) -> list[dict]:
     block = re.search(r"^const DEFAULTS = \{\n(.*?)^\};", card, re.M | re.S)
     defaults = {m.group(1): _js_literal(m.group(2))
                 for m in re.finditer(r"^\s+(\w+):\s*(.+?)\s*$", block.group(1) if block else "", re.M)}
-    for key in sorted(set(defaults) | set(re.findall(r"\bconfig\.([a-z_]\w*)", card))):
+    for key in sorted(set(defaults) | set(re.findall(r"(?<!hass\.)\bconfig\.([a-z_]\w*)", card))):
         add("card_option", key, key, defaults.get(key, _NONE))
     for key, issue in json.loads((PKG / "strings.json").read_text())["issues"].items():
         add("repair", key, issue.get("title", key))
diff --git a/tests/entities.py b/tests/entities.py
index 4e711dac6d..fe4b7cdaf5 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -14440,6 +14440,11 @@ def _attr_coordinator(data):
 
 _attr_base_coordinator = _attr_coordinator(DATA)
 _attr_rich_coordinator = _attr_coordinator(_ATTR_RICH)
+_attr_marker_coordinator = _attr_coordinator({
+    **DATA,
+    "first_solve_pending_since": datetime(2026, 1, 15, 9, 0, tzinfo=UTC),
+    "first_solve_pending_bound_s": 1800.0,
+})
 
 _empty_sav = sensor.MonthlySavingsSensor(
     FakeCoordinator({**DATA, "savings_months": []}), ENTRY
@@ -15129,6 +15134,9 @@ _EMPTY_PLAN_ATTRS = frozenset({
     "sensor_advisor", "setup_topology",
     "wood_fuel",
 })
+_EMPTY_PLAN_MARKER_ATTRS = _EMPTY_PLAN_ATTRS | {
+    "first_solve_pending_since", "first_solve_pending_bound_s",
+}
 _POPULATED_PLAN_ATTRS = frozenset({
     "active_now", "comfort_temp_day", "comfort_temp_night", "currency",
     "day_end_hour", "day_start_hour", "dhw_min_temperature",
@@ -15143,6 +15151,20 @@ for _plan_cls in (sensor.SpaceHeatingPlanSensor, sensor.DHWHeatingPlanSensor):
     _empty_keys = frozenset(
         _plan_cls(_attr_base_coordinator, ENTRY).extra_state_attributes
     )
+    _marker_attrs = _plan_cls(
+        _attr_marker_coordinator, ENTRY
+    ).extra_state_attributes
+    _marker_keys = frozenset(_marker_attrs)
+    R.check(
+        f"{_plan_cls.__name__} publishes the first-solve markers, and only "
+        "them, on top of the empty-plan key set",
+        _marker_keys == _EMPTY_PLAN_MARKER_ATTRS
+        and _marker_attrs["first_solve_pending_since"]
+        == _attr_marker_coordinator.data["first_solve_pending_since"]
+        and _marker_attrs["first_solve_pending_bound_s"] == 1800.0,
+        f"removed {sorted(_EMPTY_PLAN_MARKER_ATTRS - _marker_keys)}; "
+        f"added {sorted(_marker_keys - _EMPTY_PLAN_MARKER_ATTRS)}",
+    )
     _populated_keys = frozenset(
         _plan_cls(_attr_rich_coordinator, ENTRY).extra_state_attributes
     )
@@ -46549,7 +46571,7 @@ _egb3_resolve = {
     "scenario_offer.grid_view_bundle(self.hass, _ctx_of(self)._config, self._ledger, self._current_spot_price(), dt_util.now())": ("scenario_offer", "grid_view_bundle"),
     "hybrid_source.coordinator_payload(ctx._config, flags=hybrid_source.flags_of(self), observed_state=hybrid_source.observed(self), reader_of=lambda: entry_reader(self.hass, ctx._config, now=dt_util.utcnow), thermal_params=ctx._thermal_params, result=result, cooling=cooling, dt_hours=ctx._opt_config.dt_hours)": ("hybrid_source", "coordinator_payload"),
 }
-_egb3_inline = {"two_tank", "view()", "data"}
+_egb3_inline = {"two_tank", "view()", "data", "payload"}  # "payload": mark_first_solve_pending spreads _build_data_dict's dict
 
 
 def _egb3_energy():
@@ -46582,6 +46604,7 @@ def _egb3_published():
     for n in ast.walk(build):  # the views the assembler loops over
         if isinstance(n, ast.For) and isinstance(n.iter, ast.Tuple):
             roots += [_egb3_fn("coordinator", e.attr) for e in n.iter.elts]
+    roots.append(_egb3_fn("solve_gate", "mark_first_solve_pending"))  # the light first refresh returns payload plus two literal keys
     unresolved, keys = set(), set()
     for r in roots:
         keys |= _egb3_enumerate(r, unresolved)
diff --git a/tests/features_surface.py b/tests/features_surface.py
index 8c4aece7f3..5c8717806d 100644
--- a/tests/features_surface.py
+++ b/tests/features_surface.py
@@ -878,7 +878,7 @@ R.check(
     _cr_up_outcomes[:4] == ["update_failed"] * 4
     and _cr_up_log.count("ERROR", "Error updating Heat Pump Optimizer: sensor bus down", traced=True) == 1
     and len(_cr_up_log.above_debug()) == 1
-    and _cr_up_outcomes[4] == {"recovered": True}
+    and isinstance(_cr_up_outcomes[4], dict) and _cr_up_outcomes[4].get("recovered") is True
     and _cr_rec_log.count("INFO", "Resolved: update failed") == 1
     and _cr_rec_log.count("ERROR", "Error updating Heat Pump Optimizer: sensor bus down") == 1,
     f"outcomes={_cr_up_outcomes} first={_cr_up_log.rows} recover={_cr_rec_log.rows}",
diff --git a/tests/manual_plan.py b/tests/manual_plan.py
index 538c1ec330..bccf8c3b69 100644
--- a/tests/manual_plan.py
+++ b/tests/manual_plan.py
@@ -1773,6 +1773,108 @@ def test_reload_handover_republish_ages(R: Results) -> None:
     )
 
 
+def test_first_solve_marker(R: Results) -> None:
+    """The setup-time light refresh marks its payload as first-solve pending."""
+    R.section("first-solve pending marker")
+    import json
+
+    from heatpump_optimizer import sensor as _sensor
+
+    keys = ("first_solve_pending_since", "first_solve_pending_bound_s")
+
+    def _coord() -> HeatPumpOptimizerCoordinator:
+        c = _mk_coordinator()
+
+        async def _prices() -> None:
+            c._prices = [{"total": 1.0, "starts_at": "2026-03-28T00:00:00Z"}] * 24
+
+        async def _solve() -> None:
+            return None
+
+        c._fetch_tibber_prices = _prices
+        c.async_run_optimization = _solve
+        return c
+
+    coord = _coord()
+    coord._skip_solve_once = True
+    light = asyncio.run(coord._async_update_data())
+    since = light.get(keys[0])
+    bound = light.get(keys[1])
+    R.check(
+        "light branch payload carries both first-solve markers",
+        all(k in light for k in keys),
+        f"keys: {[k for k in keys if k in light]}",
+    )
+    R.check(
+        "marker bound equals the coordinator's update interval and is positive",
+        bound == coord.update_interval.total_seconds() and bound > 0,
+        f"bound={bound}",
+    )
+    R.check(
+        "marker since is timezone-aware and within 60 s of the real clock",
+        isinstance(since, datetime)
+        and since.tzinfo is not None
+        and abs((datetime.now(timezone.utc) - since).total_seconds()) < 60,
+        f"since={since}",
+    )
+
+    full = asyncio.run(coord._async_update_data())
+    R.check(
+        "a full cycle after the light refresh carries neither marker",
+        not any(k in full for k in keys),
+        f"keys: {[k for k in keys if k in full]}",
+    )
+
+    hand = _mk_coordinator()
+    hand._reload_handover = {
+        "mode": "auto",
+        "last_optimization": dt_util.now(),
+        "plan_age_minutes": 0.0,
+        "plan_stale": False,
+    }
+    hout = asyncio.run(hand._async_first_refresh_light())
+    R.check(
+        "a handover without a marker publishes none",
+        not any(k in hout for k in keys),
+        f"keys: {[k for k in keys if k in hout]}",
+    )
+
+    old = datetime.now(timezone.utc) - timedelta(minutes=10)
+    hand2 = _mk_coordinator()
+    hand2._reload_handover = {
+        "mode": "auto",
+        "last_optimization": dt_util.now(),
+        "plan_age_minutes": 0.0,
+        "plan_stale": False,
+        keys[0]: old,
+        keys[1]: 1800.0,
+    }
+    h2 = asyncio.run(hand2._async_first_refresh_light())
+    R.check(
+        "a handover that already carries a marker keeps since and bound unchanged",
+        h2.get(keys[0]) == old and h2.get(keys[1]) == 1800.0,
+        f"since={h2.get(keys[0])} bound={h2.get(keys[1])}",
+    )
+
+    coord.data = light
+    attrs = _sensor.SpaceHeatingPlanSensor(
+        coord, FakeEntry(data={})
+    ).extra_state_attributes
+    sub = {k: attrs[k] for k in keys if k in attrs}
+    back = json.loads(json.dumps(sub, default=lambda o: o.isoformat()))
+    parsed = (
+        datetime.fromisoformat(back[keys[0]]) if keys[0] in back else None
+    )
+    R.check(
+        "markers survive JSON: since parses to the same aware instant, bound equal",
+        parsed is not None
+        and parsed == since
+        and parsed.utcoffset() is not None
+        and back.get(keys[1]) == bound,
+        f"back={back}",
+    )
+
+
 #: Overrides now expire a fixed number of hours from the moment they are
 #: applied, so the old reason for freezing the clock -- a midnight cap that
 #: silently truncated "two hours from now" when the suite ran at 22:30 -- no
@@ -1809,6 +1911,7 @@ def _run() -> int:
     test_coordinator(R)
     test_reload_handover_expiry(R)
     test_reload_handover_republish_ages(R)
+    test_first_solve_marker(R)
     return R.close("manual plan checks")
 
 
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_first_refresh_light.RETURN_DEL.14d4d0b1.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_first_refresh_light.RETURN_DEL.14d4d0b1.json
new file mode 100644
index 0000000000..3b14a21272
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_first_refresh_light.RETURN_DEL.14d4d0b1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_first_refresh_light RETURN_DEL 14d4d0b1",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "            return solve_gate.mark_first_solve_pending(payload, self.update_interval)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_first_refresh_light.RETURN_DEL.fd0988d6.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_first_refresh_light.RETURN_DEL.fd0988d6.json
deleted file mode 100644
index 1b9d963477..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_first_refresh_light.RETURN_DEL.fd0988d6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_first_refresh_light RETURN_DEL fd0988d6",
-  "killed_by": "tests/features.py",
-  "old": "            return payload",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/solve_gate.py/mark_first_solve_pending.RETURN_DEL.cda77299.json b/tests/mutation_ledger/killed_by/solve_gate.py/mark_first_solve_pending.RETURN_DEL.cda77299.json
new file mode 100644
index 0000000000..c9c062a161
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/solve_gate.py/mark_first_solve_pending.RETURN_DEL.cda77299.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/solve_gate.py:mark_first_solve_pending RETURN_DEL cda77299",
+  "killed_by": "tests/manual_plan.py",
+  "old": "    return {**payload, \"first_solve_pending_since\": datetime.now(UTC), \"first_solve_pending_bound_s\": bound.total_seconds() if bound else 0.0}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/seam_map.json b/tests/seam_map.json
index 3734030cca..4980d2cefc 100644
--- a/tests/seam_map.json
+++ b/tests/seam_map.json
@@ -28,6 +28,7 @@
   "_async_learn_interval": "learning",
   "_async_learn_lower_floor_loss": "learning",
   "_async_learn_price_shape": "learning",
+  "_async_read_inputs": "core",
   "_async_load_accuracy": "core",
   "_async_load_energy_totals": "core",
   "_async_load_ledger": "grid",
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 4bcc4b9195..dbd1f6409f 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16540,
+ "class_excess_loc": 16536,
  "const_modules_over_50": 4,
  "coordinator_attrs": 132,
  "coordinator_multiassigned_attrs": 99,
@@ -12,11 +12,11 @@
  "import_cycle_modules": 0,
  "in_function_copies": 10,
  "max_cc": 44,
- "max_class_loc": 7468,
+ "max_class_loc": 7464,
  "max_method_loc": 361,
  "methods_over_150": 13,
  "methods_over_200": 6,
- "module_excess_loc": 21593,
+ "module_excess_loc": 21589,
  "name_kept_members": 37,
  "recorded_at": "99d5cea938fce3eb7836ee9f6c272274def7d642",
  "seam_cut_total": 416,

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
