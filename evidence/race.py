"""Two concurrent fold() calls over different roots (precheck's base_trace thread beside the head's
trace_steps), against each one's serial result. Usage: race.py <selftest_scope.py> <jobs>"""
import importlib.util, subprocess, sys, tempfile, threading, json
from pathlib import Path
spec = importlib.util.spec_from_file_location("ss", sys.argv[1]); ss = importlib.util.module_from_spec(spec)
sys.modules["ss"] = ss; spec.loader.exec_module(ss)
jobs = int(sys.argv[2]) if len(sys.argv) > 2 else None
tmp = Path(tempfile.mkdtemp())
def mk(name, rel):
    root = tmp / name; (root / rel).parent.mkdir(parents=True); (root / rel).write_text("x\n")
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(root), "-c", "user.name=a", "-c", "user.email=a@b", "commit", "-qm", "i"], check=True)
    td = root.parent / f"{name}-traces"; td.mkdir()
    body = "".join(f'5 openat(AT_FDCWD, "{rel}", O_RDONLY) = 3\n' for _ in range(150000))
    (td / "step-a.trace").write_text(body + "5 +++ exited with 0 +++\n")
    return root, td
steps = [ss.Step("a", "a", "steps.scope.outputs.a == 'true'", "true\n")]
A = mk("A", "tools/x/a.py"); B = mk("B", "tools/y/b.py")
kw = {"jobs": jobs} if jobs else {}
serial = {n: ss.fold(td, steps, root, **kw) for n, (root, td) in (("A", A), ("B", B))}
print("serial A", json.dumps(serial["A"][0].get("a", {}).get("files")), "B", json.dumps(serial["B"][0].get("a", {}).get("files")))
bad = 0
for it in range(10):
    got, err = {}, {}
    def run(n, root, td):
        try: got[n] = ss.fold(td, steps, root, **kw)
        except Exception as e: err[n] = repr(e)
    ts = [threading.Thread(target=run, args=(n, r, t)) for n, (r, t) in (("A", A), ("B", B))]
    [t.start() for t in ts]; [t.join() for t in ts]
    for n in "AB":
        if n in err or got.get(n) != serial[n]:
            bad += 1; print(f"iter {it} {n}:", err.get(n) or json.dumps(got[n][0].get("a", {}).get("files")))
print(f"RESULT race jobs={jobs} concurrent_mismatches={bad}/20")
