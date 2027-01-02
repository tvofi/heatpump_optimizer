"""My own mutants of what the group changed, each against named sections of the test scripts run alone.

usage: mutants.py <tree to change in place> [name,...]
"""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
tree = sys.argv[1]
only = set(sys.argv[2].split(";")) if len(sys.argv) > 2 else None
C = "custom_components/heatpump_optimizer/"
GROUP = ("features_plan", "R13-SEAM-SOLVE-RECORD")
DAY = ("features", os.environ.get("DAY_SECTION", "#2257"))
FIT = ("features_plan", os.environ.get("FIT_SECTION", "what-if"))
MUTANTS = {
    "none": (None, None, None, 0, [GROUP, FIT]),
    "first end, not the lowest": (C + "optimizer.py", "lowest = 0 if len(ends) == 1 else int(", "lowest = 0 and int(", 1, [GROUP]),
    "ends dropped where peaks tie": (C + "optimizer.py", "res.ends if opt.config.start_price > 0 or _peaks_can_tie(opt) else res.x", "res.ends if opt.config.start_price > 0 else res.x", 1, [GROUP]),
    "no smooth descent where peaks tie": (C + "optimizer.py", "if not (_engaged(opt) or _peaks_can_tie(opt)):", "if not _engaged(opt):", 1, [GROUP]),
    "as many days as peaks count as a tie": (C + "optimizer.py", "+ 1.0 > cfg.peak_count)", "+ 1.0 >= cfg.peak_count)", 1, [GROUP]),
    "approach left out of every descent": (C + "optimizer.py", "received = space if descent and _engaged(opt) else", "received = space if descent else", 1, [GROUP]),
    "several peaks ranked by the smooth sum": (C + "tariff.py", "if k != 1 or x.shape[1] <= k:", "if x.shape[1] <= k:", 1, [GROUP]),
    "reference without the hour, framed": (C + "optimizer.py", "h.initial_state, h.dt, h.comfort_targets, step_hours=h.step_hours)\n    baseline_cost", "h.initial_state, h.dt, h.comfort_targets)\n    baseline_cost", 1, [GROUP]),
    "reference day without the hour": (C + "optimizer.py", re.compile(r"(_compute_baseline_power\(weather, inputs\.state, dt, comfort(?:, start=settled)?), step_hours=hours\)"), r"\1)", 2, [GROUP]),
    "what-if's reference without the hour": (C + "whatif.py", "h.comfort_targets, step_hours=h.step_hours)", "h.comfort_targets)", 1, [GROUP, FIT]),
    "end read off the shipped levels": (C + "optimizer.py", "tracks = ref.walk_of(heat_space)", "tracks = ref.walk_of(optimal_power)", 1, [GROUP]),
    "re-plan given up leaves its limits": (C + "optimizer.py", 'co-optimization pass skipped: %s", err)\n\n        return incumbent', 'co-optimization pass skipped: %s", err)\n\n        return replace(incumbent, requirement=requirement)', 1, [GROUP]),
    "re-plan that repeats leaves its limits": (C + "optimizer.py", "if np.allclose(replanned.schedule, dhw_power, atol=1e-4):\n                return incumbent", "if np.allclose(replanned.schedule, dhw_power, atol=1e-4):\n                return replace(incumbent, requirement=requirement)", 1, [GROUP]),
    "a failed solve scores nothing": (C + "optimizer.py", 'status=f"failed ({e})", objective_value=math.inf', 'status=f"failed ({e})", objective_value=0.0', 1, [GROUP]),
    "upper slab left out of the end": (C + "optimizer.py", "for mass, track, cap in stores(zone_table(params)))", 'for mass, track, cap in stores(zone_table(params)) if track != "upper_slab")', 1, [GROUP]),
}


def run(where):
    script, title = where
    try:
        done = subprocess.run([sys.executable, os.path.join(HERE, "section.py"), tree, script, title], capture_output=True, text=True, timeout=240)
    except subprocess.TimeoutExpired:
        return "timeout"
    out = done.stdout + done.stderr
    line = next((x for x in out.splitlines() if x.startswith("SECTION")), None)
    bad = [x.strip()[:150] for x in out.splitlines() if re.match(r"\s*(FAIL|not ok)", x)]
    return f"{line.split(':', 2)[-1].strip() if line else 'raised: ' + out.strip().splitlines()[-1][:150]} {bad}"


for name, (path, old, new, times, sections) in MUTANTS.items():
    if only and name not in only:
        continue
    kept = None
    if path:
        full = os.path.join(tree, path)
        kept = open(full).read()
        text, n = (old.subn(new, kept) if isinstance(old, re.Pattern) else (kept.replace(old, new), kept.count(old)))
        if n != times:
            print(f"{name}: NOT APPLIED, {n} places", flush=True)
            continue
        open(full, "w").write(text)
    try:
        for where in sections:
            print(f"{name} | {where[1]} | {run(where)}", flush=True)
    finally:
        if kept is not None:
            open(full, "w").write(kept)
