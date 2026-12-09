"""Drive the coil-wood pairing span of tests/features_model.py (R11-NIGHTLY-COLD-RANK P1).

    python3 dev/audit/harnesses/coil_wood_pairing.py live     # the span as landed
    python3 dev/audit/harnesses/coil_wood_pairing.py forced   # three arms, the both arm shipped
    python3 dev/audit/harnesses/coil_wood_pairing.py mutants  # the pairing's hand mutants

Run from the repository root, under
tools/audit/seat/cloud-setup.sh --kernels for the per-kernel figures. The span
is cut from the script by its section title and run alone behind the script's
own import header, so the driver measures the landed text, never a copy.
`live` prints the pairing (gaps and the build site of P, B and Q). `forced`
runs _lowest_arm with branch=True and _better_objective returning its left
argument, so the both arm ships and _UNPRICED runs last, and prints beside it
main's old pairing (the last build whose schedule equals the published one).
`mutants` applies each mutant the design names and prints KILLED or SURVIVED
with the checks that went red.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path



def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(__file__)
SCRIPT = ROOT / "tests" / "features_model.py"
TITLE = 'R.section("The DHW planner prices the coil at the published plan\'s wood'

FORCED = (
    "def _wf_lowest_spy(*a, **k):\n    out = _wf_real_lowest(*a, **k)\n",
    "_wf_real_better = _wf_mod._better_objective\n\n\n"
    "def _wf_lowest_spy(opt, through, branch):\n"
    "    _wf_mod._better_objective = lambda left, right: left\n"
    "    try:\n        out = _wf_real_lowest(opt, through, True)\n"
    "    finally:\n        _wf_mod._better_objective = _wf_real_better\n",
)
REPORT = """
print("LIVE", _wf_why, [b.site for b in _wf_builds], "walks", len(_wf_walks))
_old_s = np.asarray(_wf_res.dhw_power_schedule, float)
_old = [b for b in _wf_builds if np.shape(b.schedule) == _old_s.shape and np.array_equal(b.schedule, _old_s)]
_old_w = [w for w in _wf_walks
          if np.array_equal(np.asarray(w.out[4], float), np.asarray(_wf_res.dhw_temp_trajectory, float))]
if _old and _old_w and _old[-1].wood is not None:
    print("OLD-PAIRING", _old[-1].site, "matches", len(_old),
          "wood gap %.4f K" % float(np.max(np.abs(np.asarray(_old[-1].wood) - _old_w[-1].read))),
          "is P:", _old[-1] is _wf_pair(_wf_builds, _wf_joints, _wf_walks, _wf_shipped[-1])[0])
"""
MUTANTS = {
    "B matched by value, not identity": (
        "[x for x in builds if x.schedule is dhw_in]",
        "[x for x in builds if np.array_equal(x.schedule, dhw_in)]"),
    "step 4 (the kept replan) deleted": ("        p = q\n", "        pass\n"),
    "the adoption tolerance always true": (
        "and np.allclose(q.schedule, b.schedule, atol=_WF_ADOPT_ATOL)):", "and True):"),
    "the build's draws window taken as the last call": (
        "return inside[0] if len(inside) == 1 else None", "return calls[end - 1] if end else None"),
    "the published walk taken as the last walk": (
        'walk, why = _wf_one([w for w in walks if w.out is shipped.walk], "published walks")',
        "walk, why = walks[-1], None"),
}


def _span(src: str) -> tuple[str, str]:
    """(import header, the span) of the script's text."""
    start = src.index(TITLE)
    nxt = src.find("\nR.section(", start + 1)
    end = src.index("\nsys.exit(R.close(", start) if nxt < 0 else nxt
    header = src[: src.index("\nR = Results(")]
    return header, src[start:end]


def _run(body: str) -> subprocess.CompletedProcess:
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "coil_wood_probe.py"
        p.write_text(body)
        env = {**os.environ, "PYTHONPATH": os.pathsep.join(
            [str(ROOT / "tests" / "hastub"), str(ROOT / "tests"), os.environ.get("PYTHONPATH", "")])}
        return subprocess.run([sys.executable, str(p)], capture_output=True, text=True,
                              cwd=ROOT / "tests", env=env)


def _probe(header: str, span: str, tail: str = "") -> str:
    return f'{header}\nR = Results("coil-wood pairing")\n{span}\n{tail}\nsys.exit(R.close("COIL-WOOD"))\n'


def main(mode: str) -> int:
    header, span = _span(SCRIPT.read_text())
    if mode == "forced":
        if span.count(FORCED[0]) != 1:
            print("REFUSED: the _lowest_arm spy is not in the span")
            return 2
        span = span.replace(FORCED[0], FORCED[1])
    if mode in ("live", "forced"):
        r = _run(_probe(header, span, REPORT))
        print(r.stdout[-3000:] + r.stderr[-2000:])
        return r.returncode
    if mode == "mutants":
        rc = 0
        for name, (a, b) in MUTANTS.items():
            if span.count(a) != 1:
                print("REFUSED", name, ": the mutated text is not in the span once")
                rc = 2
                continue
            r = _run(_probe(header, span.replace(a, b)))
            red = [ln.strip()[5:120] for ln in r.stdout.splitlines() if ln.strip().startswith("FAIL")]
            print("KILLED" if r.returncode else "SURVIVED", name, "|", red)
            rc |= 0 if r.returncode else 1
        return rc
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ""))
