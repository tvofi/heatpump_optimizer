#!/usr/bin/env python3
"""D11-s5 M4 perturbation: the missing assertions, run as a second control (CMAP=perturb_map.json).

packet: a control that reads main()'s status. read: a self-test that makes the read fail. Exit 0 on the unedited tree.
Run: python3 dev/audit/rounds/round13/D11/s5/pins.py packet|read
"""
import sys
S = "tools/audit/seat/"; sys.path.insert(0, S)
if sys.argv[1] == "packet":
    import review_packet as r
    r.gather, r.build, r.writes_packet = lambda a: {}, lambda f: (["planted"], [], ""), lambda x: False
    assert r.main(["render", "--pr", "1", "--head", "a" * 40, "--out", "/nonexistent/x"]) == 1, "a refused head must exit 1"
else:
    import roster_sync as r
    def refuses(f, *a, **k):
        try: f(*a, **k)
        except r.Refuse: return True
        return False
    assert refuses(r.run, ["false"]), "a failed command must refuse"
    assert refuses(r.normalize_pr, {}, "x"), "a row with no number must refuse"
print("pins: ok")
