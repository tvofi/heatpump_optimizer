"""Old shape vs new shape over a two-branch merge, in process (no 300 s harness timeout).

For each commit: the tree and scopes.json at that commit, text_ledger units of every ledger-seat
file at that commit. OLD = the checks the shipped self-test and harness run (committed caps);
NEW = this branch's (hermetic_caps in --self-test, caps lifted in owner_only_channel's SCOPES arm).
"""
import sys, json, subprocess, importlib.util, io, contextlib, copy
repo, refs = sys.argv[1], sys.argv[2:]
spec = importlib.util.spec_from_file_location("cs", f"{repo}/tools/audit/check_scopes.py")
cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
cache = {}
DIM = "D242"
src = ["S1", "S2", "S3", "S4", "S5"]; steps = ["M1", "M2", "M3", "M4"]
good = {"s1": [{"files": ["**"], "steps": ["M1", "M2"], "axis": ["S1"]}], "s2": [{"files": ["**"], "steps": ["M3", "M4"], "axis": ["S1"]}],
        "s3": [{"files": ["**"], "steps": steps, "axis": ["S2"]}], "s4": [{"files": ["**"], "steps": steps, "axis": ["S3"]}],
        "s5": [{"files": ["**"], "steps": steps, "axis": ["S4", "S5"]}]}

def quiet(fn, *a):
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        r = fn(*a)
    return r, o.getvalue()

for ref in refs:
    ls = subprocess.check_output(["git", "-C", repo, "ls-tree", "-r", ref], text=True).splitlines()
    blob = {l.split("\t", 1)[1]: l.split()[2] for l in ls}
    tree = set(blob)
    sc = json.loads(subprocess.check_output(["git", "-C", repo, "show", f"{ref}:dev/audit/config/scopes.json"], text=True))
    files = set()
    for dim, d in sc.items():
        if not dim.startswith("_") and "ledger" in d:
            fo = cs.resolver(d, tree)[1]
            files |= set().union(*[fo(b) for bl in d["seats"].values() for b in bl])
    todo = [f for f in files if (f, blob[f]) not in cache]
    if todo:
        p = subprocess.run(["git", "-C", repo, "cat-file", "--batch"], input="".join(blob[f] + "\n" for f in todo).encode(), capture_output=True).stdout
        i = 0
        for f in todo:
            nl = p.index(b"\n", i); size = int(p[i:nl].split()[2]); body = p[nl + 1:nl + 1 + size]; i = nl + 1 + size + 1
            try: t = body.decode("utf-8")
            except UnicodeDecodeError: t = ""
            cache[f, blob[f]] = {d: len(cs.text_ledger.units_of(f, t, d)) for d in ("D5", "D6")}
    units = lambda dim, f: cache[f, blob[f]][dim]
    ledger = {k: v for k, v in sc.items() if isinstance(v, dict) and "ledger" in v}
    # check_scopes --self-test's live-scope arm (`null control: the live D5 and D6 pass the cap and the line`)
    old_st, out_st = quiet(cs.check, ledger, tree, {}, units)
    herm = cs.hermetic_caps(sc, tree, units)
    new_st, _ = quiet(cs.check, {k: herm[k] for k in ledger}, tree, {}, units)
    # owner_only_channel SCOPES null: every dimension of the table plus the planned fixture dimension
    planned = {DIM: {"mode": "cells", "universe": [], "axis": {"source": src}, "steps": steps, "seats": good, "owner_only": True}}
    old_tab = {**sc, **planned}
    lifted = copy.deepcopy(sc)
    for d in lifted.values():
        if isinstance(d, dict) and "ledger" in d:
            d["ledger"]["max_units"] = sys.maxsize
    new_tab = {**lifted, **planned}
    old_h, out_h = quiet(cs.check, old_tab, tree, {}, units)
    new_h, _ = quiet(cs.check, new_tab, tree, {}, units)
    over = [l.strip() for l in (out_st + out_h).splitlines() if "over ledger.max_units" in l]
    print(f"{ref[:10]}  self-test live arm OLD={'pass' if old_st else 'FAIL'} NEW={'pass' if new_st else 'FAIL'}  "
          f"SCOPES null OLD={'pass' if old_h else 'FAIL'} NEW={'pass' if new_h else 'FAIL'}  {sorted(set(over))}", flush=True)
