"""Which figures of which houses two files of p3_houses.py hold apart: by part, the houses, the largest difference and where.

    python3 p3_compare.py before.jsonl after.jsonl [lines per part]        Group: r13-one-engine-end."""
import json
import sys
from collections import defaultdict


def rows(path):
    return dict(json.loads(line) for line in open(path) if line.endswith("\n"))


def leaves(a, b, at=""):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted({*a, *b}):
            yield from leaves(a.get(k, "<absent>"), b.get(k, "<absent>"), f"{at}.{k}")
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            yield from leaves(x, y, f"{at}[{i}]")
    elif a != b and not at.endswith(".solve_time_ms"):  # a clock reading, never equal
        yield at, a, b


def num(x):
    try:
        return float.fromhex(x) if isinstance(x, str) else float(x)
    except (ValueError, TypeError):
        return None


def main():
    a, b = rows(sys.argv[1]), rows(sys.argv[2])
    many = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    both = [n for n in a if n in b]
    print(f"{len(both)} houses in both ({len(a)} and {len(b)})")
    parts, count = defaultdict(list), defaultdict(int)
    for name in both:
        if isinstance(a[name], str) or isinstance(b[name], str):
            count["refused"] += 1
            if a[name] != b[name]:
                parts["refused"].append((name, 0.0, "", a[name], b[name], 1))
            continue
        for part in sorted({*a[name], *b[name]}):
            count[part] += 1
            if isinstance(a[name].get(part), str) and a[name].get(part) == b[name].get(part):
                count[part + " raised in both"] += 1
            found = list(leaves(a[name].get(part), b[name].get(part)))
            if found:
                worst = max(found, key=lambda f: abs((num(f[1]) or 0.0) - (num(f[2]) or 0.0)))
                x, y = num(worst[1]), num(worst[2])
                gap = abs(x - y) if x is not None and y is not None else float("nan")
                parts[part].append((name, gap, worst[0], worst[1] if x is None else x, worst[2] if y is None else y, len(found)))
    for part in sorted(count):
        got = parts.get(part, [])
        print(f"{part}: {len(got)} of {count[part]} differ")
        for name, gap, at, x, y, n in sorted(got, key=lambda g: -(g[1] if g[1] == g[1] else 1e9))[:many]:
            print(f"    {name}: {n} leaves, most at {at[:90]}: {str(x)[:110]} -> {str(y)[:110]}")


main()
