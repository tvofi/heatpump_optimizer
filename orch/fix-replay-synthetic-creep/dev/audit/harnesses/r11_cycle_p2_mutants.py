#!/usr/bin/env python3
"""R11-SEAM-cycle-reporting-p2: the targeted mutation proof of carries 2, 3, 5 and 6.

Each edit in ``MUTANTS`` is applied alone to a fresh ``git archive HEAD`` copy of
the tree. The drivers then run in that copy: ``tests/debug_collect.py`` and the
gate checks of ``tools/replay/debug_ingest.py``, ``debug_replay.py`` and
``dbg_bundle_gen.py``. One line per mutant names the checks that failed; the
unedited copy runs first as the null and must fail none. A driver that exits
non-zero with no failing check is reported as a crash, never as a pass. An
edit whose text is not in the tree exactly once raises.

    python3 dev/audit/harnesses/r11_cycle_p2_mutants.py

``GENERATOR`` holds three statements of ``tools/replay/dbg_bundle_gen.py``'s bundle
builder, which no gate check runs. Their driver generates a one-day bundle in the
copy and ingests it (``debug_ingest.py --bundle``); a non-zero exit of either is
the kill. Its null runs first too.

Exit 0 when the null is clean and every mutant fails at least one check.
"""
from __future__ import annotations

import contextlib
import io
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(__file__)
D = "custom_components/heatpump_optimizer/"
MUTANTS = [
 ("hook reads None", D+"debugger.py", "arbiter_cells(pump_arbiter.state_for(coordinator).last_pass)", "arbiter_cells(None)"),
 ("view drops map_rows", D+"draw_range.py", '    if "map_rows" in stored:\n', '    if False:\n'),
 ("view drops window_rows", D+"draw_range.py", '    if stored["samples"]:\n', '    if False:\n'),
 ("_fits reads the constant cap", D+"debugger.py", "    return download_bytes(bundle) + DOWNLOAD_HEADROOM_BYTES <= limit\n", "    return download_bytes(bundle) + DOWNLOAD_HEADROOM_BYTES <= INLINE_CAP_BYTES\n"),
 ("async_bundle drops the limit", D+"debugger.py", "fit_download, bundle, attempt, end, start, limit)", "fit_download, bundle, attempt, end, start)"),
 ("rest_bytes measures nothing", D+"debugger.py", "    return frame(sections) - frame({})\n", "    return 0\n"),
 ("rest_bytes measured at top level", D+"debugger.py", 'json.dumps({"data": {**rest, "debug": None}}, indent=2, default=_wire)', 'json.dumps({**rest, "debug": None}, indent=2, default=_wire)'),
 ("diagnostics judges with the constant cap", D+"diagnostics.py", 'f"{DOMAIN}_{entry.entry_id}_debug", limit,', 'f"{DOMAIN}_{entry.entry_id}_debug",'),
 ("diagnostics measures nothing", D+"diagnostics.py", "limit = debugger.INLINE_CAP_BYTES - debugger.rest_bytes(sections)", "limit = debugger.INLINE_CAP_BYTES"),
 ("sweep level kept whatever its minutes", "tools/replay/debug_ingest.py", "if read and cells[2] >= SEGMENT_STEADY_MIN:", "if read:"),
 ("sweep fit weighs by presence", "tools/replay/debug_ingest.py", "    gain = sum(w * (x - mx) * (y - my) for x, y, w in points) / sxx\n", "    gain = sum((x - mx) * (y - my) for x, y, w in points) / sum((x - mx) ** 2 for x, y, w in points)\n"),
]
GENERATOR = [
    ("the generator's cycle row is never built", "        row = {\n            \"t\": dt_util.now().isoformat(),",
     "        row = None\n        _ = {\n            \"t\": dt_util.now().isoformat(),"),
    ("the generator builds no trace", "    trace = trace_blocks(fixture)\n", "    pass\n"),
    ("the generator emits an empty trace", "    trace = trace_blocks(fixture)\n", "    trace = []\n"),
]


def generates(tree: str) -> list[str]:
    """Generate a one-day bundle in ``tree`` and ingest it: the failing step, if any."""
    env = dict(os.environ, PYTHONPATH="tests/hastub:tests")
    with tempfile.TemporaryDirectory() as out:
        for step in (["tools/replay/dbg_bundle_gen.py", "--days", "1", "--out", out],
                     ["tools/replay/debug_ingest.py", "--bundle", str(Path(out) / "bundle.json")]):
            done = subprocess.run([sys.executable, *step], cwd=tree, capture_output=True,
                                  text=True, env=env)
            if done.returncode:
                tail = (done.stderr.strip().splitlines() or done.stdout.strip().splitlines() or ["?"])[-1]
                return [f"{step[0]} exits {done.returncode}: {tail}"]
    return []


def drive() -> int:
    """Run in a tree's root: print ``FAILNAME <check>`` per failing check."""
    env = dict(os.environ, PYTHONPATH="tests/hastub")
    run = subprocess.run([sys.executable, "tests/debug_collect.py"], capture_output=True,
                         text=True, env=env)
    bad = [m for m in re.findall(r"^  FAIL (.*)$", run.stdout, re.M) if not m.startswith("a16:")]
    if run.returncode and not bad:
        bad = ["CRASH tests/debug_collect.py: " + (run.stderr.strip().splitlines() or ["?"])[-1]]
    for path in ("tests/hastub", "tests", "custom_components", "tools/replay"):
        sys.path.insert(0, path)
    import dbg_bundle_gen
    import debug_ingest
    import debug_replay
    for mod in (debug_ingest, debug_replay, dbg_bundle_gen):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            rows = mod.gate_checks()
        bad += [name for name, ok, _note in rows if not ok]
    for name in bad:
        print("FAILNAME", name)
    return 1 if bad else 0


def failing(tree: str) -> list[str]:
    out = subprocess.run([sys.executable, str(Path(tree) / Path(__file__).relative_to(ROOT)),
                          "--drive"], cwd=tree, capture_output=True, text=True)
    names = re.findall(r"^FAILNAME (.*)$", out.stdout, re.M)
    if out.returncode and not names:
        names = ["CRASH the driver: " + (out.stderr.strip().splitlines() or ["?"])[-1]]
    return names


def main() -> int:
    survived = 0
    with tempfile.TemporaryDirectory() as tree:
        archive = subprocess.run(["git", "-C", str(ROOT), "archive", "HEAD"], capture_output=True,
                                 check=True).stdout
        subprocess.run(["tar", "-x", "-C", tree], input=archive, check=True)
        null = failing(tree)
        print(f"RESULT null failing={len(null)} unit=count")
        for label, path, old, new in MUTANTS:
            target = Path(tree) / path
            text = target.read_text(encoding="utf-8")
            if text.count(old) != 1:
                raise SystemExit(f"{label}: the mutated text is in {path} {text.count(old)} times")
            target.write_text(text.replace(old, new), encoding="utf-8")
            names = failing(tree)
            target.write_text(text, encoding="utf-8")
            survived += not names
            print(f"RESULT mutant={label!r} failing={len(names)} unit=count")
            for name in names:
                print(f"    {name[:140]}")
        null_gen = generates(tree)
        print(f"RESULT generator_null failing={len(null_gen)} unit=count")
        target = Path(tree) / "tools/replay/dbg_bundle_gen.py"
        text = target.read_text(encoding="utf-8")
        for label, old, new in GENERATOR:
            if text.count(old) != 1:
                raise SystemExit(f"{label}: the mutated text is there {text.count(old)} times")
            target.write_text(text.replace(old, new), encoding="utf-8")
            names = generates(tree)
            target.write_text(text, encoding="utf-8")
            survived += not names
            print(f"RESULT mutant={label!r} failing={len(names)} unit=count")
            for name in names:
                print(f"    {name[:140]}")
    total = len(MUTANTS) + len(GENERATOR)
    print(f"RESULT mutants={total} survived={survived} unit=count")
    return 1 if null or null_gen or survived else 0


if __name__ == "__main__":
    sys.exit(drive() if sys.argv[1:] == ["--drive"] else main())
