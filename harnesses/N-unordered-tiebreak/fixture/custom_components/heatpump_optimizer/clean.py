"""Null-control fixture: every set is consumed through a total order or an order-insensitive form."""
def pick(codes: list[str]) -> str:
    return max(sorted(set(codes)), key=codes.count)


def names(a: set[str]) -> list[str]:
    s = set(a) | {"x"}
    if "x" in s and len(s) > 1:
        return sorted(s)
    return [n for n in sorted(s)]


def total(xs):
    seen = set(xs)
    n = 0
    for x in seen:
        n += 1
    return n, any(x for x in seen), min(seen)
