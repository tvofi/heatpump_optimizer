"""Whose change is it? A radiator thermostat's own behaviour against the design's C6 and the write door's record.

One room, one day, in minutes: `lost`, how long a person's change was written over while it should have stood; `false`, how
long the room was left alone as a person's though nobody had turned it; `writes`, the calls sent. Our command goes out at
08:00 (found 21.0, command 22.5); the event comes at 12:00; the room's day runs 06:00 to 22:00; what ends is written again.
C6       the approved design (r13-per-room-r5): a reading that is neither our command nor the value before it is a person's;
         a rise not reported is sent again each cycle of 30 min; a person's change stands to the boundary, 2 h at least.
door     write_record.Standing of the tree under test, turned by hand, fed each change and asked each minute; what it calls
         theirs stands while it does, to the boundary at most.
door+    the same and two rules. R1: the first value shown after a write that is none we sent is the thermostat's form of it,
         when it is within half a degree of it, or comes within 2 min and lies between the value before and it (its own limit).
         R2: back from an outage with a value that is neither ours nor one from before ours, it was turned meanwhile.
Run from the root of a tree with the door: PYTHONPATH=tests/hastub python3 who.py
"""
import os
import sys
import types

sys.path[:0] = [os.path.join(os.getcwd(), "custom_components"), os.path.join(os.getcwd(), "tests")]
from heatpump_optimizer import write_record as W  # noqa: E402

DAY, AT, EV, FOUND, CMD, BOUNDS, TOL = 1440, 480, 720, 21.0, 22.5, (360, 1320, 1800), 0.05


def until_of(t):
    return max(min(b for b in BOUNDS if b > t), t + 120)


class Device:
    """What a thermostat shows, minute by minute."""

    def __init__(s, grid=0.1, top=30.0, delay=1, wake=0, deaf=0, holds=0, events=()):
        s.grid, s.top, s.delay, s.wake, s.deaf, s.holds, s.events = grid, top, delay, wake, deaf, holds, events
        s.show = s.held = FOUND
        s.queue = []

    def write(s, t, v):
        if s.deaf:  # the integration shows the value at once, the device has not heard it and reports its own later
            s.deaf -= 1
            s.queue += [(t + 1, v), (t + 1 + s.holds, s.held)]
        elif s.wake:  # a sleeping device takes the newest command when it wakes
            s.queue = [((t // s.wake + 1) * s.wake, v)]
        else:
            s.queue.append((t + s.delay, v))

    def step(s, t):
        """The changes of this minute: (value or None for away, by a signed-in person)."""
        out = []
        for at, v in [q for q in s.queue if q[0] <= t]:
            s.queue.remove((at, v))
            v = min(round(round(v / s.grid) * s.grid, 3), s.top)
            if v != s.show:
                out.append((v, False))
            s.show = s.held = v
        for at, kind, v in s.events:
            if at != t:
                continue
            if kind in ("away", "unseen"):  # unseen: turned while nobody hears it
                out += [(None, False)] if kind == "away" else []
                continue
            s.show = s.held if v is None else v
            if kind != "window":
                s.held = s.show
            out.append((s.show, kind == "app"))
        return out


STATE = types.SimpleNamespace(context=types.SimpleNamespace(user_id=None))


def run(rule, dev, plan):
    st, sent = W.Standing(), []
    shown, was_away, cmd, before = FOUND, False, None, FOUND
    person, until, wish, wish_until = False, 0, None, 0
    writes = lost = false = 0
    last = -1

    def write(t, again=False):
        nonlocal writes, last
        writes, last = writes + 1, t
        st.note(cmd, t * 60.0, None if was_away else shown, by_hand=True)
        sent.append(cmd)
        dev.write(t, cmd)
    for t in range(DAY):
        for v, app in dev.step(t):
            away, old = v is None, None if was_away else shown
            if not away and sent:
                if rule == "door+" and all(abs(v - x) > TOL for x in sent):
                    low, high = sorted((before, sent[-1]))
                    if abs(v - sent[-1]) <= 0.5 or (low < v < high and t - last <= 2):
                        st.written = cmd = v
                        sent.clear()
                elif abs(v - sent[-1]) <= TOL:
                    sent.clear()
            st.saw(old, v, app, away, TOL, t * 60.0)
            if rule == "door+" and was_away and not away and all(x is None or abs(v - x) > TOL for x in (st.written, st.before, st.earlier)):
                st.theirs, st.gone = True, False  # R2
            was_away, shown = away, shown if away else v
        for at, kind, v in dev.events:
            if at == t and kind in ("hand", "app", "unseen"):
                wish, wish_until = v, until_of(t)
        if wish is not None and t >= wish_until:
            wish = None
        if person and t >= until:  # the change has had its time: our command again
            person = False
            if abs(shown - cmd) > TOL and not was_away:
                before = shown
                write(t)
        if t in plan:
            cmd, before = plan[t], shown
            if not person and not was_away:
                write(t)
        if cmd is not None and not was_away:
            if rule == "C6":
                if not person and abs(shown - cmd) > TOL and abs(shown - before) > TOL:
                    person, until = True, until_of(t)
                elif not person and abs(shown - cmd) > TOL and t % 30 == 0 and t > last:
                    write(t)
            else:
                again = st.resend(STATE, shown, TOL, t * 60.0)
                if st.theirs and not person:
                    until = until_of(t)
                person = st.theirs
                if again:
                    write(t)
        lost += wish is not None and not was_away and abs(shown - wish) > TOL
        false += person and wish is None
    return writes, lost, false


P = {AT: CMD}
CASES = [
    ("control: nothing happens", {}, P),
    ("control: turned to 19.0 at the wheel", dict(events=[(EV, "hand", 19.0)]), P),
    ("turned back to the found 21.0 at the wheel", dict(events=[(EV, "hand", FOUND)]), P),
    ("turned to 19.0 one minute after our write", dict(events=[(AT + 2, "hand", 19.0)]), P),
    ("turned to 19.0, away 10 min, back with 19.0", dict(events=[(EV, "hand", 19.0), (EV + 5, "away", None), (EV + 15, "back", 19.0)]), P),
    ("away 10 min, turned to 19.0 meanwhile", dict(events=[(EV, "away", None), (EV + 5, "unseen", 19.0), (EV + 10, "back", 19.0)]), P),
    ("holds 0.5, states 0.1: 22.3 reads 22.5", dict(grid=0.5), {AT: 22.3}),
    ("holds 1.0, states 0.5: 22.5 reads 22.0", dict(grid=1.0), P),
    ("its own limit of 22, not stated", dict(top=22.0), P),
    ("its own limit of 22, not stated, command 24", dict(top=22.0), {AT: 24.0}),
    ("window rule: 12 for 30 min, back to ours", dict(events=[(EV, "window", 12.0), (EV + 30, "end", CMD)]), P),
    ("window rule: 12 for 30 min, back to its 21.0", dict(events=[(EV, "window", 12.0), (EV + 30, "end", FOUND)]), P),
    ("own schedule: 19 at 12:00, 21 at 16:00", dict(events=[(EV, "schedule", 19.0), (960, "schedule", FOUND)]), P),
    ("restarts: away 5 min, back with 21.0", dict(events=[(EV, "away", None), (EV + 5, "back", FOUND)]), P),
    ("wakes every 20 min", dict(wake=20), {AT + 1: CMD}),
    ("answers after 20 min, two commands 5 min apart", dict(delay=20), {AT: CMD, AT + 5: 23.0}),
    ("shown at once, not heard, corrected after 5 min", dict(deaf=1, holds=5), P),
]
RULES = ("C6", "door", "door+")
if __name__ == "__main__":
    print(f"{'':50s}" + "".join(f"{r:>20s}" for r in RULES))
    print(f"{'behaviour':50s}" + f"{'writes lost false':>20s}" * 3)
    for name, kw, plan in CASES:
        print(f"{name:50s}" + "".join("%9d%5d%6d" % run(rule, Device(**kw), plan) for rule in RULES))
