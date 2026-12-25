"""Reviewer's mutants of batch D's own repairs. One mutant at a time, in the checkout this runs in.

    python3 mutants.py <repo> <part> <of> <out.jsonl>

Each mutant replaces one text that must stand exactly once in its file (else the row says so), runs the scripts in order and
stops at the first that fails. Baseline first: a script that fails without a mutant is left out and named.
"""
import json
import os
import pathlib
import subprocess
import sys
import time

repo, part, of, out = pathlib.Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), pathlib.Path(sys.argv[4])
P = "custom_components/heatpump_optimizer/"
SCRIPTS = ["features_dhw.py", "guard_pins.py", "features_surface.py", "features_inputs.py", "features_cycle.py",
           "features_actuation.py", "features_plan.py", "features.py"]
M = [
    ("shut: the mode is not asked", "optimizer.py", "shut = np.full(h.n_steps, bool(h.dhw_blocked))", "shut = np.full(h.n_steps, False)"),
    ("shut: hot water pinned off is not asked", "optimizer.py", "shut |= ~np.isnan(pins) & (pins < 0.5)", "pass"),
    ("shut: an off window is not asked", "optimizer.py", "return shut if h.off_steps is None else shut | (_padded(h.off_steps, h.n_steps) > 0.0)", "return shut"),
    ("shut: heating pinned on is not asked", "optimizer.py", "return shut if h.space_pins is None else shut | (np.nan_to_num(_padded(h.space_pins, h.n_steps)) >= 0.5)", "return shut"),
    ("shut: the walks' need is not cut", "optimizer.py", "return need if opt._cycle_off is None else np.where(opt._cycle_off, 0.0, need[:opt._cycle_off.size])", "return need"),
    ("shut: the planner is not told", "optimizer.py", "cycle_off=_cycle_shut(planner.model.params, h),", "cycle_off=None,"),
    ("shut: the off windows replace, not join", "dhw_planner.py", "off_steps if cycle_off is None else _forced_off_with(cycle_off, () if off_steps is None else off_steps, n_steps)", "off_steps"),
    ("plant: hot water ships where none may run", "optimizer.py", "dhw = np.where(_no_hot_water(h)[:dhw.size], 0.0, dhw)", "dhw = np.asarray(dhw)"),
    ("plant: heating ships over the pump", "optimizer.py", "    return _left_beside(h, space, dhw, p_max), dhw\n", "    return space, dhw\n"),
    ("plant: a step's cap is not the pump's top", "optimizer.py", "np.fmin(np.full(n, p_max), _padded(h.power_caps_extra, n))", "np.full(n, p_max)"),
    ("memo: heating pinned on is not in the key", "dhw_charges.py", '"dhw_blocked", "off_steps", "space_pins")]', '"dhw_blocked", "off_steps")]'),
    ("flux: a store at its rating reads its refused heat as no draw", "optimizer.py", "flux[hot[0]:] = _hot_store_draw(model, h, left)[hot[0]:]", "pass"),
    ("flux: the cycle may charge at every step", "optimizer.py", "may = np.ones(space.size, dtype=bool) if opt._cycle_off is None else ~opt._cycle_off", "may = np.ones(space.size, dtype=bool)"),
    ("flux: walked on a day with no cycle", "optimizer.py", "if opt._dhw_requirement is None or float(np.max(opt._dhw_requirement)) <= store.charge_max_temp:\n        return None", "if opt._dhw_requirement is None:\n        return None"),
    ("flux: the planner reads the plain series", "optimizer.py", "cycle_exo_kw=fastest)", "cycle_exo_kw=None)"),
    ("draw: without the heat heating adds", "optimizer.py", "fed - np.asarray(refused), h.dt) + space * cop", "fed - np.asarray(refused), h.dt)"),
    ("served: the block's 0.8 stands", "optimizer.py", "for _ in range(2 * dhw.size):", "for _ in range(0):"),
    ("served: one step alone is raised", "optimizer.py", "for _ in range(2 * dhw.size):", "for _ in range(1):"),
    ("shipped: the entry's step where no cycle ships", "optimizer.py", "return replace(plan, legionella_due=False, legionella_step=None, legionella_hour=None) if moved else plan", "return plan"),
    ("shipped: the entry's step where the cycle moved", "optimizer.py", "return replace(plan, legionella_due=True, legionella_step=step, legionella_hour=float(hours[step] % 24.0))", "return plan"),
    ("booked: a cycle's heating stays heating", "optimizer.py", "return np.where(over, 0.0, space), np.where(over, dhw + space, dhw)", "return space, dhw"),
    ("reasons: the entry's step names the cycle", "optimizer.py", "return [REASON_LEGIONELLA if level > CHANNEL_ACTIVE_KW and asked > limit else reason", "return [reason"),
    ("run-up: the clip against a charge from now", "dhw_planner.py", "runup_temps[:legionella_step] = np.minimum(runup_temps[:legionella_step], ramp[1:legionella_step + 1])", "pass"),
    ("hold: an off window may cut it", "dhw_planner.py", "taken[:-k] |= off[k:].astype(bool)", "pass"),
    ("need: the pump's heat stops at the everyday limit", "valve_store.py", "flow_c if limits is None else max(flow_c, limits[3])", "flow_c"),
    ("repair: the last round's state stays", "optimizer.py", "_arm_state(self, left.get(id(shipped), (None, None))[1])", "pass"),
    ("written: the tap's need rounded down", "thermal_model.py", 'rounding="up", hi=70.0', 'rounding="down", hi=70.0'),
    ("written: a cycle under the everyday charge", "thermal_model.py", "max(self.dhw_setpoint, self.dhw_everyday_max_c, target)", "max(self.dhw_setpoint, target)"),
    ("ready: a full store is asked for more", "dhw_planner.py", "ready[i] = min(ready[i], max(full, float(np.max(floors))))", "pass"),
    ("ready: clipped at the user's limit", "dhw_planner.py", "max(dhw_setpoint, params.dhw_everyday_max_c),", "dhw_setpoint,"),
    ("arbiter: demand at the user's limit", "pump_arbiter.py", "_reads_below(tank, _dhw_target(inp))", "_reads_below(tank, inp.params.dhw_setpoint)"),
    ("serving: an arm runs around the valve", "optimizer.py", "if p.combi_tank_active and not zone_bypasses_valve(p) else ()", "if p.combi_tank_active else ()"),
    ("hold: none on a combi store", "dhw_planner.py", "            if store.combi:\n                # The heating draws", "            if False:\n                # The heating draws"),
    ("hold: rounded down", "dhw_planner.py", "math.ceil(DHW_LEGIONELLA_HOLD_MINUTES / 60.0 / dt)", "math.floor(DHW_LEGIONELLA_HOLD_MINUTES / 60.0 / dt)"),
    ("hold: allowed, not asked for", "dhw_planner.py", "max_temp[held] = runup_temps[held] = boost_top", "max_temp[held] = boost_top"),
    ("hold: asked for, not allowed", "dhw_planner.py", "max_temp[held] = runup_temps[held] = boost_top", "runup_temps[held] = boost_top"),
    ("rating: no room for what the heating takes", "thermal_model.py", "taken = min(space_kw, 0.0) if store.rating_max_temp > store.charge_max_temp else 0.0", "taken = 0.0"),
    ("rating: room on every day", "thermal_model.py", "taken = min(space_kw, 0.0) if store.rating_max_temp > store.charge_max_temp else 0.0", "taken = min(space_kw, 0.0)"),
    ("rating: heat from the space side counts as room", "thermal_model.py", "taken = min(space_kw, 0.0) if", "taken = space_kw if"),
    ("series: a step under the rating reads no flux", "thermal_model.py", "-np.inf if under else before", "0.0 if under else before"),
    ("series: a step at the rating reads no flux", "thermal_model.py", "-np.inf if under else before", "-np.inf if under else 0.0"),
    ("exchange: the series without the flux it was walked with", "optimizer.py", "space_kw + schedule, space_net_kw=tank_exo_kw)", "space_kw + schedule)"),
    ("limit: cuts a cycle's own steps", "optimizer.py", "first, dhw = int(cycle[-1]) + 1 if len(cycle) else 0, dhw.copy()", "first, dhw = 0, dhw.copy()"),
    ("limit: any need over it is a cycle", "optimizer.py", ">= top - 1e-6) if top > limit else ()", "> limit + 1e-6) if top > limit else ()"),
    ("limit: a cycle where the rating is the limit", "optimizer.py", ">= top - 1e-6) if top > limit else ()", ">= top - 1e-6)"),
    ("everyday: over 70 C", "thermal_model.py", "min(70.0, inlet + (self.dhw_min_temp - inlet) / _combi_effectiveness(self))", "inlet + (self.dhw_min_temp - inlet) / _combi_effectiveness(self)"),
    ("everyday: the rating may lie under it", "thermal_model.py", "min(max(p.dhw_hard_max_temp, everyday), p.buffer_max_temp)", "min(p.dhw_hard_max_temp, p.buffer_max_temp)"),
    ("everyday: the space side stops at the user's limit", "thermal_model.py", "stop = max(self.dhw_everyday_max_c, flow_c)", "stop = max(self.dhw_max_temp, flow_c)"),
    ("everyday: the pump stores to the user's limit", "thermal_model.py", "min(self.buffer_charge_max_c, self.dhw_everyday_max_c)", "min(self.buffer_charge_max_c, self.dhw_max_temp)"),
    ("everyday: the set-point written stays the user's", "thermal_model.py", "(max(params.dhw_setpoint, params.dhw_everyday_max_c), params.dhw_everyday_max_c)", "(params.dhw_setpoint, params.dhw_everyday_max_c)"),
    ("effectiveness: over 1", "thermal_model.py", "return min(1.0, eps) if eps", "return eps if eps"),
    ("repair: a combi store ships the last round", "dhw_charges.py", "if served or sound else result", "if served else result"),
    ("repair: a combi store runs every round", "dhw_charges.py", "        if sound and not gained:\n            break\n", ""),
    ("repair: ends on a tie as on a gain", "dhw_charges.py", "gained = better(best, result) is result", "gained = better(result, best) is result"),
    ("multi-start: the first end ships, not the best", "optimizer.py", "    ended.sort(key=lambda end: end[0])\n", ""),
    ("multi-start: the ends are the best alone", "optimizer.py", "for _, res in ended]))\n    return best", "for _, res in ended[:1]]))\n    return best"),
    ("commit: the winner alone where a start costs", "optimizer.py", "res.ends if opt.config.start_price > 0 else res.x", "res.x"),
    ("report: pre-heat counts the windows too", "published_plan.py", "np.sum(heats & ~in_window)", "np.sum(heats)"),
    ("report: the need now is the floor alone", "published_plan.py", "float(max(plan.floor_temps[0], plan.ready_temps[0]))", "float(plan.floor_temps[0])"),
    ("report: resolved windows always", "published_plan.py", "    if not params.dhw_day_windows:\n        return {}\n    return {\n        \"dhw_windows_resolved\"", "    return {\n        \"dhw_windows_resolved\""),
]
env = dict(os.environ, PYTHONPATH="tests/hastub", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")


def run(script):
    t0 = time.monotonic()
    try:
        r = subprocess.run([sys.executable, "tests/" + script], cwd=repo, env=env, capture_output=True, text=True, timeout=5400)
        code, text = r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired:
        code, text = 124, "timeout"
    bad = [line.strip()[:260] for line in text.splitlines() if "FAIL" in line or "Error" in line][:3]
    return code, bad, round(time.monotonic() - t0)


def say(row):
    with out.open("a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)


mine = M[part::of]
good = []
for s in SCRIPTS:
    code, bad, secs = run(s)
    say({"baseline": s, "rc": code, "bad": bad, "s": secs})
    if code in (0,):
        good.append(s)
for name, rel, old, new in mine:
    path = repo / P / rel
    text = path.read_text()
    if text.count(old) != 1:
        say({"mutant": name, "result": f"NOT APPLIED, {text.count(old)} matches"})
        continue
    path.write_text(text.replace(old, new))
    try:
        for s in good:
            code, bad, secs = run(s)
            if code:
                say({"mutant": name, "result": "killed", "by": s, "rc": code, "bad": bad, "s": secs})
                break
        else:
            say({"mutant": name, "result": "SURVIVES", "scripts": good})
    finally:
        path.write_text(text)
say({"done": len(mine)})
