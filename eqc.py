"""eqc.py <tree>: repr of (mean kW, starts) for every held-return run of 2 minutes and more, all phases, on three pumps."""
import os
import sys

root = sys.argv[1]
os.chdir(root)
for q in ("dev/audit/harnesses", "tests", "tests/hastub", "custom_components"):
    sys.path.insert(0, os.path.join(root, q))
sys.argv = sys.argv[:1]
import m4_rate as r  # noqa: E402
import plants  # noqa: E402

inner = plants._fb_meter


def warm(coord, minute, meter, drawn, held):
    """The meter's pace is known when the run starts, as in m4_rate.py, whose runs open 30 minutes in."""
    if minute == 0:
        rate = getattr(plants._fb_pa.state_for(coord), "meter", None)
        if rate is not None:
            rate.gaps.extend([(meter[1] * 60.0, False)] * 2)
            rate.late = True
    return inner(coord, minute, meter, drawn, held)


plants._fb_meter = warm


def phases(n):
    return range(n) if n <= 6 else (0, n // 2, n - 1)


for lo, hi, lvl, meters in ((1.0, 4.0, 2.5, (2, 3, 4, 5, 6, 10)), (1.2, 6.0, 1.2, (2, 3, 5, 10)), (1.2, 6.0, 3.0, (2, 3, 5, 10))):
    r.m4.F_KW, r.m4.P_KW, r.arms.BASE["lvl"] = lo, hi, lvl
    for unit in ("ret_cold", "ret_warm"):
        for n in meters:
            for c in (r.arms.CELLS if hi == 4.0 else [c for c in r.arms.CELLS if c[1] == 0.5]):
                print(hi, lvl, unit, n, c, [r.run(unit, f"hold{n}", c, p) for p in phases(n)], flush=True)
for lvl in (0.53, 0.583, 1.0):
    for sh in (0.5, 1.0, 2.0):
        for n in (2, 3, 5, 10):
            rows = [plants._fb_sim(unit="return", stop_hyst=sh, plan_kw=lvl, meter=("hold", n, p)) for p in phases(n)]
            print("small", lvl, sh, n, [(x["starts"], x["writes"][-3:], sum(t[2] for t in x["trace"])) for x in rows], flush=True)
