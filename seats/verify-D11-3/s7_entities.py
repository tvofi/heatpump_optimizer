"""tests/entities.py whole, no time limit, over the check-only `jobs` tree and the `copies` tree of v2_workflows.py (its null: s6_entities.sh null, same tree).
Run from $HOME/audit-r13-D11-s7:  python3 s7_entities.py {jobs|copies}      Metric: FAIL rows beyond the null run's."""
import importlib.util, io, os, pathlib, re, subprocess, sys
tree = sys.argv[1]; src = (pathlib.Path(__file__).parent/"v2_workflows.py").read_text().split('{"nightly": nightly')[0]; sys.argv = ["x", "union", "tests"]; exec(src)
t = clone(tree); [empty_job(t, *j) for j in JOBS6] if tree == "jobs" else copies(t)
subprocess.run("git -c user.name=x -c user.email=x@x commit -qam edit", shell=True, cwd=t, check=True)
p = subprocess.run(["python3", "tests/entities.py"], cwd=t, env=ENV, stdin=subprocess.DEVNULL, capture_output=True, text=True); o = p.stdout + p.stderr
print(f"RESULT entities_rc_{tree}={p.returncode} count"); [print(l[:200]) for l in o.splitlines() if re.match(r" *FAIL", l)]; print("\n".join(o.splitlines()[-2:])[:300]); shutil.rmtree(B)
