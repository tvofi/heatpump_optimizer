"""Drive mutants through the typing ruler's own mypy command (budget: 0 errors), incrementally.

metric: per mutant, mypy --strict error lines under the package (baseline 0; tests/typing_budgets.json census.errors 0)
cmd: PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/typedrive.py KEYS.txt OUT.jsonl VENV_PYTHON [--jobs 2]
     VENV_PYTHON: an environment built from tests/requirements-typing.txt alone (--require-hashes --no-deps), as the typing CI job builds it
expected: one JSON line per mutant: killed (errors) or survived; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4-core cloud container
"""
import json, os, queue, subprocess, sys, tempfile, threading
from pathlib import Path
sys.path[:0] = ["tests", os.path.dirname(os.path.abspath(__file__))]; import mutation_table as mt, trees as trees_
FLAGS = "-m mypy --strict --warn-unused-ignores --show-error-codes --no-error-summary --python-version 3.14 custom_components/heatpump_optimizer".split()
inv = {m["key"]: m for m in json.load(open(os.path.expanduser("~/s4work/inv.json")))}
done = {json.loads(l)["key"] for l in open(sys.argv[2])} if os.path.exists(sys.argv[2]) else set()
q = queue.Queue(); [q.put(k) for k in open(sys.argv[1]).read().split("\n") if k and k not in done]
n = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 2
out, lock = open(sys.argv[2], "a", buffering=1), threading.Lock()
env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "MYPYPATH")}
def errors(tree, cache):
    r = subprocess.run([sys.argv[3], *FLAGS, "--cache-dir", str(cache)], cwd=tree, env=env, capture_output=True, text=True)
    if r.returncode not in (0, 1): return [f"exit {r.returncode}: {(r.stdout + r.stderr)[:200]}"]
    return [l for l in r.stdout.splitlines() if ": error:" in l]
def worker(i):
    tree, cache = work / f"w{i}", work / f"c{i}"
    base = errors(tree, cache); print(f"RESULT baseline_errors={len(base)} errors", flush=True)
    if base: return
    while True:
        try: k = q.get_nowait()
        except queue.Empty: return
        m = inv[k]; f = tree / m["file"]; text = f.read_text(); ls = text.splitlines(True); ls[m["line"] - 1] = m["new"] + "\n"
        f.write_text("".join(ls)); e = errors(tree, cache); f.write_text(text)
        with lock: out.write(json.dumps({"key": k, "res": "killed" if e else "survived", "script": "tests/typing_ruler.py", "n": len(e), "why": e[:1]}) + "\n")
work = Path(tempfile.mkdtemp(prefix="s4type-")); trees = [trees_.add(work / f"w{i}") for i in range(n)]
ts = [threading.Thread(target=worker, args=(i,)) for i in range(n)]; [t.start() for t in ts]; [t.join() for t in ts]; [trees_.drop(t) for t in trees]
rows = [json.loads(l) for l in open(sys.argv[2])]
for r in ("killed", "survived"): print(f"RESULT {r}={sum(x['res'] == r for x in rows)} mutants")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.00\nTYPING done")
