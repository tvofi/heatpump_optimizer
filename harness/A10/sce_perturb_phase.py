#!/usr/bin/env python3
"""A10 C1: tests/features.py's R10-START-COUNTER-EDGES perturbation comment names
the on phase its stop falls in ("40 minutes into the <ordinal> on phase").
Evaluates the fixture's own literals (_SCE_PHASES, the perturb= tuple of
_sce_perturbed, DEFAULT_OPTIMIZATION_INTERVAL) with _sce_meter_trace's rule
(perturb[0] is an absolute minute from the trace start) and reports which on
phase the stop window lies in. Null control: the same comment's other claim,
"between two refreshes", on the same numbers."""
import argparse, ast, re, sys
from pathlib import Path
ORD = {"first": 1, "second": 2, "third": 3}
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
root = Path(a.root)
src = (root / "tests/features.py").read_text()
lines = src.splitlines()
# the trace rule, read from the function it is applied by
assert "perturb[0] * 60 <= s < (perturb[0] + perturb[1]) * 60" in src
assert "t, refresh_at = 0, _SCE_PERIOD_S" in src
phases_src = re.search(r"^_SCE_PHASES = (\[.*\])$", src, re.M).group(1)
phases = eval(phases_src, {"_SCE_ON_KW": 2.0})
pert = eval(re.search(r"^_sce_perturbed = _sce_meter_trace\(_SCE_PHASES, perturb=(\(.*?\))\)$", src, re.M).group(1))
k = next(i for i, l in enumerate(lines) if l.startswith("# The perturbation: one stop and restart inside one refresh period"))
text = " ".join(l.lstrip("# ") for l in lines[k:k + 3] if l.startswith("#"))
said = ORD[re.search(r"into the (\w+) on phase", text).group(1)]
start, stop = pert[0], pert[0] + pert[1]
t, on_idx, phase_on = 0, 0, None
for minutes, kw in phases:
    if kw > 0:
        on_idx += 1
    if t <= start < t + minutes:
        phase_on = on_idx if kw > 0 else 0
        into = start - t
    t += minutes
cons = {}
exec(re.search(r"^DEFAULT_OPTIMIZATION_INTERVAL.*$", (root / "custom_components/heatpump_optimizer/const.py").read_text(), re.M).group(0).replace(": Final", ""), cons)
period = cons["DEFAULT_OPTIMIZATION_INTERVAL"]
between = int(start // period == (stop - 1e-9) // period and start % period != 0)
print(f"  phases {phases}; stop window minutes [{start}, {stop}); falls in on phase #{phase_on}, {into} min in; comment says #{said}")
print(f"RESULT on_phase_of_stop={phase_on}")
print(f"RESULT comment_on_phase={said}")
print(f"RESULT mismatch={int(phase_on != said)}")
print(f"RESULT null_between_refreshes={between}")
