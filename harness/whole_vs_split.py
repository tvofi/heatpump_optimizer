"""Own harness: one derivation as a whole against the same roster in two shards, joined, then `closure.py check` on both.
usage: whole_vs_split.py <repo> <head sha> <scratch dir> <A|B|C>
Three heads made here on top of the reviewed head (local commits): A a card edit; B two test scripts that read a file their closure does
not name (UNDER-SCOPED); C a services.yaml edit and a script that exits 3 half way."""
import json, os, re, subprocess, sys
from pathlib import Path
REPO, SHA, S, WHO = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), sys.argv[4]
HEAVY = {"tests/entities.py","tests/features.py","tests/harness_headers.py","tests/stress.py"}   # left out for time; named in the report
def sh(cmd, cwd, **e): return subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True, env={**os.environ, **e})
def change(w):
    P = lambda p: w/p
    def add(p, t): P(p).write_text(P(p).read_text()+t)
    def after_imports(p, t):  # behind the last top-level import
        import ast; s = P(p).read_text(); n = max(x.end_lineno for x in ast.parse(s).body if isinstance(x,(ast.Import,ast.ImportFrom)))
        L = s.splitlines(True); P(p).write_text("".join(L[:n])+t+"".join(L[n:]))
    if WHO == "A": add("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", "\n// review edit\n")
    if WHO == "B":
        for p in ("tests/open_meteo.py","tests/layout.py"): after_imports(p, 'open("hacs.json").read()\n')
    if WHO == "C":
        add("custom_components/heatpump_optimizer/services.yaml", "\n# review edit\n")
        after_imports("tests/config_flow_steps.py", "raise SystemExit(3)\n")
W = {}
for arm in ("whole","split"):
    w = S/f"{WHO}-{arm}"; sh(f"git worktree add -q --detach {w} {SHA}", REPO); change(w); sh("git commit -qam 'review head' --no-verify", w); W[arm] = w
trees = {a: sh("git rev-parse HEAD^{tree}", w).stdout.strip() for a, w in W.items()}; assert len(set(trees.values())) == 1, trees
files = sh("git diff --name-only HEAD~1 HEAD", W["whole"]).stdout
(S/f"{WHO}.changed").write_text(files)
sh(f"python3 tests/closure.py affected --files-from {S}/{WHO}.changed --workdir {S}/{WHO}.aff", W["whole"])
case = (S/f"{WHO}.aff/affected.case").read_text().strip(); full = (S/f"{WHO}.aff/affected.scripts").read_text().split()
roster = [s for s in full if s not in HEAVY]; (S/f"{WHO}.txt").write_text("\n".join(roster)+"\n")
print(f"head {WHO}: {files.split()} case {case}, roster {len(roster)} of {len(full)}; left out {sorted(set(full)&HEAVY)}", flush=True)
env = dict(GOLDEN_REF="HEAD~1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", DERIVE_LANES="1", PYTHONPATH="")
base = f"./tests/derive_closures.sh --scripts-from {S}/{WHO}.txt --record-only"
ps = [subprocess.Popen(f"{base} --out-dir {S}/{WHO}-rw", cwd=W["whole"], shell=True, env={**os.environ,**env}, stdout=open(S/f"{WHO}-w.log","w"), stderr=subprocess.STDOUT)]
def split():
    return subprocess.Popen(" ; ".join(f"{base} --shard {k}/2 --out-dir {S}/{WHO}-in/closures-shard-{k}; echo shard {k} rc=$?" for k in (1,2)), cwd=W["split"], shell=True, env={**os.environ,**env}, stdout=open(S/f"{WHO}-s.log","w"), stderr=subprocess.STDOUT)
ps.append(split()); rcs = [p.wait() for p in ps]
print("whole rc", rcs[0], "|", " ".join(l for l in (S/f"{WHO}-s.log").read_text().splitlines() if re.match(r"shard \d rc=", l)))
j = sh(f"python3 tests/closure.py shard-join --scripts-from {S}/{WHO}.txt --of 2 --tree {trees['split']} --in-dir {S}/{WHO}-in --out-dir {S}/{WHO}-rs", W["split"]); print("join rc", j.returncode, (j.stdout+j.stderr).strip()[-300:])
rec = {a: {p.name: json.loads(p.read_text()) for p in (S/f"{WHO}-r{a[0]}").glob("*.json")} for a in W}
print("recordings", {a: len(r) for a, r in rec.items()}, "same names", set(rec["whole"]) == set(rec["split"]))
for n in sorted(rec["whole"]):
    a, b = rec["whole"][n], rec["split"].get(n, {}); A, B = set(a["files"]), set(b.get("files", []))
    same = {k for k in a if k != "seconds" and a[k] == b.get(k)} == {k for k in a if k != "seconds"}
    print(f"  {n:28} rc {a['rc']}/{b.get('rc')} files {len(A)}/{len(B)} {'equal' if same else 'DIFFERS in '+str(sorted(k for k in a if k != 'seconds' and a[k] != b.get(k)))+' whole only '+str(sorted(A-B)[:4])+' split only '+str(sorted(B-A)[:4])}")
v = {}
for a, w in W.items():
    c = sh(f"python3 -u tests/closure.py check --in-dir {S}/{WHO}-r{a[0]} --partial", w, PYTHONPATH="tests/hastub"); t = c.stdout + c.stderr
    v[a] = (c.returncode, sorted(l.strip()[:170] for l in t.splitlines() if re.search(r"UNDER|INERT|hacs|FAIL|script\(s\)", l)))
    print(f"check {a}: rc {c.returncode}"); [print("    ", l.replace(str(S), "<scratch>")) for l in v[a][1][:8]]
print(f"RESULT whole_vs_split {WHO}: verdict {'SAME' if v['whole']==v['split'] else 'DIFFERENT'}")
