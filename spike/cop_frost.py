"""The reviewer's rig (rv/cop_frost.py of the second review) with the interval as a fourth argument and a heat meter read at the instant.
A 6-minute defrost every <every> half hours, ended before the read. 200 half hours.
METRIC: the COP the model plans with at the end over the COP the house's own counters measured (1 is right); asks let through.
HOUSES: counters (heat and electricity in kWh), meter (kW, the last half hour's mean), instant (kW at the read: none of the defrost is in it),
 recover (the same, half the heat just after a defrost, all of it 15 minutes later).
NULL: every=0. PERTURBATION (prototype): look=<minutes> puts the metered kind back among those that look back, and that far.
COMMAND: PYTHONPATH=tests/hastub python3 cop_frost.py <house> <outdoor C> <every> [minutes an interval: 30] [look=<minutes>]"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M
from heatpump_optimizer import learning_freeze as F, defrost as D
cfg, out, every = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
step = int(sys.argv[4]) // 30 if len(sys.argv) > 4 else 1
look = [a for a in sys.argv if a.startswith("look=")]
if look: D.RECOVERY_S = 60.0 * float(look[0][5:]); F._INSTANT_KINDS = F._INSTANT_KINDS | {F.Sample.METERED_SPACE_HEAT}
C = {"heat_pump_heat_energy_entity": "sensor.kwh", "heat_pump_energy_entity": "sensor.el"} if cfg == "counters" else {"heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_thermal_power_entity": "sensor.heat"}
r = M.Rig(out=out, optimization_interval=30.0 * step, **C); k = [1000., 500.]; put = r.put; shown = None
def p(t):
    real = r.heat
    if shown is not None: r.heat = shown
    put(t); r.heat = real; s = r.co.hass.states
    for e, v in (("sensor.kwh", k[0]), ("sensor.el", k[1])): s.set(e, M.FakeState(f"{v:.3f}", last_updated=t, unit="kWh", attributes={"device_class": "energy", "state_class": "total_increasing", "unit_of_measurement": "kWh"}))
    s.get("select.mode").last_changed = M.START - M.timedelta(days=2)
r.put = p; M.watch(); asks = {}
for i in range(200):
    if i % step == 0:
        M.ASKS.clear(); r.cycle()
        for _, kind, why in M.ASKS: n = asks.setdefault(kind, [0, 0]); n[0] += why is None; n[1] += 1
    hit = bool(every and i % every == every - 1); a = 8 + (i * 7) % 12; kw = r.hold()
    r.interval(kw, [("defrost", a, a + 6)] if hit else []); k[0] += r.heat * .5; k[1] += r.mean * .5
    if cfg in ("instant", "recover"):
        shown = kw * float(r.truth.compute_cop(out, humidity=90.)) * (min(1., .5 + .5 * (24 - a) / 15) if hit and cfg == "recover" else 1.)
L = r.co._learned; real = (k[0] - 1000) / (k[1] - 500); got = r.co._thermal_model.compute_cop(out, humidity=90.)
print(f"COPFROST {cfg:8s} {out:+.0f} C, {30 * step:3d} min, defrost every {every * 30:3d}{' ' + look[0] if look else ''}: COP folds {L.cop_samples:3d} of {200 // step}, counted {real:.3f}, planned {got:.3f}, ratio {got / real:.3f}; house folds {L.house_heat_loss_samples} scale {L.house_heat_loss_scale:.3f}; let through", {n: f"{asks[n][0]}/{asks[n][1]}" for n in ("metered_space_heat", "store", "ceiling") if n in asks})
