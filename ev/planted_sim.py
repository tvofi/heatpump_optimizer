"""Reviewer-built: a NEW row whose recorded_at names a commit main reached through a side branch.
PR 1 carries commit X (row present) and drops the row again, so main's table never changes.
PR 2 adds the row at 190 where main measures 150, with recorded_at=X. PR 3 grows the tree by 40.
Controls: recorded_at=r0 (what --record writes: a main commit without the row); X on PR 2's own branch.
r0's own rc is printed because this repository measures the row before any table carries it.
usage: planted_sim.py <clone> [fix]   (runs a scratch copy of tests/structure.py; `fix` also applies FIX)"""
import pathlib, subprocess, sys
R = pathlib.Path(sys.argv[1]).resolve(); p = R / "tests/structure.py"; src = p.read_text()
at = "            # A gain main made, and one the pull request made, both land green.\n"
assert src.count(at) == 1
FIX = ("            if rerecorded:\n                refused",
       "            if key in (settled or ()) and budgets[key] > cap:\n                refused")
S = '''
            real = list(checks)
            for label in ("planted X", "control r0", "control own-branch X"):
                fresh("sim-" + label.replace(" ", "-"))
                git("checkout", "-qf", "--detach", r0); rc0, _ = judge()
                table(**{key: 150}); X = commit()
                table(**{key: None}); (g["REPO_ROOT"] / "README").write_text("pr1"); commit()
                rc1, _ = judge()
                if "own" not in label: land()
                table(**{key: 190}, recorded_at=r0 if "r0" in label else X); commit()
                pick = lambda o: [l.strip() for l in o.splitlines() if l.startswith(("FAIL", "  ok   " + key, "  gain " + key))]
                rc2, o2 = judge()
                print("RESULT", label, "| r0 rc", rc0, "PR1 rc", rc1, "| PR2 rc", rc2, pick(o2), file=sys.stderr)
                if "own" in label: continue
                land(); size("pr_side.py", 90); commit()
                rc3, o3 = judge()
                print("RESULT", label, "| PR3 (+40) rc", rc3, pick(o3), file=sys.stderr)
'''
try:
    t = src.replace(at, S + at)
    if "fix" in sys.argv[2:]:
        assert t.count(FIX[0]) == 1; t = t.replace(*FIX)
    p.write_text(t)
    r = subprocess.run([sys.executable, "-c", "import sys;sys.path.insert(0,'tests');import structure;c=structure.unsettled_row_self_check();print('RESULT self-check',len(c),'checks, failed:',[n for n,o in c if not o])"], cwd=R, capture_output=True, text=True)
    print((r.stderr.strip() + "\n" + r.stdout.strip())[-4000:])
finally:
    p.write_text(src)
