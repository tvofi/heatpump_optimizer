"""The head's own figures that are no number or beyond a million after one stored number was damaged, and whether the base has them too.

    python3 wild.py OUT_BASE OUT_HEAD
"""
import json
import sys

was, now = ([json.loads(line) for line in open(p)] for p in sys.argv[1:3])


def left(row):
    return [w for w in row["wild"] if "peak_threshold" not in w[0]]


cases = [(a, b) for a, b in zip(was, now) if left(b)]
for a, b in cases[:70]:
    print("WILD", b["kind"], "|", b["what"], "|", str(left(b)[:2])[:170], "| base the same" if left(a) == left(b) else "| NOT at the base")
print("RESULT cases_with_wild_figures=", len(cases), "not_at_the_base=", sum(left(a) != left(b) for a, b in cases), "only_at_the_base=", sum(bool(left(a)) and not left(b) for a, b in zip(was, now)))
