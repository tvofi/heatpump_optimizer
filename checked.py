"""How soon a check of an open batch against main would end: the share of open batches with a recorded file that main changed in the last 24 and 72 h.
Run from a full clone's root: checked.py <folder of one_date.py>. Every fourth point (one a day) of rounds 11 and 12."""
import json, os, statistics as st, sys
sys.path.insert(0, os.path.abspath(sys.argv[1]))
import one_date as O
log = []
for x in O.git(".", "log", "--first-parent", "-m", "--since=2026-11-15", "--format=@%ct", "--name-only", "origin/main").splitlines():
    if x.startswith("@"): log.append((int(x[1:]), set()))
    elif x: log[-1][1].add(x)
print("| round | days | open batches with a file list, median | main changed one of their files in 24 h, median share | in 72 h, median share | days on which every batch was free of a change for 24 h |")
print("|---|---|---|---|---|---|")
for n, ref in ((11, "origin/handoff/audit-r11-roster"), (12, "origin/handoff/audit-r12-roster")):
    H = O.history(".", ref, n)
    a, b, k, free, t = [], [], [], 0, H[0][0] + 86400
    while t < H[-1][0]:
        c = [x for x in H if x[0] <= t][-1][1]
        R = json.loads(O.git(".", "show", f"{c}:{O.path(n)}"))
        G = {g["group"]: [f.rstrip("/") for f in g.get("files") or []] for g in R["groups"]}
        G = {g: G[g] for g in O.state(R, {}, "written")["todo"] if G[g]}
        hit = lambda h: sum(any(y == f or y.startswith(f + "/") for f in F for y in set().union(*(s for u, s in log if t - h * 3600 < u <= t))) for F in G.values()) / max(1, len(G))
        a.append(hit(24)); b.append(hit(72)); k.append(len(G)); free += not a[-1]; t += 86400
    print(f"| {n} | {len(a)} | {st.median(k):.0f} | {st.median(a):.2f} | {st.median(b):.2f} | {free} |")
