"""What the 30-minute look-back (RECOVERY_S) is worth: a water model of its own beside the D7-s2 rig.
A buffer of V litres, the supply = buffer + heat / flow (5 K at full heat) behind a 3-minute loop; a defrost takes half the nominal heat from the water for
6 minutes, and the pump climbs back to full heat over RAMP minutes. Defrosts come every EVERY minutes, give or take 5 (seeded), so they fall anywhere in a cycle.
METRIC: learned charging offset and supply-over-curve figure, each less the same house's without a defrost [K]; asks let through.
NULL: every=0. PERTURBATION: look=<minutes>; nosensor: the same defrosts, no defrost reading.
COMMAND: PYTHONPATH=tests/hastub python3 water.py <litres> <every> <interval> <ramp> [look=<minutes>] [nosensor] [direct] [ask]
direct: no buffer and the COP priced at the learned supply; ask: the heat curve's own question is put as the kind that reads one instant (the repair)."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M, numpy as np
from heatpump_optimizer import defrost as D
V, every, step, ramp = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) // 30, float(sys.argv[4])
look = [a for a in sys.argv if a.startswith("look=")]; blind, direct, ask = (k in sys.argv for k in ("nosensor", "direct", "ask"))
if look and hasattr(D, "RECOVERY_S"): D.RECOVERY_S = 60. * float(look[0][5:])
cfg = {"heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_thermal_power_entity": "sensor.heat", "buffer_tank_volume": V}
if direct: cfg |= {"buffer_tank_temp_entity": None, "buffer_tank_volume": 0.0, "flow_curve_cop_enabled": True}
if blind: cfg["heat_pump_defrost_entity"] = None


def run(every, n=240):
    r = M.Rig(out=-6., optimization_interval=30. * step, **cfg); rng = np.random.default_rng(1)
    on = np.zeros(30 * n + 60, bool); t = 20
    while every and t < 30 * n: on[t:t + 6] = True; t += every + int(rng.integers(-5, 6))
    w = {"b": 33., "s": 38., "since": 999.}; put = r.put

    def p(t):
        put(t); s = r.co.hass.states
        s.set("sensor.supply", M.FakeState(f"{w['s']:.2f}", last_updated=t, unit="°C")); s.set("sensor.buffer", M.FakeState(f"{w['b']:.2f}", last_updated=t, unit="°C"))
    r.put = p; asks = {}; k = [0., 0.]; C = V * 4.19 / 3600; M.ASKS.clear()
    for i in range(n):
        if i % step == 0:
            M.ASKS.clear(); r.cycle()
            for _, kind, why in M.ASKS: c = asks.setdefault(kind, [0, 0]); c[0] += why is None; c[1] += 1
        seg = on[30 * i:30 * i + 30]; ev = []; m = 0
        while m < 30:
            if seg[m]:
                e = m
                while e < 30 and seg[e]: e += 1
                ev.append(("defrost", m, e)); m = e
            m += 1
        if r.flags["defrost"] == "on" and not seg[0]: ev.insert(0, ("defrost", 30, 0))  # ended on the boundary
        kw = r.hold(); r.interval(kw, ev); k[0] += r.heat; k[1] += r.mean
        q = kw * float(r.truth.compute_cop(-6., humidity=90.))
        for m in range(30):
            w["since"] = 0. if seg[m] else w["since"] + 1
            h = -.5 * q if seg[m] else q * (min(1., w["since"] / ramp) if ramp else 1.)
            w["b"] += (h - q * (w["b"] - 25.) / 8.) / 60 / C
            w["s"] += (w["b"] + 5. * h / q - w["s"]) / 3.
    f = r.co._learned.flow_bias; c = f.charge_space.samples
    return float(np.median(c)) if c else float("nan"), len(c), f.bias_k, f.samples, asks, float(r.co._thermal_model.compute_cop(-6., humidity=90.)), k[0] / k[1]


if ask:
    real = M.C.HeatPumpOptimizerCoordinator._learning_frozen; F = M.C.learning_freeze.Sample

    def asked(self, *k, **kw):
        if kw.get("sample") is F.SPACE_HEAT and "fold_flow_lift" in {sys._getframe(i).f_code.co_name for i in (1, 2, 3)}: kw["sample"] = F.STORE
        return real(self, *k, **kw)
    M.C.HeatPumpOptimizerCoordinator._learning_frozen = asked
if blind: M.C.HeatPumpOptimizerCoordinator._on_defrost_event = lambda *_: None  # no entity, no listener
M.watch(); a = run(every); z = run(0)
print(f"WATER {V:3.0f} l, defrost every {every:3d}, interval {30*step:3d}, ramp {ramp:2.0f}, {look[0] if look else 'as built'}{', no defrost sensor' if blind else ''}{', direct' if direct else ''}{', repaired' if ask else ''}: charging offset {a[0]:.2f} ({a[0]-z[0]:+.2f} K, {a[1]} kept); over the curve {a[2]:.2f} ({a[2]-z[2]:+.2f} K, {a[3]} of {z[3]}); planned COP {a[5]:.3f} (metered {a[6]:.3f}; no defrost {z[5]:.3f}, {z[6]:.3f}); let through", {k: f"{v[0]}/{v[1]}" for k, v in a[4].items() if k in ("store", "ceiling", "metered_space_heat")})
