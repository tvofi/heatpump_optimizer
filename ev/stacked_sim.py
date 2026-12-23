"""Reviewer-built. A branch cut from the tip of a landed branch that added a row (its merge base is a side commit),
and loosening attempts through such a branch. Main measures 150 throughout.
usage: stacked_sim.py <clone>   (runs a scratch copy of tests/structure.py)"""
import pathlib, subprocess, sys
R = pathlib.Path(sys.argv[1]).resolve(); p = R / "tests/structure.py"; src = p.read_text()
at = "            # A gain main made, and one the pull request made, both land green.\n"
assert src.count(at) == 1
S = '''
            def say(what):
                rc, o = judge()
                print("RESULT", what, "| rc", rc, [l.strip() for l in o.splitlines()
                      if l.startswith(("FAIL", "  ok   " + key, "  gain " + key))], file=sys.stderr)
            for label, excess in (("gain", 40), ("flat", 50), ("growth", 90)):
                for rerecord in (True, False):
                    fresh(f"stk-{label}-{rerecord}")
                    git("checkout", "-qf", "--detach", r0); table(**{key: 150})
                    s1 = commit(); l1 = land()
                    git("checkout", "-qf", "--detach", s1)
                    size("pr_side.py", excess); (g["REPO_ROOT"] / "README").write_text("s2"); commit()
                    if rerecord:
                        rc = judge(record_budgets)[0]; commit()
                        print("RESULT", label, "--record rc", rc, "row", table().get(key), "recorded_at is",
                              {r0: "r0", s1: "S1 tip", l1: "L1"}.get(table()["recorded_at"]), file=sys.stderr)
                    say(f"{label} rerecord={rerecord}: stacked PR head")
                    land(); say(f"{label} rerecord={rerecord}: main after landing")
                    rc = judge(record_budgets)[0]; commit(); print("RESULT   repair --record rc", rc, "row", table().get(key), file=sys.stderr)
                    say(f"{label} rerecord={rerecord}: after repair")
            # loosening through a side commit that already contains the landing
            fresh("stk-contains")
            git("checkout", "-qf", "--detach", r0); table(**{key: 190}); commit(); l1 = land()
            (g["REPO_ROOT"] / "README").write_text("side"); x = commit(); (g["REPO_ROOT"] / "README").write_text("side2"); commit(); land()
            table(recorded_at=x); commit(); say("recorded_at = merged side commit that contains the landing, number 190")
            table(**{key: 180}); commit(); say("the same, number lowered to 180")
'''
try:
    p.write_text(src.replace(at, S + at))
    r = subprocess.run([sys.executable, "-c", "import sys;sys.path.insert(0,'tests');import structure;c=structure.unsettled_row_self_check();print('RESULT self-check',len(c),'checks, failed:',[n for n,o in c if not o])"], cwd=R, capture_output=True, text=True)
    print((r.stderr.strip() + "\n" + r.stdout.strip())[-9000:])
finally:
    p.write_text(src)
