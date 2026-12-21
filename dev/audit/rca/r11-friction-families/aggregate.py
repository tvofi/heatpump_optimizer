"""aggregate.py <split-iso> <per-pr.tsv>...: per verdict word, distinct PRs and entries before and
after <split-iso> (by the verdict's own time), and the wall clock from each blocked verdict to the
next verdict on the same PR (the review round the block cost). Also the rework arm: a verdict after a
`merge` at a different head, with the minutes from the merge verdict to it. Friction keys by PR."""
import statistics
import sys
from collections import defaultdict
from datetime import datetime

split = datetime.fromisoformat(sys.argv[1].replace("Z", "+00:00"))
rows = []
for f in sys.argv[2:]:
    for line in open(f):
        parts = (line.rstrip("\n").split("\t") + [""] * 5)[:5]  # a stripped trailing empty column
        if len(parts) < 5:
            continue
        rows.append(parts)


def t(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


words = defaultdict(lambda: {"pre": set(), "post": set(), "n": 0, "mins": [], "prs": []})
rework = {"pre": set(), "post": set(), "n": 0, "mins": []}
friction = defaultdict(lambda: {"pre": set(), "post": set(), "n": 0})
verdict_prs = {"pre": set(), "post": set()}
blocks_all = {"pre": 0, "post": 0}
for pr, merged, title, vs, fr in rows:
    seq = [v.split("|") for v in vs.split(" ; ") if v]
    for i, (at, word, head) in enumerate(seq):
        side = "pre" if t(at) < split else "post"
        verdict_prs[side].add(pr)
        w = words[word]
        w[side].add(pr)
        w["n"] += 1
        w["prs"].append(f"#{pr}@{at[:16]}")
        if word != "merge":
            blocks_all[side] += 1
            if i + 1 < len(seq):
                w["mins"].append((t(seq[i + 1][0]) - t(at)).total_seconds() / 60)
        if i > 0 and seq[i - 1][1] == "merge" and seq[i - 1][2] != head:
            rework[side].add(pr)
            rework["n"] += 1
            rework["mins"].append((t(at) - t(seq[i - 1][0])).total_seconds() / 60)
    if merged:
        side = "pre" if t(merged) < split else "post"
        for kv in [x for x in fr.split(" ; ") if x]:
            k, n = kv.rsplit("=", 1)
            friction[k][side].add(pr)
            friction[k]["n"] += int(n)

print(f"verdict-carrying PRs pre {len(verdict_prs['pre'])} post {len(verdict_prs['post'])}; blocked verdicts pre {blocks_all['pre']} post {blocks_all['post']}")
print("word\tPRs_pre\tPRs_post\tentries\tmed_min_to_next\tmean_min\tn_timed")
for word, w in sorted(words.items(), key=lambda kv: -(len(kv[1]["pre"]) + len(kv[1]["post"]))):
    m = w["mins"]
    print(f"{word}\t{len(w['pre'])}\t{len(w['post'])}\t{w['n']}\t{statistics.median(m) if m else '-':.6}\t{statistics.mean(m) if m else '-':.6}\t{len(m)}"
          if m else f"{word}\t{len(w['pre'])}\t{len(w['post'])}\t{w['n']}\t-\t-\t0")
m = rework["mins"]
print(f"REWORK head-moved\t{len(rework['pre'])}\t{len(rework['post'])}\t{rework['n']}\t"
      + (f"{statistics.median(m):.6}\t{statistics.mean(m):.6}\t{len(m)}" if m else "-\t-\t0"))
print("friction key\tPRs_pre\tPRs_post\tentries")
for k, v in sorted(friction.items(), key=lambda kv: -(len(kv[1]["pre"]) + len(kv[1]["post"]))):
    if len(v["pre"]) + len(v["post"]) >= 2:
        print(f"{k}\t{len(v['pre'])}\t{len(v['post'])}\t{v['n']}")
if len(sys.argv) > 2 and "--list" in sys.argv[1:]:
    pass
