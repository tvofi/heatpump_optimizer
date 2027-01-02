"""testbill.py ROOT: how each test and tool reaches the worker's names through the coordinator, and which of those go quiet.

loud   = the name is gone from the coordinator, so the read or the patch raises
quiet  = nothing raises: an assignment makes a new name nobody reads, a getattr default answers, or a patch stays
         on the coordinator while the caller has left it
"""
import ast, collections, re, sys
from pathlib import Path
GONE = {"_PROCESS_LOCK", "_PROCESS_WORKER", "_JOB_LOCK", "_JOB_IN_WORKER", "_PROCESS_ATEXIT", "_WORKER_FALLBACK_CAUSES", "_worker_env", "_ensure_worker",
        "_shutdown_process_pool", "async_register_worker_shutdown", "_run_in_process", "_note_worker_fallback", "WORKER_FALLBACK_CAP",
        "PROCESS_REPLY_TIMEOUT_S", "_SHUTDOWN_LOCK_TIMEOUT_S", "ProcessWorkerUnavailable", "ProcessWorkerTimeout", "subprocess", "atexit", "pickle", "threading", "os", "sys"}
LEFT = {"_await_process"}
rows = collections.defaultdict(collections.Counter)
where = collections.defaultdict(list)
root = Path(sys.argv[1])
for p in sorted([*root.glob("tests/*.py"), *root.glob("tools/**/*.py")]):
    src = p.read_text(encoding="utf-8")
    if "coordinator" not in src: continue
    tree, al = ast.parse(src), set()
    for _ in range(2):
        for n in ast.walk(tree):
            if isinstance(n, ast.ImportFrom) and (n.module or "").endswith("heatpump_optimizer"):
                al |= {a.asname or a.name for a in n.names if a.name in ("coordinator",)}
            elif isinstance(n, ast.Import):
                al |= {a.asname for a in n.names if a.asname and a.name.endswith("heatpump_optimizer.coordinator")}
            elif isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name):
                v = ast.unparse(n.value)
                if v in al or re.fullmatch(r"(importlib\.import_module|sys\.modules\.get|sys\.modules)[\[(].*heatpump_optimizer\.coordinator['\"][\])]", v):
                    al.add(n.targets[0].id)
    def note(kind, n, name):
        rows[p.name][kind] += 1; where[kind].append(f"{p.name}:{n.lineno} {name}")
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom) and (n.module or "").endswith("heatpump_optimizer.coordinator"):
            for a in n.names:
                if a.name in GONE: note("loud import", n, a.name)
                if a.name in LEFT: note("still there, import", n, a.name)
        elif isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in al and n.attr in GONE | LEFT:
            store = isinstance(n.ctx, ast.Store)
            note("QUIET assignment" if store else "loud read" if n.attr in GONE else "still there, read", n, n.attr)
        elif isinstance(n, ast.Call):
            a = n.args
            if len(a) > 1 and isinstance(a[0], ast.Name) and a[0].id in al and isinstance(a[1], ast.Constant) and a[1].value in GONE | LEFT:
                f = ast.unparse(n.func)
                if f.endswith("getattr"): note("QUIET getattr default" if len(a) > 2 else "loud read", n, a[1].value)
                elif f.endswith("setattr"): note("QUIET assignment", n, a[1].value)
                elif f.endswith("patch.object"): note("QUIET patch: caller moved" if a[1].value in LEFT else "loud patch", n, a[1].value)
            if a and isinstance(a[0], ast.Name) and a[0].id in al and ast.unparse(n.func).endswith("patch.multiple"):
                for k in n.keywords:
                    if k.arg in GONE | LEFT: note("QUIET patch: caller moved" if k.arg in LEFT else "loud patch", n, k.arg)
kinds = sorted({k for c in rows.values() for k in c})
tot = collections.Counter()
for c in rows.values(): tot.update(c)
print("TOTAL", dict(tot), "in", len(rows), "files")
for f, c in sorted(rows.items(), key=lambda x: -sum(x[1].values())): print(f"  {f}: {dict(c)}")
for k in kinds:
    if k.startswith("QUIET"): print(k, "|", "; ".join(where[k][:60]))
