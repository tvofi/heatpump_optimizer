"""Run roster_lint.py and print the finding's count: live rosters the default run does not name.
usage: roster.py before|after   (GITREPO env: a git repository holding the ref; full output in $HOME/work)"""
import os, re, subprocess, sys
p = subprocess.run(["python3", "dev/audit/rounds/round13/D5/s10/roster_lint.py", "--repo", os.environ.get("GITREPO", "/home/user/heatpump_optimizer"),
                    "--ref", "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"], capture_output=True, text=True)
open(os.path.expanduser(f"~/work/D5-s10-03-{sys.argv[1]}.out"), "w").write(p.stdout + p.stderr)
sys.stdout.write(p.stdout); sys.stderr.write(p.stderr)
r = dict(re.findall(r"RESULT (\w+)=(\S+)", p.stdout))
named = "default_run_names" if sys.argv[1] == "before" else "named_after"
if named in r:
    print(f"RESULT unnamed_rosters={int(r['live_rosters']) - int(r[named])} files")
sys.exit(p.returncode)
