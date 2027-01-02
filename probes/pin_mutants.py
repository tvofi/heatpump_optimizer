"""The decisions the group's pins of tests/guard_pins.py name, each changed, against those pins alone.

usage: pin_mutants.py <tree to change in place>
"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
tree = sys.argv[1]
PKG = "custom_components/heatpump_optimizer/"
O, T = PKG + "optimizer.py", PKG + "tariff.py"
SITES = [
    (O, "if incumbent.requirement is None or not duty_legs.switch_weight(", "if incumbent.requirement is None and not duty_legs.switch_weight("),
    (O, "switch_weight(shipped, tank, stops, p_max, floor, _leg_rule(opt)) > 0:", "switch_weight(shipped, tank, stops, p_max, floor, _leg_rule(opt)) >= 0:"),
    (O, "if incumbent.requirement is None or not duty_legs.switch_weight(", "if not duty_legs.switch_weight("),
    (O, "if not _failed(candidate.status) and _hot_water_better(opt, h, plan.draw_rates, incumbent, candidate):",
        "if not _failed(candidate.status) or _hot_water_better(opt, h, plan.draw_rates, incumbent, candidate):"),
    (O, "if step < _DESCENDED_PRICING_ROUNDS else replace(", "if step <= _DESCENDED_PRICING_ROUNDS else replace("),
    (O, "if _failed(kept.plan.status) and not _failed(plan.status):", "if _failed(kept.plan.status) or not _failed(plan.status):"),
    (O, "if _failed(kept.plan.status) and not _failed(plan.status):", "if False:"),
    (O, "if not _failed(cand.plan.status) and _hot_water_better(", "if not _failed(cand.plan.status) or _hot_water_better("),
    (O, "if np.allclose(walked[1], prior[1], atol=1e-4) and np.allclose(walked[2], prior[2], atol=1e-6):",
        "if np.allclose(walked[1], prior[1], atol=1e-4) or np.allclose(walked[2], prior[2], atol=1e-6):"),
    (O, "if np.allclose(replanned.schedule, dhw_power, atol=1e-4):", "if False:"),
    (O, "if descent or not cost > 0:", "if not cost > 0:"),
    (O, "if dhw_pins is not None and req is not None:", "if dhw_pins is not None:"),
    (T, "    if bill.distinct_days:\n        excess = _day_peaks(", "    if False:\n        excess = _day_peaks("),
    (T, "    k = max(1, min(int(bill.peaks_averaged), excess.size))", "    k = min(int(bill.peaks_averaged), excess.size)"),
    (T, "    k = max(1, min(int(bill.peaks_averaged), excess.size))", "    k = max(1, int(bill.peaks_averaged) + 1)"),
]


def run():
    done = subprocess.run([sys.executable, os.path.join(HERE, "pins.py"), tree], capture_output=True, text=True, timeout=120)
    said = done.stdout + done.stderr
    bad = [x.strip()[:110] for x in said.splitlines() if x.startswith("FAIL")]
    total = [x for x in said.splitlines() if x.startswith("PINS")]
    return total[0] if total else "raised " + (said.strip().splitlines() or [""])[-1][:120], bad


for path, old, new in SITES:
    full = os.path.join(tree, path)
    kept = open(full).read()
    n = kept.count(old)
    if n != 1:
        print(f"SKIP {n} places: {old[:80]}", flush=True)
        continue
    open(full, "w").write(kept.replace(old, new))
    try:
        total, bad = run()
    finally:
        open(full, "w").write(kept)
    print(("killed   " if bad or total.startswith("raised") else "SURVIVES ") + new.strip().replace("\n", " ")[:95] + " | " + total + " " + str(bad), flush=True)
print("done", *run(), flush=True)
