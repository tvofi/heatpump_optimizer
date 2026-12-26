"""due.py OUT BASE PART: due disinfection cycles held, row by row and start by start: lost, later than the base's, past the 8 h deadline."""
import json
import sys
out, base, part = sys.argv[1:4]


def read(tag):
    return {(r["row"], r["due"], r["v"]): r for r in map(json.loads, open(f"{out}/{tag}.jsonl"))}


A, B = read(base), read(part)
lost = later = late = gained = 0
for key, b in sorted(B.items()):
    a = A[key]
    x, y = a["cycle"], b["cycle"]
    say = []
    if y is None and x is not None:
        lost, say = lost + 1, ["LOST"]
    elif x is None and y is not None:
        gained, say = gained + 1, ["gained"]
    elif x is not None and y > x:
        later += 1
        if y > 32 >= x:
            late, say = late + 1, ["PAST THE DEADLINE"]
    elif x is None and y is None:
        say = ["neither"]
    if say:
        print("  ", *key, *say, f"cycle {x} -> {y}, peak {a['peak']} -> {b['peak']}, bill {a['bill']} -> {b['bill']}, missed {a['missed']} -> {b['missed']}")
n = len(B)
print(f"### cycles held: {base} {sum(a['cycle'] is not None for a in A.values())} of {len(A)}, {part} {sum(b['cycle'] is not None for b in B.values())} of {n}; lost {lost}, gained {gained}, later but in time {later - late}, past the deadline {late}; in time {sum(b['cycle'] is not None and b['cycle'] <= 32 for b in B.values())}")
