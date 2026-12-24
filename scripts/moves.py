"""moves.py: the vectors of the planned and finished moves, both sides, by one scorer.
    python3 moves.py REPO SCORER_TREE PATCH_DIR OPEN_PRS.txt OUT.json [--jobs 4]
REPO is a clone holding every commit named; vectors are kept in OUT.json, so a second run measures only what is new."""
import json, os, subprocess, sys, tempfile
from multiprocessing import get_context
from pathlib import Path
A = sys.argv; REPO, SC, PD, OPEN, OUT = A[1], str(Path(A[2]).resolve()), Path(A[3]).resolve(), A[4], Path(A[5])
PIN, M2B, M3B = "d38f3c78617cb8970231010a68a910e42bffddb5", "fb6a588c058e", "7aaeca63f4"
git = lambda *a: subprocess.run(["git", "-C", REPO, *a], capture_output=True, check=True).stdout
def build(key, d):
    ref, *ps = key.split("+"); subprocess.run(["tar", "x", "-C", d], input=git("archive", ref, "custom_components", "tests"), check=True)
    for p in ps: subprocess.run(["patch", "-p1", "-s", "--forward", "-d", d, "-i", str(PD / p)], check=True)
def one(key):
    sys.path.insert(0, SC + "/tools/audit"); from archscore import vector
    with tempfile.TemporaryDirectory() as d:
        try: build(key, d); return key, vector.measure(Path(d))
        except Exception as e: return key, {"_error": str(e)[:300]}
def pairs():
    o = [("M2 P1", M2B, M2B+"+P1.patch"), ("M2 P1+P5", M2B, M2B+"+P1.patch+P5.patch"), ("M2 P1+P5+P4", M2B, M2B+"+P1.patch+P5.patch+P4.patch"),
         ("M2 all parts", M2B, M2B+"+P1.patch+P5.patch+P4.patch+P3.patch")]
    ps = sorted(p.name for p in PD.glob("m7_*.patch")); o += [("M3 "+p[3:-6], M3B, M3B+"+"+p) for p in ps] + [("M3 together", M3B, M3B+"+"+"+".join(ps))]
    for ln in open(OPEN):
        n, s = ln.split(); mb = git("merge-base", s, PIN).decode().strip()
        if git("diff", "--name-only", mb, s, "--", "custom_components"): o.append((f"#{n}", mb, s))
    return o
if __name__ == "__main__":
    P = pairs(); V = json.loads(OUT.read_text()).get("vectors", {}) if OUT.exists() else {}
    need = sorted({k for _, a, b in P for k in (a, b)} - {k for k, v in V.items() if "_error" not in v})
    with get_context("spawn").Pool(int(A[A.index("--jobs")+1]) if "--jobs" in A else 4) as p:
        for k, v in p.imap_unordered(one, need): V[k] = v; OUT.write_text(json.dumps({"pairs": P, "vectors": V}, indent=0, sort_keys=True))
    OUT.write_text(json.dumps({"pairs": P, "vectors": V}, indent=0, sort_keys=True))
    sys.path.insert(0, SC + "/tools/audit"); from archscore import score
    for n, a, b in P:
        if "_error" in V[a] or "_error" in V[b]: print(n, V[a].get("_error"), V[b].get("_error")); continue
        d = score.delta(V[a], V[b]); print(f"{n:24} dS {d['dS']:+8.3f} {d['verdict']:9}", {k: [V[a].get(k), V[b].get(k)] for k in V[b] if V[a].get(k) != V[b].get(k)})
