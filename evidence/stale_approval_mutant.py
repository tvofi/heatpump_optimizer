import sys, importlib.util, tempfile, re
from pathlib import Path
src = Path(sys.argv[1]).read_text()
if sys.argv[2] == "mut":
    src = src.replace('if not any(r.get("commit_id") == head for r in approvals(p, num)):', 'if not any(True for r in approvals(p, num)):', 1)
spec = importlib.util.spec_from_loader("sa", loader=None); m = importlib.util.module_from_spec(spec)
m.__file__ = sys.argv[1]; sys.modules["sa"] = m; exec(compile(src, sys.argv[1], "exec"), m.__dict__)
tmp = Path(tempfile.mkdtemp()); head = "9"*40
msg = (f"selftest-absorb: x\n\nRegenerate: python3 -I tools/audit/seat/selftest_absorb.py beat --repo-dir . --at {m.NEWER} --run {m.DEFECT[0]}\n")
pr = {"number": 5, "state": "open", "mergeable": True, "user": {"login": "hpo-author[bot]", "type": "Bot", "id": 331381602},
      "head": {"ref": m.STANDING, "sha": head, "repo": {"full_name": "o/r"}}, "base": {"ref": "main", "repo": {"full_name": "o/r"}}}
f = m.LandFake({m.DEFECT[0]: ("failure", False), m.GREEN[0]: ("success", False)}, [m.DEFECT, m.GREEN], msg=msg, pr=pr,
    reviews=[{"id": 1, "state": "APPROVED", "commit_id": "0"*40, "user": {"login": "hpo-approver[bot]"}}])
rc, out = m.land(m.Pass("o/r", tmp/"repo", tmp/"work", f), tmp/"a.h", tmp/"b.h")
rev = [w for w in f.writes if w[1] == "pulls/5/reviews"]
print(sys.argv[2], "rc", rc, out[-1], "review-at-new-head:", [w[2]["commit_id"][:6] for w in rev])
