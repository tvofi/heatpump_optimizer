"""The tests' own controller simulation of the loop (tests/plants.py _fb_sim), separate tanks: a digest of all its writes."""
import sys, os, hashlib
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests/hastub", "tests", "custom_components")]
import plants as P
for kw in ({"feedback": True}, {"feedback": True, "unit": "flow"}, {"feedback": True, "plan_kw": 1.2, "ceiling": 40.0}, {"feedback": False}):
    r = P._fb_sim(**kw); print(kw, "starts", r["starts"], "writes", len(r["writes"]), hashlib.sha256(repr([w for w in r["writes"]] + [t[:5] for t in r["trace"]]).encode()).hexdigest()[:12])
