#!/usr/bin/env python3
"""D11-s5 M4 perturbation: the missing assertions, run as a second control (CMAP=perturb_map.json).

exit: a self-test that reads main()'s status. read: a self-test that makes the read fail. Exit 0 on the unedited tree.
Run: python3 dev/audit/rounds/round13/D11/s5/pins.py exit|read
"""
import subprocess, sys
S = "tools/audit/seat/"; sys.path.insert(0, S)
def rc(*a): return subprocess.run([sys.executable, *a], capture_output=True, text=True).returncode
if sys.argv[1] == "exit":
    assert rc(S + "review_carry.py", "HEAD~1", "f" * 40) == 2, "undecidable must exit 2"
    assert rc(S + "review_carry.py") == 2, "no arguments must exit 2"
    import review_carry as r
    r.classify = lambda *a, **k: ("FRESH-REVIEW", "planted", 0, [])
    assert r.run(["HEAD", "HEAD", "--main", "HEAD"]) == 1, "a fresh review must exit 1"
else:
    import roster_sync as r
    def refuses(f, *a, **k):
        try: f(*a, **k)
        except r.Refuse: return True
        return False
    assert refuses(r.run, ["false"]), "a failed command must refuse"
    assert refuses(r.normalize_pr, {}, "x"), "a row with no number must refuse"
print("pins: ok")
