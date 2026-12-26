#!/usr/bin/env python3
"""pinfast.py: measure mutation pins with another schedule than tests/mutation_table.py --pin-killed, and the same proof.

    python3 pinfast.py run --ref ciproxy/<name> --head <sha40> --from <branch> --shard K/N [--minus <sha>]... [--only FILE] [--topic <seat topic>] [--minutes M]
    python3 pinfast.py plan --head <sha40> --shard K/N [--minus <sha>]...     the sites of a shard; drives nothing

Run it from the repository. The tested tree's own mutation_table.py gives the sites, the edit, the drivers, the kill rule (`killed`), the
harmless comment every driver must let live, and the record (`pin_results`, `row_text`). What differs is the order and what is waited for:
  * the cheap drivers' unchanged runs come first and are line-traced; a site starts with the drivers that execute its line. Tracing decides
    the ORDER only: a site is called a survivor only after every driver the table would use has passed on it.
  * the first kill ends a site. The table waits for every driver that comes earlier in its order.
  * env_drift, entities, stress and doc_claims run last, and after them the scripts that only read the source (READS), only for sites nothing else killed, and only while --minutes last.
  * a dear driver's mutated run is ended at its first failed check, when that same check passes in the unchanged run.
A kill needs: the driver's unchanged run green on this tree on this box, its harmless-comment run not killed, the mutated run red under
the table's rule, and at least one failed check BY NAME, or a ZeroDivisionError whose trace ends at the mutated line itself where a
divisor's bound was removed (pinfast/at-the-line.txt lists those pins). Any other run that only crashes is listed as "crash only" and the next driver is tried. A run that hits its time limit is never a kill. Results are published after every site; a second start on the same ref goes on where the first ended.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

NAME, MAIL = "hpo-fixer", "70032254+tvofi@users.noreply.github.com"
TRACED_UP_TO = 150.0   # recorded seconds: these drivers' unchanged runs are traced before the first site
STOP_OVER = 100.0      # recorded seconds: a mutated run of these is ended at its first failed check
DEAR = "tests/features.py"
LAST = {f"tests/{n}.py" for n in ("env_drift", "entities", "stress", "harness_headers", "arch_score", "arch_score_head",
                                  "class_ratchet", "doc_claims", "cycle_lane", "structure", "layout")}
# These read the source and never run it, so a kill by one shows nothing about behaviour: they start on a site only after every script
# that runs the code has passed on it. The one exception is a removed return, where typing_ruler.py stays first.
RULER, HEADERS = "tests/typing_ruler.py", "tests/harness_headers.py"
READS = {RULER, *(f"tests/{n}.py" for n in ("structure", "class_ratchet", "arch_score", "arch_score_head", "deployment_shape", "layout"))}
FAIL_LINE = re.compile(r"^\s*FAIL\s+(.+?)\s*$")
OK_LINE = re.compile(r"^\s*ok\s+(.+?)\s*$", re.M)
mt = None  # the tested tree's mutation_table
LOG: list[str] = []


def log(s: str) -> None:
    line = time.strftime("%H:%M:%S ", time.gmtime()) + s
    LOG.append(line)
    print(line, flush=True)


def clean(s: str) -> str:
    s = s.replace(str(Path.cwd()), ".").replace(tempfile.gettempdir(), "$TMP").replace(str(Path.home()), "~")
    s = re.sub(r"(\b[a-z][a-z0-9+.-]*://)[^/\s@]+@", r"\1", s)
    s = re.sub(r"\b(?:gh[a-z]_[A-Za-z0-9]{8,}|github_pat_\w{8,}|sk-[A-Za-z0-9_-]{16,})", "<secret>", s)
    s = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}", "<mail>", s)
    return re.sub(r"/(?:home|Users)/[A-Za-z0-9._-]+|/root(?=/)", "~", s)


def git(*a, env=None, stdin=None, limit=600) -> str:
    r = subprocess.run(["git", *a], capture_output=True, text=True, input=stdin, timeout=limit,
                       env={**os.environ, "GIT_TERMINAL_PROMPT": "0", **(env or {})})
    if r.returncode:
        raise RuntimeError(f"git {a[0]}: {r.stderr.strip()[-300:]}")
    return r.stdout.strip()


def bare(name: str) -> str:
    """A check's name without the `  [detail]` a failed check adds."""
    return name.split("  [", 1)[0].strip()


class Run:
    """One driver process: its table-shaped result, and whether we ended it."""

    def __init__(self) -> None:
        self.proc, self.cancelled, self.stopped, self.res = None, False, "", None
        self.error = ""   # the uncaught error at the mutated line that ended the run

    def end(self) -> None:
        if self.proc and self.proc.poll() is None:
            try:
                os.killpg(self.proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

    def go(self, script: str, tree: Path, limit: float, extra: list, env: dict, stop_early: bool) -> "Run":
        t, late, out = time.monotonic(), [], []
        full = {**os.environ, "PYTHONPATH": "tests/hastub", "PYTHONUNBUFFERED": "1", **env}
        with tempfile.TemporaryFile("w+", errors="replace") as err:
            self.proc = subprocess.Popen([sys.executable, script, *extra], cwd=tree, env=full, stdout=subprocess.PIPE, stderr=err,
                                         stdin=subprocess.DEVNULL, text=True, errors="replace", start_new_session=True)
            if self.cancelled:
                self.end()
            timer = threading.Timer(limit, lambda: (late.append(1), self.end()))
            timer.start()
            for line in self.proc.stdout:
                out.append(line)
                m = FAIL_LINE.match(line) if stop_early else None
                if m:
                    self.stopped = bare(m[1])
                    self.end()
                    break
            self.proc.wait()
            timer.cancel()
            err.seek(0)
            errs = err.read()
        s = time.monotonic() - t
        if self.stopped:
            self.res = mt.ScriptRun(1, 1, s, "".join(out), errs)
        elif late:
            self.res = mt.ScriptRun(mt.TIMEOUT_RC, 0, s, "", f"{script}: timed out after {limit:.0f}s", True)
        else:
            r = mt.ScriptRun(self.proc.returncode, 0, s, "".join(out), errs)
            self.res = r._replace(failed=mt.failing_count(r))
        return self


def at_the_line(run: Run, mut: dict) -> str:
    """The error's name when an uncaught error ended the run and the LAST line of its trace is the mutated line itself; else ''."""
    head, _, tail = run.res.stderr.rpartition("Traceback (most recent call last):")
    frames = re.findall(r'(?m)^  File "([^"]+)", line (\d+), in ', tail)
    m = re.search(r"(?m)^([A-Za-z_][\w.]*)(?::|$)", tail)
    if not frames or not m or not frames[-1][0].endswith("/" + mut["file"]) or int(frames[-1][1]) != mut["line"]:
        return ""
    return m[1]


def judge(script: str, run: Run, base, mut: dict | None = None) -> tuple[str, str]:
    """(verdict, detail) of one mutated run against the driver's green unchanged run: pass, killed, crash, timeout or again."""
    r = run.res
    if r.timed_out:
        return "timeout", r.stderr
    if r.rc == 0:
        return "pass", ""
    if run.stopped:
        # The same check passed in the unchanged run, so its failure is the mutation's. Otherwise the run is repeated to its end.
        ok = run.stopped in {bare(n) for n in OK_LINE.findall(base.stdout)}
        return ("killed", run.stopped) if ok else ("again", run.stopped)
    if not mt.killed(script, r, base):
        return "pass", f"red (rc={r.rc}) without a new failed check"
    if mt.failing_count(r._replace(stderr="")) > mt.failing_count(base._replace(stderr="")):
        planted = [bare(n) for n in mt.failed_checks(base._replace(rc=1))]   # a green run prints the failures it plants
        return "killed", "; ".join([n for n in (bare(x) for x in mt.failed_checks(r)) if n not in planted][:3] or ["see the driver's own summary"])
    tail = [x.strip() for x in r.stderr.splitlines() if x.strip()]
    error = at_the_line(run, mut) if mut else ""
    if (mut or {}).get("kind") == "CLAMP_DROP" and error == "ZeroDivisionError":   # a removed bound of a divisor: the error follows from the change
        run.error = error
        return "killed", f"ended in {error} at the mutated line"
    if error:
        return "crash", f"{error} AT THE MUTATED LINE, to be read: {(tail or [''])[-1][:160]}"
    return "crash", (tail or ["no output"])[-1][:200]


class Site:
    def __init__(self, mut: dict) -> None:
        self.mut, self.key = mut, mt.triage_key(mut)
        self.text = self.hidden = None
        self.ordered = False
        self.todo: list[str] = []
        self.rest: list[str] = []
        self.readers: list[str] = []        # only read the source: after everything that runs the code
        self.runs: dict[str, Run] = {}      # in flight
        self.wait: dict[str, Run] = {}      # red, its driver's unchanged runs not in yet
        self.passed: list[str] = []
        self.crash: dict[str, str] = {}
        self.timeout: list[str] = []
        self.unread: list[str] = []         # drivers this box cannot judge (their unchanged run is red)
        self.kill: tuple | None = None      # (script, Run, detail)
        self.skip = ""
        self.full: set[str] = set()         # run to the end, do not stop early

    @property
    def done(self) -> bool:
        return bool(self.kill or self.skip)

    def prepare(self, budgets: dict) -> None:
        src = (mt.ROOT / self.mut["file"]).read_text()
        lines = src.splitlines(True)
        i = self.mut["line"] - 1
        if i >= len(lines) or lines[i].rstrip("\n") != self.mut["old"]:
            self.skip = "SKIP-MOVED"
            return
        lines[i] = self.mut["new"] + "\n"
        text = "".join(lines)
        try:
            ast.parse(text)
        except SyntaxError:
            self.skip = "SKIP-UNPARSEABLE"
            return
        self.hidden = [] if self.mut["kind"] == "NULL_COMMENT" else mt.invalidated_rows(budgets, self.mut["file"], src, text)
        self.text = text


class Box:
    def __init__(self, a, sites: list[dict], every: list[dict], inventory: list[dict], ref: str | None, budgets: dict) -> None:
        self.a, self.ref, self.budgets, self.inventory = a, ref, budgets, inventory
        self.t0, self.lock = time.time(), threading.Condition(threading.RLock())
        self.sites = [Site(m) for m in sites]
        self.null = mt.null_for(every)
        self.rec = mt.recorded_seconds()
        self.cost = {**self.rec, "tests/env_drift.py": 480.0}   # its recording times a stub
        # A record of a site under test must not steer the order: the run finds the killer afresh.
        mine = {m["anchor"] for m in every}
        self.steer = {k: v for k, v in budgets.get("killed_by", {}).items() if k not in mine}
        self.base: dict[str, object] = {}
        self.nulls: dict[str, str] = {}     # driver -> LIVES or why not
        self.reach: dict[str, dict | None] = {}
        self.borrowed: set[str] = set()     # drivers whose unchanged run is another box's, on this very tree
        self.seen: dict[str, dict[str, set]] = {}   # borrowed driver -> check -> the sites under which it passed on this box
        self.first: list[tuple[str, str]] = []  # ("base"|"null", driver) tasks, taken before any site
        self.asked: set[tuple[str, str]] = set()
        self.hoped: list[str] = []          # dear drivers whose harmless run another box of this tree may bring
        self.pre: list[str] = []
        self.now: dict[int, tuple] = {}
        self.running = 0
        self.alone = self.tail = self.over = self.ended = False
        self.stop = self.cut = ""
        self.entries: dict[str, dict] = {}
        self.runlog: list[dict] = []
        self.dirty = threading.Event()
        self.known = json.loads(Path(a.first).read_text()) if a.first else {}   # anchor -> the script that killed it on an earlier head
        self.own: list[Run] = []            # unchanged and harmless runs, ended when no site needs them any more
        self.trees: list[Path] = []
        self.pushed_tip = ""
        self.publock = threading.Lock()

    # ---- one run ------------------------------------------------------------------------------------
    def limit(self, s: str) -> float:
        if s in self.base:
            return max(300.0, 4 * self.base[s].seconds)
        return max(1200.0, 3 * self.rec.get(s, 0.0))

    def traceable(self) -> set:
        return {s for x in self.sites for s in x.mut["drivers"] if self.rec.get(s, 1e9) <= TRACED_UP_TO and s not in LAST}

    def do_base(self, w: int, s: str) -> None:
        extra, env = mt.drive_spec(s, self.ref)
        reach = r = None
        run = Run()
        self.own.append(run)
        if s in self.pre and s not in self.reach:
            with tempfile.TemporaryDirectory(prefix="reach-") as d:
                h = mt.hook_env(Path(d))
                r = Run().go(s, self.trees[w], self.limit(s), extra, {**env, **h, "PYTHONPATH": mt.traced_pythonpath(h, "tests/hastub")}, False).res
                reach = mt.collect(Path(d)) if r.rc == 0 else None
        if reach is None:   # the tracer is never what turns an unchanged run red
            r = run.go(s, self.trees[w], self.limit(s), extra, env, False).res
        if run.cancelled:
            return
        why = "" if r.rc == 0 else " -- " + "; ".join(mt.failed_checks(r)[:3])[:300]
        log(f"unchanged {s}: rc={r.rc} failed={r.failed} {r.seconds:.0f}s{' traced' if reach else ''}{clean(why)}")
        with self.lock:
            self.reach[s] = reach or self.reach.get(s)
            if not r.timed_out:
                self.cost[s] = max(r.seconds, 0.1)
            self.base[s] = r
            self.borrowed.discard(s)

    def do_null(self, w: int, s: str) -> None:
        extra, env = mt.drive_spec(s, self.ref)
        with mt.null_edit(self.trees[w], self.null):
            run = Run()
            self.own.append(run)
            r = run.go(s, self.trees[w], self.limit(s), extra, env, False).res
        with self.lock:
            while s not in self.base and not (self.stop or self.over):   # the unchanged run is another worker's task
                self.lock.wait(5)
            if run.cancelled or self.over:
                return
            base = self.base.get(s)
            v = "timed out" if r.timed_out else "not judged" if base is None else "killed" if mt.killed(s, r, base) else "LIVES"
            self.nulls[s] = v
        log(f"harmless comment under {s}: {v} {r.seconds:.0f}s")

    def do_site(self, w: int, x: Site, s: str, run: Run) -> None:
        tree, (extra, env) = self.trees[w], mt.drive_spec(s, self.ref)
        rows = {p: p.read_text() for p in (tree / mt.ledger_dir().relative_to(mt.ROOT) / r for r in x.hidden) if p.is_file()}
        with mt.source_swapped(tree / x.mut["file"], x.text):
            for p in rows:
                p.unlink()
            try:
                run.go(s, tree, self.limit(s), extra, env, self.rec.get(s, 0.0) > STOP_OVER and s not in LAST and s not in x.full)
            finally:
                for p, t in rows.items():
                    p.write_text(t)

    # ---- order --------------------------------------------------------------------------------------
    def order(self, x: Site) -> None:
        """Cheap drivers that execute the line, then the dear ones, then (last) all the rest of the table's drivers."""
        x.ordered = True
        ran = {*x.passed, *x.crash, *x.timeout}   # by an earlier start of this shard
        smith = mt.driver_order(x.mut["file"], [s for s in x.mut["drivers"] if s not in ran], self.cost, self.steer)
        one = [s for s in smith if s not in READS and self.reach.get(s) and x.mut["line"] in self.reach[s]["hits"].get(x.mut["file"], ())]
        two = [s for s in smith if s not in one and s not in LAST and s not in READS and s not in self.pre]
        first = [RULER] if RULER in smith and x.mut["kind"] == "RETURN_DEL" else []
        x.todo = first + one + two
        left = sorted((s for s in smith if s not in x.todo), key=lambda s: (s in mt.EXCLUSIVE, self.cost.get(s, 0.0)))
        x.readers = [s for s in left if s in READS] + [s for s in left if s == HEADERS]   # HEADERS measures time: no pin rests on it alone
        x.rest = [s for s in left if s not in x.readers]
        for s in self.a.without:   # known to be red on this tree without any change: it can judge nothing, so the site stays open, never a survivor
            if s in smith:
                x.unread.append(s)
                x.todo, x.rest, x.readers = ([d for d in v if d != s] for v in (x.todo, x.rest, x.readers))
        if self.a.fast:   # the first of two stages: a site these do not kill stays open for the second, which starts with --after
            x.todo, x.rest, x.readers = [s for s in x.todo if s in self.pre or s == RULER], [], []
        if (was := self.known.get(x.mut["anchor"])) in smith and was not in x.unread and (not self.a.fast or was in self.pre):   # only the order: it must kill here again, else the site goes on as any other
            x.todo, x.rest, x.readers = [was] + [s for s in x.todo if s != was], [s for s in x.rest if s != was], [s for s in x.readers if s != was]

    def ask(self, *drivers: str) -> None:
        for s in drivers:
            for kind in ("base", "null"):
                if (kind, s) not in self.asked:
                    self.asked.add((kind, s))
                    if kind == "null" and self.a.warm and s not in self.pre and s not in LAST:
                        self.hoped.append(s)
                    else:
                        self.first.append((kind, s))

    def hope(self) -> None:
        """Take the harmless runs awaited from the --warm refs; after --patience minutes this box makes them itself."""
        found = {}
        for ref in self.a.warm if self.hoped else []:
            try:
                tip = git("ls-remote", self.a.remote, f"refs/heads/{ref}", limit=60).split("\t")[0]
                if not tip:
                    continue
                git("fetch", "-q", "--no-write-fetch-head", self.a.remote, tip, limit=120)
                if not same_tree(tip, self.a.head):
                    continue
                for s in list(self.hoped):
                    try:
                        if json.loads(git("show", f"{tip}:pinfast/unchanged/{Path(s).name}.json"))["harmless"] == "LIVES":
                            found[s] = ref
                    except RuntimeError:
                        pass
            except Exception as e:  # noqa: BLE001
                log(f"{ref} not read: {clean(str(e))[:120]}")
        with self.lock:
            for s, ref in found.items():
                if s in self.hoped:
                    self.hoped.remove(s)
                    self.nulls[s] = "LIVES"
                    log(f"harmless comment under {s}: LIVES, from {ref}")
                    self.reread(s)
            if self.hoped and time.time() - self.t0 > 60 * self.a.patience:
                self.first += [("null", s) for s in self.hoped]
                self.hoped = []
            self.lock.notify_all()

    def unusable(self, s: str) -> bool:
        return s in self.base and self.base[s].rc != 0 or self.nulls.get(s, "LIVES") != "LIVES"

    def settle(self, x: Site, s: str, run: Run) -> None:
        """Under the lock: judge one finished run, or keep it until its driver's own runs are in."""
        if run.cancelled or x.done or run.res is None:
            return
        if run.res.rc and not run.res.timed_out:
            self.ask(s)
            if s not in self.base or s not in self.nulls:
                x.wait[s] = run
                return
        if self.unusable(s):
            x.unread.append(s)
            self.dirty.set()
            return
        v, why = judge(s, run, self.base.get(s), x.mut)
        if s in self.borrowed:
            # Another box's green run does not show that THIS box can pass the check that failed. A second site's run here in which it passes
            # does, and so does an unchanged run of this box's own.
            seen = self.seen.setdefault(s, {})
            for n in {bare(o) for o in OK_LINE.findall(run.res.stdout)}:
                seen.setdefault(n, set()).add(x.key)
            fails = {run.stopped} if run.stopped else {bare(n) for n in mt.failed_checks(run.res)}
            if v == "killed" and not any(seen.get(n, set()) - {x.key} for n in fails):
                if ("own", s) not in self.asked:
                    self.asked.add(("own", s))
                    self.first.append(("base", s))
                    log(f"{s}: this box's own unchanged run is needed for {x.key}")
                x.wait[s] = run
                return
        self.runlog.append(dict(site=x.key, driver=s, seconds=round(run.res.seconds, 1), verdict=v, detail=clean(why)[:300],
                                rc=run.res.rc, failed=run.res.failed, ended_early=bool(run.stopped)))
        if v == "again":
            x.full.add(s)
            x.todo.insert(0, s)
        elif v == "killed":
            x.kill = (s, run, why)
            for o in x.runs.values():
                o.cancelled = True
                o.end()
            log(f"KILLED {x.key} by {s} ({run.res.seconds:.0f}s): {clean(why)[:160]}")
            self.pin(x)
        elif v == "crash":
            x.crash[s] = why
            log(f"crash only {x.key} under {s}: {clean(why)}")
        elif v == "timeout":
            x.timeout.append(s)
            log(f"time limit {x.key} under {s}")
        else:
            x.passed.append(s)
        if v != "pass":
            self.dirty.set()

    def pin(self, x: Site) -> None:
        """An anchor's record once every one of its sites is killed, made by the table's own pin_results."""
        twins = [y for y in self.sites if y.mut["anchor"] == x.mut["anchor"]]
        if not all(y.kill for y in twins) or x.mut["kind"] == "NULL_COMMENT":
            return
        entries, _, rc = mt.pin_results([(y.mut, f"killed by {y.kill[0]}") for y in twins],
                                        {(id(y.mut), y.kill[0]): y.kill[1].res for y in twins}, self.base, self.inventory)
        for k, e in entries.items():
            if twins[0].kill[1].stopped:   # the run did not reach its own summary, so its count is not claimed
                e["reason"] = e["reason"].replace("to rc=1 failed=1.", "to a failed check, at which the run was ended.", 1)
            if twins[0].kill[1].error:
                e["reason"] += f" No check failed by name: the run ended in {twins[0].kill[1].error} at the mutated line."
            self.entries[k] = e
        if rc:
            log(f"not pinned: {x.key}: the record rule refused its anchor")

    # ---- the workers --------------------------------------------------------------------------------
    def take(self):
        """Under the lock: the next task; None when a worker should wait; "again" when the plan changed."""
        if self.sites and not self.a.supply and all(x.done for x in self.sites):   # an unchanged run no site needs any more
            self.over = True
            for r in self.own:
                r.cancelled = True
                r.end()
            return None
        if self.alone:
            return None
        i = next((i for i, (_, s) in enumerate(self.first) if s not in mt.EXCLUSIVE), None)
        if i is not None:
            return self.first.pop(i)
        if self.first:
            if self.running:
                return None
            self.alone = True
            return self.first.pop(0)
        if any(s not in self.reach for s in self.pre):
            return None    # the order needs every traced run
        live = [x for x in self.sites if not x.done]
        for x in live:
            if not x.ordered:
                self.order(x)
            if self.tail and x.readers and not (x.todo or x.rest or x.runs or x.wait):
                x.todo, x.readers = x.readers, []
            while x.todo and self.unusable(x.todo[0]):
                x.unread.append(x.todo.pop(0))
        # a site with nothing in flight first, cheapest driver first; then a second driver of a site that already runs one
        free = [(len(x.runs) + len(x.wait), self.cost.get(x.todo[0], 0.0), n) for n, x in enumerate(live) if x.todo and x.todo[0] not in mt.EXCLUSIVE]
        if free:
            x = live[min(free)[2]]
            s = x.todo.pop(0)
            if s not in LAST and s not in self.pre:   # dear: its own runs are the critical path, so they start beside the first mutant
                self.ask(s)
            return x, s
        if self.running:
            return None
        if self.hoped:   # nothing else to do: make it here
            self.first += [("null", s) for s in self.hoped]
            self.hoped = []
            return "again"
        if not self.tail and live:
            self.tail = True
            log(f"{len(live)} site(s) not killed by the first drivers; the rest of the table's drivers follow")
            for x in live:
                x.todo, x.rest = x.rest, []
            return "again"
        for x in live:
            if x.todo:
                self.alone = True
                return x, x.todo.pop(0)
        self.over = True
        return None

    def work(self, w: int) -> None:
        while True:
            with self.lock:
                task = "again"
                while not (self.stop or self.over):
                    if self.a.minutes and self.tail and not self.cut and time.time() - self.t0 > 60 * self.a.minutes:
                        self.cut = f"--minutes {self.a.minutes:g} are over; each open site lists the drivers not run"
                        for x in self.sites:
                            x.todo, x.rest, x.readers = [], [], []
                    task = self.take()
                    if task and task != "again":
                        break
                    if task is None:
                        self.lock.wait(5)
                if self.stop or self.over:
                    self.lock.notify_all()
                    return
                what, s = task
                site = isinstance(what, Site)
                self.running += 1
                run = Run()
                if site:
                    what.runs[s] = run
                self.now[w] = (time.time(), f"{what.key if site else what} {s}")
            try:
                if site:
                    self.do_site(w, what, s, run)
                elif what == "base":
                    self.do_base(w, s)
                else:
                    self.do_null(w, s)
            except Exception as e:  # noqa: BLE001
                with self.lock:
                    self.stop = self.stop or f"SCRIPT: {type(e).__name__}: {str(e)[:300]}"
            with self.lock:
                self.running -= 1
                self.alone = False
                self.now.pop(w, None)
                if site:
                    what.runs.pop(s, None)
                    if not self.stop:
                        self.settle(what, s, run)
                        if s in self.borrowed:
                            self.reread(s)
                elif not self.stop and s in self.base and s in self.nulls:
                    self.reread(s)
                self.lock.notify_all()

    def reread(self, s: str) -> None:
        for y in self.sites:
            if s in y.wait:
                self.settle(y, s, y.wait.pop(s))

    # ---- the record ---------------------------------------------------------------------------------
    def all_ran(self, x: Site) -> bool:
        return not x.done and not x.unread and not x.wait and set(x.passed) | set(x.crash) | set(x.timeout) >= set(x.mut["drivers"])

    def table_says(self, x: Site) -> str:
        """What tests/mutation_table.py itself would call a site this script leaves open."""
        return ("killed by " + next(iter(x.crash)) if x.crash else "SKIP-TIMED-OUT" if x.timeout else "LIVES" if self.all_ran(x) else "undecided")

    def state(self) -> dict:
        out: dict = dict(open=[], survivors=[], crash_only=[], timed_out=[], skipped=[])
        for x in self.sites:
            if x.kill:
                continue
            k = "skipped" if x.skip else "open" if not self.all_ran(x) else "crash_only" if x.crash else "timed_out" if x.timeout else "survivors"
            out[k].append(dict(site=x.key, anchor=x.mut["anchor"], new=x.mut["new"].strip(), passed=sorted(x.passed), crash=x.crash, timed_out=x.timeout,
                               cannot_judge=x.unread, why=x.skip, table_says=self.table_says(x),
                               not_run=sorted(set(x.mut["drivers"]) - set(x.passed) - set(x.crash) - set(x.timeout) - set(x.unread))))
        return out

    def verdict(self) -> str:
        if not self.ended or self.stop or self.cut:
            return "INCOMPLETE"
        if self.a.bases:
            return "PASS" if self.base and not any(self.unusable(s) for s in self.base) else "FAIL"
        if all(x.kill for x in self.sites):
            return "PASS" if self.sites or self.entries else "INCOMPLETE"
        return "FAIL" if self.state()["survivors"] else "INCOMPLETE"

    def record(self) -> str:
        st, killed = self.state(), [x for x in self.sites if x.kill]
        L = [f"# RESULT: {self.a.ref.split('/', 1)[-1]}", "", f"head={self.a.head}", f"main={self.ref}", f"shard={self.a.shard or '1/1'}",
             f"state={'complete' if self.ended and not (self.stop or self.cut) else 'partial'}", f"written={len(self.entries)}", f"survivors={len(st['survivors'])}", "",
             f"{len(self.sites)} site(s): {len(killed)} killed, {len(st['open'])} open, {len(st['crash_only'])} crash only, {len(st['timed_out'])} timed out, "
             f"{len(st['skipped'])} skipped, {len(st['survivors'])} survived every driver. {(time.time() - self.t0) / 60:.0f} min on {len(self.trees)} workers.", ""]
        L += [f"pinned   {x.key} -- killed by {x.kill[0]}: {x.kill[2][:140]}" for x in killed]
        for k, rows in st.items():
            L += [f"{k.upper().replace('_', ' ')} {r['site']} -- table's own verdict: {r['table_says']}; crash: {r['crash'] or 'none'}; time limit: "
                  f"{r['timed_out'] or 'none'}; cannot judge: {r['cannot_judge'] or 'none'}; not run: {len(r['not_run'])} {r['why']}" for r in rows]
        L += [f"UNCHANGED RUN RED {s}: {'; '.join(mt.failed_checks(b)[:3])[:200]}" for s, b in sorted(self.base.items()) if b.rc]
        L += [f"HARMLESS COMMENT NOT LET THROUGH {s}: {n}" for s, n in sorted(self.nulls.items()) if n != "LIVES"]
        if not self.ended:
            L += ["", "still running: " + "; ".join(f"{n} for {(time.time() - t) / 60:.0f} min" for t, n in list(self.now.values()))]
        if self.stop or self.cut:
            L += ["", f"ENDED: {self.stop or self.cut}"]
        return clean("\n".join(L)) + f"\nVERDICT: {self.verdict()}\n"

    def files(self) -> dict[str, str]:
        with self.lock:
            st = self.state()
            f = {"RESULT.md": self.record(), "pinfast/run.log": clean("\n".join(LOG)) + "\n",
                 "pinfast/pins.json": json.dumps(self.entries, indent=2, sort_keys=True), "pinfast/head": self.a.head + "\n",
                 "pinfast/status": ("measured" if self.entries else "skip-nothing-killed") + "\n",
                 "pinfast/survivors.txt": "".join(f"{r['site']}\n" for r in st["survivors"]),
                 "pinfast/at-the-line.txt": "".join(f"{k}\n" for k, e in sorted(self.entries.items()) if "at the mutated line." in e["reason"]),
                 "pinfast/open.json": clean(json.dumps(st, indent=1)), "pinfast/runs.jsonl": "".join(json.dumps(r) + "\n" for r in self.runlog),
                 "pinfast/unchanged.json": json.dumps({s: dict(rc=b.rc, failed=b.failed, seconds=round(b.seconds, 1), harmless=self.nulls.get(s, "not needed"))
                                                       for s, b in sorted(self.base.items())}, indent=1)}
            for s, b in self.base.items():   # what a second start on this ref takes over: verdicts on this very tree
                if not b.timed_out:
                    names = [x for x in b.stdout.splitlines(True) if OK_LINE.match(x) or FAIL_LINE.match(x)]
                    f[f"pinfast/unchanged/{Path(s).name}.json"] = clean(json.dumps(dict(script=s, rc=b.rc, failed=b.failed, seconds=b.seconds, stdout="".join(names),
                                                                                       harmless=self.nulls.get(s), reach=self.reach.get(s))))
            for k, e in self.entries.items():
                f[f"tests/{mt.LEDGER_DIRNAME}/{mt.ledger_relpath('killed_by', k)}"] = mt.row_text(k, e)
        return f

    def push(self) -> None:
        """One commit on the tested head (then on the ref's own tip): the record files, this folder's data and the new ledger rows."""
        files = self.files()
        with tempfile.TemporaryDirectory() as d:
            env = {"GIT_INDEX_FILE": f"{d}/idx", **{f"GIT_{w}_{k}": v for w in ("AUTHOR", "COMMITTER") for k, v in (("NAME", NAME), ("EMAIL", MAIL))}}
            git("read-tree", self.a.head, env=env)
            git("update-index", "--add", "--index-info", env=env, stdin="".join(
                f"100644 {git('hash-object', '-w', '--stdin', stdin=t)}\t{p}\n" for p, t in files.items()))
            c = git("commit-tree", git("write-tree", env=env), "-p", self.pushed_tip or self.a.head, env=env, stdin=(
                f"pins {self.a.shard or '1/1'} head={self.a.head} main={self.ref} state={re.search(r'state=(.*)', files['RESULT.md'])[1]} "
                f"written={len(self.entries)} survivors={files['pinfast/survivors.txt'].count(chr(10))}\n"))
            git("push", "-q", self.a.remote, f"{c}:refs/heads/{self.a.ref}", limit=300)
            self.pushed_tip = c

    def publish(self, tries: int = 1) -> bool:
        with self.publock:
            for n in range(tries):
                try:
                    self.push()
                    return True
                except Exception as e:  # noqa: BLE001
                    log(f"publication failed ({n + 1} of {tries}): {clean(str(e))[:200]}")
                    try:   # the last push may have arrived without its answer
                        tip = git("ls-remote", self.a.remote, f"refs/heads/{self.a.ref}", limit=60).split("\t")[0]
                        if tip:
                            git("fetch", "-q", "--no-write-fetch-head", self.a.remote, tip, limit=120)
                            self.pushed_tip = tip
                    except Exception:  # noqa: BLE001
                        pass
                    time.sleep(min(60, 4 * 2 ** n) if n + 1 < tries else 0)
        return False

    def told_to_stop(self) -> bool:
        if not self.a.topic:
            return False
        try:
            tip = git("ls-remote", self.a.remote, f"refs/heads/inbox/{self.a.topic}", limit=60).split("\t")[0]
            if tip:
                git("fetch", "-q", "--no-write-fetch-head", self.a.remote, tip, limit=120)
                for x in git("show", f"{tip}:INBOX").splitlines():
                    p = x.split(None, 2)
                    if len(p) == 3 and p[1].isdigit() and int(p[1]) >= self.t0 and p[2].startswith("STOP"):
                        return True
        except Exception as e:  # noqa: BLE001
            log(f"inbox not read: {clean(str(e))[:120]}")
        return False

    def keeper(self, quit_: threading.Event) -> None:
        """Publishes within half a minute of a new verdict and at least every four minutes; reads the inbox every three."""
        last = read = time.time()
        while not quit_.wait(self.a.tick):
            if time.time() - read > 180:
                read = time.time()
                self.hope()
                if self.told_to_stop():
                    self.halt("STOP from the inbox")
            if self.dirty.is_set() or time.time() - last > 240:
                self.dirty.clear()
                self.publish()
                last = time.time()

    def halt(self, why: str) -> None:
        with self.lock:
            self.stop = self.stop or why
            for x in self.sites:
                for r in x.runs.values():
                    r.cancelled = True
                    r.end()
            self.lock.notify_all()

    # ---- all of it ----------------------------------------------------------------------------------
    def go(self, workers: int) -> int:
        quit_ = threading.Event()

        def ended(*_):
            self.halt("the script was ended from outside")
            self.publish(3)
            os._exit(3)
        for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            signal.signal(s, ended)
        work = Path(tempfile.mkdtemp(prefix="pinfast-"))
        keep = threading.Thread(target=self.keeper, args=(quit_,), daemon=True)
        try:
            if self.null is None:
                raise RuntimeError("no whole-line comment in any file of the sites, so there is no harmless edit to control with")
            self.publish()
            keep.start()
            for x in self.sites:
                x.prepare(self.budgets)
            for i in range(workers):
                self.trees.append(mt.clone_tree(work / f"w{i}"))
            drivers = {s for x in self.sites if not x.done for s in x.mut["drivers"]}
            self.pre = sorted((s for s in drivers if self.rec.get(s, 1e9) <= TRACED_UP_TO and s not in LAST), key=lambda s: -self.rec[s])
            if self.a.bases:   # only what other boxes of this head can borrow
                self.sites = []
                self.ask(*sorted((s for s in drivers if s not in LAST), key=lambda s: -self.rec.get(s, 0.0)))
            for s in self.pre:
                if s not in self.reach and ("base", s) not in self.asked:
                    self.asked.add(("base", s))
                    self.first.append(("base", s))
            if self.a.supply:
                self.ask(*(s for s in drivers if s not in LAST and self.rec.get(s, 0.0) > 600))
            if len(self.sites) >= 8 and DEAR in drivers and not self.known and not self.a.fast:
                self.ask(DEAR)   # some site will need it, and its own two runs are the longest thing here
            log(f"{len(self.sites)} site(s), {len(drivers)} drivers, {len(self.pre)} of them traced first; {workers} workers; "
                f"harmless edit at {self.null['file']}:{self.null['line']}")
            ts = [threading.Thread(target=self.work, args=(w,), daemon=True) for w in range(workers)]
            for t in ts:
                t.start()
            while any(t.is_alive() for t in ts):   # short joins, so that a signal is handled at once
                for t in ts:
                    t.join(0.2)
        except Exception as e:  # noqa: BLE001
            self.stop = f"SCRIPT: {type(e).__name__}: {str(e)[:300]}"
        finally:
            quit_.set()
            if keep.is_alive():
                keep.join()   # a STOP note being read is read out before the last publish; none is read after it
            self.ended = True
            for t in self.trees:
                mt.drop_tree(t)
            shutil.rmtree(work, ignore_errors=True)
        if self.stop or self.cut:
            log(f"ended: {self.stop or self.cut}")
        self.publish(6)
        print(self.record())
        return {"PASS": 0, "FAIL": 1}.get(self.verdict(), 3)


# ---- what to drive ----------------------------------------------------------------------------------
def load_table() -> None:
    global mt
    sys.path.insert(0, str(Path.cwd() / "tests"))
    import mutation_table
    mt = mutation_table
    if mt.ROOT != Path.cwd().resolve():
        raise SystemExit("run this from the repository the sites are in")


def discover(a) -> tuple[list[dict], list[dict], list[dict], str, dict]:
    """(this shard's sites, all sites, the inventory, the comparison commit, the ledger), as `--pin-killed --base origin/main` finds them."""
    import closure
    base = git("merge-base", a.base, "HEAD")
    budgets, inv = mt.load_budgets(), mt.inventory()
    closures = mt.load_closures()
    gate = set(closure.select(closure.changed_files(base), closure.base_closures(base))["run"])
    allow = [s for s in mt.DEFAULT_SCRIPTS.split(",") if s in gate and not (s in mt.REF_DRIVEN and mt.ref_skip_reason(base, mt.ROOT))]
    if a.only:
        want = json.loads(Path(a.only).read_text())
        pool = [s for s in inv if s["anchor"] in want]
        lost = sorted(set(want) - {s["anchor"] for s in pool})
        if lost:
            raise SystemExit(f"--only names {len(lost)} site(s) this tree does not have: {lost[:3]}")
    else:
        pool = mt.new_unpinned(mt.unpinned_sites(budgets, inv), mt.base_unpinned_sites(mt.ratchet_base("changed", base), inv) or [])
        for sha in a.minus:
            pool = mt.new_unpinned(pool, mt.base_unpinned_sites(sha, inv) or [])
    if a.files:
        pool = [s for s in pool if Path(s["file"]).name in a.files.split(",")]
    if a.not_files:
        pool = [s for s in pool if Path(s["file"]).name not in a.not_files.split(",")]
    marks = budgets.get("survivor_triage", {})
    pool = [dict(s, drivers=[d for d in mt.drivers_for(s["file"], closures, allow) if not (d == mt.TRIAGE_JUDGE and mt.triaged_site(marks, s))]) for s in pool]
    if a.only and a.harmless:
        n = mt.null_for(pool)
        pool.append(dict(n, anchor="HARMLESS", drivers=mt.drivers_for(n["file"], closures, allow)))
    k, n = mt.parse_shard(a.shard) or (1, 1)
    return mt.pin_shard(pool, k, n), pool, inv, base, budgets


def pins(f: Path) -> dict:
    return {m[1].lower(): m[2] for m in re.finditer(r"(?m)^([A-Za-z0-9._-]+)==([^\s\\;]+)", f.read_text())}


def lacks(f: Path) -> list:
    code = ("import json,sys\nfrom importlib.metadata import version, PackageNotFoundError as E\nout=[]\nfor n,v in json.loads(sys.argv[1]).items():\n"
            "    try: ok=version(n)==v\n    except E: ok=False\n    ok or out.append(n)\nprint(json.dumps(out))")
    return json.loads(subprocess.run([sys.executable, "-c", code, json.dumps(pins(f))], capture_output=True, text=True, check=True).stdout)


def checkout(a) -> None:
    if git("rev-parse", "--is-shallow-repository") == "true":
        git("fetch", "-q", "--unshallow", "--tags", a.remote, limit=1800)
    git("fetch", "-q", "--tags", a.remote, "+refs/heads/main:refs/remotes/origin/main", limit=1800)
    git("fetch", "-q", a.remote, a.source, limit=1800)
    git("checkout", "-q", "--detach", a.head)
    f = Path("tests/requirements-ci.txt")
    if lacks(f):
        r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--require-hashes", "--build-constraint", "tests/requirements-build.txt", "-r", str(f)],
                           capture_output=True, text=True)
        if lacks(f):
            raise RuntimeError(f"BOX: missing {', '.join(lacks(f))}: {clean(r.stderr[-400:])}")


def early(a, why: str) -> None:
    """The record of a start that never reached its sites (no box, no checkout): published without the tested tree's help."""
    text = clean(f"# RESULT: {a.ref.split('/', 1)[-1]}\n\nhead={a.head}\nstate=partial\nwritten=0\n\nENDED: {why}\nVERDICT: INCOMPLETE\n")
    try:
        if git("ls-remote", a.remote, f"refs/heads/{a.ref}", limit=60):
            return   # an earlier start's record stays
        env = {f"GIT_{w}_{k}": v for w in ("AUTHOR", "COMMITTER") for k, v in (("NAME", NAME), ("EMAIL", MAIL))}
        tree = git("mktree", stdin=f"100644 blob {git('hash-object', '-w', '--stdin', stdin=text)}\tRESULT.md\n")
        git("push", "-q", a.remote, f"{git('commit-tree', tree, '-m', 'pins: not started', env=env)}:refs/heads/{a.ref}", limit=300)
    except Exception as e:  # noqa: BLE001
        print(f"not published: {clean(str(e))[:200]}", flush=True)
    print(text, flush=True)


def borrow(box: Box, tip: str) -> None:
    """Take over the unchanged and harmless runs another box published for this very tree. A cheap driver's unchanged run is made again here
    when a mutated run of it is red; a dear one's is used under the rule in `settle`."""
    for name in git("ls-tree", "--name-only", tip, "pinfast/unchanged/").splitlines():
        try:
            u = json.loads(git("show", f"{tip}:{name}"))
        except (RuntimeError, ValueError):
            continue
        s = u["script"]
        if u["rc"] or s in box.reach:   # a red one is measured again
            continue
        box.reach[s], box.cost[s] = u["reach"], max(u["seconds"], 0.1)
        if u["harmless"] == "LIVES":
            box.nulls[s] = "LIVES"
            box.asked.add(("null", s))
        if u["seconds"] > 60 or s not in box.traceable():
            box.base[s] = mt.ScriptRun(0, u["failed"], u["seconds"], u["stdout"])
            box.asked.add(("base", s))
            box.borrowed.add(s)


def same_tree(tip: str, head: str) -> bool:
    return git("rev-parse", git("show", f"{tip}:pinfast/head") + "^{tree}") == git("rev-parse", head + "^{tree}")


def warm(a, box: Box) -> None:
    for ref in a.warm:
        tip = git("ls-remote", a.remote, f"refs/heads/{ref}", limit=120).split("\t")[0]
        if not tip:
            log(f"nothing to borrow: {ref} does not exist")
            continue
        git("fetch", "-q", "--no-write-fetch-head", a.remote, tip)
        if not same_tree(tip, a.head):
            log(f"nothing to borrow: {ref} is of another tree")
            continue
        borrow(box, tip)
        log(f"borrowed from {ref}: {len(box.reach)} drivers timed or traced, {len(box.borrowed)} unchanged runs, {len(box.nulls)} harmless runs")


def take_ran(box: Box, tip: str) -> int:
    """What another start already ran on the open sites of this very tree. A pass taken over can only leave a site open, never pin it."""
    ran = {r["anchor"] + r["new"]: r for rows in json.loads(git("show", f"{tip}:pinfast/open.json")).values() for r in rows}
    n = 0
    for x in box.sites:
        if r := ran.get(x.mut["anchor"] + x.mut["new"].strip()):
            x.passed, x.crash, x.timeout = list(r["passed"]), dict(r["crash"]), list(r["timed_out"])
            n += 1
    return n


def after(a, box: Box) -> None:
    """The second stage: the first stage's runs are not made again. Its kills are not taken over: such a site does not belong here."""
    for ref in a.after:
        tip = git("ls-remote", a.remote, f"refs/heads/{ref}", limit=120).split("\t")[0]
        if not tip:
            log(f"nothing to take over: {ref} does not exist")
            continue
        git("fetch", "-q", "--no-write-fetch-head", a.remote, tip)
        if not same_tree(tip, a.head):
            log(f"nothing to take over: {ref} is of another tree")
            continue
        log(f"runs taken over from {ref} for {take_ran(box, tip)} site(s)")


def resume(a, box: Box) -> None:
    """Take over what an earlier start of this same shard published at the same head."""
    tip = git("ls-remote", a.remote, f"refs/heads/{a.ref}", limit=120).split("\t")[0]
    if not tip:
        return
    git("fetch", "-q", "--no-write-fetch-head", a.remote, tip)
    box.pushed_tip = tip
    try:
        if git("show", f"{tip}:pinfast/head") != a.head:
            return
        old = json.loads(git("show", f"{tip}:pinfast/pins.json"))
    except (RuntimeError, ValueError):
        return
    borrow(box, tip)
    take_ran(box, tip)
    mine = {x.mut["anchor"] for x in box.sites}
    box.entries.update({k: v for k, v in old.items() if k in mine})
    box.sites = [x for x in box.sites if x.mut["anchor"] not in old]
    log(f"resumed: {len(box.entries)} pinned before, {len(box.sites)} site(s) left, {len(box.reach)} drivers' runs on this tree taken over")


def workers() -> int:
    try:
        gib = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2 ** 30
    except (ValueError, OSError):
        gib = 8
    return max(2, min(os.cpu_count() or 2, int(gib // 2.5), 8))


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("what", choices=["run", "plan"])
    p.add_argument("--ref", default="ciproxy/none")
    p.add_argument("--head", required=True)
    p.add_argument("--from", dest="source")
    p.add_argument("--shard", default="")
    p.add_argument("--minus", action="append", default=[], help="leave out the sites already unpinned at this commit")
    p.add_argument("--only", help="a JSON list of anchors: drive these and no others, whatever the ledger says")
    p.add_argument("--first", default="", help="a JSON map of anchor to script: the killer measured on an earlier head, tried first")
    p.add_argument("--files", default="", help="only the sites of these modules, by file name, separated by commas")
    p.add_argument("--not-files", default="", help="no sites of these modules")
    p.add_argument("--fast", action="store_true", help="the first of two stages: only the fast scripts that run the line; the rest is left open")
    p.add_argument("--after", action="append", default=[], help="the second stage: a first stage's result ref of the same head, whose runs are not made again")
    p.add_argument("--without", action="append", default=[], help="a script known to be red on this tree without any change: not run, its sites stay open")
    p.add_argument("--harmless", action="store_true", help="with --only: drive the harmless comment as a site too; it must survive")
    p.add_argument("--topic", default="", help="the seat's topic, whose inbox may say STOP")
    p.add_argument("--minutes", type=float, default=0, help="no further driver of the last group starts after this many minutes")
    p.add_argument("--warm", action="append", default=[], help="a result ref of the same head: borrow its unchanged and harmless runs")
    p.add_argument("--patience", type=float, default=35, help="minutes to wait for a dear script's harmless run from a --warm ref")
    p.add_argument("--supply", action="store_true", help="make the dear scripts' unchanged and harmless runs at the start, for the other shards")
    p.add_argument("--bases", action="store_true", help="make only the unchanged and harmless runs, for --warm")
    p.add_argument("--prove", action="store_true", help="run selftest.py beside this file first; without its PASS nothing is measured")
    p.add_argument("--base", default="origin/main")
    p.add_argument("--remote", default="origin")
    p.add_argument("--workers", type=int, default=0)
    p.add_argument("--tick", type=float, default=30)
    a = p.parse_args()
    for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[k] = "1"   # as the suite's own CI step sets them
    for k in ("PYTHONPATH", "GOLDEN_REF", "FRUGAL_ALLOW_INLINE", "FRUGAL_ALLOW_EXPENSIVE"):
        os.environ.pop(k, None)
    if a.what == "plan":
        load_table()
        mine, pool, *_ = discover(a)
        for s in sorted(mine, key=lambda s: s["anchor"]):
            print(s["anchor"], len(s["drivers"]))
        print(f"{len(mine)} of {len(pool)} site(s)")
        return 0
    try:
        checkout(a)
        if a.prove:
            r = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "selftest.py"), "."], capture_output=True, text=True, timeout=1200)
            for x in r.stdout.splitlines():
                log(x)
            if r.returncode:
                raise RuntimeError(f"the self-test is not green: {r.stdout[-6000:]}{r.stderr[-3000:]}")
        load_table()
        mine, pool, inv, base, budgets = discover(a)
        box = Box(a, mine, pool, inv, base, budgets)
        after(a, box)
        resume(a, box)
        warm(a, box)
    except (Exception, SystemExit) as e:  # noqa: BLE001
        early(a, f"{type(e).__name__}: {str(e)[:12000]}")
        return 3
    return box.go(a.workers or workers())


if __name__ == "__main__":
    sys.exit(main())
