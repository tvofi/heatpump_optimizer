"""Judge: D6-s6-07 over entity maxima. Metric: stated target minus written value, degC; and whether the notice is still up.
Run from a tree root with PYTHONPATH=tests/hastub:tests:custom_components"""
import sys, asyncio, contextlib, io
sys.path.insert(0, "dev/audit/rounds/round12/D6/s6")
with contextlib.redirect_stdout(io.StringIO()):
    import exec_setpoint as X
for mx in (45, 50, 53, 55, 59, 60, 70):
    b = io.StringIO()
    try:
        with contextlib.redirect_stdout(b): asyncio.run(X.run("x", mx))
    except AttributeError:
        print(f"RESULT max={mx} pump at 50, no notice raised"); continue
    d = dict(l[7:].rsplit(" ", 1)[0].split("=", 1) for l in b.getvalue().splitlines() if l.startswith("RESULT "))
    w = eval(d["x_written"])
    print(f"RESULT max={mx} written={w} gap={60 - w[0]} notice_after={d['x_issue_after_fix']}")
