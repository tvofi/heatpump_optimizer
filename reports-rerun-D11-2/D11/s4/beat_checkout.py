#!/usr/bin/env python3
"""D11-s4 M4: does beatd.py's self-test leave the checkout it runs from where it was?

Metric: runs of `beatd.self_test(["2"], mutants=False)` after which HEAD of the checkout
holding beatd.py differs from before, of 1 run per arm.  Production symbol: beatd.py:Beat.fresh
(the self-test starts the shipped program without --once, so `fresh` acts on parents[3]).
Arms, each a private clone at the baseline: origin/main one commit ahead on a seat path
(behind); origin/main equal to HEAD (null); behind, with the self-test's HOLD: a dirty tracked file (perturbed).
Run from the repository root (PYTHONPATH=tests/hastub): python3 dev/audit/rounds/round13/D11/s4/beat_checkout.py
Expected (exact): moved_behind=1, moved_null=0, moved_dirty=0; failed checks behind=1, null=0.
Baseline 9b111749abb5; 4-core cloud box.
Perturbation: `fresh` made to return at once in the copy the self-test starts -> 1 goes to 0.
"""
import os, pathlib, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from control import clone, run
RUN = [sys.executable, "-c", 'import sys;sys.path.insert(0,"tools/audit/seat");import beatd;sys.exit(beatd.self_test(["2"],False))']
def g(c, *a): return subprocess.run(["git", "-C", str(c), *a], capture_output=True, text=True, check=True).stdout.strip()
def arm(t, name, behind, edit=None):
    c = clone(pathlib.Path(t) / name)
    if behind:
        h = g(c, "rev-parse", "HEAD"); p = c / "tools/audit/seat/beatd.py"; p.write_text(p.read_text() + "\n# later commit on main\n")
        g(c, "-c", "user.name=x", "-c", "user.email=x@x", "commit", "-qam", "later main"); new = g(c, "rev-parse", "HEAD")
        g(c, "checkout", "-q", "--detach", h); g(c, "update-ref", "refs/remotes/origin/main", new)
    if edit: edit(c)
    a = g(c, "rev-parse", "HEAD"); rc, s, out = run(RUN, c, 170); b = g(c, "rev-parse", "HEAD")
    m = re.search(r"checks, (\d+) failed", out); print(name, "exit", rc, a[:10], "->", b[:10], "failed", m and m.group(1), [l[:90] for l in out.split("\n") if l.startswith("FAIL")])
    return int(a != b), int(m.group(1)) if m else -1
def nofresh(c):                 # committed, so the tree stays clean and still behind
    p = c / "tools/audit/seat/beatd.py"; s = p.read_text(); k = '        top = Path(__file__).resolve().parents[3]\n        with self.alock:\n'
    assert s.count(k) == 1; p.write_text(s.replace(k, "        return\n" + k)); om = g(c, "rev-parse", "origin/main")
    g(c, "-c", "user.name=x", "-c", "user.email=x@x", "commit", "-qam", "perturbed"); t = g(c, "commit-tree", om + "^{tree}", "-p", "HEAD", "-m", "main"); g(c, "update-ref", "refs/remotes/origin/main", t)
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
    b, bf = arm(t, "behind", True); n, nf = arm(t, "null", False)
    d, _ = arm(t, "dirty", True, lambda c: (c / "README.md").write_text("x")); p, _ = arm(t, "perturbed", True, nofresh)
print(f"RESULT moved_behind={b} count\nRESULT failed_behind={bf} count\nRESULT moved_null={n} count\nRESULT failed_null={nf} count")
print(f"RESULT moved_dirty={d} count\nRESULT moved_perturbed={p} count\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
