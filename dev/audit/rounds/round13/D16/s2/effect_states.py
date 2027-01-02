"""D16.M4: the pump's drawn energy and started runs in each of the 14 brief states, six hours each, on effect.py's plant.

Metric: per state, |drawn - booked| space energy past a run's first 30 minutes over the booked energy (`gap`), starts
        less the booked runs, and booked hot-water steps with no charge drawn (`dead`; the tank starts under its start
        temperature). boost-partial, baseline and the duty modes have no booked kW to hold: their row is printed as the
        energy drawn against the fault-free `partial` run.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/effect_states.py [--open-loop | --p1]
Expected: as REPORT.md (exact); --open-loop (no power feedback) moves gap_worst up.
Hooks: heatpump_optimizer.pump_arbiter:_feedback, :_flow_target, :_dhw_gate_c, :_disinfecting (driven through :apply).
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux cloud container. A synthetic plant, not one install.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cells as c  # noqa: E402
from rig import *  # noqa: E402,F403

N = 24
HERE = c.HERE


def one(state):
    row = state if state in KW else "partial"
    seq = ["idle"] + [row] * N + ["idle"]
    if state == "idle":
        seq = ["partial"] * 8 + ["idle"] * N + ["idle"]
    if state == "baseline":
        seq = ["idle"] + ["partial"] * 8
    if state in ("dhw-only", "both"):
        seq = ["idle"] + ([row] * 3 + ["idle"] * 3) * 4 + ["idle"]
    extra = {**c.BASE, "space_setpoint_power_feedback": "--open-loop" not in sys.argv}
    kw = dict(unit="flow", tank=40, inlet=26, phase=5, on="off", extra=extra, duty=state if state in ("observe", "off") else "control")
    minutes = 15 * (N + 2) - 1
    r = c.R(seq, **kw)
    r.pump.ret, r.pump.tank = 26.0, 40.0 if state in ("dhw-only", "both", "disinfection") else 48.0
    r.coord._thermal_params.min_electrical_power, r.coord._thermal_params.max_electrical_power = F, P
    drawn = []

    def watch(rig):
        real = rig.pump.step.__func__
        def step(rr):
            real(rig.pump, rr)
            u, s, d = rig.pump.trace[-1]
            drawn.append((u, s, d, rig.pump.tank))
        rig.pump.step = step
    watch(r)

    async def hook(m):
        if state in ("dhw-only", "both") and m % 15 == 14 and seq[m // 15] == "idle":
            r.pump.tank = 40.0  # a draw-off between the charges: the tank is under its start temperature again
        if state == "boost-partial" and m in (120, 180):
            boost.held_for(r.coord).set("space", m == 120, r.now, duration=timedelta(hours=1))
            await r.coord.async_apply_held()
        if state == "unavailable" and m in (120, 180):
            r.away(SPACE, m == 120)
    r.hook = hook
    if state == "disinfection":
        g, act = r.coord._legionella, r.coord._legionella._action
        r.coord._thermal_params.dhw_legionella_enabled = True
        g._action = lambda: {**act(), **({"dhw_reason": c.MODS["legionella"].REASON_LEGIONELLA} if 120 <= c.NOW[0] < 240 else {})}
    seed_freq(r)
    if state in ("restart", "upgrade"):
        r.run(120)
        if state == "upgrade":
            c.storage._DISK.clear(), c.storage._VERSIONS.clear()
            doc = c.json.loads((HERE / "upgrade_store.json").read_text())
            c.storage._DISK.update({k.replace(doc["entry"], r.entry.entry_id): v.replace(doc["entry"], r.entry.entry_id) for k, v in doc["disk"].items()})
            c.storage._VERSIONS.update({k.replace(doc["entry"], r.entry.entry_id): v for k, v in doc["versions"].items()})
        pump, first = r.pump, r
        del pump.step
        n = c.R(seq, unit="flow", now=T0 + 120 * MIN, entry=first.entry, hass=first.hass, phase=5, pump=pump)
        n.topics, n.shift = first.topics, 120
        n.set_plan(first.coord._optimization_result)
        n.coord._thermal_params.min_electrical_power, n.coord._thermal_params.max_electrical_power = F, P
        watch(n)
        seed_freq(n).run(minutes - 120)
        r = n
    else:
        r.run(minutes)
    booked = got = 0.0
    age, runs, starts0, dead, steps = 0, 0, 0, 0, 0
    for m, (u, s, d, tank) in enumerate(drawn):
        k = m // 15
        sp, hw = KW[seq[k]] if k < len(seq) else (0, 0)
        age = age + 1 if sp and not hw else 0
        if m % 15 == 0 and sp + hw and (k == 0 or not sum(KW[seq[k - 1]])):
            runs += 1
        if age > 30:
            booked, got = booked + sp / 60, got + (u if d == "space" else 0)
        if hw and m % 15 == 14:
            steps += 1
            dead += not any(x[2] == "dhw" for x in drawn[m - 14:m + 1])
    shared = [sum(u for u, s, d, t in drawn[15 * k:15 * k + 15] if d == "space") for k, x in enumerate(seq) if x == "both"]
    house_off = sum(u for m, (u, s, d, t) in enumerate(drawn) if d == "space" and m // 15 < len(seq) and not KW[seq[m // 15]][0])
    return dict(state=state, booked=booked, got=got, runs=runs, starts=drawn[-1][1], dead=dead, steps=steps, kwh=sum(x[0] for x in drawn),
                tank=max(x[3] for x in drawn), shared=shared, house_off=house_off if state not in ("observe", "off", "baseline") else 0.0)


if __name__ == "__main__":
    c0, t0 = time.process_time(), time.thread_time()
    if "--p1" in sys.argv:
        _real = arb.plan_step_index
        arb.plan_step_index = lambda result, now: _real(result, now - 15 * MIN)
    with ProcessPoolExecutor(3) as ex:
        out = list(ex.map(one, c.STATES))
    held = [o for o in out if o["booked"] and o["state"] not in ("boost-partial", "observe", "off", "disinfection", "baseline")]
    for o in out:
        gap = f"{abs(o['got'] - o['booked']) / o['booked']:.3f}" if o["booked"] else "-"
        print(f"CELL state={o['state']} booked={o['booked']:.2f} drawn={o['got']:.2f} gap={gap} runs={o['runs']} starts={o['starts']} "
              f"dead={o['dead']}/{o['steps']} total_kwh={o['kwh']:.2f} tank_max={o['tank']:.1f} house_kwh_on_steps_without={o['house_off']:.3f}")
    b = next(o["shared"] for o in out if o["state"] == "both")
    print(f"RESULT both_space_kwh={sum(b):.2f} kWh over {len(b)} steps booking {KW['both'][0] / 4 * len(b):.2f}")
    gaps = sorted(abs(o["got"] - o["booked"]) / o["booked"] for o in held)
    print(f"RESULT gap_worst={gaps[-1]:.3f} ratio\nRESULT gap_mean={sum(gaps) / len(gaps):.3f} ratio\nRESULT gap_cells={len(gaps)} count")
    print(f"RESULT extra_starts={sum(o['starts'] - o['runs'] for o in held)} count\nRESULT dead_steps={sum(o['dead'] for o in out)} count")
    print(f"RESULT house_kwh_on_steps_without={sum(o['house_off'] for o in out):.3f} kWh")
    tail_results(c0, t0)
