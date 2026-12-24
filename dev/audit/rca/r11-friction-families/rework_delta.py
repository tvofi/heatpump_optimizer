"""rework_delta.py <repo> <per-pr.tsv>...: for every verdict that follows a `merge` verdict at another
head (the --stats rework arm), classify the first-parent commits between the two heads:
main (a merge whose second parent is on origin/main), handoff (a merge of any other commit, which is
how a relay lands a fixer's handoff on the PR branch), bot (`ci: ...` autofix subjects or a bot
author), record (`record:` subjects), own (any other commit). Prints one line per pair and a tally by
kind-set; `unread` when either head is not in the local object store."""
import subprocess
import sys
from collections import Counter

repo = sys.argv[1]


def git(*a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True)


def full(p):
    r = git("rev-parse", "--verify", "--quiet", p + "^{commit}")
    return r.stdout.strip() if r.returncode == 0 else None


tally = Counter()
single = Counter()
pairs = 0
for f in sys.argv[2:]:
    for line in open(f):
        parts = (line.rstrip("\n").split("\t") + [""] * 5)[:5]  # a stripped trailing empty column
        if len(parts) < 5 or not parts[3]:
            continue
        pr = parts[0]
        seq = [v.split("|") for v in parts[3].split(" ; ")]
        for i in range(1, len(seq)):
            if seq[i - 1][1] != "merge" or seq[i - 1][2] == seq[i][2]:
                continue
            pairs += 1
            a, b = full(seq[i - 1][2]), full(seq[i][2])
            if not a or not b:
                tally["unread"] += 1
                print(f"#{pr}\t{seq[i][0][:16]}\tunread")
                continue
            log = git("log", "--first-parent", "--format=%an%x09%s%x09%P", f"{a}..{b}").stdout.strip().splitlines()
            kinds = set()
            for row in log:
                an, s, parents = row.split("\t")
                ps = parents.split()
                if len(ps) > 1:
                    on_main = git("merge-base", "--is-ancestor", ps[1], "origin/main").returncode
                    kinds.add("handoff" if on_main else "main")
                elif s.startswith("ci: ") or "bot" in an.lower() or an in ("github-actions", "hpo-ci"):
                    kinds.add("bot")
                elif s.startswith("record:"):
                    kinds.add("record")
                else:
                    kinds.add("own")
            if not log:
                kinds.add("not-descendant")
            k = "+".join(sorted(kinds))
            tally[k] += 1
            for kind in kinds:
                single[kind] += 1
            print(f"#{pr}\t{seq[i][0][:16]}\t{seq[i][1]}\t{len(log)}\t{k}")
print(f"PAIRS {pairs}")
for k, n in tally.most_common():
    print(f"TALLY\t{k}\t{n}")
for k, n in single.most_common():
    print(f"ANY\t{k}\t{n}")
