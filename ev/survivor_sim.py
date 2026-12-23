"""Reviewer-built: do the mutants that survive the self-check change behaviour?
S1 adds a row at 150 and lands. S2 is cut from S1's tip (a side commit), grows by 40, writes 190 and recorded_at = S1's tip.
usage: survivor_sim.py <clone>"""
import pathlib, subprocess, sys
R = pathlib.Path(sys.argv[1]).resolve(); p = R / "tests/structure.py"; src = p.read_text()
at = "            # A gain main made, and one the pull request made, both land green.\n"
assert src.count(at) == 1
S = '''
            def say(what):
                rc, o = judge()
                print("RESULT  ", what, "| rc", rc, [l.strip() for l in o.splitlines()
                      if l.startswith(("FAIL", "  ok   " + key, "  gain " + key))], file=sys.stderr)
            fresh("sv")
            git("checkout", "-qf", "--detach", r0); table(**{key: 150}); s1 = commit(); land()
            git("checkout", "-qf", "--detach", s1)
            size("pr_side.py", 90); table(**{key: 190}, recorded_at=s1); commit(); say("stacked raise, PR head")
            land(); say("stacked raise, main after landing")
            # S1 merged main after a re-record there, so its first-parent line misses that re-record
            fresh("sv2")
            table(recorded_at=row); main_is(commit()); m = git("rev-parse", "HEAD")
            git("checkout", "-qf", "--detach", r0); (g["REPO_ROOT"] / "README").write_text("a"); commit()
            merge(m, json.loads(git("show", m + ":tests/structure_budgets.json"))); s = commit(); land()
            git("checkout", "-qf", "--detach", s); size("pr_side.py", 90); commit(); say("base merged main, growth 40")
            size("pr_side.py", 50); commit(); say("base merged main, no growth")
            raise SystemExit(0)
'''
b = "settled_rows(recorded, line)"; c = "settled_rows(main_recorded, line)"
try:
    for name, t in (("head", src), ("branch settled on base", src.replace(b, b.replace("line", "base"))),
                    ("main settled on base", src.replace(c, c.replace("line", "base")))):
        p.write_text(t.replace(at, S + at))
        r = subprocess.run([sys.executable, "-c", "import sys;sys.path.insert(0,'tests');import structure;structure.unsettled_row_self_check()"], cwd=R, capture_output=True, text=True)
        print("RESULT", name); print(r.stderr.strip()[-2500:])
finally:
    p.write_text(src)
