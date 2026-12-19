import sys, itertools, io, contextlib
sys.path[:0] = ["tests/hastub", "tests", "."]
with contextlib.redirect_stdout(io.StringIO()):
    import guard_pins as g
for sb, tz, mold, od in itertools.product([None, "holiday", "away"], [False, True], [None, 17.0, 18.5], [5.0, 0.0, -10.0, None]):
    try: r = g._srr_rails(sb, two_zone=tz, mold=mold, outdoor=od)
    except Exception as e: r = ("EXC", type(e).__name__, str(e)[:80])
    print(f"setback={sb} two_zone={tz} mold={mold} outdoor={od} -> {r}")
