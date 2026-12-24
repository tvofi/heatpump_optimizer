# Prototype for the design of R12-SEAM-actuation-feedback part 2: a planned heating run is done when its kWh are in.
# It wraps the `_feedback` of the tree it runs in.
#
#   done:  the kWh the meter read >= the kWh booked, elapsed plus the rest of the run in the plan in force, both counted
#          from the last solve, which has seen the room. The target is then the gate, as in a step that does not heat.
#   again: the kWh booked >= the kWh drawn, both since the run opened; on an unchanged plan that is the run's end.
#
# Metric: m4_runs.py's rows. Command (repository root), with m4_runs.py's arguments:
#   ARM=open ENTITY_MIN=15 PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m4_done.py --set 4x1 --against main1.json
# where main1.json is `ARM=none ENTITY_MIN=15 ... m4_done.py --set 4x1 --json main1.json`.
# ARM: none (null control, m4_runs.py's rows); done (the rule over the tree's loop, everywhere); guard (that, only where
#   the gate is not above the room, so that a resting pump cannot start by itself); open (the proposal: as guard, and
#   where it holds the open-loop target instead of the loop until the kWh are in).
# ENTITY_MIN: the entity's minimum, degC, 25 by default. The gate on a Return set-point is that, never under 20.
# RESOLVE=<minutes>: re-solve; the rest of the run loses the kWh drawn past the plan in whole steps, from its end
#   (CREDIT=1, the default), or is booked again in full (CREDIT=0, a solver blind to them).
# PLAIN_LOOP=1: the loop of handoff-wip/r12-fix-actuation-feedback-r2 without `loop_room`.
# METER=<m4_rate.py meter>, e.g. hold10: how the power meter reports.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_runs as runs  # noqa: E402

rate, arms, m4 = runs.rate, runs.arms, runs.m4
pa = arms.pa
ARM = os.environ.get("ARM", "done")
RESOLVE, CREDIT = int(os.environ.get("RESOLVE", "0")), os.environ.get("CREDIT", "1") == "1"
under = pa._feedback
if "ENTITY_MIN" in os.environ:
    arms.BASE["entity_min"] = int(os.environ["ENTITY_MIN"])
TRACE = os.environ.get("TRACE")


def rest_kwh(plan, now):
    """kWh booked from ``now`` to the end of the booked run it is in."""
    out, step = 0.0, m4.STEP_MIN / 60
    for at, kw in zip(plan.timestamps, plan.power_schedule):
        left = min(step, (at - now).total_seconds() / 3600 + step)
        if left <= 0:
            continue
        if not kw:
            break
        out += kw * left
    return out


def feedback(held, inp, now, base, on):
    out = under(held, inp, now, base, on)
    if ARM == "none":
        return out
    rec = held.__dict__.get("_done")
    if not on:  # any pass the loop does not serve ends the run's book
        held.__dict__["_done"] = None
        return out
    if rec is None:
        rec = held.__dict__["_done"] = {"at": now, "drawn": 0.0, "booked": 0.0, "done": False, "kw": 0.0}
    hours = min((now - rec["at"]).total_seconds(), pa.FEEDBACK_WINDOW.total_seconds() if hasattr(pa, "FEEDBACK_WINDOW") else 180) / 3600
    kw = inp.measured_power_kw
    kw = 0.0 if kw is None or kw < pa.ran_kw(inp) else float(kw)
    rec["drawn"] += rec["kw"] * hours
    rec["booked"] += (pa._step_kw(inp.plan, now) if PLAIN else pa._step_kw(inp, now) or 0.0) * hours
    rec["at"], rec["kw"] = now, kw
    solve = held.__dict__.get("_solve"), getattr(inp.plan, "_solve", 0)  # a new plan has seen the room: its book starts empty
    if solve[0] != solve[1] or "d0" not in rec:
        held.__dict__["_solve"], rec["d0"], rec["b0"] = solve[1], rec["drawn"], rec["booked"]
    if rec["done"]:
        rec["done"] = rec["booked"] < rec["drawn"]
    else:
        rec["done"] = rec["drawn"] - rec["d0"] >= rec["booked"] - rec["b0"] + rest_kwh(inp.plan, now)
    if TRACE:
        print(now.strftime("%H:%M"), {k: round(v, 2) if isinstance(v, float) else v for k, v in rec.items() if k != "at"}, out)
    rests = ARM == "done" or pa._gate_c(inp) <= inp.state.room_temperature  # what the gate can stop
    if ARM == "open" and rests:
        held.feedback, out = None, base
    if not rec["done"] or not rests:
        return out
    held.feedback = None
    return pa._gate_c(inp)


import inspect  # noqa: E402
PLAIN = "result" in inspect.signature(pa._step_kw).parameters
pa._feedback = feedback

if RESOLVE:
    make = arms.Coord

    class Coord(make):
        """A re-solve every RESOLVE minutes: the booked run in force loses what was drawn past it (CREDIT)."""

        def arbiter_inputs(self):
            now = rate.CLOCK[0]
            m = int((now - m4.T0).total_seconds() // 60)
            if m and m % RESOLVE == 0 and self.__dict__.get("_solved") != m:
                self._solved = self.plan._solve = m
                sched, first = self.plan.power_schedule, m // m4.STEP_MIN
                k = first
                while k < len(sched) and sched[k]:
                    k += 1
                extra = self.plan.__dict__.get("_extra", 0.0)  # kWh drawn past the booked, not yet credited
                if CREDIT:
                    for i in range(k - 1, first - 1, -1):
                        cut = min(extra, sched[i] * m4.STEP_MIN / 60)
                        if cut >= sched[i] * m4.STEP_MIN / 60 - 1e-9:
                            sched[i], extra = 0.0, extra - cut
                    self.plan._extra = extra
            sched = self.plan.power_schedule
            i = min(m // m4.STEP_MIN, len(sched) - 1)
            if sched[i] and self.__dict__.get("_min") != m:
                self._min = m
                self.plan._extra = self.plan.__dict__.get("_extra", 0.0) + ((self.power or 0.0) - sched[i]) / 60
            return super().arbiter_inputs()

    arms.Coord = Coord

if os.environ.get("PLAIN_LOOP"):
    pa.arbiter_record.loop_room = lambda *a, **k: 0.0

if os.environ.get("METER"):
    plain = rate.run
    rate.run = lambda unit, _meter, *a, **k: plain(unit, os.environ["METER"], *a, **k)

if __name__ == "__main__":
    sys.exit(runs.main())
