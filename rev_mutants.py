"""Reviewer's targeted mutants over the diff's production lines; drives a slice of tests/features_model.py (lines 12718-13052 and what they need).
argv: <tree> <slice> <k> <n>: every n-th mutant from k, in a tree of its own."""
import os, subprocess, sys
tree, sl, k, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
E, M, H, T = "emitter_learning.py", "emitters.py", "heat_energy.py", "thermal_learning.py"
MUT = [
 ("start is 1 (the fault)", E, "    return min(max(nameplate / first, START_MIN), START_MAX)", "    return 1.0"),
 ("start at 0.7 of the nameplate", E, "    return min(max(nameplate / first, START_MIN), START_MAX)", "    return 0.7 * min(max(nameplate / first, START_MIN), START_MAX)"),
 ("prior SD absolute", E, "inv_var = 1.0 / (PRIOR_REL_SD * prior_scales) ** 2", "inv_var = 1.0 / (PRIOR_REL_SD * np.ones(len(prior_scales))) ** 2"),
 ("no low-sample error", E, "return STORE_ERR_DRAW_FRAC * max(0.0, expected_kwh - measured_kwh)", "return 0.0 * measured_kwh"),
 ("low-sample error doubled", E, "return STORE_ERR_DRAW_FRAC * max(0.0, expected_kwh - measured_kwh)", "return 2.0 * STORE_ERR_DRAW_FRAC * max(0.0, expected_kwh - measured_kwh)"),
 ("low-sample error signed", E, "return STORE_ERR_DRAW_FRAC * max(0.0, expected_kwh - measured_kwh)", "return STORE_ERR_DRAW_FRAC * abs(expected_kwh - measured_kwh)"),
 ("moved store: first sample whole", E, "        kept = (max(count, 1) - 1 + first) / max(count, 1)", "        kept = 1.0"),
 ("moved store: every sample as the first", E, "        kept = (max(count, 1) - 1 + first) / max(count, 1)", "        kept = first"),
 ("moved store: not moved", E, '        if "seed_position" not in raw:', "        if False:"),
 ("moved store: seed ignored", E, "prior if seed_flag else None, max(0, cnt)", "None, max(0, cnt)"),
 ("moved store: seed bend off", E, 'raw.get("seed_position", float(seed_flag))', 'raw.get("seed_position", 0.0)'),
 ("evidence always 1", E, "        return 1.0 - (1.0 - self.seed_position) / max(known, 1.0)", "        return 1.0"),
 ("evidence always 0", E, "        return 1.0 - (1.0 - self.seed_position) / max(known, 1.0)", "        return 0.0"),
 ("evidence by smallest direction", E, "np.outer(sd, sd))[-1])", "np.outer(sd, sd))[0])"),
 ("group bend back", E, "first_values=((kind, float(ua1), 0.0),),", "first_values=((kind, float(ua1), LAWS[kind].bend),),"),
 ("group start 1", E, "            start=_start_scale(nameplate, float(ua1)),", "            start=1.0,"),
 ("plan-only hot water is 0 (the fault)", H, "return 0.0 if ran_hot_water(a) and a.space <= 0.0 else", "return 0.0 if a.dhw > 0.0 and a.space <= 0.0 else"),
 ("seen hot water unknown", H, "return 0.0 if ran_hot_water(a) and a.space <= 0.0 else", "return None if ran_hot_water(a) and a.space <= 0.0 else"),
 ("zero reading unknown", H, "    if heat_kw is None or heat_kw <= 0.0:\n        return heat_kw\n    return 0.0 if", "    if heat_kw is None:\n        return heat_kw\n    return 0.0 if"),
 ("window kept without an answer", E, "    if s.pump_heat_kw is not None and (s.has_heat_meter or not s.pump_on):", "    if s.has_heat_meter or (not s.pump_on and s.pump_heat_kw is not None):"),
 ("unseen duty trusted", E, 'and ("seed_position" in raw or not duty_unseen)', "and True"),
 ("unseen duty always dropped", E, 'and ("seed_position" in raw or not duty_unseen)', "and not duty_unseen"),
 ("duty_unseen without a meter test", T, '"duty_unseen": install.measured_heat and not install.duty_named', '"duty_unseen": not install.duty_named'),
 ("new nameplate not followed", E, "            self._follow_start(start)", "            pass"),
 ("new nameplate drops samples", E, "self.A - a0 + a1, self.B - b0 + b1, start", "a1, b1, start"),
 ("changed zone restarts at 1", E, "            self._prior_scales[i] = specs[i].start", "            self._prior_scales[i] = 1.0"),
 ("bounds not widened above", E, "SCALE_MAX * np.maximum(1.0, self._prior_scales))", "np.full(len(self._prior_scales), SCALE_MAX))"),
 ("bounds not widened below", E, "SCALE_MIN * np.minimum(1.0, self._prior_scales)", "np.full(len(self._prior_scales), SCALE_MIN)"),
 ("plan's bend whole at once", M, "            [LAWS[one.kind].bend * e for _, one, _, _ in entries],\n            True,\n        )\n    if e <= 0.0:", "            [LAWS[one.kind].bend for _, one, _, _ in entries],\n            True,\n        )\n    if e <= 0.0:"),
 ("published before any sample", E, "if informed else ((), 0.0)", "if True else ((), 0.0)"),
 ("diagnostics on the whole bend", E, "room_c + 2.0 if sp.has_slab else None, 1.0, self.evidence)", "room_c + 2.0 if sp.has_slab else None, 1.0, 1.0)"),
 ("day: no low-use error", E, "+ _unsure_kwh(used, h_k * float(self.scales[k])) ** 2) * DAY_CORR_FACTOR", ") * DAY_CORR_FACTOR"),
 ("group nameplate equal shares", M, "nameplate_ua(p) * (group.emitter_share / total)", "nameplate_ua(p) * (1.0 / len(p.zone_groups))"),
 ("start floor 0.1", E, "START_MIN, START_MAX = 1e-3, 1e3", "START_MIN, START_MAX = 0.1, 1e3"),
 ("start ceiling 5", E, "START_MIN, START_MAX = 1e-3, 1e3", "START_MIN, START_MAX = 1e-3, 5.0"),
 ("fresh seed position 0", E, 'True, min(1.0, float(raw_evidence["position"]))', "True, 0.0"),
]
env = {**os.environ, "PYTHONPATH": "tests/hastub", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
for i, (what, f, old, new) in enumerate(MUT):
    if i % n != k: continue
    path = f"{tree}/custom_components/heatpump_optimizer/{f}"; src = open(path).read()
    if src.count(old) != 1: print(f"ANCHOR x{src.count(old)}  {what}", flush=True); continue
    try:
        open(path, "w").write(src.replace(old, new))
        r = subprocess.run([sys.executable, sl], cwd=tree, env=env, capture_output=True, text=True)
    finally: open(path, "w").write(src)
    red = [l.strip()[6:96] for l in r.stdout.splitlines() if l.startswith("  FAIL")]
    print(f"{'killed' if red or 'SLICE-END' not in r.stdout else 'SURVIVED'} {len(red):2}  {what}  :: {red[0] if red else ('' if 'SLICE-END' in r.stdout else 'raised ' + r.stderr.strip().splitlines()[-1][:80])}", flush=True)
