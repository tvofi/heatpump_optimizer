"""Reviewer's one-edit mutants, each judged by the changed tools' own self-tests."""
import subprocess, sys
from pathlib import Path
W = Path(sys.argv[1]).resolve()
A, G, P = "tools/audit/seat/agy_cloud_admin_merge.py", "tools/policy/budget_raise_gate.py", "tools/audit/seat/proof_watch.py"
M = [
 ("agent-declared grant accepted", G, "if AGENT_DECLARED.search(rest):", "if False:"),
 ("expiry unchecked", G, "if end is not None and at >= end:", "if False:"),
 ("scope unchecked", G, "if scope not in covers:", "if False:"),
 ("revocation unchecked", G, "if _is_owner(c.get(\"user\")) and revokes(c.get(\"body\"), cid):", "if False:"),
 ("edited grant accepted", G, "if updated != created:", "if False:"),
 ("raise gate: approval on another head", G, "if last.get(\"commit_id\") != head:", "if False:"),
 ("driver: approval on another head", A, "and (r.get(\"commit_id\") or \"\").lower() == head", ""),
 ("driver: anyone counted", A, "and (_IS_OWNER(r.get(\"user\")) or _pw_mod.is_approver_app(r.get(\"user\"), allow))]", "]"),
 ("driver: main not fetched", A, "    fetch_main(repo_dir, run_fn=run_fn)\n", ""),
 ("driver: owner not needed on owned paths", A, "if owned and not owner_ok:", "if False:"),
 ("App identity: id unchecked", P, "and user.get(\"id\") == allow[1]", ""),
]
def st(tool):
    r = subprocess.run([sys.executable, "-I", tool, "--self-test"], cwd=W, capture_output=True, text=True, timeout=90)
    bad = [l.strip()[:130] for l in (r.stdout + r.stderr).splitlines() if "FAIL" in l]
    return r.returncode, len(bad), bad[0] if bad else ""
for tool in (A, G, P):
    print("UNMUTATED", tool, st(tool), flush=True)
for name, f, a, b in M:
    old = (W / f).read_text()
    assert a in old, name
    try:
        (W / f).write_text(old.replace(a, b, 1))
        res = [st(t) for t in ([P, A] if f == P else [f])]
    finally:
        (W / f).write_text(old)
    print("KILLED  " if any(r[0] for r in res) else "SURVIVED", name, res, flush=True)
