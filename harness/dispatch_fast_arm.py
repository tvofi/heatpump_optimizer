"""The closures job's fast arm on a workflow_dispatch, run as written, with git and python stubbed to say `skip`. usage: dispatch_fast_arm.py <tree>..."""
import os, subprocess, sys, tempfile, yaml
from pathlib import Path
for w in sys.argv[1:]:
    run = next(s for s in yaml.safe_load((Path(w)/".github/workflows/tests.yml").read_text())["jobs"]["closures"]["steps"] if str(s.get("name")).startswith("Fast arm"))["run"]
    for ev, sub in (("workflow_dispatch", ""), ("pull_request", "a"*40)):
        t = run.replace("${{ github.event_name }}", ev)
        import re; t = re.sub(r"\$\{\{[^}]*\}\}", sub or "skip", t)
        with tempfile.TemporaryDirectory() as d:
            for n, b in (("git", "echo " + "b"*40), ("python", 'mkdir -p "$RUNNER_TEMP/affected"; echo skip > "$RUNNER_TEMP/affected/affected.case"')):
                p = Path(d)/n; p.write_text("#!/bin/sh\n"+b+"\n"); p.chmod(0o755)
            env = {k: v for k, v in os.environ.items() if k not in ("HEAD","BASE")}
            r = subprocess.run(["bash","-e","-c",t], env={**env,"PATH":d+":"+env["PATH"],"RUNNER_TEMP":d}, capture_output=True, text=True)
            print(Path(w).name, ev, "rc", r.returncode, r.stderr.strip().split(": ",1)[-1][:80])
