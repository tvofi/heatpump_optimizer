"""Reviewer-built: do the survivors of swaps.py change behaviour? One scenario per reading, judged at the head and under each.
usage: swap_sim.py <clone>"""
import pathlib, subprocess, sys
src0 = (pathlib.Path(__file__).parent / "swaps.py").read_text()
R = pathlib.Path(sys.argv[1]).resolve(); p = R / "tests/structure.py"
sys.argv = ["swaps.py", str(R)]
__file__ = str(pathlib.Path(__file__).parent / "swaps.py")
exec(src0.split("M = N")[0])
at = "            # A gain main made, and one the pull request made, both land green.\n"
assert src.count(at) == 1
S = '''
            def say(what):
                rc, o = judge()
                print("RESULT  ", what, "| rc", rc, [l.strip() for l in o.splitlines()
                      if l.startswith(("FAIL", "  ok   " + key, "  gain " + key))], file=sys.stderr)
            det = lambda s: git("checkout", "-qf", "--detach", s)
            # A: S1 adds the row and shrinks it to 140; S2, cut from S1's tip, grows back to 150
            fresh("A"); det(r0); table(**{key: 150}); size("pr_side.py", 40); s1 = commit(); land(); det(s1)
            size("pr_side.py", 50); commit(); say("A stacked regrowth 140->150, PR head"); land(); say("A main after landing")
            # B/C: main drops and restores the row after the branch is cut; B the row was settled, C only landed
            for lab, rec in (("B settled", True), ("C landed", False)):
                fresh(lab[0]); main_is(row); det(row); cut = row
                if rec: table(recorded_at=row); cut = commit(); main_is(cut)
                table(**{key: None}); commit(); table(**{key: 150}); main_is(commit())
                det(cut); say(lab + ", restored on main later, no growth")
                size("pr_side.py", 90); commit(); say(lab + ", the same, growth 40")
            # D: a landing nobody can read, the repair arm; main grows after the cut / a side commit shrank
            def broken(name):
                fresh(name); det(row); main_is(row); text = g["BUDGET_FILE"].read_text()
                g["BUDGET_FILE"].write_text("{"); commit(); g["BUDGET_FILE"].write_text(text)
                size("pr_side.py", 40); m = commit(); main_is(m); return m
            m = broken("D1"); size("main_side.py", 110); main_is(commit()); det(m)
            table(recorded_at=m); size("pr_side.py", 50); commit(); say("D1 repair, own growth 10, main grew 10 later")
            m = broken("D2"); size("pr_side.py", 30); s1 = commit(); det(m); size("main_side.py", 100); land_from = s1
            det(s1); land(); det(s1); table(**{key: 140}, recorded_at=m); size("pr_side.py", 40); commit()
            say("D2 repair, stacked regrowth 130->140")
            # E: S1 lifts a landed row's number without growing; S2, cut from S1's tip, settles it there and grows
            fresh("E"); det(r0); table(**{key: 150}); commit(); l1 = land()
            table(**{key: 190}); s1 = commit(); say("E S1, number 150->190, no growth"); land(); det(s1)
            table(recorded_at=l1); size("pr_side.py", 90); commit(); say("E S2, growth 40, recorded_at = the landing")
            print("RESULT    E S2 number against its merge base:", json.loads(git("show", s1 + ":tests/structure_budgets.json"))[key], "->", table()[key], file=sys.stderr)
            raise SystemExit(0)
'''
SURV = ["control", "PR-local measured at line", "landing traced from line", "landed ancestor of line", "repair measured at line",
        "repair measured at upstream", "raise read against line's number", "main settled on upstream", "once settled on upstream", "once walk to upstream"]
try:
    for k in SURV:
        p.write_text(N[k].replace(at, S + at))
        r = subprocess.run([sys.executable, "-c", "import sys;sys.path.insert(0,'tests');import structure;structure.unsettled_row_self_check()"], cwd=R, capture_output=True, text=True)
        print("RESULT", k, flush=True); print(r.stderr.strip()[-4500:], flush=True)
finally:
    p.write_text(src)
