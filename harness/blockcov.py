"""Run one flat test script under coverage with one context per top-level section, then report, per production line,
how many blocks execute it and how much of the script's time those blocks are.

    python3 blockcov.py SCRIPT OUT.json      (cwd: a checkout; PYTHONPATH: tests, tests/hastub)

A mutant of a line can only be killed by a block that executes the line or that reads the file as text; the second kind is
counted by the audit hook: an `open` of a package .py file from a frame outside the import system.
"""
import collections, json, os, runpy, sys, time

import coverage

SCRIPT, OUT = sys.argv[1], sys.argv[2]
PKG = os.path.join(os.getcwd(), "custom_components", "heatpump_optimizer")
cov = coverage.Coverage(data_file=None, source=[PKG], config_file=False)
sys.path.insert(0, os.path.dirname(os.path.abspath(SCRIPT)))
import harness  # noqa: E402

cur, t0, secs, text = "header", time.monotonic(), collections.Counter(), collections.defaultdict(set)


def switch(title):
    global cur, t0
    now = time.monotonic()
    secs[cur] += now - t0
    cur, t0 = title, now
    cov.switch_context(title)


def hook(ev, args):
    if ev != "open" or not isinstance(args[0], str) or not args[0].endswith(".py") or PKG not in os.path.abspath(args[0]):
        return
    f = sys._getframe(1)
    while f:
        n = f.f_code.co_filename
        if "importlib" in n or n.startswith("<frozen"):
            return
        f = f.f_back
    text[cur].add(os.path.relpath(args[0], PKG))


for k, v in list(vars(harness).items()):
    if isinstance(v, type) and "section" in vars(v):
        def wrap(orig):
            def section(self, title, *a, **kw):
                if sys._getframe(1).f_globals.get("__name__") == "__main__" and sys._getframe(1).f_code.co_name == "<module>":
                    switch(title)
                return orig(self, title, *a, **kw)
            return section
        v.section = wrap(v.section)
sys.addaudithook(hook)
cov.start()
cov.switch_context("header")
rc = 0
sys.argv = [SCRIPT]
try:
    runpy.run_path(SCRIPT, run_name="__main__")
except SystemExit as e:
    rc = e.code
switch("end")
cov.stop()
d = cov.get_data()
tot = sum(secs.values())
rows = []
for f in d.measured_files():
    rel = os.path.relpath(f, PKG)
    by = d.contexts_by_lineno(f)
    readers = {c for c, s in text.items() if rel in s}
    for line, cs in by.items():
        if "header" in cs and len(cs) == 1:
            continue
        need = (set(cs) | readers) - {"header", ""}
        rows.append([rel, line, len(need), sum(secs[c] for c in need) / tot])
json.dump(dict(script=SCRIPT, rc=str(rc), secs=secs, rows=rows, text={k: sorted(v) for k, v in text.items()}), open(OUT, "w"))
v = sorted(r[3] for r in rows)
q = lambda p: v[int(p * (len(v) - 1))] if v else float("nan")
print(f"RESULT {SCRIPT} rc={rc} wall={tot:.0f}s blocks={len(secs)} lines={len(rows)} share of time p20={q(.2):.3f} p50={q(.5):.3f} p80={q(.8):.3f} mean={sum(v)/max(1,len(v)):.3f}")
