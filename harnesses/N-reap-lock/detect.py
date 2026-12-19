"""D14 detector, class N-reap-lock: a stop path waits, unbounded, on something an
in-flight long job holds (a lock taken around the job, or the job's task) before it
kills/cancels that job, so stop latency is the job's remaining time.

Command:  PYTHONPATH=tests/hastub python3 harnesses/N-reap-lock/detect.py --repo .
Property: in every stop path of custom_components/, each wait on a long-job lock or
          a job task is either bounded (a timeout) or comes after the path's first
          kill/terminate/cancel of the job.
Universe (AST, whole package):
  long-job locks = names X such that some `with X:` body (or X.acquire()...) in the
                   package calls a job call (JOB_CALLS below);
  stop paths     = functions passed to atexit.register or async_listen_once(..STOP..),
                   plus every def named async_shutdown / async_unload_entry /
                   async_will_remove_from_hass / *_shutdown_* / _stop;
  seams          = each (stop path, wait) pair: `with X:` / `async with X:` on a
                   long-job lock, X.acquire(...), `await <attribute task>`, and
                   asyncio.wait(...) / .join() / .wait() calls on a job task.
Key:      source order of the wait against the first reap call (kill, terminate,
          cancel) inside the same stop-path body, and the presence of a timeout.
instances = seams unbounded AND before the first reap.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
import ast
import os
import sys

argv = sys.argv[1:]
REPO = os.path.abspath(argv[argv.index("--repo") + 1] if "--repo" in argv else os.getcwd())
PKG = os.path.join(REPO, "custom_components")

JOB_CALLS = {"_read_reply", "_run_in_process", "_await_process", "async_run_optimization",
             "optimize", "run_optimization", "_await_optimize", "solve"}
REAP = {"kill", "terminate", "cancel"}
STOP_NAMES = {"async_shutdown", "async_unload_entry", "async_will_remove_from_hass", "_stop"}


def dotted(n):
    if isinstance(n, ast.Name):
        return n.id
    if isinstance(n, ast.Attribute):
        b = dotted(n.value)
        return f"{b}.{n.attr}" if b else n.attr
    if isinstance(n, ast.Call):
        return dotted(n.func)
    return None


def leaf(n):
    d = dotted(n)
    return d.rsplit(".", 1)[-1] if d else None


def calls_job(nodes):
    for st in nodes:
        for c in ast.walk(st):
            if isinstance(c, ast.Call) and leaf(c.func) in JOB_CALLS:
                return True
    return False


def has_timeout(call):
    return any(k.arg == "timeout" for k in call.keywords) or (
        leaf(call.func) in ("acquire",) and len(call.args) >= 2) or (
        leaf(call.func) in ("wait", "join") and len(call.args) >= 1 and leaf(call.func) != "wait"
    )


def main():
    trees = {}
    for root, _d, files in os.walk(PKG):
        for f in sorted(files):
            if f.endswith(".py"):
                p = os.path.join(root, f)
                try:
                    trees[os.path.relpath(p, REPO)] = ast.parse(open(p, encoding="utf-8").read())
                except SyntaxError:
                    pass
    locks = set()
    for t in trees.values():
        for n in ast.walk(t):
            if isinstance(n, (ast.With, ast.AsyncWith)) and calls_job(n.body):
                for it in n.items:
                    d = dotted(it.context_expr)
                    if d:
                        locks.add(d.rsplit(".", 1)[-1])
    stop_fns = []
    for rel, t in sorted(trees.items()):
        named = set()
        for n in ast.walk(t):
            if isinstance(n, ast.Call):
                fn = dotted(n.func) or ""
                if fn.endswith("atexit.register") and n.args:
                    named.add(leaf(n.args[0]))
                if fn.endswith("async_listen_once") and len(n.args) >= 2 and "STOP" in (dotted(n.args[0]) or ""):
                    named.add(leaf(n.args[1]))
        for n in ast.walk(t):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and (
                    n.name in named or n.name in STOP_NAMES or "_shutdown_" in f"_{n.name}_"):
                stop_fns.append((rel, n))
    seams = []
    for rel, fn in stop_fns:
        events = []  # (lineno, col, kind, detail, bounded)
        for n in ast.walk(fn):
            if isinstance(n, (ast.With, ast.AsyncWith)):
                for it in n.items:
                    nm = leaf(it.context_expr)
                    if nm in locks:
                        events.append((n.lineno, n.col_offset, "wait", f"with {nm}", False))
            elif isinstance(n, ast.Call):
                nm = leaf(n.func)
                base = dotted(n.func.value) if isinstance(n.func, ast.Attribute) else None
                if nm == "acquire" and base and base.rsplit(".", 1)[-1] in locks:
                    events.append((n.lineno, n.col_offset, "wait", f"{base}.acquire", has_timeout(n)))
                elif nm == "wait" and (dotted(n.func) or "") == "asyncio.wait":
                    events.append((n.lineno, n.col_offset, "wait", "asyncio.wait", has_timeout(n)))
                elif nm in REAP:
                    events.append((n.lineno, n.col_offset, "reap", nm, True))
            elif isinstance(n, ast.Await) and isinstance(n.value, (ast.Attribute, ast.Name)):
                events.append((n.lineno, n.col_offset, "wait", f"await {dotted(n.value)}", False))
        events.sort()
        first_reap = next((e[0] for e in events if e[2] == "reap"), None)
        for ln, _c, kind, det, bounded in events:
            if kind != "wait":
                continue
            before = first_reap is None or ln < first_reap
            bad = before and not bounded
            seams.append((f"{rel}:{ln}:{fn.name}: {det} "
                          f"({'bounded' if bounded else 'unbounded'}, {'before' if before else 'after'} first reap"
                          f"{'' if first_reap is None else ' L%d' % first_reap})", bad))
    print(f"# long-job locks: {sorted(locks)}; stop paths: {len(stop_fns)} "
          f"({', '.join(f'{r}:{f.lineno}:{f.name}' for r, f in stop_fns)})")
    inst = 0
    for s, bad in seams:
        inst += bad
        print(f"{s} {'instance' if bad else 'guarded'}")
    print(f"RESULT seams={len(seams)} instances={inst}")


if __name__ == "__main__":
    main()
