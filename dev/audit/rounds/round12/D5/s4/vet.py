"""python3 vet.py <chunk>: refuse a chunk of checks that skips a unit, fails, or is vacuous (dev aid)."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import probe
c = sys.argv[1]
want = [l.rstrip("\n").split("\t") for l in open(f"{H}/checks/{c}.units")]
rows, bad = {}, []
for i, l in enumerate(open(f"{H}/checks/{c}.jsonl"), 1):
    if not l.strip(): continue
    try: r = json.loads(l)
    except ValueError as e: bad.append(f"line {i}: {e}"); continue
    if r["u"] in rows: bad.append(f"{r['u']}: twice")
    rows[r["u"]] = r
for u in want:
    r = rows.pop(u[0], None)
    if r is None: bad.append(f"{u[0]} line {u[1]}: no row"); continue
    if r["k"] == "no-claim": continue
    if r["v"] not in ("true", "false", "stale", "unverifiable"): bad.append(f"{u[0]}: verdict {r['v']}")
    if r["v"] != "true" and not r.get("t"): bad.append(f"{u[0]}: needs t")
    if r["v"] == "unverifiable": continue
    p = u[0].split("#")[0]
    a = probe.evaluate(p, r["x"])
    if a is not True: bad.append(f"{u[0]} line {u[1]}: check gives {a!r}, must be True: {r['x'][:140]}")
    elif probe.evaluate(p, r["x"], True) is True: bad.append(f"{u[0]} line {u[1]}: VACUOUS (True on an empty tree): {r['x'][:100]}")
bad += [f"{u}: not a unit of this chunk" for u in rows]
print("\n".join(bad[:60])); print(f"RESULT {c} units={len(want)} problems={len(bad)}")
sys.exit(bool(bad))
