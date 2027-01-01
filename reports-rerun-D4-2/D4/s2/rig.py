"""Shared driver for the D4-s2 harnesses: renders every config, options and wizard page.

Not a harness: prints nothing. Imported by the *.py harnesses beside it, all run from
the export root with PYTHONPATH=tests/hastub. Baseline 9b111749abb5.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, json, sys, tempfile, time, pathlib
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="d4s2-"))
ROOT = pathlib.Path.cwd()
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "custom_components")]
from harness import FakeEntry, FakeHass  # noqa: E402
from heatpump_optimizer import config_flow as cf, const  # noqa: E402
CC = ROOT / "custom_components/heatpump_optimizer"
LANGS = ("en", "sv", "da", "nb", "fi", "de")
T = {l: json.loads((CC / f"translations/{l}.json").read_text()) for l in LANGS}
STRINGS = json.loads((CC / "strings.json").read_text())
SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
_T0 = (time.process_time(), time.thread_time())

BASE = {"tibber_token": "x", "weather_entity": "weather.home"}
#: one configuration that satisfies every ``when`` predicate in turn (two arms: one and two zones)
FULL = {**BASE, "heat_pump_switch_entity": "switch.hp", "space_setpoint_unit": const.SPACE_SETPOINT_WATER_UNITS[0]
        if isinstance(const.SPACE_SETPOINT_WATER_UNITS, (list, tuple)) else sorted(const.SPACE_SETPOINT_WATER_UNITS)[0],
        "cop_entity": "sensor.cop", "heat_pump_mode_entity": "select.mode", "wood_furnace_enabled": True,
        "hybrid_source_enabled": True, "room_source_a_kind": "", "room_source_b_kind": "",
        "heat_curve_target_kind": cf.HEAT_CURVE_KIND_PERSISTENT, "dhw_windows_by_day": True,
        "ecl110_displace_set_topic": "a/b", "ecl110_command_topic": "a/c",
        "upper_floor_emitters": None, "power_entity": "sensor.p", "house_power_entity": "sensor.hp"}


def sch(form):
    s = form.get("data_schema")
    return s.schema if s is not None else {}


def leaves(schema, group=None):
    """(group, key, marker, widget) for every field, sections flattened."""
    for marker, widget in schema.items():
        inner = cf._section_inner(widget)
        if inner is None:
            yield group, str(getattr(marker, "schema", marker)), marker, widget
        else:
            yield from leaves(inner.schema, str(getattr(marker, "schema", marker)))


def options_flow(conf, states=None, language="en"):
    flow = cf.HeatPumpOptimizerOptionsFlow(FakeEntry(data=dict(conf)))
    flow.hass = FakeHass(states or {})
    flow.hass.config.language = language
    return flow


def run(coro):
    return asyncio.run(coro)


def option_pages(conf, states=None, language="en"):
    """{step: rendered form} for every options page."""
    out = {}
    for page in cf._OPTION_PAGES:
        flow = options_flow(conf, states, language)
        out[page.step] = run(getattr(flow, f"async_step_{page.step}")(None))
    return out


def tail():
    c, t = time.process_time() - _T0[0], time.thread_time() - _T0[1]
    print(f"RESULT thread_factor={c / max(t, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    sw = next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")), "0")
    print(f"RESULT swapins={sw} count")
