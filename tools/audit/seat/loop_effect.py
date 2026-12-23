#!/usr/bin/env python3
"""loop_effect.py -- does each scheduled job still do what it is there for? Judged by effect, never by exit code.

    python3 -I tools/audit/seat/loop_effect.py check --state S [--registry FILE] [--jobs FILE] [--repo DIR]
    python3 -I tools/audit/seat/loop_effect.py switchover --round N --state S [--registry FILE] [--jobs FILE] [--repo DIR]
    python3 -I tools/audit/seat/loop_effect.py --self-test

WHY (dev/audit/rca/R12-OWNER-LOOP-EFFECT.md). On 2026-12-23 beatd logged `rc=0 outcome=ok` for a day over jobs whose
effect was absent: a queue with no writer, a critical-path file of the round before, a check whose board was always too
old, rows retired in favour of rows nobody had scheduled. An `ok` says that a process ran.

THE REGISTRY (loop_effect.json beside this file; S/loop_effect.local.json adds or replaces entries, key by key):
  jobs         name -> {purpose, reader, inputs: [..], effect: {..}} for a job that is to run, or
               {retired: why, replaced_by: job} for one that is not
               (`scripts`: files it runs beside its table row, read for a round literal)
  round_bound  the generated files that carry a round; `switchover` moves them and `check` reads them
  covered_by   an overlay id -> the job whose effect proves it
  boards       files a job writes for a person; a non-empty one is one line, so none stands unread
A path is relative to S, or to the checkout after `repo:`. An input or effect is one of
  {file, max_min}                   the file exists and is at most max_min minutes old
  {file, json: [key, ..], round: 1} the value there names the current round
  {file, first_epoch: 1, max_min}   its first word is an epoch at most max_min old (`ok`: a regex its text matches)
  {dir, max_min}                    no file in it is older than that: a queue that is drained
  {ref, path}                       that file on the remote-tracking ref names the current round
  {ref, max_min}                    the remote-tracking ref's commit is at most max_min old
A job whose silence is its correct answer has no such trace: it states {none: why}, and all of them share one line.
`{N}` in a path, ref or value is the current round (roster_lib.current_round): no entry names a round itself.

EACH LINE `LOOP-EFFECT <KIND> <job> <why>`, exit 1; nothing and exit 0 when every job is proven:
  UNSCHEDULED     a row of the tracked job table is neither scheduled here nor retired
  STALE-TABLE     the job table was written after the daemon that reads it started: the edit is not in force
  NO-SCRIPT       a scheduled job names a script that does not exist
  UNREGISTERED    a scheduled job has no entry, or its entry lacks a purpose, a reader or an effect
  NO-PASS         no pass with outcome ok inside three intervals (a job younger than that is not judged yet)
  INPUT / EFFECT  a declared input or effect is missing, too old, or of another round
  NO-READER       the reader file is missing, or does not name what it is said to read
  UNREPLACED      retired, and the job named as its replacement has no fresh ok pass or no proven effect
  ROUND-LITERAL   a script a scheduled job runs names one round's roster outside a comment
  ROUND-FILE      a round_bound file names another round
  UNREAD-BOARD    a board file holds lines
  PRESENCE-PROOF  overlays (`overlays`: a registry.tsv) that are meant to run and whose `live` proof only shows that a
                  process or a file exists, unless a job with an effect is that overlay or covers it
  NO-PROBE        the jobs that state {none: ..}

SWITCHOVER is run at a round change and again until it prints `SWITCHED`. It refuses while the round's roster ref is
absent; moves each round_bound file once (the old one is kept beside it as `<name>.pre-r<N>`); then holds every job to
`check` with one more condition: its ok pass must have started after the switch. While any line stands it prints
`UNPROVEN` lines and exits 1.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
PASS = re.compile(r"^PASS (\S+) (\S+) start=(\S+) dur=\S+ rc=\S+ outcome=(\S+)")
LITERAL = re.compile(r"(?:audit-r|wave-r)\d+(?=-(?:roster|groups|plan))")
SCRIPT = re.compile(r"\.(?:py|sh)$")
INTERVALS = 3  # a pass older than this many intervals is no pass
SLACK_S = 900  # and never sooner than this: a restarted beatd runs every row late


def epoch(iso: str) -> float:
    import datetime as dt
    return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()


class World:
    """What the check reads. `now`, the round and git are the edges the self-test replaces."""

    def __init__(self, state: Path, registry: dict, table: dict, tracked: dict, repo: Path, rnd: int, now=None, git=None,
                 table_at: float = 0.0):
        self.state, self.reg, self.table, self.tracked = state, registry, table, tracked
        self.repo, self.round, self.now = repo, rnd, time.time() if now is None else now
        self.git = git or (lambda *a: subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True))
        self.table_at, self.passes, self.first = table_at, {}, {}
        try:
            text = (state / "beatd" / "journal.log").read_text(errors="replace")
        except OSError:
            text = ""
        for ln in text.splitlines():
            m = PASS.match(ln)
            if m:
                self.first.setdefault(m[2], epoch(m[3]))
                if m[4] == "ok":
                    self.passes[m[2]] = epoch(m[3])

    def fill(self, text):
        return str(text).replace("{N}", str(self.round))

    def path(self, p) -> Path:
        p = self.fill(p)
        if p.startswith("repo:"):
            return self.repo / p[5:]
        q = Path(p).expanduser()
        return q if q.is_absolute() else self.state / q


def names_round(value, rnd: int) -> bool:
    """Whether a value names round `rnd` and no other: a bare number, or every r<N> token in its JSON text."""
    text = value if isinstance(value, str) else json.dumps(value)
    if re.fullmatch(r'"?\d+"?', text):
        return int(text.strip('"')) == rnd
    found = {int(n) for n in re.findall(r"(?<![A-Za-z0-9])[Rr](\d+)(?=[-_])", text)} \
        | {int(n) for n in re.findall(r"(?:audit-r|wave-r)(\d+)", text)}
    return rnd in found if found else False


def late(w: World, what: str, at: float, most: float) -> str:
    """A fixed text while nothing changes: a running age would make a new board line of every pass."""
    old = w.now - at > most * 60
    return f"{what} was last written {time.strftime('%m-%dT%H:%MZ', time.gmtime(at))}, over {most} min ago" if old else ""


def probe(w: World, p: dict) -> str:
    """Why this input or effect is not there, or ''."""
    if "ref" in p:
        ref = w.fill(p["ref"])
        if "path" in p:
            r = w.git("show", f"{ref}:{w.fill(p['path'])}")
            return f"{ref} has no {p['path']}" if r.returncode else "" if names_round(r.stdout, w.round) \
                else f"{p['path']} on {ref} does not name round {w.round}"
        r = w.git("log", "-1", "--format=%ct", ref)
        if r.returncode or not r.stdout.strip():
            return f"{ref} is unreadable"
        return late(w, ref, int(r.stdout.strip()), p["max_min"])
    if "dir" in p:
        d, most = w.path(p["dir"]), p["max_min"]
        old = [f.name for f in d.iterdir() if f.is_file() and w.now - f.stat().st_mtime > most * 60] if d.is_dir() else []
        return f"{p['dir']} holds {len(old)} file(s) over {most} min old, first {min(old)}" if old else ""
    f = w.path(p["file"])
    try:
        st = f.stat()
    except OSError:
        return f"{p['file']} does not exist"
    if "json" in p:
        try:
            v = json.loads(f.read_text())
            for k in p["json"]:
                v = v[k]
        except (OSError, ValueError, KeyError, TypeError, IndexError) as e:
            return f"{p['file']} is unreadable at {'.'.join(map(str, p['json']))}: {e.__class__.__name__}"
        if p.get("round") and not names_round(v, w.round):
            return f"{p['file']} at {'.'.join(map(str, p['json'])) or 'its whole'} does not name round {w.round}"
        if "max_min" not in p:
            return ""
    at = st.st_mtime
    if p.get("first_epoch"):
        text = f.read_text(errors="replace")
        try:
            at = float(text.split()[0])
        except (IndexError, ValueError):
            return f"{p['file']} does not start with an epoch"
        if "ok" in p and not re.search(p["ok"], text):
            return f"{p['file']} says: {text.strip()[:120]}"
    return late(w, p["file"], at, p["max_min"])


def judge(w: World, name: str, since: float = 0.0) -> list[str]:
    """The lines of one job that is to run."""
    e, out = w.reg["jobs"].get(name), []
    if not e or not all(e.get(k) for k in ("purpose", "reader", "effect")):
        return [f"UNREGISTERED {name} no entry with a purpose, a reader and an effect"]
    row = w.table.get(name)
    if row:
        last, bound = w.passes.get(name), max(INTERVALS * row["interval_s"], SLACK_S)
        young = name not in w.first or w.now - w.first[name] < bound
        if since:
            if last is None or last < since:
                out.append(f"NO-PASS {name} no ok pass started since the switch")
        elif last is None and not young or last is not None and w.now - last > bound:
            out.append(f"NO-PASS {name} no ok pass inside {bound / 60:.0f} min")
        elif last is None:
            out.append(f"NO-PASS {name} scheduled and has not finished an ok pass yet")
    for p in e.get("inputs", ()):
        why = probe(w, p)
        if why:
            out.append(f"INPUT {name} {why}")
    if "none" not in e["effect"]:
        why = probe(w, e["effect"])
        if why:
            out.append(f"EFFECT {name} {why}")
    rd = e["reader"]
    try:
        if rd["names"] not in w.path(rd["file"]).read_text(errors="replace"):
            out.append(f"NO-READER {name} {rd['file']} does not name {rd['names']}")
    except OSError:
        out.append(f"NO-READER {name} {rd['file']} does not exist")
    return out


PRESENCE = re.compile(r"^!?\s*(?:pid_alive|proc|armed|pgrep|true|:|test -\S+|\[ -\S+)(?:\s|$)|^grep\b")


def presence_only(live: str) -> bool:
    """Whether every clause of an overlay's `live` proof shows only that a process, a file or a text is there."""
    return all(PRESENCE.match(c.strip()) for c in re.split(r"&&|\|\|", live) if c.strip())


def overlay_lines(w: World) -> list[str]:
    if "overlays" not in w.reg:
        return []
    try:
        rows = [ln.split("\t") for ln in w.path(w.reg["overlays"]).read_text().splitlines() if ln and ln[0] != "#"]
    except OSError:
        return [f"PRESENCE-PROOF {w.reg['overlays']} is unreadable"]
    jobs, cover = w.reg["jobs"], w.reg.get("covered_by", {})
    held = {i for i in [*jobs, *cover] if "none" not in (jobs.get(cover.get(i, i), {}).get("effect") or {"none": 1})}
    lost = [r[0] for r in rows[1:] if len(r) > 5 and r[1] == "loop" and r[5] not in ("-", "", "true", "false")
            and "replaced_by" not in w.reg["jobs"].get(r[0], {}) and r[0] not in held]
    said = [f"UNREPLACED {len(lost)} overlay(s) retire when a file lands on main, with no job named that must then "
            f"pass here: {', '.join(lost)}"] if lost else []
    bad = [r[0] for r in rows[1:] if len(r) > 5 and r[1] == "loop" and r[5] != "true" and presence_only(r[4])
           and r[0] not in held]
    return said + [f"PRESENCE-PROOF {len(bad)} running overlay(s) proven by presence only: {', '.join(bad)}"] * bool(bad)


def code_lines(f: Path) -> list[tuple[int, str]]:
    """A script's lines without comments, and without a python file's docstrings."""
    text, skip = f.read_text(errors="replace"), set()
    if f.suffix == ".py":
        import ast
        try:
            for n in ast.walk(ast.parse(text)):
                if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str):
                    skip |= set(range(n.lineno, n.end_lineno + 1))
        except SyntaxError:
            pass
    return [(i, ln.split("#", 1)[0]) for i, ln in enumerate(text.splitlines(), 1) if i not in skip]


def literals(w: World) -> list[str]:
    """NO-SCRIPT and ROUND-LITERAL over the scripts of the scheduled jobs and of the entries' `scripts`, one line per file."""
    use: dict[str, str] = {}
    for n, row in w.table.items():
        for a in row["argv"]:
            if SCRIPT.search(a):
                use.setdefault(a if Path(a).is_absolute() else "repo:" + a, n)
    for n, e in w.reg["jobs"].items():
        for a in e.get("scripts", ()):
            use.setdefault(a, n)
    out = []
    for a, n in sorted(use.items()):
        f = w.path(a)
        if not f.is_file():
            out.append(f"NO-SCRIPT {n} {a} does not exist")
            continue
        for i, code in code_lines(f):
            m = LITERAL.search(code)
            if m:
                out.append(f"ROUND-LITERAL {n} {f.name}:{i} names {m[0]}")
                break
    return out


def round_files(w: World) -> list[str]:
    out = []
    for b in w.reg.get("round_bound", ()):
        for keys in b.get("keys", {"": None}):
            p = {"file": b["file"], "json": keys.split(".") if keys else [], "round": 1}
            why = probe(w, p)
            if why and not (b.get("optional") and not w.path(b["file"]).exists()):
                out.append(f"ROUND-FILE {Path(b['file']).name} {why}")
    return out


def check(w: World, since: float = 0.0) -> list[str]:
    jobs, out = w.reg["jobs"], []
    retired = {n for n, e in jobs.items() if "retired" in e}
    for n in sorted(set(w.tracked) - set(w.table) - retired):
        out.append(f"UNSCHEDULED {n} a tracked row that is neither scheduled here nor retired")
    run = sorted((set(w.table) | set(jobs)) - retired)
    for n in run:
        if n not in w.table and n in w.tracked:
            continue  # said above
        out += judge(w, n, since if n in w.table else 0.0)
    for n in sorted(retired):
        by = jobs[n].get("replaced_by")
        if by is None and jobs[n].get("no_replacement"):
            continue
        bad = "names no replacement" if by is None else "" if by in run else f"{by} is not scheduled"
        if not bad:
            why = [x for x in judge(w, by, since if by in w.table else 0.0) if not x.startswith("INPUT")]
            bad = why[0] if why else ""
        if bad:
            out.append(f"UNREPLACED {n} {bad}")
    out += literals(w) + round_files(w) + overlay_lines(w)
    try:
        started = (w.state / "beatd" / "beatd.lock").stat().st_mtime
    except OSError:
        started = w.table_at
    if w.table_at > started:
        out.append(f"STALE-TABLE the job table was written {(w.table_at - started) / 60:.0f} min after beatd started; "
                   "restart it")
    for b in w.reg.get("boards", ()):
        try:
            hits = [ln for ln in w.path(b["file"]).read_text(errors="replace").splitlines() if re.search(b["line"], ln)]
        except OSError:
            out.append(f"UNREAD-BOARD {b['file']} does not exist")
            continue
        if hits:
            out.append(f"UNREAD-BOARD {b['file']} {len(hits)} line(s), first: {hits[0][:120]}")
    none = [n for n in run if "none" in (jobs.get(n, {}).get("effect") or {})]
    if none and not since:
        out.append(f"NO-PROBE {len(none)} job(s) proven by their pass alone: {', '.join(none)}")
    return out


def switchover(w: World, say=print) -> int:
    mark = w.state / "loop-effect-switch.json"
    try:
        sw = json.loads(mark.read_text())
    except (OSError, ValueError):
        sw = {}
    ref = f"origin/handoff/audit-r{w.round}-roster"
    if w.git("rev-parse", "--verify", "--quiet", ref + "^{commit}").returncode:
        say(f"REFUSED {ref} does not exist: publish the round's roster first")
        return 2
    if sw.get("round") != w.round:
        for b in w.reg.get("round_bound", ()):
            f = w.path(b["file"])
            if not f.exists():
                continue
            shutil.copy2(f, f.with_name(f"{f.name}.pre-r{w.round}"))
            if b["move"] == "set":
                doc = json.loads(f.read_text())
                for k, v in b["keys"].items():
                    doc[k] = w.fill(v)
                tmp = f.with_name(f".{f.name}.{os.getpid()}")
                tmp.write_text(json.dumps(doc, indent=2) + "\n")
                os.replace(tmp, f)
            else:  # reseed: its own job writes it again from this round's plan
                f.unlink()
            say(f"MOVED {b['file']} ({b['move']})")
        sw = {"round": w.round, "at": w.now}
        mark.write_text(json.dumps(sw) + "\n")
    lines = [ln for ln in check(w, since=sw["at"]) if not ln.startswith("UNREAD-BOARD")]  # work owed, not a job unproven
    for ln in lines:
        say(f"UNPROVEN {ln}")
    say(f"SWITCHED round {w.round}: every job proven since the switch" if not lines
        else f"NOT SWITCHED round {w.round}: {len(lines)} unproven; run this again")
    return 1 if lines else 0


def current_round(repo: Path) -> int:
    sys.path.insert(0, str(repo / "tools/audit/seat"))
    import roster_lib
    if hasattr(roster_lib, "current_round"):
        return roster_lib.current_round(roster_lib.git_in(str(repo)))[0]
    sys.path.insert(0, os.environ.get("HPO_ROUND_NOW", ""))
    import round_now
    return round_now.current_round(str(repo), roster_lib)["round"]


def merged(base: dict, extra: dict) -> dict:
    out = {**base, "jobs": {**base.get("jobs", {}), **extra.get("jobs", {})}}
    for k in ("overlays", "covered_by"):
        if k in extra:
            out[k] = extra[k]
    for k in ("round_bound", "boards"):
        out[k] = [*base.get(k, ()), *extra.get(k, ())]
    return out


def main(argv: list[str]) -> int:
    if argv[:1] == ["--self-test"]:
        import loop_effect_selftest
        return loop_effect_selftest.run()
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("cmd", choices=("check", "switchover"))
    ap.add_argument("--state", type=Path, default=os.environ.get("HPO_STATE_DIR"))
    ap.add_argument("--registry", type=Path, default=HERE / "loop_effect.json")
    ap.add_argument("--jobs", type=Path, help="the scheduled table (default: beatd's launch.json, else the tracked one)")
    ap.add_argument("--repo", type=Path, default=Path.cwd())
    ap.add_argument("--round", type=int)
    a = ap.parse_args(argv)
    if a.state is None or a.cmd == "switchover" and a.round is None:
        ap.error("--state (or $HPO_STATE_DIR) is required, and switchover needs --round")
    a.state = Path(a.state)
    load = lambda p: json.loads(Path(p).read_text())
    rows = lambda doc: {j["name"]: j for j in doc["jobs"]}
    try:
        reg = load(a.registry)
        local = a.state / "loop_effect.local.json"
        reg = merged(reg, load(local)) if local.exists() else reg
        tracked = rows(load(a.repo / "tools/audit/seat/beatd.jobs.json"))
        jobs = a.jobs
        if jobs is None:
            try:
                av = load(a.state / "beatd" / "launch.json")["argv"]
                jobs = av[av.index("--jobs") + 1]
            except (OSError, ValueError, KeyError, IndexError):
                jobs = a.repo / "tools/audit/seat/beatd.jobs.json"
        w = World(a.state, reg, rows(load(jobs)), tracked, a.repo, a.round or current_round(a.repo),
                  table_at=Path(jobs).stat().st_mtime)
    except (OSError, ValueError, KeyError) as e:
        print(f"LOOP-EFFECT UNREADABLE the check's own input: {e.__class__.__name__}: {e}")
        return 1
    if a.cmd == "switchover":
        return switchover(w)
    lines = check(w)
    for ln in lines:
        print(f"LOOP-EFFECT {ln}")
    return 1 if lines else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
