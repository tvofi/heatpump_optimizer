#!/usr/bin/env python3
"""LOCAL OVERLAY O1 (R11-TRAIN-THROUGHPUT, design 5c5df3bc, approved 43e259597e).
NOT the tracked postmerge.py: installed over it in the train's worktree only.

Exactly `<PR> --repo R --state-dir D`: spool a record to $S/postmerge.spool/,
log the PR in spooled.txt, spawn the drainer fully detached, exit 0 at once.
Any other argv, or any spool error: exec the real postmerge (pm-wt) in place,
synchronously, with --state-dir rewritten to $S. Stdlib only: no seat import.
"""
import json
import os
import re
import subprocess
import sys
import time

S = "/Users/timmalmstrom/hpo-orch/r10s6"
O = S + "/overlay/train-throughput"
PM = O + "/pm-wt"
REAL = PM + "/tools/audit/seat/postmerge.py"
DRAIN = os.environ.get("HPO_O1_DRAINER", O + "/postmerge_drain.py")  # the acceptance check stubs it
SPOOL = os.environ.get("HPO_O1_SPOOL", S + "/postmerge.spool")
LOG = os.environ.get("HPO_O1_LOG", S + "/postmerge.drain.log")
SPOOLED = os.environ.get("HPO_O1_SPOOLED", O + "/spooled.txt")


def real(argv):
    a = list(argv)
    if "--state-dir" in a:
        i = a.index("--state-dir")
        if i + 1 < len(a):
            a[i + 1] = S
    sys.stdout.flush()
    os.execv(sys.executable, [sys.executable, "-I", REAL, *a])


def main(argv):
    if not (len(argv) == 5 and re.fullmatch(r"[1-9][0-9]*", argv[0])
            and argv[1] == "--repo" and argv[3] == "--state-dir"):
        real(argv)
    pr, repo = int(argv[0]), argv[2]
    utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    try:
        os.makedirs(SPOOL, exist_ok=True)
        path = os.path.join(SPOOL, f"{time.time_ns()}-{pr}.json")
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump({"v": 1, "pr": pr, "repo": repo, "spooled_at": utc}, f)
        with open(SPOOLED, "a") as f:
            f.write(f"{utc} #{pr} {os.path.basename(path)}\n")
        log = open(LOG, "a")
        subprocess.Popen([sys.executable, "-I", DRAIN], stdin=subprocess.DEVNULL, stdout=log,
                         stderr=log, start_new_session=True, close_fds=True, cwd=PM)
        log.close()
    except Exception as e:  # noqa: BLE001 - fall back to today's synchronous run
        print(f"postmerge overlay: spool failed ({e}); running the real postmerge now", file=sys.stderr)
        real(argv)
    print(f"postmerge #{pr} SPOOLED {os.path.basename(path)} (overlay O1; drain log {LOG})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
