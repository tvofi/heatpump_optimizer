"""D16.M2, the persistent curve arm, the disinfection switch and the space circulation pump.
Metric: delivered values that differ from the oracle: entity baseline + displace inside the band, on the step; on only while
the cycle is asked and off only where this integration turned it on; the space pump on in every step that heats.
Key: the delivered call. Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/slow_writers.py
Expected: 0 violations. Baseline 9b111749. Machine: 4-core Linux container.
Hooks heatpump_optimizer.heat_curve:write_persistent, heatpump_optimizer.disinfection:DisinfectionSwitch.turn_on / .release,
heatpump_optimizer.circulation:command. Perturbation: --flip, the displace's sign turned in persistent_target -> up."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D16/s1")
from rig import *  # noqa: F401,F403
from heatpump_optimizer import heat_curve
if "--flip" in sys.argv:
    _p = heat_curve.persistent_target
    heat_curve.persistent_target = lambda b, d, *a: _p(b, -d, *a)
c0, t0 = time.process_time(), time.thread_time()
bad = n = 0


def note(name, got, want):
    global bad, n
    n += 1
    if got != want:
        bad += 1
        print("VIOLATION", name, "got", got, "want", want)


async def cycle(c, now):
    dt_util.freeze(now)
    await c._update_current_state()
    await c._apply_action()
    await c._async_step_tail()

for disp in (-3.0, -1.0, 0.0, 2.0, 4.0):
    for base in (22, 34, 35):
        c = coordinator("partial", switch="on", outdoor=8, plan_obj=plan("partial", steps=2), extra=dict(
            heat_curve_displace_entity="number.curve", heat_curve_target_kind="persistent", heat_curve_persistent_band_k=2.0,
            ecl110_displace_min=-5.0, ecl110_displace_max=5.0))
        c.hass.states.set("number.curve", FakeState(str(base), attributes={"min": 20, "max": 35, "step": 1}, unit="°C"))
        c._current_action["displace_value"] = disp
        asyncio.run(cycle(c, at(2)))
        got = [v for e, v in writes(c) if e == "number.curve"]
        want = min(35, max(20, base + max(-2, min(2, disp))))
        note(f"persistent {base}{disp:+}", got, [] if want == base else [int(want)])
for start, mode in (("off", "control"), ("on", "control"), ("off", "observe")):
    c = coordinator("dhw-only", switch="on", extra={"dhw_disinfection_switch_entity": "switch.dis", "dhw_disinfection_mode": mode})
    c.hass.states.set("switch.dis", FakeState(start))
    real = c.hass.services.async_call
    d = c._legionella.disinfect

    async def call(domain, service, data=None, **kw):
        out = await real(domain, service, data, **kw)
        if (data or {}).get("entity_id") == "switch.dis":
            c.hass.states.get("switch.dis").state = service[5:]
        return out
    d._service = call

    async def go():
        d.observed = start == "on"
        await d.turn_on(dhw_blocked=False)
        await d.turn_on(dhw_blocked=False)
        d._readings["switch.dis"] = (c.hass.states.get("switch.dis").state == "on", None)
        d.end_boost()
        await d.release(at(3)); await d.release(at(3))
    dt_util.freeze(at(2)); asyncio.run(go())
    note(f"disinfection {start} {mode}", [v for e, v in writes(c) if e == "switch.dis"], ["turn_on", "turn_off"] if (start, mode) == ("off", "control") else [])
for st in ("min-cold-tank", "partial", "full"):
    c = coordinator(st, switch="on", outdoor=8, plan_obj=plan(st, steps=2), extra={"space_circulation_pump_entity": "switch.circ"})
    c.hass.states.set("switch.circ", FakeState("off"))
    asyncio.run(cycle(c, at(2)))
    note(f"space pump {st}", [v for e, v in writes(c) if e == "switch.circ"][-1:], ["turn_on"])
print(f"RESULT slow_writer_violations={bad} of {n} cells")
footer(c0, t0)
