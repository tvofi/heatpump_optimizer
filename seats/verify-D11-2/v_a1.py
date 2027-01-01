"""D11-s4-02, own harness. Run from the s4 worktree root (PyYAML): python3 ~/verify-D11-2/v_a1.py
Metric: arms answering skip/scoped/full when the SHIPPED tool is run against a ref. Ref 1 the baseline; ref 2 a private commit that
only moves the `decide` step of tests.yml to index 2 (the workflow is perturbed, the tool never is)."""
import os, pathlib, re, sys, tempfile, yaml
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
W = ".github/workflows/tests.yml"; WANT = {"inert-only": "skip", "closure-touching": "scoped", "diff-underivable": "full"}
with tempfile.TemporaryDirectory() as t:
    c = clone(t + "/c"); d = yaml.safe_load((c / W).read_text()); st = d["jobs"]["closure-scope"]["steps"]
    wr = [i for i, s in enumerate(st) if "case=" in s.get("run", "")]
    print("steps writing case=:", wr, "ids", [s.get("id") for s in st])
    def go(ref):
        rc, o = run(["bash", f"{SEAT}/a1_dispatch_arms.sh", ref, SHA], c, 90, HPO_A1_PYTHON=PY)
        g = dict(re.findall(r"^\s+(\S+)\s+closure-scope case = (.+)$", o, re.M)); print(ref[:8], "rc", rc, g); return rc, sum(g.get(k) == v for k, v in WANT.items())
    r1, n1 = go(SHA); x = next(s for s in st if s.get("id") == "decide"); st.remove(x); st.insert(2, x)
    (c / W).write_text(yaml.safe_dump(d)); git(c, "commit", "-qam", "moved"); r2, n2 = go(git(c, "rev-parse", "HEAD"))
print(f"RESULT right_arms_baseline={n1} of 3\nRESULT rc_baseline={r1}\nRESULT right_arms_decide_at_2={n2} of 3"); tail()
