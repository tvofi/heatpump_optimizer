#!/usr/bin/env python3
"""The reviewer's own mutants of the lines this group changed, each against the group's own checks.

  python3 mut.py TREE [I/N]     TREE is a spare checkout of the head; each mutant is written there, tried and taken back

A suite is the group's own checks cut out of their scripts, so a mutant costs seconds: `dhw` is tests/features_dhw.py up to the away checks, `model` the
#5115 checks of tests/features_model.py, `duty` tests/block_duty.py whole, `pins` the three functions of tests/guard_pins.py that name this group. A mutant no check fails is printed as SURVIVED.
"""
import os
import re
import subprocess
import sys
import textwrap
import time

TREE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else "."
PKG = "custom_components/heatpump_optimizer/"
DC, DP, TM, OP, DL, AR, PA, ZP = (PKG + n for n in (
    "dhw_charges.py", "dhw_planner.py", "thermal_model.py", "optimizer.py", "duty_ledger.py", "arbiter_record.py", "pump_arbiter.py", "zone_physics.py"))

MUTANTS = [
    ("a trial that misses more is kept", DC, " or self._missed(temps[: end + 1]) > kept.missed + 1e-6:", ":", "dhw"),
    ("a trial over the ceiling is kept", DC, "if np.any(temps[pos + 1: end + 1] > top[pos:end]) or self", "if self", "dhw"),
    ("the ceiling is asked one step off", DC, "temps[pos + 1: end + 1] > top[pos:end]", "temps[pos: end] > top[pos:end]", "dhw"),
    ("a trial is walked one chunk only", DC, "            pos = end\n        return self._judged(plan, temps)", "            break\n        return self._judged(plan, temps)", "dhw"),
    ("a charge left a fragment is kept", DC, "(self.runs_whole(trial.plan) or not self.runs_whole(kept.plan))", "True", "dhw"),
    ("a charge that loses its start is kept", DC,
     "\n            and not np.any(self.idle_steps(trial) & ~(self.idle_steps(kept) & (trial.plan == kept.plan))))", ")", "dhw"),
    ("an idle charge may move to another idle step", DC, "~(self.idle_steps(kept) & (trial.plan == kept.plan))", "~self.idle_steps(kept)", "dhw"),
    ("no charge is dropped", DC, "        yield put(i, 0.0)\n", "        pass\n", "dhw"),
    ("a charge moves to a dearer step too", DC, "[k for k in idle[:_MOVED_TO] if prices[k] < prices[i]]", "idle[:_MOVED_TO]", "dhw"),
    ("a moved charge keeps a level under the pump's lowest", DC, "max(float(plan[i]), rule.lowest_kw), emptied=i", "float(plan[i]), emptied=i", "dhw"),
    ("a moved charge stays where it was too", DC, "            out[emptied] = 0.0\n", "            pass\n", "dhw"),
    ("heat for a need no plan meets", DC, "(hot_water_gaps(rule.need, kept.temps) > 0.0) & served)", "hot_water_gaps(rule.need, kept.temps) > 0.0)", "dhw"),
    ("no heat is added", DC, "    if short.size:\n        for k in range(max(0, int(short[0]) - _ADDED_AHEAD)", "    if False:\n        for k in range(max(0, int(short[0]) - _ADDED_AHEAD)", "dhw"),
    ("heat is added in a held step", DC, "if free[k] and level > plan[k] + 1e-6:", "if level > plan[k] + 1e-6:", "dhw"),
    ("a charge moves into a held step", DC, "if free[k] and not plan[k] > 0.0]", "if not plan[k] > 0.0]", "dhw"),
    ("a held charge is dropped", DC, "np.flatnonzero((plan > 0.0) & free)", "np.flatnonzero(plan > 0.0)", "dhw"),
    ("starts have no price", DC, "energy + charge.start_cost * runs.start_count(space + plan, floor, charge.running)", "energy", "dhw"),
    ("a start beside a space run is paid", DC, "runs.start_count(space + plan, floor, charge.running)", "runs.start_count(plan, floor, charge.running)", "dhw"),
    ("the shortfall has no price", DC, "self.price_of(plan) + hot_water_breach_cost(self.asked, temps, self.ctx.prices))", "self.price_of(plan))", "dhw"),
    ("the last change that saves wins, not the best", DC, "best, under = trial, trial.cost", "best = trial", "dhw"),
    ("one change a plan", DC, "= 24, 4, 8, 16", "= 1, 4, 8, 16", "dhw"),
    ("a cap under the pump's lowest level is no end", DC, "    if rule.lowest_kw > ctx.p_dhw_max:\n        return plan\n", "", "dhw"),
    ("held steps reach the pass as free", DC, "np.minimum(plan, ctx.top_kw), ctx.off_or_held(forced_off)", "np.minimum(plan, ctx.top_kw), forced_off", "dhw"),
    ("where the tank starts shows a cycle", DC, "for temp in tank_c[1:])", "for temp in tank_c)", "cycle"),
    ("least run: the reference stays stale", DP, "plan[slot], known = 0.0, min(known, slot)", "plan[slot] = 0.0", "dhw"),
    ("least run: no refresh up to the slot", DP, "            read_to(slot)\n", "", "dhw"),
    ("least run: no refresh up to the chunk", DP, "                read_to(end)\n", "", "dhw"),
    ("least run: the first step after a raise is not asked", DP, "if refused(candidate, base, pos + 1, end + 1):", "if refused(candidate, base, pos + 2, end + 1):", "dhw"),
    ("least run: a tank over its ceiling already is refused", DP, "np.maximum(ceiling[lo:hi], base[lo:hi]) + 1e-9", "ceiling[lo:hi] + 1e-9", "dhw"),
    ("least run: exactly on the limit is refused", DP, "np.maximum(ceiling[lo:hi], base[lo:hi]) + 1e-9", "np.maximum(ceiling[lo:hi], base[lo:hi]) - 1e-9", "dhw"),
    ("least run: a raise leaves the old reference", DP, "plan, base, known = trial, candidate, size", "plan, known = trial, size", "dhw"),
    ("the charge has no outlet limit", TM, "return outlet_bounded_kw(p, p.dhw_store, heat if isinstance(temp, np.ndarray) else float(heat), temp, dt_hours)",
     "return heat if isinstance(temp, np.ndarray) else float(heat)", "model dhw"),
    ("the outlet limit is read at a fixed step length", TM, "heat if isinstance(temp, np.ndarray) else float(heat), temp, dt_hours)", "heat if isinstance(temp, np.ndarray) else float(heat), temp, 0.25)", "model dhw"),
    ("the combi need is rounded down", TM, 'grid.bounded(need, rounding="up", hi=params._one_store_limit(70.0))', "grid.bounded(need, hi=params._one_store_limit(70.0))", "dhw"),
    ("the combi need has no upper limit", TM, 'rounding="up", hi=params._one_store_limit(70.0))', 'rounding="up")', "dhw"),
    ("the combi need is never written", TM, "if not (params.one_store and need > params.dhw_setpoint):", "if True:", "dhw"),
    ("a tank of its own is rounded up too", TM, "if not (params.one_store and need > params.dhw_setpoint):", "if False:", "dhw"),
    ("the objective charges at the tank's start", TM, "model, temps[i], dhw[i], float(weather.outdoor_temps[i])", "model, temps[0], dhw[i], float(weather.outdoor_temps[i])", "model"),
    ("the objective's tank hears nothing beside it", TM, "draws, dt_hours, weather.humidity, beside)", "draws, dt_hours, weather.humidity, None if beside is None else 0.0 * beside)", "model"),
    ("the charge's level leaves the space draw out", TM, "None if beside is None else dhw[i] + beside[i], dt_hours)", "None if beside is None else dhw[i] + 0.0 * beside[i], dt_hours)", "model"),
    ("the objective is not told the space draw", OP, "_with_dhw_power(weather, dhw_kw, self.model, initial_state, h.step_hours, dt, heat)", "_with_dhw_power(weather, dhw_kw, self.model, initial_state, h.step_hours, dt, None)", "model"),
    ("the objective's tank is drawn from by nobody", OP, "tank = state.dhw_temperature, model.dhw_draw_rates(", "tank = state.dhw_temperature, 0.0 * model.dhw_draw_rates(", "model"),
    ("the objective's taps run from midnight, not from the plan's hour", OP, "dhw_clock_hours(len(dhw_power_kw), dt_hours, step_hours)", "dhw_clock_hours(len(dhw_power_kw), dt_hours, None)", "model"),
    ("the refused heat is read without the charge's share", OP, "_with_dhw_power(weather, dhw if dhw.any() else None, opt.model,", "_with_dhw_power(weather, None, opt.model,", "model"),
    ("zones: the charge term at a fixed step length", ZP, "hum_i, level, walk.dt_hours))", "hum_i, level))", "model"),
    ("ledger: a step planned flat still waits", DL, "if rise < TANK_RISE_C:", "if rise < 0.0:", "duty"),
    ("ledger: a rise of exactly the bound is flat", DL, "if rise < TANK_RISE_C:", "if rise <= TANK_RISE_C:", "duty"),
    ("ledger: the row waits for no second step", DL, "timedelta(minutes=2 * PLAN_STEP_MINUTES)", "timedelta(minutes=PLAN_STEP_MINUTES)", "duty"),
    ("ledger: a pass with no tank settles it", DL, "elif late < 0.0 or not read:", "elif late < 0.0:", "duty"),
    ("ledger: nothing ends the wait", DL, "if late > CLOSE_GRACE.total_seconds() or (read and", "if (read and", "duty"),
    ("ledger: late heat is not seen", DL, "(read and float(tank) - float(closed[\"tank_open\"]) >= TANK_RISE_C)", "False", "duty"),
    ("ledger: the writes stay on a delivered row", DL, "{**{k: v for k, v in closed.items() if k != \"writes\"}, \"verdict\": \"delivered\"}", "{**closed, \"verdict\": \"delivered\"}", "duty"),
    ("ledger: an unread run is delivered", DL, "    if closed[\"actual\"] is None:\n        return {**closed, \"verdict\": \"unmeasured\"}\n", "", "duty"),
    ("record: a waiting row is not stored", AR, "[*held.log, *(closing.row for closing in held.closing)]", "[*held.log]", "duty"),
    ("record: a closed step that waits is not saved", PA, "if row is not None or (opened is not None and held.step is not opened):", "if row is not None:", "duty"),
    ("sensor: told although no row joined", PA, "    if row is not None:\n        async_dispatcher_send(hass, DUTY_STEP_SIGNAL", "    if True:\n        async_dispatcher_send(hass, DUTY_STEP_SIGNAL", "duty"),
]


def source(name):
    return open(os.path.join(TREE, "tests", name)).read()


def suite(name):
    """The text of one suite's driver."""
    if name == "pins":
        return textwrap.dedent("""
            import guard_pins as g
            from harness import Results
            R = Results("the group's pins")
            for name, ok in {**g._hot_water_settle_pins(), **g._hot_water_step_pins(), **g._hot_water_row_pins()}.items():
                R.check(name, ok)
            print('END', R.checks, R.failures)
            """)
    if name == "dhw":
        return source("features_dhw.py").split("# --- #4437")[0] + "\nprint('END', R.checks, R.failures)\n"
    if name == "cycle":
        return textwrap.dedent("""
            from heatpump_optimizer import dhw_charges as dc
            from harness import Results
            R = Results("cycle")
            want = (((55.0, 59.5, 58.0), True), ((55.0, 59.4, 58.0), False), ((), False))
            R.check("R12 cycle rows", all(dc.shows_a_cycle([60.0, *e], 60.0) is w for e, w in want))
            print('END', R.checks, R.failures)
            """)
    if name == "model":
        text = source("features_model.py")
        block = text.split("    # The objective's share below is the charge")[1].split("    # Set-point separation")[0]
        tail = "# #5115: the buffer the objective scores" + text.split("# #5115: the buffer the objective scores")[1].split("sys.exit(")[0]
        return textwrap.dedent("""
            import sys
            from dataclasses import replace
            from datetime import datetime
            from types import SimpleNamespace
            from unittest import mock
            import numpy as np
            from harness import Results
            from profiles import solve_inputs as _lx_inputs
            from heatpump_optimizer import optimizer as _tr_opt, thermal_model as _hm_tm
            from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
            _cl_tm, _cl_opt, R = _hm_tm, _tr_opt, Results("the model's own #5115 checks")
            """) + textwrap.dedent("    #" + block) + "\n" + tail + "\nprint('END', R.checks, R.failures)\n"
    return None


def tried(name, began=None):
    """The failed checks of a suite on the tree as it stands, and how it ended."""
    env = dict(os.environ, PYTHONPATH=os.pathsep.join((os.path.join(TREE, "tests"), os.path.join(TREE, "tests/hastub"), os.path.join(TREE, "custom_components"))))
    text = suite(name)
    cmd = [sys.executable, "-c", text] if text else [sys.executable, "tests/block_duty.py"]
    try:
        out = subprocess.run(cmd, cwd=TREE, env=env, capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired:
        return ["ran over 600 s"], 0
    fails = [re.sub(r"\s+\[.*", "", x.strip()[5:]) for x in out.stdout.splitlines() if re.match(r"\s*FAIL\b", x)]
    if text and "END" not in out.stdout or not text and out.returncode and not fails:
        fails.append("stopped: " + (out.stderr.strip().splitlines() or ["?"])[-1][:120])
    return fails, out.stdout.count("\n")


def main():
    i, n = map(int, (sys.argv[2] if len(sys.argv) > 2 else "0/1").split("/"))
    only, also = os.environ.get("ONLY"), os.environ.get("SUITES")  # name parts with ; between, and suites in place of the mutant's own
    mine = [m[:4] + (also or m[4],) for m in MUTANTS if not only or any(part in m[0] for part in only.split(";"))][i::n]
    for name in sorted({s for m in mine for s in m[4].split()}):
        began = time.process_time(), time.time()
        fails, lines = tried(name)
        print(f"null: suite {name} on the head as it stands: {len(fails)} failed, {lines} lines, {time.time() - began[1]:.0f} s {fails[:3]}", flush=True)
    left = 0
    for what, path, old, new, suites in mine:
        full = os.path.join(TREE, path)
        text = open(full).read()
        if text.count(old) != 1:
            print(f"NOT APPLIED ({text.count(old)} sites)  {what}", flush=True)
            continue
        open(full, "w").write(text.replace(old, new))
        try:
            for name in suites.split():
                fails, _ = tried(name)
                if fails:
                    break
        finally:
            open(full, "w").write(text)
        left += not fails
        print(f"{'killed  ' if fails else 'SURVIVED'} {what}" + (f"  <- {len(fails)}: {fails[0][:150]}" if fails else ""), flush=True)
    print(f"RESULT mutants={len(mine)} survived={left}")


if __name__ == "__main__":
    main()
