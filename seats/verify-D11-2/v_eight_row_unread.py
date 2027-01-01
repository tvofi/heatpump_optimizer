"""D11-s5-04, -05, -06, own harness. Run from the s5 worktree root: python3 ~/verify-D11-2/v_eight_row_unread.py
-04 metric: exit status and summary of the verify_eight.py command line over one live site, with a real tests/features.py that hangs, crashes, passes or FAILs
 (committed in a private clone; the tool's own 2400 s limit cut to 2 s there, nothing else changed).
-05 metric: class the row_position.py command line prints for one pull request when `gh` fails on comments / names an unknown SHA / answers.
-06 metric: refusals review_packet.build-side `unread.escalated` gives over 6 unread results, state file = a directory, a full disk (ENOSPC on the write), a good path."""
import os, pathlib, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
with tempfile.TemporaryDirectory() as t:
    c = clone(t + "/c"); rc, o = run([PY, f"{SEAT}/verify_eight.py"], c, 60); print("verify_eight, no arguments: rc", rc, o.strip()[-90:]); print(f"RESULT eight_default_rc={rc}")
    q = c / SEAT / "verify_eight.py"; s = q.read_text(); assert s.count("timeout=2400") == 1; q.write_text(s.replace("timeout=2400", "timeout=2"))
    site = run([PY, "-c", 'import sys;sys.path.insert(0,"tests");import mutation_table as m,pathlib;x=m.inventory([pathlib.Path.cwd()/"custom_components/heatpump_optimizer/early_cutoff.py"])[0];print("SITE",x["line"],x["kind"])'], c, 60)[1]
    site = " ".join(site.split("SITE ")[1].split()[:2])
    for k, b in (("clean", "print('ok')"), ("fail", "print('FAIL new one')\nraise SystemExit(1)"), ("hang", "import time;time.sleep(60)"), ("crash", "raise RuntimeError('x')")):
        (c / "tests/features.py").write_text(b + "\n"); git(c, "commit", "-qam", k)
        rc, o = run([PY, f"{SEAT}/verify_eight.py", "HEAD", site], c, 60); print(f"RESULT eight_{k}_rc={rc}  # {re.search(r'total .*', o).group(0) if 'total ' in o else o[-200:]}")
    git(c, "checkout", "-q", SHA); head = SHA
    rows = git(c, "log", "--diff-filter=A", "--format=", "--name-only", "-1", SHA, "--", "dev/programme/delivery").split("\n"); n = re.search(r"(\d+)\.md", " ".join(rows)).group(1)
    GH = f'''case "$*" in "pr list"*) echo '[{{"number":{n},"state":"MERGED","headRefOid":"{SHA}"}}]';; *comments*) case $ARM in gh_fails) echo 502 >&2; exit 1;; unknown_sha) echo "Fix review: merge {'f'*40}";; answers) echo "Fix review: merge {SHA}";; esac;; esac'''
    d = shim(t + "/bin", "gh", GH); k = 0
    for a in ("answers", "gh_fails", "unknown_sha"):
        rc, o = run([PY, f"{SEAT}/row_position.py", "--limit", "1"], c, 60, PATH=f"{d}:{os.environ['PATH']}", ARM=a); g = re.search(r"1  (\S+)", o); print(f"RESULT row_{a}={g and g.group(1)} rc={rc}"); k += a != "answers" and bool(g) and rc == 0
    print(f"RESULT row_failed_reads_classed_as_facts={k} of 2")
    sys.path.insert(0, str(c / SEAT)); import unread
    os.makedirs(t + "/dir"); from unittest import mock; import errno
    for nme, p in (("directory", t + "/dir"), ("disk_full", t + "/full.json"), ("writable", t + "/ok.json")):
        full = mock.patch.object(pathlib.Path, "write_text", side_effect=OSError(errno.ENOSPC, "full")) if nme == "disk_full" else mock.patch.object(unread, "__doc__", "")
        with full: r = [unread.tally(pathlib.Path(p), "k", True) for _ in range(6)]
        print(f"RESULT unread_{nme}_escalations={sum(map(unread.escalated, r))} of 6  # {r}")
tail()
