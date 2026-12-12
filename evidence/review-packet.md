# Review packet #4252
head: bbcb35e003a013a22cbc5801651ad7766ac2d50d
base: dc0facbae733e874449a7733d8f349964c8c68a0

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
cancel-superseded id=150662245964 queued
prelude id=150662246226 queued

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4252's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py --cycles 384 --truth-scale S
             `dev/audit/harnesses/twozone_lower_carry.py` is in the tree at this head
  ok         tests/features_model.py
             `tests/features_model.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff dc0facbae7 --workdir $D
             `tests/closure.py` is in the tree at this head
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift PYTHONPATH=tests/hastub ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/typing_ruler.py
             `tests/typing_ruler.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/typing_ruler.py
             `tests/typing_ruler.py` is in the tree at this head
  ok         tests/env_drift.py --all origin/main
             `tests/env_drift.py` is in the tree at this head
  ok         tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         tests/card_drift.mjs origin/main
             `tests/card_drift.mjs` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py
             `tools/audit/seat/cloud-setup.sh` is in the tree at this head
  ok         python3 tools/pr/ci_predict.py --apply-inert
             `tools/pr/ci_predict.py` is in the tree at this head
  ok         tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head

FIGURES: 14 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 90b7ef5f5d..79545668a5 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -226,6 +226,7 @@ from .fabric_learning import (
     HOUSE_LOSS_ALPHA,
     HeatLossLearned,
     LEARNER_TRUST_REGION as _LEARNER_TRUST_REGION,
+    carried_lower_zone,
     fold_buffer_cooling,
     fold_house_heat_loss,
     fold_internal_gains,
@@ -1073,7 +1074,6 @@ async def _replay_interval(
     coord: Any,
     previous_state: Any,
     previous_power: float,
-    outdoor: float,
     previous_time: datetime,
     dt_h: float,
     label: str,
@@ -1081,18 +1081,17 @@ async def _replay_interval(
 ) -> Any:
     """Replay the elapsed interval through the model, or None if it failed.
 
-    The house heat-loss scale and the lower floor's ratio replay the same
-    interval through the same model on the same inputs and differ only in the
-    temperature they read off the prediction, so the replay is one function;
-    ``heat_kw`` is what the interval delivered (:func:`_interval_measured_heat_kw`,
-    or a counter span's), and ``label`` names the learner in the debug line a
-    failed simulation leaves. The inputs, the house meter among them, are read here, on the loop;
-    :func:`_replay_step` runs in the process worker.
+    Every fabric replay (both learners, the slab estimate, the lower zone's carry) runs one
+    interval from ``previous_state``, its outdoor reading included, through the same model;
+    ``heat_kw`` is what the interval delivered (:func:`_interval_measured_heat_kw`, or a
+    counter span's), and ``label`` names the caller in a failed simulation's debug line.
+    The inputs, the house meter among them, are read here, on the loop; :func:`_replay_step`
+    runs in the process worker.
     """
     try:
         return await _await_off_loop(
             coord.hass, _replay_step, coord._thermal_model, previous_state,
-            previous_power, outdoor, coord._current_weather(), dt_h,
+            previous_power, previous_state.outdoor_temperature, coord._current_weather(), dt_h,
             previous_time.hour + previous_time.minute / 60.0,
             heat_kw, coord._flow_bias.house_heat_kw,
         )
@@ -1101,6 +1100,21 @@ async def _replay_interval(
         return None
 
 
+async def _closed_carrying_lower_zone(coord: Any) -> FabricInterval | None:
+    """``_close_fabric_interval``; on two zones with no lower-floor sensor, the new baseline's lower zone the model's.
+
+    The room-temperature stand-in opened every replay cold of that zone and the house scale learnt the heat
+    it did not pass up as loss: the interval's own replay carries it (``carried_lower_zone``).
+    """
+    ctx, opening = _ctx_of(coord), coord._last_house_sample
+    interval: FabricInterval | None = coord._close_fabric_interval()
+    if opening is not None and ctx._thermal_params.two_zone_enabled and not ctx._config.lower_floor_temp_entity:
+        end = interval and await _replay_interval(coord, interval.state, interval.power, interval.start, interval.dt_h,
+                                                  "Lower zone carry", _interval_measured_heat_kw(coord))
+        coord._last_house_sample = carried_lower_zone(coord._last_house_sample, opening, end)
+    return interval
+
+
 async def _propagated_slab(coord: Any, prior: Any, prior_at: datetime | None) -> float | None:
     """The unsensed slab, advanced from ``prior`` by the heat the meter says was delivered.
 
@@ -1122,7 +1136,7 @@ async def _propagated_slab(coord: Any, prior: Any, prior_at: datetime | None) ->
         space_served=a.observed or signals.space_heat or not signals.mode_observed,
     )
     if kw is not None and prior_at is not None and 0.0 < dt_h <= HOUSE_LOSS_MAX_SAMPLE_HOURS and (state := await _replay_interval(
-        coord, prior, kw, prior.outdoor_temperature, prior_at, dt_h, "Slab estimate",
+        coord, prior, kw, prior_at, dt_h, "Slab estimate",
         _interval_measured_heat_kw(coord),
     )) is not None:
         return float(state.slab_temperature)
@@ -1191,8 +1205,7 @@ async def _replay_fabric(coord: Any, interval: FabricInterval, heat_kw: float |
     basis before it runs (:func:`_async_earn_heat_basis`).
     """
     await _async_earn_heat_basis(coord, heat_kw)
-    return await _replay_interval(coord, interval.state, interval.power, interval.state.outdoor_temperature,
-                                  interval.start, interval.dt_h, label, heat_kw)
+    return await _replay_interval(coord, interval.state, interval.power, interval.start, interval.dt_h, label, heat_kw)
 
 
 async def _async_learn_heat_span(coord: Any, clean: dict[str, bool]) -> None:
@@ -5589,10 +5602,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
     def _close_fabric_interval(self) -> FabricInterval | None:
         """Close the elapsed interval for both fabric learners; advance the baseline.
 
-        The one place the baseline moves, before either learner reads it, so
-        neither compares the current state against itself whatever order they
-        run in. ``None`` -- no sample this cycle for either -- without a
-        baseline, without a trustworthy power, or outside the interval bounds.
+        The one place it moves (``FabricInterval``). ``None`` -- no sample this cycle
+        for either -- without a baseline or a trustworthy power, or outside the interval bounds.
 
         The action that governed the elapsed interval is the one in
         ``_current_action`` *right now*: the learners run before this cycle's
@@ -5600,12 +5611,9 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         the previous cycle -- exactly the interval being replayed. The old
         snapshot taken a cycle earlier was one action further back, and under
         bang-bang price scheduling that off-by-one injected a spurious residual
-        an order of magnitude above the learning signal. Measured where a meter
-        exists (v4.0.5): replaying the *commanded* power attributed every
-        delivery shortfall to the heat loss coefficient, and a configured meter
-        that is stale or contaminated leaves nothing trustworthy to replay --
-        a skipped interval loses convergence, a wrong power replayed corrupts
-        a persisted parameter.
+        an order of magnitude above the learning signal. The power is
+        ``_interval_space_power``'s (v4.0.5), whose ``None`` skips the interval:
+        a skipped one loses convergence, a wrong power replayed corrupts a persisted parameter.
         """
         now = dt_util.now()
         previous_state, previous_time = self._last_house_sample, self._last_house_sample_time
@@ -5635,10 +5643,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         the aperture's error into the heat loss, at a value that looks
         converged.
 
-        The Newton step: predicted room change is linear in UA with slope
-        ``-(T_room - T_out)·Δt / C_room``, so a residual of ``e`` degrees
-        implies ``ΔUA = -e·C_room / (ΔT·Δt)``, a multiplicative scale on the
-        configured coefficient, the right shape for two zones with one indoor
+        The Newton step is :func:`fold_house_heat_loss`'s, a multiplicative scale on
+        the configured coefficient: the right shape for two zones with one indoor
         sensor. ``interval`` is the one ``_close_fabric_interval`` closed for
         both fabric learners, or a closed counter span with its measured
         ``span_heat_kw``, whose gates held on every cycle
@@ -5726,8 +5732,6 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             return log_skip(clean, "house heat loss", "sunlit interval")
         self._fold_internal_gains(previous_time, previous_state, residual, dt_h)
 
-        # Current effective coefficient, i.e. what actually produced the
-        # prediction, so the Newton step is taken about the right point.
         step = fold_house_heat_loss(self._house_heat_loss_scale, params, residual, delta_t, dt_h)
         if step is None:
             return clean
@@ -5751,15 +5755,13 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
     async def _async_learn_interval(self, prior: ThermalState, *, slab_unsensed: bool) -> float | None:
         """The elapsed interval's learners; the slab seed.
 
-        The interval is closed once, by ``_close_fabric_interval``, before either
-        fabric learner (#2249): both replay the same window, so their order
-        decides only which fit sees the other's update first. Closing it advances
-        the baseline, so its time is read first. ``slab_unsensed``: the slab
-        advanced from ``prior`` (`_propagated_slab`), else ``None``. A heat
-        counter's span folds last, on every learner's gates (#2261).
+        The interval is closed once, before either fabric learner (``FabricInterval``,
+        #2249); closing it advances the baseline, so its time is read first.
+        ``slab_unsensed``: the slab advanced from ``prior`` (`_propagated_slab`), else
+        ``None``. A heat counter's span folds last, on every learner's gates (#2261).
         """
         prior_at = self._last_house_sample_time
-        interval = self._close_fabric_interval()
+        interval = await _closed_carrying_lower_zone(self)
         clean = {"lower": await self._async_learn_lower_floor_loss(interval)}
         clean["house"] = await self._async_learn_house_heat_loss(interval)
 
@@ -6518,12 +6520,10 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             self._floor_return_temp = floor_return.value
             slab_seed.seed(self._thermal_model, state, floor_return.value, self._pump_signals)
 
-        # The lower zone's room temperature: only a real thermometer carries
-        # information about it. The floor return is a WATER temperature,
-        # typically 3-9 K above the air, so it drives the slab estimate above
-        # and never stands in here; without a lower-floor thermometer the room
-        # temperature does (the last-resort seed below), and a repair issue
-        # says so.
+        # The lower zone: only a thermometer carries information about it (the floor return is
+        # WATER, 3-9 K above the air, and seeds the slab above). Without one the room temperature
+        # stands in (the last-resort seed below; a repair issue says so), and on two zones the
+        # learners' baseline carries the model's (``_closed_carrying_lower_zone``).
         lower_floor = reader.read(CONF_LOWER_FLOOR_TEMP_ENTITY)
         if lower_floor.ok:
             state.lower_floor_temperature = lower_floor.value
diff --git a/custom_components/heatpump_optimizer/fabric_learning.py b/custom_components/heatpump_optimizer/fabric_learning.py
index 5bb5a94312..2288b55a04 100644
--- a/custom_components/heatpump_optimizer/fabric_learning.py
+++ b/custom_components/heatpump_optimizer/fabric_learning.py
@@ -11,6 +11,7 @@ from __future__ import annotations
 
 import logging
 from collections.abc import Mapping
+from dataclasses import replace
 from datetime import datetime
 from typing import Any, NamedTuple
 
@@ -117,6 +118,15 @@ def learned_zone_temperature(
     return state.room_temperature
 
 
+def carried_lower_zone(baseline: ThermalState, opening: ThermalState, end: ThermalState | None) -> ThermalState:
+    """``baseline`` with the lower zone the model carried over the interval: the replay's ``end``, else the ``opening``'s.
+
+    For a lower zone nothing measures, whose state holds the room temperature: the value the
+    next interval's replay opens at (R11-D12-TWOZONE-NO-LOWER-LEARNER).
+    """
+    return replace(baseline, lower_floor_temperature=(end or opening).lower_floor_temperature)
+
+
 def zone_capacity(params: ThermalParameters) -> float:
     """The thermal mass the #36 and #53 folds scale a residual by (same zone)."""
     return house_loss_terms(params)[1]
diff --git a/dev/audit/harnesses/twozone_lower_carry.py b/dev/audit/harnesses/twozone_lower_carry.py
new file mode 100644
index 0000000000..7f1b8b2713
--- /dev/null
+++ b/dev/audit/harnesses/twozone_lower_carry.py
@@ -0,0 +1,111 @@
+#!/usr/bin/env python3
+"""R11-D12-TWOZONE-NO-LOWER-LEARNER: the house scale on two zones with no lower-floor sensor.
+
+    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py \
+        [--power 1.43] [--cycles 96] [--truth-scale 1.0]
+
+A closed loop of the real ``HeatPumpOptimizerCoordinator._update_current_state`` on a
+two-zone plant stepped by a frozen copy of the coordinator's own ThermalModel (its
+``house_heat_loss_scale`` set to --truth-scale), at the plant's steady state under the
+commanded --power, outdoor -3 C, dark 0.5 h cycles; the indoor sensor reads the true upper
+floor and the interval's start slab is the true one (an oracle slab, both arms alike).
+Arms: ``lower`` maps a lower-floor sensor reading the truth (the null control);
+``no_lower`` maps none, the finder's ``indoor_no_lower`` cell
+(dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py).
+
+Each arm prints one CELL line: the learned ``house_scale`` (a perfectly informed learner owes
+--truth-scale), the fabric baseline's lower zone (``coord._last_house_sample``) beside the true
+one, and the carry's mean wall time per call (``coordinator._carry_lower_zone``; ``-`` where
+the tree has no carry). Perturbation: --truth-scale 1.2 or 0.8 moves both arms' house_scale
+toward it, which a learner frozen on the no_lower arm (the losing alternative) cannot follow.
+"""
+import asyncio
+import copy
+import os
+import sys
+import time
+from dataclasses import replace
+from datetime import timedelta
+
+for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
+    os.environ.setdefault(k, "1")
+sys.path[:0] = ["tests", "custom_components"]
+argv = sys.argv[1:]
+
+
+def opt(n, d):
+    return float(argv[argv.index(n) + 1]) if n in argv else d
+
+
+P, N, SCALE = opt("--power", 1.43), int(opt("--cycles", 96)), opt("--truth-scale", 1.0)
+sys.argv = sys.argv[:1]
+import logging  # noqa: E402
+
+from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
+from homeassistant.util import dt as dt_util  # noqa: E402
+from heatpump_optimizer import coordinator as C  # noqa: E402
+from heatpump_optimizer.thermal_model import ThermalState  # noqa: E402
+
+logging.disable(logging.CRITICAL)
+OUT, DT = -3.0, 0.5
+spent = []
+_carry = getattr(C, "_carry_lower_zone", None)
+if _carry is not None:
+    async def _timed(*a, **k):
+        t0 = time.perf_counter()
+        try:
+            return await _carry(*a, **k)
+        finally:
+            spent.append(time.perf_counter() - t0)
+    C._carry_lower_zone = _timed
+
+
+def read(hass, entity, value):
+    hass.states.set(entity, FakeState(str(round(value, 3)), attributes={"unit_of_measurement": "°C"}))
+
+
+def arm(name, lower):
+    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
+           "outdoor_temp_entity": "sensor.outdoor", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0}
+    if lower:
+        cfg["lower_floor_temp_entity"] = "sensor.lower"
+    hass = FakeHass()
+    coord = C.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg, entry_id=f"tlc_{name}"))
+    assert coord._ctx._thermal_params.two_zone_enabled
+    truth_model = copy.deepcopy(coord._thermal_model)
+    truth_model.params = replace(truth_model.params, house_heat_loss_scale=SCALE)
+    truth = ThermalState(room_temperature=20.0, upper_floor_temperature=20.0, lower_floor_temperature=20.0,
+                         slab_temperature=24.0, outdoor_temperature=OUT)
+    for _ in range(3000):
+        truth = truth_model.simulate_step(truth, P, OUT, wind_speed=0.0, precipitation=0.0, solar_radiation=0.0,
+                                          dt_hours=DT, hour_of_day=1.0)
+    truth = replace(truth, room_temperature=truth.upper_floor_temperature)
+    t = dt_util.now().replace(hour=1, minute=0, second=0, microsecond=0)
+    spent.clear()
+    prev = None
+    for _ in range(N):
+        read(hass, "sensor.outdoor", OUT)
+        read(hass, "sensor.indoor", truth.upper_floor_temperature)
+        if lower:
+            read(hass, "sensor.lower", truth.lower_floor_temperature)
+        dt_util.freeze(t)
+        if coord._last_house_sample is not None and prev is not None:
+            coord._last_house_sample = replace(coord._last_house_sample, slab_temperature=prev.slab_temperature)
+        coord._current_action = {"power": P}
+        asyncio.run(coord._update_current_state())
+        prev = truth
+        w = coord._current_weather()
+        truth = truth_model.simulate_step(truth, P, OUT, wind_speed=w[0], precipitation=w[1], solar_radiation=0.0,
+                                          dt_hours=DT, hour_of_day=t.hour + t.minute / 60.0)
+        truth = replace(truth, room_temperature=truth.upper_floor_temperature)
+        t += timedelta(hours=DT)
+    dt_util.freeze(None)
+    carry = f"{1e3 * sum(spent) / len(spent):.3f}ms/{len(spent)}" if spent else "-"
+    print(f"CELL {name}\thouse_scale={coord._house_heat_loss_scale:.4f}\ttruth_scale={SCALE}"
+          f"\tbaseline_lower={coord._last_house_sample.lower_floor_temperature:.3f}"
+          f"\ttrue_lower={truth.lower_floor_temperature:.3f}\ttrue_upper={truth.upper_floor_temperature:.3f}"
+          f"\tcarry={carry}\tpower={P}\tcycles={N}")
+
+
+arm("lower", True)
+arm("no_lower", False)
diff --git a/dev/programme/delivery/4252.md b/dev/programme/delivery/4252.md
new file mode 100644
index 0000000000..6a9c9beb80
--- /dev/null
+++ b/dev/programme/delivery/4252.md
@@ -0,0 +1 @@
+- [#4252](https://github.com/tvofi/heatpump_optimizer/pull/4252) — **open**, Closes R11-D12-TWOZONE-NO-LOWER-LEARNER and builds its Carry 0 (moved from R11-D12-no-indoor-lower-floor, item 9d280c72) (R11-D12-TWOZONE-NO-LOWER-LEARNER)
diff --git a/tests/closures.json b/tests/closures.json
index acc81a7bda..f7af34bdfd 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -6508,6 +6508,7 @@
    "dev/audit/harnesses/thermal_parity.py",
    "dev/audit/harnesses/throwaway_git_sites.sh",
    "dev/audit/harnesses/tick_owed_p2_readers.py",
+   "dev/audit/harnesses/twozone_lower_carry.py",
    "dev/audit/harnesses/ux10_flow_into_model.py",
    "dev/audit/harnesses/ux5_idle_codes.py",
    "dev/audit/harnesses/ux5_idle_codes_sites.py",
diff --git a/tests/features_model.py b/tests/features_model.py
index e70a1ad022..fab975741f 100644
--- a/tests/features_model.py
+++ b/tests/features_model.py
@@ -2708,7 +2708,7 @@ def _hw_step(*args):
 
 
 async def _hw_interval(coord, *args):
-    _hw_calls.append((args[5], "replay"))
+    _hw_calls.append((args[4], "replay"))
     return await _hw_real[1](coord, *args)
 
 
@@ -2759,4 +2759,171 @@ _hw_first = _hw_host._sysid.samples[0]
 R.check("the interval's measured heat reaches sysid's booking: the sample it began at reads it, flagged",
         _hw_first.power_kw == 4.2 and _hw_first.measured, f"{_hw_host._sysid.samples[:2]} phase={_hw_host._sysid.phase}")
 
+# R11-D12-TWOZONE-NO-LOWER-LEARNER: on two zones with no lower-floor sensor configured, the
+# fabric baseline's lower zone is the model's, carried by each interval's replay
+# (``_closed_carrying_lower_zone``). The state's room-temperature stand-in opened every
+# replay about 1 K cold, and the house scale learnt the missing heat as loss. Below, a
+# closed loop of the real ``_update_current_state`` runs on a plant stepped by a frozen
+# copy of the coordinator's own model, so a learner that reads it right owes scale 1.0.
+R.section("R11-D12-TWOZONE-NO-LOWER-LEARNER: the unsensed lower zone carried by the replay")
+import copy as _tl_copy  # noqa: E402
+from heatpump_optimizer import coordinator as _tl_cm  # noqa: E402
+from harness import FakeState as _TlState  # noqa: E402
+
+_TL_OUT, _TL_DT, _TL_P = -3.0, 0.5, 1.43  # the finder's warmest arm: its true lower floor ~1 K above the upper
+_TL_T0 = _NlDatetime(2026, 2, 1, 1, 0, 0, tzinfo=_NL_UTC)
+
+
+def _tl_read(c, entity, value):
+    c.hass.states.set(entity, _TlState(str(round(value, 3)), attributes={"unit_of_measurement": "\u00b0C"}))
+
+
+def _tl_loop(cycles, *, lower_sensor, truth_scale=1.0):
+    """``(house scale, baseline lower, true lower)`` after ``cycles`` real cycles at steady state."""
+    cfg = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
+           "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0}
+    if lower_sensor:
+        cfg["lower_floor_temp_entity"] = "sensor.lower"
+    c = _t2_coord(**cfg)
+    truth_model = _tl_copy.deepcopy(c._thermal_model)
+    truth_model.params = replace(truth_model.params, house_heat_loss_scale=truth_scale)
+    truth = _NlState(room_temperature=20.0, upper_floor_temperature=20.0, lower_floor_temperature=20.0,
+                     slab_temperature=24.0, outdoor_temperature=_TL_OUT)
+    for _ in range(3000):
+        truth = truth_model.simulate_step(truth, _TL_P, _TL_OUT, wind_speed=0.0, precipitation=0.0,
+                                          solar_radiation=0.0, dt_hours=_TL_DT, hour_of_day=1.0)
+    truth = replace(truth, room_temperature=truth.upper_floor_temperature)
+    t, prev = _TL_T0, None
+    try:
+        for _ in range(cycles):
+            _tl_read(c, "sensor.outdoor", _TL_OUT)
+            _tl_read(c, "sensor.indoor", truth.upper_floor_temperature)
+            if lower_sensor:
+                _tl_read(c, "sensor.lower", truth.lower_floor_temperature)
+            _nl_dt.freeze(t)
+            if c._last_house_sample is not None and prev is not None:  # an oracle slab, every row alike
+                c._last_house_sample = replace(c._last_house_sample, slab_temperature=prev.slab_temperature)
+            c._current_action = {"power": _TL_P}
+            _nl_aio.run(c._update_current_state())
+            wind, rain = c._current_weather()
+            prev, truth = truth, truth_model.simulate_step(
+                truth, _TL_P, _TL_OUT, wind_speed=wind, precipitation=rain, solar_radiation=0.0,
+                dt_hours=_TL_DT, hour_of_day=t.hour + t.minute / 60.0)
+            truth = replace(truth, room_temperature=truth.upper_floor_temperature)
+            t += timedelta(hours=_TL_DT)
+    finally:
+        _nl_dt.freeze(None)
+    return c._house_heat_loss_scale, c._last_house_sample.lower_floor_temperature, truth.lower_floor_temperature
+
+
+_tl_rows = {
+    "two-zone, no lower sensor": _tl_loop(192, lower_sensor=False),
+    "two-zone, lower sensor (null)": _tl_loop(192, lower_sensor=True),
+}
+_tl_scale, _tl_lower, _tl_true = _tl_rows["two-zone, no lower sensor"]
+R.check(
+    "R11-D12-TWOZONE-NO-LOWER-LEARNER: with no lower-floor sensor the house scale holds at the plant's "
+    "1.0 over 96 h of cycles, as the mapped sensor's row does, and the baseline's lower zone is the true one",
+    abs(_tl_scale - 1.0) < 0.01 and abs(_tl_lower - _tl_true) < 0.05
+    and abs(_tl_rows["two-zone, lower sensor (null)"][0] - 1.0) < 0.01,
+    "\n".join(f"{k}: scale {v[0]:.4f} baseline lower {v[1]:.3f} true {v[2]:.3f}" for k, v in _tl_rows.items()),
+)
+
+
+# The D12 matrix of the carry (zones x lower-floor sensor x indoor x floor return x heat
+# meter x interval), one closed interval each: who is carried, from what, and the interval
+# both learners replay handed on unchanged. ``_replay_interval`` is spied; the replay itself
+# is the closed loop's above.
+from heatpump_optimizer.fabric_learning import carried_lower_zone as _tl_carried  # noqa: E402
+
+_TL_END = _NlState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=22.4,
+                   slab_temperature=27.0, outdoor_temperature=-5.0)
+
+
+def _tl_carry(*, two_zone=True, lower=False, indoor=True, opened=True, gap_h=0.5, replay=_TL_END, **config):
+    """``(baseline lower, replays, interval handed on unchanged, heat kW replayed)`` after one close at _NL_T1."""
+    cfg = {"outdoor_temp_entity": "sensor.outdoor", **config}
+    if two_zone:
+        cfg.update(upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=8.0)
+    if lower:
+        cfg["lower_floor_temp_entity"] = "sensor.lower"
+    if indoor:
+        cfg["indoor_temp_entity"] = "sensor.indoor"
+    c = _t2_coord(**cfg)
+    c._current_action = {"power": 2.0}
+    c._current_state = replace(_NL_STATE, lower_floor_temperature=20.6)  # the opening's (an earlier carry)
+    if opened:
+        _nl_dt.freeze(_NL_T1 - timedelta(hours=gap_h))
+        try:
+            c._close_fabric_interval()
+        finally:
+            _nl_dt.freeze(None)
+    c._current_state = replace(_NL_STATE, lower_floor_temperature=21.0)  # the room stand-in
+    calls, seen, real = [], {}, (_nl_cm._replay_interval, c._close_fabric_interval)
+
+    async def spy(coord, state, power, start, dt_h, label, heat_kw):
+        calls.append((label, heat_kw))
+        return replay
+
+    def close():
+        seen["interval"] = real[1]()
+        return seen["interval"]
+
+    _nl_cm._replay_interval, c._close_fabric_interval = spy, close
+    try:
+        handed = _nl_at(c, lambda: _nl_aio.run(_nl_cm._closed_carrying_lower_zone(c)))
+    finally:
+        _nl_cm._replay_interval = real[0]
+    return (c._last_house_sample.lower_floor_temperature, len(calls), handed is seen["interval"],
+            calls[0][1] if calls else None)
+
+
+_TL_CARRY_ROWS = {
+    "one zone, no lower sensor": dict(two_zone=False),
+    "two-zone, lower sensor": dict(lower=True),
+    "two-zone, lower sensor, floor return": dict(lower=True, floor_return_temp_entity="sensor.ret"),
+    "two-zone, no lower sensor, first close": dict(opened=False),
+    "two-zone, no lower sensor": dict(),
+    "two-zone, no lower sensor, no indoor": dict(indoor=False),
+    "two-zone, no lower sensor, floor return": dict(floor_return_temp_entity="sensor.ret"),
+    "two-zone, no lower sensor, no interval (10 h gap)": dict(gap_h=10.0),
+    "two-zone, no lower sensor, replay failed": dict(replay=None),
+}
+_tl_carry_rows = {k: _tl_carry(**v) for k, v in _TL_CARRY_ROWS.items()}
+_tl_meter = _nl_cm._interval_measured_heat_kw
+_nl_cm._interval_measured_heat_kw = lambda coord: 3.1
+try:
+    _tl_carry_rows["two-zone, no lower sensor, house heat meter"] = _tl_carry()
+finally:
+    _nl_cm._interval_measured_heat_kw = _tl_meter
+_TL_KEPT = (21.0, 0, True, None)  # the stand-in snapshotted, no replay: the tree before the fix
+R.check(
+    "R11-D12-TWOZONE-NO-LOWER-LEARNER: only two zones with no lower-floor sensor carry the baseline's "
+    "lower zone -- the interval's replay end, an indoor entity or not, a floor return or not, the house "
+    "meter's heat replayed; with no interval or a failed replay the opening's holds; the first close, "
+    "one zone and a mapped lower sensor keep the stand-in and replay nothing; every row hands the "
+    "learners the interval it closed",
+    _tl_carry_rows == {
+        "one zone, no lower sensor": _TL_KEPT, "two-zone, lower sensor": _TL_KEPT,
+        "two-zone, lower sensor, floor return": _TL_KEPT,
+        "two-zone, no lower sensor, first close": _TL_KEPT,
+        "two-zone, no lower sensor": (22.4, 1, True, None),
+        "two-zone, no lower sensor, no indoor": (22.4, 1, True, None),
+        "two-zone, no lower sensor, floor return": (22.4, 1, True, None),
+        "two-zone, no lower sensor, no interval (10 h gap)": (20.6, 0, True, None),
+        "two-zone, no lower sensor, replay failed": (20.6, 1, True, None),
+        "two-zone, no lower sensor, house heat meter": (22.4, 1, True, 3.1),
+    },
+    "\n".join(f"{k}: {v}" for k, v in _tl_carry_rows.items()),
+)
+_tl_base = replace(_NL_STATE, lower_floor_temperature=21.0)
+R.check(
+    "carried_lower_zone moves the baseline's lower zone alone: to the replay's end, else the opening's",
+    _tl_carried(_tl_base, replace(_NL_STATE, lower_floor_temperature=20.6), _TL_END)
+    == replace(_tl_base, lower_floor_temperature=22.4)
+    and _tl_carried(_tl_base, replace(_NL_STATE, lower_floor_temperature=20.6), None)
+    == replace(_tl_base, lower_floor_temperature=20.6),
+    "",
+)
+
 sys.exit(R.close("FEATURE CHECKS (MODEL SEAM)"))
diff --git a/tests/seam_map.json b/tests/seam_map.json
index 28771a0be9..df643dc02f 100644
--- a/tests/seam_map.json
+++ b/tests/seam_map.json
@@ -244,6 +244,7 @@
   "coordinator._observe_heat_energy": "core",
   "coordinator._note_solve_failure": "core",
   "coordinator._power_windows": "views",
+  "coordinator._closed_carrying_lower_zone": "learning",
   "coordinator._propagated_slab": "learning",
   "coordinator._replay_fabric": "learning",
   "coordinator._replay_gate": "learning",
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 95a1d4a8a3..548133385c 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16946,
+ "class_excess_loc": 16943,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -12,13 +12,13 @@
  "import_cycle_modules": 0,
  "in_function_copies": 10,
  "max_cc": 44,
- "max_class_loc": 7568,
+ "max_class_loc": 7555,
  "max_method_loc": 361,
  "methods_over_150": 14,
  "methods_over_200": 6,
  "module_excess_loc": 21577,
  "name_kept_members": 38,
- "recorded_at": "a5dbe3d3a034ea81adbedcbfd967bed407465dd1",
+ "recorded_at": "dc0facbae733e874449a7733d8f349964c8c68a0",
  "seam_cut_total": 415,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
