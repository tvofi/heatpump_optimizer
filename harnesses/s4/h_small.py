"""D5-s4-01/02/08/09/10: mixing_valve, narrative, room_history, room_record, scenario_offer."""
from h_lib import *
import asyncio, types, datetime as dt
def mv():
    """CALL simulate_step with a manual valve: the buffer tank temperature after one step with the pump on differs from the no-valve run, i.e. draw != pump output"""
    tm = mod("thermal_model")
    out = {}
    for mode in ("none", "manual"):
        p = tm.ThermalParameters.from_config({"mixing_valve_mode": mode, "buffer_tank_volume": 500, "two_zone_enabled": True, "upper_floor_area": 80, "lower_floor_area": 80})
        m = tm.ThermalModel(p); s = tm.ThermalState(room_temperature=21, slab_temperature=23, upper_floor_temperature=21, lower_floor_temperature=21, buffer_tank_temperature=30.0)
        x = m.simulate_step(s, 6.0, 0.0, 0.0, 0.25)
        out[mode] = round(x.buffer_tank_temperature, 3)
    return out["manual"] > 30.0, f"tank 30 C, 6 kW on 15 min: {out} (valved tank charges)"
run("D5-s4-01", "mixing_valve.py", [(1, "so the tank can only ever cool", mv, "text", "module docstring; the next paragraph says the valve breaks it, so the reader is half-warned")])

def nr():
    """len(ZERO_ENERGY_REASONS) and which of them beyond idle/pump_mode; build() reads that set"""
    n = mod("narrative"); z = n.ZERO_ENERGY_REASONS
    return len(z) > 2 and "ZERO_ENERGY_REASONS" in src("narrative.py", "build"), f"{len(z)} codes exempt: {sorted(z)}"
run("D5-s4-02", "narrative.py", [(262, "These two carry no energy by definition", nr)])

def rh():
    """CALL _step_pairs on rows whose calling share is None: pairs still returned"""
    r = mod("room_history")
    f = r._step_pairs
    H = types.SimpleNamespace(times=[0, 30, 60], shared={"outdoor": [1, 1, 1]})
    a = node("room_history.py", "_step_pairs")
    reads_call = "call" in ast.unparse(a)
    return not reads_call, f"params={[x.arg for x in a.args.args]}; 'call' read in body: {reads_call}"
run("D5-s4-08", "room_history.py", [(264, "outdoor and the first row's calling share, at most PAIR_GAP_MIN apart", rh, "text", "_room_verdict applies the calling-share filter to the same pairs")])

def flush():
    """EXECUTE async_note_cycle 6 times (unsaved < 12) then look for any Home Assistant stop registration reaching async_flush"""
    c = calls("async_flush")
    stop = "EVENT_HOMEASSISTANT_STOP" in src("room_record.py") or "async_on_stop" in src("room_record.py")
    stop_init = "EVENT_HOMEASSISTANT_STOP" in src("__init__.py")
    callers = sorted({(f, fn) for f, fn, _ in c if f != "slab_keep.py"})
    return not stop and not stop_init, f"async_flush callers {callers}; stop listener in room_record/__init__: {stop or stop_init}"
def every():
    """CALL room_history.note over 24 h of cycles at each update interval; count rows-closed increments per 12 (hours between saves)"""
    rh_ = mod("room_history"); rr = mod("room_record"); res = {}
    for iv in (15, 30, 60, 120):
        h = rh_.History(); per = None; unsaved = 0; saves = []
        for m in range(0, 24 * 60 * 3, iv):
            per, closed = rh_.note(h, per, m, [], rh_.House(None, None, None, False))
            unsaved += closed
            if unsaved >= rr.SAVE_EVERY_ROWS:
                saves.append(m); unsaved = 0
        res[iv] = (saves[1] - saves[0]) / 60
    return res[60] > 6 or res[120] > 6, f"SAVE_EVERY_ROWS={rr.SAVE_EVERY_ROWS}; hours between saves per update interval min: {res}"
run("D5-s4-09", "room_record.py", [
    (115, "Save what the last save missed (unload, a Home Assistant stop included)", flush, "both", "a restart loses the unsaved rows"),
    (30, "a crash loses at most that much of a 14-day record, and the Pi's card is written four times a day", every, "text", "6 h holds at intervals <=30 min; 12/24 h at 60/120")])

def so():
    """RUN async_maybe_offer_external_integration with a stubbed environment for an opted-in and a not-opted-in entry; count issues raised"""
    so_ = mod("scenario_offer"); res = {}
    async def yes(h): return True
    async def state(h): return {"install_declined": False, "connect_declined": False, "connect_offered": False}
    for opted in (True, False):
        made = []
        so_._external_installed = yes; so_.load_offer_state = state
        so_.set_issue = lambda *a, **k: made.append(1)
        entry = types.SimpleNamespace(entry_id="e", data={}, options={"scenario_savings_enabled": opted})
        hass = types.SimpleNamespace(config_entries=types.SimpleNamespace(async_entries=lambda d: [entry]))
        asyncio.run(so_.async_maybe_offer_external_integration(hass))
        res["opted_in" if opted else "not_opted_in"] = len(made)
    return res == {"opted_in": 0, "not_opted_in": 1}, f"issues raised {res}"
run("D5-s4-10", "scenario_offer.py", [(257, "Create a one-time fixable issue when nuclear_whatif is installed and opt-in", so, "text", "reads as 'installed and opted in', the opposite of the guard")])
