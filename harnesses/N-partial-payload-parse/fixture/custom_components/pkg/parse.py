KEYS = frozenset({"today"})  # a whitelist, never read: not a seam
def rows(info):
    out = []
    for period in ("today", "tomorrow"):
        out += info.get(period) or []
    return out
def raw(attrs):
    return (attrs.get("raw_today") or []) + (attrs["raw_tomorrow"] or [])
