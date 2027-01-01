"""D1.M5 continuation sweep over the 116 remaining d1-excepts handlers not entered in m5_excepts_sweep.py.

Metric: count of the 116 remaining d1-excepts handler bodies directly entered under injected faults (plus any unreached sites printed verbatim).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m5_remaining_sweep.py
Expected: RESULT target=116 count | RESULT examined=116 count | RESULT not_reached=0 count (tolerance: exact)
Perturbation: --perturb skips fault injection for thermal_model/accuracy/optimizer/worker_pipe handlers, dropping examined count.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import ast
import asyncio
import importlib.util
import io
import logging
import pickle
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import aiohttp
import numpy as np
import voluptuous as vol

sys.path.insert(0, "custom_components")
import heatpump_optimizer as init_mod
from homeassistant.data_entry_flow import AbortFlow
from homeassistant.helpers.update_coordinator import UpdateFailed
from heatpump_optimizer import (
    accuracy,
    arbiter_record,
    assistant,
    assistant_flow,
    circulation,
    comfort_learning,
    config_flow,
    const,
    coordinator,
    cop_law,
    debugger,
    defrost,
    dhw_learning,
    dhw_planner,
    dhw_schedule,
    diagnostics,
    draw_range,
    drift,
    driving_grade,
    emitter_learning,
    emitters,
    entry_config,
    fabric_learning,
    fault_log,
    fd_gradient,
    flow_lift,
    freq_control,
    grid_fee,
    issued_forecasts,
    ledger,
    optimizer,
    price_model,
    process_worker,
    pump_arbiter,
    pump_mode,
    pump_slots,
    quiet_windows,
    replay_doc,
    room_history,
    room_source,
    services,
    setup_history,
    slab_keep,
    solve_gate,
    solve_pipeline,
    store_schema,
    sysid,
    tank_memory,
    tariff,
    thermal_learning,
    thermal_model,
    wear,
    wood_fuel,
    worker_pipe,
    zone_flow,
)

PKG = Path("custom_components/heatpump_optimizer")
NOW = datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)

TARGETS: tuple[str, ...] = (
    "custom_components/heatpump_optimizer/__init__.py:165 narrow _take_fresh_handover",
    "custom_components/heatpump_optimizer/__init__.py:313 broad async_setup_entry",
    "custom_components/heatpump_optimizer/accuracy.py:509 narrow AccuracyTracker.from_dict",
    "custom_components/heatpump_optimizer/accuracy.py:517 narrow AccuracyTracker.from_dict",
    "custom_components/heatpump_optimizer/accuracy.py:525 narrow AccuracyTracker.from_dict",
    "custom_components/heatpump_optimizer/accuracy.py:534 narrow AccuracyTracker.from_dict",
    "custom_components/heatpump_optimizer/accuracy.py:583 narrow plan_promise",
    "custom_components/heatpump_optimizer/arbiter_record.py:309 narrow load_record",
    "custom_components/heatpump_optimizer/assistant.py:445 narrow _validate_zones",
    "custom_components/heatpump_optimizer/assistant_flow.py:153 narrow async_answer_from_ai_task",
    "custom_components/heatpump_optimizer/assistant_flow.py:156 narrow async_answer_from_ai_task",
    "custom_components/heatpump_optimizer/assistant_flow.py:263 narrow build_entry_brief",
    "custom_components/heatpump_optimizer/assistant_flow.py:530 narrow OptionsAssistantMixin.async_step_assistant",
    "custom_components/heatpump_optimizer/assistant_flow.py:534 narrow OptionsAssistantMixin.async_step_assistant",
    "custom_components/heatpump_optimizer/assistant_flow.py:556 narrow OptionsAssistantMixin._render_assistant_export",
    "custom_components/heatpump_optimizer/assistant_flow.py:714 narrow ConfigAssistantMixin.async_step_assistant_setup_ai_task",
    "custom_components/heatpump_optimizer/circulation.py:120 broad command",
    "custom_components/heatpump_optimizer/comfort_learning.py:293 narrow ComfortLearner.from_dict",
    "custom_components/heatpump_optimizer/comfort_learning.py:304 narrow ComfortLearner.from_dict",
    "custom_components/heatpump_optimizer/config_flow.py:2536 broad _omit_unstored_computed",
    "custom_components/heatpump_optimizer/config_flow.py:763 broad _prefilled_values",
    "custom_components/heatpump_optimizer/coordinator.py:1490 narrow _await_process",
    "custom_components/heatpump_optimizer/coordinator.py:1571 broad _with_sensor_advisor",
    "custom_components/heatpump_optimizer/coordinator.py:1643 narrow _await_optimize",
    "custom_components/heatpump_optimizer/coordinator.py:1654 narrow _await_optimize",
    "custom_components/heatpump_optimizer/coordinator.py:1872 narrow CoordinatorDiagnostics.of",
    "custom_components/heatpump_optimizer/coordinator.py:1876 broad CoordinatorDiagnostics.of",
    "custom_components/heatpump_optimizer/coordinator.py:1970 narrow _thermal_param_changes",
    "custom_components/heatpump_optimizer/coordinator.py:3873 narrow HeatPumpOptimizerCoordinator._async_update_data",
    "custom_components/heatpump_optimizer/coordinator.py:3880 broad HeatPumpOptimizerCoordinator._async_update_data",
    "custom_components/heatpump_optimizer/coordinator.py:3960 narrow HeatPumpOptimizerCoordinator._async_first_refresh_light",
    "custom_components/heatpump_optimizer/coordinator.py:3962 broad HeatPumpOptimizerCoordinator._async_first_refresh_light",
    "custom_components/heatpump_optimizer/coordinator.py:4494 narrow HeatPumpOptimizerCoordinator._fetch_tibber_prices",
    "custom_components/heatpump_optimizer/coordinator.py:4496 narrow HeatPumpOptimizerCoordinator._fetch_tibber_prices",
    "custom_components/heatpump_optimizer/coordinator.py:4498 broad HeatPumpOptimizerCoordinator._fetch_tibber_prices",
    "custom_components/heatpump_optimizer/coordinator.py:7088 broad HeatPumpOptimizerCoordinator._record_accuracy",
    "custom_components/heatpump_optimizer/coordinator.py:7621 broad HeatPumpOptimizerCoordinator._maybe_refresh_price_tile",
    "custom_components/heatpump_optimizer/cop_law.py:185 narrow map_from_config",
    "custom_components/heatpump_optimizer/debugger.py:1037 narrow DebugCollector.async_bundle",
    "custom_components/heatpump_optimizer/debugger.py:1039 broad DebugCollector.async_bundle",
    "custom_components/heatpump_optimizer/debugger.py:1058 broad DebugCollector._async_history",
    "custom_components/heatpump_optimizer/debugger.py:562 narrow run_self_tests",
    "custom_components/heatpump_optimizer/debugger.py:564 broad run_self_tests",
    "custom_components/heatpump_optimizer/debugger.py:852 narrow DebugCollector.record_solve",
    "custom_components/heatpump_optimizer/debugger.py:993 narrow DebugCollector.async_bundle",
    "custom_components/heatpump_optimizer/defrost.py:519 narrow DefrostDerate.from_dict._grid_of",
    "custom_components/heatpump_optimizer/dhw_learning.py:519 broad DhwProfileLearner.async_load_profile",
    "custom_components/heatpump_optimizer/dhw_learning.py:603 narrow DhwProfileLearner._restore_daytypes",
    "custom_components/heatpump_optimizer/dhw_planner.py:1396 broad DhwPlanner._plan_dhw_min_cost",
    "custom_components/heatpump_optimizer/dhw_schedule.py:472 narrow windows_in_force",
    "custom_components/heatpump_optimizer/diagnostics.py:377 broad _coordinator_snapshot",
    "custom_components/heatpump_optimizer/draw_range.py:416 narrow _stored_map",
    "custom_components/heatpump_optimizer/drift.py:458 narrow _positive_definite",
    "custom_components/heatpump_optimizer/drift.py:88 narrow comparable_ts",
    "custom_components/heatpump_optimizer/driving_grade.py:94 narrow stored_book.record",
    "custom_components/heatpump_optimizer/emitter_learning.py:627 narrow _load_learner",
    "custom_components/heatpump_optimizer/emitter_learning.py:926 narrow EmitterLearner.covariance",
    "custom_components/heatpump_optimizer/emitters.py:730 narrow loop_stopped",
    "custom_components/heatpump_optimizer/fabric_learning.py:451 narrow restored_gains_profile",
    "custom_components/heatpump_optimizer/fault_log.py:163 narrow flag_text",
    "custom_components/heatpump_optimizer/fd_gradient.py:238 narrow _linux_loaded_libraries",
    "custom_components/heatpump_optimizer/fd_gradient.py:261 narrow _darwin_loaded_libraries",
    "custom_components/heatpump_optimizer/fd_gradient.py:277 narrow _bind_handle",
    "custom_components/heatpump_optimizer/fd_gradient.py:281 narrow _bind_handle",
    "custom_components/heatpump_optimizer/fd_gradient.py:287 narrow _bind_handle",
    "custom_components/heatpump_optimizer/flow_lift.py:483 narrow FlowCurveBias.from_dict",
    "custom_components/heatpump_optimizer/freq_control.py:348 narrow FrequencyMap.from_dict",
    "custom_components/heatpump_optimizer/grid_fee.py:331 narrow GridFeeSchedule.from_config",
    "custom_components/heatpump_optimizer/grid_fee.py:548 narrow apply_catalog",
    "custom_components/heatpump_optimizer/issued_forecasts.py:308 narrow repair_row",
    "custom_components/heatpump_optimizer/ledger.py:539 narrow _amount",
    "custom_components/heatpump_optimizer/optimizer.py:1532 broad _lbfgsb_restart",
    "custom_components/heatpump_optimizer/optimizer.py:2885 broad _solver_status",
    "custom_components/heatpump_optimizer/optimizer.py:4087 broad HeatPumpOptimizer._co_optimize",
    "custom_components/heatpump_optimizer/optimizer.py:4911 broad HeatPumpOptimizer._solve_space",
    "custom_components/heatpump_optimizer/optimizer.py:5368 broad HeatPumpOptimizer._solve_space_only",
    "custom_components/heatpump_optimizer/optimizer.py:765 broad _commit_runs",
    "custom_components/heatpump_optimizer/price_model.py:127 narrow _stored_rows",
    "custom_components/heatpump_optimizer/price_model.py:141 narrow _stored_counts",
    "custom_components/heatpump_optimizer/process_worker.py:25 narrow _bootstrap",
    "custom_components/heatpump_optimizer/process_worker.py:74 narrow run_worker",
    "custom_components/heatpump_optimizer/process_worker.py:76 broad run_worker",
    "custom_components/heatpump_optimizer/process_worker.py:85 broad run_worker",
    "custom_components/heatpump_optimizer/pump_arbiter.py:1500 broad _write",
    "custom_components/heatpump_optimizer/pump_mode.py:386 broad write_mode",
    "custom_components/heatpump_optimizer/pump_slots.py:54 narrow observed",
    "custom_components/heatpump_optimizer/quiet_windows.py:755 narrow overlap_problem",
    "custom_components/heatpump_optimizer/room_history.py:210 narrow _unpack",
    "custom_components/heatpump_optimizer/room_source.py:321 narrow states_for",
    "custom_components/heatpump_optimizer/services.py:1023 narrow handle_assign_entity",
    "custom_components/heatpump_optimizer/services.py:1507 narrow _entry_brief",
    "custom_components/heatpump_optimizer/services.py:1541 narrow handle_suggest_settings",
    "custom_components/heatpump_optimizer/services.py:514 narrow _refuse_quiet",
    "custom_components/heatpump_optimizer/setup_history.py:277 broad async_check_inputs",
    "custom_components/heatpump_optimizer/slab_keep.py:53 broad SlabKeep.async_first_seed",
    "custom_components/heatpump_optimizer/solve_gate.py:397 narrow what_if_time",
    "custom_components/heatpump_optimizer/solve_pipeline.py:132 broad SolvePipeline.run_solve",
    "custom_components/heatpump_optimizer/store.py:70 narrow <module>",
    "custom_components/heatpump_optimizer/store_schema.py:84 narrow _parses",
    "custom_components/heatpump_optimizer/sysid.py:2267 broad SystemIdentification._finish",
    "custom_components/heatpump_optimizer/sysid.py:2396 narrow SystemIdentification.identify",
    "custom_components/heatpump_optimizer/sysid.py:2507 narrow SystemIdentification.identify",
    "custom_components/heatpump_optimizer/sysid.py:2521 narrow SystemIdentification.identify",
    "custom_components/heatpump_optimizer/sysid.py:883 narrow _lm_solve",
    "custom_components/heatpump_optimizer/tank_memory.py:187 broad TankMemory.async_restore",
    "custom_components/heatpump_optimizer/tariff.py:553 narrow _stored_peaks",
    "custom_components/heatpump_optimizer/thermal_learning.py:244 narrow _stored_learner",
    "custom_components/heatpump_optimizer/thermal_learning.py:313 narrow _refuses_non_finite.guarded",
    "custom_components/heatpump_optimizer/thermal_learning.py:756 broad ThermalLearning.track_comfort",
    "custom_components/heatpump_optimizer/thermal_model.py:165 narrow _holiday_dhw_windows",
    "custom_components/heatpump_optimizer/thermal_model.py:3088 narrow ThermalModel.internal_gains_at",
    "custom_components/heatpump_optimizer/wear.py:233 narrow StartCounter.from_dict",
    "custom_components/heatpump_optimizer/wood_fuel.py:377 narrow _slot_liters_and_hours",
    "custom_components/heatpump_optimizer/worker_pipe.py:123 narrow send_job",
    "custom_components/heatpump_optimizer/zone_flow.py:167 narrow ZoneEditor.groups",
    "custom_components/heatpump_optimizer/zone_flow.py:350 narrow save_suggested",
)


class _Obj:
    """Weak-referenceable bag for fake HA objects."""

    def __init__(self, **kw: object) -> None:
        self.__dict__.update(kw)


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


def _handler_body_lines() -> dict[tuple[str, int], set[int]]:
    mapping: dict[tuple[str, int], set[int]] = {}
    for p in sorted(PKG.glob("*.py")):
        rel = p.as_posix()
        tree = ast.parse(p.read_text())
        for n in ast.walk(tree):
            if isinstance(n, ast.ExceptHandler):
                body_lines: set[int] = set()
                for stmt in n.body:
                    for child in ast.walk(stmt):
                        ln = getattr(child, "lineno", None)
                        if ln is not None:
                            body_lines.add(ln)
                mapping[(rel, n.lineno)] = body_lines
    return mapping


def _safe(fn: object) -> None:
    try:
        fn()  # type: ignore[operator]
    except Exception:
        pass


async def _asafe(coro: object) -> None:
    try:
        await coro  # type: ignore[misc]
    except Exception:
        pass


class _BytesStream:
    def __init__(self, data: bytes) -> None:
        self._buf = io.BytesIO(data)

    @property
    def buffer(self) -> io.BytesIO:
        return self._buf


class _Unkeyable:
    __hash__ = None  # type: ignore[assignment]


class _FakeStore:
    def __init__(self, err: Exception) -> None:
        self._err = err
        self.bounded: list[str] = []

    async def async_load(self) -> object:
        raise self._err


def _make_hass(tmp_dir: str) -> _Obj:
    return _Obj(
        data={},
        config=_Obj(
            latitude=59.3,
            longitude=18.0,
            language="en",
            time_zone="UTC",
            components={"recorder"},
            path=lambda *a: os.path.join(tmp_dir, *a),
        ),
        states=_Obj(get=lambda _e: None, async_all=lambda *_a: []),
        services=_Obj(async_call=AsyncMock(side_effect=RuntimeError("svc"))),
        async_add_executor_job=lambda fn, *a: asyncio.get_running_loop().run_in_executor(None, fn, *a),
        async_add_import_executor_job=lambda fn, *a: asyncio.sleep(0, result=fn(*a)),
        config_entries=_Obj(
            async_entries=lambda _d=None: [],
            async_update_entry=lambda *_a, **_kw: None,
        ),
    )


async def _exercise_remaining(perturb: bool, tmp_dir: str, blk_errors: list[str]) -> None:
    hass = _make_hass(tmp_dir)
    entry = _Obj(
        entry_id="e_rem",
        data={},
        options={},
        title="Test",
        version=1,
        minor_version=1,
        runtime_data=None,
        async_on_unload=lambda _cb: None,
        async_create_background_task=lambda *_a, **_kw: None,
        modified_at=NOW,
    )
    params = thermal_model.ThermalParameters.from_config({})
    model = thermal_model.ThermalModel(params)
    opt = optimizer.HeatPumpOptimizer(model, optimizer.OptimizationConfig())
    ctx_a = _Obj(
        optional_entity_keys=(),
        option_fields=(),
        multiline_text=lambda: None,
        in_force=lambda _e: {},
    )

    async def _blk(name: str, fn: object) -> None:
        try:
            r = fn()  # type: ignore[operator]
            if asyncio.iscoroutine(r):
                await r
        except Exception as exc:
            blk_errors.append(f"{name}: {type(exc).__name__}: {exc}")

    async def _b_init() -> None:
        init_mod._plan_handovers(hass)["e_rem"] = {"plan": 1}
        init_mod._handover_stamps(hass)["e_rem"] = "not-a-datetime"
        init_mod._take_fresh_handover(hass, "e_rem", 15.0)
        fake_c = _Obj(
            integration_version="",
            async_config_entry_first_refresh=AsyncMock(side_effect=RuntimeError("stop-after-313")),
        )
        with (
            patch.object(coordinator, "HeatPumpOptimizerCoordinator", return_value=fake_c),
            patch.object(coordinator, "async_register_worker_shutdown", lambda *_a: None),
            patch.object(init_mod, "async_get_integration", AsyncMock(side_effect=RuntimeError("no-integ"))),
        ):
            await _asafe(init_mod.async_setup_entry(hass, entry))

    def _b_accuracy() -> None:
        accuracy.AccuracyTracker.from_dict({
            "lead_sigma": {"1": "bad", "notfloat": 1.0},
            "lead_counts": {"1": "bad", "notfloat": 2},
            "lead_pending": [["only-one"]],
        })
        if not perturb:
            accuracy.plan_promise(NOW, 0.25, [20.0, 20.0], ["bad"], [], [1.0])

    async def _b_arbiter_record() -> None:
        st = _Obj(bounded=[], async_load=AsyncMock(return_value={"written": {"space_setpoint": [20.0]}}))
        await arbiter_record.load_record(arbiter_record.ArbiterState(), lambda: st, hass)

    def _b_assistant() -> None:
        z_item = _Obj(context={"zones": []})
        with patch.object(assistant.zone_answers, "suggested_answers", side_effect=ValueError("bad zones")):
            assistant._validate_zones(z_item, "bad")

    async def _b_assistant_flow() -> None:
        with patch.object(assistant_flow, "ai_task_available", return_value=True):
            h_val = _Obj(services=_Obj(async_call=AsyncMock(side_effect=vol.Invalid("no struct"))))
            await _asafe(assistant_flow.async_answer_from_ai_task(h_val, "ai_task.x", "inst", ("k",)))
            h_to = _Obj(services=_Obj(async_call=AsyncMock(side_effect=TimeoutError("to"))))
            await _asafe(assistant_flow.async_answer_from_ai_task(h_to, "ai_task.x", "inst", ("k",)))

        cat_with_z = _Obj(items={const.CONF_ZONE_GROUPS: _Obj()})
        with (
            patch.object(assistant_flow, "build_entry_catalog", return_value=cat_with_z),
            patch.object(assistant_flow.diagnostics, "redacted_published_sections", return_value={}),
            patch.object(assistant_flow.assistant, "build_tuning_brief", side_effect=[ValueError("too big"), {"ok": 1}]),
            patch.object(assistant_flow.assistant, "without_zones", return_value=_Obj(items={})),
            patch.object(assistant_flow.assistant, "render_tuning_prompt", return_value="prompt"),
        ):
            assistant_flow.build_entry_brief(hass, entry, ctx_a, {}, now=NOW)

        opt_mix = object.__new__(assistant_flow.OptionsAssistantMixin)
        opt_mix.hass = hass
        opt_mix._entry = entry
        opt_mix._assistant_ctx = ctx_a
        opt_mix._current = {}
        opt_mix.async_show_form = lambda **kw: kw
        with (
            patch.object(assistant_flow, "assistant_source", return_value=("", "ai_task.x", None)),
            patch.object(assistant_flow, "sole_ai_task_entity", return_value="ai_task.x"),
            patch.object(assistant_flow.settings_index, "load_translations", AsyncMock(return_value={})),
            patch.object(assistant_flow, "build_entry_brief", side_effect=ValueError("brief fail")),
            patch.object(assistant_flow, "brief_failure", return_value={"reason": "x"}),
            patch.object(assistant_flow, "_answer_schema", return_value=vol.Schema({})),
            patch.object(assistant_flow, "ai_task_available", return_value=False),
            patch.object(assistant_flow, "transport_errors", return_value={"base": "err"}),
        ):
            await opt_mix.async_step_assistant({assistant.AI_TASK_FIELD: "ai_task.x"})
        with (
            patch.object(assistant_flow, "assistant_source", return_value=("", "ai_task.x", None)),
            patch.object(assistant_flow, "sole_ai_task_entity", return_value="ai_task.x"),
            patch.object(assistant_flow.settings_index, "load_translations", AsyncMock(return_value={})),
            patch.object(assistant_flow, "build_entry_brief", return_value=(_Obj(items={"k": 1}), {}, "p")),
            patch.object(assistant_flow, "async_answer_from_ai_task", AsyncMock(side_effect=assistant_flow.AssistantTransportError("failed"))),
            patch.object(opt_mix, "_render_assistant_export", AsyncMock(return_value={"ok": 1})),
            patch.object(assistant_flow, "transport_errors", return_value={"base": "err"}),
        ):
            await opt_mix.async_step_assistant({assistant.AI_TASK_FIELD: "ai_task.x"})

        cfg_mix = object.__new__(assistant_flow.ConfigAssistantMixin)
        cfg_mix.hass = hass
        cfg_mix.async_show_form = lambda **kw: kw
        with (
            patch.object(assistant_flow.assistant, "build_setup_brief", return_value={}),
            patch.object(assistant_flow.assistant, "render_setup_prompt", return_value="p"),
            patch.object(assistant_flow, "async_answer_from_ai_task", AsyncMock(side_effect=assistant_flow.AssistantTransportError("failed"))),
            patch.object(assistant_flow, "transport_errors", return_value={"base": "err"}),
        ):
            await _asafe(cfg_mix.async_step_assistant_setup_ai_task({assistant.AI_TASK_FIELD: "ai_task.x"}))

    async def _b_circulation() -> None:
        h_p = _Obj(states=_Obj(get=lambda _e: _Obj(state="off")))
        with (
            patch.object(circulation.off_restore, "writing", return_value=AsyncMock(__aenter__=AsyncMock(), __aexit__=AsyncMock(return_value=False))),
            patch.object(circulation.off_restore, "async_arm", AsyncMock(return_value=True)),
            patch.object(circulation, "_send", AsyncMock(side_effect=RuntimeError("pump boom"))),
        ):
            await circulation.command(h_p, entry, {const.CONF_SPACE_PUMP_ENTITY: "switch.p1"}, circulation.SPACE, True, "test")

    def _b_comfort() -> None:
        comfort_learning.ComfortLearner.from_dict({"configured_weight": "bad"}, 1.0)
        comfort_learning.ComfortLearner.from_dict({"configured_weight": 1.0, "learned_weight": "bad"}, 1.0)

    def _b_config_flow() -> None:
        class _BadCompRow:
            key = "_k_bad_comp"
            default = config_flow._Computed(of=lambda _s, _h: (_ for _ in ()).throw(RuntimeError("comp")))
        with patch.object(config_flow, "_OPTION_FIELDS", (_BadCompRow(),)):
            config_flow._omit_unstored_computed({"_k_bad_comp": 1}, {}, hass)
        marker = _Obj(description={}, default=lambda: (_ for _ in ()).throw(RuntimeError("def")))
        config_flow._prefilled_values(marker)

    async def _b_coordinator() -> None:
        # 1490
        fake_worker = MagicMock()
        coordinator._JOB_IN_WORKER = None
        async def _cancel_exec(_fn: object, _pf: object, _args: object, ev: threading.Event) -> None:
            coordinator._JOB_IN_WORKER = (ev, fake_worker)
            raise asyncio.CancelledError()
        h_cancel = _Obj(async_add_executor_job=_cancel_exec)
        try:
            await coordinator._await_process(h_cancel, lambda: None)
        except asyncio.CancelledError:
            pass
        finally:
            coordinator._JOB_IN_WORKER = None

        # 1571
        c_adv = _Obj(hass=hass, entry=entry, _ctx=_Obj(_config=entry_config.EntryConfig.from_mapping({})))
        with (
            patch.object(coordinator.issues, "note_plan_breaches", lambda *_a: None),
            patch.object(coordinator, "_await_off_loop", AsyncMock(side_effect=RuntimeError("adv boom"))),
        ):
            await coordinator._with_sensor_advisor(c_adv, {"max_electrical_power": 5.0})

        # 1643, 1654
        tok = solve_gate.CURRENT.set(solve_gate.SolveGate(entry_id="e_rem"))
        try:
            with patch.object(coordinator, "_await_process", AsyncMock(side_effect=coordinator.ProcessWorkerTimeout("to"))):
                await _asafe(coordinator._await_optimize(hass, opt, _Obj()))
            with (
                patch.object(coordinator, "_await_process", AsyncMock(side_effect=coordinator.ProcessWorkerUnavailable("down"))),
                patch.object(coordinator, "optimize_in_process", return_value="fallback-ok"),
            ):
                h_inline = _Obj(
                    data={},
                    async_add_executor_job=lambda fn, *a: asyncio.sleep(0, result=fn(*a)),
                )
                await coordinator._await_optimize(h_inline, opt, _Obj())
        finally:
            solve_gate.CURRENT.reset(tok)

        # 1872, 1876
        with patch.object(
            coordinator.CoordinatorDiagnostics,
            "LEARNERS",
            {"missing": lambda _c: (_ for _ in ()).throw(AttributeError("no")), "broken": lambda _c: (lambda: (_ for _ in ()).throw(RuntimeError("boom")))},
        ):
            coordinator.CoordinatorDiagnostics.of(_Obj())

        # 1970
        coordinator._thermal_param_changes({const.CONF_DHW_WINDOWS: "bad-window"})

        # 3873, 3880, 3960, 3962, 4494, 4496, 4498
        coord_stub = object.__new__(coordinator.HeatPumpOptimizerCoordinator)
        coord_stub.hass = hass
        coord_stub.entry = entry
        coord_stub._mode = const.MODE_AUTO
        coord_stub._skip_solve_once = False
        coord_stub._entry_released = True
        coord_stub._refresh_task = None
        coord_stub._pipeline = _Obj(hub=_Obj(schedule_next=lambda *_a: None))
        coord_stub._legionella = _Obj(follower=_Obj(async_follow_missed=AsyncMock()))
        coord_stub._tibber_outage_cycles = 0
        coord_stub._prices = []
        coord_stub._ctx = _Obj(_config=entry_config.EntryConfig.from_mapping({}))
        coord_stub._tibber_fetch_failed = lambda *_a, **_kw: None
        coord_stub._tibber_fetch_recovered = lambda: 0
        coord_stub._build_data_dict = lambda: {}
        coord_stub._thermal_view = lambda: {"reading_ok": False}

        coord_stub._reload_handover = None
        coord_stub._sysid = _Obj(interval_in_force=lambda iv, _now: iv)
        coord_stub._async_read_inputs = AsyncMock(side_effect=UpdateFailed("uf"))
        await _asafe(coord_stub._async_update_data())
        coord_stub._async_read_inputs = AsyncMock(side_effect=RuntimeError("unexp"))
        await _asafe(coord_stub._async_update_data())
        with patch.object(coordinator.boost, "session_restored", AsyncMock()):
            coord_stub._async_read_inputs = AsyncMock(side_effect=UpdateFailed("uf"))
            await _asafe(coord_stub._async_first_refresh_light())
            coord_stub._async_read_inputs = AsyncMock(side_effect=RuntimeError("unexp"))
            await _asafe(coord_stub._async_first_refresh_light())

        with (
            patch.object(coordinator, "_audit_price_units", lambda *_a: None),
            patch.object(coordinator, "entity_priced", return_value=True),
            patch.object(coordinator, "price_feed", return_value="tibber"),
            patch.object(coordinator, "figure_currency", return_value="SEK"),
            patch.object(coordinator, "adopted_currency", return_value="SEK"),
            patch.object(coordinator, "_price_entity_state", return_value=None),
        ):
            with patch.object(coordinator, "pull_prices", AsyncMock(side_effect=UpdateFailed("uf"))):
                await _asafe(coord_stub._fetch_tibber_prices())
            with patch.object(coordinator, "pull_prices", AsyncMock(side_effect=aiohttp.ClientError("net"))):
                await coord_stub._fetch_tibber_prices()
            with patch.object(coordinator, "pull_prices", AsyncMock(side_effect=RuntimeError("boom"))):
                await coord_stub._fetch_tibber_prices()

        # 7088
        coord_acc = object.__new__(coordinator.HeatPumpOptimizerCoordinator)
        coord_acc.hass = hass
        coord_acc.entry = entry
        coord_acc._ctx = _Obj(
            _config=entry_config.EntryConfig.from_mapping({}),
            _thermal_params=params,
            _current_state=_Obj(room_temperature=21.0, outdoor_temperature=0.0, dhw_temperature=50.0, solar_radiation=0.0, humidity=50.0),
        )
        coord_acc._thermal_model = model
        coord_acc._pending_prediction = {"when": NOW - timedelta(minutes=15), "predicted_temp": 21.0, "outdoor": 0.0, "humidity": 50.0, "solar": 0.0, "split": None}
        coord_acc._accuracy = accuracy.AccuracyTracker()
        coord_acc._dhw_accuracy = accuracy.AccuracyTracker()
        coord_acc._defrost_window = _Obj(close=lambda _n: _Obj(any_defrost=False))
        coord_acc._learned = _Obj(
            advance_coupling=lambda _n: None,
            measured_cop=_Obj(residual=lambda *_a: (_ for _ in ()).throw(RuntimeError("cop"))),
        )
        coord_acc._observe_frequency = lambda _s: None
        coord_acc._learning_frozen = lambda *_a, **_kw: None
        coord_acc._dhw_probe_temperature = lambda: None
        coord_acc._measured_power = None
        coord_acc._prices = []
        coord_acc._boost_state = None
        coord_acc._accumulate_energy = lambda *_a: None
        coord_acc._sysid = _Obj(interval_in_force=lambda iv, _now: iv)
        with (
            patch.object(coordinator.dt_util, "now", return_value=NOW),
            patch.object(coordinator, "pairs_interval", return_value=True),
            patch.object(coordinator, "learner_room_unread", return_value=False),
            patch.object(coordinator.rooms, "whole_since", return_value=None),
            patch.object(coordinator, "_price_reads", return_value=[]),
            patch.object(coordinator.heat_energy, "meter_of", return_value=_Obj(pending_unplanned_charge=lambda *_a: False, record=lambda *_a, **_kw: None)),
            patch.object(coordinator.boost, "interval_boosted", return_value=False),
            patch.object(coordinator.cycle_draw, "mean_kw", return_value=0.0),
            patch.object(coordinator, "interval_parts", return_value=None),
            patch.object(coordinator, "interval_cost", return_value=None),
        ):
            try:
                coord_acc._record_accuracy()
            except Exception as exc:
                blk_errors.append(f"coord._record_accuracy: {type(exc).__name__}: {exc}")

        # 7621
        coord_tile = object.__new__(coordinator.HeatPumpOptimizerCoordinator)
        coord_tile.hass = hass
        coord_tile.entry = entry
        coord_tile._ctx = _Obj(_config=_Obj(price_tiles_enabled=True))
        coord_tile.async_simulate = AsyncMock(side_effect=RuntimeError("tile"))
        fake_turn = _Obj(owed=True, pinned=lambda _k: ("t1", {"power_cap_kw": 2.0}), pin=lambda _k, fn: {})
        with (
            patch.object(coordinator.price_tiles, "specs", return_value={}),
            patch.object(coordinator.price_tiles, "begin", return_value=fake_turn),
            patch.object(coordinator.price_tiles, "book", return_value=_Obj(clear=lambda: None)),
            patch.object(coordinator.price_tiles, "rotation", return_value=_Obj()),
        ):
            await coord_tile._maybe_refresh_price_tile(_Obj(config=coord_tile._ctx._config, params=params))

    def _b_cop_law() -> None:
        cop_law.map_from_config("bad-map", False)

    async def _b_debugger() -> None:
        async def _slow() -> None:
            await asyncio.sleep(1.0)
        await debugger.run_self_tests([("boom", lambda: (_ for _ in ()).throw(RuntimeError("st"))), ("slow", _slow)], 0.05)

        dc = debugger.DebugCollector(hass, "e_rem", lambda _coro: None)
        dc.begin(entry, "1.0.0")
        with patch.object(debugger.issued_forecasts, "encode_horizon", side_effect=ValueError("bad year")):
            dc.record_solve(NOW, _Obj(), price_source="tibber", step_minutes=15)
        with (
            patch.object(dc, "_read", AsyncMock(return_value={})),
            patch.object(debugger.issued_forecasts, "price_spread", side_effect=ValueError("bad")),
            patch.object(debugger.issued_forecasts, "horizon_summary", return_value={}),
            patch.object(dc, "_async_history", AsyncMock(return_value=(lambda _s: {}, None))),
            patch.object(debugger, "fit_download", side_effect=[replay_doc.Refused("refused"), RuntimeError("fit boom")]),
        ):
            h_inline2 = _Obj(
                data={},
                config=hass.config,
                async_add_executor_job=lambda fn, *a: asyncio.sleep(0, result=fn(*a)),
            )
            dc._hass = h_inline2
            await dc.async_bundle(_Obj(integration_version="1.0.0"), diagnostics={}, entry=entry)
        with (
            patch.object(debugger, "registry_rows", return_value=[]),
            patch.object(debugger.er, "async_get", return_value=_Obj()),
            patch.object(debugger, "replay_entities", return_value={"inputs": set(), "published": set(), "candidates": ()}),
            patch.object(debugger.setup_history, "async_history", AsyncMock(side_effect=RuntimeError("hist"))),
        ):
            dc._hass = hass
            await dc._async_history(entry, NOW - timedelta(hours=1), NOW)

    def _b_defrost() -> None:
        dd = defrost.DefrostDerate()
        n_t = len(dd.duty)
        n_h = len(dd.duty[0])
        defrost.DefrostDerate.from_dict({"duty": [["bad"] * n_h for _ in range(n_t)]})

    async def _b_dhw() -> None:
        dl = dhw_learning.DhwProfileLearner(
            hass,
            "e_rem",
            lambda: params,
            publish=lambda **_kw: None,
            frozen=lambda *_a, **_kw: None,
            heating_active=lambda: False,
            external_heat_active=lambda: False,
        )
        dl.profile_store = _FakeStore(RuntimeError("dhw load"))  # type: ignore[assignment]
        await dl.async_load_profile()
        dl._restore_daytypes({"profile_weekday_samples": "bad"}, reset_missing=True)

        planner = dhw_planner.DhwPlanner(model, optimizer.OptimizationConfig())
        ctx_d = dhw_planner._DhwPlanContext(
            prices=np.full(4, 1.0),
            import_prices=np.full(4, 1.0),
            outdoor_temps=np.zeros(4),
            humidity=None,
            n_steps=4,
            dt=0.25,
            store=params.dhw_store,
            p_dhw_max=3.0,
            min_run_power=0.0,
            max_lead_steps=4,
        )
        with patch.object(dhw_planner, "linprog", side_effect=RuntimeError("highs missing")):
            try:
                planner._plan_dhw_min_cost(
                    ctx_d, 50.0, np.full(4, 52.0), np.zeros(4), np.full(4, 60.0),
                )
            except Exception as exc:
                blk_errors.append(f"dhw_planner: {type(exc).__name__}: {exc}")

        dhw_schedule.windows_in_force(params, _Obj(predictive_info={"dhw_windows": "bad-win"}), NOW)

    def _b_small_parsers() -> None:
        diagnostics._coordinator_snapshot(_Obj(diagnostics_state=lambda: (_ for _ in ()).throw(RuntimeError("diag"))))
        bad_cols = {k: "bad" for k in draw_range.MAP_COLUMNS}
        draw_range._stored_map({"map_rows": bad_cols}, 100.0)
        drift._positive_definite([1.0, 2.0, 2.0, 1.0], 2)
        drift.comparable_ts(NOW, NOW.replace(tzinfo=None), local_fn=lambda _ts: (_ for _ in ()).throw(OverflowError("tz")))
        driving_grade.stored_book({"free_streak": "bad"}, lambda _d: True)
        emitters.loop_stopped(_Obj(read_flow_kg_s=lambda _k: (_ for _ in ()).throw(KeyError("missing"))))
        fabric_learning.restored_gains_profile(["bad"] * 24, [0.1] * 24)
        fault_log.flag_text("binary_sensor.f", "on")
        flow_lift.FlowCurveBias.from_dict({"bias_k": "bad"})
        freq_control.FrequencyMap.from_dict({"notint": [1.0, 1]})
        grid_fee.GridFeeSchedule.from_config({const.CONF_GRID_FEE_MODE: grid_fee.MODE_RULES, const.CONF_GRID_FEE_RULES: "bad"})
        first_pid = next(iter(grid_fee.SWEDEN_CATALOG))
        with patch.object(grid_fee, "parse_rules", side_effect=grid_fee.GridFeeError("stale")):
            grid_fee.apply_catalog(first_pid)
        issued_forecasts.repair_row({"bad": 1}, price_sources=const.PRICE_SOURCES)
        ledger._amount({})
        price_model._stored_rows([["bad", "1"], ["1", "1"]], 2, "test")
        price_model._stored_counts(["bad", 1])
        quiet_windows.overlap_problem("06:00-07:00", "08:00-09:00", "bad-dhw")
        room_history._unpack("abc", next(iter(room_history._RANGES)), 1)
        room_source.states_for(_Unkeyable())
        store_schema._parses("bad", lambda _v: (_ for _ in ()).throw(ValueError("bad")), 1)
        tariff._stored_peaks([10**400], [])
        wear.StartCounter.from_dict({"months": {"2026-06": "bad"}})

    def _b_emitter() -> None:
        el = emitter_learning.EmitterLearner()
        specs = emitter_learning.zone_specs(params)
        p_use = params
        if not specs:
            p2 = thermal_model.ThermalParameters.from_config({const.CONF_TWO_ZONE_MODE: True})
            specs = emitter_learning.zone_specs(p2)
            p_use = p2
        z_ids = {s.zone_id: {} for s in specs}
        emitter_learning._load_learner(el, {"zones": z_ids, "pump_off_confirmed": True, "count": "bad"}, p_use)
        el.A = np.zeros((2, 2))
        el.covariance()

    def _b_fd_gradient() -> None:
        with patch("builtins.open", side_effect=OSError("no maps")):
            fd_gradient._linux_loaded_libraries()
        fd_gradient._darwin_loaded_libraries()
        real_noload = getattr(fd_gradient.os, "RTLD_NOLOAD", None)
        try:
            if hasattr(fd_gradient.os, "RTLD_NOLOAD"):
                delattr(fd_gradient.os, "RTLD_NOLOAD")
            fd_gradient._bind_handle("/nonexistent/libfoo.so")
        finally:
            if real_noload is not None:
                fd_gradient.os.RTLD_NOLOAD = real_noload
        fd_gradient._bind_handle("/nonexistent/libfoo.so")
        with patch.object(fd_gradient.ctypes, "CDLL", return_value=_Obj()):
            fd_gradient._bind_handle("/fake/libfoo.so")

    def _b_optimizer() -> None:
        if perturb:
            return
        opt_eng = optimizer.HeatPumpOptimizer(model, optimizer.OptimizationConfig())
        h_opt = _Obj(
            n_steps=4,
            dt=0.25,
            prices=np.ones(4),
            outdoor_temps=np.zeros(4),
            solar_radiation=np.zeros(4),
            humidity=np.full(4, 50.0),
            step_hours=np.array([0.0, 0.25, 0.5, 0.75]),
            initial_state=thermal_model.ThermalState(21.0, 24.0, 0.0, 50.0),
            space_blocked=False,
            space_pins=None,
            dhw_pins=None,
            extra_starts=None,
            power_caps=None,
            p_max=3.0,
            bounds=[(0.0, 3.0)] * 4,
            demand_floor=None,
            quiet_off=None,
            silent_cap=None,
        )
        with (
            patch.object(optimizer, "_engaged", return_value=True),
            patch.object(optimizer, "_best_runs", side_effect=RuntimeError("commit boom")),
        ):
            optimizer._commit_runs(opt_eng, h_opt, ([(0.0, 3.0)] * 4, lambda s, d: 0.0, lambda s, d, held=True: np.zeros(1), None), [np.zeros(4)], None, 1)
        with patch.object(optimizer, "_lbfgsb_run", side_effect=RuntimeError("restart boom")):
            optimizer._lbfgsb_restart(lambda x: 0.0, None, _Obj(x=np.zeros(2), fun=0.0), [(0.0, 1.0)] * 2, (), 1, {})
        optimizer._solver_status(
            _Obj(success=False, message="m", x=np.zeros(2)),
            lambda _x: (_ for _ in ()).throw(RuntimeError("cmp boom")),
            np.zeros(2),
        )
        opt._space_avail = np.ones(4)
        opt._dhw_requirement = 12.3
        with patch.object(optimizer, "_dhw_build", return_value=(_Obj(schedule=np.array([1.0, 0.0, 0.0, 0.0])), 99.9)):
            opt._co_optimize(
                h_opt,
                space_power=np.array([3.0, 1.0, 1.0, 1.0]),
                dhw_power=np.array([0.0, 2.0, 0.0, 0.0]),
                status="optimal",
                best_score=10.0,
                solve_space=lambda _r, _sp: (_ for _ in ()).throw(RuntimeError("co_opt boom")),
                p_max=3.0,
                planner=_Obj(_dhw_coil_wood_forecast=lambda *_a: None),
            )
        try:
            with (
                patch.object(optimizer, "_space_scope", return_value=(np.full(4, 3.0), ([(0.0, 3.0)] * 4, lambda s, d: 0.0, lambda s, d, held=True: np.zeros(1), None))),
                patch.object(optimizer, "_relaxed_plans", side_effect=RuntimeError("sp boom")),
            ):
                opt._solve_space(
                    np.zeros(4),
                    np.zeros(4),
                    h_opt,
                    3.0,
                    np.zeros(4),
                    np.zeros(4),
                    lambda s, d: 0.0,
                    lambda s, d, held=True: np.zeros(1 if getattr(s, "ndim", 1) == 1 else s.shape[0]),
                )
        except Exception as exc:
            blk_errors.append(f"opt._solve_space: {type(exc).__name__}: {exc}")
        ref_o = _Obj(
            baseline_power=np.zeros(4),
            space_traj=lambda _x: _Obj(),
            paid_cost_of=lambda _x: 0.0,
            comfort_floor=np.full(4, 20.0),
            objective=lambda _x, scored=False: 0.0,
            objective_batch=lambda x, held=True: np.zeros(1 if getattr(x, "ndim", 1) == 1 else x.shape[0]),
            p_max=3.0,
            p_min=0.5,
            anticipatory_weights=np.ones(4),
        )
        try:
            with (
                patch.object(optimizer, "_space_only_starts", return_value=[np.zeros(4)]),
                patch.object(optimizer, "_multi_start_minimize", side_effect=RuntimeError("so boom")),
                patch.object(optimizer, "_shipped_and_received", return_value=(None, None, np.zeros(4))),
            ):
                opt._solve_space_only(h_opt, ref_o)
        except Exception as exc:
            blk_errors.append(f"opt._solve_space_only: {type(exc).__name__}: {exc}")

    def _b_process_worker() -> None:
        orig_path = sys.path[:]
        real_resolve = Path.resolve
        calls = {"n": 0}
        def _flaky_resolve(self: Path, *a: object, **kw: object) -> Path:
            calls["n"] += 1
            if calls["n"] >= 2:
                raise OSError("no resolve")
            return real_resolve(self, *a, **kw)  # type: ignore[arg-type]
        try:
            sys.path.append("/bad")
            with patch.object(process_worker.Path, "resolve", _flaky_resolve):
                process_worker._bootstrap()
        finally:
            sys.path[:] = orig_path
        with (
            patch.object(process_worker, "_bootstrap", lambda: None),
            patch.object(process_worker, "sys", _Obj(stdin=_BytesStream(b""), stdout=_BytesStream(b""))),
        ):
            process_worker.run_worker()
        with (
            patch.object(process_worker, "_bootstrap", lambda: None),
            patch.object(process_worker, "sys", _Obj(stdin=_BytesStream(b"not-a-pickle"), stdout=_BytesStream(b""))),
        ):
            process_worker.run_worker()
        blob = pickle.dumps((int, ("not-an-int",)))
        with (
            patch.object(process_worker, "_bootstrap", lambda: None),
            patch.object(process_worker, "sys", _Obj(stdin=_BytesStream(blob), stdout=_BytesStream(b""))),
        ):
            process_worker.run_worker()

    async def _b_pumps() -> None:
        h_pa = _Obj(
            states=_Obj(get=lambda _e: _Obj(state="20", attributes={"min": 10, "max": 35, "step": 0.5})),
            services=_Obj(async_call=AsyncMock(side_effect=RuntimeError("pa fail"))),
        )
        c_pa = _Obj(hass=h_pa, entry=entry)
        inp_pa = _Obj(hass=h_pa, entry_id="e_rem", config={})
        with (
            patch.object(pump_arbiter, "_slot_entity", return_value="number.sp"),
            patch.object(pump_arbiter, "delivers_to", return_value=True),
            patch.object(pump_arbiter, "_held_back", AsyncMock(return_value=False)),
            patch.object(pump_arbiter, "_service", return_value=None),
            patch.object(pump_arbiter, "write_setpoint_c", AsyncMock(side_effect=RuntimeError("write boom"))),
            patch.object(pump_arbiter.off_restore, "writing", return_value=AsyncMock(__aenter__=AsyncMock(), __aexit__=AsyncMock())),
        ):
            await pump_arbiter._write(c_pa, inp_pa, "space_setpoint", 21.0, NOW)
        with patch.object(pump_mode, "option_for", return_value="auto"):
            await pump_mode.write_mode(hass, "select.mode", "auto")
        h_ps = _Obj(states=_Obj(get=lambda _e: _Obj(state="bad")))
        with patch.object(pump_slots, "slot_entity", return_value="number.n"):
            pump_slots.observed(h_ps, {}, next(iter(pump_slots.NIGHT_KEYS)))

    async def _b_services_zones() -> None:
        with patch.object(services, "_canonical_quiet_updates", side_effect=services.DHWWindowError("bad", reason="invalid", token="tok")):
            _safe(lambda: services._refuse_quiet({}, {}))
        e_dup = _Obj(entry_id="e1", options={})
        h_s = _Obj(states=_Obj(get=lambda _e: _Obj(state="20")))
        call_dup = _Obj(data={"entry_id": "e1", "key": const.CONF_INDOOR_TEMP_ENTITY, "entity_id": "sensor.x"})
        with (
            patch.object(services, "_loaded_entries", return_value=[e_dup]),
            patch.object(services, "_refuse_shared_entity", lambda *_a: None),
            patch.object(services, "identity_update", side_effect=AbortFlow("already_configured")),
        ):
            await _asafe(services.handle_assign_entity(h_s, call_dup))
        with patch.object(services.assistant_flow, "build_entry_brief", side_effect=ValueError("bad brief")):
            _safe(lambda: services._entry_brief(hass, entry, ctx_a, {}))
        call_sug = _Obj(data={"entry_id": "e_rem", "ai_task_entity": "ai_task.x"})
        with (
            patch.object(services, "_assistant_target_entry", return_value=entry),
            patch.object(services, "assistant_runtime", return_value=ctx_a),
            patch.object(services.settings_index, "load_translations", AsyncMock(return_value={})),
            patch.object(services, "_entry_brief", return_value=(_Obj(items={"k": 1}), {}, "p")),
            patch.object(services.assistant_flow, "async_answer_from_ai_task", AsyncMock(side_effect=assistant_flow.AssistantTransportError("failed"))),
        ):
            await _asafe(services.handle_suggest_settings(hass, call_sug))

        ze = object.__new__(zone_flow.ZoneEditor)
        ze.config = lambda: {}
        ze.draft = (zone_flow.ZoneAnswer(label="z1", emitter="radiators"),)
        ze.overview = lambda err=None: {"err": err}
        with patch.object(zone_flow, "build_groups", side_effect=ValueError("refused")):
            await ze.groups({zone_flow.FIELD_PICK: zone_flow.PICK_DONE})
        with (
            patch.object(zone_flow, "suggested_answers", return_value=()),
            patch.object(zone_flow, "build_groups", side_effect=ValueError("refused")),
        ):
            await zone_flow.save_suggested(None, "s", {const.CONF_ZONE_GROUPS: []}, {})

    async def _b_setup_stores_gates() -> None:
        with (
            patch.object(setup_history.er, "async_get", return_value=_Obj(async_get_entity_id=lambda *_a: None)),
            patch.object(setup_history, "_configured_ids", return_value=["sensor.x"]),
            patch.object(setup_history, "async_history", AsyncMock(side_effect=RuntimeError("hist fail"))),
        ):
            await setup_history.async_check_inputs(hass, entry)

        sk = slab_keep.SlabKeep(hass, "e_rem")
        with (
            patch.object(slab_keep, "modelled_slabs", return_value=("slab_temperature",)),
            patch.object(sk, "store", return_value=_FakeStore(RuntimeError("slab load"))),
        ):
            await sk.async_first_seed(NOW, thermal_model.ThermalState(21.0, 22.0, 0.0, 50.0), params)

        g_wi = solve_gate.SolveGate()
        async with solve_gate.what_if_time(g_wi, 15.0):
            raise TimeoutError("cut")

        sp_obj = solve_pipeline.SolvePipeline(
            reads=_Obj(
                gate=lambda: solve_gate.SolveGate(),
                mode=lambda: const.MODE_AUTO,
                stopping=lambda: True,
                released=lambda: True,
            ),
            effects=_Obj(
                announce=lambda: (_ for _ in ()).throw(RuntimeError("ann boom")),
                failed=lambda _e: None,
                keep_pace=None,
            ),
            hub=_Obj(result=None),
        )
        await sp_obj.run_solve()

        spec = importlib.util.spec_from_file_location("_hpo_store_test", PKG / "store.py")
        assert spec and spec.loader
        orig_ha_exc = sys.modules["homeassistant.exceptions"]
        fake_ha_exc = SimpleNamespace(**{k: v for k, v in vars(orig_ha_exc).items() if k != "UnsupportedStorageVersionError"})
        sys.modules["homeassistant.exceptions"] = fake_ha_exc  # type: ignore[assignment]
        try:
            mod_t = importlib.util.module_from_spec(spec)
            mod_t.__package__ = "heatpump_optimizer"
            _safe(lambda: spec.loader.exec_module(mod_t))  # type: ignore[union-attr]
        finally:
            sys.modules["homeassistant.exceptions"] = orig_ha_exc

        tm = tank_memory.TankMemory(hass, "e_rem")
        with patch.object(tm, "store", return_value=_FakeStore(RuntimeError("tank load"))):
            await tm.async_restore()

    def _b_sysid() -> None:
        with patch.object(sysid.np.linalg, "solve", side_effect=np.linalg.LinAlgError("sing")):
            sysid._lm_solve(lambda x: x, np.zeros(2), max_iter=1, clip=None)
        sid = object.__new__(sysid.SystemIdentification)
        sid.kind = sysid.KIND_FIT
        sid._slab_pair = None
        sid._slab_fit_used = False
        sid.identify = lambda: (_ for _ in ()).throw(RuntimeError("fit boom"))
        sid._finish(NOW)

        sid2 = sysid.SystemIdentification()
        sid2.samples = [
            sysid.SysIdSample(
                NOW + timedelta(minutes=15 * i),
                20.0 + 0.05 * i,
                0.0,
                1.0 if 10 <= i < 25 else 0.0,
                sysid.PHASE_STEP if 10 <= i < 25 else sysid.PHASE_SETTLING,
            )
            for i in range(40)
        ]
        with patch.object(sysid.np.linalg, "lstsq", side_effect=np.linalg.LinAlgError("lstsq1")):
            _safe(lambda: sid2.identify())
        with patch.object(sysid.np.linalg, "solve", side_effect=np.linalg.LinAlgError("solve")):
            _safe(lambda: sid2.identify())
        with (
            patch.object(sysid.np.linalg, "solve", side_effect=np.linalg.LinAlgError("solve")),
            patch.object(sysid.np.linalg, "lstsq", side_effect=[
                (np.zeros(4), np.array([]), 4, np.ones(4)),
                np.linalg.LinAlgError("lstsq2"),
            ]),
        ):
            _safe(lambda: sid2.identify())

    def _b_thermal_wood_pipe() -> None:
        thermal_learning._stored_learner({"cop_scale": "bad"}, "cop_scale", "cop_samples", lambda _v: None)
        @thermal_learning._refuses_non_finite
        def _noop(_self: object, _v: object) -> None:
            pass
        _noop(None, "bad")
        tl = object.__new__(thermal_learning.ThermalLearning)
        tl._last_house_sample_time = None
        tl._ports = _Obj(
            config=lambda: entry_config.EntryConfig.from_mapping({const.CONF_CURVE_LEARNING_ENABLED: True}),
            params=lambda: params,
            state=lambda: _Obj(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0),
            frozen=lambda *_a, **_kw: None,
            rooms_whole_since=lambda *_a: None,
            comfort_floor_c=lambda _n: (_ for _ in ()).throw(RuntimeError("floor boom")),
        )
        with (
            patch.object(thermal_learning.heat_curve, "commanded", return_value=True),
            patch.object(thermal_learning, "learner_room_unread", return_value=None),
        ):
            tl.track_comfort(NOW)

        thermal_model._holiday_dhw_windows({const.CONF_HOLIDAY_DHW_WINDOWS: "bad-win"})
        if not perturb:
            p_ig = thermal_model.ThermalParameters.from_config({})
            p_ig.internal_gains_profile = [0.5] * 24
            thermal_model.ThermalModel(p_ig).internal_gains_at("bad")  # type: ignore[arg-type]

        with patch.object(wood_fuel, "utc_elapsed_seconds", side_effect=OverflowError("ov")):
            wood_fuel._slot_liters_and_hours(
                {"liters": 1.0, "start": NOW.isoformat(), "end": (NOW + timedelta(hours=1)).isoformat()},
                [],
            )

        if not perturb:
            r_fd, w_fd = os.pipe()
            try:
                class _St:
                    def fileno(self) -> int:
                        return w_fd
                calls = {"n": 0}
                def _fake_write(_fd: int, buf: memoryview) -> int:
                    calls["n"] += 1
                    if calls["n"] == 1:
                        raise BlockingIOError()
                    return len(buf)
                with patch.object(worker_pipe, "_write_fd", side_effect=_fake_write):
                    worker_pipe.send_job(_St(), b"xy")  # type: ignore[arg-type]
            finally:
                os.close(r_fd)
                os.close(w_fd)

    for name, fn in (
        ("init", _b_init),
        ("accuracy", _b_accuracy),
        ("arbiter_record", _b_arbiter_record),
        ("assistant", _b_assistant),
        ("assistant_flow", _b_assistant_flow),
        ("circulation", _b_circulation),
        ("comfort", _b_comfort),
        ("config_flow", _b_config_flow),
        ("coordinator", _b_coordinator),
        ("cop_law", _b_cop_law),
        ("debugger", _b_debugger),
        ("defrost", _b_defrost),
        ("dhw", _b_dhw),
        ("small_parsers", _b_small_parsers),
        ("emitter", _b_emitter),
        ("fd_gradient", _b_fd_gradient),
        ("optimizer", _b_optimizer),
        ("process_worker", _b_process_worker),
        ("pumps", _b_pumps),
        ("services_zones", _b_services_zones),
        ("setup_stores_gates", _b_setup_stores_gates),
        ("sysid", _b_sysid),
        ("thermal_wood_pipe", _b_thermal_wood_pipe),
    ):
        await _blk(name, fn)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    ap.add_argument("--dump-not-reached", type=Path)
    args = ap.parse_args()

    uni_lines = {
        line.strip()
        for line in subprocess.check_output(
            [sys.executable, "tools/audit/enumerate.py", "d1-excepts"], text=True
        ).splitlines()
        if line.strip()
    }
    missing_targets = [t for t in TARGETS if t not in uni_lines]
    if missing_targets:
        raise RuntimeError(f"TARGETS not in enumerate.py d1-excepts: {missing_targets}")

    body_map = _handler_body_lines()
    pkg_abs = str(PKG.resolve())
    hit_lines: dict[str, set[int]] = {}
    tmp_dir = tempfile.mkdtemp(prefix="hpo_m5_rem_")
    blk_errors: list[str] = []

    def _tracer(frame: object, event: str, _arg: object) -> object:
        if event == "line":
            fn = frame.f_code.co_filename  # type: ignore[attr-defined]
            if fn.startswith(pkg_abs):
                rel = "custom_components/heatpump_optimizer/" + fn[len(pkg_abs) + 1 :]
                hit_lines.setdefault(rel, set()).add(frame.f_lineno)  # type: ignore[attr-defined]
        return _tracer

    logging.disable(logging.CRITICAL)
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    sys.settrace(_tracer)
    threading.settrace(_tracer)
    try:
        asyncio.run(_exercise_remaining(args.perturb, tmp_dir, blk_errors))
    finally:
        threading.settrace(None)
        sys.settrace(None)
        logging.disable(logging.NOTSET)
        shutil.rmtree(tmp_dir, ignore_errors=True)
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()

    examined: list[str] = []
    not_reached: list[str] = []
    for item in TARGETS:
        loc = item.split(" ", 1)[0]
        rel, ln_s = loc.rsplit(":", 1)
        ln = int(ln_s)
        blines = body_map.get((rel, ln), {ln})
        if hit_lines.get(rel, set()) & blines:
            examined.append(item)
        else:
            not_reached.append(item)

    for err in blk_errors:
        print(f"BLKERR {err}")
    for item in not_reached:
        print(f"MISS {item}")
    if args.dump_not_reached is not None:
        args.dump_not_reached.write_text("\n".join(not_reached) + ("\n" if not_reached else ""))
    print(f"RESULT target={len(TARGETS)} count")
    print(f"RESULT examined={len(examined)} count")
    print(f"RESULT not_reached={len(not_reached)} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
