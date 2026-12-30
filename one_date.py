"""Prototype of R13-PLAN-one-date, second version, and its back-test. Standard library, and roster_lib.py for the git part.

one_date.py --test       the tables, from points.json beside it
one_date.py --now        the text for round 12's newest point
one_date.py --self-test  the rule's cases, and closing_facts on a small roster history in a temporary repository
GIVEN: from the brief or durations.json. SEEN: chosen with rounds 10 and 11 in view.
"""
import datetime as dt
import json
import math
import os
import re
import statistics as st
import subprocess
import sys
import tempfile

WIN = 72              # GIVEN, hours
CLOSE_H = 3.0         # GIVEN, durations.json closure_lead_minutes + stamp_lead_minutes
STALE = 6.0           # GIVEN, hours
SHARE, NEED, LAST = 0.80, 0.70, 120.0  # GIVEN: the share the span is fitted to, the share it must hold, "last five days"
SPAN = 1.65           # SEEN, from version 1
HERE = os.path.dirname(os.path.abspath(__file__))
# How a merged group with an unmarked carry is read. written: `done` is closed, `carries-open` is open, as rounds 10 to 12 wrote them.
# derived: every such group is open (what the derived-done group makes of round 13). merged: every such group is closed and only owes the carry.
READINGS = ("written", "derived", "merged")


# ---------------------------------------------------------------- the facts, from git
def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, check=True).stdout


def lib():
    sys.path.insert(0, "tools/audit/seat")
    import roster_lib
    return roster_lib


def path(n): return f"dev/programme/rosters/wave-r{n}-groups.json"


def history(repo, ref, n):
    return sorted((int(t), c) for t, c in (x.split() for x in git(repo, "log", "--first-parent", "--format=%ct %H", ref, "--", path(n)).splitlines()))


def merges(repo, since, main="origin/main"):
    """(merge time, hours from first commit, is a repair) per fix merge on main since `since`."""
    out = []
    for x in git(repo, "log", "--first-parent", f"--since={since}", "--format=%ct|%P|%s", main).splitlines():
        t, p, s = x.split("|", 2)
        p = p.split()
        if len(p) > 1 and "/fix/" in s:
            o = git(repo, "log", "--no-merges", "--format=%at", f"{p[0]}..{p[1]}").split()
            if o:
                out.append((int(t), (int(t) - min(map(int, o))) / 3600, bool(re.search(r"hotfix|main-red|main-green|repair|late-fix", s))))
    return sorted(out)


def state(roster, legacy, reading):
    """todo: the open batches. fin: finished work. strand: (group, text) of each unmarked carry on a closed batch."""
    R = lib()
    G = R.groups_of(roster)
    op = {k for k in G if R.is_open(G[k])}
    post = R.post_closure_groups(G, op)
    owes = {k: {G[k]["carry"][i] for i in R.pending_carries(G[k], legacy)} for k in G}
    stage = {k: (G[k].get("resume") or {}).get("stage") for k in G}
    merged = {k for k in G if stage[k] == "carries-open" and R.SHA_RE.match(str(G[k]["resume"].get("commit") or ""))}
    fin = {k for k in G if stage[k] in R.DONE_STAGES} | {k for k in merged if reading == "merged" or not owes[k]}
    if reading == "derived":
        fin -= {k for k in fin if owes[k]}
    shut = fin | {k for k in G if k not in op and stage[k] not in R.DONE_STAGES}
    todo = set(G) - shut - post
    depth = {}

    def d(k, seen=()):
        if k not in depth:
            depth[k] = 1 + max((d(a, (*seen, k)) for a in G[k].get("after") or [] if a in todo and a not in seen and a != k), default=0)
        return depth[k]
    return {"todo": todo, "fin": fin, "strand": {(k, c) for k in shut for c in owes[k] if isinstance(c, str)}, "chain": max(map(d, todo), default=0),
            "waiting": sum(stage[k] in ("not-started", "queued", "planned", "design") for k in todo),
            "closeout": max((stage[k] or "" for k in G if re.search(r"R\d+-CLOSEOUT-CLEANUP", k) and f"R{str(roster.get('session'))[1:]}-" in k), default="")}


def closing_facts(repo, ref, n, at, reading="merged", H=None, M=None, cache=None, first=None):
    """Two roster states, `at` and 72 h before it, and main's fix merges between them. How often the roster was written in between does not matter."""
    H, M, cache = H or history(repo, ref, n), merges(repo, at - WIN * 3600) if M is None else M, {} if cache is None else cache
    if "legacy" not in cache:
        cache["legacy"] = lib().read_legacy(repo, path(n))

    def on(t):
        c = [x for x in H if x[0] <= t] or H[:1]
        k = (c[-1][1], reading)
        if k not in cache:
            cache[k] = state(json.loads(git(repo, "show", f"{k[0]}:{path(n)}")), cache["legacy"], reading)
        return c[-1][0], cache[k]
    (wrote, now), (_, then) = on(at), on(at - WIN * 3600)
    out = then["todo"] - now["todo"]
    moved = out - now["fin"]
    m = [x for x in M if at - WIN * 3600 < x[0] <= at]
    f = {"t": at, "age_h": round((at - wrote) / 3600, 1), "open": len(now["todo"]), "open_then": len(then["todo"]), "moved": len(moved),
         "closed72": len(now["fin"] - then["fin"]), "chain": now["chain"], "merges72": len(m), "lead_h": round(st.median(x[1] for x in m), 1) if m else None,
         "repair": round(sum(x[2] for x in m) / len(m), 2) if m else 0.0, "carries": len(now["strand"]), "carries72": len(now["strand"] - then["strand"]),
         "carry_groups": sorted({k for k, _ in now["strand"] - then["strand"]}), "names": sorted(now["todo"])}
    if first:         # for the tables only
        f |= {"carries24": len(now["strand"] - on(at - 86400)[1]["strand"]), "carriesStart": len(now["strand"] - on(first)[1]["strand"]),
              "waiting": now["waiting"], "closeout": now["closeout"],
              "carriesNext": sum(not re.search(rf"\bR{n + 1}-|\bround.?{n + 1}\b", c, re.I) for _, c in now["strand"] - then["strand"])}
        del f["names"]
    return f


# ---------------------------------------------------------------- the rule
def fall(p): return p["open_then"] - p["open"] - p["moved"]     # a move out shortens the list and adds nothing to the rate


def early(p):         # E, the simple rule: open batches over the batches finished in 72 h
    return p["open"] / (p["closed72"] / WIN) if p["closed72"] else None


def likely(p, chain=1, repair=1, close=CLOSE_H, moves=0):     # D1, in hours
    f = fall(p) + (p["moved"] if moves else 0)
    if f <= 0 or not p["lead_h"]:
        return None
    parts = max(1.0, p["merges72"] / p["closed72"]) if p["closed72"] else 1.0
    return max(p["open"] / (f / WIN), chain * p["chain"] * p["lead_h"] * parts * (1 + repair * p["repair"])) + close


CARRY = {"any (version 1)": "carries", "not there at the round's first point": "carriesStart", "not there 72 h ago": "carries72", "not there 24 h ago": "carries24", "not there 72 h ago, text naming the next round let through": "carriesNext", "never": None}


def reasons(p, carry="carries72"):
    out = []
    if carry and p[carry]: out.append("carry")
    if fall(p) <= 0: out.append("inflow")
    if p["age_h"] > STALE: out.append("stale")
    return out


def checked_why(group, now):
    """Why an open batch's check against main does not count, or None. `resume.checked` is `<main sha> <epoch>`; roster_edit.py writes it and
    clears it when it edits the batch's `files`. It ends after 72 h."""
    c = (group.get("resume") or {}).get("checked")
    if not c: return "never checked"
    return "checked more than 72 hours ago" if now - int(c.split()[1]) > WIN * 3600 else None


def date_of(p, carry="carries72", unchecked=(), audit=()):
    """THE range, always a pair, or the reasons there is none."""
    g = p.get("carry_groups") or []
    R = {"carry": f"{p[carry] if carry else 0} unmarked carries less than 72 hours old on {len(g)} closed batches ({', '.join(g)})",
         "inflow": "at least as much work came in as was finished over 72 hours", "stale": "the roster is older than 6 hours"}
    why = [R[k] for k in reasons(p, carry)]
    if unchecked: why.append(f"{len(unchecked)} open batches are not checked against main ({', '.join(unchecked)})")
    if audit: why.append("a closure audit is open")
    if not why and not p["lead_h"]: why.append("no fix merged on main in 72 hours")
    if why: return {"range": None, "why": why, "next_attempt": p["t"] + 6 * 3600}
    return {"range": (p["t"] + early(p) * 3600, p["t"] + SPAN * likely(p) * 3600), "likely": p["t"] + likely(p) * 3600}


def day(t, now):      # a clock time only inside the next day
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%-d %B" if t - now > 86400 else "%-d %B %H:%M UTC")


CAUSE = {"open": "the open batches", "open_then": "the closing rate", "moved": "batches moved out", "chain": "the longest chain", "lead_h": "the time to merge", "merges72": "the time to merge",
         "closed72": "the time to merge", "repair": "repairs"}


def because(old, new):
    """The input whose change alone moves the date most, from yesterday's facts."""
    return CAUSE[max(CAUSE, key=lambda k: abs((likely({**old, k: new[k]}) or 1e9) - likely(old)))]


def text(p, old=None, **kw):
    r, n = date_of(p, **kw), p["open"]
    tail = f" {n} batches open" + (": " + ", ".join(p["names"]) if p.get("names") else "") + "."
    if r["range"] is None: return f"No date: {'; '.join(r['why'])}. Next attempt {day(r['next_attempt'], p['t'])}." + tail
    s = f"Closes between {day(r['range'][0], p['t'])} and {day(r['range'][1], p['t'])}"
    if old and (was := date_of(old))["range"]:
        d = round((r["range"][1] - was["range"][1]) / 86400)
        s += ", as yesterday" if d == 0 else f", the later date {abs(d)} days {'later' if d > 0 else 'earlier'} than yesterday because of {because(old, p)}"
    return s + "." + tail


# ---------------------------------------------------------------- the back-test
def left(p): return (p["close"] - p["t"]) / 3600
def quant(xs, q): return sorted(xs)[max(0, math.ceil(q * len(xs)) - 1)]
def row(*c): print("| " + " | ".join("-" if x is None else f"{x:.0f}" if isinstance(x, float) and abs(x) >= 10 else f"{x:.2f}" if isinstance(x, float) else str(x) for x in c) + " |")
def head(*c): row(*c); row(*["---"] * len(c))
def parts(P): return {"middle": [p for p in P if left(p) > LAST], "last 5 d": [p for p in P if left(p) <= LAST]}
def share(f, P): return sum(map(f, P)) / len(P) if P else None
def miss(r, P): return float(st.median(abs(r(p) - left(p)) for p in P)) if P else None


def load():
    A = json.load(open(os.path.join(HERE, "points.json")))
    T = {a: {n: [{**r[a], "close": r["close"], "round": n} for r in A if r["round"] == n and r["full_window"]] for n in (10, 11, 12)} for a in READINGS}
    return T


def table(T, rows):
    """One line a rule, round and part. x1.65 is in sample. fwd: the span factor fitted on round 10 and held on round 11. back: the other way round."""
    head("rule", "round", "part", "points", "dated", "typical miss of D1, h", "D2 held, 1.65 (in sample)", "D2 held, other round's factor", "factor, direction", "range held, 1.65", "range held, other factor", "range width, days")
    for name, rule, carry, reading in rows:
        ok = {n: [p for p in T[reading][n] if not reasons(p, carry) and rule(p)] for n in (10, 11)}
        f = {n: quant([left(p) / rule(p) for p in ok[n]], SHARE) if ok[n] else None for n in ok}
        for n in ok:
            k = f[21 - n]
            for part, P in parts(ok[n]).items():
                inn = lambda s: share(lambda p: early(p) <= left(p) <= s * rule(p), P)
                row(name, n, part, len(parts(T[reading][n])[part]), len(P), miss(rule, P), share(lambda p: SPAN * rule(p) >= left(p), P), share(lambda p: k * rule(p) >= left(p), P) if k else None,
                    f"{k:.2f} {'fwd' if n == 11 else 'back'}" if k else None, inn(SPAN), inn(k) if k else None, st.median(SPAN * rule(p) - early(p) for p in P) / 24 if P else None)


def slip(P, key):
    """0018's closure_slip on a series: later moves over days between the day's last points that have a value."""
    last = {}
    for p in P:
        r = date_of(p)
        if r["range"]: last[int((p["t"] - P[0]["t"]) // 86400)] = (p["t"], key(r))
    d = list(last.values())
    return (sum(max(0, b[1] - a[1]) for a, b in zip(d, d[1:])) / (d[-1][0] - d[0][0]), len(d), int((P[-1]["t"] - P[0]["t"]) // 86400) + 1) if len(d) > 1 else (None, len(d), None)


def test():
    T = load()
    W = T["written"]
    print("Rounds 10 and 11, every 6 h with a full 72 h behind the point. Two rounds are two, whatever the number of points.")
    print("Round 10 to round 11 (fwd) is the only test forward in time. 1.65 was chosen with both rounds in view: in sample.")
    print("\nA. The rule as designed, and one change at a time (reading: as the rosters were written).")
    L = lambda **k: (lambda p: likely(p, **k))
    table(T, [("as designed", likely, "carries72", "written"), ("moves counted in the rate", L(moves=1), "carries72", "written"), ("no chain", L(chain=0), "carries72", "written"),
              ("no repair rate", L(repair=0), "carries72", "written"), ("no 3 h", L(close=0), "carries72", "written"), ("simple rule", early, "carries72", "written")])
    print("\nB. The carry refusal: which unmarked carries on closed batches refuse.")
    table(T, [(k, likely, v, "written") for k, v in CARRY.items()])
    print("\nC. Points refused, each reason alone.")
    head("round", "part", "points", *(f"carry: {k}" for k in CARRY if CARRY[k]), "inflow", "of these a tie", "stale", "any (designed)")
    for n in (10, 11):
        for part, P in parts(W[n]).items():
            row(n, part, len(P), *(sum(p[v] > 0 for p in P) for v in CARRY.values() if v), sum(fall(p) <= 0 for p in P), sum(fall(p) == 0 for p in P), sum(p["age_h"] > STALE for p in P), sum(bool(reasons(p)) for p in P))
    print("\nD. How a merged batch that owes an unmarked carry is read. written: `done` is closed. derived: open (round 13, after the derived-done group). merged: closed.")
    table(T, [(a, likely, "carries72", a) for a in READINGS])
    print("\nE. Can anything in the roster tell the end? A marker would need the last five days on one side and the middle on the other.")
    head("fact", "round 10 middle, lowest", "round 10 last 5 d, highest", "round 11 middle, lowest", "round 11 last 5 d, highest", "middle points at or under the last days' highest, r10, r11")
    for name, f in (("open batches", lambda p: p["open"]), ("batches not started", lambda p: p["waiting"]), ("longest chain", lambda p: p["chain"]),
                    ("batches that came in, 72 h", lambda p: p["closed72"] - fall(p)), ("simple rule's hours", lambda p: early(p) or 9999)):
        c = []
        s = []
        for n in (10, 11):
            q = parts(W[n])
            top = max(map(f, q["last 5 d"]))
            c += [min(map(f, q["middle"])), top]
            s.append(f"{sum(f(p) <= top for p in q['middle'])} of {len(q['middle'])}")
        row(name, *[float(x) for x in c], ", ".join(s))
    for n in (10, 11):
        q = {k: sum(p["closeout"] not in ("", "not-started") for p in P) for k, P in parts(W[n]).items()}
        print(f"closeout batch started, round {n}: {q['middle']} of {len(parts(W[n])['middle'])} middle points, {q['last 5 d']} of {len(parts(W[n])['last 5 d'])} in the last five days")
    print("\nF. Null control: a date that reads no roster, the other round's median hours left, on the same dated points.")
    head("round", "part", "dated", "miss of the null, h", "miss of D1, h")
    ok = {n: [p for p in W[n] if not reasons(p)] for n in (10, 11)}
    for n in ok:
        m = st.median(map(left, ok[21 - n]))
        for part, P in parts(ok[n]).items(): row(n, part, len(P), miss(lambda p: m, P), miss(likely, P))
    d = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%-d %b")
    print("round 10's dated points lie on:", ", ".join(sorted({d(p["t"]) for p in ok[10]}, key=lambda x: (x.split()[1] != "Oct", int(x.split()[0])))))
    print("range never upside down:", all(early(p) <= likely(p) for n in (10, 11, 12) for a in READINGS for p in T[a][n] if likely(p)))
    print("\nG. closure_slip on each end of the range (days later per day; ceiling 0.2).")
    head("round", "on D1", "on D2", "on E", "days with a date", "days")
    for n in (10, 11):
        a, b, c = (slip(W[n], k) for k in (lambda r: r["likely"], lambda r: r["range"][1], lambda r: r["range"][0]))
        row(n, a[0], b[0], c[0], a[1], a[2])
    print("\nH. Round 12, still open: what the text says. The rosters are read as written.")
    for p in W[12][-12:]: print("-", day(p["t"], p["t"]) + ":", text(p))


# ---------------------------------------------------------------- the self-test
def self_test():
    g = dict(t=1_800_000_000, age_h=1.0, open=20, open_then=40, moved=0, closed72=30, chain=2, merges72=30, lead_h=10.0, repair=0.1, carries72=0, carry_groups=[], names=["A", "B"])
    bad = []

    def ok(name, x):
        print("ok" if x else "FAIL", name)
        if not x: bad.append(name)
    no = lambda w, **c: date_of({**g, **c})["range"] is None and w in text({**g, **c})
    ok("null: a sound point has a range, both ends and the list", len(date_of(g)["range"]) == 2 and "between" in text(g) and "A, B" in text(g))
    ok("inflow: more in than out", no("came in", open=41))
    ok("inflow: a tie, 30 in and 30 out", no("came in", open=40))
    ok("null: one batch fewer than 72 h ago has a range", date_of({**g, "open": 39})["range"] is not None)
    ok("stale: 6.1 h refuses, 6.0 h does not", no("older", age_h=6.1) and date_of({**g, "age_h": 6.0})["range"])
    ok("carry: refuses, with the count and the batch named", no("3 unmarked carries less than 72 hours old on 1 closed batches (R9-X)", carries72=3, carry_groups=["R9-X"]))
    ok("audit and unchecked refuse", date_of(g, audit=["X"])["range"] is None and "R9-Y" in text(g, unchecked=["R9-Y"]))
    ok("a move out shortens the list and does not raise the rate", fall({**g, "open": 15, "moved": 5}) == fall(g) and likely({**g, "open": 15, "moved": 5}) < likely(g))
    G = lambda c: {"resume": {"checked": c}}
    T0 = g["t"]
    ok("checked: absent and 73 h old do not count", all(checked_why(x, T0) for x in (G(None), G(f"abc {T0 - 73 * 3600}"))))
    ok("null: checked 72 h ago counts", checked_why(G(f"abc {T0 - 72 * 3600}"), T0) is None)
    ok("no clock time more than a day ahead", ":" not in day(T0 + 90000, T0) and ":" in day(T0 + 3600, T0))
    ok("later than yesterday is said, with the cause", "later than yesterday because of the open batches" in text({**g, "open": 30}, old=g))
    fixture(ok)
    print("RESULT", "FAILED" if bad else "ok")
    return 1 if bad else 0


def fixture(ok):
    """closing_facts on a small history: rosters 80, 40 and 1 h before the clock, and one fix merge on main."""
    now = 1_800_000_000
    A = lambda s, carry=(), after=(), commit=None: {"resume": {"stage": s, "commit": commit}, "carry": list(carry), "after": list(after), "files": []}
    old = {"A": A("in-progress"), "B": A("not-started", after=["A"]), "C": A("not-started"), "D": A("done", ["kept open"]), "E": A("not-started")}
    end = {"A": A("done", ["new carry"]), "B": A("not-started", ["routed [moved: R100-X]"]), "C": A("not-started", after=["R99-STAMP-ROUND-MAJOR"]), "D": A("done", ["kept open"]),
           "E": A("carries-open", ["x [implemented: abcdef1]"], commit="abcdef1"), "F": A("in-progress"), "R99-STAMP-ROUND-MAJOR": A("not-started")}
    with tempfile.TemporaryDirectory() as td:
        def g(*a, at=now): return subprocess.run(["git", "-C", td, "-c", "user.name=t", "-c", "user.email=t@t", *a], capture_output=True, text=True, check=True,
                                                 env={**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, "GIT_AUTHOR_DATE": f"{at} +0000", "GIT_COMMITTER_DATE": f"{at} +0000"}).stdout

        def put(r, h):
            f = os.path.join(td, path(99))
            os.makedirs(os.path.dirname(f), exist_ok=True)
            json.dump({"session": "r99", "note": h, "groups": [{"group": k, **v} for k, v in r.items()]}, open(f, "w"))
            g("add", "-A"); g("commit", "-qm", f"roster {h}", at=now - h * 3600)
        g("init", "-q", "-b", "main")
        g("commit", "-q", "--allow-empty", "-m", "base", at=now - 90 * 3600)
        g("checkout", "-qb", "side"); g("commit", "-q", "--allow-empty", "-m", "work", at=now - 20 * 3600)
        g("checkout", "-q", "main"); g("merge", "-q", "--no-ff", "-m", "Merge x/fix/a", "side", at=now - 10 * 3600)
        g("update-ref", "refs/remotes/origin/main", "main")
        g("checkout", "-qb", "roster"); put(old, 80); put(end, 1)
        few = closing_facts(td, "roster", 99, now, "written")
        g("checkout", "-qb", "busy", "roster~1"); put({**old, "B": A("done")}, 50); put({**old, "Z": A("in-progress")}, 40); put(end, 1)
        many = closing_facts(td, "busy", 99, now, "written")
        g("checkout", "-qb", "mid", "roster"); marked = {**end, "A": A("done", ["new carry [moved: R100-Y]"])}; put(marked, 0)
        lift = closing_facts(td, "mid", 99, now, "written")
        later = closing_facts(td, "roster", 99, now + 72 * 3600, "written")
    # then: A B C E open (4). now: B, F and the stamp open (3), C moved behind the stamp, A and E finished
    ok("facts: open, open then, moved, finished", (few["open"], few["open_then"], few["moved"], few["closed72"]) == (3, 4, 1, 2))
    ok("facts: a carry there 72 h ago does not refuse, a new one does and is named", few["carries"] == 2 and few["carries72"] == 1 and few["carry_groups"] == ["A"])
    ok("facts: one fix merge, 10 h after its first commit", few["merges72"] == 1 and few["lead_h"] == 10.0)
    ok("facts: reading the roster more often changes nothing", few == many)
    ok("facts: a carry marked as moved to the next round lifts the refusal", lift["carries72"] == 0)
    ok("facts: the refusal lifts by itself 72 h later", later["carries72"] == 0)


if __name__ == "__main__":
    sys.exit({"--test": test, "--now": lambda: print(text(load()["written"][12][-1])), "--self-test": self_test}[sys.argv[1] if len(sys.argv) > 1 else "--test"]() or 0)
