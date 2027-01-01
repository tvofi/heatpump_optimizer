#!/usr/bin/env python3
"""LEDGER.tsv folded from the two verdict files: judged.tsv (first session) and part2.tsv (second session).

Metric: claim rows by verdict and by how they were settled (run, read, neither).
Run: python3 -I dev/audit/rounds/round13/D6/s1/build_ledger.py [--perturb]
No row gets a verdict from a text match: a claim row in neither file is `unverifiable` with the obstacle below.
--perturb drops part2.tsv in memory; the run and read counts must fall. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import collections, os, sys
D = os.path.dirname(os.path.abspath(__file__)) + "/"
OPEN = {
    "RELEASE_NOTES.md": "the release's tree was searched twice, by a helper and by the finder, and no line or diff there decides every clause of the sentence; the state before the change would need the older release driven",
    "": "several clauses, of which two searches of the package located no deciding line; not driven",
}


def rows(name):
    return {c[0]: c for l in open(D + name) if l[0] != "#" and len(c := l.rstrip("\n").split("\t") + [""] * 5) > 3}


judged, part2 = rows("judged.tsv"), {} if "--perturb" in sys.argv else rows("part2.tsv")
out, count = [], collections.Counter()
for l in open(D + "LEDGER.tsv").read().splitlines()[1:]:
    unit, line, kind = l.split("\t")[:3]
    if kind != "claim":
        out.append([unit, line, kind, "", "", "-", ""]); continue
    v = judged.get(unit) or part2.get(unit)
    if v is None:
        v = [unit, "unverifiable", "git grep and sed at the release tag" if unit.startswith("RELEASE") else "grep and sed over the package", OPEN.get(unit.split("#")[0], OPEN[""]), ""]
    _, verdict, cmd, res, truth = v[:5]
    if unit in judged:
        res = ("read: " if cmd.startswith("sed") else "run: ") + res
    elif verdict == "unverifiable":
        cmd, res = ("git show and grep" if cmd == "search" else cmd), res or truth
    out.append([unit, line, kind, cmd, res, verdict, truth if verdict == "false" else res if verdict == "unverifiable" else ""])
    how = res.split(":")[0] if verdict != "unverifiable" else "neither"
    count[unit.split("#")[0], verdict, how] += 1
if "--perturb" not in sys.argv:
    open(D + "LEDGER.tsv", "w").write("unit\tline\tkind\tcommand\tresult\tverdict\ttruth\n" + "".join("\t".join(r) + "\n" for r in out))
for k, n in sorted(count.items()):
    print(*k, n, sep="\t")
for how in ("run", "read", "neither"):
    print(f"RESULT claim_rows_{how}={sum(n for k, n in count.items() if k[2] == how)} count")
print(f"RESULT claim_rows_false={sum(n for k, n in count.items() if k[1] == 'false')} count")
print(f"RESULT claim_rows={sum(count.values())} count")
