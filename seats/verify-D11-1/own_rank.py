#!/usr/bin/env python3
"""Verifier's own measure for D11-s2-08: what the stale published set costs a queue.

Metric: groups on the longest open after-chain, found by an own recursive pass over the roster JSON, that the real
roster_lib.dispatch_rank puts in its last rank with the committed critical-path.json; and how many of the whole
roster's groups change rank when the file is brought up to date.
Run from the D11-s2 export: PYTHONPATH=tests/hastub python3 ~/verify-D11-1/own_rank.py
Perturbation: published set = own chain. Null control: a group off the chain keeps its rank.
"""
import functools, json, os, sys
sys.path[:0] = ["tools/audit/seat"]
import roster_lib as rl
ro = json.load(open("dev/programme/rosters/wave-r13-groups.json"))
pub = {rl.norm_group(x) for x in json.load(open("dev/programme/rosters/critical-path.json"))["critical"]}
G = {g["group"]: g for g in ro["groups"]}
shut = set(rl.FINISHED_STAGES) | {"refused"}
opn = {k for k, g in G.items() if g["resume"]["stage"] not in shut}


@functools.lru_cache(None)
def chain(k):
    b = max((chain(a) for a in G[k].get("after") or [] if a in opn), key=len, default=())
    return b + (k,)


best = max((chain(k) for k in opn), key=len); ties = [k for k in opn if len(chain(k)) == len(best)]
lib = rl.critical_path(ro)
new = {rl.norm_group(k) for k in best}
r0 = {k: rl.dispatch_rank(ro, k, pub) for k in G}; r1 = {k: rl.dispatch_rank(ro, k, new) for k in G}
print("own chain", best, "ties at the end", len(ties)); print("library chain", lib)
print(f"RESULT own_chain={len(best)}\nRESULT own_chain_ranked_other={sum(r0[k] == rl.RANK_OTHER for k in best)}")
print(f"RESULT after_update_ranked_other={sum(r1[k] == rl.RANK_OTHER for k in best)}")
print(f"RESULT rank_changes_on_chain={sum(r0[k] != r1[k] for k in best)}\nRESULT rank_changes_off_chain={sum(r0[k] != r1[k] for k in G if k not in best)}")
print("RESULT ranks_now", {r: list(r0.values()).count(r) for r in (0, 1, 2)}, "load1", os.getloadavg()[0], "thread_factor 1.0")
