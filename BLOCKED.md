Question: the approved design's subdivided-step claim (note dr-nsub) does not hold on a small buffer. Should the metered step iterate k to a fixed point (bounded passes; the design's "Alternatives that lost" rejected this), or should the design be amended another way before P2 builds?

Seat: fixer-r11-owner-flow-meter-heat-p2, group R11-OWNER-FLOW-METER-HEAT-P2, base origin/main 11409a606b. Ruling of 38f909719a (keep today's ScaleProbe.reset rule) read and accepted; it is not the question here.

Refusing rule: dev/governance/roles/fixer.md step 17, "a group's architect note (`orchestrator.md` section 5) followed; a departure is raised, not made".

What the note states (design.md at 63bfcad54b, "Subdivided steps (note dr-nsub)"): k is constant over the second pass; at n_sub > 1 the deviation is second order, at most |k - 1| x ua x dt_hours / (2 x C_zone); "No iteration is added". Its evidence plan asks for a test that asserts the deviation under that bound.

What the tree measures: the bound counts only the zone store. A valved step on a small tank is subdivided by the tank's own stability ratio (n_sub 8 at 35 L, 26 at 10 L), and the tank's sub-step feedback is first order. With k < 1 the tank keeps the heat not drawn, warms, and later sub-steps draw more through min(T_buf, flow_set). The emitters then receive more than the meter read, up to +75.6 % at 10 L and +12.2 % at 35 L, against a stated bound of 0.6-1.5 %. With k > 1 the tank bound binds, and the shortfall lands in the ledger as the design's buffer-small row expects. At 300 L (n_sub 1) the error is 0.0000, as the note states.

Built so far (commit below this file, unverified, smoke-tested only): the keyword-only emitter factor on single_valve_rates, _valve_two_zone_delivery, lift_delivery and two_zone_lift; the emitter kWh ledger; and simulate_step's house keyword through valve_store.metered_step, exactly as the note's shape. Not built: the coordinator wiring, the house reader, (f), (g), the tests and the harnesses.

Evidence: command `PYTHONPATH=tests/hastub:custom_components python3 nsub_probe.py` on the commit below (probe text at the end of this file). Columns: buffer L, n_sub, metered over modelled, relative error of the interval emitter mean against metered, the note's bound, and the error after 3 fixed-point passes (k <- k x metered / delivered; probe only, not built):
```
vol n_sub f rel_err design_bound rel_err_iter3
RESULT 10 26 0.5 +0.7563 0.0146 +0.0000
RESULT 10 26 0.8 +0.2403 0.0058 +0.0019
RESULT 10 26 1.2 -0.1624 0.0058 -0.1581
RESULT 10 26 1.5 -0.3264 0.0146 -0.3325
RESULT 35 8 0.5 +0.1215 0.0146 +0.0000
RESULT 35 8 0.8 +0.1130 0.0058 +0.0000
RESULT 35 8 1.2 -0.1567 0.0058 -0.1455
RESULT 35 8 1.5 -0.3173 0.0146 -0.3279
RESULT 100 3 0.5 +0.0097 0.0146 +0.0000
RESULT 100 3 0.8 +0.0039 0.0058 +0.0000
RESULT 100 3 1.2 -0.0039 0.0058 -0.0000
RESULT 100 3 1.5 -0.0096 0.0146 -0.0000
RESULT 300 1 0.5 +0.0000 0.0146 +0.0000
RESULT 300 1 0.8 +0.0000 0.0058 +0.0000
RESULT 300 1 1.2 +0.0000 0.0058 +0.0000
RESULT 300 1 1.5 +0.0000 0.0146 +0.0000
```

Null control: at 300 L every row reads +0.0000 for both arms, so the probe does not invent the error; it appears only where n_sub > 1.

Options for the ruling:
(a) Iterate k in valve_store.metered_step to a fixed point, at most N passes (3 close k < 1 to 0.0000 at 10-100 L, as the last column shows). The cost is up to N extra step passes per metered interval, and only on the two interval learners' replays. This reverses the note's "Iterate k to a fixed point at n_sub > 1" alternative, so the design needs an amendment.
(b) Keep the single pass and restate the pin as the measured error, with no bound claimed. The emitters then over-deliver on small tanks, contrary to the note's "the interval mean then equals the metered kW unless the tank bound binds".
(c) Leave the step unforced when n_sub > 1 (flagged like the modelled-zero case). Exact where applied, but a small tank gets no metered evidence.

Probe text:
```python
"""dr-nsub probe: metered emitter mean vs metered kW on subdivided valved steps."""
from heatpump_optimizer import thermal_model as tm
from heatpump_optimizer.valve_store import valve_ua
DT = 0.25
def run(vol, f, iterate=0):
    p = tm.ThermalParameters(mixing_valve_mode='manual', buffer_tank_volume=vol)
    m = tm.ThermalModel(p)
    s = tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0, buffer_tank_temperature=45.0)
    n = m._substeps_and_loss(0.0, 0.0, DT)[0]
    m.simulate_step(s, 1.0, 0.0); base = m._step_emitter_kwh / DT
    house = base * f
    m.simulate_step(s, 1.0, 0.0, house_heat_kw=house)
    got = m._step_emitter_kwh / DT
    k = house / base
    for _ in range(iterate):  # fixed-point variant, probe only
        if got <= 0: break
        k *= house / got
        m._emitter_factor = k
        m.simulate_step(s, 1.0, 0.0); m._emitter_factor = 1.0
        got = m._step_emitter_kwh / DT
    bound = abs(house / base - 1) * valve_ua(p) * DT / (2 * p.slab_thermal_mass)
    return n, got / house - 1, bound
print("vol n_sub f rel_err design_bound rel_err_iter3")
for vol in (10, 35, 100, 300):
    for f in (0.5, 0.8, 1.2, 1.5):
        n, e, b = run(vol, f); _, e3, _ = run(vol, f, 3)
        print(f"RESULT {vol} {n} {f} {e:+.4f} {b:.4f} {e3:+.4f}")
```
