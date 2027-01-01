#!/usr/bin/env python3
"""Metric: per mutation site, whether a suite script's own checks go red with the site mutated.

One script run serves many mutants. `record` notes, for every production line of
the seat, after which of the script's checks the line ran. `fork` replays the
script and, before each such stretch, forks a child for the site; the child swaps
the mutated code objects in and runs WINDOW checks on, exiting at the first
failing check of the script's own `Results` or at an uncaught exception. A site
no window kills is WINDOW-GREEN. `--null` also forks an unmutated child at every
window: a check red there is broken by the fork, is written to null-<script>.jsonl
and merge.py takes no kill from it. The parent stays unmutated: it must end green,
which is the control. WINDOW-GREEN is NOT a survivor (state the mutant would have
carried past a window is unseen): plain.py re-runs it with the mutant on disk.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/forkdrive.py record tests/features_cycle.py OUT
      PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/forkdrive.py fork tests/features_cycle.py OUT [--jobs 3] [--sites recorded|FILE] [--null]
Expected: RESULT parent_failures=0 (exact); killed counts exact, bar timeouts.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.  Machine: 4-core cloud container.
Perturbation: the mutant itself; the null is the unmutated parent.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import ast  # noqa: E402
import collections  # noqa: E402
import gc  # noqa: E402
import json  # noqa: E402
import pathlib  # noqa: E402
import re  # noqa: E402
import runpy  # noqa: E402
import signal  # noqa: E402
import sys  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
import types  # noqa: E402
import importlib.machinery as im  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[6]
HERE = pathlib.Path(__file__).resolve().parent
CHILD_SECONDS = 150
WINDOW = 12
SETTLE = 4.0  # seconds a child goes on past its first completed check


def codes(code, out):
    """(qualname, first line) -> code object, for `code` and all it nests."""
    out[(code.co_qualname, code.co_firstlineno)] = code
    for const in code.co_consts:
        if isinstance(const, types.CodeType):
            codes(const, out)
    return out


CONSTANT = re.compile(r"^([A-Z_][A-Z0-9_]*)\s*(?::[^=]+)?=(?!=)")


def constant(site):
    """The name a module-level CONST site assigns, or None for any other site."""
    got = CONSTANT.match(site["old"]) if site["kind"] == "CONST" else None
    return got and got.group(1)


def patch_constant(site):
    """Give the constant its mutated value in every loaded module that holds it.

    A value computed from it at import, or bound as a default argument, keeps the old one.
    """
    name, done = constant(site), 0
    path = str(ROOT / site["file"])
    owner = next((m for m in list(sys.modules.values())
                  if os.path.realpath(getattr(m, "__file__", None) or "") == path), None)
    if owner is None:
        return 0
    lines = (ROOT / site["file"]).read_text().split("\n")
    lines[site["line"] - 1] = site["new"]
    space = dict(vars(owner))
    node = next(n for n in ast.parse("\n".join(lines)).body if n.lineno == site["line"])
    exec(compile(ast.Module([node], []), site["file"], "exec"), space)
    old = getattr(owner, name)
    for mod in list(sys.modules.values()):
        held = getattr(mod, "__dict__", None)
        if held is not None and name in held and held[name] is old:
            held[name] = space[name]
            done += 1
    return done


def apply_mutant(site):
    """Load `site`'s mutant into this process, for loaded and for later imports."""
    path = str(ROOT / site["file"])
    lines = pathlib.Path(path).read_text().split("\n")
    assert lines[site["line"] - 1] == site["old"], "site text moved"
    lines[site["line"] - 1] = site["new"]
    source = "\n".join(lines)
    real = im.SourceFileLoader.get_code

    def get_code(self, name):
        if os.path.realpath(self.path) == path:
            return compile(source, self.path, "exec", dont_inherit=True)
        return real(self, name)

    im.SourceFileLoader.get_code = get_code
    fresh = codes(compile(source, path, "exec", dont_inherit=True), {})
    swapped = patch_constant(site) if constant(site) else 0
    for obj in gc.get_objects():
        if type(obj) is types.FunctionType and os.path.realpath(obj.__code__.co_filename) == path:
            new = fresh.get((obj.__code__.co_qualname, obj.__code__.co_firstlineno))
            if new is not None:
                obj.__code__ = new
                swapped += 1
    return swapped


class Rig:
    """Holds the script's own `Results` and the hook that runs after each of its checks."""

    def __init__(self, script):
        self.script, self.main, self.after, self.child = script, None, None, None
        self.ignore, self.red = set(), []
        sys.path[0] = str(ROOT / "tests")
        sys.path.insert(0, str(ROOT / "tests"))
        import harness
        init, check = harness.Results.__init__, harness.Results.check

        def new_init(res, *a, **k):
            if self.main is None and sys._getframe(1).f_globals.get("__name__") == "__main__":
                self.main = res
            init(res, *a, **k)

        def new_check(res, name, condition, detail=""):
            got = check(res, name, condition, detail)
            if res is self.main:
                if not condition:
                    self.red.append(name)
                if self.child and not condition and name not in self.ignore:
                    self.child("KILLED", "%s [%s]" % (name, str(detail)[:200]))
                if self.after and threading.current_thread() is threading.main_thread():
                    self.after(res.checks)
            return got

        harness.Results.__init__, harness.Results.check = new_init, new_check

    def done(self):
        return self.main.checks if self.main else 0

    def run(self):
        """Exit status of the script, run as __main__; an exception is returned as text."""
        sys.argv = [self.script]
        try:
            runpy.run_path(str(ROOT / self.script), run_name="__main__")
            return 0
        except SystemExit as exc:
            return exc.code or 0
        except BaseException:
            return traceback.format_exc()[-1500:]


def record(script, out):
    import sites
    want = {str(ROOT / (sites.PRE + s + ".py")) for s in sites.STEMS}
    rig, hits = Rig(script), {}
    mon, tool = sys.monitoring, 3
    mon.use_tool_id(tool, "forkdrive")

    def on_line(code, line):
        name = code.co_filename
        if name in want or os.path.realpath(name) in want:
            runs = hits.setdefault("%s:%d" % (os.path.relpath(os.path.realpath(name), ROOT), line), [])
            k = rig.done()
            if runs and runs[-1][1] >= k - 1:
                runs[-1][1] = max(k, runs[-1][1])
            else:
                runs.append([k, k])
        return mon.DISABLE

    mon.register_callback(tool, mon.events.LINE, on_line)
    mon.set_events(tool, mon.events.LINE)
    rig.after = lambda _k: mon.restart_events()
    start = time.monotonic()
    rc = rig.run()
    mon.set_events(tool, 0)
    doc = dict(script=script, rc=rc, seconds=round(time.monotonic() - start, 1),
               checks=rig.done(), failures=rig.main.failures if rig.main else None, hits=hits, ignore=rig.red)
    (out / ("rec-%s.json" % pathlib.Path(script).stem)).write_text(json.dumps(doc))
    sys.__stdout__.write("RESULT record[%s] rc=%r checks=%s seconds=%s lines=%d\n" % (
        script, rc if isinstance(rc, int) else "EXC", doc["checks"], doc["seconds"], len(hits)))


def fork_all(script, out, jobs, which, null=False):
    import sites
    rec = json.loads((out / ("rec-%s.json" % pathlib.Path(script).stem)).read_text())
    rows = sites.load()
    for i, r in enumerate(rows):
        r["id"] = i
    if which == "recorded":
        rows = [r for r in rows if r["recorded"] == script]
    else:
        ids = set(json.loads(pathlib.Path(which).read_text()))
        rows = [r for r in rows if r["id"] in ids]
    log = out / ("fork-%s.jsonl" % pathlib.Path(script).stem)
    done = set()
    if log.exists():
        done = {json.loads(x)["id"] for x in log.read_text().splitlines()}
    windows = {}

    def say(site, verdict, why, seconds):
        with log.open("a") as fh:
            fh.write(json.dumps(dict(id=site["id"], key=site["key"], line=site["line"], new=site["new"],
                                     script=script, verdict=verdict, why=why, forks=site.get("forks", 0),
                                     seconds=round(seconds, 1))) + "\n")

    due = collections.defaultdict(list)
    for r in rows:
        if r["id"] in done:
            continue
        runs = []
        for n in range(r["line"], r["line"] + 4):
            runs += rec["hits"].get("%s:%d" % (r["file"], n), [])
        if constant(r):  # where a line of the seat that reads the constant runs
            word = re.compile(r"\b%s\b" % constant(r))
            for s in sites.STEMS:
                body = (ROOT / (sites.PRE + s + ".py")).read_text().split("\n")
                for n, text in enumerate(body, 1):
                    if word.search(text):
                        runs += rec["hits"].get("%s:%d" % (sites.PRE + s + ".py", n), [])
        ks = sorted({k for lo, hi in runs for k in range(lo, hi + 1)})
        starts, edge = [], -1
        for k in ks:
            if k > edge:
                starts.append(k)
                edge = k + WINDOW - 1
        if not starts:
            say(r, "UNREACHED", "no line of the site ran in this script", 0)
            continue
        windows[r["id"]], r["spent"], r["notes"] = len(starts), 0.0, []
        r["forks"] = 0
        for k in starts:
            due[k].append(r)
    nulls = out / ("null-%s.jsonl" % pathlib.Path(script).stem)
    if null:
        nulls.write_text("")
        blank = dict(id=-1, key="null", line=0, new="", spent=0.0, notes=[], forks=0)
        blanks = list(range(0, rec["checks"], WINDOW))
        windows[-1] = len(blanks)
        for k in blanks:
            due[k].append(blank)
    rig, live, dead = Rig(script), {}, set()
    # Checks already red on the unmutated tree under this runner decide nothing.
    rig.ignore = set(rec.get("ignore", []))
    notes = out / ("notes-%s" % pathlib.Path(script).stem)
    notes.mkdir(exist_ok=True)

    def settle(pid, status):
        site, began, note = live.pop(pid)
        took = time.monotonic() - began
        site["spent"] += took
        windows[site["id"]] -= 1
        verdict, why = "WINDOW-GREEN", ""
        if os.WIFSIGNALED(status):
            verdict = "TIMEOUT" if os.WTERMSIG(status) == signal.SIGALRM else "SIGNAL%d" % os.WTERMSIG(status)
            site["notes"].append(verdict)
        elif note.exists():
            verdict, why = json.loads(note.read_text())
            note.unlink()
        if site["id"] in dead:
            return
        if verdict == "NOTAPPLIED":
            site["notes"].append("NOTAPPLIED " + why[:80])
        if verdict.startswith("KILLED"):
            dead.add(site["id"])
            say(site, verdict, why, site["spent"])
        elif not windows[site["id"]]:
            say(site, "WINDOW-GREEN", ",".join(site["notes"]), site["spent"])

    def reap(block):
        while live:
            for p in list(live):
                got, status = os.waitpid(p, os.WNOHANG)
                if got:
                    settle(got, status)
                    block = False
            if not block:
                return
            time.sleep(0.02)

    def spawn(k):
        for site in due.pop(k, []):
            while len(live) >= jobs:
                reap(True)
            if site["id"] in dead:
                continue
            sys.stdout.flush()
            sys.stderr.flush()
            site["forks"] += 1
            note = notes / ("%d-%d" % (site["id"], k))
            pid = os.fork()
            if pid:
                live[pid] = (site, time.monotonic(), note)
                continue
            live.clear()

            def end(verdict, why):
                if site["id"] < 0:
                    with nulls.open("a") as fh:
                        fh.write(json.dumps([k, verdict, why]) + "\n")
                    if verdict == "KILLED":
                        return
                    os._exit(0)
                note.write_text(json.dumps([verdict, why]))
                os._exit(0)

            first = []

            def window(n):
                first.append(time.monotonic())
                if n >= k + WINDOW or first[-1] - first[0] > SETTLE:
                    os._exit(0)

            rig.child, rig.after = end, window
            signal.signal(signal.SIGALRM, signal.SIG_DFL)
            signal.setitimer(signal.ITIMER_REAL, CHILD_SECONDS)
            try:
                if site["id"] >= 0:
                    apply_mutant(site)
            except BaseException as exc:
                end("NOTAPPLIED", repr(exc)[:300])
            return
        reap(False)

    rig.after = spawn
    start = time.monotonic()
    spawn(0)
    rc = rig.run()
    if rig.child:
        if isinstance(rc, str):
            rig.child("KILLED-EXC", rc[-500:])
        only_known = rig.main and rig.main.failures and set(rig.red) <= rig.ignore
        if rc and not only_known:
            rig.child("KILLED-RC", str(rc))
        os._exit(0)
    while live:
        reap(True)
    left = sum(len(v) for v in due.values())
    sys.__stdout__.write("RESULT parent_failures=%s count (rc=%r, unforked=%d, %.0f s, %s) new_red=%s\n" % (
        rig.main.failures if rig.main else None, rc, left, time.monotonic() - start, script,
        sorted(set(rig.red) - rig.ignore)))


if __name__ == "__main__":
    os.chdir(ROOT)
    sys.path.insert(0, str(HERE))
    mode, script, out = sys.argv[1:4]
    opts = sys.argv[4:]
    out = pathlib.Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if mode == "record":
        record(script, out)
    else:
        fork_all(script, out,
                 int(opts[opts.index("--jobs") + 1]) if "--jobs" in opts else 3,
                 opts[opts.index("--sites") + 1] if "--sites" in opts else "recorded", "--null" in opts)
    sys.stdout.flush()
    os._exit(0)
