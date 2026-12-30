"""One facts row per 6-hour point of rounds 10 to 12, read by one_date.closing_facts itself. From a full clone's root:
extract.py <folder of one_date.py> > points.json. Nothing here reads a state later than the point's own clock."""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.abspath(sys.argv[1]))
import one_date as O

ROUNDS = {10: ("refs/tags/archive/handoff/audit-r10-roster", "v10.0.0"), 11: ("origin/handoff/audit-r11-roster", "v11.0.0"),
          12: ("origin/handoff/audit-r12-roster", None)}
STEP = 6 * 3600


def one(n):
    ref, tag = ROUNDS[n]
    H = O.history(".", ref, n)
    close = int(O.git(".", "log", "-1", "--format=%ct", tag)) if tag else None
    M, out, t = O.merges(".", 1791763200), [], (H[0][0] // STEP + 1) * STEP
    first, cache = t, {}
    while t < (close or H[-1][0] + STEP):
        f = {"round": n, "close": close, "full_window": H[0][0] <= t - 72 * 3600}
        for arm in O.READINGS:
            f[arm] = O.closing_facts(".", ref, n, t, arm, H, M, cache, first)
        out.append(f)
        t += STEP
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as e:
        rows = [r for x in e.map(one, ROUNDS) for r in x]
    print("[" + ",\n".join(json.dumps(r) for r in rows) + "]")
