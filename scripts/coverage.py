#!/usr/bin/env python3
"""coverage.py DATADIR: what the OPEN tables hold and where they are thin. Counts only; it weighs nothing."""
import collections, json, os, statistics as st, sys
D = sys.argv[1]
read = lambda n: [json.loads(l) for l in open(f"{D}/{n}.jsonl")] if os.path.exists(f"{D}/{n}.jsonl") else []
med = lambda v: round(st.median(v), 2) if v else None
R, A, M = read("defects"), read("defects_arms"), read("merges")
print("| round | rows | fixed in production | distinct fixing PRs | by body/escape | by group | escapes | median work_h | median lines |\n|---|---|---|---|---|---|---|---|---|")
for r in (9, 10, 11, 12):
    x = [q for q in R if q["round"] == r]; f = [q for q in x if q["fixed"]]
    lead = {n: q for q in f for n in q["prs"]}
    print(f"| {r} | {len(x)} | {len(f)} | {len(lead)} | {sum(q['link_production'] in ('body', 'escape', 'body-only') for q in f)} | {sum(q['link_production'] == 'group' for q in f)} "
          f"| {sum(q['escape'] is True for q in x)} | {med([q['cost']['work_h'] for q in lead.values() if q['cost']['work_h'] is not None])} | {med([q['cost']['lines'] for q in lead.values()])} |")
if A:
    ok = [a for a in A if "arms" in a]
    fixed = {(q["round"], q["id"]) for q in R if q["fixed"]}
    arms = sorted({k for a in ok for v in a["modules"].values() for k in v})
    print(f"\nrows with a measured tree: {len(ok)} of {len(A)}; functions looked up {sum(len(a['arms']) + len(a['missing']) for a in ok)}, not in that tree {sum(len(a['missing']) for a in ok)}")
    print("\n| arm | fixed rows with the arm in a touched function | open merges where it moved down / up |\n|---|---|---|")
    allarms = sorted(set(arms) | {k for m in M for k in m.get("vector_before", {}) if not k.startswith("_")})
    for k in allarms:
        n = sum((a["round"], a["id"]) in fixed and any(k in v for v in a["arms"].values()) for a in ok)
        dv = [m["vector_after"].get(k, 0) - m["vector_before"].get(k, 0) for m in M if "vector_before" in m and None not in (m["vector_after"].get(k), m["vector_before"].get(k))]
        print(f"| {k} | {n} | {sum(d < 0 for d in dv)} / {sum(d > 0 for d in dv)} |")
if M:
    print("\n| round | merges | with vectors | change classes | median reviewed heads | with a red run / runs still kept | with a conflict / not squashed |\n|---|---|---|---|---|---|---|")
    for r in (10, 11, 12):
        x = [m for m in M if m["round"] == r]
        c = [m["conflicts"] for m in x if m["conflicts"] and not m["conflicts"].get("squash")]
        v = [m["review_ci"] for m in x if m["review_ci"] and "error" not in m["review_ci"]]
        kept = [q for q in v if q.get("red_runs") is not None]
        print(f"| {r} | {len(x)} | {sum('vector_before' in m for m in x)} | {', '.join(f'{k} {n}' for k, n in collections.Counter(m['change'] for m in x).most_common())} | {med([q['reviewed_heads'] for q in v if q.get('reviewed_heads') is not None])} "
              f"| {sum(q['red_runs'] > 0 for q in kept)} / {len(kept)} | {sum((q.get('conflicted_merges') or 0) > 0 for q in c)} / {len(c)} |")
