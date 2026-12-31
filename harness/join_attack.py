"""Runs the REAL `run:` text of tests.yml's join step (and shard plan step) over planted shard artifacts.
usage: join_attack.py <work tree of the head>. Own harness; shares nothing with the builder's or closure.py's selftest."""
import hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
import yaml
W = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(W / "tests")); os.chdir(W)
import closure as c
Y = yaml.safe_load((W / ".github/workflows/tests.yml").read_text())["jobs"]
step = lambda job, name: next(s for s in Y[job]["steps"] if s.get("name") == name)
JOIN = step("closures", "Join the shards' recordings")["run"]
PLAN = step("closures-shard", "Draw the plan and take this job's shard of it")["run"]
TREE = subprocess.check_output(["git", "rev-parse", "HEAD^{tree}"], text=True).strip()
FULL = c.full_roster()
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
bash = ["bash", "--noprofile", "--norc", "-e", "-o", "pipefail", "-c"]   # `shell: bash`; the default is weaker: bash -e
weak = ["bash", "-e", "-c"]

def build(root, roster, n, tree=TREE):
    for k, own in enumerate(c.shard_plan(roster, c.recorded_table(), n), 1):
        d = root / f"closures-shard-{k}"; d.mkdir(parents=True)
        for s in own:
            (d / f"{Path(s).name}.json").write_text(json.dumps({"script": s, "rc": 0, "seconds": 1.0, "files": [s]}))
        (d / "shard-receipt.json").write_text(json.dumps({"tree": tree, "shard": k, "of": n,
            "recordings": {s: sha(d / f"{Path(s).name}.json") for s in own}}))
        (d / "ci-metrics-closures.tsv").write_text(f"closures\tx\tfull\t0\t1\tpush\t{k}\n")

def join(plant, *, roster=None, case="full", n=None, result="success", matrix=None, shell=weak):
    roster_ = roster or FULL; n = n or len(c.shard_plan(roster_, c.recorded_table()))
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); inn = t / "closures-shards"; inn.mkdir()
        build(inn, roster_, n)
        if plant: plant(inn)
        env = {**os.environ, "RUNNER_TEMP": str(t), "SCOPE_CASE": case, "SCOPE_SCRIPTS": "\n".join(roster or []),
               "MATRIX": json.dumps([*range(1, n + 1)]) if matrix is None else matrix, "SHARDS_RESULT": result}
        r = subprocess.run([*shell, JOIN], env=env, capture_output=True, text=True)
        out = {p.name for p in (t / "closures").glob("*")} if (t / "closures").is_dir() else set()
        why = [l for l in (r.stderr + r.stdout).splitlines() if "REFUSE" in l or "::error" in l]
        return r.returncode, out, (why or [""])[0][:150]

def edit(d, f):
    p = d / "shard-receipt.json"; r = json.loads(p.read_text()); f(r); p.write_text(json.dumps(r))
S = lambda i, k: i / f"closures-shard-{k}"
one = sorted(S(Path("."), 1).name for _ in [0])
first = c.shard_plan(FULL, c.recorded_table())[0][0]; fj = f"{Path(first).name}.json"
def drop_both(i): (S(i,1)/fj).unlink(); edit(S(i,1), lambda r: r["recordings"].pop(first))
def old_attempt(i):   # shard 1 of an older commit left under this name
    shutil.rmtree(S(i,1)); t = i.parent / "old"; build(t, FULL, 2, "0"*40); shutil.move(str(t/"closures-shard-1"), str(S(i,1)))
def old_relabelled(i): old_attempt(i); edit(S(i,1), lambda r: None)
def swapped(i): S(i,1).rename(i/"t"); S(i,2).rename(S(i,1)); (i/"t").rename(S(i,2))
def cut_files(i):     # recorded, but its file list cut after signing
    p=S(i,1)/fj; r=json.loads(p.read_text()); r["files"]=[]; p.write_text(json.dumps(r))
def flat(i):          # every artifact extracted into one directory
    for d in list(i.iterdir()):
        for p in d.iterdir(): shutil.copy(p, i)
        shutil.rmtree(d)
def third(i):
    shutil.copytree(S(i,2), i/"closures-shard-3")
def third_of3(i): third(i); edit(i/"closures-shard-3", lambda r: r.update(shard=3))
def nested(i): (S(i,1)/"closures").mkdir(); [p.rename(S(i,1)/"closures"/p.name) for p in list(S(i,1).iterdir()) if p.is_file()]
RED, GREEN = "red", "green"
sc = ["tests/card.mjs", "tests/plan_view.py", "tests/layout.py", "tests/structure.py", "tests/edge.py"]
rows = [
 ("control: both shards", GREEN, None, {}), ("control: scoped roster", GREEN, None, dict(roster=sc, case="scoped")),
 ("control: push, no matrix from scope", GREEN, None, dict(matrix="")),
 ("artifacts swap names, contents whole", GREEN, swapped, {}),
 ("a shard died (result failure)", RED, lambda i: shutil.rmtree(S(i,2)), dict(result="failure")),
 ("a shard died, artifact whole", RED, None, dict(result="failure")),
 ("a shard cancelled", RED, None, dict(result="cancelled")), ("shards skipped", RED, None, dict(result="skipped")),
 ("result empty", RED, None, dict(result="")),
 ("success but nothing uploaded", RED, lambda i: shutil.rmtree(i), {}),
 ("success, one shard returned nothing", RED, lambda i: shutil.rmtree(S(i,2)), {}),
 ("success, one shard's directory empty", RED, lambda i: (shutil.rmtree(S(i,2)), S(i,2).mkdir()), {}),
 ("old commit's shard 1", RED, old_attempt, {}),
 ("a script never ran", RED, drop_both, {}),
 ("recording cut after signing", RED, cut_files, {}),
 ("a third artifact, copy of 2", RED, third, {}), ("a third artifact numbered 3", RED, third_of3, {}),
 ("all artifacts flattened into one", RED, flat, {}), ("contents one directory deeper", RED, nested, {}),
 ("drawn as 3 shards, plan says 2", RED, None, dict(n=3)), ("drawn as 1 shard, plan says 2", RED, None, dict(n=1)),
 ("matrix cut to [1], one artifact", RED, lambda i: shutil.rmtree(S(i,2)), dict(matrix="[1]")),
 ("scoped case with an empty list", RED, None, dict(case="scoped")),
 ("scoped artifacts under a full case", RED, None, dict(roster=sc, case="full")),
 ("scope job failed: case empty, full recorded", GREEN, None, dict(case="", matrix="")),
]
bad = 0
for name, want, plant, kw in rows:
    rc, out, why = join(plant, **kw); got = GREEN if rc == 0 else RED
    roster = kw.get("roster") or FULL
    whole = {f"{Path(s).name}.json" for s in roster} == {x for x in out if x.endswith(".json")}
    ok = got == want and (whole if got == GREEN else not out); bad += not ok
    print(f"{'ok ' if ok else 'BAD'} {name:46} want {want:5} got {got:5} files {len(out):3} {why}")
print("\nplan step (each push job draws the plan itself)")
for case, scripts, k, want in (("full","",1,None),("full","",2,None),("full","",4,"idle"),("","",3,"idle"),("scoped","\n".join(sc),1,None),("scoped","",1,"red"),("scoped","  ",1,"red")):
    with tempfile.TemporaryDirectory() as t:
        e = Path(t)/"env"; e.touch()
        r = subprocess.run([*weak, PLAN], env={**os.environ,"RUNNER_TEMP":t,"GITHUB_ENV":str(e),"SCOPE_CASE":case,"SCOPE_SCRIPTS":scripts,"K":str(k)}, capture_output=True, text=True)
        got = "red" if r.returncode else ("idle" if "SHARD_IDLE=true" in e.read_text() else None)
        bad += got != want; print("ok " if got == want else "BAD", repr(case), repr(scripts[:12]), "K", k, "->", got, e.read_text().split())
print(f"\nRESULT join_attack: {bad} unexpected"); sys.exit(bool(bad))
