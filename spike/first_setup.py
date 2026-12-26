"""The first set-up's 11 answers: what chosen sensors propose, what an untouched or contradicting submit does, and the building rule."""
import asyncio, itertools, json, sys
from types import SimpleNamespace as NS
from unittest import mock
from heatpump_optimizer import config_flow as F, const as C, presets, quick_setup as Q, setup_check as sc
from heatpump_optimizer.thermal_model import ThermalParameters
run = asyncio.run
SENSORS = {C.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.down", C.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer", C.CONF_DHW_TEMP_ENTITY: "sensor.tank"}


def page(data, device=None):
    flow = F.HeatPumpOptimizerConfigFlow(); flow.hass = NS(); flow._data = dict(data); seen = []
    flow.async_show_form = lambda **k: k
    async def menu(user_input=None): return {"step_id": "finish_setup"}
    flow.async_step_finish_setup = menu
    flow._device_prefill_form = lambda schema, notes, errors: {"step_id": "device_prefill"}
    shown = run(flow.async_step_quick_setup()); assert shown["step_id"] == "device_prefill", shown
    if device: flow._data.update(device)                             # what the device page keeps
    return flow, run(flow.async_step_device_prefill({}))             # the page left empty: a decline


def values(form):
    out = {}
    for m in form["data_schema"].schema:
        d = m.default() if callable(getattr(m, "default", None)) else getattr(m, "default", None)
        sv = (getattr(m, "description", None) or {}).get("suggested_value")
        out[str(getattr(m, "schema", m))] = sv if sv is not None else d
    return out


if __name__ == "__main__":
    print("chosen before the page -> toggles shown on; what an untouched submit stores")
    for n in range(4):
        for keys in itertools.combinations(SENSORS, n):
            flow, form = page({k: SENSORS[k] for k in keys}); assert form["step_id"] == "quick_setup"
            shown = values(form); before = dict(flow._data); on = [f for f in Q.FIELD_QUESTIONS if shown[f]]
            post = {k: v for k, v in shown.items() if isinstance(v, (bool, str, int, float)) and v != ""}
            done = run(flow.async_step_quick_setup(post)); assert done["step_id"] == "finish_setup", done
            p = ThermalParameters.from_config(flow._data)
            print(f"  {[k.replace('_temp_entity', '') for k in keys] or 'nothing'} -> {on}; two zones {p.two_zone_enabled}, buffer {p.buffer_tank_volume:.0f} l, hot water {p.dhw_enabled}; written before the submit: {sorted(set(before) - set(keys)) or 'nothing'}")
    flow, form = page({}, device={C.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.b"}); print("found by the device page only: buffer toggle", values(form)["buffer_tank"])
    base = values(page({})[1]); clean = {k: v for k, v in base.items() if isinstance(v, (bool, str, int, float)) and v != ""}
    flow, _ = page({}); post = {**clean, C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.w"}; again = run(flow.async_step_quick_setup(post)); v = values(again)
    print("wood probe picked on the page, both answers no: page returns", again["step_id"], "with furnace", v["wood_furnace"], "tank", v["wood_buffer_tank"], "| stored so far", sorted(flow._data) or "nothing")
    last = run(flow.async_step_quick_setup(post)); print("  the same submit again is accepted:", last["step_id"], "furnace", flow._data[C.CONF_WOOD_FURNACE_ENABLED])
    flow, form = page({C.CONF_DHW_TEMP_ENTITY: "sensor.t"}); last = run(flow.async_step_quick_setup({**clean, "dhw_tank": False})); print("the user turns a proposal off: accepted at once:", last["step_id"], "hot water", flow._data[C.CONF_DHW_ENABLED])
    flow, form = page({}); assert {f: values(form)[f] for f in Q.FIELD_QUESTIONS} == Q.SHIPPED_ANSWERS; print("null: no sensor chosen, the shipped answers, as today")

    print("\nthe building answers and the heat loss they give")
    base_w = {}
    for era in presets.ERAS:
        got = {(s, f): presets.derive(presets.BuildingPreset(structure=s, era=era, foundation=f, heated_area_m2=140))["house_heat_loss_coefficient"] for s in presets.STRUCTURES for f in presets.FOUNDATIONS}
        per_f = {f: {got[s, f] for s in presets.STRUCTURES} for f in presets.FOUNDATIONS}; base_w[era] = got[presets.STRUCTURES[0], "none"]
        assert all(len(v) == 1 for v in per_f.values()); print(f"  {era}: " + ", ".join(f"{f} {1000 * min(v):.0f} W/K" for f, v in per_f.items()))
    print("  the structure answer changes it nowhere; one area error of factor k changes it by k")
    lo, hi = C.HOUSE_HEAT_LOSS_SCALE_MIN, C.HOUSE_HEAT_LOSS_SCALE_MAX
    def ask(true, entered): return not lo < true / entered < hi
    print(f"  rule: the settled correction stands at the learner's own end, {lo} or {hi}")
    spread = [(1.55, "pre_1960 at 1.5 x typical (#2816)", 1.5 * base_w["pre_1960"], base_w["pre_1960"])] + [(0, f"{old} answered by its year, renovated to {new}", base_w[new], base_w[old]) for i, old in enumerate(presets.ERAS[:4]) for new in presets.ERAS[i + 1:4]]
    print("  right answers questioned:", [n for _, n, t, e in spread if ask(t, e)] or "none", "| at 'more than twice off' instead:", [n for _, n, t, e in spread if not .5 < t / e < 2])
    for k in (1.5, 2, 3, 4, 10): print(f"  area entered {k} times too small / too large, house typical: asked {ask(k, 1)} / {ask(1 / k, 1)}")
    print("  era alone wrong, typical house: asked in", sum(ask(base_w[a], base_w[b]) for a in presets.ERAS for b in presets.ERAS if a != b), "of 20")
    import numpy as np
    print("\na wrong structure answer and the learned loss (true house: 0.112 kW/K, 10.5 kWh/K; heat in steps of the hour, ten cold days; the refit's own sum)")
    for wrong in (.4, 1., 2.5):
        r = np.random.default_rng(0); U, C_, T, dt = .112, 10.5, 21., .25; num = den = numo = deno = 0.
        for i in range(960):
            o = -2 + 4 * np.sin(i * dt * np.pi / 12); q = 6. if (i // 4) % 24 < 11 + r.integers(-1, 2) + 1.2 * (21 - T) * 4 else 0.
            true = T + dt * (q - U * (T - o)) / C_; model = T + dt * (q - U * (T - o)) / (C_ * wrong); e = true - model
            num -= e * C_ * wrong; den += (T - o) * dt
            if q == 0: numo -= e * C_ * wrong; deno += (T - o) * dt
            T = true
        print(f"  mass answered {wrong} x: learned loss {1 + num / den / U:.2f} x over all hours, {1 + numo / deno / U:.2f} x over hours without heat")
