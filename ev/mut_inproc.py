"""Reviewer's mutation run: the tracked driver's own draw (mutant_run.diff_mutants), judged in-process on the class's
gate controls (null, every plant with its recorded expectation, both refusals) and the tree count; one fork per mutant,
20 s limit. ast.parse is cached by text across mutants. usage: mut_inproc.py <root> <base> <workers>"""
import ast, contextlib, io, json, multiprocessing as mp, os, signal, sys, types
from pathlib import Path
root, base, W = Path(sys.argv[1]).resolve(), sys.argv[2], int(sys.argv[3])
os.chdir(root); sys.path.insert(0, str(root/"tools/audit/seat")); sys.path.insert(0, str(root/"tools/audit/classes"))
import mutant_run as M
REL = "tools/audit/classes/n_untracked_task.py"
ROW = json.loads((root/"dev/audit/config/class_ratchet.json").read_text())
ROW = ROW.get("classes", ROW)["N-untracked-task"]
_p, _c = ast.parse, {}
def parse(s, *a, **k):
    if s not in _c: _c[s] = _p(s, *a, **k)
    return _c[s]
def run(mod, args):
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out): rc = mod.main(args)
    except SystemExit as e: return 1 if e.code else 0, str(e.code)
    except Exception as e: return 1, repr(e)
    line = [l for l in out.getvalue().splitlines() if l.startswith("RESULT seams=")]
    return rc, int(line[-1].split("=")[1].split()[0]) if line else None
def verdict(text):
    mod = types.ModuleType("n_untracked_task"); mod.__file__ = str(root/REL)
    exec(compile(text, REL, "exec"), mod.__dict__)
    ast.parse = parse
    if run(mod, []) != (0, ROW["count"]): return "KILLED tree"
    if run(mod, ["--null"]) != (0, 0): return "KILLED null"
    for p in ROW["perturb"]:
        if run(mod, p["args"]) != (0, p.get("expect", 1)): return "KILLED " + p["args"][-1]
    for r, msg in ((["--pkg", "custom_components/no_such_package"], "missing package directory"),
                   (["--pkg", "custom_components/heatpump_optimizer/translations"], "empty package directory")):
        rc, m = run(mod, r)
        if not rc or msg not in str(m): return "KILLED refuse"
    return "SURVIVED"
def one(m):
    def die(*_): raise TimeoutError
    signal.signal(signal.SIGALRM, die); signal.alarm(20)
    try: v = verdict(m[3])
    except TimeoutError: v = "KILLED timeout"
    except BaseException as e: v = f"KILLED {type(e).__name__}"
    finally: signal.alarm(0)
    return f"{v}\t{m[0]}:{m[1]} {m[2]}"
if __name__ == "__main__":
    v = verdict((root/REL).read_text()); print("BASELINE", v, flush=True); assert v == "SURVIVED"
    ms = [m for m in M.diff_mutants(root, f"{base}...HEAD", root)]
    other = [m for m in ms if m[0] != REL]; ms = [m for m in ms if m[0] == REL]
    print(f"DRAWN {len(ms)} of {REL}; elsewhere {len(other)}", flush=True)
    with mp.Pool(W, maxtasksperchild=8) as p: res = p.map(one, ms, chunksize=2)
    print("\n".join(res)); print(f"RESULT mutants={len(res)} survived={sum(r.startswith('SURVIVED') for r in res)}")
