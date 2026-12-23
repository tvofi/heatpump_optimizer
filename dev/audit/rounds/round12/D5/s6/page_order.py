"""D5-s6-02: texts that place the round's phases above the group lanes, on a page that draws them below.

Metric: comment units and published sentences of plan_page.py and plan_phases.py that state an order of the phases section,
        the swimlanes and the issues section which the rendered page contradicts.
Key: the offsets of the section headings in the page render() returns, against the order each quoted text states.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s6/page_order.py [--move]
      (--move puts {{phases}} back above the swimlanes in the template, in memory: the phases texts turn true)
Expected: contradicted=6, exact; with --move 1 (the issues section is still not first).
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; linux x86_64, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import re, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).resolve().parent), "tools/audit/seat", "tools/audit"]
import plan_page as PP, plan_phases as PH
from checks import c_page_b as B

ABOVE = [("tools/audit/seat/plan_page.py", "are drawn above the group lanes"),
         ("tools/audit/seat/plan_page.py", "drawn above the lanes"),
         ("tools/audit/seat/plan_phases.py", "draws it above the group lanes"),
         ("tools/audit/seat/plan_phases.py", "group lanes under it")]


def main():
    t0 = time.process_time(), time.thread_time()
    if "--move" in sys.argv:
        t = PP._TEMPLATE.replace("{{phases}}", "", 1)
        PP._TEMPLATE = t.replace("<section>\n  <h2>Swimlanes</h2>", "{{phases}}<section>\n  <h2>Swimlanes</h2>", 1)
    page = B.page(phases=(PH.fixture(), [], "dev/programme/round9/phases.json"))
    at = {k: page.index(v) for k, v in (("lanes", "<h2>Swimlanes</h2>"), ("phases", 'id="phases"'))}
    heads = re.findall(r"<h2>([^<]*)</h2>", page)
    print("headings:", heads[:6])
    bad = 0
    norm = lambda s: re.sub(r"[\s#]+", " ", s)
    for f, q in ABOVE:
        assert norm(q) in norm(Path(f).read_text()), q
        wrong = at["phases"] > at["lanes"]; bad += wrong
        print(("CONTRADICTED" if wrong else "holds"), f, repr(q))
    s = "The fix waves are the group lanes below, on the same time axis"
    wrong = s in page and at["phases"] > at["lanes"]; bad += wrong; published = wrong
    print(("CONTRADICTED" if wrong else "holds"), "published on the page:", repr(s))
    assert "The first section of the page" in norm(PP.issues_section.__doc__)
    wrong = heads[0] != "Projected open issues"; bad += wrong
    print(("CONTRADICTED" if wrong else "holds"), "plan_page.py issues_section: 'The first section of the page'; first is", repr(heads[0]))
    print(f"RESULT contradicted={bad} texts"); print(f"RESULT published_contradicted={int(published)} sentences")
    p, t = time.process_time() - t0[0], time.thread_time() - t0[1]
    print(f"RESULT thread_factor={p / max(t, 1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={dict(l.split() for l in open("/proc/vmstat")).get("pswpin")}")


main()
