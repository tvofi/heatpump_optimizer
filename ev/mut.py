"""Reviewer's harness: drive every mutant of the 131 anchors through the seam script cut at the end of the new section.
usage: mut.py list | null | run <jobs>"""
import sys, os, json, subprocess, shutil, pathlib, concurrent.futures as cf, re, time
W = pathlib.Path(os.environ["WT"]); sys.path.insert(0, str(W/"tests"))
os.chdir(W)
import importlib; mt = importlib.import_module("mutation_table")
rows = {}
for l in open(os.environ["ROWS"]):
    l = l.strip(); d = json.load(open(W/l)); d["kind_dir"] = "killed" if "killed_by" in d else "triage"; rows[d["anchor"]] = d
files = sorted({W/a.split(":")[0] for a in rows})
sites = [s for s in mt.inventory(files) if s["anchor"] in rows]
SEAM = {}
def cut(script):
    src = (W/script).read_text().splitlines(keepends=True)
    i = next(n for n, x in enumerate(src) if x.startswith('R.section("Ledgered survivors'))
    j = next(n for n in range(i+1, len(src)) if src[n].startswith("R.section("))
    return "".join(src[:j]) + "\nprint('CUT-END')\nsys.exit(1 if R.failures else 0)\n", i
ALL = [f"tests/features_{x}.py" for x in ("model", "plan", "dhw", "actuation", "surface")]
def clone(k):
    d = pathlib.Path(os.environ["WORK"])/f"w{k}"
    if not d.exists():
        shutil.copytree(W, d, ignore=shutil.ignore_patterns(".git", "node_modules"), symlinks=True)
        for s in ALL: (d/s.replace("features_", "cut_")).write_text(cut(s)[0])
    return d
def run(d, script):
    t = time.time()
    p = subprocess.run([sys.executable, "-B", script.replace("features_", "cut_")], cwd=d, env={**os.environ, "PYTHONPATH": "tests/hastub", "PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True, timeout=600)
    out = p.stdout; k = out.find("-- Ledgered survivors")
    return dict(rc=p.returncode, end="CUT-END" in out, before=re.findall(r"^  FAIL (.*)", out[:k] if k >= 0 else out, re.M), sec=re.findall(r"^  FAIL (.*)", out[k:], re.M) if k >= 0 else [], err=p.stderr.strip().splitlines()[-1:] , s=round(time.time()-t, 1))
if __name__ == "__main__":
    if sys.argv[1] == "list":
        import collections
        print(len(rows), len(sites), len({s["anchor"] for s in sites}), collections.Counter(rows[s["anchor"]]["kind_dir"] for s in sites)); sys.exit()
    if sys.argv[1] == "null":
        d = clone(0)
        for s in ALL: print(s, run(d, s), flush=True)
        sys.exit()
    n = int(sys.argv[2]); import queue; q = queue.Queue()
    for k in range(n): q.put(clone(k))
    home = {}
    for a, r in rows.items():
        if r["kind_dir"] == "killed": home[a.split(":")[0]] = r["killed_by"]
    def one(s):
        d = q.get()
        try:
            f = d/s["file"]; src = f.read_text(); L = src.splitlines(keepends=True); assert L[s["line"]-1].rstrip("\n") == s["old"]
            L[s["line"]-1] = s["new"]+"\n"; f.write_text("".join(L))
            try: r = run(d, rows[s["anchor"]].get("killed_by") or home[s["file"]])
            finally: f.write_text(src)
        finally: q.put(d)
        r.update(anchor=s["anchor"], cls=rows[s["anchor"]]["kind_dir"], new=s["new"].strip(), line=s["line"]); return r
    with cf.ThreadPoolExecutor(n) as ex, open(sys.argv[3], "w") as o:
        for r in ex.map(one, sites): o.write(json.dumps(r)+"\n"); o.flush()
