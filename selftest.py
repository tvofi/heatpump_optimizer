#!/usr/bin/env python3
"""selftest.py [repository]: pinfast.py against planted drivers with known answers, in a small repository of its own.

It borrows the real tests/mutation_table.py, closure.py and harness.py from `repository` (default: the current folder) and plants one
production file, five drivers and a remote. Nothing outside a temporary folder is written. Under a minute.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = "custom_components/heatpump_optimizer"
PROD = '''"""Planted."""
# a whole-line comment
import time


def named(x):
    if x > 3:
        return 3
    return x


def crashes(x):
    if x is None:
        return 0
    return x + 1


def nobody(x):
    if x == 987654:
        return "never asked"
    return x


def hangs(x):
    if x == 0:
        return 0
    while x == 5:
        time.sleep(1)
    return 1


def broken_only(x):
    if x == 77:
        return 78
    return x


def dear_only(x):
    if x == 55:
        return 56
    return x  # tail


def divides(x):
    return 1 / max(x, 0.5)


def reader_only(x):
    if x == 44:
        return 45
    return x
'''
HEAD = "import sys, os, time\nfrom pathlib import Path\nsys.path[:0] = ['tests', 'custom_components']\nfrom harness import Results\nimport heatpump_optimizer.m as m\n"
DRIVERS = {
    # name: (recorded seconds, body)
    "fast": (1, HEAD + "R = Results('fast')\nR.check('caps at three', m.named(9) == 3, 'got other')\nR.check('zero ends', m.hangs(0) == 0)\nm.nobody(1)\nsys.exit(R.close('CHECKS'))\n"),
    "crash": (2, HEAD + "R = Results('crash')\nm.crashes(None)\nR.check('went through', True)\nsys.exit(R.close('CHECKS'))\n"),
    "divide": (6, HEAD + "R = Results('divide')\nm.divides(0)\nR.check('went through', True)\nsys.exit(R.close('CHECKS'))\n"),
    "broken": (3, HEAD + "R = Results('broken')\nR.check('red before anything', False)\nR.check('b', m.broken_only(77) == 78)\nsys.exit(R.close('CHECKS'))\n"),
    "judge": (4, HEAD + "R = Results('judge')\nR.check('the file is as it was', 'null control' not in Path('" + PKG + "/m.py').read_text())\n"
                        "R.check('j', m.broken_only(77) == 78)\nsys.exit(R.close('CHECKS'))\n"),
    "dear": (200, HEAD + "R = Results('dear')\nR.check('fifty-five', m.dear_only(55) == 56)\nopen(os.environ['PLANT'] + '/dear-ended', 'a').write('x')\nsys.exit(R.close('CHECKS'))\n"),
    "typing_ruler": (1, "import sys\nfrom pathlib import Path\nsys.path[:0] = ['tests']\nfrom harness import Results\nR = Results('ruler')\nT = Path('" + PKG + "/m.py').read_text()\n"
                        "R.check('reads fifty-five', 'x == 55' in T)\nR.check('reads the return', '# tail' in T)\nsys.exit(R.close('CHECKS'))\n"),
    "structure": (5, "import sys\nfrom pathlib import Path\nsys.path[:0] = ['tests']\nfrom harness import Results\nR = Results('reader')\n"
                     "R.check('reads forty-four', 'x == 44' in Path('" + PKG + "/m.py').read_text())\nsys.exit(R.close('CHECKS'))\n"),
}


def main() -> int:
    src = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    bad = 0

    def check(name, ok, more=""):
        nonlocal bad
        bad += not ok
        print("PASS" if ok else "FAIL", name, "" if ok else str(more)[-2500:], flush=True)
    d = Path(tempfile.mkdtemp(prefix="pinfast-test-")).resolve()
    try:
        w = d / "work"

        def g(*a, cwd=w):
            return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()
        (w / PKG).mkdir(parents=True)
        (w / "tests/hastub").mkdir(parents=True)
        (w / "tests/mutation_ledger/killed_by").mkdir(parents=True)
        (w / "tests/mutation_ledger/killed_by/.keep").write_text("")
        for f in list((src / "tests").glob("closure*.py")) + [src / "tests/mutation_table.py", src / "tests/harness.py"]:
            shutil.copy(f, w / "tests" / f.name)
        shutil.copytree(src / "tests/hastub", w / "tests/hastub", dirs_exist_ok=True)
        (w / PKG / "__init__.py").write_text("")
        (w / PKG / "translations").mkdir()
        for x in ("en", "xx"):
            (w / PKG / f"translations/{x}.json").write_text("{}")
        (w / PKG / "m.py").write_text(PROD)
        (w / "tests/requirements-ci.txt").write_text("")
        (w / "tests/mutation_budgets.json").write_text('{"max_unpinned_sites": 99}\n')
        for n, (_, body) in DRIVERS.items():
            (w / f"tests/{n}.py").write_text(body)
        (w / "tests/closures.json").write_text(json.dumps({"closures": {f"tests/{n}.py": [f"{PKG}/m.py"] for n in DRIVERS}, "inert_reads": {}}))
        subprocess.run(["git", "init", "-q", "--bare", str(d / "origin.git")], check=True)
        g("init", "-q", "-b", "main")
        g("add", "-A")
        g("commit", "-qm", "one")
        g("remote", "add", "origin", str(d / "origin.git"))
        g("push", "-q", "origin", "main", "main:refs/heads/handoff/x")
        head = g("rev-parse", "HEAD")
        t = time.monotonic()
        first = subprocess.run([sys.executable, "tests/fast.py"], cwd=w, capture_output=True, text=True, env={**os.environ, "PYTHONPATH": "tests/hastub"})
        check("the planted driver runs here at all", first.returncode == 0, first.stdout + first.stderr)
        limit = max(8.0, 20 * (time.monotonic() - t))   # a busy machine must not turn a planted run into a time limit
        # the site list is planted: discover() needs the real repository's scoped gate
        (d / "drive.py").write_text(f'''
import sys, os, json
sys.path.insert(0, {str(HERE)!r})
import pinfast as p
SECS = {({f"tests/{n}.py": s for n, (s, _) in DRIVERS.items()})!r}
WANT = json.loads(os.environ["WANT"])
def discover(a):
    m = p.mt
    m.recorded_seconds = lambda: dict(SECS)
    inv = m.inventory()
    pool = [dict(s, drivers=sorted(SECS)) for s in inv if any(s["anchor"].split(":")[1].startswith(x) for x in WANT)]
    if a.harmless:
        n = m.null_for(pool)
        pool.append(dict(n, anchor="HARMLESS", drivers=sorted(SECS)))
    return pool, pool, inv, a.head, m.load_budgets()
p.discover = discover
p.Box.limit = lambda self, s: {limit!r}
if os.environ.get("SPARE"):   # an unchanged run nothing needs, still going when the last site is killed
    was = p.Box.order
    p.Box.limit = lambda self, s: 600.0
    p.Box.order = lambda self, x: (was(self, x), self.ask("tests/slow.py"))[0]
sys.exit(p.main())
''')

        def go(ref, want, *more):
            r = subprocess.run([sys.executable, str(d / "drive.py"), "run", "--ref", f"ciproxy/{ref}", "--head", head, "--from", "refs/heads/handoff/x", "--workers", "3", "--tick", "0.5", *more],
                               cwd=w, capture_output=True, text=True, timeout=900, env={**os.environ, "WANT": json.dumps(want), "PLANT": str(d)})
            show = lambda f: subprocess.run(["git", "show", f"ciproxy/{ref}:{f}"], cwd=d / "origin.git", capture_output=True, text=True).stdout  # noqa: E731
            return r, show
        r, show = go("all", ["named GUARD_OFF", "crashes GUARD_OFF", "nobody GUARD_OFF", "hangs GUARD_OFF", "broken_only GUARD_OFF", "dear_only GUARD_OFF", "reader_only GUARD_OFF", "divides CLAMP_DROP"], "--harmless")
        res, runlog = show("RESULT.md"), show("pinfast/run.log")
        more = res + runlog + r.stderr[-1500:]
        pins = json.loads(show("pinfast/pins.json") or "{}")
        by = {k.split(":")[1].split()[0]: v for k, v in pins.items()}
        check("a failed check by name is a kill, by the cheap driver", by.get("named", {}).get("killed_by") == "tests/fast.py", more)
        check("its record is the table's own sentence", by.get("named", {}).get("reason") ==
              "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/fast.py from rc=0 failed=0 to rc=1 failed=1.", by.get("named"))
        check("a run that only crashes is no kill", "crashes" not in by and "crash only" in runlog, more)
        d_ = by.get("divides", {})
        check("an uncaught error at the mutated line itself is a kill, and the record says so", d_.get("killed_by") == "tests/divide.py" and d_.get("reason", "").endswith("the run ended in ZeroDivisionError at the mutated line.")
              and "divides" in show("pinfast/at-the-line.txt") and len(show("pinfast/at-the-line.txt").splitlines()) == 1, str(d_) + more)
        check("a site no driver notices survives, after every driver ran", "nobody" not in by and "nobody" in show("pinfast/open.json"), more)
        check("a driver whose unchanged run is red kills nothing", "UNCHANGED RUN RED tests/broken.py" in res and all(v["killed_by"] != "tests/broken.py" for v in by.values()), more)
        check("a driver that notices the harmless comment kills nothing", "HARMLESS COMMENT NOT LET THROUGH tests/judge.py: killed" in res and all(v["killed_by"] != "tests/judge.py" for v in by.values()), more)
        check("only a driver outside the traced ones notices: still found", by.get("reader_only", {}).get("killed_by") == "tests/structure.py", more)
        dear = by.get("dear_only", {})
        check("the dear driver is ended at its first failed check, and the record says so", dear.get("killed_by") == "tests/dear.py" and "at which the run was ended" in dear.get("reason", ""), dear)
        check("a harmless edit driven as a site is not killed", "HARMLESS" not in pins and "NULL_COMMENT" in show("pinfast/open.json"), more)
        check("with sites open the verdict is no PASS", not res.rstrip().endswith("VERDICT: PASS") and r.returncode != 0, res)
        rows = subprocess.run(["git", "diff", "--name-only", head, "ciproxy/all", "--", "tests"], cwd=d / "origin.git", capture_output=True, text=True).stdout.split()
        check("the published commit holds one ledger row a pin, on the tested head", len(rows) == len(pins) and all(x.startswith("tests/mutation_ledger/killed_by/m.py/") for x in rows), rows)
        a, b = (json.loads(show(rows[0])) if rows else {}), None
        b = pins.get(a.get("anchor"))
        check("a row is its entry plus its anchor", b and {**b, "anchor": a["anchor"]} == a, a)
        (w / "tests/slow.py").write_text("import time\ntime.sleep(500)\n")
        g("add", "-A")
        g("commit", "-qm", "slow")
        head = g("rev-parse", "HEAD")
        g("push", "-q", "origin", "HEAD:refs/heads/handoff/x")
        os.environ["SPARE"], t = "1", time.monotonic()
        r, show = go("spare", ["named GUARD_OFF"])
        del os.environ["SPARE"]
        check("the box ends when the last site is killed, and an unchanged run ended for that is not called red", time.monotonic() - t < 400 and r.returncode == 0
              and "slow" not in show("RESULT.md") and show("RESULT.md").rstrip().endswith("VERDICT: PASS"), show("RESULT.md") + show("pinfast/run.log") + r.stderr[-800:])
        r, show = go("order", ["dear_only GUARD_OFF", "dear_only RETURN_DEL"])
        kinds = {(k.split()[1], v["old"].strip()): v["killed_by"] for k, v in json.loads(show("pinfast/pins.json") or "{}").items()}
        check("noticed by a cheap source reader and by a dear script that runs the code: the pin is the dear one's",
              kinds.get(("GUARD_OFF", "if x == 55:")) == "tests/dear.py", str(kinds) + show("pinfast/run.log"))
        check("a removed return is the type check's, before the dear script", kinds.get(("RETURN_DEL", "return x  # tail")) == "tests/typing_ruler.py", str(kinds) + show("pinfast/run.log"))
        (d / "first.json").write_text(json.dumps({next(k for k in pins if "dear_only" in k): "tests/typing_ruler.py", next(k for k in pins if "named" in k): "tests/crash.py"}))
        r, show = go("first", ["dear_only GUARD_OFF", "named GUARD_OFF"], "--first", str(d / "first.json"), "--workers", "1")   # one worker: with more, another script's sound kill can overtake the known one
        got = {k.split(":")[1].split()[0]: v["killed_by"] for k, v in json.loads(show("pinfast/pins.json") or "{}").items()}
        check("--first: the killer known from an earlier head is tried first; one that no longer kills costs only its run", got == {"dear_only": "tests/typing_ruler.py", "named": "tests/fast.py"}
              and '"tests/crash.py"' in show("pinfast/runs.jsonl"), str(got) + show("pinfast/run.log") + r.stderr[-800:])
        # without the two untrustworthy drivers: a real survivor, a time limit, and the whole shard green
        for n in ("broken", "judge"):
            del DRIVERS[n]
        t = (d / "drive.py").read_text().splitlines()
        (d / "drive.py").write_text("\n".join(f"SECS = {({f'tests/{n}.py': s for n, (s, _) in DRIVERS.items()})!r}" if x.startswith("SECS = ") else x for x in t))
        r, show = go("fast", ["named GUARD_OFF", "dear_only GUARD_OFF", "nobody GUARD_OFF"], "--fast")
        got = {k.split(":")[1].split()[0]: v["killed_by"] for k, v in json.loads(show("pinfast/pins.json") or "{}").items()}
        ran = [json.loads(x) for x in show("pinfast/runs.jsonl").splitlines()]
        check("--fast: what a fast script kills is pinned, no long script runs, and the rest is open, not a survivor",
              set(got) == {"named"} and not any(x["driver"] == "tests/dear.py" for x in ran) and "VERDICT: INCOMPLETE" in show("RESULT.md") and "2 open" in show("RESULT.md")
              and "0 survived" in show("RESULT.md"), show("RESULT.md") + show("pinfast/run.log"))
        r, show = go("second", ["dear_only GUARD_OFF", "nobody GUARD_OFF"], "--after", "ciproxy/fast")
        got = {k.split(":")[1].split()[0]: v["killed_by"] for k, v in json.loads(show("pinfast/pins.json") or "{}").items()}
        again = {(x["site"], x["driver"]) for x in ran} & {(json.loads(x)["site"], json.loads(x)["driver"]) for x in show("pinfast/runs.jsonl").splitlines()}
        check("--after: the long script finds its site, no run of the first stage is made again, and what nothing notices is a survivor",
              got == {"dear_only": "tests/dear.py"} and ran and not again and "1 survived" in show("RESULT.md") and "VERDICT: FAIL" in show("RESULT.md"),
              f"{again} " + show("RESULT.md") + show("pinfast/run.log"))
        r, show = go("without", ["nobody GUARD_OFF"], "--without", "tests/dear.py")
        check("--without: the script is not run and its sites are open, never survivors",
              "0 survived" in show("RESULT.md") and "1 open" in show("RESULT.md") and "tests/dear.py" not in show("pinfast/runs.jsonl") and "VERDICT: INCOMPLETE" in show("RESULT.md"),
              show("RESULT.md") + show("pinfast/run.log"))
        r, show = go("live", ["nobody GUARD_OFF", "crashes GUARD_OFF"])
        check("a survivor is named and the verdict is FAIL", "SURVIVORS" in show("RESULT.md") and "m.py:19 GUARD_OFF" in show("pinfast/survivors.txt") and show("RESULT.md").rstrip().endswith("VERDICT: FAIL"), show("RESULT.md") + r.stderr[-800:])
        check("a site that only crashes is listed so, with the table's own verdict beside it", "CRASH ONLY" in show("RESULT.md") and "table's own verdict: killed by tests/crash.py" in show("RESULT.md") and "m.py:13" not in show("pinfast/survivors.txt"), show("RESULT.md"))
        r, show = go("good", ["named GUARD_OFF"])
        check("all killed: PASS", r.returncode == 0 and show("RESULT.md").rstrip().endswith("VERDICT: PASS"), show("RESULT.md") + r.stderr[-800:])
        r, show2 = go("good", ["named GUARD_OFF", "dear_only GUARD_OFF"])
        check("a second start on the same ref keeps the first one's pin and unchanged runs, and adds the rest", len(json.loads(show2("pinfast/pins.json") or "{}")) == 2 and "resumed: 1 pinned" in show2("pinfast/run.log") and "unchanged tests/fast.py: rc" not in show2("pinfast/run.log"), show2("RESULT.md") + show2("pinfast/run.log"))
        r, show = go("live", ["nobody GUARD_OFF", "crashes GUARD_OFF"])
        check("a second start keeps what passed: the survivor stands without a new run", show("pinfast/runs.jsonl").strip() == "" and "nobody" in show("pinfast/open.json") and show("RESULT.md").rstrip().endswith("VERDICT: FAIL"), show("RESULT.md") + show("pinfast/run.log"))
        r, show = go("bases", ["named GUARD_OFF"], "--bases")
        check("--bases makes the unchanged and harmless runs and pins nothing", show("RESULT.md").rstrip().endswith("VERDICT: PASS") and show("pinfast/pins.json").strip() == "{}"
              and json.loads(show("pinfast/unchanged/dear.py.json") or "{}").get("harmless") == "LIVES", show("RESULT.md") + show("pinfast/run.log"))
        r, show = go("warm1", ["dear_only GUARD_OFF"], "--warm", "ciproxy/bases")
        check("a kill under a borrowed unchanged run waits for this box's own when no other run here passed that check",
              "own unchanged run is needed" in show("pinfast/run.log") and "unchanged tests/dear.py: rc=0" in show("pinfast/run.log") and len(json.loads(show("pinfast/pins.json"))) == 1,
              show("RESULT.md") + show("pinfast/run.log"))
        r, show = go("warm2", ["dear_only GUARD_OFF", "named GUARD_OFF"], "--warm", "ciproxy/bases")
        check("borrowed: no traced run is made again, and both sites are pinned", "traced" not in show("pinfast/run.log").replace("traced first", "").replace("timed or traced", "") and len(json.loads(show("pinfast/pins.json"))) == 2,
              show("RESULT.md") + show("pinfast/run.log"))
        (w / PKG / "m.py").write_text(PROD.replace("    if x == 0:\n        return 0\n    while x == 5:", "    if x == 0:\n        return 0\n    while x == 0:"))
        g("commit", "-qam", "hang")
        head = g("rev-parse", "HEAD")
        g("push", "-q", "origin", "HEAD:refs/heads/handoff/x")
        r, show = go("hang", ["hangs GUARD_OFF"])
        check("a run that hits its limit is no kill and no survivor", show("pinfast/pins.json").strip() == "{}" and "TIMED OUT" in show("RESULT.md") and show("RESULT.md").rstrip().endswith("VERDICT: INCOMPLETE"), show("RESULT.md") + r.stderr[-800:])
        left = g("worktree", "list").splitlines()
        check("no working copy is left behind", len(left) == 1, left)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    print("SELF-TEST", "FAIL" if bad else "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
