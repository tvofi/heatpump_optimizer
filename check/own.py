"""own.py -- own reader: raw roster JSON and git only, no import from the note or the tree.
Run from the root of a full clone: python3 own.py [out.json]"""
import json, re, subprocess, sys, collections, statistics as st
def git(*a): return subprocess.run(["git", *a], capture_output=True, text=True).stdout
FIN = {"done", "merged"}; OUT = {"refused", "deferred", "superseded", "dismissed", "moved"}
SHA = re.compile(r"^[0-9a-f]{7,40}$"); MARK = re.compile(r"\[(implemented|dismissed|moved|discharged|carried|issue|see|done|n/a)\b[^\]]*\]", re.I)
STAMP = re.compile(r"STAMP-ROUND|ROUND-MAJOR|STAMP-CLOSE")
def load(sha, n): 
    t = git("show", f"{sha}:dev/programme/rosters/wave-r{n}-groups.json"); return {g["group"]: g for g in json.loads(t)["groups"]} if t else None
def stage(g): return (g.get("resume") or {}).get("stage")
def post(G):
    p = {k for k, g in G.items() if any(STAMP.search(a) for a in g.get("after") or []) }
    while True:
        q = p | {k for k, g in G.items() if set(g.get("after") or []) & p}
        if q == p: return p
        p = q
def summary(G):
    stages = collections.Counter(stage(g) for g in G.values())
    return stages
if __name__ == "__main__":
    ref = "073e388475fb7fd4efaa07f278733f02c06f17fb"; n = 12; p = f"dev/programme/rosters/wave-r{n}-groups.json"
    log = [l.split() for l in git("log", "--first-parent", "--format=%ct %H", ref, "--", p).splitlines()]
    now = int(log[0][0]); old = next(s for t, s in log if int(t) <= now - 72*3600)
    A, B = load(old, n), load(ref, n)
    print("stages now", dict(summary(B))); print("stages 72 h ago", dict(summary(A)), "at", old[:12])
    nd = {k: stage(g) for k, g in B.items() if stage(g) not in FIN | OUT}
    print("not finished, not out:", len(nd)); [print("  ", k, s, "| commit" if B[k]["resume"].get("commit") else "| no commit", "| carries", len(B[k].get("carry") or []), "| unmarked", sum(1 for c in B[k].get("carry") or [] if not MARK.search(json.dumps(c))), "| after", B[k].get("after"), "| post" if k in post(B) else "") for k, s in nd.items()]
    print("what became of those not finished 72 h ago:", collections.Counter((stage(A[k]), stage(B[k]) if k in B else "GONE") for k in A if stage(A[k]) not in FIN | OUT))
    print("new keys", {k: stage(g) for k, g in B.items() if k not in A})
    un = collections.Counter()
    for g in B.values(): un[stage(g)] += sum(1 for c in g.get("carry") or [] if not MARK.search(json.dumps(c)))
    print("unmarked carries by stage", dict(un))
