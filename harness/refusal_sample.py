#!/usr/bin/env python3
"""Verifier D11-late, s3-01. A seeded random sample of the finder's 1067 sites, emptied by MY edit, each run in its own clone with no network.
Edit: Python -> the statement's AST node replaced (`return 0` for a non-zero return, `pass` otherwise, i.e. an exit FALLS THROUGH rather
than exiting 0: a stricter emptying than the finder's sys.exit(0)); shell/JS -> the exit/return number set to 0, `throw`->`void`.
Every edited file must parse (compile / bash -n / node --check) or the site is `invalid`, never a survivor.
survives = the tool's own --self-test exits 0 on the edited file; a tool whose unedited file is not green is `skipped`.
Null: the unedited file plus a trailing comment. Counts agreement with the finder's recorded rc per stratum (its survivors / its reds).
Run: python3 refusal_sample.py --src <git tree> --rows results_tools.json --work DIR [--n 60] [--seed 12] [--jobs 3] [--timeout 150]"""
import argparse, ast, collections, concurrent.futures as cf, json, os, pathlib, queue, random, re, shutil, subprocess, time
p = argparse.ArgumentParser(); [p.add_argument(x, required=True) for x in ("--src", "--rows", "--work")]
for x, d in (("--n", 60), ("--seed", 12), ("--jobs", 3), ("--timeout", 150)): p.add_argument(x, type=int, default=d)
a = p.parse_args(); W = pathlib.Path(a.work); W.mkdir(parents=True, exist_ok=True)
rows = json.load(open(a.rows)); S = random.Random(a.seed).sample(sorted(rows, key=lambda r: (r["file"], r["line"], r["text"])), a.n)
SP = {"gh_comment.py": ["python3", "tools/audit/seat/gh_comment.py", "self-test"]}
def cmd(f): return SP.get(pathlib.Path(f).name) or [{"py": "python3", "sh": "bash", "mjs": "node"}[f.rsplit(".", 1)[1]], f, "--self-test"]
def run(T, f):
    env = {k: v for k, v in os.environ.items() if not re.search("TOKEN|SELFTEST_TRACE", k)}; env["HOME"] = str(T / ".h"); (T / ".h").mkdir(exist_ok=True)
    try: return subprocess.run(["unshare", "-n", "timeout", "-k", "5", str(a.timeout), *cmd(f)], cwd=T, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
    except Exception as e: return f"err {e}"
def empty(src, r):
    L = src.split("\n"); i = r["line"] - 1
    if r["file"].endswith(".py"):
        n = [x for x in ast.walk(ast.parse(src)) if isinstance(x, ast.stmt) and not hasattr(x, "body") and x.lineno <= i + 1 <= x.end_lineno]
        if not n: return None
        x = min(n, key=lambda x: (x.lineno != i + 1, x.end_lineno - x.lineno)); rep = "return 0" if isinstance(x, ast.Return) else "pass"
        b = src.encode().split(b"\n"); pre = b[x.lineno-1][:x.col_offset]; post = b[x.end_lineno-1][x.end_col_offset:]
        return b"\n".join(b[:x.lineno-1] + [pre + rep.encode() + post] + b[x.end_lineno:]).decode()
    o = L[i]
    L[i] = re.sub(r"\b(exit|return) [1-9]\d*\b", r"\1 0", o) if r["file"].endswith(".sh") else re.sub(r"(process\.exit\(|exitCode = |return )[1-9]\d*", r"\g<1>0", re.sub(r"\bthrow new\b", "void new", re.sub(r"\b\w+(\.push\()", r"[]\1", o) if r["kind"] == "problem" else o))
    return None if L[i] == o else "\n".join(L)
Q = queue.Queue()
for j in range(a.jobs):
    T = W / f"t{j}"
    if not T.exists(): subprocess.run(["cp", "-a", a.src, str(T)], check=True)
    Q.put(T)
base = {}
def one(r):
    T = Q.get(); t0 = time.time(); f = T / r["file"]; src = f.read_text(); f0 = r["file"]
    try:
        if not f0.endswith((".py", ".sh", ".mjs")): return r, "skipped-type"
        if f0 not in base: f.write_text(src + ("\n// n\n" if f0.endswith("mjs") else "\n# n\n")); base[f0] = run(T, f0)
        if base[f0] != 0: return r, f"skipped-control-rc{base[f0]}"
        e = empty(src, r)
        if e is None: return r, "no-edit"
        f.write_text(e); chk = {"py": ["python3", "-m", "py_compile"], "sh": ["bash", "-n"], "js": ["node", "--check"]}[f0.rsplit(".", 1)[1][-2:]]
        if subprocess.run([*chk, str(f)], capture_output=True).returncode: return r, "invalid"
        return r, run(T, f0)
    finally:
        f.write_text(src); subprocess.run(["git", "checkout", "-q", "--", "."], cwd=T); Q.put(T)
with cf.ThreadPoolExecutor(a.jobs) as ex, open(W / "out.jsonl", "a") as o:
    R = []
    for r, v in ex.map(one, S): R.append((r, v)); o.write(json.dumps({"file": r["file"], "line": r["line"], "kind": r["kind"], "finder_rc": r["control_rc"], "mine": v}) + "\n"); o.flush()
m = [(r, v) for r, v in R if isinstance(v, int)]; c = collections.Counter(("finder-survives" if r["control_rc"] == 0 else "finder-red", "survives" if v == 0 else "red") for r, v in m)
k = sum(v == 0 for _, v in m)
print(f"RESULT sampled={len(R)} measured={len(m)} mine_survive={k} share={k/max(1,len(m)):.2f} finder_share_same_sites={sum(r['control_rc']==0 for r, _ in m)/max(1,len(m)):.2f} population_share={477/1067:.2f}\nRESULT table={dict(c)}\nRESULT other={dict(collections.Counter(v for _, v in R if not isinstance(v, int)))}")
