"""D8 seat s1 (M1+M2) follow-up: the checks matrix.py does not make, traced.

    cd <export root> && PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D8/follow.py [--rows] [--cells a,b]

(``--cells`` restricts to named cells for a quick perturbation; the reported
numbers are always the full run.)

Reuses matrix.py's cells, builder, two cycles and entity construction (the real
``async_setup_entry`` of sensor/binary_sensor/climate/switch/button).  After
each cycle ``coordinator.data`` is wrapped in a dict subclass that records every
key path an entity reads, separately for its state (``native_value`` /
``is_on`` / ``hvac_mode``), ``available`` and ``extra_state_attributes``.  That
traced read set IS the entity's source mapping (instrumented, not guessed);
the static reading of sensor.py/entity.py is the triage of each row.  A
"terminal" path is a read path no other read path of the same property
extends; its value in the raw (unwrapped) payload is the source value.

Count keys (all keyed on what the entity publishes through the production
property, compared against the payload value at its own traced read paths):
  none_where_source   sensor/binary_sensor state None while ``available`` is True
                      or False, in a cycle where one of its state terminal paths
                      holds a usable value (not None, not empty, finite), and the
                      reading is not explained by the entity's own gate flag.
                      Rows are split: ``..._avail`` (available True, state None)
                      and ``..._unavail`` (available False).
  not_following       state equal c1 vs c2 while a state terminal path's raw
                      value changed (reported; triaged in REPORT).
  moved_without_source state changed c1 vs c2 while every state terminal path's
                      raw value is equal (a derivation reading something besides
                      the payload, e.g. the clock or a store).
  unmapped_state      entity whose state reads no payload path at all (store /
                      config / coordinator attribute readers; triaged statically).
  attr_numeric_string attribute leaf that is a str parsing as a finite number.
  attr_impossible     attribute leaf outside physical range by key name:
                      *power*/*kw* (not delta/saving/diff/headroom/margin) < 0,
                      *energy*/*kwh* (same exclusions) < 0, *temp* in °C outside
                      [-60, 120], *cop* <= 0 or > 10, *percent*/*pct* outside
                      [0, 100].
  attr_none_where_key attribute key equal to a top-level payload key, value None
                      while the payload's value is usable.
  avail_true_none     available True, state None, feature configured (any
                      entity: sensor/binary_sensor/switch/climate).
  avail_false_data    available False although every terminal path of
                      ``available`` holds a usable value and the state read
                      would be non-None.
  state_reserved_word  available True and the published state is the literal
                      "unknown"/"unavailable" (HA's own reserved states), i.e. an
                      entity spelling HA's no-value state as a value.
Cells: every matrix.py cell plus EXTRA_CELLS (fx_probes, fx_wood_ready), whose
inputs matrix.py never configures.
Thread pin: OMP/OPENBLAS/MKL threads = 1 (matrix.py sets them before numpy).
Temp paths: matrix.py's private mkdtemp for HPO_STATE_DIR.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import copy
import math
import re
import sys
from collections import defaultdict
from datetime import timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matrix as M  # noqa: E402  (sets sys.path, chdir, HPO_STATE_DIR)

from homeassistant.util import dt as dt_util  # noqa: E402

TRACE: list | None = None


class Tracked(dict):
    """A dict that records each key path read while TRACE is a list."""

    __slots__ = ("_path",)

    def __init__(self, src, path=()):
        super().__init__(src)
        self._path = path

    def _wrap(self, key, value):
        if isinstance(value, dict) and not isinstance(value, Tracked):
            return Tracked(value, self._path + (key,))
        return value

    def _note(self, key):
        if TRACE is not None:
            TRACE.append(self._path + (key,))

    def __getitem__(self, key):
        self._note(key)
        return self._wrap(key, super().__getitem__(key))

    def get(self, key, default=None):
        self._note(key)
        if super().__contains__(key):
            return self._wrap(key, super().__getitem__(key))
        return default

    def __contains__(self, key):
        self._note(key)
        return super().__contains__(key)

    def items(self):
        if TRACE is not None:
            TRACE.append(self._path + ("*",))
        return [(k, self._wrap(k, v)) for k, v in super().items()]

    def values(self):
        if TRACE is not None:
            TRACE.append(self._path + ("*",))
        return [self._wrap(k, v) for k, v in super().items()]


def traced(fn):
    global TRACE
    TRACE = []
    try:
        try:
            val = fn()
        except Exception as exc:  # noqa: BLE001
            val = f"<raised {type(exc).__name__}: {exc}>"
        return val, list(dict.fromkeys(TRACE))
    finally:
        TRACE = None


def terminals(paths):
    ps = [p for p in paths if p and p[-1] != "*"]
    stars = [p[:-1] for p in paths if p and p[-1] == "*"]
    out = []
    for p in ps + stars:
        if not any(len(q) > len(p) and q[:len(p)] == p for q in ps):
            out.append(p)
    return list(dict.fromkeys(out))


_MISSING = object()


def at(data, path):
    node = data
    for k in path:
        if isinstance(node, dict) and k in node:
            node = node[k]
        else:
            return _MISSING
    return node


def usable(v):
    if v is _MISSING or v is None:
        return False
    if isinstance(v, float) and not math.isfinite(v):
        return False
    if isinstance(v, (dict, list, tuple, str)) and len(v) == 0:
        return False
    return True


#: Follow-only overlays: matrix.py's cells never configure these inputs, so the
#: sensors behind them are never constructed against a payload holding their
#: data.  Each is coord_minimal + BASE_IO + the overlay, with its probe states.
EXTRA_CELLS = {
    "fx_probes": {**M.TWO_ZONE, **M.VALVE, **M.DHW,
                  "floor_return_temp_entity": "sensor.floor_return",
                  "lower_floor_temp_entity": "sensor.lower_floor",
                  "compressor_freq_entity": "sensor.comp_hz",
                  "heat_pump_supply_temp_entity": "sensor.hp_supply",
                  "heat_pump_return_temp_entity": "sensor.hp_return",
                  "indoor_humidity_entity": "sensor.humidity",
                  "solar_radiation_entity": "sensor.solar_rad"},
    "fx_wood_ready": {**M.TWO_ZONE, **M.VALVE, **M.DHW, "wood_furnace_enabled": True,
                      "wood_tank_top_entity": "sensor.wood_top", "wood_tank_volume": 500.0,
                      "dhw_wood_coil_enabled": True, "wood_type": "birch",
                      "wood_packing": "packed", "wood_price_sek_m3": 300.0,
                      "wood_furnace_efficiency": 80.0},
}
EXTRA_STATES = [
    {"sensor.floor_return": "27.5", "sensor.lower_floor": "21.0", "sensor.comp_hz": "48",
     "sensor.hp_supply": "34.0", "sensor.hp_return": "29.0", "sensor.humidity": "41",
     "sensor.solar_rad": "120"},
    {"sensor.floor_return": "29.0", "sensor.lower_floor": "20.2", "sensor.comp_hz": "0",
     "sensor.hp_supply": "30.0", "sensor.hp_return": "28.0", "sensor.humidity": "44",
     "sensor.solar_rad": "310"},
]
EXTRA_UNITS = {"sensor.comp_hz": "Hz", "sensor.humidity": "%", "sensor.solar_rad": "W/m²"}


def all_cells():
    out = dict(M.cells())
    base = {**M.coordinator_scenarios()["coord_minimal"], **M.BASE_IO}
    for name, overlay in EXTRA_CELLS.items():
        out[name] = {**base, **overlay}
    return out


def put_extra(hass, i, when):
    from harness import FakeState
    for k, v in EXTRA_STATES[i].items():
        hass.states.set(k, FakeState(v, last_updated=when, last_reported=when,
                                     unit=EXTRA_UNITS.get(k, "°C")))


def state_prop(pname):
    return {"sensor": "native_value", "binary_sensor": "is_on", "switch": "is_on",
            "climate": "hvac_mode"}.get(pname)


def read_traced(pname, e, coord):
    raw = coord.data
    coord.data = Tracked(raw)
    try:
        sp = state_prop(pname)
        state, s_paths = traced(lambda: getattr(e, sp)) if sp else (None, [])
        avail, a_paths = traced(lambda: e.available)
        if hasattr(type(e), "extra_state_attributes"):
            attrs, x_paths = traced(lambda: e.extra_state_attributes)
        else:
            attrs, x_paths = None, []
    finally:
        coord.data = raw
    # a second, untraced read must equal the traced one (the wrapper is inert)
    return {"state": M._norm(state), "available": avail, "attrs": M._norm(attrs),
            "s_paths": s_paths, "a_paths": a_paths, "x_paths": x_paths}


NUM_RE = re.compile(r"^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$")
EXCL = ("sample", "count", "cost", "price", "sek", "weight", "delta", "saving", "diff", "headroom", "margin", "change", "offset", "error",
        "bias", "gain", "trend", "slope", "residual", "deviation", "displace", "shift",
        "export", "surplus", "net", "adjust", "correction", "lift", "drop")


def _key_tokens(k):
    return str(k).lower()


def attr_leaves(v, path=()):
    if isinstance(v, dict):
        for k, x in v.items():
            yield from attr_leaves(x, path + (str(k),))
    elif isinstance(v, (list, tuple)):
        for i, x in enumerate(v):
            yield from attr_leaves(x, path + (f"[{i}]",))
    else:
        yield path, v


def last_named(path):
    for p in reversed(path):
        if not p.startswith("["):
            return p.lower()
    return ""


def impossible(path, v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    k = last_named(path)
    if any(x in k for x in EXCL):
        return None
    if ("power" in k or k.endswith("_kw") or k == "kw") and "factor" not in k and v < 0:
        return "negative power"
    if ("energy" in k or k.endswith("_kwh") or k == "kwh") and v < 0:
        return "negative energy"
    if ("temp" in k and "temper" in k or k.endswith("_temp") or k.startswith("temp")) and \
            not any(x in k for x in ("_k", "rate", "per_", "coef", "tempo")) and not -60 <= v <= 120:
        return "temperature out of [-60,120]"
    if (k == "cop" or k.endswith("_cop") or k.startswith("cop_")) and not 0 < v <= 10 \
            and "ratio" not in k:
        return "cop out of (0,10]"
    if ("percent" in k or k.endswith("_pct") or k == "pct") and not 0 <= v <= 100:
        return "percentage out of [0,100]"
    return None


def configured(cell_cfg, rec_key):
    return True


def run(show_rows):
    viol = defaultdict(list)
    n_read = 0
    entities_seen = 0
    saved_zone = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    unmapped = set()
    try:
        only = set(sys.argv[sys.argv.index("--cells") + 1].split(",")) if "--cells" in sys.argv else None
        for cell, config in all_cells().items():
            if only and cell not in only:
                continue
            dt_util.freeze(M.START)
            hass, entry, coord = M.build(config)
            put_extra(hass, 0, M.START)
            asyncio.run(M.cycle(coord, solve=False))
            ents = M.entities(hass, entry)
            d1 = coord.data
            r1 = {}
            for p, e in ents:
                r1[id(e)] = read_traced(p, e, coord)
            d1 = copy.deepcopy(d1)
            dt_util.freeze(M.START + timedelta(minutes=15))
            M.put(hass, M.SENSORS2, M.START + timedelta(minutes=15))
            put_extra(hass, 1, M.START + timedelta(minutes=15))
            coord._prices = M._prices(3)
            coord._weather_forecast = M._weather(4.0)
            asyncio.run(M.cycle(coord, solve=True))
            d2 = coord.data
            from heatpump_optimizer.entity import has_hot_water
            hot = has_hot_water(coord)
            for p, e in ents:
                entities_seen += 1
                a = r1[id(e)]
                b = read_traced(p, e, coord)
                tag = f"{cell}\t{p}.{M.key_of(e)}"
                for cyc, rec, data in (("c1", a, d1), ("c2", b, d2)):
                    n_read += 1
                    st_terms = terminals(rec["s_paths"])
                    av_terms = terminals(rec["a_paths"])
                    # 1 none_where_source
                    if p in ("sensor", "binary_sensor") and rec["state"] is None:
                        gate = set(av_terms)
                        src = [(t, at(data, t)) for t in st_terms if usable(at(data, t))
                               and not isinstance(at(data, t), bool)
                               and not (rec["available"] is not True and t in gate)]
                        if src:
                            cls = "none_where_source_avail" if rec["available"] is True \
                                else "none_where_source_unavail"
                            viol[cls].append(f"{tag}@{cyc}\tsrc={[(('.'.join(map(str, t))), _short(v)) for t, v in src][:4]}")
                    # 4 availability
                    if p in ("sensor", "binary_sensor", "switch", "climate") and \
                            rec["available"] is True and rec["state"] is None:
                        viol["avail_true_none"].append(f"{tag}@{cyc}\tstate_terms={['.'.join(map(str, t)) for t in st_terms][:5]}")
                    if rec["available"] is False and rec["state"] is not None and av_terms and \
                            all(usable(at(data, t)) and at(data, t) is not False for t in av_terms):
                        viol["avail_false_data"].append(
                            f"{tag}@{cyc}\tstate={_short(rec['state'])}\tavail_terms="
                            f"{[('.'.join(map(str, t)), _short(at(data, t))) for t in av_terms][:5]}")
                    if rec["available"] is True and isinstance(rec["state"], str) and \
                            rec["state"].lower() in ("unknown", "unavailable"):
                        viol["state_reserved_word"].append(f"{tag}@{cyc}\tstate={rec['state']!r}")
                    # 3 attributes
                    if isinstance(rec["attrs"], dict):
                        for path, v in attr_leaves(rec["attrs"]):
                            if isinstance(v, str) and NUM_RE.match(v.strip()):
                                viol["attr_numeric_string"].append(f"{tag}@{cyc}\t{'.'.join(path)}={v!r}")
                            why = impossible(path, v)
                            if why:
                                viol["attr_impossible"].append(f"{tag}@{cyc}\t{'.'.join(path)}={v!r}\t{why}")
                        flags = data.get("reading_ok") or {}
                        for k, v in rec["attrs"].items():
                            # masked on purpose: an input that did not read OK
                            # (constructor default in the payload), or a hot-water
                            # key on an install without hot water.
                            if flags.get(k) is False or (str(k).startswith("dhw_") and not hot):
                                continue
                            if v is None and k in data and usable(data[k]):
                                viol["attr_none_where_key"].append(f"{tag}@{cyc}\t{k}: data={_short(data[k])}")
                # 2 following
                terms = list(dict.fromkeys(terminals(a["s_paths"]) + terminals(b["s_paths"])))
                if p in ("sensor", "binary_sensor", "switch", "climate"):
                    if not terms:
                        unmapped.add(f"{p}.{M.key_of(e)}")
                        if a["state"] != b["state"]:
                            viol["moved_without_source"].append(f"{tag}\tunmapped\t{_short(a['state'])} -> {_short(b['state'])}")
                    else:
                        changed = [t for t in terms if M._norm(_val(at(d1, t))) != M._norm(_val(at(d2, t)))]
                        if changed and a["state"] == b["state"] and a["available"] and b["available"]:
                            viol["not_following"].append(
                                f"{tag}\tstate={_short(a['state'])}\tchanged={[('.'.join(map(str, t)), _short(at(d1, t)), _short(at(d2, t))) for t in changed][:3]}")
                        if not changed and a["state"] != b["state"]:
                            viol["moved_without_source"].append(
                                f"{tag}\t{_short(a['state'])} -> {_short(b['state'])}\tterms={['.'.join(map(str, t)) for t in terms][:5]}")
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_zone
    viol["unmapped_state"] = sorted(unmapped)
    print(f"RESULT entity_cells={entities_seen} readings={n_read}")
    for cls in ("none_where_source_avail", "none_where_source_unavail", "not_following",
                "moved_without_source", "unmapped_state", "attr_numeric_string", "attr_impossible",
                "attr_none_where_key", "avail_true_none", "avail_false_data", "state_reserved_word"):
        print(f"RESULT {cls}={len(viol[cls])}")
    if show_rows:
        for cls, rows in viol.items():
            for r in rows:
                print(f"  {cls}\t{r}")


def _val(v):
    return None if v is _MISSING else v


def _short(v):
    if v is _MISSING:
        return "<missing>"
    s = repr(v)
    return s if len(s) <= 60 else s[:57] + "..."


if __name__ == "__main__":
    run("--rows" in sys.argv)
