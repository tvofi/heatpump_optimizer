#!/usr/bin/env python3
"""Drive mutants against typing_ruler.py's own mypy command, incrementally, in a private copy of the package.
Metric: KILLED when mypy --strict reports an error on the mutant that the unmutated copy does not (error text less its line number).
Run: python3 dev/audit/rounds/round13/D3/s3/typemut.py <mutants.json> <out.jsonl> <typing python>
Hooks tests/typing_ruler.py:run_mypy's argument list (less --no-incremental, which changes the cost only).
Null control: the unmutated copy, re-run after a comment-only edit, adds no error. Baseline 9b111749."""
import collections, json, os, re, shutil, subprocess, sys, tempfile
muts, out, py = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
tmp = tempfile.mkdtemp(prefix="typemut-")
shutil.copytree("custom_components", f"{tmp}/custom_components", ignore=shutil.ignore_patterns("__pycache__", "www"))
for f in ("pyproject.toml", "mypy.ini", "setup.cfg"):
    if os.path.exists(f): shutil.copy(f, tmp)
env = {k: v for k, v in os.environ.items() if k not in ("MYPYPATH", "PYTHONPATH")}
def mypy():
    r = subprocess.run([py, "-m", "mypy", "--strict", "--warn-unused-ignores", "--show-error-codes", "--no-error-summary", "--cache-dir", f"{tmp}/cache",
                        "--python-version", "3.14", "custom_components/heatpump_optimizer"], cwd=tmp, env=env, capture_output=True, text=True)
    return collections.Counter(re.sub(r":\d+(:\d+)?: error", ": error", l) for l in r.stdout.splitlines() if ": error:" in l), r
base, r = mypy()
print(f"RESULT base_errors={sum(base.values())} rc={r.returncode}", (r.stdout + r.stderr)[-300:] if r.returncode > 1 else "", flush=True)
f0 = f"{tmp}/{muts[0]['file']}"; s0 = open(f0).read(); open(f0, "w").write(s0 + "# null\n")
print("RESULT null_new_errors=%d" % sum((mypy()[0] - base).values()), flush=True); open(f0, "w").write(s0)
done = {json.loads(l)["id"] for l in open(out)} if os.path.exists(out) else set()
with open(out, "a") as fo:
    for m in muts:
        if m["id"] in done: continue
        p = f"{tmp}/{m['file']}"; src = open(p).read(); L = src.split("\n"); assert L[m["line"] - 1] == m["old"]
        L[m["line"] - 1] = m["new"]; open(p, "w").write("\n".join(L))
        new = mypy()[0] - base
        open(p, "w").write(src)
        print(json.dumps({"id": m["id"], "v": "KILLED" if new else "UNDECIDED", "script": "tests/typing_ruler.py", "check": next(iter(new), "")[:200]}), file=fo, flush=True)
