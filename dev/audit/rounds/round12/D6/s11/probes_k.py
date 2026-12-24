"""D6-s11 group K: whether each English store.py / room_record.py string literal holds when the loader is driven.

Command (from the export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_k.py
Expected: one PROBE line per claim; FAILS for window_restart, defrost_bucket, pair_warning, row_repair,
receipt_totals, off_domain_message; HOLDS otherwise; 0 errored. Baseline: 3b7bae2f. Machine: 4-CPU Linux container.
The seed stores and loader wiring are the definitions of tests/finite_boundary.py, taken by AST
(its checks are not run).
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from probe_lib import probe, main

import ast, asyncio, copy, inspect, json, logging
from datetime import datetime, timedelta, timezone

_ROOT = os.getcwd()
_NAMES = {"_A4_NOW", "ENTRY_ID", "ROOT", "PKG", "_FAULT_LOG_CONFIG", "_ROOM_SOURCE_CFG", "_A6_RESTORED",
          "LOADERS", "_NOTIFIERS", "_build_coord", "_leaf_paths", "_set_path", "_save_notifier",
          "_load_notifier", "_notifier_for", "_debug_for", "_load_debug", "_save_debug", "_save_room_history",
          "_load_fault_log", "_load_slab_state", "_save_slab_state", "_save_room_source", "_save_fault_log",
          "_disk_store_name", "_disk_store_key", "_a4_seed", "_a6_enrich", "_a6_savers", "_a6_roundtrip", "_a6_get"}
_G = {}


class _Tap(logging.Handler):
    def __init__(self):
        super().__init__(logging.DEBUG)
        self.seen = []

    def emit(self, r):
        self.seen.append((r.levelname, r.msg, r.args, r.getMessage()))


TAP = _Tap()
logging.getLogger().addHandler(logging.NullHandler())
_log = logging.getLogger("heatpump_optimizer")
_log.addHandler(TAP)
_log.setLevel(logging.DEBUG)
_log.propagate = False


def G():
    if not _G:
        src = os.path.join(_ROOT, "tests", "finite_boundary.py")
        body = []
        for n in ast.parse(open(src).read()).body:
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                body.append(n)
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in _NAMES:
                body.append(n)
            elif isinstance(n, (ast.Assign, ast.AnnAssign)):
                t = n.targets[0] if isinstance(n, ast.Assign) else n.target
                if isinstance(t, ast.Name) and t.id in _NAMES:
                    body.append(n)
        _G.update(__file__=src, __name__="fb")
        exec(compile(ast.Module(body=body, type_ignores=[]), src, "exec"), _G)
        _G["SEED"] = _G["_a4_seed"](_G["_a6_enrich"])
        _G["SAVERS"] = _G["_a6_savers"]()
    return _G


def seed(store):
    return copy.deepcopy(G()["SEED"][G()["_disk_store_key"](store)])


def rt(store, doc):
    """What the real loader holds after reading ``doc``, as the real saver writes it."""
    after, esc = G()["_a6_roundtrip"](store, copy.deepcopy(doc), G()["SAVERS"])
    assert not esc, (store, esc)
    return after or {}


def poke(store, path, val="x", prep=None):
    """(healthy round trip, round trip with one cell replaced)."""
    d = seed(store)
    if prep:
        prep(d)
    base = rt(store, d)
    G()["_set_path"](d, tuple(path), val)
    return base, rt(store, d)


def at(doc, *path):
    for p in path:
        doc = doc[p]
    return doc


# "NaN" the string: the load boundary reads it as None (a bare NaN token is refused by the JSON reader)
BAD = ("x", "NaN")


@probe
def duty_switch_whole():
    res = []
    for leaf in ("k", "stopped", "off_s", "first_day", "censored"):
        for v in (BAD if leaf != "first_day" else ("x", "2026-13-45")):
            p = ["directions", "space_dhw", leaf] + ([0] if leaf == "off_s" else [])
            if leaf == "off_s":
                p = ["directions", "dhw_space", leaf, 0]
            _, a = poke("duty_switch", p, v)
            res.append(a["directions"]["dhw_space"]["k"] == 0.0 and a["directions"]["dhw_space"]["stopped"] == 0
                       and not a.get("dhw_approach", {}).get("samples"))
    return all(res), f"bad direction field empties both directions and approach: {res}"


@probe
def approach_whole():
    res = []
    for p in (["dhw_approach", "short"], ["dhw_approach", "samples", 0, 0], ["dhw_approach", "raised"]):
        for v in BAD:
            b, a = poke("duty_switch", p, v)
            held = a.get("dhw_approach") or {}
            res.append(b["dhw_approach"]["samples"] != [] and not held.get("samples") and not held.get("raised")
                       and not held.get("short") and a["directions"] == b["directions"])
    return all(res), f"approach empties, directions kept: {res}"


@probe
def row_repair():
    b, a = poke("price_model", ["model", "shapes", 0, 3], 50.0)
    shapes = sum(x != y for x, y in zip(b["model"]["shapes"][0], a["model"]["shapes"][0]))
    _, q = poke("price_model", ["model", "quarter_factors", 0, 3], 50.0)
    quarters = sum(x != y for x, y in zip(b["model"]["quarter_factors"][0], q["model"]["quarter_factors"][0]))
    _, u = poke("price_model", ["model", "shapes", 0, 3], "x")
    flat = [set(r) == {1.0} for r in u["model"]["shapes"]]
    ok = shapes == 24 and quarters == 96
    return ok, (f"out-of-range cell: {shapes}/24 shape cells but {quarters}/96 quarter_factors cells changed; "
                f"unreadable 'x' cell: not clipped, both shape rows flat={flat}")


@probe
def pair_warning():
    def prep(d):
        d["model"]["days"] = [4, 3]
        d["model"]["quarter_days"] = [4, 3]
    out = {}
    for f, p in (("days", ["model", "days", 0]), ("quarter_days", ["model", "quarter_days", 0]),
                 ("residual_var", ["model", "residual_var", 0, 3])):
        TAP.seen.clear()
        _, a = poke("price_model", p, "x", prep)
        warned = any(l == "WARNING" for l, *_ in TAP.seen)
        v = a["model"][f]
        restarted = v == [0, 0] if f != "residual_var" else all(set(r) == {0.0} for r in v)
        out[f] = (restarted, warned)
    return all(r and w for r, w in out.values()), f"(pair restarted, WARNING logged) per field: {out}"


@probe
def profile_norm():
    coord = G()["_build_coord"]()
    ln = coord._dhw_learner
    default = ln.normalize_profile(list(ln._params().dhw_hourly_draw_pattern))
    mean = sum(ln.normalize_profile([0.5, 1.0] * 12)) / 24
    res = []
    for v in BAD:
        _, a = poke("dhw_profile", ["hourly_profile", 3], v)
        res.append(all(abs(x - y) < 1e-9 for x, y in zip(a["hourly_profile"], default)))
    return abs(mean - 1) < 1e-9 and all(res), f"mean={mean}; bad hour -> configured default profile whole: {res}"


def _fit(d):
    d["vent_cusum"].update(reference=[0.1, 0.2], reference_cov=[1.0, 0.0, 0.0, 1.0])


@probe
def cusum_refit():
    from heatpump_optimizer.drift import Cusum
    res = []
    for p in (["vent_cusum", "reference", 1], ["vent_cusum", "reference_cov", 1]):
        for v in BAD:
            b, a = poke("thermal_learning", p, v, _fit)
            res.append(b["vent_cusum"]["reference"] == [0.1, 0.2] and a["vent_cusum"]["reference"] is None
                       and a["vent_cusum"]["reference_cov"] is None)
    src = inspect.getsource(Cusum._departure)
    reseed = "self.reference is None" in src
    return all(res) and reseed, f"fit dropped: {res}; source: Cusum._departure re-seeds on None={reseed}"


@probe
def restated():
    res = []
    for p, v in ((["month_reports", "2025-12", "total_sek"], "x"), (["month_reports", "2025-12", "total_sek"], 99.0),
                 (["month_reports", "2025-12", "basis", 0], "x")):
        _, a = poke("ledger", p, v)
        r = a["month_reports"]["2025-12"]
        res.append(r["total_sek"] == 4.0 and r["basis"] == ["spot"])
    return all(res), f"total_sek/basis restated from lines: {res}"


@probe
def written_pair():
    res = []
    for p, v in ((["written", "dhw_setpoint", 0], "x"), (["written", "dhw_setpoint", 1], "x"),
                 (["written", "mode", 0], 5), (["written", "silent", 0], "x")):
        b, a = poke("pump_duty", p, v)
        res.append(p[1] in b["written"] and p[1] not in a["written"] and len(a["written"]) == len(b["written"]) - 1)
    return all(res), f"slot pair dropped alone: {res}"


@probe
def ledger_line():
    b, a = poke("ledger", ["ledger", "months", "2026-01", "lines", "savings_baseline", "kwh"])
    m = a["ledger"]["months"]["2026-01"]
    return "savings_baseline" not in m["lines"] and "spot_price" in m["meta"], f"lines={m['lines']}"


@probe
def ledger_mean():
    res = []
    for f in ("sum", "count"):
        _, a = poke("ledger", ["ledger", "months", "2026-01", "meta", "spot_price", f])
        m = a["ledger"]["months"]["2026-01"]
        res.append("spot_price" not in m["meta"] and "savings_baseline" in m["lines"])
    return all(res), f"mean dropped alone: {res}"


@probe
def receipt_totals():
    def prep(d):
        d["month_reports"]["2025-12"]["reasons"] = {"cheap": {"kwh": 1.0, "sek": 2.0}}
    out = {}
    for name, p in (("month", ["month"]), ("lines", ["lines", "spot", "kwh"]), ("reasons", ["reasons", "cheap", "kwh"]),
                    ("total_kwh", ["total_kwh"]), ("total_sek", ["total_sek"])):
        _, a = poke("ledger", ["month_reports", "2025-12"] + p, "x", prep)
        out[name] = "2025-12" not in a["month_reports"]
    return all(out.values()), f"receipt dropped by an unreadable field: {out}"


@probe
def comparison_drop():
    _, a = poke("ledger", ["month_reports", "2025-12", "contract_comparison", "kwh"])
    r = a["month_reports"]["2025-12"]
    cc = r.get("contract_comparison")
    return not cc and r["total_kwh"] == 3.0, f"contract_comparison={cc}, receipt kept total_kwh={r['total_kwh']}"


@probe
def book_pair():
    res = {}
    for f in ("kwh", "sek", "spot_sum", "spot_h", "kwh_lo", "sek_lo"):
        _, a = poke("ledger", ["score_day", f])
        pair = {"kwh": ("kwh", "sek"), "sek": ("kwh", "sek"), "spot_sum": ("spot_sum", "spot_h"),
                "spot_h": ("spot_sum", "spot_h"), "kwh_lo": ("kwh_lo", "sek_lo"), "sek_lo": ("kwh_lo", "sek_lo")}[f]
        res[f] = all(a["score_day"].get(k, 0.0) == 0.0 for k in pair)
    return all(res.values()), f"pair reads 0: {res}"


@probe
def day_keys_book():
    _, a = poke("ledger", ["score_day", "day"])
    return a["score_day"] == {"free_streak": 1.0}, f"score_day={a['score_day']}"


@probe
def advice_drop():
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
    res = []
    for k in ("candidate_kw", "month", "feasible"):
        _, a = poke("ledger", ["fuse_advisor", k])
        res.append(not a.get("fuse_advisor") and a.get("fuse_advisor_at") is None)
    src = inspect.getsource(sys.modules[C.__module__])
    gate = "self._fuse_advisor_at is not None\n            and (dt_util" in src
    return all(res) and gate, f"advice and stamp dropped: {res}; source: weekly gate is skipped when stamp is None={gate}"


@probe
def tile_day():
    res = []
    for f in ("sum", "count", "day"):
        _, a = poke("ledger", ["price_tiles", "target_plus_1", "days", 0, f])
        days = a["price_tiles"]["target_plus_1"]["days"]
        res.append(days == [{"day": "2026-01-01", "sum": 40.0, "count": 2}])
    return all(res), f"bad day dropped, other kept: {res}"


@probe
def draw_key():
    def prep(d):
        d["accuracy"]["draw"]["engaged"] = True
    b, a = poke("accuracy", ["accuracy", "draw", "config", 0], "x", prep)
    d = a["accuracy"]["draw"]
    ok = b["accuracy"]["draw"]["engaged"] is True and not d.get("samples") and d.get("engaged") is False
    return ok, f"after bad config: samples={d.get('samples')} engaged={d.get('engaged')}"


@probe
def draw_row():
    D = ["accuracy", "draw"]
    b, a = poke("accuracy", D + ["samples", 1, 0])
    s = a["accuracy"]["draw"]["samples"]
    r1 = s == [b["accuracy"]["draw"]["samples"][0], b["accuracy"]["draw"]["samples"][2]]
    _, a = poke("accuracy", D + ["samples", 1, 2])
    r2 = a["accuracy"]["draw"]["samples"][1] == [1.75, 1.5, None, None] and len(a["accuracy"]["draw"]["samples"]) == 3
    _, a = poke("accuracy", D + ["ceiling", 0, 1])
    r3 = not a["accuracy"]["draw"].get("ceiling") and len(a["accuracy"]["draw"]["samples"]) == 3
    return r1 and r2 and r3, f"sample dropped={r1} command pair nulled={r2} ceiling row dropped={r3}"


@probe
def idle_median():
    from heatpump_optimizer.draw_range import DrawRange
    vals = [0.3, 0.1, 0.9, 0.2, 0.5] * 3
    out = []
    for order in (vals, vals[::-1]):
        d = DrawRange(config=(1.0, 5.0))
        d.idle.extend(order)
        out.append(d.idle_kw())
    return out[0] == out[1] == 0.3, f"idle_kw over permutations={out} (median 0.3)"


@probe
def approach_config():
    from heatpump_optimizer.approach import ApproachProfile
    base = {"config": [1.0, 5.0], "entry": [[1.0, 2.0]], "ramp": [], "entered_s": 1.0, "ended_s": 2.0,
            "seen_s": 3.0, "running": False}
    good = ApproachProfile.from_dict(base)
    bad = ApproachProfile.from_dict({**base, "config": ["x", 5.0]})
    empty = ApproachProfile()
    ok = (good.entered_s == 1.0 and bad.config is None and bad.entry == empty.entry and bad.entered_s is None
          and bad.ended_s is None and bad.seen_s is None)
    return ok, f"bad config: config={bad.config} entered={bad.entered_s} seen={bad.seen_s}"


@probe
def lead_promise():
    res = []
    for i in (0, 1, 2):
        b, a = poke("accuracy", ["accuracy", "lead_pending", 0, i])
        res.append(len(b["accuracy"]["lead_pending"]) == 1 and a["accuracy"]["lead_pending"] == [])
    return all(res), f"promise dropped: {res}"


@probe
def sample_stamp():
    b, a = poke("accuracy", ["accuracy", "samples", 0, "t"])
    return len(b["accuracy"]["samples"]) == 1 and a["accuracy"]["samples"] == [], f"samples={a['accuracy']['samples']}"


@probe
def defrost_bucket():
    out = {}
    for f in ("factors", "duty"):
        b, a = poke("accuracy", ["defrost", f, 2, 1])
        out[f"bad {f}"] = [g for g in ("factors", "counts", "duty", "duty_counts", "duty_events")
                           if a["defrost"][g][2][1] != b["defrost"][g][2][1]]
    return all(len(v) == 5 for v in out.values()), f"grids of the bucket restarted: {out}"


def _window(d):
    d["peaks"].update(window_sum=3.0, window_samples=2, window_wsum=5.0, window_weight=2.0, window_factor=0.5,
                      closed_peaks=[8.0, 6.0, 4.0], closed_month="2025-12")


@probe
def window_restart():
    keys = ("window_sum", "window_samples", "window_wsum", "window_weight", "window_factor")
    out = {}
    for f in keys:
        b, a = poke("accuracy", ["peaks", f], "x", _window)
        out[f] = [k for k in keys if a["peaks"][k] != b["peaks"][k]]
    return all(len(v) == len(keys) for v in out.values()), f"accumulators restarted per bad cell: {out}"


@probe
def estimator_restart():
    def prep(d):
        d["comfort"].update(learned_weight=6.0, evidence=0.8, overrides=3)
    res = []
    for f in ("configured_weight", "learned_weight", "evidence", "overrides"):
        b, a = poke("accuracy", ["comfort", f], "x", prep)
        c = a["comfort"]
        res.append(b["comfort"]["learned_weight"] == 6.0 and c["learned_weight"] == 5.0 and c["evidence"] == 0.0
                   and c["overrides"] == 0 and len(c["history"]) == 1)
    return all(res), f"estimator restarted, history kept: {res}"


@probe
def history_row():
    res = []
    for f in ("t", "delta_c", "relative_price"):
        b, a = poke("accuracy", ["comfort", "history", 0, f])
        res.append(len(b["comfort"]["history"]) == 1 and a["comfort"]["history"] == [])
    return all(res), f"row dropped: {res}"


@probe
def configured_weight_options():
    def prep(d):
        d["comfort"].update(configured_weight=3.0, learned_weight=4.0, evidence=0.5, overrides=2)
    a = rt("accuracy", (lambda d: (prep(d), d)[1])(seed("accuracy")))["comfort"]
    return a["configured_weight"] == 5.0 and a["learned_weight"] == 5.0, f"stored 3.0 -> {a['configured_weight']}, learned {a['learned_weight']}"


@probe
def peaks_zip():
    b, a = poke("accuracy", ["peaks", "peaks", 0])
    p = a["peaks"]
    return (p["peaks"], p["peak_days"]) == ([7.0], ["2026-01-02"]), f"peaks={p['peaks']} days={p['peak_days']}"


@probe
def closed_rank():
    from heatpump_optimizer.tariff import PeakTracker
    out = [PeakTracker.from_dict({"closed_peaks": o}).closed_peaks for o in ([4.0, 8.0, 6.0], [8.0, 6.0, 4.0])]
    return out[0] == out[1] == [8.0, 6.0, 4.0], f"closed_peaks ranked: {out}"


@probe
def bucket_pair():
    from heatpump_optimizer.freq_control import FrequencyMap
    def prep(d):
        d.update(cop_baseline_measured={"4": [3.1, 5], "5": [2.0, 3]}, capacity_envelope={"3": [7.5, 2], "4": [6.0, 1]})
    res = []
    for g, k in (("cop_baseline_measured", "4"), ("capacity_envelope", "3")):
        for i in (0, 1):
            b, a = poke("thermal_learning", [g, k, i], "x", prep)
            res.append(k in b[g] and k not in a[g] and len(a[g]) == len(b[g]) - 1)
    for i in (0, 1):
        entry = {"2": [0.05, 4], "5": [0.1, 2]}
        good = FrequencyMap.from_dict(entry).as_dict()
        entry["2"][i] = "x"
        bad = FrequencyMap.from_dict(entry).as_dict()
        res.append(len(bad) == len(good) - 1)
    return all(res), f"[value,count] dropped whole: {res}"


@probe
def unmeasured_keys():
    d = seed("thermal_learning")
    d["cop_baseline"] = {"9": [9.9, 9]}
    d["cop_health_cusum"] = {"stat": 1.0, "tripped": True, "evidence": ["old"], "last_fed": None}
    del d["cop_baseline_measured"], d["cop_health_cusum_measured"]
    a = rt("thermal_learning", d)
    ok = not a.get("cop_baseline_measured") and a["cop_health_cusum_measured"]["stat"] == 0.0
    return ok, f"old keys only -> measured={a.get('cop_baseline_measured')} {a['cop_health_cusum_measured']}"


@probe
def measured_reading():
    res = []
    for f in ("cop", "at", "dhw_temp"):
        b, a = poke("thermal_learning", ["measured_cop", f])
        m = a["measured_cop"]
        res.append(b["measured_cop"]["cop"] == 3.17 and m["cop"] is None and m["at"] is None and m["dhw_temp"] is None)
    return all(res), f"measurement dropped whole: {res}"


def _flow(d):
    d["flow_bias"] = {"bias_k": 2.5, "samples": 4, "charge_space": [5.0, 6.0, 7.0], "charge_dhw": [5.0, 6.0, 7.0],
                      "coupling": [0.3, 0.4, 0.5]}


@probe
def flow_state():
    res = []
    for f in ("bias_k", "samples"):
        _, a = poke("thermal_learning", ["flow_bias", f], "x", _flow)
        res.append(a["flow_bias"]["bias_k"] == 0.0 and a["flow_bias"]["samples"] == 0)
    return all(res), f"learner restarted: {res}"


def _window_emptied(key):
    b, a = poke("thermal_learning", ["flow_bias", key, 1], "x", _flow)
    return len(b["flow_bias"][key]) == 3 and not a["flow_bias"].get(key) and a["flow_bias"]["bias_k"] == 2.5


@probe
def charge_window():
    from heatpump_optimizer.flow_lift import FlowCurveBias
    res = [_window_emptied("charge_space"), _window_emptied("charge_dhw")]
    got = FlowCurveBias().charge_fields((3.25, 4.75))
    prior = got["charge_offset_space_k"] == 3.25 and got["charge_offset_dhw_k"] == 4.75
    return all(res) and prior, f"window emptied: {res}; empty window reads the prior={prior}"


@probe
def coupling_window():
    ok = _window_emptied("coupling")
    return ok, f"coupling window emptied={ok}"


@probe
def cycle_row():
    res = []
    for p in (["rows", 0, "indoor_temp"], ["rows", 0, "accuracy_sample", "humidity"]):
        b, a = poke("debug", p)
        res.append(len(b["rows"]) == 2 and a["rows"] == b["rows"][1:])
    from heatpump_optimizer import debugger
    return all(res) and hasattr(debugger, "_repair"), f"bad row dropped whole: {res}"


@probe
def snapshot_row():
    res = []
    for k, v in (("t", "x"), ("cycle", "x"), ("data", 5)):
        b, a = poke("debug", ["snapshots", 0, k], v)
        res.append(len(b["snapshots"]) == 1 and a["snapshots"] == [])
    return all(res), f"snapshot dropped whole: {res}"


@probe
def manual_whole():
    from homeassistant.util import dt as dt_util
    def prep(d):
        now = dt_util.now()
        slot = [{"start": (now + timedelta(minutes=30)).isoformat(), "end": (now + timedelta(minutes=90)).isoformat()}]
        d.update(space_slots=slot, dhw_slots=copy.deepcopy(slot), expires_at=(now + timedelta(hours=2)).isoformat())
    d = seed("manual_plan")
    prep(d)
    from heatpump_optimizer.manual_plan import ManualOverride
    ManualOverride.from_dict(d)
    res = []
    for p in (["space_slots", 0, "start"], ["dhw_slots", 0, "end"], ["expires_at"]):
        m = copy.deepcopy(d)
        G()["_set_path"](m, tuple(p), "x")
        TAP.seen.clear()
        coord = G()["_build_coord"]()
        key = G()["_disk_store_key"]("manual_plan")
        G()["_storage"]._DISK[key] = json.dumps(m)
        asyncio.run(G()["LOADERS"]["manual_plan"](coord))
        G()["_storage"]._DISK.clear()
        res.append(coord._manual_override is None or not (coord._manual_override.space_slots or coord._manual_override.dhw_slots))
    coord = G()["_build_coord"]()
    G()["_storage"]._DISK[G()["_disk_store_key"]("manual_plan")] = json.dumps(d)
    asyncio.run(G()["LOADERS"]["manual_plan"](coord))
    G()["_storage"]._DISK.clear()
    control = coord._manual_override is not None and bool(coord._manual_override.space_slots)
    return all(res) and control, f"healthy plan loads={control}; one bad field discards it: {res}"


@probe
def armed_pair():
    res = []
    for k, v in (("value", "x"), ("entity_id", 5)):
        _, a = poke("off_restore", ["armed", "stand_in", k], v)
        res.append(a["armed"].get("stand_in") is None and a["armed"].get("earlier") == 20.5)
    return all(res), f"reads as no baseline (None): {res}"


@probe
def bound_message():
    from heatpump_optimizer import store
    bound = datetime(2026, 1, 1, tzinfo=timezone.utc)
    TAP.seen.clear()
    store._bound_instants("2030-01-01T00:00:00+00:00", bound, "K")
    hit = [s for s in TAP.seen if "ahead of the clock" in s[1]]
    TAP.seen.clear()
    store._bound_instants("2025-01-01T00:00:00+00:00", bound, "K")
    ok = len(hit) == 1 and hit[0][2][:2] == ("K", "2030-01-01T00:00:00+00:00") and hit[0][2][2] == bound and not TAP.seen
    return ok, f"{hit and hit[0][3]}; none for a past stamp={not TAP.seen}"


@probe
def off_domain_message():
    from heatpump_optimizer import store
    class S:
        key = "heatpump_optimizer_e_energy"
    TAP.seen.clear()
    store._log_off_domain(S(), {"since": "2026-01-01"})
    quiet = not TAP.seen
    store._log_off_domain(S(), {"since": 5})
    one = [m[2][1] for m in TAP.seen]
    TAP.seen.clear()
    store._log_off_domain(S(), {"bogus": 1})
    hit = TAP.seen[-1]
    ok = quiet and one == [1] and hit[2][1] == 1
    return ok, f"quiet when clean={quiet}; one bad value -> {one}; ONE undeclared field -> {hit[3]}"


@probe
def version_messages():
    st_ = G()["_storage"]
    TAP.seen.clear()
    from heatpump_optimizer.store import QuarantiningStore
    from harness import FakeHass
    hass = FakeHass()
    out = {}
    for lag, name in ((1, "older"), (-1, "newer")):
        s = QuarantiningStore(hass, 2, "k_probe_" + name)
        st_._DISK[s._key] = json.dumps({"a": 1})
        st_._VERSIONS[s._key] = 2 - lag
        TAP.seen.clear()
        try:
            asyncio.run(s.async_load())
            raised = None
        except Exception as e:
            raised = type(e).__name__
        msgs = [m[3] for m in TAP.seen if m[0] == "WARNING"]
        out[name] = (raised, msgs)
        if name == "newer":
            TAP.seen.clear()
            before = st_._DISK[s._key]
            asyncio.run(s.async_save({"z": 1}))
            out["kept"] = (st_._DISK[s._key] == before, [m[3] for m in TAP.seen])
    st_._DISK.clear()
    st_._VERSIONS.clear()
    ok_old = out["older"][1] == ["k_probe_older: it was saved at version 1 and this release reads 2; no migration reads it, so its loader starts afresh"]
    ok_new = any("saved by a newer release than this one" in m for m in out["newer"][1])
    afresh, seen = loader_starts_afresh()
    return ok_old and ok_new and out["older"][0] is not None and afresh, f"{out['older']} {out['newer']}; {seen}"


def loader_starts_afresh():
    st_ = G()["_storage"]
    escaped = []
    for name, loader in G()["LOADERS"].items():
        key = G()["_disk_store_key"](name)
        for ver in (0, 99):
            st_._DISK.clear()
            st_._VERSIONS.clear()
            st_._DISK[key] = json.dumps(G()["SEED"][key])
            st_._VERSIONS[key] = ver
            coord = G()["_build_coord"]()
            coord.entry.runtime_data = coord
            try:
                asyncio.run(loader(coord))
            except Exception as e:
                escaped.append((name, ver, type(e).__name__))
    st_._DISK.clear()
    st_._VERSIONS.clear()
    return not escaped, f"loaders that raised on a version mismatch: {escaped}"


@probe
def newer_not_saved():
    st_ = G()["_storage"]
    from heatpump_optimizer.store import QuarantiningStore
    from harness import FakeHass
    s = QuarantiningStore(FakeHass(), 1, "k_probe_nn")
    st_._DISK[s._key] = json.dumps({"a": 1})
    st_._VERSIONS[s._key] = 9
    try:
        asyncio.run(s.async_load())
    except Exception:
        pass
    TAP.seen.clear()
    asyncio.run(s.async_save({"z": 1}))
    kept = st_._DISK[s._key] == json.dumps({"a": 1})
    msg = [m[3] for m in TAP.seen]
    st_._DISK.clear()
    st_._VERSIONS.clear()
    return kept and msg == ["k_probe_nn: a newer release's document is kept; not saved"], f"kept={kept} {msg}"


class _Boom:
    async def async_load(self):
        raise RuntimeError("boom")


@probe
def load_failed_message():
    from heatpump_optimizer import store
    TAP.seen.clear()
    r = asyncio.run(store.load_mapping(_Boom(), "thing"))
    msg = [m[3] for m in TAP.seen]
    return r is None and msg == ["Could not load thing: boom"], f"{msg} returned {r}"


@probe
def persist_failed_message():
    from heatpump_optimizer import store
    class O:
        pass
    async def bad():
        raise RuntimeError("boom")
    TAP.seen.clear()
    o = O()
    r = asyncio.run(store.save_held(o, "thing", bad))
    msg = [(m[0], m[3]) for m in TAP.seen]
    return r is False and msg == [("ERROR", "Could not persist thing: boom")], f"{msg}"


@probe
def room_load_message():
    from heatpump_optimizer import room_record
    rec = room_record._Record(None, _Boom())
    TAP.seen.clear()
    asyncio.run(room_record._load(rec))
    msg = [m[3] for m in TAP.seen]
    return msg == ["Could not load the room history: boom"] and rec.loaded, f"{msg}"


@probe
def room_times():
    _, a = poke("room_history", ["times"])
    return a["times"] == "" and not a["rooms"], f"times={a['times']!r} rooms={a['rooms']}"


@probe
def room_rooms():
    res = []
    for f in ("t", "target", "call"):
        b, a = poke("room_history", ["rooms", "climate.a", f])
        res.append("climate.a" not in a["rooms"] and a["rooms"]["sensor.b"] == b["rooms"]["sensor.b"])
    return all(res), f"only that room's ring dropped: {res}"


@probe
def room_house():
    res = []
    for f in ("outdoor", "return", "power", "space"):
        b, a = poke("room_history", ["house", f])
        res.append(set(a["house"].values()) == {",,"} and a["rooms"] == b["rooms"] and a["times"] == b["times"])
    return all(res), f"house columns nulled: {res}"


@probe
def room_source_stamp():
    from heatpump_optimizer import room_source
    cfg = G()["_ROOM_SOURCE_CFG"]
    now = datetime(2026, 1, 2, tzinfo=timezone.utc)
    rec = {"a": {"stored_kwh": 15.0, "core_lead_kwh": 2.0, "at": (now - timedelta(hours=1)).isoformat()}}
    good, bad = {}, {}
    room_source.restore(good, cfg, rec, now)
    rec["a"]["at"] = "x"
    room_source.restore(bad, cfg, rec, now)
    return 0 < good["a"].stored_kwh < 15.0 and not bad, f"good={good['a'].stored_kwh:.2f} bad={bad}"


@probe
def seen_days_set():
    from heatpump_optimizer import price_model as pm
    days = [(datetime(2026, 1, 1) + timedelta(days=i)).date().isoformat() for i in range(95)]
    a, b = pm._newest_days(days), pm._newest_days(days[::-1])
    _, r = poke("price_model", ["days_seen", 0])
    return a == b == set(days[-90:]) and r["days_seen"] == ["2026-01-14"], f"order-independent={a == b}; bad day dropped alone -> {r['days_seen']}"


@probe
def draws_multiset():
    from heatpump_optimizer.dhw_draws import DrawStats
    out = []
    for o in ([3.0, 1.0, 2.0, 5.0], [5.0, 2.0, 1.0, 3.0]):
        d = DrawStats()
        d.reservoirs["evening"] = list(o)
        out.append(d.quantile("evening", 0.5))
    return out[0] == out[1], f"quantile over permutations={out}"


@probe
def legionella_attempt():
    b, a = poke("dhw_legionella", ["last_attempt"])
    ok = "last_attempt" not in a and "last_attempt_peak" not in a and a["last_cycle"] == b["last_cycle"]
    return ok, f"after={a}"


@probe
def gains_hour():
    def prep(d):
        d["internal_gains_profile"] = [0.2] * 24
    b, a = poke("thermal_learning", ["internal_gains_profile", 5], "x", prep)
    return len(b["internal_gains_profile"]) == 24 and a["internal_gains_profile"] is None, f"after={a['internal_gains_profile']} (None: configured flat gains)"


@probe
def fault_fields():
    res = []
    for p, v in ((["since_s"], "x"), (["episodes", 0, 0], "x"), (["episodes", 0, 2], 5), (["episodes", 0, 3], "x"),
                 (["open", 0], "x"), (["codes", "E5", 0], "x"), (["source"], "zz"), (["dropped"], "x")):
        b, a = poke("fault_log", p, v)
        res.append(len(b["episodes"]) == 2 and a["episodes"] == [] and a["codes"] == {} and a["open"] is None)
    return all(res), f"record started afresh: {res}"


def _anchor(**over):
    def prep(d):
        d.update(house_heat_loss_scale=1.2, house_heat_loss_samples=500, lower_floor_loss_ratio=1.0)
        d.update(over)
    d = seed("thermal_learning")
    prep(d)
    return rt("thermal_learning", d)


@probe
def house_anchor():
    same = _anchor(house_heat_loss_anchor=0.15)
    moved = _anchor(house_heat_loss_anchor=0.30)
    ok = same["house_heat_loss_scale"] == 1.2 and moved["house_heat_loss_scale"] != 1.2 and moved["house_heat_loss_anchor"] == 0.15
    return ok, f"stored 0.15 -> scale {same['house_heat_loss_scale']}; stored 0.30 -> scale {moved['house_heat_loss_scale']}, saved anchor {moved['house_heat_loss_anchor']}"


@probe
def lower_anchor():
    from heatpump_optimizer import fabric_learning as fl
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
    one = _anchor(lower_floor_loss_anchor=None)["lower_floor_loss_anchor"]
    live = {"house_heat_loss_anchor": 0.15, "lower_floor_loss_anchor": 0.05, "house_heat_loss_basis": "commanded"}
    learned = fl.HeatLossLearned(1.0, 500, 1.2, 500)
    same = fl.reanchor_learned(learned, (0.15, 0.05), "commanded", live)
    moved = fl.reanchor_learned(learned, (0.15, 0.10), "commanded", live)
    src = inspect.getsource(C._reanchor_house_heat_loss_scale)
    reads = 'stored.get("lower_floor_loss_anchor")' in src
    ok = one is None and same is None and moved is not None and moved.ratio != 1.2 and reads
    return ok, f"one zone saves {one}; moved lower anchor -> ratio {moved and moved.ratio}; source: load reads it={reads}"


@probe
def basis_void():
    from heatpump_optimizer import fabric_learning as fl
    live = {"house_heat_loss_anchor": 0.15, "lower_floor_loss_anchor": None, "house_heat_loss_basis": "metered"}
    voided = fl.reanchor_learned(fl.HeatLossLearned(1.2, 500, 1.0, 500), (0.15, 0.0), "commanded", live)
    from heatpump_optimizer import const
    from heatpump_optimizer.thermal_model import heat_loss_basis
    meter = {const.CONF_HEAT_ENERGY_ENTITY: "sensor.heat"}
    got = (heat_loss_basis(meter, True), heat_loss_basis({const.CONF_POWER_ENTITY: "sensor.p"}), heat_loss_basis({}))
    saved = _anchor(house_heat_loss_basis="metered")["house_heat_loss_basis"]
    ok = (voided is not None and voided.scale_samples == 0 and got == ("measured_heat", "metered", "commanded")
          and saved == "commanded")
    return ok, f"earlier basis -> samples {voided and voided.scale_samples}; earned/power/none -> {got}; saved re-derived={saved}"


@probe
def zone_entities():
    kept = _anchor(heat_loss_zone_entities={"indoor_temp_entity": "sensor.indoor"})
    changed = _anchor(heat_loss_zone_entities={"indoor_temp_entity": "sensor.old"})
    ok = (kept["house_heat_loss_samples"] == 500 and changed["house_heat_loss_samples"] == 0
          and changed["heat_loss_zone_entities"]["indoor_temp_entity"] == "sensor.indoor")
    return ok, f"samples kept={kept['house_heat_loss_samples']} changed sensor={changed['house_heat_loss_samples']}"


if __name__ == "__main__":
    sys.exit(main())
