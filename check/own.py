"""Own reader: raw roster JSON and git only, no roster_lib and no one_date. From a full clone's root:
own.py <points.json>. Five evenly spaced points per round, both ends included, reading `written`."""
import json, re, statistics, subprocess, sys
def git(*a): return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout
P = json.load(open(sys.argv[1]))
REF = {10: "refs/tags/archive/handoff/audit-r10-roster", 11: "origin/handoff/audit-r11-roster", 12: "origin/handoff/audit-r12-roster"}
FIN, OUT = {"done", "rca-done"}, {"absorbed", "refused", "deferred"}
MARK = re.compile(r" \[(implemented|moved|dismissed): [^\]\n]+\]\Z")
def state(n, c, leg):
    G = {g["group"]: g for g in json.loads(git("show", f"{c}:dev/programme/rosters/wave-r{n}-groups.json"))["groups"]}
    r = {k: g.get("resume") or {} for k, g in G.items()}
    s = {k: r[k].get("stage") for k in G}
    af = {k: g.get("after") or [] for k, g in G.items()}
    op = {k for k in G if s[k] not in FIN | OUT}
    post = {k for k in op if any("STAMP-ROUND-MAJOR" in a for a in af[k]) or (G[k].get("kind") == "owner-step" and re.search(r"after the .*\b(stamp|closeout)\b", str(r[k].get("next_step") or ""), re.I))}
    while (m := {k for k in op - post if set(af[k]) & post}): post |= m
    owe = {k: [c for c in g.get("carry") or [] if not (isinstance(c, str) and (MARK.search(c) or c in leg.get(k, ())))] for k, g in G.items()}
    fin = {k for k in G if s[k] in FIN} | {k for k in op if s[k] == "carries-open" and re.fullmatch("[0-9a-f]{7,40}", str(r[k].get("commit") or "")) and not owe[k]}
    todo = op - post - fin
    best = {k: 1 for k in todo}
    for _ in range(len(todo)):                         # longest path by relaxation, bounded for a loop
        new = {k: 1 + max((best[a] for a in af[k] if a in todo and a != k), default=0) for k in todo}
        if new == best: break
        best = new
    return todo, fin, {(k, c) for k in (set(G) - op) | fin for c in owe[k] if isinstance(c, str)}, max(best.values(), default=0)
M = []
for l in git("log", "--first-parent", "--since=2026-10-10", "--format=%ct|%P|%s", "origin/main").splitlines():
    t, p, s = l.split("|", 2); p = p.split()
    if len(p) > 1 and "/fix/" in s: M.append((int(t), p, s))
bad = tot = 0
for n, ref in REF.items():
    f = f"dev/programme/rosters/wave-r{n}-groups.json"
    H = sorted((int(a), b) for a, b in (x.split() for x in git("log", "--first-parent", "--format=%ct %H", ref, "--", f).splitlines()))
    leg = {}
    if n == 10:
        for g in json.loads(git("show", f"a4c9fa3d629017fb1a0e5394bbae79cdbdfa4f9b:{f}"))["groups"]:
            if (g.get("resume") or {}).get("stage") in FIN | OUT: leg[g["group"]] = {c for c in g.get("carry") or [] if isinstance(c, str)}
    Q = [p["written"] for p in P if p["round"] == n and p["full_window"]]
    for i in range(5):
        q = Q[round(i * (len(Q) - 1) / 4)]; t = q["t"]
        at = lambda u: [x for x in H if x[0] <= u][-1]
        a, b = at(t), at(t - 259200)
        T, F, C, ch = state(n, a[1], leg); T0, F0, C0, _ = state(n, b[1], leg)
        L, rep = [], 0
        for u, p, s in M:
            if t - 259200 < u <= t and (z := git("log", "--no-merges", "--format=%at", f"{p[0]}..{p[1]}").split()):
                L.append((u - min(map(int, z))) / 3600); rep += bool(re.search("hotfix|main-red|main-green|repair|late-fix", s))
        mine = dict(open=len(T), open_then=len(T0), moved=len(T0 - T - F), closed72=len(F - F0), chain=ch, carries=len(C), carries72=len(C - C0), merges72=len(L),
                    lead_h=round(statistics.median(L), 1) if L else None, repair=round(rep / len(L), 2) if L else 0.0, age_h=round((t - a[0]) / 3600, 1))
        d = {k: (q[k], v) for k, v in mine.items() if q[k] != v}; tot += 1; bad += bool(d)
        print(n, t, "same" if not d else f"published, mine: {d}", {k: mine[k] for k in ("open", "open_then", "moved", "closed72", "chain", "carries72")})
print("points that differ:", bad, "of", tot, "(11 facts each)")
