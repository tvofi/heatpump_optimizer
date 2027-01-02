"""Reviewer's house: the real coordinator's write half and its own ticks, minute by minute, on a small plant of three
masses (rooms, water circuit, tank). rf.py OUT CASES...   One JSON row set per case, for the tree it is run in."""
import asyncio, json, random, sys, logging
from datetime import timedelta
import homeassistant.helpers.event as ev
TICKS = []
def _track(hass, action, interval, *a, **k):
    row = [action, interval]; TICKS.append(row)
    return lambda: TICKS.remove(row) if row in TICKS else None
ev.async_track_time_interval = _track
import plants as P
from harness import FakeEntry, FakeState
from heatpump_optimizer import boost, frost_hold as fh, pump_arbiter as pa, pump_mode as pm, pump_signals as ps
from heatpump_optimizer.const import MODE_OFF
from homeassistant.util import dt as dt_util
pa.async_track_time_interval = _track
logging.disable(50)
T0 = P._R11AR_T0
N = [0]
OPTS = {"single": P._R11AR_TUYA, "both": ["Off", "Cooling", "Heating + DHW"], "nocomb": ["Heating", "DHW (Hot Water)"]}

def run(plan, out=0.0, land=1, every=15, minutes=180, opts="single", heat_min=None, dhw_min=None, extra=None, restart=None,
        fail=(), block=None, room0=21.0, tank0=44.0, off_at=None, cut=None, outf=None, cool=False, unit="flow", dhw=True):
    """``plan(k)``: the duties from quarter k on. ``fail``: solve numbers that did not come (the old plan stands)."""
    TICKS.clear(); N[0] += 1
    hass = P._r11ar_hass(options=OPTS[opts])
    if cool: hass.states.get("select.pump_mode").state = "Cooling"
    cfg = {**P._r11ar_config(frost=True), "space_setpoint_unit": unit}
    if heat_min is not None: cfg["mode_leg_heat_min_minutes"] = heat_min
    if dhw_min is not None: cfg["mode_leg_dhw_min_minutes"] = dhw_min
    cfg.update(extra or {})
    if not dhw: cfg["dhw_enabled"] = False
    temp = [out]
    fh.outdoor_reading = lambda *_a: temp[0]
    dt_util.freeze(T0)
    entry = FakeEntry(data=cfg, entry_id=f"rv{N[0]}")
    mk = lambda: P._r11ar_coord(hass, entry)
    box = {"c": mk()}; box["c"]._mode = P._R11AR_AUTO
    s = {"room": room0, "water": 30.0, "tank": tank0, "run": False, "kh": 0.0, "kd": 0.0}
    rows, writes = [], []
    async def go():
        start, duties, solved = 0, plan(0), 0
        for m in range(minutes):
            now = T0 + timedelta(minutes=m); dt_util.freeze(now)
            temp[0] = outf(m) if outf else out
            if restart == m:
                TICKS.clear(); box["c"] = mk(); box["c"]._mode = P._R11AR_AUTO
            c = box["c"]
            solve = m == 0 or m % every == land
            if solve:
                solved += 1
                if solved not in fail:
                    start = m - m % 15; duties = plan(m // 15)
            c._optimization_result = P._r11ar_plan(duties, start=T0 + timedelta(minutes=start))
            c._optimization_result.dhw_room_kw = [5.0] * len(duties)
            i = (m - start) // 15
            d = duties[i] if i < len(duties) else "-"
            c._current_action = {"heat_pump_on": d != "-", "displace_value": 0.0, "valve_target": 20.0,
                                 "power": 1.5 if d in "sb" else 0.0, "dhw_power": 2.0 if d in "db" else 0.0}
            if block and m in (block[1], block[1] + block[2]):
                boost.held_for(c).set(block[0], m == block[1], now)
            if off_at == m: c._mode = MODE_OFF
            c._pump_signals = pa.own(c, ps.PumpSignals(mode=pm.capability(hass.states.get("select.pump_mode").state), mode_observed=True))
            if cut == m and pa.supply_on(c.arbiter_inputs()): fh.take_off(pa.state_for(c), c.arbiter_inputs())
            if solve or restart == m:
                await P._r11ar_cycle(c, m)
            else:
                for action, interval in list(TICKS):
                    if m % max(1, int(interval.total_seconds() // 60)) == 0:
                        r = action(now)
                        if asyncio.iscoroutine(r): await r
            for _d, sv, data in P._r11ar_settle(hass):
                writes.append((m, P._r11ar_key(data), str((data or {}).get("option", (data or {}).get("value", sv)))))
            mode = pm.capability(hass.states.get("select.pump_mode").state).key
            on = hass.states.get("switch.hp").state == "on"
            ws, ts = float(hass.states.get("number.water_set").state), float(hass.states.get("number.dhw_set").state)
            sp = mode in (pm.MODE_HEAT, pm.MODE_HEAT_DHW); hw = mode in (pm.MODE_DHW, pm.MODE_HEAT_DHW)
            wd = on and hw and s["tank"] < ts - (0 if s["run"] == "d" else 3)
            wh = on and sp and not wd and (s["water"] < ws - (0 if s["run"] == "h" else 3))
            s["run"] = "d" if wd else "h" if wh else False
            kw = 2.0 if s["run"] else 0.0
            if s["run"] == "d": s["tank"] += kw * 2.6 / 60 / 0.232; s["kd"] += kw / 60
            if s["run"] == "h": s["water"] += kw * 3.0 / 60 / 0.06; s["kh"] += kw / 60
            s["tank"] -= 0.1 / 60 + (1.2 / 60 if 45 < m % 720 < 105 else 0)
            flow_kw = 0.35 * (s["water"] - s["room"])
            s["water"] -= (flow_kw + 0.004 * (s["water"] - temp[0])) / 60 / 0.06 * 0.5
            s["room"] += (flow_kw - 0.14 * (s["room"] - temp[0])) / 60 / 6.0
            rows.append((m, d, mode, on, s["run"], pa.state_for(c).frost_holding, round(s["room"], 3), round(s["water"], 2), round(s["tank"], 2), ws))
    asyncio.run(go()); dt_util.freeze(None)
    return {"rows": rows, "writes": writes, "kwh_space": round(s["kh"], 3), "kwh_dhw": round(s["kd"], 3)}

def summary(r):
    rows = r["rows"]
    w = [x for x in r["writes"] if x[1] == "select.pump_mode"]
    runs = [x[4] for x in rows]
    sw = lambda what: sum(1 for a, b in zip([False, *runs], runs) if b == what and a != b)
    return {"heat_mode_in_dhw": sum(1 for x in rows if x[1] == "d" and x[2] == pm.MODE_HEAT and not x[5]), "heat_run_in_dhw": sum(1 for x in rows if x[1] == "d" and x[4] == "h"),
            "writes": len(w), "d_starts": sw("d"), "h_starts": sw("h"), "kwh_s": r["kwh_space"], "kwh_d": r["kwh_dhw"],
            "room_end": rows[-1][6], "room_min": min(x[6] for x in rows), "water_min": min(x[7] for x in rows), "tank_end": rows[-1][8], "tank_min": min(x[8] for x in rows),
            "modes": " ".join(f"{m}:{v[:5]}" for m, _k, v in w)[:170]}

def fixed(s): return lambda k: (s[k:] + "-" * 8)[:max(4, len(s) - k + 4)]

def changing(seq): return lambda k: seq[min(k, len(seq) - 1)]

A = ["d---", "----", "dd--", "d---", "----", "dd--", "d---", "----"]
B = ["d---", "----", "dd--", "d---", "----", "ss--", "s---", "----"]
CASES = {
    "fault_l5": dict(plan=changing(B), land=5), "fault_l1": dict(plan=changing(B), land=1), "fault_l8": dict(plan=changing(A), land=8),
    "fixed_plan": dict(plan=fixed("dd-dd-ssss-dd--s"), minutes=240),
    "fixed_m20": dict(plan=fixed("dd-dd-ssss-dd--s"), minutes=240, out=-20.0, room0=19.2),
    "late30": dict(plan=changing(["d---", "----", "----", "----", "dd--", "d---", "----", "----", "dd--", "d---"]), every=30, land=8),
    "m20_long": dict(plan=changing(["dddd", "ddd-", "dd--", "d---", "----", "dddd", "dddd", "ddd-", "dd--", "d---", "-sss", "ssss", "ssss"]), land=7, minutes=240, out=-20.0, room0=19.2),
    "leg15": dict(plan=changing(A), land=5, heat_min=15, dhw_min=15), "leg0": dict(plan=changing(A), land=5, heat_min=0, dhw_min=0),
    "legd15": dict(plan=changing(["d---", "----", "ds--", "s---", "----", "dd--", "d---", "----"]), land=5, heat_min=5, dhw_min=15),
    "failsolve": dict(plan=changing(A), land=5, fail=(4, 5, 6)), "failfirst": dict(plan=changing(["dd-d", "d-dd", "-dd-", "dd--", "d---"]), land=5, fail=(2, 3, 4, 5, 6)),
    "restart_hold": dict(plan=changing(A), land=5, restart=33), "restart_dhw": dict(plan=changing(A), land=5, restart=38),
    "cut_space": dict(plan=changing(["dd--", "ds--", "sdd-", "dd--", "d---"]), land=1, cut=38),
    "no_single": dict(plan=changing(B), land=5, opts="both"), "no_comb": dict(plan=changing(B), land=5, opts="nocomb"),
    "indoor_unit": dict(plan=changing(B), land=5, unit="indoor"),
    "boost_dhw_over": dict(plan=changing(["d---", "----", "----", "----"]), land=1, block=("dhw", 34, 20)),
    "boost_space_over": dict(plan=changing(["d---", "----", "dd--", "d---", "----", "----"]), land=5, block=("space", 32, 2)),
    "latch_flick": dict(plan=changing(A), land=5, outf=lambda m: 1.0 if (m // 2) % 2 else 3.5),
    "N_warm": dict(plan=changing(B), land=5, out=6.0), "N_nodhw": dict(plan=changing(["s---", "----", "ss--", "s---", "----", "ss--", "s---", "----"]), land=5, dhw=False),
    "N_cool": dict(plan=changing(B), land=5, cool=True), "N_off": dict(plan=changing(B), land=5, off_at=3), "N_off_later": dict(plan=changing(B), land=5, off_at=34),
    "N_optout": dict(plan=changing(A), land=5, extra={"frost_hold": False}), "N_observe": dict(plan=changing(A), land=5, extra={"pump_duty_mode": "observe"}),
    "N_dutyoff": dict(plan=changing(A), land=5, extra={"pump_duty_mode": "off"}), "N_noswitch": dict(plan=changing(A), land=5, extra={"heat_pump_switch_entity": None}),
}

def fuzz(seed, frost):
    g = random.Random(seed)
    seq, cur = [], "".join(g.choice("dds-----") for _ in range(8))
    for _ in range(16):
        cur = "".join(g.choice("dds----") if g.random() < 0.3 else ch for ch in cur); seq.append(cur)
        cur = cur[1:] + g.choice("dds----")
    return dict(plan=changing(seq), land=g.choice((0, 1, 1, 3, 5, 8)), every=g.choice((15, 15, 30)), out=g.choice((-20.0, -3.0, 0.0)) if frost else 8.0,
                heat_min=g.choice((None, None, 15, 5, 0)), dhw_min=g.choice((None, None, 15, 5)), opts=g.choice(("single", "single", "nocomb", "both")),
                unit=g.choice(("flow", "flow", "indoor")), minutes=210, room0=g.choice((19.1, 21.0)), fail=tuple(g.sample(range(2, 14), g.choice((0, 2, 4)))),
                restart=g.choice((None, None, 50, 97)), block=g.choice((None, None, None, ("dhw", 61, 20), ("space", 70, 15))), off_at=g.choice((None,) * 5 + (120,)))

if __name__ == "__main__":
    res = {}
    if sys.argv[2] == "fuzz":
        for sd in range(int(sys.argv[3]), int(sys.argv[4])):
            for fr in (True, False):
                res[f"{sd}{'F' if fr else 'W'}"] = run(**fuzz(sd, fr))
    else:
        for k in (sys.argv[2:] if sys.argv[2] != "all" else CASES):
            try:
                res[k] = run(**CASES[k]); print(k, json.dumps(summary(res[k])), flush=True)
            except Exception as e:  # noqa: BLE001
                import traceback; print(k, "ERR", repr(e), traceback.format_exc()[-600:], flush=True)
    json.dump(res, open(sys.argv[1], "w"))
