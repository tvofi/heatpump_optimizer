"""Facts for the back-test, one row per 6-hour point: round, clock, roster state, 72 h flow, merges, main's runs.

Run in a full clone of the repository: extract.py <runs file> > points.json
<runs file>: `created updated conclusion sha attempt` per push run of the test workflow on main (gh api, two workflows).
Nothing here reads a state later than the point's own clock.
"""
import datetime as dt
import json
import re
import statistics as st
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, "tools/audit/seat")
import roster_lib as R

H, STEP, WIN = 3600, 6 * 3600, 72 * 3600
ROUNDS = {10: ("refs/tags/archive/handoff/audit-r10-roster", "v10.0.0", None),
          11: ("origin/handoff/audit-r11-roster", "v11.0.0", "v10.0.0"),
          12: ("origin/handoff/audit-r12-roster", None, "v11.0.0")}


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout


def states(n, ref):
    f = f"dev/programme/rosters/wave-r{n}-groups.json"
    rows = sorted((int(t), c) for t, c in (x.split() for x in git("log", "--first-parent", "--format=%ct %H", ref, "--", f).splitlines()))
    hourly = sorted({t // H: (t, c) for t, c in rows}.values())
    leg = R.read_legacy(".", f)
    out = []
    raw = subprocess.run(["git", "cat-file", "--batch"], input="".join(f"{c}:{f}\n" for _, c in hourly).encode(), capture_output=True).stdout
    i = 0
    for t, _c in hourly:
        j = raw.index(b"\n", i)
        z = int(raw[i:j].split()[2])
        r = json.loads(raw[j + 1:j + 1 + z])
        i = j + 2 + z
        G = R.groups_of(r)
        op = {k for k in G if R.is_open(G[k])}
        post = R.post_closure_groups(G, op)
        todo = op - post - {k for k in op if R.discharged(G[k], leg)}
        depth = {}
        def d(k, seen=()):
            if k not in depth:
                depth[k] = 1 + max((d(a, (*seen, k)) for a in G[k].get("after") or [] if a in todo and a not in seen and a != k), default=0)
            return depth[k]
        out.append({"t": t, "todo": todo, "chain": max(map(d, todo), default=0), "stranded": len(R.stranded(r, leg))})
    return out


def merges():
    L = [x.split("|", 2) for x in git("log", "--first-parent", "--since=2026-10-12", "--format=%ct|%P|%s", "origin/main").splitlines()]
    def one(x):
        t, p, s = int(x[0]), x[1].split(), x[2]
        if len(p) < 2 or "/fix/" not in s:
            return None
        o = git("log", "--no-merges", "--format=%at", f"{p[0]}..{p[1]}").split()
        return (t, (t - min(map(int, o))) / H, bool(re.search(r"hotfix|main-red|main-green|repair|late-fix", s))) if o else None
    with ThreadPoolExecutor(8) as e:
        return sorted(x for x in e.map(one, L) if x)


def main():
    iso = lambda s: int(dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())
    runs = sorted((iso(x[1]), x[2]) for x in (y.split() for y in open(sys.argv[1]) if y.strip()))
    M = merges()
    when = lambda tag: int(git("log", "-1", "--format=%ct", tag)) if tag else None
    out = []
    for n, (ref, end, begin) in ROUNDS.items():
        S, close, opened = states(n, ref), when(end), when(begin)
        t = (S[0]["t"] // STEP + 1) * STEP
        while t < (close or S[-1]["t"] + STEP):
            past = [s for s in S if s["t"] <= t]
            win = [s for s in past if s["t"] > t - WIN]
            base = [s for s in past if s["t"] <= t - WIN][-1:]
            seq = base + win
            inn = sum(len(b["todo"] - a["todo"]) for a, b in zip(seq, seq[1:]))
            gone = sum(len(a["todo"] - b["todo"]) for a, b in zip(seq, seq[1:]))
            m = [x for x in M if t - WIN < x[0] <= t]
            r = [c for u, c in runs if t - WIN < u <= t and c in ("success", "failure")]
            now = past[-1]
            out.append({"round": n, "t": t, "close": close, "opened": opened or S[0]["t"], "full_window": bool(base), "age_h": round((t - now["t"]) / H, 1),
                        "open": len(now["todo"]), "chain": now["chain"], "stranded": now["stranded"], "in72": inn, "out72": gone,
                        "merges72": len(m), "lead_h": round(st.median(x[1] for x in m), 1) if m else None, "repair": round(sum(x[2] for x in m) / len(m), 2) if m else None,
                        "main_ok": round(r.count("success") / len(r), 2) if r else None})
            t += STEP
    print("[" + ",\n".join(json.dumps(x) for x in out) + "]")


main()
