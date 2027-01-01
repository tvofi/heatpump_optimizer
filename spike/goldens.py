"""Hash, cost and heat of some golden scenarios in the tree it runs in: python3 goldens.py <index> <of>"""
import hashlib, json, os, sys
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests")]
import golden as G
k, n = int(sys.argv[1]), int(sys.argv[2])
for name in sorted(G.SCENARIOS)[k::n]:
    c = G.capture(name, G.SCENARIOS[name])
    print(name, hashlib.sha256(json.dumps(c, sort_keys=True, default=str).encode()).hexdigest()[:12], c["predicted_cost"], c["baseline_cost"], round(sum(c["power_schedule"]) / 4, 2), flush=True)
