"""Prototype of the one closing date, and its back-test. Standard library only; reads points.json beside it.

one_date.py --test   the tables        one_date.py --now   the date for the newest point        one_date.py --self-test
Every constant is marked GIVEN (from the brief or durations.json) or SEEN (chosen with rounds 10 and 11 in view).
"""
import datetime as dt
import json
import math
import os
import statistics as st
import sys

WIN = 72.0            # GIVEN, hours
CLOSE_H = 3.0         # GIVEN, durations.json closure_lead_minutes + stamp_lead_minutes
RUN_H = 1.0           # GIVEN, one full run on main, durations.json ci fast (3.14) 55 min
FULL = 0.70           # GIVEN, the share the 80 % date must hold
SHARE = 0.80          # GIVEN, the share the span is fitted to
LAST = 120.0          # GIVEN, "last five days"
APART = 1 / 3         # GIVEN, parts that differ by more give a span over both
FEW = 5               # GIVEN, batches in the present way of working
STALE = 6.0           # GIVEN, hours


def closing(p):       # the closing work: the lead, plus the failed runs expected before one passes
    ok = max(p["main_ok"] or 0.0, 0.1)            # SEEN: floor, or one bad window gives an infinite date
    return CLOSE_H + (1 / ok - 1) * RUN_H


# Each rule: the hours left at a point, or None. `rate` is groups an hour that left the open set in 72 h.
def rate(p): return p["out72"] / WIN
def base(p): return p["open"] / rate(p) if p["out72"] else None
def part1(p): return (p["open"] + p["in72"]) / rate(p) + closing(p) if p["out72"] else None


def part2(p):
    """The open list in order. Slots, by Little's law, are merges x lead / 72, so the list empties at the measured rate and only
    the longest chain can make it longer. New work keeps arriving at the 72 h rate until the list is empty."""
    net = (p["out72"] - p["in72"]) / WIN
    if net <= 0 or not p["lead_h"]:
        return None
    parts = max(1.0, p["merges72"] / p["out72"]) * (1 + p["repair"])
    return max(p["open"] / net, p["chain"] * p["lead_h"] * parts) + closing(p)


def later(p):
    a, b = part1(p), part2(p)
    return None if a is None or b is None else max(a, b)


def net_free(p): return part2(p) if part2(p) is not None else part1(p)
RULES = {"base": base, "part 1": part1, "part 2": part2, "later of both": later}


def reasons(p):       # what the roster and main can answer at that clock; the other reasons have no record in rounds 10 and 11
    out = []
    if p["stranded"]: out.append("carry")
    if p["in72"] > p["out72"]: out.append("inflow")
    if p["merges72"] < FEW: out.append("few")
    if p["age_h"] > STALE: out.append("stale")
    return out


def left(p): return (p["close"] - p["t"]) / 3600


def quant(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, max(0, math.ceil(q * len(xs)) - 1))]


def factor(rule, P):  # the multiple of the predicted hours that SHARE of a round's points stayed inside
    return quant([left(p) / rule(p) for p in P if rule(p)], SHARE)


def twice(rule, P, k=1.0):
    """Points at which the first date has been passed twice in a row: the date in force is set, passed with the round open,
    set again and passed again. The next 72 h then carry no date."""
    out, due, missed, hold = set(), None, 0, 0
    for p in P:
        if p["t"] < hold:
            out.add(p["t"])
            continue
        if due is not None and p["t"] > due:
            missed, due = missed + 1, None
            if missed == 2:
                missed, hold = 0, p["t"] + WIN * 3600
                out.add(p["t"])
                continue
        if due is None and rule(p):
            due = p["t"] + k * rule(p) * 3600
    return out


def score(rule, P, f, gate=None, k=1.0):
    """rule, points, span factor -> (dated, typical miss h, signed miss h, share the 80 % date held)."""
    D = [(k * rule(p), left(p)) for p in P if rule(p) and not (gate and gate(p))]
    if not D:
        return 0, None, None, None
    return (len(D), st.median(abs(a - b) for a, b in D), st.median(a - b for a, b in D), sum(f * a >= b for a, b in D) / len(D))


def row(*c): print("| " + " | ".join("-" if x is None else f"{x:.0f}" if isinstance(x, float) and abs(x) >= 10 else f"{x:.2f}" if isinstance(x, float) else str(x) for x in c) + " |")


def split(P): return {"middle": [p for p in P if left(p) > LAST], "last 5 d": [p for p in P if left(p) <= LAST]}


def test():
    A = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "points.json")))
    T = {n: [p for p in A if p["round"] == n and p["full_window"]] for n in (10, 11)}
    for n in T: print(f"round {n}: {len(T[n])} points with a full 72 h behind them, of {sum(p['round'] == n for p in A)}")
    other = {10: 11, 11: 10}
    print("\nA. Every point a rule can answer, no refusals. Span factor from the OTHER round, two rounds in all.")
    row("rule", "round", "part", "points", "dated", "typical miss h", "signed miss h", "held x1", "factor", "held")
    row(*["---"] * 10)
    for name, r in RULES.items():
        for n in T:
            f = factor(r, T[other[n]])
            for part, P in split(T[n]).items():
                d, m, s, h = score(r, P, f)
                row(name, n, part, len(P), d, m, s, score(r, P, 1.0)[3], f, h)
    print("\nB. Null controls that read no roster (from the other round only).")
    row("rule", "round", "part", "dated", "typical miss h", "signed miss h", "held"); row(*["---"] * 7)
    span = {n: (T[n][0]["close"] - T[n][0]["opened"]) / 3600 for n in T}
    for n in T:
        o = other[n]
        same = lambda p, L=span[o]: max(CLOSE_H, L - (p["t"] - p["opened"]) / 3600)
        med = st.median(left(p) for p in T[o])
        flat = lambda p, m=med: m
        for name, r in (("as long as the other round", same), ("always the other round's median left", flat)):
            for part, P in split(T[n]).items():
                d, m, s, h = score(r, P, factor(r, T[o]))
                row(name, n, part, d, m, s, h)
    print("\nC. The refusals, each alone, and what is left (rule: later of both).")
    row("round", "part", "points", "carry", "inflow", "few", "stale", "passed twice", "any", "dated"); row(*["---"] * 10)
    for n in T:
        tw = twice(net_free, T[n])
        for part, P in split(T[n]).items():
            c = {k: sum(k in reasons(p) for p in P) for k in ("carry", "inflow", "few", "stale")}
            t2 = sum(p["t"] in tw for p in P)
            a = sum(bool(reasons(p)) or p["t"] in tw for p in P)
            row(n, part, len(P), c["carry"], c["inflow"], c["few"], c["stale"], t2, a, len(P) - a)
    print("\nD. With the refusals. Factor from the other round's points that were not refused, then from this round (own).")
    row("rule", "round", "part", "dated", "typical miss h", "signed miss h", "factor", "held", "own factor", "held own"); row(*["---"] * 10)
    for name, r in RULES.items():
        ok = {}
        for n in T:
            tw = twice(r, T[n])
            ok[n] = [p for p in T[n] if not reasons(p) and p["t"] not in tw and r(p)]
        for n in T:
            f = factor(r, ok[other[n]]) if ok[other[n]] else None
            g = factor(r, ok[n]) if ok[n] else None
            for part, P in split(ok[n]).items():
                d, m, s, h = score(r, P, f or 1.0)
                row(name, n, part, d, m, s, f, h, g, score(r, P, g or 1.0)[3])
    print("\nE. How often the two parts differ by more than a third, both answering.")
    for n in T:
        B = [(part1(p), part2(p)) for p in T[n] if part1(p) and part2(p)]
        print(f"round {n}: {sum(abs(a - b) > APART * max(a, b) for a, b in B)} of {len(B)}; chain longer than the queue in "
              f"{sum(p['chain'] * p['lead_h'] * max(1, p['merges72'] / p['out72']) * (1 + p['repair']) > p['open'] / ((p['out72'] - p['in72']) / WIN) for p in T[n] if part2(p))}")

    print("\nF. The same points for every rule (part 2 answers). D2 beyond D1 = what the span costs, in hours.")
    row("rule", "round", "part", "points", "typical miss h", "held", "D2 beyond D1 h"); row(*["---"] * 7)
    X = dict(RULES)
    X["part 2, no chain"] = lambda p: p["open"] / ((p["out72"] - p["in72"]) / WIN) + closing(p)
    X["part 2, no closing work"] = lambda p: part2(p) - closing(p)
    X["part 2, no repair rate"] = lambda p: part2({**p, "repair": 0.0})
    C = {n: [p for p in T[n] if part2(p)] for n in T}
    for name, r in list(X.items()) + [("other round's median left", None)]:
        for n in T:
            med = st.median(left(p) for p in C[other[n]])
            q = r or (lambda p, m=med: m)
            f = factor(q, C[other[n]])
            for part, P in split(C[n]).items():
                d, m, s, h = score(q, P, f)
                row(name, n, part, d, m, h, st.median((f - 1) * q(p) for p in P))
    print("\nG. Does a refusal mark the worse points? Typical miss h of part 2 where it answers, refused against not.")
    row("round", "reason", "refused: points", "refused: miss h", "not refused: points", "not refused: miss h"); row(*["---"] * 6)
    for n in T:
        for why in ("carry", "stale"):
            a, b = [p for p in C[n] if why in reasons(p)], [p for p in C[n] if why not in reasons(p)]
            row(n, why, len(a), score(part2, a, 1)[1], len(b), score(part2, b, 1)[1])
    print(f"\nH. The rule as designed: later of both, every refusal, 80 % date at {SPAN} x (SEEN: in sample). The share needed is {FULL}.")
    row("round", "part", "points", "no date", "dated", "typical miss h", "signed miss h", "80 % date held", "D2 beyond D1 h"); row(*["---"] * 9)
    for n in T:
        tw = twice(later, T[n])
        out = lambda p: bool(reasons(p)) or p["t"] in tw
        for part, P in {**split(T[n]), "all": T[n]}.items():
            d, m, s, h = score(later, P, SPAN, gate=out)
            row(n, part, len(P), len(P) - d, d, m, s, h, st.median((SPAN - 1) * later(p) for p in P if later(p) and not out(p)) if d else None)


SPAN = 1.65           # SEEN: the larger round's 80 % factor of table A, later of both (1.64 and 1.62), rounded up


def date_of(p, unchecked=(), audit=(), twice_passed=False):
    """THE date: always a pair or a reason, so no caller can show the first date alone."""
    R = {"carry": "a closed group has an unmarked carry", "inflow": "more work came in than went out over 72 hours",
         "few": "fewer than five batches in the present way of working", "stale": "the roster is older than 6 hours"}
    why = [R[k] for k in reasons(p)]
    if unchecked: why.append(f"{len(unchecked)} unfinished groups are not checked")
    if audit: why.append("a closure audit is open")
    if twice_passed: why.append("the first date was passed twice in a row")
    a, b = part1(p), part2(p)
    if not why and (a is None or b is None): why.append("nothing went out over 72 hours")
    at = lambda h: p["t"] + h * 3600
    if why:
        return {"date": None, "why": why, "next_attempt": at(6)}
    d1, d2 = max(a, b), SPAN * max(a, b)
    lo = min(a, b) if abs(a - b) > APART * max(a, b) else d1
    return {"date": (at(d1), at(d2)), "earliest": at(lo), "parts": {"roster": at(a), "list": at(b)}}


def day(t, now):      # a clock time only inside the next day
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%-d %B" if t - now > 86400 else "%-d %B %H:%M UTC")


CAUSE = (("in72", "new work"), ("out72", "the closing rate"), ("open", "the open groups"), ("chain", "the longest chain"),
         ("lead_h", "the time to merge"), ("merges72", "the time to merge"), ("repair", "repairs"), ("main_ok", "failed runs on main"))


def because(old, new):
    """The input whose change alone moves the date most, from yesterday's facts."""
    was = later(old)
    move = lambda k: abs((later({**old, k: new[k]}) or 1e9) - was)
    return dict(CAUSE)[max((k for k, _ in CAUSE), key=move)]


def text(p, old=None, **kw):
    r = date_of(p, **kw)
    if r["date"] is None:
        return f"no date: {'; '.join(r['why'])}. Next attempt {day(r['next_attempt'], p['t'])}"
    d1, d2 = r["date"]
    s = f"most likely {day(d1, p['t'])}, 80 % by {day(d2, p['t'])}"
    if r["earliest"] < d1: s += f" (the two parts differ: {day(r['earliest'], p['t'])} to {day(d1, p['t'])})"
    if old and date_of(old)["date"]:
        n = round((d1 - date_of(old)["date"][0]) / 86400)
        s += ", as yesterday" if n == 0 else f", {abs(n)} days {'later' if n > 0 else 'earlier'} than yesterday because of {because(old, p)}"
    return s


def now():
    A = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "points.json")))
    p = [x for x in A if x["round"] == 12][-1]
    print(f"at {day(p['t'], p['t'])}: {text(p)}")
    print(f"for the design only, the parts behind that: roster {part1(p) and round(part1(p))} h, list {part2(p) and round(part2(p))} h")


def self_test():
    g = dict(round=0, t=1_800_000_000, close=None, opened=0, full_window=True, age_h=1.0, open=20, chain=2, stranded=0, in72=10, out72=30,
             merges72=30, lead_h=10.0, repair=0.1, main_ok=0.5)
    bad = []
    def ok(name, x):
        print("ok" if x else "FAIL", name)
        if not x: bad.append(name)
    ok("null: a sound point has a date and it is a pair", len(date_of(g)["date"]) == 2 and "80 %" in text(g))
    for k, v, w in (("stranded", 1, "carry"), ("in72", 31, "more work"), ("merges72", 4, "five batches"), ("age_h", 6.1, "older"), ("out72", 0, "72 hours")):
        ok(f"no date when {k}={v}", date_of({**g, k: v, **({"in72": 0} if k == "out72" else {})})["date"] is None and w in text({**g, k: v, **({"in72": 0} if k == "out72" else {})}))
    ok("null: at each bound there is a date", all(date_of({**g, **c})["date"] for c in ({"merges72": 5}, {"age_h": 6.0}, {"in72": 29})))
    ok("no date: unchecked, audit, passed twice", all(date_of(g, **c)["date"] is None for c in ({"unchecked": ["X"]}, {"audit": ["X"]}, {"twice_passed": True})))
    ok("no clock time more than a day ahead", ":" not in day(g["t"] + 90000, g["t"]) and ":" in day(g["t"] + 3600, g["t"]))
    ok("the cause named is the one that moved", because(g, {**g, "in72": 20}) == "new work" and because(g, {**g, "out72": 20}) == "the closing rate")
    ok("later than yesterday is said, with the cause", "later than yesterday because of new work" in text({**g, "in72": 22}, old=g))
    ok("the later part counts", date_of(g)["date"][0] == max(date_of(g)["parts"].values()))
    P = [{**g, "t": g["t"] + i * 21600} for i in range(60)]
    ok("passed twice in a row fires on a date that never arrives", bool(twice(lambda p: 12.0, P)) and not twice(lambda p: 9999.0, P))
    print("RESULT", "FAILED" if bad else "ok"); return 1 if bad else 0


if __name__ == "__main__":
    sys.exit({"--test": test, "--now": now, "--self-test": self_test}[sys.argv[1] if len(sys.argv) > 1 else "--test"]() or 0)
