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


def joint(structural, which="limited", off=False, pair=False):
    """One solve that prices the hot water its store owes in every descent, from the latest-charge start, and that start's own plan; no arm that
    cannot see the shortfall, none that serves afterwards. ``structural``: the ordinary starts beside it."""
    first = ("through(_BOTH" + ("" if structural else ", serve=start[0]") + (", first=start[1]" if pair else "") + ")").replace("(_BOTH, ", "(_BOTH, ")
    idle = ("    idle = through(_OFF)\n    _arm_state(opt, entry)\n", "    best = best if idle is None or _failed(best.status) else _better_objective(best, idle)\n") if off else ("", "")
    return [
        LATE_OFF,
        (OPT, "        if not np.any(room[taken:]):\n            if k < taken:\n                return None\n"
              "            taken = min(k + 1, taken + max(1, (k + 1) // 6))\n"
              "            legs[:, taken:], legs[:, :taken], left[:taken] = 0.0, np.stack([shipped.space, shipped.dhw])[:, :taken], 0.0\n            continue\n",
              "        if not np.any(room):  # no plan serves it: it stays short, and the price says what that costs\n            lost[k] = True\n            continue\n"),
        (OPT, "        short = np.flatnonzero((need[:n] - tank[1:] > 0.005) | cold)\n        if not short.size:\n            return legs[0], legs[1]\n",
              "        short = np.flatnonzero(((need[:n] - tank[1:] > 0.005) | cold) & ~lost)\n        if not short.size:\n            break\n"),
        (OPT, "        cold = (colder > 5e-4) & (np.cumsum(colder) * h.dt > 0.5 * _LATE_COLDER_KH)\n", "        cold = colder > 0.005\n"),
        (OPT, "    legs, taken = np.zeros((2, n)), 0\n", "    legs, lost = np.zeros((2, n)), np.zeros(n, dtype=bool)\n"),
        (OPT, "            if asked <= 0.0:\n                break\n    return None\n", "            if asked <= 0.0:\n                break\n    return legs[0], legs[1]\n"),
        (OPT, "def _shipped_arm(opt: HeatPumpOptimizer,",
              "def _joint(opt: HeatPumpOptimizer, h: _Horizon, draws: Any, through: Callable[..., Any], start: Any, p_max: float) -> Any:\n"
              "    entry = _arm_state(opt)\n" + idle[0] +
              "    opt._space_avail = _stop_availability(opt, *start, p_max)\n"
              "    best = through(_BOTH, given=start)\n"
              "    _arm_state(opt, entry)\n"
              "    best = _better_objective(" + first + ", best)\n" + idle[1] +
              "    _arm_state(opt, best.kept)\n"
              "    return best\n\n\ndef _shipped_arm(opt: HeatPumpOptimizer,"),
        (OPT, "            space_of = partial(solve_space, arm=arm, serve=serve is not None)\n", f"            space_of = partial(solve_space, arm=arm, serve=serve is not None or self.model.params.dhw_store.{which})\n"),
        (OPT, "again: bool = False, given: tuple[np.ndarray, np.ndarray] | None = None,\n        ) -> SimpleNamespace | None:",
         "again: bool = False, given: tuple[np.ndarray, np.ndarray] | None = None, first: Any = None,\n        ) -> SimpleNamespace | None:"),
        (OPT, "            space, status, best_score = space_of(optimal_dhw, serve)\n            dhw = optimal_dhw\n",
         "            dhw = optimal_dhw if first is None else first\n            space, status, best_score = space_of(dhw, serve)\n"),
        (OPT, "h, space_power=space, dhw_power=optimal_dhw, status=status", "h, space_power=space, dhw_power=dhw, status=status"),
        (OPT, "        shipped = _shipped_arm(self, arm_through, h.branch_descents, h.serve_from)\n",
              f"        if self.model.params.dhw_store.{which}:\n"
              "            late = _latest_charges(self, h, dhw_draw_rates, np.asarray(self._dhw_requirement), h.temp_min_bounds, None, p_max)\n"
              "            h = replace(h, extra_starts=(late[0], *(h.extra_starts or ())))\n"
              "            shipped = _joint(self, h, dhw_draw_rates, arm_through, late, p_max)\n"
              "        else:\n"
              "            shipped = _shipped_arm(self, arm_through, h.branch_descents, h.serve_from)\n")]



def arms(again, beside, which="limited"):
    """The arms every house has, then the serving descents in ``again`` where they miss hot water, then the latest-charge plan, all ranked by
    ``_better_objective`` and nothing else. ``beside``: the latest-charge plan's heating is a start of the serving descents too."""
    late = joint(True, which)
    keep = [edit for edit in late if edit[1].startswith(("        if not np.any(room[taken:])", "        short = np.flat", "        cold = (colder", "    legs, taken", "            if asked"))]
    assert len(keep) == 5
    return [LATE_OFF, *keep,
            (OPT, "    for again in (False, True) if p.dhw_store.limited else ():\n", f"    for again in {again!r} if p.dhw_store.{which} else ():\n"),
            (OPT, "        if shipped.dhw_breach_cost > 0.0 and (again or not served):\n", "        if shipped.dhw_breach_cost > 0.0 and (again or not served):\n"),
            *([(OPT, "                dhw_plan,\n                warm_start,\n                h,\n",
                "                dhw_plan,\n                warm_start,\n                replace(h, extra_starts=(late[0], *(h.extra_starts or ()))) if serve and late is not None else h,\n")] if beside else []),
            (OPT, "        shipped = _shipped_arm(self, arm_through, h.branch_descents, h.serve_from)\n",
             f"        late = _latest_charges(self, h, dhw_draw_rates, np.asarray(self._dhw_requirement), h.temp_min_bounds, None, p_max) if self.model.params.dhw_store.{which} else None\n"
             "        shipped = _shipped_arm(self, arm_through, h.branch_descents, h.serve_from)\n"
             "        if late is not None:\n"
             "            self._space_avail, unpriced = _stop_availability(self, *late, p_max), shipped.unpriced\n"
             "            shipped = _better_objective(shipped, arm_through(_BOTH, given=late))\n"
             "            shipped.unpriced = unpriced\n"
             "            _arm_state(self, shipped.kept)\n")]


PIPING = [
        (OPT, "(10.0, 1.0), (5.0, 0.0)", "(10.0, 1.0), (10.0, 1.0)"), (OPT, "_FREE_EXCHANGE_ROUNDS = 4\n", "_FREE_EXCHANGE_ROUNDS = _COMBI_EXCHANGE_ROUNDS\n"),
        (OPT, "    for again in (False, True) if p.dhw_store.limited else ():\n", "    for again in (False, True) if p.dhw_store.combi else ():\n"),
        (OPT, "        if buffer_per_cop is not None and params.combi_store_piped_through:", "        if False:")]


def top_up(begins):
    return [
        (OPT, "def _latest_charges(opt: HeatPumpOptimizer, h: _Horizon, limits: PlanLimits, draw_rates: Any) -> tuple[np.ndarray, np.ndarray]:\n",
         "def _latest_charges(opt: HeatPumpOptimizer, h: _Horizon, limits: PlanLimits, draw_rates: Any, begin: Any = None) -> tuple[np.ndarray, np.ndarray]:\n"),
        (OPT, "    need, lost = np.asarray(opt._dhw_requirement), np.zeros(n, dtype=bool)\n    for _ in range(3 * n):",
         "    legs = legs if begin is None else np.maximum(legs, np.stack([begin.space, begin.dhw]))\n    need, lost = np.asarray(opt._dhw_requirement), np.zeros(n, dtype=bool)\n    for _ in range(3 * n):"),
        (OPT, "        _arm_state(opt, shipped.kept)\n        charges = late()\n        opt._space_avail = _stop_availability(opt, *charges, opt.model.params.max_electrical_power)\n        shipped = _better_objective(shipped, through(_BOTH, given=charges))\n",
         "        first = shipped\n        for begin in " + begins + ":\n            _arm_state(opt, first.kept)\n            charges = late(begin=begin)\n            opt._space_avail = _stop_availability(opt, *charges, opt.model.params.max_electrical_power)\n            shipped = _better_objective(shipped, through(_BOTH, given=charges))\n"),
    ]


def held(rounds):
    """A hard limit read off the walk: in a step that starts with a room over its maximum the pump adds no heat to a store that room draws
    from without a valve that can close. ``rounds``: solves that plan again with those steps shut, the lowest price kept."""
    return [
        (OPT, "                if not limited:\n                    space, dhw, heat = _walk_inputs(self, space, dhw, p_max)\n",
         "                if not limited:\n                    space, dhw, heat = _walk_inputs(self, space, dhw, p_max)\n"
         "                    top = np.broadcast_to(np.asarray(h.temp_max_bounds, dtype=float), (2, n_steps))[1]\n"
         "                    for _ in range(n_steps):\n"
         "                        seen = self.model.simulate_trajectory_with_dhw(\n"
         "                            initial_state=initial_state, space_power_schedule=heat, dhw_power_schedule=dhw,\n"
         "                            weather=_with_buffer_exo(self, weather, None), step_hours=step_hours,\n"
         "                            dt_hours=dt, dhw_draw_rates=dhw_draw_rates, valve_targets=h.valve_targets)[3]\n"
         "                        warm = np.flatnonzero((np.asarray(seen)[:n_steps] > top + 0.02) & (space + dhw > 1e-6))\n"
         "                        if not warm.size:\n"
         "                            break\n"
         "                        shut[int(warm[0])] = True\n"
         "                        space, dhw = np.where(np.arange(n_steps) == warm[0], 0.0, space), np.where(np.arange(n_steps) == warm[0], 0.0, dhw)\n"
         "                        space, dhw, heat = _walk_inputs(self, space, dhw, p_max)\n"),
        (OPT, "        shipped = _shipped_arm(self, arm_through, h.branch_descents, h.serve_from)\n",
         "        shut, entry = np.zeros(n_steps, dtype=bool), _arm_state(self)\n"
         "        shipped = _shipped_arm(self, arm_through, h.branch_descents, h.serve_from)\n"
         f"        for _ in range({rounds} if self.model.params.dhw_store.combi and not self.model.params.dhw_store.limited else 0):\n"
         "            closed = np.array([shipped.space + shipped.dhw <= 1e-6])[0] & shut\n"
         "            capped = np.fmin(np.full(n_steps, p_max), _padded(h.power_caps_extra, n_steps))\n"
         "            if not np.any(closed & (capped > 0.0)):\n"
         "                break\n"
         "            ours = np.fmin(np.full(n_steps, p_max), _padded(h.power_caps, n_steps))\n"
         "            h = replace(h, power_caps_extra=np.where(closed, 0.0, capped), power_caps=np.where(closed, 0.0, ours))\n"
         "            memos.clear()\n"
         "            _arm_state(self, entry)\n"
         "            shut[:] = False\n"
         "            shipped = _better_objective(shipped, _shipped_arm(self, arm_through, h.branch_descents, h.serve_from))\n"
         "            _arm_state(self, shipped.kept)\n"),
    ]


def heldall():
    """``held(0)``, for every store a room draws from open, hot water or not: heating stops there, and hot water too where that store makes it."""
    def loop(pad, seen, load):
        lines = ["for _ in range(n_steps if self.model.params.two_zone_enabled and self.model.params.slab_fed_direct else 0):",
                 f"    open_c = np.asarray({seen})[:n_steps]",
                 "    warm = np.flatnonzero((open_c > np.broadcast_to(np.asarray(h.temp_max_bounds, dtype=float), (2, n_steps))[1] + 0.02) & (" + load + " > 1e-6))",
                 "    if not warm.size:", "        break", "    at = np.arange(n_steps) == warm[0]"]
        return "".join(pad + line + "\n" for line in lines)
    here = ("self.model.simulate_trajectory_with_dhw(initial_state=initial_state, space_power_schedule=heat, dhw_power_schedule=dhw, weather=sky, "
            "step_hours=step_hours, dt_hours=dt, dhw_draw_rates=dhw_draw_rates, valve_targets=h.valve_targets)[3]")
    return [
        (OPT, "            sky = _with_buffer_exo(self, weather, None)\n\n            def walk_of(",
         "            sky = _with_buffer_exo(self, weather, None)\n" + loop("            ", here, "space + dhw * combi")
         + "                space, dhw = np.where(at, 0.0, space), np.where(at & combi, 0.0, dhw)\n"
           "                space, dhw, heat = _walk_inputs(self, space, dhw, p_max)\n\n            def walk_of("),
        (OPT, "        heat_space = _shipped_and_received(self, optimal_power, None, None)[2]\n",
         "        heat_space = _shipped_and_received(self, optimal_power, None, None)[2]\n"
         + loop("        ", "_space_traj(heat_space)[3]", "optimal_power")
         + "            optimal_power = np.where(at, 0.0, optimal_power)\n            heat_space = _shipped_and_received(self, optimal_power, None, None)[2]\n"),
    ]


# main's repair loop for every house: refused heat is read off the walk, nothing refused ends it, no round of its own for a served plan

PARTS = {
    "old": [], "new": [],
    # twelve rounds of the exchange as before, and main's four with the last in place of the best
    "e12": [(OPT, "_COMBI_EXCHANGE_ROUNDS = 4\n", "_COMBI_EXCHANGE_ROUNDS = 12\n")],
    # the built code less one behaviour each: a cycle's charge refused less what the rooms take, the hot store's draw, the clamp on the ramp, the raise to the pump's most
    "n1": [(MODEL, "    if not (dhw_kw > 0.0 and store.limited and store.rating_max_temp > store.charge_max_temp and net_of(space_kw=-np.inf) > alone):\n", "    if True:\n")],
    "noflux": [(PLAN, "exo_kw=tank_exo_kw if cycle_exo_kw is None else store.space_flux(cycle_exo_kw),", "exo_kw=tank_exo_kw,")],
    "n3": [(OPT, "        flux[hot[0]:] = _hot_store_draw(model, h, left)[hot[0]:]\n", "        pass\n")],
    "n4": [(PLAN, "            if store.limited:\n                # The backward walk prices", "            if False:\n                # The backward walk prices")],
    "n5": [(OPT, "                return space_power, _cycle_at_most(self, h, draw_rates, space_power, dhw_power), status\n", "                return space_power, dhw_power, status\n")],
    # the exchange's last round in place of its best, no slack on what a committed plan may miss, no cap on the readiness
    "last": [(OPT, "            best = min(walked(dhw_power), best, key=lambda taken: taken[0])\n", "            best = walked(dhw_power)\n")],
    "noslack": [(OPT, "    kept = short(committed, net_under(committed, space_net)) <= short(dhw_power, space_net) + _COMBI_COMMIT_SLACK_K\n", "    kept = True\n")],
    "nocap": [(PLAN, "        capped: np.ndarray = np.minimum(ready, max(full, float(np.max(floors))))\n        return capped\n", "        return ready\n")],
    # the join without this batch, at main's price of warmth
    "joinb": [(OPT, "            + row_sums(overshoot ** 2) * 10.0\n", "            + row_sums(overshoot ** 2) * 5.0\n"),
              (OPT, "            + row_sums(overshoot) * _COMFORT_FLOOR_L1\n", ""),
              (ZONES, "zone.cost_weight * over_sq[:, k] * 10.0", "zone.cost_weight * over_sq[:, k] * 5.0"),
              (ZONES, "        linear = linear + over_l1[:, k]\n", "        pass\n")],
    # work alone, the same plans: no store of hot-water builds, the tank walked to the day's end each time, no store of descents beside a flux
    "nokb": [(CHARGES, "    if key not in planner.builds:\n", "    if True:\n")],
    "nowalk": [(CHARGES, "WALK_STEPS = 8\n", "WALK_STEPS = 10**9\n")],
    "now1": [(OPT, "        return _descend(opt, at, begin, dhw_plan, descent, memo)\n", "        return _descend(opt, at, begin, dhw_plan, descent, None)\n")],
    # the cap repair's re-solve compared with the plan before it on a combi store alone, the last one shipping elsewhere
    "condl": [(OPT, "            if _better_objective(result, again) is result:\n",
              "            if (_better_objective(result, again) is result) if self.model.params.dhw_store.limited else _failed(again.status) and not _failed(result.status):\n")],
    # what the lowest arm still misses charged latest on top of it: beside the latest-charge plan from nothing (also), or in its place (from)
    "also": top_up("(None, first)"),
    "from": top_up("(first,)"),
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
    "main": [],
    "piping": PIPING,
    "pipejoint": PIPING + joint(True, "combi"),
    "joff": joint(True, off=True),
    "open1": PIPING + held(0),
    "open": PIPING + held(3),
    "openmain": held(3),
    "openall": PIPING + heldall(),
    "u1": arms((False,), True),
    "u2": arms((False, True), True),
    "u3": arms((False,), False),
    "u4": arms((False, True), False),
    "u5": arms((), False),
    "joffpair": joint(True, off=True, pair=True),
    "jofflate": joint(False, off=True, pair=True),
    "pipejoff": PIPING + joint(True, "combi", off=True),
    "price_b": warm(5.0, 0.0),
    "price_c": warm(10.0, 0.0),
    "price_a": warm(10.0, 1.0),
    "leak": leak("whole"),
    "leakidle": leak("idle"),
    "jointrank_b": joint(True) + warm(5.0, 0.0),
    "joint": joint(True),
    "jointlate": joint(False),
    "leakprice": leak("price"),
}
for path, old, new in PARTS[part]:
    s = open(path).read()
    assert s.count(old) == 1, (part, path, s.count(old), old[:90])
    s = s.replace(old, new)
    compile(s, path, "exec")
    open(path, "w").write(s)
