"""The help page as a model: 28 rows, each a function of one evidence tree. No Home Assistant import, no solve, no write.

A row returns parts; its result is its worst part. A Fine part names the keys that prove its reading was read (`proof`), and
`run` turns it into Cannot tell when one of them is missing: "D.x" must not be None, "!D.x" must be True, "+D.x" must be a count
above zero or a list with something in it. A value a coordinator has before it has read or judged anything is no proof:
`test_v3.py` holds every proof to a fresh coordinator and finds it absent.
Trees: D the payload, H each configured sensor {ok, problem}, V the module views, C facts of the coordinator and settings,
R the new records (None: not kept). No number in this file is a limit: a verdict is the program's own or a limit the owner set."""
import copy
LOOK, CANNOT, SHOWN, FINE, NOT = "Look here", "Cannot tell", "Shown", "Fine", "Not in this house"
ORDER = [LOOK, CANNOT, SHOWN, FINE, NOT]
SYMPTOMS = {"A": "The house is too cold", "B": "The house is too warm", "C": "One room is wrong, the others are right",
     "D": "The hot water runs out", "E": "It costs more than I expected", "F": "The pump stands still when I expect heat",
     "G": "The pump runs when I do not want it", "H": "The pump starts and stops often", "I": "There is no plan, or an old one",
     "J": "What I changed had no effect, or was refused", "K": "Nothing happens after a restart"}
PUMP_SENSORS = {"online": "heat_pump_online_entity", "fault": "heat_pump_fault_entity"}
METERS_SILENT = ("no_measured_power", "no_heat_reading", "no_cop_reading", "unaligned_meters")


class Ev:
    def __init__(self, tree, symptom="A"): self.tree, self.symptom = tree, symptom
    def __call__(self, path):
        at = self.tree
        for p in path.lstrip("!+").split("."):
            at = at.get(p) if isinstance(at, dict) else None
        return at
    def proved(self, path):
        value = self(path)
        return value is True if path[0] == "!" else bool(value) if path[0] == "+" else value is not None
    def without(self, path):
        tree = copy.deepcopy(self.tree); *way, last = path.lstrip("!+").split("."); at = tree
        for p in way: at = at[p]
        at[last] = None
        return Ev(tree, self.symptom)


def part(result, code, proof=(), where=None, **values):
    assert (result == FINE) == bool(proof), code
    values = {k: round(v, 2) if isinstance(v, float) else v for k, v in values.items()}  # no long number reaches a text
    return {"result": result, "code": code, "proof": list(proof), "where": where, "values": values}


def one(result, code, proof=(), **values): return [part(result, code, proof, **values)]
def no_tank(ev): return None if ev("D.dhw_enabled") else one(NOT, "no_tank")
def usable(ev): return [n for n, p in ev("C.paths").items() if p == "commanded"]


def run_pump(ev):
    if ev("D.mode") == "off": return one(LOOK, "off")
    paths = ev("C.paths") or {}
    if ev("C.paths") is None: return one(CANNOT, "settings")
    pump = [n for n in usable(ev) if n not in ("circulation", "mixing_valve", "disinfection")]
    if not pump: return one(LOOK, "plans_only", watched=[n for n, p in paths.items() if p == "watched"], others=usable(ev))
    if ev("D.plan_stale"): return one(LOOK, "stale")
    out = [part(CANNOT, "path_silent", path=n) for n in pump if ev(f"C.answers.{n}") is False]
    out += [part(SHOWN, "path_unread", path=n) for n in pump if ev(f"C.answers.{n}") is None]
    return out + [part(FINE, "commands", [f"!C.answers.{n}"], path=n) for n in pump if ev(f"C.answers.{n}")]


def plan(ev):
    if ev("D.mode") not in ("auto", "economy"): return one(NOT, "mode", mode=ev("D.mode"))
    status, age = ev("D.optimization_status") or "not_run", ev("D.plan_age_minutes")
    if status.startswith("failed") or ev("C.failures"): return one(LOOK, "failed", n=ev("C.failures"))
    if age is None or status == "not_run": return one(CANNOT, "none", since=ev("R.since"))
    if ev("D.plan_stale"): return one(LOOK, "stale", age=age)
    if ev("D.plan_shortened"): return one(LOOK, "short")
    return one(FINE, "made", ["D.plan_age_minutes"], age=age) if status == "optimal" else one(SHOWN, "rough", age=age)


def linked(ev, name, fine, **values):
    """A source that is asked over the network: the record of its last answer is the proof, never the values it left behind."""
    link = ev(f"R.links.{name}")
    if not link: return part(CANNOT, "no_record", source=name)
    if link.get("fails"): return part(LOOK, "failed", source=name, n=link["fails"], since=link.get("since"), error=link.get("error"))
    if not link.get("last"): return part(CANNOT, "no_answer", source=name)
    return part(FINE, fine, [f"R.links.{name}.last"], source=name, last=link["last"], **values)


def prices(ev):
    if not ev("D.prices_available") or not ev("D.price_known_steps"): return one(LOOK if ev("C.price_outage") else CANNOT, "none")
    if ev("C.price_outage"): return one(LOOK, "old", n=ev("C.price_outage"))
    return [linked(ev, "price", "known", hours=ev("D.price_known_steps") / 4)]


def forecast(ev):
    stale = ev("D.weather_forecast_stale_hours")
    out = [part(LOOK, "old", hours=stale) if stale is not None else linked(ev, "weather", "reaches", hours=ev("D.weather_forecast_available"))]
    if ev("D.solar_source") == "open_meteo": out.append(linked(ev, "sun", "sun"))
    return out


def sensors(ev):
    if ev("D.input_health") in (None, "unknown"): return one(CANNOT, "unread")
    bad = [part(LOOK, "problem", where=p["entity_id"], role=p["input"], problem=p["problem"], age=p["age_minutes"]) for p in ev("D.input_problems") or []]
    ok = [k for k, r in (ev("H") or {}).items() if r and r["ok"]]
    quiet = [k for k, r in (ev("H") or {}).items() if r and not r["ok"] and r["quiet"]]
    out = bad + [part(SHOWN, "quiet", role=k) for k in quiet]
    named = {p["input"] for p in ev("D.input_problems") or []} | {p["entity_id"] for p in ev("D.input_problems") or []}
    out += [part(CANNOT, "no_answer", role=k) for k, r in (ev("H") or {}).items() if r and not r["ok"] and not r["quiet"] and not {k, r.get("entity")} & named]
    if ok and not bad: out.append(part(FINE, "seen", [f"!H.{k}.ok" for k in ok], n=len(ok)))
    return out or one(NOT, "none")


def reason(key):
    def judge(ev):
        if key == "dhw_reason" and no_tank(ev): return no_tank(ev)
        if not ev("D.current_action"): return one(CANNOT, "no_plan")
        code = {"space_reason": "heat", "dhw_reason": "water"}[key]
        return one(SHOWN, code, reason=ev(f"D.current_action.{key}"), hours=ev("D.dhw_next_window_in_hours") if code == "water" else None)
    return judge


def commands(ev):
    if ev("C.paths") is not None and not usable(ev): return one(NOT, "plans_only")
    rows = ev("R.commands")
    if rows is None: return one(CANNOT, "no_record")
    return [part(SHOWN, "sent", **r) for r in rows[-5:]] or one(SHOWN, "none", since=ev("R.since"))


def obeyed(ev):
    if ev("C.paths") is not None and not usable(ev): return one(NOT, "plans_only")
    duty = ev("V.pump_duty")
    if not duty or duty["duty_mode"] == "off": return one(CANNOT, "not_checked")
    if duty["retrying"]: return one(LOOK, "ignored", slots=duty["retrying"])
    steps = [s["verdict"] for s in duty["ledger"]["steps"]]
    missed = [v for v in steps if v == "no-rise" or v == "not-startable" or v.endswith("-instead")]
    if missed: return one(SHOWN, "missed", n=len(missed), m=len(steps), last=missed[-1], start=ev("C.dhw_start"))
    if "delivered" not in steps: return one(CANNOT, "unmeasured")
    return one(FINE, "delivered", ["+V.pump_duty.ledger.steps"], n=steps.count("delivered"), m=len(steps))


def pump(ev):
    out, sig = [], ev("D.heat_pump_signals") or {}
    for name, bad in (("online", False), ("fault", True)):
        h = ev(f"H.{PUMP_SENSORS[name]}")
        if not h: continue
        value = sig.get(name)
        if not h["ok"] or value is None: out.append(part(CANNOT, "silent", sensor=name))
        elif value is bad: out.append(part(LOOK, name, where=ev("C.fault_text") if name == "fault" else None))
        else: out.append(part(FINE, f"{name}_ok", [f"!H.{PUMP_SENSORS[name]}.ok", f"D.heat_pump_signals.{name}"]))
    if ev("C.mode_sensor"):
        blocked = {"D": ["dhw_blocked"], "F": ["space_blocked", "dhw_blocked"]}.get(ev.symptom, ["space_blocked"])
        if sig.get("mode_source") != "live": out.append(part(CANNOT, "mode_silent"))
        elif sig.get("cooling"): out.append(part(LOOK, "cooling"))
        elif any(sig.get(b) for b in blocked): out.append(part(LOOK, blocked[0] if sig.get(blocked[0]) else blocked[-1]))
        else: out.append(part(FINE, "mode_ok", ["C.mode_live"]))
    return out or one(NOT, "no_sensor")


def holds(ev):
    out, frost = [], ev("V.frost_hold") or {}
    if ev("C.switch") and frost.get("enabled"):
        # the hold keeps the pump ON (frost_hold.gate): the answer to "why does it run", never to "why does it stand still"
        if frost["holding"]: out.append(part(LOOK if ev.symptom in "BEG" else SHOWN, "frost_no_reading" if frost["reading_c"] is None else "frost"))
        elif frost["reading_c"] is None: out.append(part(CANNOT, "frost_unread"))
        else: out.append(part(FINE, "frost_off", ["V.frost_hold.reading_c"]))
    if (ev("V.fault_hold") or {}).get("holding"): out.append(part(LOOK, "fault"))
    if (ev("V.early_cutoff") or {}).get("cut_this_cycle"): out.append(part(LOOK, "warm_enough"))
    if ev("C.quiet_set"): out.append(part(LOOK, "quiet", kind=ev("C.quiet")) if ev("C.quiet") else part(SHOWN, "quiet_not_now"))
    room = ev("D.power_headroom") or {}
    if ev("D.peak_guard_suppressing"): out.append(part(LOOK, "limit", limit=room.get("limit_kw")))
    elif room.get("available"):
        if room["limit_source"].endswith("no peak reference yet"): out.append(part(SHOWN, "no_peak_yet"))
        elif room["baseline_source"].startswith("planned"): out.append(part(CANNOT, "no_meter", limit=room["limit_kw"]))
        else: out.append(part(SHOWN, "free", kw=room["headroom_kw"], limit=room["limit_kw"]))
    if ev("D.peak_tariff_enabled") and ev("D.billed_peak_kw"): out.append(part(SHOWN, "peak", kw=ev("D.billed_peak_kw")))
    return out or one(NOT, "none_set")


def your_choice(ev):
    """Every part is always there, so a part left out of the report does not show by its absence. "Away is off", "idle" and an empty
    action are what a coordinator starts with, so each is proved by a plan having been made with it."""
    if not ev("D.current_action"): return one(CANNOT, "no_plan")
    act, own, test = ev("D.current_action"), ev("D.manual_plan"), ev("D.system_identification.phase")
    calm = lambda code: part(SHOWN if ev.symptom in "JK" else FINE, code, [] if ev.symptom in "JK" else ["D.plan_age_minutes"], since=ev("R.since"))
    asked = [k for k in ("boost_space", "boost_dhw") if act.get(k)] + [k for k in ("space_reason", "dhw_reason") if act.get(k) == "block"]
    return [part(LOOK, "away", where=ev("C.away_kind")) if ev("D.away_active") else calm("no_away"),
            part(LOOK, "own_plan", until=own.get("expires_at")) if own else calm("no_own_plan"),
            part(LOOK, "asked", what=asked) if asked else calm("none_asked"),
            part(LOOK, "test", phase=test) if test in ("armed", "settling", "step", "relax") else calm("no_test")]


def other_heat(ev):
    out, ext = [], ev("D.external_heat") or {}
    if ext.get("source") not in (None, "disabled") and ev("C.detect"):
        rises = [k for k in ("dhw_rise_c_per_h", "buffer_rise_c_per_h") if ext.get(k) is not None]
        proof = [f"D.external_heat.{k}" for k in rises] or (["!H.external_heat_entity.ok"] if ev("H.external_heat_entity.ok") else [])
        if ev("D.external_heat_suppressing"): out.append(part(LOOK, "waits", since=ext.get("since")))
        elif ext.get("active"): out.append(part(SHOWN, "ignored"))
        else: out.append(part(FINE, "none_seen", proof) if proof else part(CANNOT, "unread"))
    if ev("D.hybrid_source"): out.append(part(SHOWN, "second"))
    return out or one(NOT, "none")


def rooms(ev):
    """Never Fine: "above your lowest limit" is no comfort to someone who is cold."""
    out, block = [], ev("D.rooms") or {}
    for key, name in (("upper_floor_temperature", "upper" if ev("D.two_zone_enabled") else "house"), ("lower_floor_temperature", "lower")):
        if name == "lower" and not (ev("D.two_zone_enabled") and ev("D.reading_ok.lower_floor_temperature")): continue
        c, lo = ev(f"D.{key}"), ev("C.room_floor")
        if ev(f"D.reading_ok.{key}"): out.append(part(LOOK if lo is not None and c < lo else SHOWN, "below" if lo is not None and c < lo else "now", zone=name, c=c, lo=lo, wanted=ev("D.comfort_temp_day")))
        elif block.get("average") is not None: out.append(part(LOOK if lo is not None and block["average"] < lo else SHOWN, "average", c=block["average"], lo=lo))
        else: out.append(part(CANNOT, "no_sensor" if not ev("H.indoor_temp_entity") else "silent"))
    for n, r in enumerate((block.get("per_room") or {}).values(), 1): out.append(part(SHOWN, "room", n=n, c=r["temperature"], wanted=r["target"]))
    return out


def learned(ev):
    """Never Fine: the program publishes its alarm, and no sign that it had anything to compare."""
    if ev("D.insight.model_restart.drift_alarm"): return one(LOOK, "changed")
    out = [part(SHOWN, "paused", reason=ev("D.learner_freeze_reason"))] if ev("D.learners_frozen") else []
    if ev("D.house_heat_loss_learned"): return out + one(SHOWN, "as_learned", n=ev("D.house_heat_loss_samples"))
    return out + one(SHOWN, "learning", n=ev("D.house_heat_loss_samples"))


def hot_water(ev):
    """Never Fine: warm now says nothing about the shower at seven."""
    if no_tank(ev): return no_tank(ev)
    if not ev("D.reading_ok.dhw_temperature"): return one(CANNOT, "silent" if ev("H.dhw_temp_entity") else "no_sensor")
    c, need = ev("D.dhw_temperature"), ev("D.predictive_info.dhw_required_temperature_now")
    out = one(LOOK if need is not None and c < need else SHOWN, "below" if need is not None and c < need else "now", c=c, need=need, minutes=ev("D.dhw_mixed.shower_minutes"))
    # KNOWN WEAKNESS of v12.0.0: this part, its text, its report entry and nothing else go with the repair (design.md, section 5)
    if out[0]["code"] == "below" and ev("D.two_zone_enabled") and ev("C.one_store"): out.append(part(LOOK, "known_weakness"))
    if ev("C.dhw_start") is not None: out.append(part(SHOWN, "start", start=ev("C.dhw_start")))
    seen = [w["p90_kwh"] for w in (ev("D.dhw_draw_stats") or {}).values() if w["p90_kwh"] is not None]
    return out + ([part(SHOWN, "use", kwh=max(seen))] if seen else [])


# rules that compare entries with entries: they say "fits" with no history at all, so they judge nothing here
SETTINGS_ONLY = {"same_sensor"}


def setup_record(verdicts, at):
    """What is kept of a set-up check: what it asked, and how many comparisons it could and could not make with readings."""
    judged = [v for v in verdicts if v.state != "unchecked" and v.rule not in SETTINGS_ONLY]
    return {"at": at, "findings": [v.rule for v in verdicts if v.state == "question"], "judged": len(judged),
            "unjudged": sum(v.state == "unchecked" for v in verdicts)}


def setup(ev):
    out = [part(SHOWN, "assumed", n=len(ev("C.unanswered")))] if ev("C.unanswered") else []
    check = ev("R.setup_check")
    if not check or not check.get("at"): return out + one(CANNOT, "not_run")
    if check["findings"]: return out + [part(LOOK, "finding", rule=r) for r in check["findings"]]
    if not check["judged"]: return out + one(CANNOT, "too_little", at=check["at"], n=check["unjudged"])
    return out + one(FINE, "no_finding", ["R.setup_check.at", "+R.setup_check.judged"], at=check["at"], n=check["judged"], open=check["unjudged"])


def start_read(ev, kind):
    """The proof keys of the readings the plan started from. The figure itself is written whatever the plan started from."""
    if kind == "dhw": return ["!D.reading_ok.dhw_temperature"]
    if ev("D.two_zone_enabled"): return ["!D.reading_ok.upper_floor_temperature", "!D.reading_ok.lower_floor_temperature"]
    house = "!D.reading_ok.upper_floor_temperature"
    return [house] if ev.proved(house) or ev("D.rooms.average") is None else ["D.rooms.average"]


def keeps(kind, figure, lowest, limit):
    def judge(ev):
        if kind == "dhw" and no_tank(ev): return no_tank(ev)
        if ev("D.plan_age_minutes") is None or ev("D.mode") not in ("auto", "economy"): return one(CANNOT, "no_plan")
        gap, causes = ev(f"D.predictive_info.{figure}"), ev(f"D.predictive_info.{figure[:-2]}_causes")
        if kind == "space" and ev("C.zone_groups") and not gap: return one(CANNOT, "groups")  # v12 does not publish which groups were read
        read = [] if kind == "space" and ev("C.zone_groups") else start_read(ev, kind)
        if not all(map(ev.proved, read)):  # both ways: a full tank whose sensor is dead is planned from a cold one, and "falls" 11 degrees below
            return one(CANNOT, "breach_calculated", gap=gap, causes=causes) if gap else one(CANNOT, "calculated")
        if gap is None: return one(SHOWN, "no_limit", low=ev(lowest), lo=ev(limit))
        if gap == 0.0: return one(FINE, "kept", [f"D.predictive_info.{figure}", *read])
        return one(LOOK if gap > ev("C.notice_above_k") else SHOWN, "breach", gap=gap, causes=causes)
    if kind == "dhw": return judge
    return lambda ev: judge(ev) + ([part(SHOWN, "combi_cooler")] if ev("C.one_store") and ev.symptom == "A" else [])


def starts(ev):
    out = [part(SHOWN, "month", n=ev("D.insight.compressor_starts.month"))]
    if ev("D.optimization_status") not in (None, "not_run"): out.append(part(SHOWN, "planned", n=ev("D.compressor_starts")))
    if ev("D.insight.compressor_starts.wear_price_per_start") == 0: out.append(part(SHOWN, "start_free"))
    if ev("D.dhw_enabled") and ev("C.switch_price_learned") is False: out.append(part(SHOWN, "switch_free"))
    return out


def electric(ev):
    out = []
    for name in ("backup_heater", "dhw_booster"):
        h, on = ev(f"H.heat_pump_{name}_entity"), ev(f"D.heat_pump_signals.{name}")
        if h: out.append(part(CANNOT, "silent", sensor=name) if not h["ok"] or on is None else part(LOOK if on else SHOWN, "on" if on else "off_now", sensor=name))
    return out or one(NOT, "no_sensor")


def valve(ev):
    if ev("D.mixing_valve_mode") in (None, "none"): return one(NOT, "none")
    if ev("D.plan_age_minutes") is None: return one(CANNOT, "no_plan")
    r = ev("D.valve_target_recommendation") or {}
    return one(SHOWN, "set", c=r.get("configured_target"), best=r.get("target"))


def bacteria(ev):
    if no_tank(ev): return no_tank(ev)
    if not ev("D.dhw_legionella_enabled"): return one(NOT, "off")
    s, due = ev("D.dhw_disinfection_switch") or {}, ev("D.dhw_legionella_due_in_hours")
    if s.get("write_failed") or s.get("reverted"): return one(LOOK, "switch")
    if due is not None and due < 0: return one(LOOK, "overdue", hours=-due)
    if ev("D.dhw_legionella_last_confirmed") is None or due is None: return one(CANNOT, "unseen")
    return one(FINE, "done", ["D.dhw_legionella_last_confirmed", "D.dhw_legionella_due_in_hours"], hours=due)


def saving(ev):
    m = (ev("D.savings_months") or [None])[-1]
    return one(SHOWN, "month", sek=m["savings_sek"], pct=m["savings_pct"]) if m else one(CANNOT, "none")


def efficiency(ev):
    if ev("D.cop_observability") == "no_electric_meter": return one(NOT, "no_meter")
    cop, at, refusal = ev("D.measured_cop"), ev("D.measured_cop_at"), ev("D.cop_refusal")
    if cop is None or at is None or refusal in METERS_SILENT: return one(CANNOT, "unmeasured", refusal=refusal)
    if ev("D.cop_health.alarm"): return one(LOOK, "lower")
    if refusal or not ev("D.cop_health.watched_buckets"): return one(SHOWN, "last", cop=cop, at=at)
    return one(FINE, "as_before", ["D.measured_cop", "D.measured_cop_at", "+D.cop_health.watched_buckets"], cop=cop, at=at)


def notices(ev):
    """An empty list is what a start has before any check ran: the time of the first finished reading cycle proves it."""
    if ev("R.notices.at") is None: return one(CANNOT, "no_record")
    rest = [k for k in ev("R.notices.open") if not k.startswith(SHOWN_BY_A_ROW)]
    return [part(LOOK, "open", key=k) for k in rest] or one(FINE, "none", ["R.notices.at"])


def refused(ev):
    """Never Fine: what was refused before the last start is not kept."""
    if ev("R.refused") is None: return one(CANNOT, "no_record")
    return [part(LOOK, "refused", **r) for r in ev("R.refused")[-3:]] or one(SHOWN, "none", since=ev("R.since"))


def versions(ev):
    card, program = ev("C.card"), ev("C.program")
    if card is None: return one(NOT, "no_card")
    return one(FINE, "same", ["C.card"], program=program) if card == program else one(LOOK, "differ", card=card, program=program)


SHOWN_BY_A_ROW = ("solve_failures", "solve_shortened", "no_plan_after_start", "price_feed_stale", "plan_below_comfort_floor",
                  "plan_below_hot_water_floor", "pump_write_ignored", "cop_degradation", "accuracy_drift", "dhw_legionella_overdue")
ROWS = [
    ("run_pump", "ABDEFGJK", "Does the program run the pump", run_pump), ("plan", "ABDFIK", "The plan: age, success, length", plan),
    ("prices", "EFGIK", "Electricity prices", prices), ("forecast", "ABEIK", "Weather and sun forecast", forecast),
    ("sensors", "ABCDEFIK", "Sensors the program reads", sensors), ("why_heat", "ABEFGK", "Reason for heating now, or not", reason("space_reason")),
    ("why_water", "DEFGK", "Reason and next heating of the water", reason("dhw_reason")), ("commands", "FGHJK", "Last commands, each with its reason", commands),
    ("obeyed", "ABDFGJK", "Does the pump do what it is told", obeyed), ("pump", "ABDFK", "The pump itself", pump),
    ("holds", "ABDEFG", "What holds the pump back, or on", holds), ("your_choice", "ABDEFGJK", "What you have set above the plan", your_choice),
    ("other_heat", "ABEF", "Heat from elsewhere", other_heat), ("rooms", "ABC", "Rooms now", rooms), ("learned", "ABE", "What was learned", learned),
    ("hot_water", "DF", "Hot water now", hot_water), ("setup", "ABCDEJ", "Set-up", setup),
    ("plan_cold", "AC", "Does the plan keep the lowest room temperature", keeps("space", "power_cap_breach_c", "C.low_room", "C.low_room_floor")),
    ("plan_dhw", "D", "Does the plan keep the lowest hot water temperature", keeps("dhw", "dhw_floor_breach_c", "C.low_tank", "C.low_tank_floor")),
    ("starts", "EGH", "Starts of the compressor", starts), ("electric", "E", "Electric heater in the pump", electric), ("valve", "ABC", "Mixing valve", valve),
    ("bacteria", "DEG", "Heating against bacteria", bacteria), ("saving", "E", "Saving this month", saving),
    ("efficiency", "E", "Heat for each kWh of electricity", efficiency), ("notices", "ABCDEFGHIJK", "Other open notices", notices),
    ("refused", "JK", "What was refused", refused), ("versions", "JK", "Card and program fit", versions)]


def run(ev):
    """{row id: (result, parts)}. A Fine part without its proof is Cannot tell; a row that fails is Cannot tell, and the page stands."""
    page = {}
    for rid, _symptoms, _name, judge in ROWS:
        try: parts = judge(ev)
        except Exception as err: parts = one(CANNOT, "check_failed", error=type(err).__name__)
        for p in parts:
            if p["result"] == FINE and not all(map(ev.proved, p["proof"])): p.update(result=CANNOT, code="unproved")
        page[rid] = (min((p["result"] for p in parts), key=ORDER.index), parts)
    return page


# --- what leaves the house. Only a (row, code, field) named here is printed; all else, a new field too, is left out.
NUM, CODE = (int, float), "code"
REPORT = {
    "plan": {"failed": {"n": NUM}, "stale": {"age": NUM}, "made": {"age": NUM}, "rough": {"age": NUM}, "none": {}, "short": {}, "mode": {"mode": CODE}},
    "run_pump": {"off": {}, "plans_only": {}, "stale": {}, "path_silent": {"path": CODE}, "path_unread": {"path": CODE}, "commands": {"path": CODE}},
    "prices": {"none": {}, "old": {"n": NUM}, "failed": {"n": NUM, "error": CODE}, "known": {"hours": NUM}, "no_record": {}, "no_answer": {}},
    "forecast": {"old": {"hours": NUM}, "failed": {"n": NUM, "source": CODE, "error": CODE}, "reaches": {"hours": NUM}, "sun": {}, "no_record": {}, "no_answer": {}},
    "sensors": {"problem": {"role": CODE, "problem": CODE, "age": NUM}, "quiet": {"role": CODE}, "no_answer": {"role": CODE}, "seen": {"n": NUM}, "none": {}, "unread": {}},
    "why_heat": {"heat": {"reason": CODE}, "no_plan": {}}, "why_water": {"water": {"reason": CODE}, "no_plan": {}, "no_tank": {}},
    "commands": {"sent": {"slot": CODE, "reason": CODE, "outcome": CODE}, "none": {}, "plans_only": {}, "no_record": {}},
    "obeyed": {"ignored": {}, "missed": {"n": NUM, "m": NUM, "last": CODE, "start": NUM}, "delivered": {"n": NUM, "m": NUM}, "not_checked": {}, "unmeasured": {}, "plans_only": {}},
    "pump": {c: {} for c in ("online", "fault", "online_ok", "fault_ok", "mode_silent", "cooling", "space_blocked", "dhw_blocked", "mode_ok", "no_sensor")} | {"silent": {"sensor": CODE}},
    "holds": {c: {} for c in ("frost", "frost_no_reading", "frost_unread", "frost_off", "fault", "warm_enough", "no_peak_yet", "none_set")}
             | {"limit": {"limit": NUM}, "no_meter": {"limit": NUM}, "free": {"kw": NUM, "limit": NUM}, "peak": {"kw": NUM}},
    "your_choice": {"own_plan": {}, "no_own_plan": {}, "asked": {"what": CODE}, "none_asked": {}, "test": {"phase": CODE}, "no_test": {}, "no_plan": {}},
    "other_heat": {c: {} for c in ("waits", "ignored", "none_seen", "unread", "second", "none")},
    "rooms": {"now": {"zone": CODE, "c": NUM, "wanted": NUM}, "below": {"zone": CODE, "c": NUM, "lo": NUM}, "average": {"c": NUM}, "room": {"n": NUM, "c": NUM, "wanted": NUM}, "silent": {}, "no_sensor": {}},
    "learned": {"changed": {}, "paused": {"reason": CODE}, "as_learned": {"n": NUM}, "learning": {"n": NUM}},
    "hot_water": {"now": {"c": NUM, "need": NUM, "minutes": NUM}, "below": {"c": NUM, "need": NUM}, "start": {"start": NUM}, "use": {"kwh": NUM}, "known_weakness": {}, "silent": {}, "no_sensor": {}, "no_tank": {}},
    "setup": {"assumed": {"n": NUM}, "finding": {"rule": CODE}, "no_finding": {"n": NUM, "open": NUM}, "too_little": {"n": NUM}, "not_run": {}},
    **{r: {"no_limit": {"low": NUM, "lo": NUM}, "calculated": {}, "breach_calculated": {"gap": NUM, "causes": CODE}, "kept": {}, "breach": {"gap": NUM, "causes": CODE}, "no_plan": {}} | ({"no_tank": {}} if r == "plan_dhw" else {"combi_cooler": {}, "groups": {}}) for r in ("plan_cold", "plan_dhw")},
    "starts": {"month": {"n": NUM}, "planned": {"n": NUM}, "start_free": {}, "switch_free": {}}, "electric": {"on": {"sensor": CODE}, "off_now": {"sensor": CODE}, "silent": {"sensor": CODE}, "no_sensor": {}},
    "valve": {"set": {"c": NUM, "best": NUM}, "none": {}, "no_plan": {}}, "bacteria": {"done": {"hours": NUM}, "overdue": {"hours": NUM}, "switch": {}, "unseen": {}, "off": {}, "no_tank": {}},
    "saving": {"month": {"sek": NUM, "pct": NUM}, "none": {}}, "efficiency": {"lower": {}, "no_meter": {}, "unmeasured": {"refusal": CODE}, "last": {"cop": NUM}, "as_before": {"cop": NUM}},
    "notices": {"open": {"key": CODE}, "none": {}, "no_record": {}}, "refused": {"refused": {"action": CODE, "reason": CODE}, "none": {}, "no_record": {}},
    "versions": {"same": {"program": CODE}, "differ": {"card": CODE, "program": CODE}, "no_card": {}}}
NEVER_CODES = {"away", "away_recovery"}  # reasons that say the house is, or was just, empty


def _value(kind, value, codes):
    if isinstance(value, bool) or value is None: return None
    if kind is NUM: return f"{value:g}" if isinstance(value, NUM) else None
    many = value if isinstance(value, list) else [value]
    return ", ".join(v if v in codes and v not in NEVER_CODES else "other" for v in map(str, many))


def report(page, codes):
    """The text the owner copies. `codes` is the closed set of the program's own words; any other word is printed as "other"."""
    lines = []
    for rid, _s, name, _j in ROWS:
        for p in page[rid][1]:
            fields = {} if p["code"] in ("unproved", "check_failed") else REPORT[rid].get(p["code"])
            if fields is None: continue
            shown = [f"{f}={t}" for f, kind in fields.items() if (t := _value(kind, p["values"].get(f), codes)) is not None]
            lines.append(f"{p['result']:<17} {name} [{rid}.{p['code']}] {' '.join(shown)}".rstrip())
    lines.append("Always left out: sensor and room names, the pump's own fault text, quiet and hot water hours, and whether you are or were away.")
    return "\n".join(lines)
