"""The three revise points of the second review, held on real solves of the ground tree.

  python3 test_v3.py <ground tree> [mutant]     mutants: start, default, count. Each must make the run fail.
1 one sensor silent at a time from before the solve on, the others live: no Fine that rests on it.
2 every proof of every Fine is absent on a fresh coordinator; an empty history proves no set-up.
3 two zones on a combi store with a tank too cold: the known weakness of the version is named, and only there."""
import copy, json, multiprocessing, os, re, sys, types
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import page
from page import CANNOT, FINE, LOOK, SHOWN, SYMPTOMS, Ev, run
MUTANT = sys.argv[2] if len(sys.argv) > 2 else ""
AT = "2026-01-15T00:00:00+00:00"
if MUTANT == "start": page.start_read = lambda ev, kind: []
if MUTANT == "count": page.SETTINGS_ONLY = set()
if MUTANT == "default":
    _part = page.part
    page.part = lambda result, code, proof=(), where=None, **v: _part(result, code, ["D.away_active"] if code == "no_away" else proof, where, **v)
RECORDS = {"since": AT, "links": {n: {"last": AT, "fails": 0} for n in ("price", "weather", "sun")}, "commands": [], "refused": [],
           "notices": {"open": []}, "setup_check": {"at": AT, "findings": [], "judged": 12, "unjudged": 10}}
START = {**RECORDS, "links": {n: {"last": None, "fails": 0} for n in ("price", "weather", "sun")},
         "setup_check": {"at": None, "findings": [], "judged": 0, "unjudged": 0}}
# the rows whose Fine would rest on the sensor, by the setting it stands under
RESTS = {"indoor_temp_entity": ["plan_cold", "rooms"], "lower_floor_temp_entity": ["plan_cold"], "dhw_temp_entity": ["plan_dhw", "hot_water", "other_heat"],
         "outdoor_temp_entity": [], "heat_pump_mode_entity": ["pump"]}
# what version 2 called a proof although a fresh coordinator has it: the rule must find each
OLD = ["D.plan_stale", "D.away_active", "D.current_action", "D.system_identification.phase", "D.insight.model_restart.drift_alarm",
       "D.cop_health.watched_buckets", "V.pump_duty.ledger.steps"]
FAILS = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + (f": {detail}" if detail != "" else ""))
    if not ok: FAILS.append(name)


def job(spec):
    name, silent, fresh = spec
    import houses, gather
    coord = houses.build(name, silent=silent, live=not fresh, solved=not fresh)
    with houses.frozen(): tree = gather.gather(coord, START if fresh else RECORDS, card=None if fresh else "13.0.0").tree
    return spec, json.loads(json.dumps(tree, default=str))


def put(tree, **edits):
    tree = copy.deepcopy(tree)
    for path, value in edits.items():
        *way, last = path.split("__"); at = tree
        for p in way:
            at[p] = dict(at.get(p) or {}); at = at[p]
        at[last] = value
    return tree


def pages(tree): return {s: run(Ev(tree, s)) for s in SYMPTOMS}
def fines(tree): return {(rid, p["code"]): p["proof"] for pg in pages(tree).values() for rid, (_r, parts) in pg.items() for p in parts if p["result"] == FINE}


def main():
    import houses
    from heatpump_optimizer import setup_check
    jobs = [(n, (), False) for n in houses.HOUSES] + [(n, (), True) for n in houses.HOUSES]
    jobs += [(n, (e,), False) for n, h in houses.HOUSES.items() for e in h["states"] if e.startswith("sensor.") or e == "select.pump_mode"]
    kept = os.environ.get("V3_TREES")  # a file: the mutants then run on the same solves
    if kept and os.path.exists(kept): trees = {(n, tuple(s), f): t for (n, s, f), t in json.load(open(kept, encoding="utf-8"))}
    else:
        with multiprocessing.get_context("fork").Pool(min(4, os.cpu_count() or 1)) as pool: trees = dict(pool.imap_unordered(job, jobs))
        if kept: json.dump(list(trees.items()), open(kept, "w", encoding="utf-8"))
    live = {n: t for (n, s, f), t in trees.items() if not s and not f}
    fresh = {n: t for (n, s, f), t in trees.items() if f}
    one = {(n, s[0]): t for (n, s, f), t in trees.items() if s}

    print(f"--- 1: {len(one)} solves with one sensor silent, over {len(live)} houses")
    wrong, calculated, figures = [], set(), set()
    for (name, entity), tree in one.items():
        roles = [k for k, r in tree["H"].items() if r["entity"] == entity]
        got = fines(tree)
        average = (tree["D"].get("rooms") or {}).get("average") is not None
        for role in roles:
            wrong += [(name, role, rid, code) for rid, code in got if rid in RESTS.get(role, []) and not (rid == "plan_cold" and average)]
            wrong += [(name, role, rid, code) for (rid, code), proof in got.items() if any(f"H.{role}." in p for p in proof)]
        for rid, role, figure in (("plan_cold", "indoor_temp_entity", "power_cap_breach_c"), ("plan_dhw", "dhw_temp_entity", "dhw_floor_breach_c")):
            if role in roles:
                result, parts = run(Ev(tree, "D"))[rid]
                if parts[0]["code"].endswith("calculated"): calculated.add(rid)
                gap = tree["D"]["predictive_info"].get(figure)
                if gap is not None: figures.add((rid, name, gap, result, run(Ev(put(tree, **{f"D__predictive_info__{figure}": 0.0}), "D"))[rid][0]))
    check("no Fine rests on the silent sensor", not wrong, wrong)
    check("both plan rows say the start was calculated", calculated == {"plan_cold", "plan_dhw"}, sorted(calculated))
    check("the plan writes its figure there all the same, for both; whatever it says, Cannot tell", {f[0] for f in figures} == {"plan_cold", "plan_dhw"}
          and all(f[3] == f[4] == CANNOT for f in figures), sorted(figures))
    full, dead = live["mode_heat_only_full"], one["mode_heat_only_full", "sensor.tank"]
    check("a full tank with a dead sensor is planned from a cold one: the figure is no alarm", full["D"]["predictive_info"]["dhw_floor_breach_c"] == 0.0 < dead["D"]["predictive_info"]["dhw_floor_breach_c"],
          [t["D"]["predictive_info"]["dhw_floor_breach_c"] for t in (full, dead)])
    ok = {rid: [n for n, t in live.items() if (rid, "kept") in fines(t)] for rid in ("plan_cold", "plan_dhw")}
    check("null: with the sensor live the same houses are Fine", all(ok.values()), ok)
    two = put(live["two_zones"], D__predictive_info__power_cap_breach_c=0.0)
    check("two zones: Fine with both readings, Cannot tell without the lower one", ("plan_cold", "kept") in fines(two)
          and ("plan_cold", "kept") not in fines(put(two, D__reading_ok__lower_floor_temperature=False)))
    base = put(live["mode_dhw_only"], D__reading_ok__upper_floor_temperature=False)
    check("the room average stands in for the house sensor", ("plan_cold", "kept") in fines(put(base, D__rooms={"average": 20.5})) and ("plan_cold", "kept") not in fines(base))
    check("a house with zone groups is never Fine", ("plan_cold", "kept") not in fines(put(live["mode_dhw_only"], C__zone_groups=True)))

    print("--- 2: a verdict's default value is no proof")
    planted = [put(live["duty_control"], V__pump_duty__ledger__steps=[{"verdict": "delivered"}], D__solar_source="open_meteo"),
               put(live["separate_tank"], H__heat_pump_online_entity={"ok": True}, H__heat_pump_fault_entity={"ok": True}, D__heat_pump_signals__online=True, D__heat_pump_signals__fault=False,
                   C__detect=True, D__external_heat={"source": "auto", "active": False, "dhw_rise_c_per_h": 0.1}, D__dhw_legionella_enabled=True,
                   D__dhw_legionella_due_in_hours=20.0, D__dhw_legionella_last_confirmed=AT, D__measured_cop=3.1, D__measured_cop_at=AT, D__cop_refusal=None,
                   D__cop_observability="measured", D__cop_health={"alarm": False, "watched_buckets": 2})]
    proofs = {}
    for tree in [*live.values(), *planted]:
        for key, proof in fines(tree).items(): proofs.setdefault(key, set()).update(proof)
    source = open(os.path.join(HERE, "page.py"), encoding="utf-8").read()
    written = {c for c in re.findall(r'(?:part|one|linked)\((?:FINE|ev, "\w+"), f?"([\w{}]+)"', source) if "{" not in c} | {"online_ok", "fault_ok", "no_away", "no_own_plan", "none_asked", "no_test"}
    check("every Fine the code can write was tried", written <= {c for _r, c in proofs}, sorted(written - {c for _r, c in proofs}) or f"{len(proofs)} kinds in {len({r for r, _c in proofs})} rows")
    present = sorted({(rid, code, p) for (rid, code), ps in proofs.items() for p in ps for t in fresh.values() if Ev(t).proved(p)})
    check(f"no proof is there on a fresh coordinator, {sum(map(len, proofs.values()))} proofs x {len(fresh)} houses", not present, present)
    check("a fresh coordinator has no Fine", not any(fines(t) for t in fresh.values()), sorted({k for t in fresh.values() for k in fines(t)}))
    found = [p for p in OLD if any(Ev(t).proved(p) for t in fresh.values())]
    check("null: the rule finds each of version 2's false proofs", found == OLD, [p for p in OLD if p not in found] or f"{len(OLD)} of {len(OLD)}")
    roles = ("loop_return", "pump_return", "house_return", "house_supply", "pump_supply", "buffer", "hot_water", "indoor", "outdoor")
    empty = setup_check.review(setup_check.Evidence(c={}, entity={r: "sensor." + r for r in roles}, dhw=True))
    check("the rules that say 'fits' with no history are the ones left out", {v.rule for v in empty if v.state == "fits"} == {"same_sensor"}, sorted({v.rule for v in empty if v.state == "fits"}))
    some = [types.SimpleNamespace(rule="tank_level", state="fits")]
    result = lambda verdicts: run(Ev(put(live["pv_house"], R__setup_check=page.setup_record(verdicts, AT)), "A"))["setup"][1][-1]["code"]
    check("set-up: empty history Cannot tell, one comparison Fine, a question Look here", [result(empty), result([*empty, *some]),
          result([types.SimpleNamespace(rule="order", state="question")])] == ["too_little", "no_finding", "finding"], page.setup_record(empty, AT))
    learned = run(Ev(put(live["pv_house"], D__house_heat_loss_learned=True, D__house_heat_loss_samples=50), "A"))["learned"]
    check("50 samples and an untouched alarm are Shown, not Fine", learned[0] == SHOWN, learned[1][-1]["code"])

    print("--- 3: the known weakness")
    named = lambda t: "known_weakness" in [p["code"] for p in run(Ev(t, "D"))["hot_water"][1]]
    combis = [n for n in live if n.startswith("combi_two_zones_")]
    cold = lambda n: put(live[n], D__dhw_temperature=38.0, D__predictive_info__dhw_required_temperature_now=48.0)
    check("named in the three two-zone combi houses with a cold tank", len(combis) == 3 and all(named(cold(n)) for n in combis), combis)
    check("null: not named with a tank that is warm enough", not any(named(t) for t in live.values()))
    others = [n for n in live if live[n]["D"].get("dhw_enabled") and n not in combis]
    check("null: not named in any other house with a cold tank", not any(named(cold(n)) for n in others), f"{len(others)} houses")
    alarms = {n: sorted({f"{rid}.{p['code']}" for pg in pages(live[n]).values() for rid, (_r, ps) in pg.items() for p in ps if p["result"] == LOOK}) for n in combis}
    check("the three houses as solved raise no false alarm", all(a == ["run_pump.plans_only"] for a in alarms.values()), alarms)

    print("--- the notes")
    t = live["combi_layered"]; low = run(Ev(t, "D"))["plan_dhw"][1][0]["values"]
    check("combi tank: lowest point and floor on one scale", low.get("lo") == t["C"]["low_tank_floor"] > t["D"]["dhw_idle_min_temperature"], low)
    dead = put(planted[1], D__cop_health={"alarm": True, "watched_buckets": 2}, D__cop_refusal="no_measured_power")
    check("an old efficiency alarm with a dead meter is Cannot tell, with a live one Look here", [run(Ev(x, "E"))["efficiency"][0] for x in (dead, put(dead, D__cop_refusal=None))] == [CANNOT, LOOK])
    lost = put(live["pv_house"], H__outdoor_temp_entity={"ok": False, "quiet": False, "problem": None, "entity": "sensor.outdoor"})
    check("a sensor on no list is Cannot tell", run(Ev(lost, "A"))["sensors"][0] == CANNOT)
    zones = [p["values"].get("zone") for p in run(Ev(live["two_zones"], "A"))["rooms"][1]]
    check("two zones are named upper and lower", zones[:2] == ["upper", "lower"], zones)
    long = [(rid, k, v) for t in live.values() for rid, (_r, ps) in run(Ev(t, "D")).items() for p in ps for k, v in p["values"].items() if isinstance(v, float) and v != round(v, 2)]
    check("no number has more than two decimals", not long, long[:3])
    cooler = {n for n, t in live.items() if "combi_cooler" in [p["code"] for p in run(Ev(t, "A"))["plan_cold"][1]]}
    check("the sentence on cooler rooms stands in combi houses only", cooler == {n for n in live if n.startswith("combi_")}, len(cooler))
    print("ALL OK" if not FAILS else f"FAILED: {len(FAILS)}")
    return bool(FAILS)


if __name__ == "__main__": sys.exit(main())
