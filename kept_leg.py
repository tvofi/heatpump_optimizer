"""Reviewer's probe on the finder's rig: what the compressor is asked for while the pump is kept in a duty the plan's step does not ask for.

Each cell follows the production coordinator minute by minute. Printed: every frequency write with the mode the pump is in at that
minute and the step's own duty; RESULT lines: writes of the step's value made while the pump is in the other duty, the minutes such a
value stands while it still is, and the minutes the published recommendation shows it. The oracle is the plan's array and the mode
entity, nothing of the arbiter's. ``moving``: the clock advances a millisecond at each reading, as a real one does.
"""
import os, sys
from dataclasses import replace
sys.path.insert(0, os.getcwd() + "/dev/audit/rounds/round13/D16/s2")
from rig import *  # noqa: F401,F403
DUTY = {"partial": "Heating", "full": "Heating", "min-cold-tank": "Heating", "dhw-only": "DHW", "idle": None, "both": "both", "sweep": "Heating"}
KW["sweep"] = (3.0, 0)
REAL_NOW, REAL_UTC = dt_util.now, dt_util.utcnow


def clock(moving):
    n = itertools.count()
    dt_util.now = (lambda *a: REAL_NOW(*a) + timedelta(milliseconds=next(n) % 20000)) if moving else REAL_NOW
    dt_util.utcnow = (lambda: REAL_UTC() + timedelta(milliseconds=next(n) % 20000)) if moving else REAL_UTC


def cell(before, after, legs=None, at=8, minutes=45, every=60, cycle_duty=(), sweep=(), moving=False, name="", seen=None, **rig):
    extra = {"compressor_freq_entity": FREQ, "freq_control_mode": "control"}
    if seen is not None:
        extra["heat_pump_duty_entity"] = "sensor.duty"
    if legs is not None:
        extra |= {"mode_leg_heat_min_minutes": legs, "mode_leg_dhw_min_minutes": legs}
    clock(moving)
    r = Rig(before, unit="flow", tank=40, phase=at, cycle_every=every, extra=extra, **rig)
    c = r.coord
    duty_now = [None]

    def see():  # the actual-duty role follows the mode select, the charge it opens with begun ``seen`` minutes before
        word = {"DHW": "dhw", "Heating": "heating"}.get(r.hass.states.get(MODE).state, "idle")
        first = duty_now[0] is None
        old = r.hass.states.get("sensor.duty")
        new = FakeState(word, last_reported=datetime.now(timezone.utc))  # its age is read on the real clock
        new.last_changed = r.now - seen * MIN if first else r.now if word != duty_now[0] else old.last_changed
        duty_now[0] = word
        r.hass.states.set("sensor.duty", new)
    if seen is not None:
        r.put(MODE, "DHW")
        see()
    for hz in range(20, 101, 2):
        for _ in range(40):
            c._learned.observe_frequency(float(hz), hz / 20.0, 20.0, 100.0)
    hz_of = {s: c._learned.freq_map.recommend(sum(KW[s]), 20.0, 100.0) for s in KW}
    minute = lambda: int((r.now - T0).total_seconds() // 60)
    booked = lambda m: "sweep" if m in sweep else (before if m < at else after)[m // 15]
    if cycle_duty:
        real = c.arbiter_inputs
        c.arbiter_inputs = lambda: replace(real(), cycle_duty="dhw", disinfecting=True) if minute() in cycle_duty else real()
    if sweep:
        def swept(real):  # both builders of the action: a cycle's boost overlay makes it anew from the plan
            def over(*a):
                real(*a)
                if minute() in sweep:
                    c._current_action = {**(c._current_action or {}), "mode": "system_identification", "kind": "power_sweep", "power": 3.0, "dhw_power": 0.0, "heat_pump_on": True}
            return over
        c._cut_action, c._overlay_boost = swept(c._cut_action), swept(c._overlay_boost)
    rows, views = [], {}

    def hook(rig, m, when):
        if when == "before" and m == at:
            rig.set_plan(plan(after, T0))
        if when == "after" and seen is not None:
            see()
        if when == "after":
            views[m] = c._freq_view()["recommended_hz"]
    try:
        r.run(minutes, after=hook)
    finally:
        clock(False)
    log = dict(r.log)
    for t, e, v, _ in r.sent:
        m = int((t - T0).total_seconds() // 60)
        if e == FREQ:
            rows.append((m, float(v), log[m][MODE], booked(m)))
    single = ("Heating", "DHW")
    off = lambda m: DUTY[booked(m)] in single and log[m][MODE] in single and log[m][MODE] != DUTY[booked(m)]
    wrong = [x for x in rows if x[0] >= 5 and off(x[0]) and abs(x[1] - hz_of[x[3]]) < 1.0]
    stand = 0
    for m, v, mode, step in wrong:
        k = m
        while k < minutes and log[k][MODE] == mode and abs(float(log[k][FREQ]) - v) < 1.0:
            stand, k = stand + 1, k + 1
    shown = [m for m in views if m >= 5 and off(m) and views[m] and abs(views[m] - hz_of[booked(m)]) < 1.0]
    modes = [(m, s[MODE]) for m, s in r.log if m == 0 or log[m - 1][MODE] != s[MODE]]
    print(f"CELL {name}: mode {modes}; kept {sum(off(m) for m in log)} min\n     writes (minute, Hz, mode then, step then): {rows}")
    print(f"RESULT {name}: writes for a duty not served {len(wrong)}, minutes it stands {stand}, minutes the view shows it {len(shown)}")


def main():
    P, D = "partial", "dhw-only"
    A, B = ([P] * 4, [D, P, P, P]), ([D] * 4, [P, D, D, P])
    cell(*A, name="a charge kept over a heating step")
    cell(*A, every=5, at=3, name="a5 the same, a cycle every 5 min, the new plan at minute 3")
    cell(*A, legs=15, name="a15 the same, legs of 15 min")
    cell(*B, name="b heating kept over a hot-water step")
    cell(*B, every=2, name="b2 the same, a cycle every 2 min")
    cell([D, P, P, P], [D, P, P, P], every=5, cycle_duty=range(0, 30), name="c a disinfection held over a heating step")
    cell([P] * 4, [P] * 4, every=5, sweep=range(15, 40), name="d a sweep standing down for a cold tank")
    cell(["both"] * 4, ["both"] * 4, every=5, sweep=range(15, 40), name="d2 the same sweep over shared steps")
    cell(*A, moving=True, name="a on a moving clock")
    cell(*B, moving=True, every=2, name="b2 on a moving clock")
    cell([P] * 4, [P] * 4, legs=15, every=5, seen=1, name="o a restart inside a charge the actual-duty sensor shows")
    cell(*A, legs=0, name="null a: legs 0")
    cell(*B, legs=0, name="null b: legs 0")
    cell([P, D, P, D], [P, D, P, D], minutes=60, every=5, name="null e: steps long enough for every leg")
    cell([P, "both", P, "both"], [P, "both", P, "both"], minutes=60, every=5, name="null f: shared steps")
    cell(*A, duty="off", name="null g: duty control off")
    cell(*A, drop=("heat_pump_mode_entity",), name="null h: no mode select")
    cell(*A, transport="gchv", name="null i: no single duty offered")


if __name__ == "__main__":
    main()
