#!/usr/bin/env python3
"""D3-s1 round 13: whole check scripts against mutants, in forks.

METRIC  killed = mutants for which the script exits red with more failing checks than its unmutated run
        (tests/mutation_table.py's own `failing_count` rule); lives = the script exits otherwise.
RUN     PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1/whole_drive.py INV.json OUT.jsonl \\
            --scripts tests/a.py tests/b.py [--jobs N] [--skip *.jsonl] [--only IDS] [--all-reaching]
BASE    9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux, 4 cores
HOOKS   the package loader: the mutated module is compiled from the mutant's text in place of the file's,
        so module-level constants are in force too, and shim/sitecustomize.py does the same in every
        interpreter the script starts. A check that reads the source as text sees the unmutated file.
PERTURB the mutant. Null control: one child per script runs the original text (RESULT null_<script>).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, contextlib, importlib._bootstrap_external as be, json, runpy, signal, sys, tempfile, time, traceback
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "tests"]
from fork_drive import killed_in, worker_reset, Mutator, PKG, ROOT, FUT
import numpy, scipy.optimize, scipy.linalg, scipy.interpolate, scipy.signal  # noqa: F401  (shared by every fork)
with contextlib.redirect_stdout(sys.stderr):
    import mutation_table as mt
for m in [m for m in sys.modules if m.startswith(("heatpump_optimizer", "homeassistant"))]:
    del sys.modules[m]
OWN = {os.path.basename(f)[:-3] for f in os.listdir("tests") if f.endswith(".py")}
for m in list(sys.modules):
    if m in OWN and m != "mutation_table":
        del sys.modules[m]
P = "custom_components/heatpump_optimizer/"


def child(script, mut, log, reach):
    os.setsid()
    fd = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_TRUNC); os.dup2(fd, 1); os.dup2(fd, 2)
    sys.modules.pop("mutation_table", None)
    worker_reset(mut, reach and reach + ".w")
    if mut:
        full = os.path.join(ROOT, mut["file"]); orig = be.SourceLoader.get_code
        ls = open(full).read().split("\n"); assert ls[mut["line"] - 1] == mut["old"]; ls[mut["line"] - 1] = mut["new"]
        text = "\n".join(ls)
        def get_code(self, name):
            if os.path.realpath(self.get_filename(name)) == os.path.realpath(full):
                return compile(text, full, "exec", dont_inherit=True)
            return orig(self, name)
        be.SourceLoader.get_code = get_code
    hit = set()
    if reach:
        mon = sys.monitoring; mon.use_tool_id(3, "d3s1")
        def on_line(code, line):
            f = os.path.realpath(code.co_filename)
            if f.startswith(PKG): hit.add(f[len(PKG):] + f":{line}")
            return mon.DISABLE
        mon.register_callback(3, mon.events.LINE, on_line); mon.set_events(3, mon.events.LINE)
    sys.argv[:] = [script]; sys.path[0] = os.path.abspath("tests")
    rc = 0
    try:
        runpy.run_path(script, run_name="__main__")
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    except BaseException:
        traceback.print_exc(); rc = 1
    sys.stdout.flush(); sys.stderr.flush()
    if reach and os.path.exists(reach + ".w"): hit |= {l.strip() for l in open(reach + ".w") if l.count(":") == 1}
    if reach: json.dump(sorted(hit), open(reach, "w"))
    os._exit(rc & 255)


def verdict(rc, log):
    t = open(log, errors="replace").read()
    return mt.failing_count(mt.ScriptRun(rc, 0, 0.0, t, t)), t


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("inv"); ap.add_argument("out"); ap.add_argument("--scripts", nargs="+")
    ap.add_argument("--jobs", type=int, default=2); ap.add_argument("--skip", nargs="*"); ap.add_argument("--only"); ap.add_argument("--reach-dir")
    a = ap.parse_args(); inv = json.load(open(a.inv)); mu = Mutator(); dead = set()
    want = None if not a.only else {int(x) for x in open(a.only).read().split()}
    tmp = tempfile.mkdtemp(prefix="d3s1-"); out = open(a.out, "a", buffering=1)
    def start(script, mut, log, reach):
        sys.stdout.flush(); sys.stderr.flush(); pid = os.fork()
        if not pid:
            try: child(script, mut, log, reach)
            finally: os._exit(97)
        return pid
    for script in a.scripts:
        dead |= killed_in(a.skip)
        log, rf = f"{tmp}/null.log", f"{tmp}/reach.json"; t = time.time()
        p = start(script, None, log, rf); _, st = os.waitpid(p, 0); sec = time.time() - t
        rc0 = os.waitstatus_to_exitcode(st); n0, txt = verdict(rc0, log)
        print(f"RESULT null_{os.path.basename(script)[:-3]}={n0} failing (rc {rc0}, {sec:.1f} s)", flush=True)
        if not os.path.exists(rf): print("no reach, skipped", txt[-300:]); continue
        hits = set(json.load(open(rf)))
        if a.reach_dir: json.dump({"script": script, "units": [["<whole>", sec, sorted(hits)]], "failures": n0, "rc": rc0}, open(f"{a.reach_dir}/{os.path.basename(script)[:-3]}.whole.json", "w"))
        os.unlink(rf)
        did = {q["i"] for q in map(json.loads, open(a.out)) if q.get("u") == script and q["v"] != "crash"}
        todo = [i for i, s in enumerate(inv) if i not in dead and i not in did and (want is None or i in want)
                and any(f"{s['file'][len(P):]}:{l}" in hits for l in mu.stmt_lines(s["file"], s["line"]))]
        run = {}
        def reap(block):
            while run:
                done = False
                for pid in list(run):
                    i, lg, dl = run[pid]; q, st = os.waitpid(pid, os.WNOHANG); v = None
                    if q:
                        rc = os.waitstatus_to_exitcode(st); n, t = verdict(rc, lg)
                        v = "killed" if rc != 0 and n > n0 else "lives" if rc >= 0 and rc != 97 else "crash"
                        by = next((x.strip()[:170] for x in t.splitlines() if x.lstrip().startswith("FAIL")), t.strip()[-170:]) if v == "killed" else None
                    elif time.time() > dl:
                        with contextlib.suppress(ProcessLookupError): os.killpg(pid, signal.SIGKILL)
                        os.waitpid(pid, 0); v, rc, n, by = "timeout", None, None, None
                    if v:
                        done = True; del run[pid]
                        if v == "killed": dead.add(i)
                        out.write(json.dumps(dict(i=i, u=script, v=v, rc=rc, n=n, by=by)) + "\n"); os.unlink(lg)
                if done or not block: return
                time.sleep(0.01)
        for i in todo:
            while len(run) >= a.jobs: reap(True)
            lg = f"{tmp}/{i}.log"; run[start(script, inv[i], lg, None)] = (i, lg, time.time() + max(60, 6 * sec))
        while run: reap(True)
        print(f"RESULT driven_{os.path.basename(script)[:-3]}={len(todo)} mutants, killed so far {len(dead)}", flush=True)
    out.write(json.dumps(dict(i=None, v="end", scripts=a.scripts)) + "\n")


main()
