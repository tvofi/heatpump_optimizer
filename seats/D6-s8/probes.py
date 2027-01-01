"""Behaviour probes for claims.py: each drives production and returns (sentence holds, observed value)."""
import json, subprocess, sys
from contextlib import nullcontext
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from unittest import mock
HERE = Path(__file__).resolve().parent
T0 = datetime(2026, 1, 5, tzinfo=timezone.utc)
CARD = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"


@lru_cache(None)
def sv_labels():
    """Every name a user can see in sv.json: entity, field, page, service and option names."""
    out = {}
    def walk(o, p):
        if isinstance(o, str): out.setdefault(o, []).append("/".join(p))
        elif isinstance(o, dict): [walk(v, p + (k,)) for k, v in o.items()]
    walk(json.loads(Path("custom_components/heatpump_optimizer/translations/sv.json").read_text(encoding="utf-8")), ())
    return out


def modulation():
    from heatpump_optimizer import thermal_model as tm
    sw, sp = {"heat_pump_switch_entity": "switch.hp"}, {"space_setpoint_entity": "number.s"}
    got = {n: not tm.probe_install(c).can_duty_cycle() for n, c in
           {"switch+setpoint": {**sw, **sp}, "switch only": sw, "switch+setpoint+frequency": {**sw, **sp, "compressor_freq_sensor": "sensor.f"}}.items()}
    return got == {"switch+setpoint": True, "switch only": False, "switch+setpoint+frequency": False}, f"on/off: {got}"


def entity_name(platform, key, said):
    """The name sv.json gives ``platform.key``, which the sentence must use."""
    name = json.loads(Path("custom_components/heatpump_optimizer/translations/sv.json").read_text(encoding="utf-8"))["entity"][platform][key]["name"]
    return name == said, f"{platform}.{key} is named {name!r}; the sentence says {said!r}"


def creep():
    from heatpump_optimizer.curve_learning import CurveLearner
    l, h = CurveLearner(), []
    for d in range(60):
        l.record_day(T0 + timedelta(days=d), 1.0); h.append(l.bias)
    worst = max(h[i] - h[min(59, i + 7)] for i in range(53))
    return worst <= 0.6 + 1e-9, f"largest fall in 7 days {worst:.2f} K"


@lru_cache(None)
def _js(perturb):
    out = subprocess.run(["node", str(HERE / "card_probes.mjs")] + (["--perturb"] if perturb else []), capture_output=True, text=True, timeout=120)
    return dict(l[6:].split("\t", 1) for l in out.stdout.splitlines() if l.startswith("PROBE ")) or {"ERR": out.stderr[-400:]}


def js(name, perturb=False):
    got = json.loads(_js(perturb)[name])
    return bool(got["holds"]), got["value"]


def perturbed():
    """The one in-memory production change of --perturb: a switch without a set-point no longer counts as on/off."""
    from heatpump_optimizer import thermal_model as tm
    real = tm.InstallCapability.can_duty_cycle
    return mock.patch.object(tm.InstallCapability, "can_duty_cycle", lambda self: real(self) or "setpoint" not in self.writes)


def runner(perturb):
    def run(spec):
        name, *args = spec.split(":")
        with perturbed() if perturb else nullcontext():
            return js(args[0], perturb) if name == "js" else globals()[name](*args)
    return run


def fault_text():
    """Texts other than OK, normal and a word for rest: the sentence says each is stored as a code."""
    from heatpump_optimizer.fault_log import code_text
    got = {t: code_text([t]) for t in ("E5", "OK", "normal", "idle", "no fault", "none", "heating", "running", "active", "defrosting")}
    others = ("E5", "no fault", "none", "heating", "running", "active", "defrosting")
    return all(got[t] is not None for t in others), "; ".join(f"{t} -> {c}" for t, c in got.items())


def two_tank_bottom():
    """The two-tank model with only the wood tank's bottom probe set, and with its top probe."""
    from heatpump_optimizer.thermal_model import ThermalParameters
    base = {"wood_furnace_enabled": True, "mixing_valve_mode": "manual", "two_zone_mode": "on", "buffer_tank_volume": 500.0, "wood_tank_volume": 500.0}
    got = {n: ThermalParameters.from_config({**base, **p}).two_tank_modelled for n, p in
           {"top": {"wood_tank_top_entity": "sensor.t"}, "bottom only": {"wood_tank_bottom_entity": "sensor.b"}, "neither": {}}.items()}
    return got == {"top": True, "bottom only": False, "neither": False}, f"two-tank model on: {got}"


def legionella_reset():
    """A hot-water run ending at the 55 degC default set-point, and one at the 60 degC disinfection temperature."""
    import asyncio
    from types import SimpleNamespace
    from heatpump_optimizer.legionella import LegionellaGuard
    got = {}
    for peak in (55.0, 60.0):
        async def nothing(*a, **k): return None
        g = object.__new__(LegionellaGuard)
        g.store = SimpleNamespace(async_wait_for_read=nothing); g._config = {}; g.last_cycle = None
        g._params = lambda: SimpleNamespace(dhw_legionella_temp=60.0)
        g.hold_minutes, g.hold_last, g._seen, g.attempt, g.attempt_peak = 0.0, None, None, None, None
        g.clear_unreachable_issue = g.clear_unverified_issue = g.check_overdue = lambda: None
        g.async_save = nothing
        asyncio.run(g.async_track(peak))
        got[peak] = g.last_cycle is not None
    return all(got.values()), f"timer reset by a run to: {got}"


def room_fallback():
    """The room temperature in use with no indoor sensor but room thermometers listed."""
    from heatpump_optimizer import rooms
    from heatpump_optimizer.coordinator import house_level
    from heatpump_optimizer.inputs import InputReading
    missing = InputReading("indoor_temp_entity", None, problem="missing")
    used = house_level(missing, [rooms.RoomReading("sensor.a", 18.0), rooms.RoomReading("sensor.b", 19.0)], None, False, T0, 21.0)
    return used == 21.0, f"model value held 21.0; rooms read 18.0 and 19.0; temperature used {used}"


def prefill_all_set():
    """What the setup page finds to suggest from a readable device whose only mapped value the entry already holds."""
    from heatpump_optimizer import config_flow as cf
    key = "outdoor_temp_entity"
    snap = {key: ("sensor.hp_t4", "3.5", 1.0)}
    return bool(cf._suggestions(snap, {key: "sensor.mine"})), f"suggestions with the slot empty: {cf._suggestions(snap, {})}; already set: {cf._suggestions(snap, {key: 'sensor.mine'})}"


def combi_mix():
    """The heat-pump side of the wood mix on a combi tank with a hot-water probe and no buffer probe."""
    from heatpump_optimizer.external_heat import ExternalHeatObservation
    from heatpump_optimizer.inputs import InputReading
    from heatpump_optimizer.tank_memory import tank_levels
    dhw, none = InputReading("dhw_temp_entity", "sensor.dhw", 50.0), InputReading("buffer_tank_temp_entity", None, problem="not_configured")
    got = {n: tank_levels(True, dhw, none, None, T0, read_lower=low)[1] for n, low in {"layered": True, "uniform or tank-in-tank": False}.items()}
    assert "hp_tank_temp" in ExternalHeatObservation.__dataclass_fields__
    return all(v is not None for v in got.values()), f"pump-side temperature with the hot-water probe at 50.0: {got}"


def trace_text():
    """Text a minute row stores beyond on/off and selector modes: the arbiter's own pass record."""
    import dataclasses
    from heatpump_optimizer import debugger, draw_range
    vals = {f.name: 1.0 for f in dataclasses.fields(draw_range.PassRecord)}
    rec = draw_range.PassRecord(**{**vals, **{k: v for k, v in {"duty": "space", "origin": "plan"}.items() if k in vals}})
    text = {k: v for k, v in debugger.arbiter_cells(rec).items() if not v.replace(".", "").replace("-", "").isdigit()}
    return not text, f"text cells in a minute row from the pump arbiter: {text}"


def wood_in_schedule_figure():
    """A comfort change's monthly figure with and without a wood slot's spend sent with it."""
    from heatpump_optimizer.price_tiles import schedule_figure
    got = {wood: schedule_figure(40.0, 36.0, 1.5, wood, 24.0, 1.2)["monthly_steady_cost_delta"] for wood in (0.0, 10.0)}
    return got[0.0] == got[10.0], f"monthly figure by wood spend sent along: {got}"



def savings_between_runs():
    """The predicted-savings payload right after a solve and 20 min on, with no run in between."""
    import asyncio, golden
    from harness import FakeEntry, FakeHass
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    zone, dt_util.DEFAULT_TIME_ZONE = dt_util.DEFAULT_TIME_ZONE, golden.SCENARIO_ZONE
    start = golden.START
    try:
        dt_util.freeze(start)
        c = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=dict(golden.coordinator_scenarios()["coord_minimal"])))
        c._prices = [{"total": 0.6 + 0.05 * (h % 12), "starts_at": (start + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]
        c._weather_forecast = [{"datetime": (start + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
        c._solar_radiation_forecast = [0.0] * 48
        why = asyncio.run(c.async_run_optimization())
        got = [c._build_data_dict().get("predicted_savings")]
        dt_util.freeze(start + timedelta(minutes=20))
        got.append(c._build_data_dict().get("predicted_savings"))
    finally:
        dt_util.freeze(None); dt_util.DEFAULT_TIME_ZONE = zone
    return got[0] is not None and got[1] is None, f"solve refused: {why}; predicted savings after the run {got[0]}, 20 min later {got[1]}"


@lru_cache(None)
def _runs():
    """Every model run of runs.py, in four processes."""
    import os, runs
    env = {**os.environ, "PYTHONPATH": "tests/hastub:tests:custom_components:dev/audit/harnesses"}
    jobs = [subprocess.Popen([sys.executable, str(HERE / "runs.py"), *runs.NAMES[i::4]], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for i in range(4)]
    out = {}
    for j in jobs:
        text, err = j.communicate()
        if j.returncode: raise RuntimeError(err[-800:])
        out.update({l.split("\t")[1]: json.loads(l.split("\t")[2]) for l in text.splitlines() if l.startswith("RUN\t")})
    return out


def run(name): return tuple(_runs()[name])


def page(fn, *args):
    import pages
    return getattr(pages, fn)(*args)


def source(key):
    """A fact outside this tree, or a longer run: read or run once by the seat, recorded with where and how."""
    s = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))[key]
    return s["holds"], f"recorded ({s['how']}): {s['found']}"


def ha_yaml():
    """The document's YAML-mode example through Home Assistant's own schema. HA_PYTHON names an interpreter with the homeassistant package."""
    import os, re, yaml
    block = next(b for b in re.findall(r"```yaml\n(.*?)```", Path("docs/dashboard-card.md").read_text(encoding="utf-8"), re.S) if "lovelace:" in b)
    py = os.environ.get("HA_PYTHON")
    if not py: return source("ha_yaml")
    code = "import json,sys; from homeassistant.const import __version__ as v; from homeassistant.components import lovelace as l; c = l.CONFIG_SCHEMA(json.loads(sys.argv[1]))['lovelace']; print(json.dumps([v, c['resource_mode']]))"
    v, mode = json.loads(subprocess.run([py, "-I", "-c", code, json.dumps(yaml.safe_load(block))], capture_output=True, text=True, check=True).stdout.splitlines()[-1])
    return mode == "yaml", f"Home Assistant {v} takes the example as resource_mode {mode!r}: resources listed in YAML load only with 'yaml'"


def cop_typical():
    """The efficiency the field asks for, at the model's own reference point, beside the recorded medians of products sold."""
    from heatpump_optimizer.thermal_model import ThermalParameters
    q = ThermalParameters()
    s = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))["cop_medians"]
    air, ground = s["air_a7w35"], s["ground_b0w35"]
    return 3.0 <= air <= 4.0 and 4.0 <= ground <= 5.0, f"the model takes the figure at {q.cop_reference_temp:g}/{q.cop_flow_reference_temp:g} degC; recorded medians: air to water {air} at 7/35, ground source {ground} at 0/35 ({s['how']})"
