"""M8-B: agreement test for HA state / input parsing and value-normalisation rules written more than once.

Metric (one line): per rule family, the number of (probe, implementation) cells whose output disagrees
with the named owner's output on the same probe (a raise counts as a disagreement); RESULT
disagreements_<family>=N and the total RESULT disagreements=N.
Count key: the value each production implementation RETURNS (or raises) for the probe, compared with the
owner's returned value; never an input attribute.
Command (from the baseline worktree root):
    PYTHONPATH=tests/hastub python3 /home/user/out/harness/M8-B_parse_agreement.py [--repo .] [--verbose]
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (machine: audit sandbox, linux, CPython 3.14):
    disagreements_num_text=4    pump_arbiter._observed night slot raises OverflowError on inf/-inf/Infinity/1e309
    disagreements_num_only=2    hybrid_source._finite raises, entity.payload_number accepts, an int past a double
    disagreements_unit=12       scenario_offer._scale_stat_value vs inputs.normalize_power_kw/_energy_kwh/_temperature_c
    disagreements_delta=0       heat_curve._DELTA_PER_K vs inputs.read_temperature_delta_k (null control)
    disagreements_flag=14       supply_hold.switch_reads_on, pump_arbiter._observed[silent], away.interpret_presence vs inputs.parse_bool
    disagreements_instant=3     coordinator._stored_isoformat vs drift.stored_instant
    disagreements_comparable=3  manual_plan._parse_dt, wood_fuel._as_dt vs drift.comparable_ts
    disagreements_hybrid_cost=2 hybrid_source.cost_per_kwh vs hybrid_source.setup_summary on one config key
    disagreements=40            tolerance 0: every count is deterministic
Seam rule (enumerator): ``--enumerate`` prints, one per line, every function in
custom_components/heatpump_optimizer/*.py that implements one of the families by an AST rule (see ENUM_RULES);
the agreement arms drive the implementations of each family that take a probe directly.
"""
from __future__ import annotations

import os

for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")

import argparse  # noqa: E402
import ast  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402
from types import SimpleNamespace  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=".")
ap.add_argument("--verbose", action="store_true")
ap.add_argument("--enumerate", action="store_true")
args = ap.parse_args()
REPO = Path(args.repo).resolve()
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests" / "hastub"))
PKG = REPO / "custom_components" / "heatpump_optimizer"

_t0p, _t0t = time.process_time(), time.thread_time()

# ---------------------------------------------------------------- seam rules (the enumerator)
STATE_TOKENS = {"on", "off", "unknown", "unavailable"}
UNIT_TOKENS = {"W", "kW", "MW", "Wh", "kWh", "MWh", "°F", "°C", "F", "degF", "K"}


def _calls(fn, name):
    return any(isinstance(n, ast.Call) and (getattr(n.func, "id", None) == name or getattr(n.func, "attr", None) == name)
               for n in ast.walk(fn))


def _consts(fn):
    return {n.value for n in ast.walk(fn) if isinstance(n, ast.Constant) and isinstance(n.value, str)}


def _guarded_float(fn):
    """float()/int() of a value inside a try that catches ValueError/TypeError: a hand-rolled coercion."""
    for n in ast.walk(fn):
        if isinstance(n, ast.Try):
            caught = {x.id for h in n.handlers if h.type for x in ast.walk(h.type) if isinstance(x, ast.Name)}
            if caught & {"ValueError", "TypeError"} and any(
                    isinstance(c, ast.Call) and getattr(c.func, "id", None) in ("float", "int")
                    for b in n.body for c in ast.walk(b)):
                return True
    return False


ENUM_RULES = {
    # text/number -> finite float: math.isfinite beside a float(), or a guarded float()
    "num": lambda fn: (_calls(fn, "isfinite") and (_calls(fn, "float") or _calls(fn, "finite_float")))
    or _guarded_float(fn),
    # unit conversion: a function naming two or more unit spellings, or reading a *_UNIT_TO_* table
    "unit": lambda fn: len(_consts(fn) & UNIT_TOKENS) >= 2
    or any(isinstance(n, ast.Name) and "_UNIT_TO_" in n.id for n in ast.walk(fn)),
    # on/off / unknown-unavailable state vocabulary compared in the body
    "flag": lambda fn: bool(_consts(fn) & STATE_TOKENS) and any(isinstance(n, ast.Compare) for n in ast.walk(fn)),
    # ISO instant parse
    "instant": lambda fn: _calls(fn, "fromisoformat") or _calls(fn, "parse_datetime"),
}


def enumerate_seams():
    out = []
    for p in sorted(PKG.glob("*.py")):
        tree = ast.parse(p.read_text())
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for fam, rule in ENUM_RULES.items():
                if rule(fn):
                    out.append(f"{fam}\t{p.name}:{fn.lineno}:{fn.name}")
    return out


if args.enumerate:
    for line in enumerate_seams():
        print(line)
    sys.exit(0)

# ---------------------------------------------------------------- imports of the implementations
from custom_components.heatpump_optimizer import (  # noqa: E402
    const, coordinator, drift, heat_curve, hybrid_source, inputs, pump_arbiter, replay_doc,
    scenario_offer, supply_hold, entity, away,
)

RAISE = "RAISE"


def call(f, *a, **k):
    try:
        return f(*a, **k)
    except Exception as err:  # noqa: BLE001 - a raise is an output
        return f"{RAISE}:{type(err).__name__}"


def same(a, b):
    if isinstance(a, float) and isinstance(b, float):
        if math.isnan(a) and math.isnan(b):
            return True
        return math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12)
    if isinstance(a, datetime) and isinstance(b, datetime):
        if (a.tzinfo is None) != (b.tzinfo is None):
            return False
        return a == b
    return a == b and type(a) is type(b) if not (isinstance(a, (int, float)) and isinstance(b, (int, float))
                                                  and not isinstance(a, bool) and not isinstance(b, bool)) else float(a) == float(b)


class State(SimpleNamespace):
    pass


class Hass:
    def __init__(self, states):
        self.states = SimpleNamespace(get=states.get)


RESULTS = {}
DETAIL = []


def arm(family, owner_name, owner, impls, probes, norm=lambda x: x):
    n = 0
    agree_probes = 0
    for p in probes:
        want = norm(call(owner, p))
        ok_all = True
        for name, f in impls:
            got = norm(call(f, p))
            if not same(got, want):
                n += 1
                ok_all = False
                DETAIL.append(f"{family}\tprobe={p!r}\towner {owner_name}={want!r}\t{name}={got!r}")
        agree_probes += ok_all
    RESULTS[family] = n
    print(f"RESULT disagreements_{family}={n} cells")
    print(f"RESULT agree_probes_{family}={agree_probes}/{len(probes)} probes")


# ---------------------------------------------------------------- F1: HA state text -> finite number
TEXT_PROBES = ["3.5", " 3.5 ", "21", "-0.0", "nan", "NaN", "inf", "-inf", "Infinity", "1e309", "",
               "unknown", "unavailable", "abc", None]


def _number_reading(p):
    st = None if p is None else State(state=p, attributes={})
    r = inputs.number_reading(Hass({"number.x": st} if st else {}), "number.x")
    return None if r is None else r.value


def _power_kw(p):
    return inputs.state_power_kw(State(state=p, attributes={"unit_of_measurement": "kW"}))


def _arbiter_night(p):
    """pump_arbiter._observed on a night-mode slot: the register read as an int, or None."""
    entity_id = "number.night"
    inp = SimpleNamespace(config={}, hass=Hass({entity_id: State(state=p, attributes={})}))
    orig = pump_arbiter._slot_entity
    pump_arbiter._slot_entity = lambda config, slot: entity_id  # the entity lookup only; the parse is production
    try:
        return pump_arbiter._observed(inp, "night_start_hour")
    finally:
        pump_arbiter._slot_entity = orig


def _to_int_or_none(v):
    """The owner's float rounded the way the night slot reads a register, so only acceptance and raises differ."""
    if isinstance(v, str) and v.startswith(RAISE):
        return v
    if isinstance(v, float):
        return int(round(v))
    return v


def _num_text_owner(p):
    return const.finite_float(p)


arm("num_text", "const.finite_float", lambda p: _to_int_or_none(_num_text_owner(p)), [
    ("inputs.number_reading", lambda p: _to_int_or_none(_number_reading(p))),
    ("inputs.state_power_kw", lambda p: _to_int_or_none(_power_kw(p))),
    ("replay_doc.numeric", lambda p: _to_int_or_none(float(p) if replay_doc.numeric(p) else None)),
    ("pump_arbiter._observed[night]", _arbiter_night),
], TEXT_PROBES)

def _as_double(v):
    """A returned number as a float for comparison; an int no double holds is reported, never converted here."""
    if v is None:
        return None
    try:
        return float(v)
    except OverflowError:
        return "accepted:int-past-double"


# number-only coercers (text refused by design: entity.payload_number's docstring) on non-text probes
NUM_PROBES = [3.5, 0, -2, float("nan"), float("inf"), -float("inf"), True, False, None, 10 ** 400]
arm("num_only", "const.finite_float", lambda p: const.finite_float(p), [
    ("entity.payload_number", lambda p: _as_double(entity.payload_number(p))),
    ("hybrid_source._finite", hybrid_source._finite),
    ("replay_doc._number", lambda p: None if (v := replay_doc._number(p)) is replay_doc._DROP else _as_double(v)),
], NUM_PROBES)

# ---------------------------------------------------------------- F2: unit conversion to the model's unit
POWER_UNITS = ["W", "kW", "MW", "mW", None, "", "kVA"]
ENERGY_UNITS = ["Wh", "kWh", "MWh", None, "", "kJ"]
TEMP_UNITS = ["°C", "C", "degC", "°F", "F", "degF", "K", None, ""]
VAL = 1500.0


def _unit_probe(kind_unit):
    kind, unit = kind_unit
    return kind, unit


def _owner_unit(ku):
    kind, unit = ku
    f = {"kW": inputs.normalize_power_kw, "kWh": inputs.normalize_energy_kwh, "°C": inputs.normalize_temperature_c}[kind]
    return f(VAL, unit)


def _scenario_unit(ku):
    kind, unit = ku
    return scenario_offer._scale_stat_value(VAL, unit, kind)


arm("unit", "inputs.normalize_{power_kw,energy_kwh,temperature_c}", _owner_unit,
    [("scenario_offer._scale_stat_value", _scenario_unit)],
    [("kW", u) for u in POWER_UNITS] + [("kWh", u) for u in ENERGY_UNITS] + [("°C", u) for u in TEMP_UNITS])


# temperature DELTA (K per unit) -- heat_curve keeps its own table; the owner reads TEMPERATURE_UNIT_TO_C
def _delta_owner(unit):
    st = State(state="1", attributes={} if unit is None else {"unit_of_measurement": unit})
    return inputs.read_temperature_delta_k(Hass({"sensor.d": st}), "sensor.d")


def _delta_heat_curve(unit):
    per_k = heat_curve._DELTA_PER_K.get(str(unit or "").strip())
    return None if per_k is None else 1.0 / per_k


arm("delta", "inputs.read_temperature_delta_k", _delta_owner, [("heat_curve._DELTA_PER_K", _delta_heat_curve)],
    ["K", "°C", "C", "degC", "°F", "F", "degF", None, "", "kW", "%"])

# ---------------------------------------------------------------- F3: on/off state -> flag
FLAG_PROBES = ["on", "off", "ON", "Off", " on", "true", "false", "1", "0", "", "unknown", "unavailable", None]


def _supply(p):
    orig = supply_hold.supply_switch
    supply_hold.supply_switch = lambda inp: None if p is None else State(state=p, attributes={})
    try:
        return supply_hold.switch_reads_on(SimpleNamespace())
    finally:
        supply_hold.supply_switch = orig


def _arbiter_silent(p):
    entity_id = "switch.silent"
    inp = SimpleNamespace(config={}, hass=Hass({} if p is None else {entity_id: State(state=p, attributes={})}))
    orig = pump_arbiter._slot_entity
    pump_arbiter._slot_entity = lambda config, slot: entity_id
    try:
        return pump_arbiter._observed(inp, "silent")
    finally:
        pump_arbiter._slot_entity = orig


arm("flag", "inputs.parse_bool", lambda p: None if p is None else inputs.parse_bool(p), [
    ("supply_hold.switch_reads_on", _supply),
    ("pump_arbiter._observed[silent]", _arbiter_silent),
    ("away.interpret_presence[input_boolean]", lambda p: away.interpret_presence(p, "input_boolean.away")),
], FLAG_PROBES)

# ---------------------------------------------------------------- F4: stored ISO instant
AWARE = datetime(2026, 1, 1, 6, 0, tzinfo=timezone.utc)
INSTANT_PROBES = ["2026-01-01T06:00:00+00:00", "2026-01-01T06:00:00", "2026-01-01T07:00:00+01:00",
                  " 2026-01-01T06:00:00+00:00 ", "2026-01-01T06:00:00Z", "garbage", "", None,
                  AWARE, AWARE.replace(tzinfo=None), 12345]


def _instant_utc(v):
    """Normalise to an aware UTC instant (naive read as UTC, both rules' zone here) so only parse acceptance and
    the instant differ; a raise stays a raise."""
    if isinstance(v, datetime):
        return drift.utc_instant(v)
    return v


arm("instant", "drift.stored_instant", lambda p: _instant_utc(drift.stored_instant(p)), [
    ("coordinator._stored_isoformat", lambda p: _instant_utc(coordinator._stored_isoformat(p, None))),
], INSTANT_PROBES)

# ---------------------------------------------------------------- F5: timestamp made comparable with a reference
from zoneinfo import ZoneInfo  # noqa: E402
from custom_components.heatpump_optimizer import manual_plan, wood_fuel  # noqa: E402

_LOCAL = ZoneInfo("Europe/Stockholm")
_REFS = {"aware_local": datetime(2026, 1, 1, 12, 0, tzinfo=_LOCAL),
         "aware_utc": datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc),
         "naive": datetime(2026, 1, 1, 12, 0)}
CMP_PROBES = [(raw, ref) for raw in ("2026-01-01T06:00:00", "2026-01-01T06:00:00+00:00", "2026-01-01T07:00:00+01:00")
              for ref in _REFS]


def _cmp_norm(v):
    """Aware results as UTC instants; naive results as they are (a naive grid's wall clock)."""
    return drift.utc_instant(v) if isinstance(v, datetime) and v.tzinfo is not None else v


arm("comparable", "drift.comparable_ts", lambda p: _cmp_norm(drift.comparable_ts(p[0], _REFS[p[1]])), [
    ("manual_plan._parse_dt", lambda p: _cmp_norm(manual_plan._parse_dt(p[0], _REFS[p[1]]))),
    ("wood_fuel._as_dt", lambda p: _cmp_norm(wood_fuel._as_dt(p[0], [_REFS[p[1]]]))),
], CMP_PROBES)

# ---------------------------------------------------------------- F1b: one config key read twice in one module
from custom_components.heatpump_optimizer.const import CONF_HYBRID_SOURCE_COST  # noqa: E402

arm("hybrid_cost", "hybrid_source.setup_summary[cost]",
    lambda p: hybrid_source.setup_summary({CONF_HYBRID_SOURCE_COST: p}, "x")["cost"],
    [("hybrid_source.cost_per_kwh", lambda p: hybrid_source.cost_per_kwh({CONF_HYBRID_SOURCE_COST: p}))],
    [0.25, 0, 3, "0.25", " 1.5 ", float("nan"), float("inf"), True, None, "abc"])

total = sum(RESULTS.values())
if args.verbose:
    for line in DETAIL:
        print("DETAIL", line)
print(f"RESULT disagreements={total} cells")
print(f"RESULT enumerated_seams={len(enumerate_seams())} functions")
pc, tc = time.process_time() - _t0p, time.thread_time() - _t0t
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    swap = [ln for ln in Path('/proc/vmstat').read_text().splitlines() if ln.startswith('pswpin')]
    print(f"RESULT swapins={swap[0].split()[1] if swap else 0}")
except OSError:
    print("RESULT swapins=0")
