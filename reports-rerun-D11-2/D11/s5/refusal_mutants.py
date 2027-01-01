#!/usr/bin/env python3
"""D11-s5 M4: neuter every refusal site of a seat instrument, one at a time, and run its control.

Metric: per instrument, refusal sites whose neutering leaves every control command green (SURVIVED).
Refusal site: `raise`, `return <nonzero int>`, `sys.exit(<nonzero>)`, a call to die/refuse/fail, an
append to a problem list, `return 1 if ..`, and in a tool with three such or fewer every early
return of False or a reason (python, by AST); `exit N`, `return N`, `die` (shell) -- outside self-test code.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/refusal_mutants.py OUT.tsv [file ...]
      controls come from controls_map.json beside this file, else `<file> --self-test`; CMAP=cross_map.json
      drives the callers' controls over the survivors instead.
      ALLIF=1 neuters every `if` instead, for a tool that has no refusal site by the rule above.
      --list prints the sites (the enumerator) and runs nothing.
Perturbation: the edit is the perturbation; the CONTROL row is the same command on the unedited file.
Isolation: a private clone per worker; each run has no network, no credentials, its own PID space,
a temp HOME, and a read-only root apart from its clone, so a neutered refusal can reach nothing real.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux container (needs root for unshare).
Expected: deterministic counts, tolerance 0. Cells already in OUT.tsv are skipped.
"""
import ast, glob, json, os, queue, re, subprocess, sys, threading, time
for v in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "VECLIB"):
    os.environ.setdefault(v + ("_MAXIMUM_THREADS" if v == "VECLIB" else "_NUM_THREADS"), "1")
SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("MUTROOT") or os.path.join(os.path.expanduser("~"), "work", "mut")
TESTFN = re.compile(r"self_?test|^_?test|fixture|mutant", re.I)
PROBLEM = re.compile(r"problem|error|fail|bad|refus|fault|issue|reason|violat|miss|stale|warn", re.I)
CALLS = {"die", "refuse", "fail", "_die", "_refuse", "_fail", "abort", "usage"}


def py_sites(src, wide=False):
    raw, out = src.encode(), []
    starts = [0]
    for l in raw.splitlines(True):
        starts.append(starts[-1] + len(l))

    def add(n, kind, new):
        out.append((n.lineno, kind, starts[n.lineno - 1] + n.col_offset,
                    starts[n.end_lineno - 1] + n.end_col_offset, new))

    def nonzero(e):
        if isinstance(e, ast.UnaryOp):
            e = e.operand
        return isinstance(e, ast.Constant) and not isinstance(e.value, bool) and bool(e.value)

    def verdict(b):
        """an early return of False, a reason string, or a tuple led by either: a refusal by value"""
        v = b.value if isinstance(b, ast.Return) else None
        v = v.elts[0] if isinstance(v, ast.Tuple) and v.elts else v
        return isinstance(v, ast.JoinedStr) or isinstance(v, ast.Constant) and \
            (v.value is False or isinstance(v.value, str) and v.value != "" or type(v.value) is int and v.value)

    def walk(n):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and TESTFN.search(n.name):
            return
        if isinstance(n, ast.Raise) and n.exc is not None:
            add(n, "raise", "pass")
        elif isinstance(n, ast.Return) and isinstance(n.value, ast.Constant) \
                and type(n.value.value) is int and n.value.value:
            add(n, "return", "return 0")
        elif isinstance(n, ast.Return) and isinstance(n.value, ast.IfExp) and \
                any(isinstance(b, ast.Constant) and type(b.value) is int and b.value
                    for b in (n.value.body, n.value.orelse)):
            add(n, "status", "return 0")
        elif isinstance(n, ast.If) and (os.environ.get("ALLIF") or wide and any(verdict(b) for b in n.body)):
            add(n.test, "guard", "(False)")
        elif isinstance(n, ast.Expr) and isinstance(n.value, ast.Call):
            f, a = n.value.func, n.value.args
            nm = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
            own = ast.unparse(f.value) if isinstance(f, ast.Attribute) else ""
            if nm == "exit" and own in ("sys", "os", "") and a and nonzero(a[0]):
                add(n, "exit", "pass")
            elif nm in CALLS:
                add(n, "call", "pass")
            elif nm in ("append", "add") and PROBLEM.search(own):
                add(n, "append", "pass")
        for c in ast.iter_child_nodes(n):
            walk(c)
    walk(ast.parse(src))
    return raw, out


def sh_sites(src):
    raw, out, pos, intest = src.encode(), [], 0, False
    for i, l in enumerate(src.splitlines(True), 1):
        if re.match(r"\w*(self_?test|selftest)\w*\s*\(\)", l):
            intest = True
        code = "" if l.lstrip().startswith("#") else l
        if not intest:
            for m in re.finditer(r"(?:(?<=[\s;{&|(])|^)(exit [1-9]\d*|return [1-9]\d*|die(?= )(?!\s*\(\))|refuse(?= )(?!\s*\(\)))", code):
                w = m.group(1)
                if "self-test:" in l[m.start(1):] or "self-test:" in l[:m.start(1)]:
                    continue  # an inlined self-test's own assertion (train.sh), not a refusal
                a = pos + len(l[:m.start(1)].encode())
                out.append((i, w.split()[0], a, a + len(w.encode()), "return 0" if w.startswith("return") else ":"))
        if intest and l.startswith("}"):
            intest = False
        pos += len(l.encode())
    return raw, out


def sites(f):
    src = open(f, encoding="utf-8").read()
    if f.endswith(".py") and len(py_sites(src)[1]) <= 3:  # refuses by value: read its guards too
        return py_sites(src, True)
    return py_sites(src) if f.endswith(".py") else sh_sites(src) if f.endswith(".sh") else (src.encode(), [])


BOX = """set -e
mount --make-rprivate /
mount --bind "$W" "$W"
mount -t tmpfs tmpfs /tmp
mount -o remount,bind,ro /
ip link set lo up 2>/dev/null || true
cd "$W"; exec env -i PATH="$PATH" HOME=/tmp TMPDIR=/tmp LANG=C.UTF-8 PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1 SEAT_TREE="$SEAT_TREE" \
 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t \
 bash -c "$CMD"
"""


# NOPID=1 for pr_args.sh and update_pr.sh: their reap rows read real process trees and go red in a PID namespace
PIDNS = [] if os.environ.get("NOPID") else ["-p", "--fork", "--kill-child", "--mount-proc"]


def run(w, cmd, limit):
    t = time.time()
    p = subprocess.Popen(["unshare", "-n", "-m", *PIDNS, "bash", "-c", BOX],
                         env={"PATH": os.path.dirname(sys.executable) + ":" + os.environ["PATH"], "W": w, "CMD": cmd, "SEAT_TREE": os.getcwd()},
                         stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        o, _ = p.communicate(timeout=limit); rc = p.returncode
    except subprocess.TimeoutExpired:
        p.kill(); o, _ = p.communicate(); rc = "TIMEOUT"
    lines = [x for x in o.decode(errors="replace").splitlines() if x.strip()]
    bad = [x.strip()[:110] for x in lines if re.search(r"\bFAIL|Traceback|Error\b", x)][:9] if rc else []
    return rc, time.time() - t, " // ".join([(lines or [""])[-1][:160]] + bad).replace("\t", " ")


def main():
    args = [a for a in sys.argv[1:] if a != "--list"]
    listing = "--list" in sys.argv
    out = None if listing else args.pop(0)
    files = args or sorted(f for f in glob.glob("tools/audit/seat/[p-z]*") if f.endswith((".py", ".sh")))
    if listing:
        for f in files:
            for s in sites(f)[1]:
                print(f"{f}:{s[0]}:{s[1]}")
        return 0
    cmap = {}
    mapping = HERE + "/" + os.environ.get("CMAP", "controls_map.json")
    if os.path.exists(mapping):
        cmap = json.load(open(mapping))
    only = {tuple(x) for x in cmap.pop("ONLY", [])}  # [file, line] pairs: a second control over first-pass survivors
    seen = [l.rstrip("\n").split("\t") for l in open(out)] if os.path.exists(out) else []
    done = {(r[0], r[1]) for r in seen if r[2] != "RED"}
    timed = {r[0]: float(r[3]) for r in seen if r[1] == "CONTROL" and r[2] == "ok"}  # a red control is taken again
    os.makedirs(ROOT, exist_ok=True)
    jobs = int(os.environ.get("JOBS", "4"))
    pool, lock, fh = queue.Queue(), threading.Lock(), open(out, "a")
    for i in range(jobs):
        w = f"{ROOT}/w{i}"
        if not os.path.isdir(w):
            subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", os.getcwd(), w], check=True)
            subprocess.run(["git", "-C", w, "checkout", "-q", "--detach", SHA], check=True)
        pool.put(w)

    def emit(*r):
        with lock:
            line = "\t".join(map(str, r)); print(line, flush=True); fh.write(line + "\n"); fh.flush()
    base = {}
    tasks = queue.Queue()

    def control(f):
        cmds = cmap.get(f, [("python3 " if f.endswith(".py") else "bash ") + f + " --self-test"])
        if f in timed:
            base[f] = (cmds, [(0, timed[f], "")] * len(cmds)); return
        w = pool.get()
        try:
            rs = [run(w, c, 1500) for c in cmds]
        finally:
            pool.put(w)
        base[f] = (cmds, rs)
        if (f, "CONTROL") not in done:
            emit(f, "CONTROL", "ok" if all(r[0] == 0 for r in rs) else "RED", round(sum(r[1] for r in rs), 1),
                 " | ".join(f"{c} -> {r[0]} {r[2]}" for c, r in zip(cmds, rs)))

    def mutant(f, raw, s):
        cmds, rs = base[f]
        w = pool.get(); path = f"{w}/{f}"
        try:
            with open(path, "wb") as h:
                h.write(raw[:s[2]] + s[4].encode() + raw[s[3]:])
            v, sec, note = "SURVIVED", 0.0, ""
            for c, b in zip(cmds, rs):
                rc, t, last = run(w, c, 3 * b[1] + 30); sec += t
                if rc != 0:
                    v, note = "killed", f"{rc} {last}"; break
            emit(f, f"{s[0]}:{s[1]}:{s[2]}", v, round(sec, 1), note)
        finally:
            with open(path, "wb") as h:
                h.write(raw)
            pool.put(w)

    def worker():
        while True:
            try:
                fn, a = tasks.get_nowait()
            except queue.Empty:
                return
            try:
                fn(*a)
            except Exception as e:  # a lost cell is re-run by the next start: it wrote no row
                print("LOST", a[0], type(e).__name__, e, flush=True)

    def drain():
        ts = [threading.Thread(target=worker) for _ in range(jobs)]
        [t.start() for t in ts]; [t.join() for t in ts]
    todo = [(f, *sites(f)) for f in files]
    for f, _, _ in todo:
        tasks.put((control, (f,)))
    drain()
    # cheapest instruments first, so most of the universe is answered early
    for f, raw, ss in sorted(todo, key=lambda x: sum(r[1] for r in base[x[0]][1]) if x[0] in base else 0):
        if f in base and all(r[0] == 0 for r in base[f][1]):
            for s in ss:
                if (f, f"{s[0]}:{s[1]}:{s[2]}") not in done and (not only or (f, s[0]) in only):
                    tasks.put((mutant, (f, raw, s)))
    drain()
    rows = [l.rstrip("\n").split("\t") for l in open(out)]
    for v in ("killed", "SURVIVED"):
        print(f"RESULT {v.lower()}={sum(r[2] == v for r in rows)} sites")
    print(f"RESULT control_red={sum(any(r[0] == f and r[1] == 'CONTROL' for r in rows) and not any(r[0] == f and r[1:3] == ['CONTROL', 'ok'] for r in rows) for f in files)} instruments")
    print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT thread_factor=1.0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
