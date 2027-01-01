"""V2 (independent) harness of unit verify-D16-3: findings D16-s3-01..04, 06, 71..78 (05 has its own file).
Run from the root of the worktree audit-r13-D16-s3:
  PYTHONPATH=tests/hastub python3 <this file> [group ...]     groups: names cases retry freq cool fault unavail supply race
Oracle: the DEVICE state. Every service call is applied to the entity at once, and DROPPED when the entity reads
`unavailable` or is absent, as Home Assistant's entity services do. An unavailable entity keeps its capability
attributes (a select's `options`), as Home Assistant writes them, unless an arm says otherwise.
Drives the real async_setup_entry / async_unload_entry / async_remove_entry and the coordinator's own cycle parts.
Metric per group: printed next to each RESULT. Counts, deterministic; load1/thread_factor quoted at the end."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, itertools, json, logging, sys, tempfile, time
from datetime import timedelta
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="vd163_"))
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeState, ha_setup_entry, ha_unload_entry
import plants as P
import heatpump_optimizer as integ
from heatpump_optimizer import coordinator as cm, fault_hold, heat_curve, issues, off_restore, pump_arbiter, supply_hold
from heatpump_optimizer.const import MODE_AUTO, MODE_OFF
from homeassistant.util import dt as dt_util

T0, N = P._R11AR_T0, itertools.count()
MODE, TANK, SIL, SUP, HZ = "select.pump_mode", "number.dhw_set", "switch.hp_silent", "switch.hp", "number.freq"
REAL = {"restore_cooling": dict(off_restore._COOLING_RESTORES)}


class House:
    def __init__(self, **over):
        dt_util.freeze(T0)
        self.hass = h = P._r11ar_hass()
        for e, v in {"switch.space_pump": "on", SIL: "off", "switch.silent_b": "off"}.items():
            h.states.set(e, FakeState(v))
        h.states.set("select.mode_b", FakeState("Heating + DHW", attributes={"options": list(P._R11AR_TUYA)}))
        h.states.set("number.tank_b", FakeState("50", attributes={"min": 40, "max": 63}))
        h.states.set("sensor.dhw", FakeState("44.0", unit="°C"))
        h.states.set("sensor.hz", FakeState("70"))
        h.states.set("binary_sensor.fault", FakeState("off"))
        hour = T0.replace(minute=0)
        h.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
            {"start": (hour + timedelta(hours=k)).isoformat(), "value": 0.5} for k in range(48)]}))
        cfg = {**P._r11ar_config(), "price_source": "entity", "price_entity": "sensor.prices", "dhw_enabled": True,
               "dhw_temp_entity": "sensor.dhw", "space_circulation_pump_entity": "switch.space_pump",
               "heat_pump_capacity_limited_entity": SIL, "quiet_silent_windows": "00:00-12:00,12:00-23:59",
               "silent_mode_fraction": 0.7, **over}
        self.entry = FakeEntry(data=cfg, entry_id=f"vd163_{next(N)}")
        self.calls, self.dropped, self.refuse = [], [], set()
        inner = h.services.async_call

        async def call(domain, service, data=None, **kw):
            data = dict(data or {})
            e = data.get("entity_id") or (f"mqtt:{data['topic']}" if "topic" in data else None)
            await inner(domain, service, data, **kw)
            st = h.states.get(e) if isinstance(e, str) else None
            self.calls.append((e, service, data))
            if st is None or st.state == "unavailable":
                self.dropped.append((e, service))
                return
            if e in self.refuse:
                return
            if service == "select_option": st.state = str(data["option"])
            elif service == "set_value": st.state = f"{float(data['value']):g}"
            elif service in ("turn_on", "turn_off"): st.state = service[5:]
            elif service == "publish":
                p = str(data["payload"]); st.state = str(json.loads(p)["command"]["displace"]) if p[0] == "{" else p
        h.services.async_call = call

    def get(self, e):
        s = self.hass.states.get(e); return None if s is None else s.state

    def put(self, e, v): self.hass.states.get(e).state = v

    @property
    def c(self): return self.entry.runtime_data

    async def setup(self):
        await ha_setup_entry(integ, self.hass, self.entry)
        await self.c._legionella.async_load()
        return self.c

    async def cycle(self, minute, duties="s" * 8, on=None, mode=MODE_AUTO):
        """One cycle at T0+minute; the plan restarts there, so its first step is the one that runs."""
        c, at = self.c, T0 + timedelta(minutes=minute)
        dt_util.freeze(at)
        if mode is not None: c._mode = mode
        c._optimization_result = P._r11ar_plan(duties, start=at.replace(minute=at.minute // 15 * 15, second=0))
        c._current_action = {"heat_pump_on": duties[0] != "-" if on is None else on, "displace_value": 2.0, "valve_target": 20.0}
        P.learners_of(c).freq_map.recommend = lambda *_a, **_k: 45.0
        c._freq_last_write = None
        await supply_hold.cycle_pass(c.entry, pump_arbiter.state_for(c), c.arbiter_inputs(), c._pump_signals)
        await P._r11ar_cycle(c, minute)

    async def off(self):
        await self.c.async_set_mode(MODE_OFF, refresh=False)

    async def reload(self, **opts):
        await ha_unload_entry(integ, self.hass, self.entry)
        for k, v in opts.items():
            if v is None: self.entry.data.pop(k, None)
            else: self.entry.data[k] = v
        await self.setup()

    async def disable(self):
        self.entry.disabled_by = "user"
        await ha_unload_entry(integ, self.hass, self.entry)


def go(coro):
    try: return asyncio.run(coro)
    finally: dt_util.freeze(None)


def out(name, v, what): print(f"RESULT {name}={v}  # {what}")


# ---- 01 / 74: options name another entity while the old one is held ---------------------------------------
async def _rename(key, old, new, duties, edit, base_old=None, then="off"):
    h = House()
    if base_old: h.put(old, base_old)
    base = h.get(old); base_new = h.get(new)
    await h.setup(); await h.cycle(2, duties); held = h.get(old)
    opts = {} if edit == "same" else {key: new if edit == "swap" else None}
    await h.reload(**opts); await h.cycle(4, duties)
    await (h.off() if then == "off" else h.disable())
    if then == "off":
        for m in range(10, 250, 10): await h.cycle(m, duties, mode=None)
    k = len(h.calls)
    return dict(base=base, held=held, end=h.get(old), left=held != base and h.get(old) != base,
                new_wrong=edit == "swap" and h.get(new) != base_new)


def names():
    cells, rows = {}, [("heat_pump_mode_entity", MODE, "select.mode_b", "s" * 8), ("dhw_setpoint_entity", TANK, "number.tank_b", "-" * 8),
                       ("heat_pump_capacity_limited_entity", SIL, "switch.silent_b", "s" * 8)]
    for key, old, new, d in rows:
        for edit in ("swap", "clear", "same"):
            for then in ("off", "disable"):
                r = go(_rename(key, old, new, d, edit, then=then)); cells[key, edit, then] = r; print("  ", key, edit, then, r)
    out("v01_old_entity_left", sum(r["left"] for (k, e, t), r in cells.items() if e != "same"), "of 12 (entity x edit x let-go) whose OLD entity is off its baseline 4 h after Off, or after a disable")
    out("v01_null_same", sum(r["left"] for (k, e, t), r in cells.items() if e == "same"), "of 6, entity unchanged")
    for base_old in ("on", "off"):
        r = go(_rename("heat_pump_capacity_limited_entity", SIL, "switch.silent_b", "s" * 8, "swap", base_old=base_old)); print("   silent base", base_old, r)
        out(f"v74_new_entity_wrong_base_{base_old}", int(r["new_wrong"]), "replacement silent switch ends off ITS OWN baseline (off)")


# ---- 02 / 73: one unavailable or refusing row entity -------------------------------------------------------
async def _outage(dead, how, outage, kind="unavailable"):
    """Off or disable while `dead` is out; it returns after `outage` cycles; 6 more cycles. Silent switch wrong: cycles, and at the end."""
    h = House(); await h.setup(); await h.cycle(2)
    silent = h.get(SIL); was = h.get(dead) if dead else None
    if dead: h.put(dead, "unavailable")
    wrong = 0
    await (h.off() if how == "off" else h.disable())
    for i in range(outage + 6):
        if dead and i == outage: h.put(dead, was)
        if how == "off": await h.cycle(10 + 30 * i, mode=None)
        wrong += h.get(SIL) != "off"
    return silent, wrong, h.get(SIL) != "off", h.get(MODE)


def cases():
    for how in ("off", "disable"):
        for dead in (MODE, None):
            r = go(_outage(dead, how, 24)); print("  ", how, dead, r)
            out(f"v02_{how}_{'mode_out' if dead else 'null'}_silent_wrong_cycles", r[1], "of 30 cycles after the let-go (mode select out for the first 24) with the AVAILABLE silent switch still on")


# ---- 03 / 72: a release inside the five-minute retry wait --------------------------------------------------
async def _retry(wait, how, late=True):
    h = House(); await h.setup(); await h.cycle(2)
    h.refuse = {MODE, SIL}
    for m in (4, 6): h.put(MODE, "Heating + DHW"); await h.cycle(m)
    st = pump_arbiter.state_for(h.c); pend = sorted(st.retry)
    h.refuse = set()
    if late: h.put(MODE, "Heating")
    at = 6 + wait; dt_util.freeze(T0 + timedelta(minutes=at))
    if how == "disable": await h.disable()
    elif how == "remove": await ha_unload_entry(integ, h.hass, h.entry); await integ.async_remove_entry(h.hass, h.entry)
    elif how == "off":
        await h.off()
        for m in range(at + 1, at + 200, 30): await h.cycle(m, mode=None)
    else:
        await h.reload(pump_duty_mode="off")
        for m in range(at + 1, at + 720, 30): await h.cycle(m)
    return pend, [e for e, b in ((MODE, "Heating + DHW"), (SIL, "off")) if h.get(e) != b]


def retry():
    for how in ("disable", "remove", "off", "reload_duty_off"):
        rows = {w: go(_retry(w, how)) for w in (0, 1, 2, 3, 4, 5, 6, 8)}; print("  ", how, rows)
        out(f"v03_{how}_waits_left", sum(bool(r[1]) for r in rows.values()), "of 8 waits (0..8 min after the second ignored write) that leave mode or silent off its baseline at the end")
    r = go(_retry(1, "disable", late=False)); print("   pump never took the mode:", r)
    out("v72_disable_mode_wrong_if_pump_reverted", int(MODE in r[1]), "mode off its baseline where the pump had fallen back to it, f72's own state")


# ---- 04 / 75: the watchdog's stand-down --------------------------------------------------------------------
async def _freq(diverge, fault=False, hz="85", end="none"):
    h = House(compressor_freq_sensor="sensor.hz", heat_pump_fault_entity="binary_sensor.fault", fault_hold=True)
    await h.setup(); base = h.get(HZ); c = h.c; spoil = []
    def act(): c._current_action.update(power=1.5, dhw_power=0.0)
    await h.cycle(2); act(); c._observe_frequency(); tripped = None
    for i in range(1, 60):
        m = 2 + 30 * i
        bad = 3 <= i < 12 and diverge
        if fault and i == 3:
            s = h.hass.states.get("binary_sensor.fault"); s.state = "on"; s.last_changed = T0 + timedelta(minutes=m - 20)
        if fault and i == 12: h.put("binary_sensor.fault", "off")
        h.put("sensor.hz", hz if bad else h.get(HZ))
        await h.cycle(m); act(); c._observe_frequency(); await cm._async_hand_back(c)
        if c._freq_fallback and tripped is None: tripped = i
        if i >= 12: spoil.append(c._freq_mode() != "control" and h.get(HZ) != base)
    if end == "off": await h.off(); await h.cycle(2000, mode=None)
    return dict(base=base, now=h.get(HZ), tripped_at=tripped, mode=c._freq_mode(), stood_down_unrestored=sum(spoil), of=len(spoil))


def freq():
    a, z = go(_freq(True)), go(_freq(False)); print("   diverged", a); print("   null", z)
    out("v04_cycles_unrestored", a["stood_down_unrestored"], f"of {a['of']} cycles after the report follows again with control stood down and the register off its baseline"); out("v04_null", z["stood_down_unrestored"], "no divergence")
    print("   then Off", r := go(_freq(True, end="off"))); out("v04_register_restored_by_off", int(r["now"] == r["base"]), "Off hands the register back")
    f, f0, g = go(_freq(True, True)), go(_freq(True, True, hz="0")), go(_freq(False, True)); print("   fault, pump at 85 Hz", f, "\n   fault, pump stopped", f0, "\n   fault, follows", g)
    out("v75_trips_under_fault_running", int(f["tripped_at"] is not None), "stand-down latched from ticks taken while the fault hold stops every write, pump running at its own Hz")
    out("v75_trips_under_fault_stopped", int(f0["tripped_at"] is not None), "same, the faulted pump reads 0 Hz"); out("v75_mode_after_fault", f["mode"], "24 h after the fault cleared")


# ---- 06: cooling after an idle step ------------------------------------------------------------------------
async def _cool(before, during, mode="Cooling", **over):
    h = House(pump_duty_mode="control", **over); await h.setup()
    seen = []; real = issues.set_issue
    def note(hass, iid, *a, **k): seen.append(iid); return real(hass, iid, *a, **k)
    issues.set_issue = note
    try:
        await h.cycle(2); await h.cycle(62, before); b = h.get(SUP); h.put(MODE, mode); off = 0
        for i in range(48): await h.cycle(92 + 30 * i, during); off += h.get(SUP) != "on"
        r = dict(before=b, off=off, notices=sorted({s for s in seen if "cool" in str(s)}), mode=h.get(MODE))
        h.put(MODE, "Heating + DHW"); await h.cycle(92 + 30 * 49, "s" * 8); r["heat_again"] = h.get(SUP)
        return r
    finally: issues.set_issue = real


def cool():
    for name, b, d, m in (("idle", "-" * 8, "-" * 8, "Cooling"), ("idle_dhw", "-" * 8, "-" * 8, "Cooling + DHW"), ("idle_then_dhw_step", "-" * 8, "d" * 8, "Cooling + DHW"), ("null_running", "s" * 8, "-" * 8, "Cooling")):
        r = go(_cool(b, d, m)); print("  ", name, r); out(f"v06_{name}", r["off"], "of 48 cycles in cooling with the power switch off")
    off_restore._COOLING_RESTORES[pump_arbiter.SUPPLY] = True
    out("v06_perturb_restore_on_cooling", go(_cool("-" * 8, "-" * 8))["off"], "SUPPLY registered cooling=True")
    off_restore._COOLING_RESTORES.update(REAL["restore_cooling"])


# ---- 71: a latched fault over a reload that changes the duty mode, and over a removal ----------------------
async def _fault(duty, heal=None, latched=True, clear_before_unload=False):
    h = House(heat_pump_fault_entity="binary_sensor.fault", fault_hold=True); await h.setup(); await h.cycle(2)
    s = h.hass.states.get("binary_sensor.fault")
    if latched: s.state = "on"; s.last_changed = T0 - timedelta(minutes=20)
    await h.cycle(4); was = fault_hold.held(h.entry)
    if clear_before_unload: s.state = "off"; await h.cycle(6)
    if duty == "remove":
        await ha_unload_entry(integ, h.hass, h.entry); await integ.async_remove_entry(h.hass, h.entry)
    else:
        await h.reload(pump_duty_mode=duty); s.state = "off"
        for i in range(48): await h.cycle(10 + 30 * i); await cm._async_hand_back(h.c)
        if heal == "off": await h.off()
        if heal == "reload": await h.reload()
    return was, [e for e, b in ((MODE, "Heating + DHW"), (SIL, "off")) if h.get(e) != b]


def fault():
    for d in ("off", "observe", "control"):
        r = go(_fault(d)); print("  ", d, r); out(f"v71_left_reload_{d}", len(r[1]), "row entities off baseline 24 h after the fault cleared (control: owned by the plan)")
    out("v71_null_no_fault", len(go(_fault("off", latched=False))[1]), "same reload, no fault")
    for heal in ("off", "reload"): out(f"v71_left_then_{heal}", len(go(_fault("off", heal))[1]), f"after one {heal}")
    out("v71_left_remove_fault_live", len(go(_fault("remove"))[1]), "removed through unload+remove, alarm still on")
    out("v71_left_remove_fault_cleared", len(go(_fault("remove", clear_before_unload=True))[1]), "alarm cleared and one cycle run before the removal")


# ---- 76: the mode select out of reach at the let-go --------------------------------------------------------
async def _unavail(shape, how):
    h = House(); await h.setup(); await h.cycle(2); st = h.hass.states.get(MODE); back = FakeState("Heating", attributes=dict(st.attributes))
    if shape == "options_kept": h.hass.states.set(MODE, FakeState("unavailable", attributes=dict(st.attributes)))
    elif shape == "options_lost": h.hass.states.set(MODE, FakeState("unavailable"))
    elif shape == "absent": h.hass.states._states.pop(MODE) if hasattr(h.hass.states, "_states") else h.hass.states.remove(MODE)
    await (h.off() if how == "off" else h.disable())
    armed = pump_arbiter.ROW in off_restore.diagnostics(h.entry)["armed"]
    if shape != "available": h.hass.states.set(MODE, back)  # the select returns still on the optimizer's Heating
    if how == "off":
        for m in (10, 40, 70): await h.cycle(m, mode=None); await cm._async_hand_back(h.c)
    return armed, h.get(MODE)


def unavail():
    for shape in ("available", "options_kept", "options_lost", "absent"):
        for how in ("off", "disable"):
            try: r = go(_unavail(shape, how))
            except Exception as err: r = (repr(err), None)
            print("  ", shape, how, r); out(f"v76_{shape}_{how}_stranded", int(r[1] != "Heating + DHW"), f"mode not back after recovery; ROW armed={r[0]}")


# ---- 77: the power switch out of reach ----------------------------------------------------------------------
async def _supply(out_cycles, first, during, guard=False):
    h = House(); await h.setup(); await h.cycle(2, first); st = pump_arbiter.state_for(h.c); b = h.get(SUP)
    h.put(SUP, "unavailable"); k, d0 = len(h.calls), len(h.dropped); led = len(getattr(st, LEDGER(st)))
    for i in range(out_cycles): await h.cycle(62 + 30 * i, during)
    rows = len(getattr(st, LEDGER(st))) - led; sent = sum(1 for e, _s in h.dropped[d0:] if e == SUP)
    h.put(SUP, b); await h.cycle(62 + 30 * out_cycles, during); want = "off" if during[0] == "-" else "on"
    return dict(before=b, sent_unavailable=sent, ledger_rows=rows, right_one_cycle_after_return=h.get(SUP) == want)


def LEDGER(st):
    for n in vars(st):
        v = getattr(st, n)
        if "write" in n and isinstance(v, (list,)) or type(v).__name__ == "deque": return n
    raise SystemExit("no ledger list on ArbiterState: " + ", ".join(vars(st)))


def supply():
    for name, a, b in (("on_to_off", "s" * 8, "-" * 8), ("off_to_on", "-" * 8, "s" * 8)):
        r = go(_supply(4, a, b)); print("  ", name, r)
        out(f"v77_{name}_sent", r["sent_unavailable"], "power-switch calls Home Assistant drops, over 4 cycles of outage"); out(f"v77_{name}_false_rows", r["ledger_rows"], "duty-ledger rows noted in the outage")
        out(f"v77_{name}_wrong_after_return", int(not r["right_one_cycle_after_return"]), "switch off the plan one cycle after it is back")

    async def cooling():
        h = House(no_cooling_circuit=True); await h.setup(); await h.cycle(2); h.put(MODE, "Cooling"); await h.cycle(4); a = h.get(MODE)
        h.put(MODE, "unavailable"); k = len(h.calls); await h.cycle(40); return a, [x for x in h.calls[k:] if x[0] == MODE]
    a, w = go(cooling()); print("   no_cooling_circuit: live return ->", a, "; unavailable: mode calls", w)
    out("v77_write_mode_calls_when_unavailable", len(w), "pump_mode.write_mode through its one production caller, select unavailable")


# ---- 78: a displace publish racing Off's restore -----------------------------------------------------------
async def _race(start_after, arm, gated=False, slow=3):
    """Off's restore and a step publish run together over an MQTT broker that takes `slow` loop turns per call."""
    h = House(heat_curve_displace_entity=None); h.entry.data.pop("heat_curve_displace_entity", None)
    await h.setup(); await h.cycle(2); inner = h.hass.services.async_call; c = h.c; topic = "mqtt:ecl110/displace/set"; held0 = h.get(topic)

    async def slow_call(domain, service, data=None, **kw):
        if domain == "mqtt":
            for _ in range(slow): await asyncio.sleep(0)
        return await inner(domain, service, data, **kw)
    h.hass.services.async_call = slow_call; real = heat_curve.publish_ecl110_topics
    if gated:
        async def topics(*a):
            return await real(*a) if heat_curve.MQTT_CONSUMER not in off_restore._RECORDS[h.entry].busy else False
        if arm: heat_curve.publish_ecl110_topics = topics
    try:
        async def pub():
            for _ in range(start_after): await asyncio.sleep(0)
            await c.async_publish_current_action(reason="step")
        jobs = [h.off()] + ([pub()] if arm else [])
        await asyncio.gather(*jobs)
    finally: heat_curve.publish_ecl110_topics = real
    first = h.get(topic)
    for m in range(40, 760, 30): await h.cycle(m, mode=None); await cm._async_hand_back(c)
    return held0, first, h.get(topic)


def race():
    span = range(0, 60)
    rows = {k: go(_race(k, True)) for k in span}; bad = [k for k, r in rows.items() if float(r[2]) != 0]
    print("   offsets stranded:", bad, "e.g.", rows[bad[0]] if bad else rows[0])
    out("v78_offsets_stranded", len(bad), f"of {len(span)} loop-turn offsets of a step publish against Off whose MQTT displace is still not 0 after 12 h of Off")
    out("v78_null_no_publish", int(float(go(_race(0, False))[2]) != 0), "Off alone")
    out("v78_gated", sum(float(go(_race(k, True, True))[2]) != 0 for k in span), "same offsets, the publish refused while the key's restore is in flight")


def window():
    for slow in (0, 1, 10):
        bad = [k for k in range(40) if float(go(_race(k, True, slow=slow))[2]) != 0]
        out(f"v78_stranded_broker_turns_{slow}", len(bad), "of 40 offsets: the window is the length of the restore's own two publishes")


if __name__ == "__main__":
    a, b = time.process_time(), time.thread_time(); rc = 0
    for g in sys.argv[1:] or ("names", "cases", "retry", "freq", "cool", "fault", "unavail", "supply", "race"):
        print("==", g)
        try: globals()[g]()
        except Exception as err:
            import traceback; traceback.print_exc(); rc = 1
    print(f"RESULT thread_factor={(time.process_time() - a) / max(time.thread_time() - b, 1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    sys.exit(rc)
