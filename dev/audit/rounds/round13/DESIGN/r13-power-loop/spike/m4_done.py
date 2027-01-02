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
# KEEP=<minutes>: how long the book of a run that drew more than booked outlives a step the plan has emptied; 0, not at all.
# WHOLE=0: a solve within a step counts that step from the solve, not from the step's start, which the product's solver books from.
# COUNT=open: `done` counts from the run's opening too, not from the last solve.
# TAIL=<minutes>: a rest is ended, and a run booked again before its first booked end is opened, only for what the pump draws in that time
#   at the run's own mean draw; 0, for any rest.
# LONG=<steps>: a run booked longer than this as it opens keeps the tree's rule entirely: no book, no tail, nothing told to the solver, until
#   it stops and its booked end has passed.
# AHEAD=1: where the water, rising as it did over the last RISE minutes, would pass the target's ceiling before the kWh are in, the pump
#   would reach its own stop first; from then on the tree's loop, which turns it down, writes until they are; 0, today's target all the way.
# OVER=<K>: by how much it would pass the ceiling.
# CEIL=<K>: that is looked for from this far under the ceiling on (99, always). LEARN=1: always, once the pump has stopped by itself in a run.
# EARLY=<minutes>: hand over to the tree's loop as well where the kWh are in by more than that many minutes of the booked draw ahead of the plan; 0, never.
# PACE=0: a slow meter or return temperature does not suspend the rule (LIMIT_S).
# METER=<m4_rate.py meter>, e.g. hold10: how the power meter reports.
import os
import sys
from datetime import timedelta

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


def run_end(plan, now):
    """The end of the booked run ``now`` is in."""
    end = now
    for at, kw in zip(plan.timestamps, plan.power_schedule):
        if at + timedelta(minutes=m4.STEP_MIN) > now:
            if not kw:
                break
            end = at + timedelta(minutes=m4.STEP_MIN)
    return end


class Pace:
    """How often a source reports: ``slow`` until two gaps in a row were at most LIMIT_S, and again from two in a row over
    it, then until every gap for two hours was fast (at most 0.9 of the limit)."""

    def __init__(self):
        self.at, self.gap, self.good, self.slow, self.since = None, 0.0, 0, True, None

    def take(self, at):
        if at is None or self.at is None or at <= self.at:
            self.at = at or self.at
            return
        last, self.gap = self.gap, (at - self.at).total_seconds()
        self.at = at
        self.good = self.good + 1 if self.gap <= LIMIT_S else 0
        if min(last, self.gap) > LIMIT_S:
            self.slow, self.since = True, at
        elif self.since is not None and self.gap > 0.9 * LIMIT_S:
            self.since = at
        elif self.since is None:
            self.slow = self.slow and self.good < 2
        elif (at - self.since).total_seconds() >= 7200:
            self.slow, self.since = False, None


WHOLE = os.environ.get("WHOLE", "1") == "1"
KEEP = int(os.environ.get("KEEP", "0"))
COUNT = os.environ.get("COUNT", "solve")
LONG = int(os.environ.get("LONG", "32"))
AHEAD, RISE = os.environ.get("AHEAD", "1") == "1", float(os.environ.get("RISE", "5"))
OVER = float(os.environ.get("OVER", "8"))
CEIL = float(os.environ.get("CEIL", "8"))
EARLY = float(os.environ.get("EARLY", "0"))
LEARN = os.environ.get("LEARN", "1") == "1"
TAIL = float(os.environ.get("TAIL", "10"))
LIMIT_S, PACE = 120.0, os.environ.get("PACE", "1") == "1"


def paced(held, inp, keep):
    """Whether both the power meter and the return temperature report often enough; ``keep``: the last answer stands."""
    paces = held.__dict__.setdefault("_paces", {rate.METER: Pace(), m4.RET: Pace()})
    for entity, pace in paces.items():
        pace.take(getattr(inp.hass.states.get(entity), "last_reported", None))
    if not keep or "_paced" not in held.__dict__:
        held.__dict__["_paced"] = not PACE or not any(p.slow for p in paces.values())
    return held.__dict__["_paced"]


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


def hot(rec, inp, now, kw):
    """Whether the water would pass the target's ceiling before the booked kWh are in, at the rise and the draw of now."""
    inlet, seen = pa._flow_inlet_c(inp), rec.setdefault("water", [])
    if not kw or inlet is None:
        seen.clear()
        return False
    seen.append((now, inlet))
    while (now - seen[0][0]).total_seconds() > RISE * 60 + 30:
        seen.pop(0)
    hours = (now - seen[0][0]).total_seconds() / 3600
    if hours < RISE / 60 - 0.01:
        return False
    left = rec["booked"] - rec["b0"] + rest_kwh(inp.plan, now) - (rec["drawn"] - rec["d0"])
    return inlet + (inlet - seen[0][1]) / hours * left / kw > pa._heat_ceiling_c(inp.config) + OVER


def feedback(held, inp, now, base, on):
    out = under(held, inp, now, base, on)
    if ARM == "none":
        return out
    rec = held.__dict__.get("_done")
    # the run in force, or the one before: its booked end and whether it was long, both as it opened, and its mean draw
    last = held.__dict__.setdefault("_last", {"until": now, "kw": 0.0, "long": False, "on": False})
    opens = on and not last["on"] and now >= last["until"]
    if opens:
        last["until"] = run_end(inp.plan, now)
        last["long"] = last["until"] - now > timedelta(minutes=LONG * m4.STEP_MIN)
    last["on"] = bool(on)
    held.__dict__["_tail"] = False
    if last["long"] and (on or now < last["until"]):  # today's rule, and nothing beside it
        paced(held, inp, False)
        held.__dict__["_done"] = None
        return out
    if not paced(held, inp, bool(rec and rec["done"])):  # today's behaviour, and no book
        held.__dict__["_done"] = None
        return out
    if not on:  # a pass the loop does not serve ends the run's book, but a pause a solve cut into the run only after KEEP
        if rec is None or not KEEP or pa._step_kw(*((inp.plan,) if PLAIN else (inp,)), now) or rec["drawn"] <= rec["booked"]:
            held.__dict__["_done"] = None
            return out
        rec["idle"] = rec.get("idle") or now
        rec["at"], rec["kw"], rec["done"] = now, 0.0, True
        if (now - rec["idle"]).total_seconds() >= KEEP * 60:
            held.__dict__["_done"] = None
        return out
    if rec is None and not opens and TAIL and now < last["until"] and pa._gate_c(inp) <= inp.state.room_temperature:
        if rest_kwh(inp.plan, now) < TAIL / 60 * last["kw"]:  # a tail of that run, less than the pump draws in its shortest stretch
            held.__dict__["_tail"], held.feedback, last["on"] = True, None, False
            return pa._gate_c(inp)
    if rec is None:
        rec = held.__dict__["_done"] = {"at": now, "drawn": 0.0, "booked": 0.0, "done": False, "kw": 0.0, "hours": 0.0, "loop": False}
    rec["idle"] = None
    hours = min((now - rec["at"]).total_seconds(), pa.FEEDBACK_WINDOW.total_seconds() if hasattr(pa, "FEEDBACK_WINDOW") else 180) / 3600
    kw = inp.measured_power_kw
    kw = 0.0 if kw is None or kw < pa.ran_kw(inp) else float(kw)
    rec["drawn"] += rec["kw"] * hours
    rec["hours"] += hours if rec["kw"] else 0.0
    rec["booked"] += (pa._step_kw(inp.plan, now) if PLAIN else pa._step_kw(inp, now) or 0.0) * hours
    rec["at"], rec["kw"] = now, kw
    if LEARN and rec["hours"] and not kw and not rec["done"]:
        held.__dict__["_stopped"] = True  # the pump reached its own stop on this rule's target
    solve = held.__dict__.get("_solve"), getattr(inp.plan, "_solve", 0)  # a new plan has seen the room: its book starts empty
    if "d0" not in rec or solve[0] != solve[1] and COUNT == "solve":
        held.__dict__["_solve"], rec["d0"], rec["b0"] = solve[1], rec["drawn"], rec["booked"]
        if solve[0] != solve[1] and WHOLE:
            at = [t for t in inp.plan.timestamps if t <= now][-1]
            rec["b0"] -= (pa._step_kw(*((inp.plan,) if PLAIN else (inp,)), now) or 0.0) * (now - at).total_seconds() / 3600
    if rec["hours"]:
        last["kw"] = rec["drawn"] / rec["hours"]
    least = TAIL / 60 * last["kw"]
    if rec["done"]:
        rec["done"] = rec["booked"] < rec["drawn"] or bool(TAIL) and rec["booked"] + rest_kwh(inp.plan, now) - rec["drawn"] < least
    else:
        rec["done"] = rec["drawn"] - rec["d0"] >= rec["booked"] - rec["b0"] + rest_kwh(inp.plan, now)
    if TRACE:
        print(now.strftime("%H:%M"), {k: round(v, 2) if isinstance(v, float) else v for k, v in rec.items() if k != "at"}, out)
    rests = ARM == "done" or pa._gate_c(inp) <= inp.state.room_temperature  # what the gate can stop
    if EARLY and rec["drawn"] - rec["d0"] - (rec["booked"] - rec["b0"]) > EARLY / 60 * (rest_kwh(inp.plan, now) and max(inp.plan.power_schedule)):
        rec["loop"] = True
    if ARM == "open" and rests:
        rec["loop"] = rec.get("loop") or AHEAD and base is not None and (held.__dict__.get("_stopped") or base >= pa._heat_ceiling_c(inp.config) - CEIL) and hot(rec, inp, now, kw)
        if not rec["loop"]:
            held.feedback, out = None, base
    held.__dict__["_rests"] = rec["done"] and rests  # what the solver is told: only a pump the gate does rest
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
if os.environ.get("WATER"):  # the same for the return temperature
    dry = rate.run
    rate.run = lambda *a, **k: dry(*a, water=os.environ["WATER"], **k)

if __name__ == "__main__":
    sys.exit(runs.main())
