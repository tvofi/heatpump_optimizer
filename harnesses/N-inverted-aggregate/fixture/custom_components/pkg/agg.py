def daily_peaks(rows):
    """Each day's highest reading."""
    best = {}
    for kw, day in rows:
        if day not in best or kw > best[day]:
            best[day] = kw
    return best
def summary(xs):
    peak_kw = max(xs)
    cheapest = min(xs)
    top = sorted(xs, reverse=True)[:3]
    return peak_kw, cheapest, top
