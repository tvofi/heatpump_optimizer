"""python abltab.py OUT BASE PART: the rows a part moves beyond the base's own spread over its variants, and the sums."""
import json
import sys
out, base, part = sys.argv[1:4]


def read(tag):
    got = {}
    for line in open(f"{out}/{tag}.jsonl"):
        r = json.loads(line)
        got.setdefault(r["row"], []).append(r)
    return got


A, B = read(base), read(part)
KEYS = [k for k in ("bill", "over", "under", "missed", "hold", "price") if k in next(iter(A.values()))[0]]
STEP = {"bill": 0.02, "over": 0.02, "under": 0.02, "missed": 0.02, "price": 0.02, "hold": 0}
moved = 0
print(f"### {part} against {base}: rows {len(B)}")
for row, runs in B.items():
    say = []
    for k in KEYS:
        a, b = [r[k] for r in A[row]], [r[k] for r in runs]
        if min(b) > max(a) + STEP[k] or max(b) < min(a) - STEP[k]:
            say.append(f"{k} {min(a)}..{max(a)} -> {min(b)}..{max(b)}")
    if say:
        moved += 1
        print("  ", row, "|", "; ".join(say))


def total(T, k):
    return sum(sum(r[k] for r in v) / len(v) for row, v in T.items() if row in B)


print("   moved", moved, "| sums", "; ".join(f"{k} {total(A, k):.2f} -> {total(B, k):.2f}" for k in [*KEYS, "cpu", "evals"] if all(r[k] is not None for T in (A, B) for v in T.values() for r in v)), "| longest solve", max(r["cpu"] for v in B.values() for r in v))
