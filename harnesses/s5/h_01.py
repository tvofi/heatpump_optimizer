#!/usr/bin/env python3
"""D5-s5-01 end to end. argv[1]: tree root (holds tools/audit/seat/mutant_run.py). Optional argv[2]: scratch dir.
Metric: per case, whether the tool's --list draws LINE_REVERT, the run's rc, and whether the reverted fix passes the test."""
import json, os, subprocess, sys, tempfile
from pathlib import Path
tool = Path(sys.argv[1]).resolve() / "tools/audit/seat/mutant_run.py"
scratch = sys.argv[2] if len(sys.argv) > 2 else None
CASES = {  # name: (base line block, head line block, changed line, weak test)
    "return_same_len": ('def f():\n    return "auto"\n', 'def f():\n    return "full"\n', 2, "assert mod.f() is not None"),
    "return_diff_len": ('def f():\n    return "auto"\n', 'def f():\n    return "manual"\n', 2, "assert mod.f() is not None"),
    "assign_same_len": ('KEY = "in"\n', 'KEY = "on"\n', 1, "assert mod.KEY"),
    "assign_diff_len": ('KEY = "in"\n', 'KEY = "off"\n', 1, "assert mod.KEY"),
    "guard_same_len": ('def f(s):\n    if s == "off":\n        return 0\n    return 1\n',
                       'def f(s):\n    if s == "low":\n        return 0\n    return 1\n', 2, "assert mod.f('low') == 0"),
    "call_arg_same_len": ('def f(d):\n    return d.get("kwh", 0)\n', 'def f(d):\n    return d.get("kw_", 0)\n', 2, "assert mod.f({}) == 0"),
    "return_same_len_strong_test": ('def f():\n    return "auto"\n', 'def f():\n    return "full"\n', 2, "assert mod.f() == 'full'"),
}


def sh(d, *a):
    return subprocess.run(a, cwd=d, capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))


for name, (base, head, ln, test) in CASES.items():
    d = tempfile.mkdtemp(dir=scratch)
    git = lambda *a: sh(d, "git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", *a)
    git("init", "-q")
    Path(d, "mod.py").write_text(base)
    Path(d, "t.py").write_text("import mod\n" + test + "\n")
    git("add", "-A"); git("commit", "-qm", "base")
    b = git("rev-parse", "HEAD").stdout.strip()
    Path(d, "mod.py").write_text(head)
    git("commit", "-qam", "fix")
    cli = (sys.executable, str(tool), "--root", d, "--diff", b + "...HEAD", "--cmd", sys.executable + " t.py")
    lst = sh(d, *cli, "--list")
    run = sh(d, *cli)
    probe = sh(d, *cli, "--probe", "--mutant", f"mod.py:{ln} LINE_REVERT")
    Path(d, "mod.py").write_text(base)
    reverted = sh(d, sys.executable, "t.py").returncode
    print(json.dumps({"case": name, "list_rc": lst.returncode, "list": lst.stdout.strip().split("\n") if lst.stdout.strip() else [],
                      "run_rc": run.returncode, "run_stdout": run.stdout.strip(), "probe_rc": probe.returncode,
                      "probe": (probe.stdout + probe.stderr).strip()[:160], "test_rc_on_reverted_fix": reverted}))
