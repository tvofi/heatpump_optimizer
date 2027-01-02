"""The null control at the solver's full work: every scenario of tests/golden.py, captured on one machine in two trees, number for number.

Run in each tree: PYTHONPATH=tests:tests/hastub python3 golden_same.py OUT.json     then: python3 golden_same.py --compare A.json B.json
"""
import json
import sys


def compare(a, b):
    a, b = (json.load(open(p)) for p in (a, b))
    odd = {}
    for name in sorted(set(a) | set(b)):
        x, y = a.get(name) or {}, b.get(name) or {}
        if keys := [k for k in sorted(set(x) | set(y)) if x.get(k) != y.get(k)]:
            odd[name] = [(k, str(x.get(k))[:90], str(y.get(k))[:90]) for k in keys][:6]
    print(f"{len(a)} and {len(b)} scenarios, {len(a) - len(odd)} the same in every number")
    for name, keys in odd.items():
        print(" ", name, keys)


if sys.argv[1] == "--compare":
    compare(*sys.argv[2:4])
    raise SystemExit

sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
import logging  # noqa: E402
logging.disable(logging.CRITICAL)
import golden as G  # noqa: E402

out = {}
for name, spec in G.SCENARIOS.items():
    out[name] = json.loads(json.dumps(G.capture(name, spec), default=str))
    print(name, flush=True)
for name, config in G.coordinator_scenarios().items():
    out[name] = json.loads(json.dumps(G.capture_coordinator(config), default=str))
    print(name, flush=True)
json.dump(out, open(sys.argv[1], "w"))
