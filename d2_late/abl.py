"""python abl.py TREE PART: take one part of the combi work out of a copied tree, or put one measured variant in. Every text must be there once."""
import sys
tree, part = sys.argv[1:3]
C = tree + "/custom_components/heatpump_optimizer/"
OPT, PLAN, MODEL, CHARGES, ZONES = (C + n + ".py" for n in ("optimizer", "dhw_planner", "thermal_model", "dhw_charges", "zone_solver"))
LATE_OFF = (OPT, "        shipped = _late_arm(self, h, planner, dhw_draw_rates, arm_through, shipped, p_max)\n", "")
ONE_PRICE = (OPT, "    return float(plan.objective_value) + float(plan.dhw_breach_cost) - opt.config.comfort_weight * less\n",
             "    return float(plan.objective_value) + float(plan.dhw_breach_cost)\n")


def warm(square, line):
    """One price of a kelvin over the maximum in every house, piping or not, and one judgement with it."""
    return [(OPT, "_WARM, _WARM_PIPED_THROUGH = (10.0, 1.0), (5.0, 0.0)", f"_WARM, _WARM_PIPED_THROUGH = ({square}, {line}), ({square}, {line})"),
            (OPT, "            + row_sums(overshoot ** 2) * 10.0\n", f"            + row_sums(overshoot ** 2) * {square}\n"),
            (OPT, "            + row_sums(overshoot) * _COMFORT_FLOOR_L1\n", f"            + row_sums(overshoot) * {line} * _COMFORT_FLOOR_L1\n"), ONE_PRICE]


def leak(share):
    """The hot-water planner's store loses to the rooms what the walk says it does: how much more they draw per kelvin of store, in its loss.
    ``share``: the whole draw; over the steps heating stands still in, where it replaces no heat bought; or less what it saves of the
    heat the rooms still buy, at the step's price against the day's."""
    weigh = {"whole": "", "idle": " * float(np.mean(beside(schedule) < 1e-3))",
             "price": " * float(np.mean(1.0 - np.clip(np.where(beside(schedule) > 1e-3, h.prices / max(float(np.mean(h.prices)), 1e-6), 0.0), 0.0, 1.0)))"}[share]
    return [
        LATE_OFF,
        (MODEL, "def dhw_store_of(p: ThermalParameters) -> DhwStore:\n", "_EMITTERS_UA = [0.0]\n\n\ndef dhw_store_of(p: ThermalParameters) -> DhwStore:\n"),
        (MODEL, "        buffer_capacity(p), p.buffer_tank_heat_loss_coefficient,\n", "        buffer_capacity(p), p.buffer_tank_heat_loss_coefficient + _EMITTERS_UA[0],\n"),
        (OPT, "        return combi_space_net_kw(store, buffer_temps, dhw_exo, h.dt)\n\n    def build(",
         "        net = combi_space_net_kw(store, buffer_temps, dhw_exo, h.dt)\n"
         "        cooler = model.simulate_trajectory(\n"
         "            initial_state=h.initial_state, power_schedule=beside(schedule),\n"
         "            weather=_with_buffer_exo(opt, weather, dhw_exo - 0.5, schedule), dt_hours=h.dt,\n"
         "            valve_targets=h.valve_targets, step_hours=h.step_hours)[4]\n"
         "        apart = np.asarray(buffer_temps)[:-1] - np.asarray(cooler)[:-1]\n"
         "        more = combi_space_net_kw(store, cooler, dhw_exo - 0.5, h.dt) - net\n"
         "        steps = apart > 0.3\n"
         "        leaks[0] = max(0.0, float(np.mean(np.maximum(more[steps], 0.0) / apart[steps])))" + weigh + " if np.any(steps) else 0.0\n"
         "        leaks[1] = np.asarray(buffer_temps)[:-1] - store.ambient_c\n"
         "        return net\n\n    leaks: list[Any] = [0.0, None]\n\n    def build("),
        (OPT, "        plan, opt._dhw_requirement = known_build(\n            _dhw_build, by, h, p_max, space_demand=space_power, tank_exo_kw=space_net, cycle_exo_kw=fastest)\n",
         "        from .thermal_model import _EMITTERS_UA\n"
         "        _EMITTERS_UA[0], seen = (float(leaks[0]), space_net + leaks[0] * leaks[1]) if store.limited else (0.0, space_net)\n"
         "        try:\n"
         "            plan, opt._dhw_requirement = known_build(\n                _dhw_build, by, h, p_max, space_demand=space_power, tank_exo_kw=seen, cycle_exo_kw=fastest)\n"
         "        finally:\n"
         "            _EMITTERS_UA[0] = 0.0\n")]


PARTS = {
    "base": [],
    # the walk: a cycle's charge refused less what the rooms take meanwhile
    "a5": [(MODEL, "                if dw_i > 0.0 and store.limited and store.rating_max_temp > store.charge_max_temp and net_of(space_kw=-np.inf) > exo_i:\n", "                if False:\n")],
    "a6": [(PLAN, "    taken[0] = bool(off[0]) if hot else taken[0]\n", "")],
    "a8": [(OPT, "        flux[hot[0]:] = _hot_store_draw(model, h, left)[hot[0]:]\n", "        pass\n")],
    "a9": [(PLAN, "            if store.limited:\n                # The backward walk prices", "            if False:\n                # The backward walk prices")],
    "a12day": [(PLAN, "            cop = self.model.marginal_cop(float(h.outdoor_temps[i]), \"dhw\", store.charge_max_temp, step_humidity(h.humidity, i))\n",
                "            cop = self.model.marginal_cop(float(np.mean(h.outdoor_temps)), \"dhw\", store.charge_max_temp, None)\n")],
    "a12": [(PLAN, "        if not store.limited:\n            return ready\n        ready = ready.copy()\n", "        return ready\n        ready = ready.copy()\n")],
    "a15": [LATE_OFF],
    # the late plan for every combi store, ranked as every other plan is and by nothing else
    "a15rank": [
        (OPT, "    if not np.any(air > h.temp_max_bounds + 0.02):\n        return shipped\n", ""),
        (OPT, "        if (not colder and plan.dhw_breach_cost <= shipped.dhw_breach_cost and _better_objective(shipped, plan) is plan\n"
              "                and _without_warm_price(opt, h, plan, air) < bar):\n", "        if _better_objective(shipped, plan) is plan:\n")],
    "a18": [(CHARGES, " and (missed <= 0.0 or result.dhw_breach_cost < 0.99 * missed)", ""), (CHARGES, "result.unpriced_space, better, spent, missed)", "result.unpriced_space, better, spent)")],
    # the four exceptions for a circuit piped straight to the store
    "piping": [
        (OPT, "(10.0, 1.0), (5.0, 0.0)", "(10.0, 1.0), (10.0, 1.0)"), (OPT, "_FREE_EXCHANGE_ROUNDS = 4\n", "_FREE_EXCHANGE_ROUNDS = _COMBI_EXCHANGE_ROUNDS\n"),
        (OPT, "    for again in (False, True) if p.dhw_store.limited else ():\n", "    for again in (False, True) if p.dhw_store.combi else ():\n"),
        (OPT, "        if buffer_per_cop is not None and params.combi_store_piped_through:", "        if False:")],
    "price_b": warm(5.0, 0.0),
    "price_c": warm(10.0, 0.0),
    "price_a": warm(10.0, 1.0),
    "leak": leak("whole"),
    "leakidle": leak("idle"),
    "leakprice": leak("price"),
}
for path, old, new in PARTS[part]:
    s = open(path).read()
    assert s.count(old) == 1, (part, path, s.count(old), old[:90])
    s = s.replace(old, new)
    compile(s, path, "exec")
    open(path, "w").write(s)
