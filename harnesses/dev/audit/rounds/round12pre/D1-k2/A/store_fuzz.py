"""D1 step 2: seeded store-corruption fuzz, end to end through the real setup and two refreshes.

Metric (per store, over N seeded mutants of the healthy payload, every other store healthy):
  escape       = mutants where setup raised, a setup/background task ended in an exception, or the
                 first refresh left ``last_update_success`` False / raised out of ``async_refresh``
  repeat       = mutants whose failure recurs on the NEXT refresh: the second refresh fails too, or
                 the same ``coordinator._best_effort_cycle_step`` fence (message, exception type)
                 caught an exception in both refreshes and the healthy control's fences caught none
  restart_fail = mutants whose failure recurs after a simulated restart (new hass, same disk)
  silent       = mutants whose stored document is off its declared domain (``store.off_domain``)
                 or fails to decode, and whose first boot (setup + two refreshes) emitted no integration log record the healthy
                 control did not (any level)
  key: counted on what the production seams deliver (exceptions out of
  ``ha_setup_entry``/``async_refresh``, ``last_update_success``, the fence's caught exception),
  never on the mutant's own attributes.

Command (repo root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/A/store_fuzz.py [--n 200] [--solve 10]
      [--stores a,b] [--jobs 2] [--seed 0]
  --n -C: the exhaustive set instead (every dict key dropped / set to "x" / null / [], capped at C).
  --solve K: the first K mutants per store run the real optimizer (in-process); the rest replay the
  healthy control's solve results (the solve is ~1.6 s and is not what a store loader feeds,
  except thermal_learning/price_model, which K covers).
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: see the RESULT lines (escape and
repeat 0 per store where the property holds). Machine: shared 4-core Linux sandbox.
Instrumented symbols: heatpump_optimizer.__init__:async_setup_entry (via tests/harness.py
ha_setup_entry), coordinator:HeatPumpOptimizerCoordinator._async_update_data (via async_refresh),
coordinator:_best_effort_cycle_step, store:QuarantiningStore.async_load.
"""
from __future__ import annotations

import os
import sys

for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")

sys.path.insert(0, "tests")
sys.path.insert(0, "tests/hastub")
sys.path.insert(0, "custom_components")

import argparse  # noqa: E402
import asyncio  # noqa: E402
import copy  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402

from homeassistant.util import dt as dt_util  # noqa: E402

import finite_boundary as fb  # noqa: E402  (its __main__ is guarded; import builds nothing heavy)
from zoneinfo import ZoneInfo  # noqa: E402

# Home Assistant's state: an aware clock and a configured zone (finite_boundary's Arm 4/6 seed clock).
dt_util.DEFAULT_TIME_ZONE = ZoneInfo("Europe/Stockholm")
NOW = fb._A4_NOW
dt_util.freeze(NOW)

logging.disable(logging.NOTSET)

from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_stop  # noqa: E402
from homeassistant.helpers import storage as S  # noqa: E402
import heatpump_optimizer as integ  # noqa: E402
from heatpump_optimizer import const, coordinator as cm, store as st  # noqa: E402
from heatpump_optimizer.optimizer import optimize_in_process  # noqa: E402

POOL = {"pool": None}  # one executor per case: a forked child inherits dead threads


class LoopHass(FakeHass):
    """FakeHass on a real loop: tasks are scheduled, executor jobs run on threads.

    Its bus fires events (Home Assistant's ``bus.async_fire``; the stub's FakeBus has none, which
    made the notifier raise out of every first-solve refresh, a stub artefact)."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.fired = []
        self.bus.async_fire = lambda event_type, data=None, *x, **k: self.fired.append(event_type)

    def async_create_task(self, coro, name=None, eager_start=True):
        task = asyncio.get_running_loop().create_task(coro, name=name)
        self._tasks.append(task)
        return task

    def async_create_background_task(self, coro, name=None, eager_start=True):
        return self.async_create_task(coro, name)

    async def async_add_executor_job(self, func, *args):
        return await asyncio.get_running_loop().run_in_executor(POOL["pool"], func, *args)


CFG = {
    const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
    const.CONF_DHW_TANK_VOLUME: 180.0, const.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl/set",
    **fb._FAULT_LOG_CONFIG, **fb._ROOM_SOURCE_CFG, "hybrid_source_enabled": True,
    # Reach the stores a bare install never loads: the duty arbiter (pump_duty, duty_switch),
    # the room list (room_history); the debug collector is an option (below).
    const.CONF_PUMP_DUTY_MODE: "control", "heat_pump_switch_entity": "switch.hp",
    "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow",
    const.CONF_ROOM_TEMPERATURE_ENTITIES: ["climate.a", "sensor.b"],
}
OPTIONS = {const.CONF_DEBUG_COLLECT: True}
STATES = {
    "sensor.indoor": FakeState("21.0"), "sensor.outdoor": FakeState("-3.0"),
    "switch.hp": FakeState("on"), "number.flow": FakeState("35.0"),
    "climate.a": FakeState("heat", attributes={"current_temperature": 20.5, "temperature": 21.0,
                                               "hvac_action": "heating"}),
    "sensor.b": FakeState("19.5", attributes={"unit_of_measurement": "°C"}),
    "sensor.masonry_surf": FakeState("23.5", attributes={"unit_of_measurement": "°C"}),
    "binary_sensor.masonry_fire": FakeState("off"),
}


async def _prices(self):
    hour = dt_util.now().replace(minute=0, second=0, microsecond=0)
    self._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12, 4), "level": "NORMAL",
                     "starts_at": (hour + timedelta(hours=h - 2)).isoformat()} for h in range(50)]


async def _weather(self):
    hour = dt_util.now().replace(minute=0, second=0, microsecond=0)
    self._weather_forecast = [{"datetime": (hour + timedelta(hours=h)).isoformat(), "temperature": -5.0,
                               "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0}
                              for h in range(48)]


async def _none(self):
    return None


cm.HeatPumpOptimizerCoordinator._fetch_tibber_prices = _prices
cm.HeatPumpOptimizerCoordinator._fetch_weather_forecast = _weather
cm.HeatPumpOptimizerCoordinator._fetch_solar_forecast = _none

# --- the solve: inline (no worker process); replayed in fast mode -------------------------------
SOLVE = {"real": True, "record": [], "replay": None, "i": 0}


def _run_inline(fn, args, cancelled=None):
    if fn is optimize_in_process and not SOLVE["real"] and SOLVE["replay"]:
        rec = SOLVE["replay"]
        out = rec[min(SOLVE["i"], len(rec) - 1)]
        SOLVE["i"] += 1
        return copy.deepcopy(out)
    out = fn(*args)
    if fn is optimize_in_process and SOLVE["real"]:
        SOLVE["record"].append(copy.deepcopy(out))
    return out


cm._run_in_process = _run_inline

# --- instrumentation: the cycle fence and the log ------------------------------------------------
PHASE = {"name": "setup"}
FENCED: list = []
_orig_fence = cm._best_effort_cycle_step


async def _fence_once(step, message):
    """The production fence, observed: what it caught is recorded, then it runs as written."""
    caught = []

    def wrapped():
        try:
            out = step()
        except Exception as err:  # noqa: BLE001
            caught.append(err)
            raise
        if __import__("inspect").isawaitable(out):
            async def aw():
                try:
                    return await out
                except Exception as err:  # noqa: BLE001
                    caught.append(err)
                    raise
            return aw()
        return out
    result = await _orig_fence(wrapped, message)
    for err in caught:
        FENCED.append((PHASE["name"], message, type(err).__name__, str(err)[:160]))
    return result


cm._best_effort_cycle_step = _fence_once


LOADED: set = set()
_orig_load = st.QuarantiningStore.async_load


async def _load_seen(self):
    """Reach probe: which store keys the real loaders read during the first boot."""
    if PHASE["name"].startswith("b1:"):
        LOADED.add(self._store_key)
    return await _orig_load(self)


st.QuarantiningStore.async_load = _load_seen


class _Cap(logging.Handler):
    def __init__(self):
        super().__init__(logging.DEBUG)
        self.records = []

    def emit(self, record):
        self.records.append((PHASE["name"], record.levelno, record.name, str(record.msg)[:120],
                             record.getMessage()[:200]))


CAP = _Cap()
for _name in ("heatpump_optimizer",):
    _lg = logging.getLogger(_name)
    _lg.setLevel(logging.DEBUG)
    _lg.addHandler(CAP)
    _lg.propagate = False


async def _drain(hass, timeout=30.0):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        pend = [t for t in hass._tasks if not t.done()]
        if not pend:
            return True
        await asyncio.wait(pend, timeout=max(0.1, end - time.monotonic()))
    return False


def _task_excs(hass):
    out = []
    for t in hass._tasks:
        if t.done() and not t.cancelled() and t.exception() is not None:
            e = t.exception()
            out.append((PHASE["name"], t.get_name(), type(e).__name__, str(e)[:160]))
    return out


async def _boot(phase, cycles):
    """Setup + ``cycles`` refreshes on the current disk. Returns a per-boot record."""
    rec = {"setup_exc": None, "task_excs": [], "cycles": [], "drained": True}
    hass = LoopHass()
    for eid, state in STATES.items():
        hass.states.set(eid, state)
    entry = FakeEntry(data=CFG, options=OPTIONS)
    PHASE["name"] = phase + ":setup"
    try:
        ok = await ha_setup_entry(integ, hass, entry)
        if not ok:
            rec["setup_exc"] = "returned False"
    except Exception as err:  # noqa: BLE001
        rec["setup_exc"] = f"{type(err).__name__}: {str(err)[:160]} <- {type(err.__cause__).__name__}: {str(err.__cause__)[:160]}"
    rec["drained"] &= await _drain(hass)
    rec["task_excs"] += _task_excs(hass)
    try:  # scenario_offer's reader: the options flow's offer text (no cycle reads that store)
        from heatpump_optimizer import scenario_offer
        await scenario_offer.external_offer_placeholder(hass, CFG)
    except Exception as err:  # noqa: BLE001
        rec["task_excs"].append((PHASE["name"], "scenario_offer.external_offer_placeholder",
                                 type(err).__name__, str(err)[:160]))
    coord = getattr(entry, "runtime_data", None)
    for i in range(cycles if coord is not None else 0):
        PHASE["name"] = f"{phase}:c{i + 1}"
        n_before = len(hass._tasks)
        cyc = {"ok": True, "exc": None}
        try:
            await coord.async_refresh()
            cyc["ok"] = bool(coord.last_update_success)
            if not cyc["ok"]:
                le = coord.last_exception
                cyc["exc"] = f"{type(le).__name__}: {str(le)[:120]} <- {type(getattr(le, '__cause__', None)).__name__}: {str(getattr(le, '__cause__', None))[:160]}"
        except Exception as err:  # noqa: BLE001
            cyc["ok"] = False
            cyc["exc"] = f"raised {type(err).__name__}: {str(err)[:160]}"
        rec["drained"] &= await _drain(hass)
        done_before = hass._tasks[:n_before]
        hass._tasks[:] = hass._tasks[n_before:]
        rec["task_excs"] += _task_excs(hass)
        hass._tasks[:0] = done_before
        rec["cycles"].append(cyc)
    PHASE["name"] = phase + ":stop"
    ha_stop(hass)
    await _drain(hass, 5.0)
    for t in hass._tasks:
        if not t.done():
            t.cancel()
    return rec


def run_case(disk_texts: dict, cycles=2, restart=True):
    """Seed the disk, boot twice (restart), return the record and captured logs."""
    S._DISK.clear()
    S._VERSIONS.clear()
    S.SAVE_COUNTS.clear()
    st._NEWER_ON_DISK.clear()
    getattr(cm, "_FENCED_CAUSES", set()).clear()
    for k, v in disk_texts.items():
        S._DISK[k] = v
    FENCED.clear()
    LOADED.clear()
    CAP.records.clear()
    SOLVE["i"] = 0

    async def go():
        out = {"boot1": await _boot("b1", cycles)}
        out["disk_after"] = dict(S._DISK)
        b1 = out["boot1"]
        trouble = (b1["setup_exc"] or b1["task_excs"] or any(not c["ok"] for c in b1["cycles"])
                   or any(ph.startswith("b1:c") for ph, *_ in FENCED))
        if restart is True or (restart == "auto" and trouble):
            out["boot2"] = await _boot("b2", 1)
        return out
    POOL["pool"] = ThreadPoolExecutor(2)
    try:
        out = asyncio.run(go())
    except Exception as err:  # noqa: BLE001
        out = {"harness_exc": f"{type(err).__name__}: {err}\n{traceback.format_exc()[-800:]}"}
    POOL["pool"].shutdown(wait=False, cancel_futures=True)
    out["loaded"] = set(LOADED)
    out["fenced"] = list(FENCED)
    out["logs"] = list(CAP.records)
    return out


# --- the mutation generator ----------------------------------------------------------------------
TYPE_POOL = ["x", "12,5", 0, -1, 1, True, False, None, [], {}, 3.5, "2026-13-45T99:00:00"]
NONFINITE = ["NaN", "Infinity", "-Infinity", "nan", "-inf", "1e999"]
EXTREME = [-1, -1e6, 1e14, 9.99e14, -9.99e14, 0, 1e-300, 2 ** 53, -(2 ** 40), 1e15, 2 ** 63, -0.0]
WEIRD_KEYS = ["", "~", "*", "#", "1e300", "NaN", "-1", " ", "0", "__proto__"]


def _nodes(obj, path=()):
    out = [(path, obj)]
    if isinstance(obj, dict):
        for k, v in obj.items():
            out += _nodes(v, path + (k,))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out += _nodes(v, path + (i,))
    return out


def _set(root, path, value):
    if not path:
        return value
    cur = root
    for s in path[:-1]:
        cur = cur[s]
    cur[path[-1]] = value
    return root


def _get(root, path):
    cur = root
    for s in path:
        cur = cur[s]
    return cur


def _one(rng, root):
    """Apply one structural mutation to ``root`` (a deep copy); returns (root, op)."""
    nodes = _nodes(root)
    inner = [n for n in nodes if n[0]]
    leaves = [n for n in inner if not isinstance(n[1], (dict, list))]
    nums = [n for n in leaves if isinstance(n[1], (int, float)) and not isinstance(n[1], bool)]
    conts = [n for n in inner if isinstance(n[1], (dict, list)) and n[1]]
    dicts = [n for n in nodes if isinstance(n[1], dict) and n[1]]
    lists_strs = [n for n in inner if isinstance(n[1], (list, str)) and n[1]]
    ops = ["type_swap", "drop_key", "nonfinite", "extreme", "wrap", "unwrap", "truncate",
           "str_for_container", "negate", "key_weird", "dup_list"]
    op = rng.choice(ops)
    if op == "type_swap" and inner:
        p, _ = rng.choice(inner)
        return _set(root, p, copy.deepcopy(rng.choice(TYPE_POOL))), op
    if op == "drop_key" and dicts:
        p, d = rng.choice(dicts)
        del _get(root, p)[rng.choice(list(d))]
        return root, op
    if op == "nonfinite" and leaves:
        p, _ = rng.choice(nums or leaves)
        return _set(root, p, rng.choice(NONFINITE)), op
    if op == "extreme" and leaves:
        p, _ = rng.choice(nums or leaves)
        return _set(root, p, rng.choice(EXTREME)), op
    if op == "negate" and nums:
        p, v = rng.choice(nums)
        return _set(root, p, -v if v else -1), op
    if op == "wrap" and inner:
        p, v = rng.choice(inner)
        return _set(root, p, [v] if rng.random() < 0.5 else {"v": v}), op
    if op == "unwrap" and conts:
        p, v = rng.choice(conts)
        first = v[0] if isinstance(v, list) else next(iter(v.values()))
        return _set(root, p, first), op
    if op == "truncate" and lists_strs:
        p, v = rng.choice(lists_strs)
        return _set(root, p, v[: rng.randrange(len(v))]), op
    if op == "str_for_container" and conts:
        p, v = rng.choice(conts)
        return _set(root, p, rng.choice([json.dumps(v), "{}", "[]", "x", ""])), op
    if op == "key_weird" and dicts:
        p, d = rng.choice(dicts)
        k = rng.choice(list(d))
        tgt = _get(root, p)
        tgt[rng.choice(WEIRD_KEYS)] = tgt.pop(k)
        return root, op
    if op == "dup_list":
        lists = [n for n in inner if isinstance(n[1], list) and n[1]]
        if lists:
            p, v = rng.choice(lists)
            return _set(root, p, v * rng.choice([2, 5, 50])), op
    p, _ = rng.choice(inner) if inner else ((), None)
    return _set(root, p, copy.deepcopy(rng.choice(TYPE_POOL))), "type_swap"


def mutate(healthy, rng):
    """One seeded mutant: (text written to disk, op label)."""
    r = rng.random()
    if r < 0.04:
        return json.dumps(rng.choice([[], "x", 1, None, {}, [healthy]])), "root"
    if r < 0.08:
        text = json.dumps(healthy)
        return text[: rng.randrange(1, max(2, len(text)))], "text_trunc"
    root = copy.deepcopy(healthy)
    if r < 0.25:
        labels = []
        for _ in range(rng.choice([2, 3])):
            root, op = _one(rng, root)
            labels.append(op)
        return json.dumps(root), "compound:" + "+".join(labels)
    root, op = _one(rng, root)
    return json.dumps(root), op


# --- verdicts ------------------------------------------------------------------------------------
def boot_fail(boot, cycle_idx):
    if boot is None:
        return "no boot"
    if boot.get("setup_exc"):
        return "setup: " + boot["setup_exc"]
    cyc = boot["cycles"]
    if len(cyc) <= cycle_idx:
        return "no cycle"
    if not cyc[cycle_idx]["ok"]:
        return "cycle: " + str(cyc[cycle_idx]["exc"])
    return None


def fences(out, phase):
    return {(m, t) for ph, m, t, _ in out["fenced"] if ph == phase}


def verdict(out, base):
    """Per-mutant flags against the healthy control ``base``."""
    if "harness_exc" in out:
        return {"harness": out["harness_exc"]}
    b1, b2 = out["boot1"], out.get("boot2")
    v = {}
    base_tasks = {(t[1], t[2]) for t in base["boot1"]["task_excs"] + base.get("boot2", {}).get("task_excs", [])}
    extra_tasks = [t for t in b1["task_excs"] if (t[1], t[2]) not in base_tasks]
    f1 = boot_fail(b1, 0)
    if f1 or extra_tasks:
        v["escape"] = f1 or f"task {extra_tasks[0]}"
    f2 = boot_fail(b1, 1)
    bf = {ph: fences(base, ph) for ph in ("b1:c1", "b1:c2", "b2:c1")}
    rep_f = (fences(out, "b1:c1") - bf["b1:c1"]) & (fences(out, "b1:c2") - bf["b1:c2"])
    if (f1 and f2) or rep_f:
        v["repeat"] = (f2 if f1 and f2 else f"fence {sorted(rep_f)[0]}")
    if f1 or extra_tasks or rep_f or (fences(out, "b1:c1") - bf["b1:c1"]):
        fr = boot_fail(b2, 0)
        extra2 = [t for t in (b2 or {}).get("task_excs", []) if (t[1], t[2]) not in base_tasks]
        rf2 = fences(out, "b2:c1") - bf["b2:c1"]
        if fr or extra2 or rf2:
            v["restart_fail"] = fr or (f"task {extra2[0]}" if extra2 else f"fence {sorted(rf2)[0]}")
    new_fence = (fences(out, "b1:c1") | fences(out, "b1:c2")) - bf["b1:c1"] - bf["b1:c2"]
    if new_fence:
        v["fenced"] = sorted(new_fence)[0]
    return v


def silent(key, text, out, base):
    """The document is corrupt (undecodable or off-domain) and setup logged nothing new."""
    try:
        doc = S._loads(text)
        corrupt = bool(st.off_domain(key, doc)) or not isinstance(doc, dict)
    except ValueError:
        corrupt = True
    if not corrupt or "harness_exc" in out:
        return False
    base_msgs = Counter((r[2], r[3]) for r in base["logs"] if r[0].startswith("b1:"))
    got = Counter((r[2], r[3]) for r in out["logs"] if r[0].startswith("b1:"))
    return not (got - base_msgs)


EXHAUSTIVE_SUBS = (("drop", None), ("text", "x"), ("null", None), ("list", []))


def exhaustive(healthy, cap):
    """Every dict key of the document dropped, and its value replaced by text, null and a list:
    deterministic, in walk order, at most ``cap`` mutants."""
    out = []
    for path, node in _nodes(healthy):
        if not isinstance(node, dict):
            continue
        for k in node:
            for label, sub in EXHAUSTIVE_SUBS:
                root = copy.deepcopy(healthy)
                tgt = _get(root, path)
                if label == "drop":
                    del tgt[k]
                elif tgt[k] == sub or (label == "null" and tgt[k] is None):
                    continue
                else:
                    tgt[k] = copy.deepcopy(sub)
                out.append((json.dumps(root), f"x{label}:{'/'.join(map(str, path + (k,)))}"))
    return out[:cap]


def run_store(args_tuple):
    name, key, healthy_texts, n, k_solve, seed, base, replay = args_tuple
    healthy = json.loads(healthy_texts[key])
    SOLVE["replay"] = replay
    counts = Counter()
    examples = {}
    ops = Counter()
    t0 = time.time()
    plan = exhaustive(healthy, -n) if n < 0 else None
    for i in range(len(plan) if plan is not None else n):
        rng = random.Random(f"{name}:{i}:{seed}")
        text, op = plan[i] if plan is not None else mutate(healthy, rng)
        ops[op.split(":")[0]] += 1
        SOLVE["real"] = i < k_solve
        disk = dict(healthy_texts)
        disk[key] = text
        out = run_case(disk, restart="auto")
        v = verdict(out, base)
        if silent(key, text, out, base):
            v["silent"] = op
        if key in out.get("loaded", ()):
            counts["reached"] += 1
        for flag, why in v.items():
            counts[flag] += 1
            examples.setdefault(flag, []).append((i, op, str(why)[:300], text[:300]))
    return name, {"n": len(plan) if plan is not None else n, "counts": dict(counts), "ops": dict(ops), "secs": round(time.time() - t0, 1),
                  "examples": {f: e[:6] for f, e in examples.items()},
                  "example_counts": {f: Counter(str(e[2])[:90] for e in ex).most_common(8)
                                     for f, ex in examples.items()}}


def seed_disk():
    """Every store, every section populated by its real saver (finite_boundary Arm 6's rich seed)."""
    return fb._a4_seed(enrich=fb._a6_enrich)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--solve", type=int, default=10)
    ap.add_argument("--stores", default="")
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    disk = seed_disk()
    healthy_texts = {k: json.dumps(v) for k, v in disk.items()}
    names = {fb._disk_store_name(k): k for k in disk}
    wanted = [s for s in (a.stores.split(",") if a.stores else sorted(names)) if s]
    # Healthy control, real solve, recorded for replay; run twice so its own fences are known.
    SOLVE["real"] = True
    SOLVE["record"] = []
    base = run_case(healthy_texts)
    replay = list(SOLVE["record"])
    base2 = run_case(healthy_texts)
    base["fenced"] = base["fenced"] + base2["fenced"]
    ctrl = verdict(base2, base)
    print(f"RESULT healthy_control_flags={len(ctrl)} count  # {ctrl}")
    print(f"RESULT healthy_control_solves={len(replay)} count")
    print(f"RESULT healthy_control_cycle_ok={int(boot_fail(base2['boot1'], 0) is None and boot_fail(base2['boot1'], 1) is None)} bool")
    jobs = [(s, names[s], healthy_texts, a.n, a.solve, a.seed, base, replay) for s in wanted if s in names]
    missing = [s for s in wanted if s not in names]
    if missing:
        print(f"RESULT stores_without_payload={len(missing)} count  # {missing}")
    if a.jobs > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(a.jobs, maxtasksperchild=1) as pool:
            results = pool.map(run_store, jobs, chunksize=1)
    else:
        results = [run_store(j) for j in jobs]
    tot = Counter()
    report = {}
    for name, r in sorted(results):
        report[name] = r
        c = r["counts"]
        for f in ("escape", "repeat", "restart_fail", "silent", "fenced", "harness"):
            tot[f] += c.get(f, 0)
        print(f"RESULT {name}.mutants={r['n']} count")
        for f in ("reached", "escape", "repeat", "restart_fail", "silent", "fenced", "harness"):
            print(f"RESULT {name}.{f}={c.get(f, 0)} count")
        for f, ex in r["example_counts"].items():
            print(f"#   {name} {f}: {ex}")
    for f in ("escape", "repeat", "restart_fail", "silent", "fenced", "harness"):
        print(f"RESULT total.{f}={tot[f]} count")
    print(f"RESULT stores={len(results)} count")
    try:
        print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    except OSError:
        pass
    if a.json:
        with open(a.json, "w") as fh:
            json.dump(report, fh, indent=1, default=str)


if __name__ == "__main__":
    main()
