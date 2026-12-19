#!/usr/bin/env python3
"""automut.py FILE...: per file, pick up to K refusal exits (return 1/2, sys.exit(1/2|str), exit 1 in sh)
outside self-test functions; neutralise each (-> success) one at a time in tree3; run the file's --self-test; print KILLED/SURVIVED."""
import ast, os, re, subprocess, sys, pathlib
T = pathlib.Path(__file__).resolve().parent / "tree3"
K = int(os.environ.get("K", "2"))
def py_sites(src):
    tree = ast.parse(src); sites = []
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)): continue
        if re.search(r"self_?test|selftest|^_?check$|^t$|^run$|plant|mutant", fn.name): continue
        for n in ast.walk(fn):
            if isinstance(n, ast.Return) and isinstance(n.value, ast.Constant) and n.value.value in (1, 2) and n.value.value is not True:
                sites.append((n.lineno, fn.name))
            if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "exit" and getattr(n.func, "value", None) is not None and getattr(n.func.value, "id", "") == "sys" and n.args:
                a = n.args[0]
                if (isinstance(a, ast.Constant) and a.value in (1, 2) and a.value is not True) or isinstance(a, (ast.JoinedStr,)) or (isinstance(a, ast.Constant) and isinstance(a.value, str)):
                    sites.append((n.lineno, fn.name))
    return sorted(set(sites))
def sh_sites(lines):
    out = []; skip = False
    for i, l in enumerate(lines, 1):
        if re.search(r"self.?test", l) and re.search(r"\(\)\s*\{|\)\s*$", l): skip = True
        if skip and re.match(r"^\}", l): skip = False; continue
        if not skip and re.match(r"^\s*(exit|return) [12]\s*(#.*)?$", l): out.append((i, "sh"))
    return out
for f in sys.argv[1:]:
    p = T / f; src = p.read_text(); lines = src.splitlines(keepends=True)
    try:
        sites = py_sites(src) if f.endswith(".py") else sh_sites(lines)
    except SyntaxError as e:
        print(f"{f} PARSE {e}"); continue
    if not sites: print(f"{f} NOSITE"); continue
    pick = [sites[0]] + ([sites[len(sites)//2]] if len(sites) > 2 and K > 1 else []) + ([sites[-1]] if len(sites) > 1 and K > 2 else [])
    for ln, fn in pick:
        old = lines[ln-1]
        if f.endswith(".py"):
            new = re.sub(r"return [12]\b", "return 0", old)
            new = re.sub(r"sys\.exit\(.*\)", "sys.exit(0)", new) if new == old else new
        else:
            new = re.sub(r"(exit|return) [12]", r"\1 0", old)
        if new == old: print(f"{f}:{ln} NOAPPLY {old.strip()}"); continue
        p.write_text("".join(lines[:ln-1] + [new] + lines[ln:]))
        cmd = ["python3", f, "--self-test"] if f.endswith(".py") else ["bash", f, "--self-test"]
        try:
            r = subprocess.run(cmd, cwd=T, capture_output=True, text=True, timeout=int(os.environ.get("TMO","240")), stdin=subprocess.DEVNULL, env=dict(os.environ, PYTHONPATH="tests/hastub"))
            o = (r.stdout + r.stderr).strip().splitlines(); rc = r.returncode
            res = "KILLED" if rc else "SURVIVED"; tail = o[-1][:110] if o else ""
        except subprocess.TimeoutExpired:
            res, rc, tail = "TIMEOUT", "-", ""
        finally:
            p.write_text(src)
        print(f"{f}:{ln} {res} rc={rc} fn={fn} [{old.strip()[:70]}] | {tail}", flush=True)
