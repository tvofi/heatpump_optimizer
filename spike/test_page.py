"""Hold page.py to the six goldens, 23 solved houses, planted faults and the review's six complaints.

  python3 test_page.py <ground tree> [mutant]     mutants: guard, flag, away. Each must make the run fail.
HELP_TREES=<file> keeps the built houses there, so that the mutants run on the same ones without solving them again."""
import collections, copy, json, multiprocessing, os, re, statistics, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import page
from page import CANNOT, FINE, LOOK, ROWS, SHOWN, SYMPTOMS, Ev, run, report
MUTANT = sys.argv[2] if len(sys.argv) > 2 else ""
if MUTANT == "guard": Ev.proved = lambda self, path: True
if MUTANT == "flag": _call = Ev.__call__; Ev.__call__ = lambda self, path: True if "D.reading_ok." in path or "C.plan_start." in path or path == "C.tank_read" else _call(self, path)
if MUTANT == "away": page.REPORT["your_choice"] |= {"away": {}, "no_away": {}}; page.NEVER_CODES.clear()
SINCE = "2026-01-15T00:00:00+00:00"
RECORDS = {"since": SINCE, "links": {n: {"last": SINCE, "fails": 0} for n in ("price", "weather", "sun")}, "commands": [], "notices": {"at": SINCE, "open": []}, "refused": [],
           "setup_check": {"at": SINCE, "findings": [], "judged": 12, "unjudged": 10}}
NONE = {"since": None, "links": None, "commands": None, "notices": None, "refused": None, "setup_check": None}
FAILS = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + (f": {detail}" if detail != "" else ""))
    if not ok: FAILS.append(name)


def house(job):
    """One solved house as a plain tree, so that it can leave the worker process."""
    name, live = job
    import houses, gather
    coord = houses.build(name, live=live)
    with houses.frozen(): tree = gather.gather(coord, RECORDS if live else NONE, card="13.0.0" if live else None).tree
    return job, json.loads(json.dumps(tree, default=str))


def put(tree, **edits):
    tree = copy.deepcopy(tree)
    for path, value in edits.items():
        *way, last = path.split("__"); at = tree
        for p in way: at = at.setdefault(p, {}) if at.get(p) is not None else at.__setitem__(p, {}) or at[p]
        at[last] = value
    return tree


OK = {"ok": True, "problem": None, "quiet": False}
def healthy(trees):
    """Every sensor there and answering, everything learned: the most Fine a page can be."""
    return put(trees["duty_control"], H__heat_pump_online_entity=OK, H__heat_pump_fault_entity=OK, D__heat_pump_signals__online=True, D__heat_pump_signals__fault=False,
        D__heat_pump_signals__mode_source="live", C__mode_sensor=True, C__mode_live=True, V__pump_duty__ledger__steps=[{"verdict": "delivered"}] * 4, D__house_heat_loss_learned=True,
        D__dhw_legionella_last_confirmed=SINCE, D__dhw_legionella_due_in_hours=90.0, D__cop_observability="full", D__measured_cop=3.1, D__measured_cop_at=SINCE, D__cop_refusal=None,
        D__cop_health__watched_buckets=3, D__predictive_info__power_cap_breach_c=0.0, D__predictive_info__dhw_floor_breach_c=0.0, C__detect=True, C__unanswered=[],
        D__external_heat={"active": False, "source": "none", "dhw_rise_c_per_h": 0.1, "buffer_rise_c_per_h": None}, D__solar_source="open_meteo")


def codes(result): return {(r, p["code"]): p for r, (_x, parts) in result.items() for p in parts}


def main():
    ground = sys.argv[1]
    os.environ["HELP_TREE"] = ground
    import houses
    kept = os.environ.get("HELP_TREES")
    if kept and os.path.exists(kept): built = {tuple(k): v for k, v in json.load(open(kept))}
    else:
        jobs = [(n, on) for on in (True, False) for n in houses.HOUSES]
        with multiprocessing.Pool(min(4, os.cpu_count() or 1)) as pool: built = dict(pool.map(house, jobs, chunksize=1))
        if kept: json.dump(list(built.items()), open(kept, "w"))
    live = {n: t for (n, on), t in built.items() if on}; dead = {n: t for (n, on), t in built.items() if not on}
    check("28 rows, 11 symptoms, each id once", len(ROWS) == 28 == len({r[0] for r in ROWS}) and len(SYMPTOMS) == 11)
    codes_in = lambda r, bad="check_failed": [k for k, p in codes(r).items() if p["code"] == bad]
    import table
    from texts import TEXTS
    seen_codes = {(i, p["code"]) for tr in [*live.values(), *dead.values(), healthy(live)] for s in SYMPTOMS for i, (_x, ps) in run(Ev(tr, s)).items() for p in ps}
    gaps = {k for k in seen_codes if k[1] not in ("unproved", "check_failed") and k[1] not in TEXTS[k[0]]} | {(i, c) for i, d in page.REPORT.items() for c in d if c not in TEXTS[i]}
    check("every part has a text", not gaps, f"{sum(map(len, TEXTS.values()))} texts, missing: {sorted(gaps)}")
    blank = {(rid, c) for rid, _s, _n, _b, found in table.rows() for c, ks in found.items() if not ks}
    check("the table names a result for every text", not blank, sorted(blank))
    # 1. the goldens: unsolved payloads without a sensor, so no Fine at all
    fine, broken = set(), set()
    for name, data in houses.goldens().items():
        for s in SYMPTOMS:
            r = run(Ev({"D": data, "H": {}, "V": {}, "C": {}, "R": NONE}, s))
            fine |= {(name, i) for i, (x, _p) in r.items() if x == FINE}; broken |= {(name, *k) for k in codes_in(r)}
    check("goldens: every row answers", not broken, sorted(broken)); check("goldens: no row is Fine", not fine, sorted(fine))
    # 2. solved houses
    broken, look, tally = set(), collections.defaultdict(set), collections.Counter()
    for name, tree in live.items():
        for s in SYMPTOMS:
            r = run(Ev(tree, s)); broken |= {(name, *k) for k in codes_in(r)}
            look[name] |= {f"{i}.{p['code']}" for i, (_x, parts) in r.items() for p in parts if p["result"] == LOOK}
            if s == "A": tally.update((x, i) for i, (x, _p) in r.items())
    check("solved houses: every row answers", not broken, sorted(broken))
    for name in live: print(f"     {name:<20} Look here: {', '.join(sorted(look[name])) or 'none'}")
    allowed = {"run_pump.plans_only": set(live) - {"onoff_switch", "duty_control"}, "pump.space_blocked": {"mode_dhw_only"}, "plan_dhw.breach": {"mode_heat_only"}, "pump.dhw_blocked": {"mode_heat_only", "mode_heat_only_full"}}
    extra = {(n, c) for n, cs in look.items() for c in cs if n not in allowed.get(c, ())}
    check("solved houses: no false alarm", not extra, sorted(extra))
    # 3. every Fine, its proof taken away one key at a time
    seen, kept, n, proofs = set(), set(), 0, collections.defaultdict(set)
    for name, tree in {**live, "healthy": healthy(live)}.items():
        for s in SYMPTOMS:
            ev = Ev(tree, s)
            for i, (_x, parts) in run(ev).items():
                for p in parts:
                    if p["result"] != FINE: continue
                    seen.add((i, p["code"])); proofs[i] |= {re.sub(r"(answers|H)[.][a-z_]+", r"\1.*", q) for q in p["proof"]} if i in ("run_pump", "sensors") else set(p["proof"])
                    for path in p["proof"]:
                        n += 1
                        after = [q for q in run(ev.without(path))[i][1] if q["result"] == FINE and q["code"] == p["code"] and path in q["proof"]]
                        if after: kept.add((i, p["code"], path))
                    bare = ev
                    for path in p["proof"]: bare = bare.without(path)
                    if any(q["result"] == FINE and set(q["proof"]) & set(p["proof"]) for q in run(bare)[i][1]): kept.add((i, p["code"], "all"))
    check("a Fine without its proof is no Fine", not kept, f"{n} removals, {len(seen)} kinds of Fine, still Fine: {sorted(kept)[:6]}")
    source = open(os.path.join(HERE, "page.py")).read()
    written = set(re.findall(r'(?:part|one)\(FINE, f?"([a-z_{}]+)"', source)) | set(re.findall(r'(?:linked|calm)\((?:ev, "[a-z]+", )?"([a-z_]+)"', source))
    missing = {c for c in written if c.replace("{name}", "online") not in {k for _i, k in seen}}
    check("every Fine the code can write was tried", not missing, f"{len(written)} written, never seen: {sorted(missing)}")
    # 4. the twin: no sensor answers and no record is kept
    fine = {f"{i}.{p['code']}" for t in dead.values() for s in SYMPTOMS for i, (_x, ps) in run(Ev(t, s)).items() for p in ps if p["result"] == FINE}
    own = {"plan.made", "run_pump.commands", "your_choice.no_away", "your_choice.no_own_plan", "your_choice.none_asked", "your_choice.no_test"}
    check("silent houses: only the program's own state is Fine", fine <= own, sorted(fine - own) or sorted(fine))
    held = {(n, i, s) for n, t in dead.items() for s in "ABCD" for i in ("rooms", "hot_water") if (x := run(Ev(t, s))[i][0]) not in (CANNOT, page.NOT)}
    held |= {(n, i) for n, d in houses.goldens().items() for i in ("rooms", "hot_water") if run(Ev({"D": d, "H": {}, "V": {}, "C": {}, "R": NONE}))[i][0] not in (CANNOT, page.NOT)}
    check("silent houses and goldens: a kept, planned or start temperature is never shown as read", not held, sorted(held)[:4])
    # 5. the review's six complaints: (symptom, tree, the part that names the cause or None, rows that must not be Fine)
    duty, plain = live["duty_control"], live["separate_tank"]
    cold_tank = put(duty, D__dhw_temperature=36.0, D__predictive_info__dhw_required_temperature_now=45.0, C__dhw_start=38.0, V__pump_duty__ledger__steps=[{"verdict": "no-rise"}])
    cases = {
        "#4438 too cold after an absence (program)": ("A", put(plain, D__upper_floor_temperature=14.0), None, ["plan_cold", "rooms"]),
        "#4242 no hot water, the pump did not deliver": ("D", cold_tank, ("obeyed", "missed", {"last": "no-rise", "start": 38.0}), ["obeyed", "hot_water"]),
        "#3849 runs at a high price, stops cost nothing": ("G", put(duty, C__switch_price_learned=False), ("starts", "switch_free", {}), ["starts"]),
        "#3849 case 4 does not start": ("F", put(duty, C__dhw_start=48.0, V__pump_duty__ledger__steps=[{"verdict": "delivered"}, {"verdict": "not-startable"}, {"verdict": "delivered"}]),
                                        ("obeyed", "missed", {"last": "not-startable", "start": 48.0}), ["obeyed"]),
        "#4239 higher bill, plan only": ("E", plain, ("run_pump", "plans_only", {}), ["run_pump"]),
        "#4456 nothing after a restart (program)": ("K", duty, None, ["your_choice", "refused"])}
    for name, (s, tree, cause, never) in cases.items():
        r = run(Ev(tree, s)); part = codes(r).get(cause[:2]) if cause else None
        on_page = not cause or s in next(x[1] for x in ROWS if x[0] == cause[0])
        ok = on_page and all(r[i][0] != FINE for i in never) and (not cause or part and all(part["values"].get(k) == v for k, v in cause[2].items()))
        check(name, bool(ok), f"{'.'.join(cause[:2])} is {part['result']}" if part else "no Fine: " + ", ".join(f"{i} {r[i][0]}" for i in never))
    # 5b. the review's false alarms and its frost point
    at = lambda tree, s, i: run(Ev(tree, s))[i]
    summer = put(live["mode_dhw_only"], D__upper_floor_temperature=26.0, D__dhw_temperature=30.0)
    check("a warm summer day is no alarm", at(summer, "B", "rooms")[0] == SHOWN)
    check("a tank cooling between two windows is no alarm", at(summer, "D", "hot_water")[0] == SHOWN)
    check("a pump on hot water only is right for D, and the cause for A", at(summer, "D", "pump")[0] == FINE and at(summer, "A", "pump")[0] == LOOK)
    check("pump control off with a power switch: the program does run the pump", at(live["onoff_switch"], "F", "run_pump")[0] == FINE)
    frost = put(live["onoff_switch"], V__frost_hold__reading_c=None, V__frost_hold__holding=True)
    check("frost hold: the cause for G, not for F", at(frost, "G", "holds")[0] == LOOK and at(frost, "F", "holds")[0] == SHOWN)
    from heatpump_optimizer import frost_hold, payload
    from types import SimpleNamespace as NS
    gates = []
    for on in (True, False):
        held, inp = NS(frost=None, frost_holding=False), NS(config={"heat_pump_switch_entity": "switch.p", "frost_hold": True}, outdoor_c=None, mode="auto", measured_power_kw=None)
        old = frost_hold.supply_on, frost_hold.supply_switch
        frost_hold.supply_on, frost_hold.supply_switch = (lambda _i, on=on: on), (lambda _i: None)
        gates.append(frost_hold.gate(held, lambda: inp, False)); frost_hold.supply_on, frost_hold.supply_switch = old
    check("frost_hold.gate without a reading, asked for OFF: a running pump is left on, a stopped one is switched on", gates == [None, True], gates)
    fee = at(live["peak_fee"], "F", "holds")[1]
    check("a peak fee before the first peak claims no free power", "no_peak_yet" in {p["code"] for p in fee})
    known = {k for v in vars(payload).values() if isinstance(v, type) for k in getattr(v, "__annotations__", {})}
    used = {p for m in re.findall(r'"[!+]?D\.([a-z0-9_]{2,}[a-z0-9_.]*)"', source) for p in m.split(".")}
    walk = lambda d: {k for k, v in d.items()} | {k for v in d.values() if isinstance(v, dict) for k in walk(v)}
    known |= set().union(*(walk(t["D"]) for t in live.values()))  # two sit in a part payload.py does not type
    check("every payload key read is in payload.py or a solved payload", not used - known, f"{len(used)} keys, unknown: {sorted(used - known)}")
    titles = json.load(open(os.path.join(ground, "custom_components/heatpump_optimizer/strings.json")))["issues"]
    check("every notice a row stands for exists", all(any(t.startswith(k) for t in titles) for k in page.SHOWN_BY_A_ROW))
    kept_floor = {n: (t["C"]["low_room"], t["C"]["low_room_floor"]) for n, t in live.items() if t["D"]["predictive_info"].get("power_cap_breach_c") == 0.0}
    check("where the program says the floor is kept, the lowest point shown agrees", kept_floor and all(c >= lo for c, lo in kept_floor.values()), kept_floor)
    night = live["separate_tank"]; lo = night["C"]["room_floor"]
    check("a cool night above the night's own floor is no alarm, under it is one", lo < night["D"]["min_temperature"] and at(put(night, D__upper_floor_temperature=lo + 0.1), "A", "rooms")[0] == SHOWN
          and at(put(night, D__upper_floor_temperature=lo - 0.1), "A", "rooms")[0] == LOOK, f"{lo} at night, {night['D']['min_temperature']} in the settings")
    # 6. the report
    pkg = os.path.join(ground, "custom_components/heatpump_optimizer")
    text = "".join(open(f).read() for f in [os.path.join(HERE, "page.py"), os.path.join(HERE, "gather.py")] + [os.path.join(pkg, m) for m in ("payload.py", "const.py", "learning_freeze.py", "accuracy.py", "quiet_windows.py")])
    words = set(re.findall(r'"([a-z0-9_-]+)"', text)) | {"13.0.0"}
    secrets = ["person.anna", "sensor.annas_room", "SN-778123", "192.168.1.7", "Storgatan", "anna@example.org", "06:15-07:05"]
    bad = put(healthy(live), D__away_active=True, C__away_kind=secrets[0], C__fault_text=" ".join(secrets), D__heat_pump_signals__fault=True, D__learners_frozen=True, D__learner_freeze_reason="away",
        D__rooms={"average": 20.0, "per_room": {secrets[1]: {"temperature": 19.0, "target": 21.0}}}, D__current_action__space_reason=secrets[4], D__input_problems=[{"input": secrets[1], "entity_id": secrets[1], "problem": secrets[3], "age_minutes": 9}],
        R__links__price={"fails": 2, "error": secrets[5]}, R__refused=[{"action": secrets[2], "reason": secrets[4], "note": secrets[0]}], R__notices={"at": SINCE, "open": [secrets[1]]}, C__quiet_set=True, C__quiet=secrets[6],
        R__commands=[{"slot": secrets[1], "value": secrets[2], "reason": secrets[4], "outcome": "sent", "new_field": secrets[0]}])
    texts = [report(run(Ev(bad, s)), words) for s in SYMPTOMS]
    leaks = {x for x in secrets for t in texts if x in t}
    check("report: seven planted private values, none printed", not leaks, sorted(leaks))
    home = [report(run(Ev(put(bad, D__away_active=a, D__learner_freeze_reason=w), s)), words) for a, w in ((True, "away"), (False, "away_recovery"), (False, "ventilation_x")) for s in "AJ"]
    check("report: the same text whether or not the house is empty", len(set(home[::2])) == 1 == len(set(home[1::2])))
    unlisted = {(i, p["code"]) for t in live.values() for s in SYMPTOMS for i, (_x, ps) in run(Ev(t, s)).items() for p in ps if p["code"] not in page.REPORT[i] and p["code"] != "unproved"}
    print(f"     parts never in the report: {sorted(unlisted)}")
    if not MUTANT:
        json.dump({i: sorted(q.lstrip("!+") for q in v) for i, v in proofs.items()}, open(os.path.join(HERE, "proofs.json"), "w"), indent=0)
        print("results for symptom A over the solved houses:", dict(collections.Counter(x for (x, _i), k in tally.items() for _ in range(k))))
        ms, ev = [], Ev(healthy(live), "A")
        for _ in range(200): t0 = time.perf_counter(); report(run(ev), words); ms.append((time.perf_counter() - t0) * 1000)
        print(f"run and report, 200 times: median {statistics.median(ms):.3f} ms, 95th percentile {sorted(ms)[189]:.3f} ms")
        print("rows per symptom:", {s: sum(s in r[1] for r in ROWS) for s in SYMPTOMS})
        print("\nreport of duty_control, symptom F:\n" + report(run(Ev(duty, "F")), words))
    print("FAILED " + "; ".join(FAILS) if FAILS else "ALL OK"); return bool(FAILS)


if __name__ == "__main__": sys.exit(main())
