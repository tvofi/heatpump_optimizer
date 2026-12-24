#!/usr/bin/env python3
"""AT HEAD (verifier D3-w2v, routing input): locate each key's mutated line at main 39c91a61a1 by its exact `old`
text inside the same function, apply the one-line mutant in a detached worktree of main, run main's pin scripts
of thermal_model.py's closure that are cheap enough per key (tests/guard_pins.py, tests/finite_boundary.py),
record rc and the failing check, and restore the file. A null run of both scripts comes first.
Command: python3 harness/at_head.py <head-worktree> <baseline-tree> <outdir>"""
import json, os, re, subprocess, sys, time, pathlib, ast
head, tree, outd = map(pathlib.Path, sys.argv[1:4]); outd.mkdir(parents=True, exist_ok=True)
SCRIPTS = ["tests/guard_pins.py", "tests/finite_boundary.py"]
env = dict(os.environ, PYTHONPATH="tests/hastub", OPENBLAS_NUM_THREADS="1")
F = head / "custom_components/heatpump_optimizer/thermal_model.py"; ORIG = F.read_text()
def fn_span(src, name):
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.FunctionDef) and n.name == name: return n.lineno, n.end_lineno
def run_all(tag):
    res = {}
    for s in SCRIPTS:
        t = time.time(); l0 = os.getloadavg()[0]
        try:
            p = subprocess.run([sys.executable, s], cwd=head, env=env, capture_output=True, text=True, timeout=1500)
            out = p.stdout + p.stderr; rc = p.returncode
        except subprocess.TimeoutExpired: out, rc = "", "timeout"
        fails = [l.strip() for l in out.splitlines() if re.match(r"\s*(FAIL|FAILED)\b", l)][:6]
        summ = [l.strip() for l in out.splitlines() if "CHECKS" in l or "PASSED" in l or "FAILED" in l][-2:]
        res[s] = {"rc": rc, "fail_lines": fails, "summary": summ, "wall_s": round(time.time() - t, 1), "load1": l0}
    return res
if not (outd / "null.json").exists():
    json.dump(run_all("null"), open(outd / "null.json", "w"), indent=1); print("NULL done", flush=True)
for line in open(pathlib.Path(__file__).with_name("keys.tsv")):
    if not line.strip(): continue
    key = line.split("\t")[0]; o = outd / f"{key}.json"
    if o.exists(): continue
    mut = json.load(open(tree / f"dev/audit/rounds/round11/D3/s1/state/results/complete/{key}.json"))["mutant"]
    fname = mut["anchor"].split(":")[1].split()[0]
    span = fn_span(ORIG, fname); L = ORIG.split("\n")
    hits = [i + 1 for i in range(span[0] - 1, span[1]) if L[i] == mut["old"]] if span else []
    rec = {"key": key, "function": fname, "baseline_line": mut["line"], "head_span": span, "head_lines_matching_old": hits}
    if not hits:
        rec["site"] = "gone"
    else:
        # which occurrence: the baseline's occurrence index of `old` in the function
        B = subprocess.run(["git", "show", "92d38ecb640bd462f2e19c0814d0f0b7df1ee692:" + mut["file"]], cwd=head, capture_output=True, text=True).stdout
        bs = fn_span(B, fname); BL = B.split("\n")
        bhits = [i + 1 for i in range(bs[0] - 1, bs[1]) if BL[i] == mut["old"]]
        idx = bhits.index(mut["line"]); hl = hits[idx] if idx < len(hits) else None
        rec.update(site="moved" if hl != mut["line"] else "same", head_line=hl)
        L[hl - 1] = mut["new"]; F.write_text("\n".join(L))
        try: rec["runs"] = run_all(key)
        finally: F.write_text(ORIG)
        rec["killed_by"] = [s for s, r in rec["runs"].items() if r["rc"] not in (0,)]
    json.dump(rec, open(o, "w"), indent=1); print("HEAD", key, rec.get("site"), rec.get("head_line"), rec.get("killed_by"), flush=True)
print("HEAD-DONE", flush=True)
