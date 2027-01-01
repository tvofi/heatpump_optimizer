#!/usr/bin/env python3
"""Count the queued roster against live and draft. Usage: count.py INPUTDIR OUTDIR AFTER.json"""
import collections, csv, json, re, sys
from pathlib import Path

inp, out, after = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
load = lambda p: json.loads(p.read_text())
L, D, A = load(inp / "live.json"), load(inp / "draft.json"), load(after)
lg, dg, ag = ({g["group"]: g for g in r["groups"]} for r in (L, D, A))
MARK = re.compile(r"\s*\[(implemented|moved|dismissed): [^\]]*\]\s*$")
opened = lambda G: [(n, c) for n, g in G.items() for c in g.get("carry") or [] if not MARK.search(c)]
print("groups: live", len(lg), "draft", len(dg), "after", len(ag), "expected", len(set(lg) | set(dg)))
print("cutover kept:", A.get("cutover") == L.get("cutover"))
before, post = opened(lg), opened(ag)
print("open carries: before", len(before), "after", len(post))
moves = load(out / "CARRY-MOVES.json")
meta = load(out / "META.json")
post_set = collections.Counter(post)
# every open carry from before: kept in place, moved once, or dismissed with a mark
moved = {(m["from"], lg[m["from"]]["carry"][m["index"]]): m for m in moves}
fate = collections.Counter()
bad = []
for n, c in before:
    if (n, c) in moved:
        m = moved[(n, c)]
        copies = post_set[(m["into"], m["text"])]
        left = (n, c) in post_set
        marked = any(x.startswith(c.rstrip()) and f"[moved: {m['into']}]" in x for x in ag[n]["carry"])
        fate["moved"] += 1
        if copies != 1 or left or not marked:
            bad.append((n, m["index"], "moved", copies, left, marked))
    elif (n, c) in post_set:
        fate["kept in place"] += 1
    else:
        m = [x for x in ag[n]["carry"] if x.startswith(c.rstrip()) and "[dismissed: " in x]
        fate["dismissed" if m else "LOST"] += 1
        if not m:
            bad.append((n, "lost", c[:60]))
new_open = [(n, c) for n, c in post if (n, c) not in set(before) and c not in {m["text"] for m in moves}]
print("fate:", dict(fate), "| newly added from the draft:", len(new_open), "| problems:", len(bad), bad[:5])
texts = collections.Counter(c for _, c in post)
print("open carry texts present more than once:", [(c[:80], k) for c, k in texts.items() if k > 1][:8], sum(k > 1 for k in texts.values()))
print("sum check:", fate["moved"] + fate["kept in place"] + len(new_open), "==", len(post))
fa = [f for g in ag.values() for f in g.get("findings") or []]
fd = [f for g in dg.values() for f in g.get("findings") or []]
print("findings: draft", len(fd), "distinct", len(set(fd)), "| after: rows", len(fa), "distinct", len(set(fa)),
      "| draft ids absent", len(set(fd) - set(fa)), "| in two groups", sum(k > 1 for k in collections.Counter(fa).values()))
table = list(csv.DictReader(open(inp / "table.tsv"), delimiter="\t"))
holder = collections.defaultdict(list)
for n, g in dg.items():
    for f in g.get("findings") or []:
        holder[f].append(n)
want = [(r["id"], int(r["issue"]), g) for r in table if r["issue"].strip().isdigit() for g in holder[r["id"]]]
miss = [w for w in want if w[1] not in (ag[w[2]].get("issues") or [])]
print("finding issues wired in the draft group:", len(want) - len(miss), "of", len(want), "missing", miss[:5])
ed = {(n, a) for n, g in dg.items() for a in g.get("after") or []}
ea = {(n, a) for n in dg for a in ag[n].get("after") or []}
print("edges: draft", len(ed), "after (draft groups)", len(ea), "equal", ed == ea)
graph = {n: g.get("after") or [] for n, g in ag.items()}
state, cyc = {}, []


def visit(n):
    state[n] = 1
    for m in graph.get(n, []):
        if state.get(m) == 1:
            cyc.append((n, m))
        elif m not in state:
            visit(m)
    state[n] = 2


sys.setrecursionlimit(5000)
for n in graph:
    if n not in state:
        visit(n)
print("cycles:", cyc[:5])
print("32 settled:", collections.Counter((ag[n]["resume"]["stage"]) for n in lg if n not in dg),
      "pending on them:", sum(1 for n, c in post if n not in dg))
print("30 shared stages changed:", [(n, lg[n]["resume"]["stage"], ag[n]["resume"]["stage"]) for n in lg if n in dg and lg[n]["resume"]["stage"] != ag[n]["resume"]["stage"]])
lost_resume = [(n, k) for n in lg if n in dg for k, v in lg[n]["resume"].items() if k != "stage" and v and ag[n]["resume"].get(k) != v]
print("live resume fields of the 30 changed:", lost_resume[:10])
print("PRODUCT stage/carry unchanged:", lg["R12-CLASS-CLOSE-PRODUCT"]["carry"] == ag["R12-CLASS-CLOSE-PRODUCT"]["carry"], lg["R12-CLASS-CLOSE-PRODUCT"]["resume"] == ag["R12-CLASS-CLOSE-PRODUCT"]["resume"])
issues_after = {i for g in ag.values() for i in g.get("issues") or []}
lost_iss = sorted({(n, i) for n in lg if n not in dg for i in lg[n].get("issues") or [] if not any(i in (ag[m].get("issues") or []) for m in dg)})
print("issues of the 32 held by no draft group:", len(lost_iss), lost_iss)
unw = sorted({i for n, i in meta.get("unwired", []) if not any(i in (ag[m].get("issues") or []) for m in dg)})
print("unwired issues held by no draft group:", unw)
print("findings ids in PRODUCT carries kept:", sorted({m for c in ag["R12-CLASS-CLOSE-PRODUCT"]["carry"] if not MARK.search(c) for m in re.findall(r"D\d+-s\d+-\d+", c)})[:30])
