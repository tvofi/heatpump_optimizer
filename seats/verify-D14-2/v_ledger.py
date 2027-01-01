"""verify-D14-2 / D14-s3-01 and D14-s3-05 (own harness).
Run: cd <audit tree>; PYTHONPATH=tests/hastub python3 $HOME/verify-D14-2/v_ledger.py
01 metric: in a scratch copy of the tree's ledger, violations check prints with a record per ledger round (every instance a survivor of its own round),
  then with each round's record removed in turn: a check that owed a record per round would answer non-zero for the removed one.
05 metric: the largest number of N-record-before-send seams planted in a tree copy that class_ratchet.py still passes."""
import sys, os, json, pathlib, subprocess, tempfile, io, contextlib, glob, re
R = pathlib.Path.cwd(); sys.path[:0] = [str(R / "tools/audit")]
import fold_ledger as fl
L = json.loads((R / "dev/audit/config/bugclasses.json").read_text()); by = {}
for c, v in L.items():
    if isinstance(v, dict):
        for i in v.get("instances", []):
            m = re.match(r"R(\d+) (\S+)$", i)
            if m and not m[2].startswith("sw:"): by.setdefault(int(m[1]), []).append((m[2], c))
T = pathlib.Path(tempfile.mkdtemp())
def chk(files):
    b = io.StringIO()
    with contextlib.redirect_stdout(b): rc = fl.check(str(R), None, files)
    return rc, int(re.search(r"(\d+) violation", b.getvalue())[1])
F = {}
for r, rows in by.items():
    F[r] = T / f"{r}.json"; F[r].write_text(json.dumps({"round": r, "verdicts": [{"id": i, "verdict": "verified", "class": c} for i, c in rows]}))
print("RESULT 01 judge records of ANY round in this tree:", len(glob.glob("dev/audit/rounds/round*/JUDGE.json")), "| VERSION", (R / "VERSION").read_text().strip(), "| ledger findings by round", {r: len(v) for r, v in sorted(by.items())})
print("RESULT 01 all records present:", chk([str(f) for f in F.values()]), "| none present:", chk([]))
print("RESULT 01 rounds whose missing record is reported:", sum(chk([str(f) for q, f in F.items() if q != r])[1] > chk([str(f) for f in F.values()])[1] for r in F), "of", len(F))
D = T / "tree"; D.mkdir(); subprocess.run(f"tar -C {R} --exclude=.git --exclude=dev/audit/rounds -cf - . | tar -C {D} -xf -", shell=True, check=True)
seam = '''
class P{0}:
    async def go(self, now):
        """One planted seam."""
        await save_held(self, "x{0}", self.store, {{}})
        self._last_sent = now
'''
for k in range(0, 4):
    p = D / "custom_components/heatpump_optimizer/zz_v.py"
    p.write_text('"""Planted."""\nfrom .store import save_held\n' + "".join(seam.format(i) for i in range(k)))
    o = subprocess.run([sys.executable, "tests/class_ratchet.py", "N-record-before-send"], cwd=D, env=dict(os.environ, PYTHONPATH="tests/hastub"), capture_output=True, text=True)
    print(f"RESULT 05 planted={k} rc={o.returncode}", [l for l in o.stdout.splitlines() if "N-record-before-send: " in l][:1])
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0 (counts only)")
