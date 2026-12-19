#!/usr/bin/env python3
"""Fetch, per first-parent merge of the D11 window, the pull request and its reviews (REST, read-only).

Command: python3 dev/audit/rounds/round12/D11/s2/fetch_window.py [OUTDIR]
Writes OUTDIR/pr_<n>.json and OUTDIR/rev_<n>.json (default OUTDIR: $TMPDIR/d11s2_window).
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; window (2026-12-12T14:15:42Z, 2026-12-19T14:15:42Z].
RESULT fetched=<n> prs
"""
import json, os, re, subprocess, sys, tempfile
BASE = "20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674"
R = "repos/tvofi/heatpump_optimizer"
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(tempfile.gettempdir(), "d11s2_window")
os.makedirs(out, exist_ok=True)
log = subprocess.run(["git", "log", "--first-parent", "--merges", "--since=2026-12-12T14:15:42Z",
                      "--format=%H %s", BASE], capture_output=True, text=True, check=True).stdout.splitlines()
n = 0
for line in log:
    sha, subj = line.split(" ", 1)
    m = re.search(r"#(\d+)", subj)
    pr = m.group(1)
    for kind, ep in (("pr", f"{R}/pulls/{pr}"), ("rev", f"{R}/pulls/{pr}/reviews?per_page=100")):
        p = os.path.join(out, f"{kind}_{pr}.json")
        if not os.path.exists(p):
            data = subprocess.run(["gh", "api", ep], capture_output=True, text=True, check=True).stdout
            open(p, "w").write(data)
    open(os.path.join(out, f"merge_{pr}.txt"), "w").write(sha)
    n += 1
print(f"RESULT fetched={n} prs")
