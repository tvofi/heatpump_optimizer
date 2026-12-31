#!/usr/bin/env python3
"""Near-duplicate policy units stated in two files.

Metric: unordered pairs of text units in two different source files whose content-word sets
        (>= 8 words, stop words dropped) have Jaccard >= 0.60; a candidate list, read by hand.
Hooks:  tools/audit/text_ledger.py `units` (the brief's D11.M3 unit enumerator).
Run:    python3 dev/audit/rounds/round13/D11/s2/duplicates.py [--plant] [--min 0.60]
Expected: see REPORT.md; exact. --plant copies one CLAUDE.md unit into a second file in memory: count goes up by >= 1.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import collections, re, subprocess, sys

FILES = ("{ git ls-files | node tools/policy/policy_lint.mjs --corpus-filter; "
         "git ls-files dev/governance/decisions dev/programme/RULINGS.md; } | sort -u")
STOP = set("a an the of to in on at by for from and or is are was be it its this that with as not no never "
           "one each every any which who what when where if than then so but into out up only".split())
GENERATED = (".claude/rules/", ".cursor/rules/", ".agents/")


def words(t):
    return frozenset(w for w in re.findall(r"[a-z0-9_./#-]{2,}", t.lower()) if w not in STOP)


def main():
    lim = float(sys.argv[sys.argv.index("--min") + 1]) if "--min" in sys.argv else 0.60
    files = [f for f in subprocess.run(FILES, shell=True, capture_output=True, text=True, check=True).stdout.split()
             if not f.startswith(GENERATED)]
    raw = subprocess.run([sys.executable, "tools/audit/text_ledger.py", "units", "--dim", "D6", *files],
                         capture_output=True, text=True, check=True).stdout
    units = []
    for row in raw.splitlines():
        p = row.split("\t")
        if len(p) >= 4 and "#" in p[0]:
            units.append((p[0].rsplit("#", 1)[0], p[1], p[3], words(p[3])))
    units = [u for u in units if len(u[3]) >= 8]
    if "--plant" in sys.argv:
        src = next(u for u in units if u[0] == "CLAUDE.md")
        units.append(("dev/planted.md", "1", src[2], src[3]))
    df = collections.Counter(w for u in units for w in u[3])
    index = collections.defaultdict(list)
    pairs = {}
    for i, u in enumerate(units):
        cand = collections.Counter(j for w in u[3] if df[w] <= 400 for j in index[w])
        for j, _ in cand.items():
            v = units[j]
            if v[0] == u[0]:
                continue
            s = len(u[3] & v[3]) / len(u[3] | v[3])
            if s >= lim:
                pairs[j, i] = s
        for w in u[3]:
            index[w].append(i)
    for (j, i), s in sorted(pairs.items(), key=lambda x: -x[1]):
        a, b = units[j], units[i]
        print(f"{s:.2f}\t{a[0]}:{a[1]}\t{b[0]}:{b[1]}\n    A {a[2]}\n    B {b[2]}")
    print(f"RESULT source_files={len(files)} count")
    print(f"RESULT units_compared={len(units)} count")
    print(f"RESULT duplicate_pairs={len(pairs)} count")


if __name__ == "__main__":
    main()
