"""Leave-one-out: each finding's aggregate with one contributing cell dropped. Writes loo.json."""
import json, os, re, subprocess, sys, tempfile, runpy
from pathlib import Path
RR = Path(__file__).resolve().parent
D = Path("dev/audit/rounds/round13/D6/s5").resolve()
env = dict(os.environ, PYTHONPATH="tests/hastub", PYTHONDONTWRITEBYTECODE="1")

def res(cmd):
    p = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=600)
    return dict(re.findall(r"^RESULT (\S+?)=(\S+)", p.stdout, re.M))

def probe(which):
    """Run a probe harness in-process with one cell removed."""
    sys.path[:0] = [str(Path("tests").resolve()), str(Path("custom_components").resolve())]
    if which == "flow":
        from heatpump_optimizer import const
        table = dict(const.FLOW_UNIT_TO_KG_S)
        print("dropped", table.popitem()[0])
        const.FLOW_UNIT_TO_KG_S = table
        runpy.run_path(str(D / "message_probes.py"), run_name="__main__")
    else:
        os.chdir(".")
        import closure, gate_lock
        real = closure.test_scripts
        scripts = real()
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "scope"
            def wrong(s):
                f.write_text(s + "\n")
                want = gate_lock.needs_lease(str(f))
                try: got = gate_lock.needs_lease(s)
                except Exception as e: got = type(e).__name__
                return got != want
            drop = next(s for s in scripts if wrong(s))
        print("dropped", drop)
        closure.test_scripts = lambda: [s for s in real() if s != drop]
        runpy.run_path(str(D / "needs_lease_arg.py"), run_name="__main__")

if len(sys.argv) > 1:
    probe(sys.argv[1]); sys.exit()

units = [l for l in (D / "units.tsv").read_text(encoding="utf-8").split("\n") if l]
ledger = [l.split("\t") for l in (D / "LEDGER.tsv").read_text(encoding="utf-8").split("\n")[1:] if l]
bad = [r[0] for r in ledger if len(r) > 5 and r[5] in ("false", "stale")]
out = {}
for f in json.load(open(RR / "INPUT.json")):
    i, cmd = f["id"], f["judge_batch"]["run"]
    if " --file " in cmd:
        doc = cmd.split(" --file ")[1].strip()
        drop = next((u for u in bad if u.split("#")[0] == doc), None)
        if drop is None:
            out[i] = "no contributing unit found in LEDGER.tsv"; continue
        with tempfile.NamedTemporaryFile("w", suffix=".tsv", encoding="utf-8") as t:
            t.write("\n".join(l for l in units if l.split("\t")[0] != drop) + "\n"); t.flush()
            got = res([sys.executable, str(D / "run_checks.py"), "--file", doc, "--units", t.name])
        out[i] = f"{got.get('contradicted_in_file')} with unit {drop} dropped"
    elif i in ("D6-s5-01", "D6-s5-04"):
        which, m = ("flow", "flow_units_denied") if i == "D6-s5-01" else ("lease", "wrong_answers")
        p = subprocess.run([sys.executable, __file__, which], env=env, capture_output=True, text=True, timeout=600)
        got = dict(re.findall(r"^RESULT (\S+?)=(\S+)", p.stdout, re.M)).get(m)
        cell = re.search(r"^dropped (.*)$", p.stdout, re.M)
        out[i] = f"{got} with {cell.group(1) if cell else '?'} dropped"
    elif i == "D6-s5-02":
        got = res([sys.executable, str(D / "message_probes.py")])
        out[i] = f"{got.get('budget_overstatement[8]')} and {got.get('budget_overstatement[12]')} at budgets 8 and 12, with budget 4 dropped"
    else:
        out[i] = "not an aggregate: one default value"
    print(i, out[i], flush=True)
json.dump(out, open(RR / "loo.json", "w"), indent=1)
