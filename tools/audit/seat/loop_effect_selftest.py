#!/usr/bin/env python3
"""loop_effect.py's self-test: a state directory where every job is proven prints nothing; each fault planted alone prints
its own kind, and that kind only. Then a switchover from round 12 to round 13 on such a directory. No network, no live state."""
from __future__ import annotations

import json
import os
import tempfile
import time
from pathlib import Path

import loop_effect as le

NOW = 1_800_000_000.0


def iso(t: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


class Fixture:
    """One job with a file effect (`eff`), one quiet one (`quiet`), one retired in favour of `eff`."""

    def __init__(self, d: str):
        self.s, self.repo = Path(d, "s"), Path(d, "repo")
        self.round, self.now, self.refs = 12, NOW, {"origin/handoff/audit-r12-roster": NOW}
        self.passes = {"eff": NOW - 60, "quiet": NOW - 60}
        self.first = {}
        self.table = {n: {"name": n, "argv": ["python3", f"{n}.py"], "interval_s": 600} for n in ("eff", "quiet")}
        self.tracked = dict(self.table)
        rd = {"file": "reader.sh", "names": "out.txt"}
        self.reg = {
            "jobs": {"eff": {"purpose": "p", "reader": rd, "effect": {"file": "out.txt", "max_min": 30},
                             "inputs": [{"file": "in.json", "json": ["ids"], "round": 1}]},
                     "quiet": {"purpose": "p", "reader": rd, "effect": {"none": "silence is right"}},
                     "old": {"retired": "replaced", "replaced_by": "eff"}},
            "round_bound": [{"file": "cfg.json", "move": "set", "keys": {"round": "{N}"}},
                            {"file": "base.json", "move": "reseed", "keys": {"ids": None}}],
            "boards": [{"file": "board.txt", "line": "^LINE"}], "overlays": "ovl.tsv"}
        self.table_at = NOW - 9000
        self.put("out.txt", "x")
        self.put("in.json", '{"ids": ["R12-A-x"]}')
        self.put("reader.sh", "cat out.txt")
        self.put("cfg.json", '{"round": "12"}')
        self.put("base.json", '{"ids": ["R12-A-x"]}')
        self.put("board.txt", "")
        self.put("beatd/beatd.lock", "pid=1", NOW - 8000)
        self.put("ovl.tsv", "id\tkind\tstart\tstop\tlive\tlanded\n" "a\tloop\t-\t-\t[ $(cat x.log | wc -l) -gt 0 ]\t-\n")
        self.repo.mkdir(parents=True)
        for n in self.table:
            (self.repo / f"{n}.py").write_text('"""Ran audit-r9-roster once."""\nX = 1  # audit-r9-roster\n')

    def put(self, name, text, at=NOW - 60):
        p = self.s / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        os.utime(p, (at, at))

    def git(self, *a):
        class R:
            returncode, stdout = 0, ""
        r, ref = R(), a[-1].removesuffix("^{commit}")
        r.returncode = 0 if ref in self.refs else 1
        r.stdout = str(int(self.refs.get(ref, 0)))
        return r

    def world(self):
        log = "".join(f"PASS {iso(t)} {n} start={iso(t)} dur=1 rc=0 outcome=ok\n"
                      for src in (self.first, self.passes) for n, t in src.items() if t)
        self.put("beatd/journal.log", log)
        return le.World(self.s, self.reg, self.table, self.tracked, self.repo, self.round, self.now, self.git, self.table_at)

    def kinds(self):
        return sorted({ln.split()[0] for ln in le.check(self.world())} - {"NO-PROBE"})


def fault_cases():
    """(name, how to plant it, the kinds it must print)"""
    def rm(f, name):
        (f.s / name).unlink()

    def row(f, live, landed="-"):
        f.put("ovl.tsv", f"id\tkind\tstart\tstop\tlive\tlanded\na\tloop\t-\t-\t{live}\t{landed}\n")

    return (
        ("a tracked row nobody scheduled", lambda f: f.tracked.update(extra={}), ["UNSCHEDULED"]),
        ("a scheduled job with no entry", lambda f: f.reg["jobs"].pop("quiet"), ["UNREGISTERED"]),
        ("an entry with no reader", lambda f: f.reg["jobs"]["quiet"].pop("reader"), ["UNREGISTERED"]),
        ("the last ok pass is old", lambda f: f.passes.update(quiet=NOW - 9000), ["NO-PASS"]),
        ("no ok pass at all", lambda f: f.passes.update(quiet=0), ["NO-PASS"]),
        ("the effect went stale under ok passes", lambda f: f.put("out.txt", "x", NOW - 9000), ["EFFECT", "UNREPLACED"]),
        ("the effect was never made", lambda f: rm(f, "out.txt"), ["EFFECT", "UNREPLACED"]),
        ("the input is of the round before", lambda f: f.put("in.json", '{"ids": ["R11-A-x"]}'), ["INPUT"]),
        ("the input names no group", lambda f: f.put("in.json", '{"ids": []}'), ["INPUT"]),
        ("the reader stopped reading it", lambda f: f.put("reader.sh", "true"), ["NO-READER", "UNREPLACED"]),
        ("the reader is gone", lambda f: rm(f, "reader.sh"), ["NO-READER", "UNREPLACED"]),
        ("retired for a job nobody runs", lambda f: f.reg["jobs"]["old"].update(replaced_by="ghost"), ["UNREPLACED"]),
        ("retired for a job without an ok pass", lambda f: f.passes.update(eff=NOW - 9000), ["NO-PASS", "UNREPLACED"]),
        ("retired for nothing", lambda f: f.reg["jobs"]["old"].pop("replaced_by"), ["UNREPLACED"]),
        ("a round literal in code", lambda f: (f.repo / "eff.py").write_text('R = "handoff/audit-r11-roster"\n'), ["ROUND-LITERAL"]),
        ("a scheduled script that is not there", lambda f: (f.repo / "eff.py").unlink(), ["NO-SCRIPT"]),
        ("a config file of another round", lambda f: f.put("cfg.json", '{"round": "11"}'), ["ROUND-FILE"]),
        ("a baseline of another round", lambda f: f.put("base.json", '{"ids": ["R11-A-x"]}'), ["ROUND-FILE"]),
        ("a board nobody clears", lambda f: f.put("board.txt", "LINE 1\n"), ["UNREAD-BOARD"]),
        ("a board that is not there", lambda f: rm(f, "board.txt"), ["UNREAD-BOARD"]),
        ("the table was edited after the daemon started", lambda f: setattr(f, "table_at", NOW - 60), ["STALE-TABLE"]),
        ("an overlay proven by its pid", lambda f: row(f, "pid_alive $P/loop.pid"), ["PRESENCE-PROOF"]),
        ("an overlay proven by a file and a process", lambda f: row(f, "test -f x.sh && proc 'x\\.sh'"), ["PRESENCE-PROOF"]),
        ("an overlay that retires on a merge", lambda f: row(f, "[ $(wc -l < x.log) -gt 0 ]", "main_ls tools/x.py"), ["UNREPLACED"]),
    )


def run() -> int:
    bad = 0

    def ok(name, got, want):
        nonlocal bad
        good = got == want
        bad += not good
        print(f"{'PASS' if good else 'FAIL'} {name}" + ("" if good else f": {got!r}, expected {want!r}"))

    with tempfile.TemporaryDirectory() as d:
        f = Fixture(d)
        ok("every job proven prints nothing", f.kinds(), [])
        ok("the quiet job is named as unprobed", [ln for ln in le.check(f.world())],
           ["NO-PROBE 1 job(s) proven by their pass alone: quiet"])
    for name, plant, want in fault_cases():
        with tempfile.TemporaryDirectory() as d:
            f = Fixture(d)
            plant(f)
            ok(name, f.kinds(), want)
    with tempfile.TemporaryDirectory() as d:
        f = Fixture(d)
        f.reg["jobs"]["eff"]["effect"] = {"dir": "spool", "max_min": 30}
        f.put("spool/1", "x")
        ok("a queue that moves", f.kinds(), [])
        f.put("spool/1", "x", NOW - 9000)
        ok("a queue that stands", f.kinds(), ["EFFECT", "UNREPLACED"])
        f.reg["jobs"]["eff"]["effect"] = {"ref": "origin/handoff/audit-r{N}-roster", "max_min": 30}
        ok("a ref of this round", f.kinds(), [])
        f.reg["jobs"]["eff"]["effect"] = {"file": "st", "first_epoch": 1, "max_min": 30, "ok": "all=ok"}
        f.put("st", f"{int(NOW)} all=ok")
        ok("a status that says ok", f.kinds(), [])
        f.put("st", f"{int(NOW)} all=FAILED")
        ok("a status that says it failed", f.kinds(), ["EFFECT", "UNREPLACED"])

    with tempfile.TemporaryDirectory() as d:
        f = Fixture(d)
        f.reg["jobs"]["eff"]["inputs"] = []
        said = []

        def switch():
            said.clear()
            return le.switchover(f.world(), said.append)

        f.round, f.now = 13, NOW + 100
        ok("refused while the round has no roster", (switch(), said[0].split()[0]), (2, "REFUSED"))
        ok("a refusal moves nothing", json.loads((f.s / "cfg.json").read_text())["round"], "12")
        f.refs["origin/handoff/audit-r13-roster"] = NOW + 90
        ok("refused while no job has passed since", switch(), 1)
        ok("the config names the round", json.loads((f.s / "cfg.json").read_text())["round"], "13")
        ok("the old files are kept", sorted(p.name for p in f.s.glob("*.pre-r13")), ["base.json.pre-r13", "cfg.json.pre-r13"])
        ok("it says what is unproven", sorted({ln.split()[1] for ln in said if ln.startswith("UNPROVEN")}),
           ["NO-PASS", "ROUND-FILE", "UNREPLACED"])
        f.now = NOW + 400
        f.passes = {"eff": NOW + 300, "quiet": NOW + 300}
        f.put("out.txt", "x", NOW + 300)
        ok("refused while the reseeded file is not back", switch(), 1)
        f.put("base.json", '{"ids": ["R12-A-x"]}', NOW + 300)
        ok("refused while it came back as the old round", switch(), 1)
        f.put("base.json", '{"ids": ["R13-A-x"]}', NOW + 300)
        ok("finished once each job is proven", (switch(), said[-1].split()[0]), (0, "SWITCHED"))
        ok("a second run moves nothing", [ln for ln in said if ln.startswith("MOVED")], [])
        f.passes["quiet"] = NOW + 50
        ok("a pass from before the switch proves nothing", switch(), 1)
    print(f"SELF-TEST {'FAIL ' + str(bad) if bad else 'PASS'}")
    return 1 if bad else 0
