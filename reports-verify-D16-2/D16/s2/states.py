"""D16.M3/M4: each brief state on step k (minutes 15-30), the step before it booked idle; the ledger's checks.

Metric: per state, minutes of step k and the step after in which an entity differs from rig.wanted (the plan's arrays);
        the check's detail is every value sent in the scenario. `failed` counts red checks.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/states.py [--p1] [--no-upgrade]
Expected: failed=0 exact; --p1 (the arbiter's step selection one step late) moves it up.
Hooks: heatpump_optimizer.pump_arbiter:apply, :supply_tick, :switch_supply; off_restore arming (driven).
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; the upgrade state's store is written by the package of tag v11.3.5.
"""
import json, subprocess, sys, tempfile
from pathlib import Path
_here = str(Path(__file__).resolve().parent) if "__file__" in globals() else "dev/audit/rounds/round13/D16/s2"
sys.path.insert(0, _here)
from rig import *  # noqa: E402,F403
import harness as _h  # noqa: E402
from homeassistant.helpers import storage  # noqa: E402

LEGS = {"mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0}
PREV = "v11.3.5"


def new(states, unit, duty="control", **k):
    return seed_freq(Rig(states, unit=unit, tank=40, duty=duty, extra={**ALL, **LEGS}, phase=5, on="off", **k))


if "--write-store" in sys.argv:  # the previous release's process: idle, then five minutes of partial
    unit = sys.argv[-1]
    r = Rig(["idle", "partial", "partial", "idle"], unit=unit, tank=40, extra={**ALL, **LEGS}, phase=5, on="off")
    seed_freq(r).run(20)
    print("STORE" + json.dumps({"disk": storage._DISK, "versions": storage._VERSIONS, "entry": r.entry.entry_id,
                                "states": {e: r.hass.states.get(e).state for e in (SUP, MODE, DHW, SPACE, VALVE, FREQ, CIRC)}}))
    sys.exit(0)

if "--p1" in sys.argv:
    real = arb.plan_step_index
    arb.plan_step_index = lambda result, now: real(result, now - 15 * MIN)
c0, t0 = time.process_time(), time.thread_time()
R = _h.Results("D16-s2 states")
SLOTS = (SUP, MODE, DHW, SPACE)


def misses(r, seq, unit, lo, hi, only=SLOTS, want=None):
    p, bad, prev = r.coord._optimization_result, [], None
    for m, s in r.log:
        if lo <= m < hi:
            w = wanted(seq[m // 15], m // 15, m % 15, p.optimal_setpoints, None, unit, "fork")
            w.update((want or {}))
            started = m == 0 or s[SUP] == "on" and prev != "on"
            # A stopped pump takes no set-point, and one just started reports its own numbers for 45 s
            # (runs.SUPPLY_SETTLE_S): the first set-point write is owed within the minute after a start.
            bad += [(m, e, w.get(e), s[e]) for e in only
                    if not holds(w.get(e), s[e]) and (e == SUP or s[SUP] == "on" and not started)]
        prev = s[SUP]
    return bad


def sent(r, *ents):
    return [(int((t - T0) / MIN), e, v) for t, e, v, w in r.sent if not ents or e in ents]


for unit in ("flow", "indoor"):
    for state in KW:
        seq = ["idle", state, "partial" if state != "partial" else "full", "idle"]
        r = new(seq, unit).run(50)
        bad = misses(r, seq, unit, 0, 45)
        R.check(f"{unit}/{state}: steps k and k+1 hold the plan's row from their first settled minute", not bad, f"{bad[:3]} {sent(r)}")
        r = new(seq, unit)
        once(r, (MODE, SPACE, DHW), 15)
        r.run(30)
        late = [b for b in misses(r, seq, unit, 17, 30)]
        if state == "idle":
            continue  # nothing is owed to a stopped pump, so nothing is refused
        R.check(f"{unit}/{state}: a refused slot write lands within two minutes", not late, f"{late[:3]} {sent(r)}")
        if unit == "flow":
            # Entered from a step that runs the other duty: the mode is then the pass's own write, first refused once.
            seq = ["idle", "partial" if state in ("dhw-only", "both") else "dhw-only", state, state]
            for refuse in (True, False):
                r = new(seq, unit)
                if refuse:
                    once(r, (MODE, SPACE), 30)
                r.run(60)
                bad = misses(r, seq, unit, 32 if refuse else 30, 60)
                R.check(f"{unit}/{state}: entered from a running step, " + ("one write refused, the row lands within two minutes"
                        if refuse else "the row holds from the first minute"), not bad, f"{bad[:3]} {sent(r)}")
    # past the last step: both circuits allowed, the configured tank set-point
    r = new(["idle", "partial"], unit).run(40)
    end = r.log[-1][1]
    R.check(f"{unit}/baseline: past the plan's last step both circuits are allowed and the tank set-point is configured",
            end[MODE] == "Heating + DHW" and float(end[DHW]) == 50.0, f"{sent(r)}")
    # a reload five minutes into the step, on this release's store
    seq = ["idle", "partial", "partial", "idle"]
    r = new(seq, unit).run(20)
    n = Rig(seq, unit=unit, now=r.now + MIN, entry=r.entry, hass=r.hass, cycle_every=30, phase=9)
    n.set_plan(r.coord._optimization_result)
    seed_freq(n).run(40)
    log = [(m + 20, s) for m, s in n.log]
    n.log = log
    bad = misses(n, seq, unit, 20, 58)
    R.check(f"{unit}/restart: a reload inside the step keeps partial's row and the later steps", not bad, f"{bad[:3]} {sent(n)}")
    for duty in ("observe", "off"):
        r = new(seq, unit, duty=duty).run(50)
        R.check(f"{unit}/{duty}: no mode or set-point is written", not sent(r, MODE, DHW, SPACE)
                and not misses(r, seq, unit, 0, 50, only=(SUP,)), f"{sent(r)}")
    # the space set-point entity away across the boundary
    r = new(seq, unit)
    r.outage = lambda e, m: e == SPACE and 14 <= m < 19
    r.run(45)
    bad = misses(r, seq, unit, 20, 45)
    R.check(f"{unit}/unavailable: nothing sent while away, partial's row once back",
            not bad and not [s for s in sent(r, SPACE) if 14 <= s[0] < 19], f"{bad[:3]} {sent(r)}")
    # a space boost from minute 20 to 26 inside the step
    r = new(seq, unit)

    def press(rig, m, when):
        if when == "before" and m in (20, 26):
            boost.held_for(rig.coord).set("space", m == 20, rig.t0 + m * MIN, duration=timedelta(hours=1))
            rig.coord._cut_action(); rig.coord._overlay_boost()
    r.run(45, after=press)
    top = 63.0 if unit == "flow" else r.coord._opt_config.max_temp
    got = {m: float(s[SPACE]) for m, s in r.log}
    plan_after = misses(r, seq, unit, 27, 45)
    R.check(f"{unit}/boost-partial: the band's top from the boost's first minute, the plan's row again after it",
            all(got[m] == top for m in range(20, 26)) and not plan_after and got[27] < top, f"{[got[m] for m in range(18, 29)]} top={top}")
    # the disinfection hold on, minutes 20 to 26
    r = new(seq, unit)
    r.coord._thermal_params.dhw_legionella_enabled = True

    def hold(rig, m, when):
        if when == "before" and m in (20, 26):
            rig.coord._legionella.disinfect.memo = True if m == 20 else None
    r.run(45, after=hold)
    cyc = r.coord._thermal_params.dhw_cycle_temp
    on = [(s[MODE], float(s[DHW])) for m, s in r.log if 20 <= m < 26]
    R.check(f"{unit}/disinfection: the tank write reaches the cycle's temperature in a mode that heats the tank, then the plan's row",
            cyc is not None and set(on) == {("Heating + DHW", float(cyc))} and not misses(r, seq, unit, 27, 45), f"{on} cycle={cyc}")

if "--no-upgrade" not in sys.argv:
    with tempfile.TemporaryDirectory() as tmp:
        git = subprocess.run(["git", "archive", PREV, "custom_components", "tests"], capture_output=True)
        subprocess.run(["tar", "-x", "-C", tmp], input=git.stdout, check=True)
        for unit in ("flow", "indoor"):
            out = subprocess.run([sys.executable, str(Path(_here) / "states.py"), "--write-store", unit], capture_output=True, text=True,
                                 env={**os.environ, "D16_PKG": f"{tmp}/custom_components", "D16_TESTS": f"{tmp}/tests",
                                      "PYTHONPATH": f"{tmp}/tests/hastub"})
            line = [l for l in out.stdout.splitlines() if l.startswith("STORE")]
            if not line:
                R.check(f"{unit}/upgrade: the previous tag's store was written", False, out.stderr[-600:])
                continue
            doc = json.loads(line[0][5:])
            storage._DISK.update(doc["disk"]), storage._VERSIONS.update(doc["versions"])
            seq = ["idle", "partial", "partial", "idle"]
            entry = FakeEntry(data=None, entry_id=doc["entry"])
            seed = Rig(seq, unit=unit, tank=40, extra={**ALL, **LEGS})
            entry.data = seed.entry.data
            n = Rig(seq, unit=unit, now=T0 + 20 * MIN, entry=entry, hass=seed.hass, cycle_every=30, phase=9)
            for e, v in doc["states"].items():
                n.hass.states.get(e).state = v
            n.set_plan(plan(seq))
            seed_freq(n).run(38)
            n.log = [(m + 20, s) for m, s in n.log]
            bad = misses(n, seq, unit, 20, 58)
            R.check(f"{unit}/upgrade: on the store of {PREV} partial's row and the later steps", not bad and len(doc["disk"]) > 0,
                    f"{bad[:3]} stores={len(doc['disk'])} {sent(n)}")
print(f"RESULT checks={R.checks} count\nRESULT failed={R.failures} count")
tail_results(c0, t0)
