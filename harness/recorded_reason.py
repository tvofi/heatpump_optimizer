#!/usr/bin/env python3
"""Verifier D11-late, s2-01: merges with no green `gate`, split by what the record says about going round it.
standin_at_head: a comment on the pull names `ciproxy/<PR>-<sha>` with sha a prefix of the merged head and PASS on the same line.
reason: standin_at_head, or a line saying allow-red, admin bypass, ruleset path, or CI starvation, on the pull or in a #3394 line naming it.
Null: the same rule over merges WITH a green gate. Offline. Run: python3 recorded_reason.py --cache DIR --record 3394.comments.json"""
import argparse, collections, json, pathlib, re
p = argparse.ArgumentParser(); p.add_argument("--cache", required=True); p.add_argument("--record", required=True); a = p.parse_args()
C = pathlib.Path(a.cache); R = json.loads((C / "rows.json").read_text()); rec = [l for c in json.loads(pathlib.Path(a.record).read_text()) for l in (c["body"] or "").split("\n")]
W = re.compile(r"allow-red|admin bypass|ruleset path|starv|standing in for gate|in place of the GitHub gate|CI wait", re.I)
def f(q):
    L = [l for _, _, b in json.loads((C / f"{q['n']}.com.json").read_text()) for l in b.split("\n")]
    s = any(q["h"].startswith(m) for l in L if re.search(r"PASS", l) for m in re.findall(rf"ciproxy/{q['n']}-([0-9a-f]{{7,40}})", l))
    return s, s or any(W.search(l) for l in L) or any(W.search(l) and re.search(rf"(?:#|pull/){q['n']}\b", l) for l in rec)
for nm, S in (("no_green_gate", [q for q in R if not q["green"]]), ("green_gate_null", [q for q in R if q["green"]])):
    v = {q["n"]: f(q) for q in S}
    print(f"RESULT {nm}={len(S)} standin_pass_at_head={sum(x for x, _ in v.values())} any_reason={sum(y for _, y in v.values())} no_reason={sum(not y for _, y in v.values())}")
    if nm[0] == "n": print("INFO reason", [n for n, x in v.items() if x[1]]); print("INFO none and no verdict at head", [q["n"] for q in S if not v[q["n"]][1] and not q["v_head"]], "none and no approval", [q["n"] for q in S if not v[q["n"]][1] and not q["ap"]])
