"""features_block.py --emit-prelude's algorithm, with the header built once and one fork per round.

features_block re-imports the 105k-line header in a fresh subprocess for every
missing name, which is why FROST-HOLD and HONEST-STARTS-RUNS timed out at
1200 s. This builds the header namespace once and forks a child per round, so
each round costs only the block's own run. The rule is the same: a missing
name takes its last top-level binding between the header and the block that
lies before its use (before the block, or before the prelude statement that
needed it at module level). Each child starts from the parent's untouched
copy, so no round sees an earlier round's monkeypatches.

usage (repo root, CI venv):
  python3 spike/fast_prelude.py REPO OUT FIRST LAST [--per-run S] [--seed FILE]
FIRST..LAST are the block's 1-based line numbers in tests/features.py.
--seed FILE starts from the statements of an earlier (partial) prelude.
--faithful keeps features_block's binder rule, under which an attribute store
(`_pa._store = ...`) is a binding of its base name. Without it (the default),
only a Name/Tuple/List target binds: the faithful rule executes monkeypatches
without their restores (RESIDUE-PINS and CEILING-PROBE then raise
AttributeError standalone, from `_coord_mod._await_optimize = ...`).
Exit 0 once the block runs without raising; 1 on an unbound name or another error.
"""
import ast
import os
import pickle
import re
import signal
import sys
import time
import traceback

repo, out, first, last = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
FAITHFUL = "--faithful" in sys.argv
per_run = int(sys.argv[sys.argv.index("--per-run") + 1]) if "--per-run" in sys.argv else 3600
path = os.path.join(os.path.abspath(repo), "tests", "features.py")
os.chdir(repo)
sys.path[:0] = [os.path.join(os.path.abspath("."), p) for p in ("tests/hastub", "custom_components", "tests")]
source = open(path, encoding="utf-8").read()
lines = source.splitlines(keepends=True)
cut = source.index('R = Results("Feature modules")')
lo = source[:cut].count("\n") + 1
binders = {}
for n in ast.parse(source).body:
    if not lo < n.lineno < first:
        continue
    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        names = {n.name}
    elif isinstance(n, (ast.Import, ast.ImportFrom)):
        names = {(a.asname or a.name).split(".")[0] for a in n.names}
    elif isinstance(n, (ast.Assign, ast.AnnAssign)):
        ts = n.targets if isinstance(n, ast.Assign) else [n.target]
        if FAITHFUL:  # features_block._binders: `_pa.x = v` counts as a binding of `_pa`
            names = {x.id for t in ts for x in ast.walk(t) if isinstance(x, ast.Name)}
        else:  # a binding is a Name, Tuple or List target; an attribute or item store binds nothing
            names = {x.id for t in ts if isinstance(t, (ast.Name, ast.Tuple, ast.List))
                     for x in ast.walk(t) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)}
    else:
        continue
    for name in names:
        binders.setdefault(name, []).append(n)
by_line = {n.lineno: n for ns in binders.values() for n in ns}
chosen = []
if "--seed" in sys.argv:
    seed = open(sys.argv[sys.argv.index("--seed") + 1]).read()
    for n in sorted(by_line.values(), key=lambda n: n.lineno):
        seg = "".join(lines[n.lineno - 1:n.end_lineno])
        if seg in seed and n not in chosen:
            chosen.append(n)
ns = {"__file__": path, "__name__": "features_block"}
t0 = time.time()
exec(compile(source[:cut], path, "exec"), ns)
exec(compile('R = Results("features block")', path, "exec"), ns)
print(f"header built in {time.time() - t0:.0f} s; seed {len(chosen)} statement(s)", flush=True)
block_code = compile("\n" * (first - 1) + "".join(lines[first - 1:last]), f"{path}[block]", "exec")


def child(w):
    signal.alarm(per_run)
    res = ("ok", None, None)
    try:
        for n in sorted(chosen, key=lambda n: n.lineno):
            seg = "\n" * (n.lineno - 1) + "".join(lines[n.lineno - 1:n.end_lineno])
            exec(compile(seg, f"prelude:{n.lineno}", "exec"), ns)
        exec(block_code, ns)
    except SystemExit:
        pass
    except NameError as e:
        m = re.match(r"name '(\w+)' is not defined", str(e))
        mods = [f for f, _ in traceback.walk_tb(e.__traceback__) if f.f_code.co_name == "<module>"]
        at = mods[-1].f_code.co_filename if mods else ""
        before = int(at.split(":")[1]) if at.startswith("prelude:") else first
        res = ("name", m.group(1) if m else None, before) if m else ("other", traceback.format_exc()[-2000:], None)
    except BaseException:
        res = ("other", traceback.format_exc()[-2000:], None)
    os.write(w, pickle.dumps(res))
    os._exit(0)


rounds = 0
while True:
    with open(out, "w", encoding="utf-8") as f:
        f.write("".join("".join(lines[n.lineno - 1:n.end_lineno]) for n in sorted(chosen, key=lambda n: n.lineno)))
    r, w = os.pipe()
    t1 = time.time()
    pid = os.fork()
    if pid == 0:
        os.close(r)
        devnull = os.open(os.devnull, os.O_WRONLY)
        os.dup2(devnull, 1)
        child(w)
    os.close(w)
    data = b""
    while chunk := os.read(r, 65536):
        data += chunk
    os.close(r)
    os.waitpid(pid, 0)
    rounds += 1
    kind, a, b = pickle.loads(data) if data else ("other", "child died (alarm or signal)", None)
    print(f"round {rounds}: {kind} {a if kind == 'name' else ''} ({time.time() - t1:.0f} s)", flush=True)
    if kind == "ok":
        print(f"prelude of {len(chosen)} statement(s) written to {out}")
        sys.exit(0)
    if kind == "other":
        print(f"the block raised other than a NameError:\n{a}")
        sys.exit(1)
    found = [n for n in binders.get(a, []) if n.lineno < b]
    if not found or found[-1] in chosen:
        print(f"no earlier statement binds {a!r} before line {b}")
        sys.exit(1)
    chosen.append(found[-1])
