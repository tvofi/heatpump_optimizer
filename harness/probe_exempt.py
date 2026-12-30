"""Reach of the #5030 exemption: which fixtures pass at head and not at base, and do all judged keys still fail."""
import sys, importlib.util, tempfile, json
def load(p, n):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m
head, base = load(sys.argv[1] + "/tests/env_drift.py", "h"), load(sys.argv[2] + "/tests/env_drift.py", "b")
h, b = set(head._may_drift(sys.argv[1])), set(base._may_drift(sys.argv[2]))
print("may-drift added:", sorted(h - b), "removed:", sorted(b - h), "of", len(h))
print("allowed added:", sorted(set(head.MAY_DRIFT_ALLOWED) - set(base.MAY_DRIFT_ALLOWED)))
print("judged keys same:", head.MAY_DRIFT_JUDGED_KEYS == base.MAY_DRIFT_JUDGED_KEYS, sorted(head.MAY_DRIFT_JUDGED_KEYS))
r = head.RUNNER_CONDITIONAL_5030["valve_storage_low_target"]
print("words jitter/noise:", [w for w in ("jitter", "noise") if w in r.lower()])
S, HW, HD = 68.604245, 68.683662, 68.689075
print("head vs main SkylakeX %.4f %%; main kernel spread %.4f %%; head above main's highest %.4f %%" % ((HD-S)/S*100, (HW-S)/S*100, (HD-HW)/HW*100))
print("Haswell sum of the comment", 42.187104 + 26.496558)
