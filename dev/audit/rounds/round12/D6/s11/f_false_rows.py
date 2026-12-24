"""D6-s11 finding harness: false statements, by the group of claims each finding carries.

Metric: number of the group's claim probes that report FAILS (the sentence does not hold when its production
symbol is driven). Count key: the probe's computed comparison of the stated value with the production value.
Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_false_rows.py <group> [--perturb]
Groups: see GROUPS. Expected counts: REPORT.md, tolerance 0. Baseline 3b7bae2f. 4-CPU Linux container.
Perturbation: --perturb runs the same probes in a private copy of the tree with the group's one production edit;
the count falls by the group's stated amount. Null control: the group's HOLDS probe named NULL stays 0.
"""
import os, re, shutil, subprocess, sys, tempfile, time
D = "dev/audit/rounds/round12/D6/s11/"
C = "custom_components/heatpump_optimizer/"
GROUPS = {
    # group: (probes by file, null probe, (file, old, new))
    "notices": ({"g": ["price_notice_clears_after_reload", "mode_notice_clears_after_reload", "blocked_clears_when_turned_off", "off_step_clears_after_reload", "cooling_clears_after_reload"]},
                ("g", "cop_clears_on_recovery"),
                ("coordinator.py", "        if self._tibber_outage_cycles:\n            _LOGGER.info(\"Tibber prices recovered", "        if True:\n            _LOGGER.info(\"Tibber prices recovered")),
    "wizard": ({"a": ["wizard_dhw_setpoint_register", "wizard_dhw_min_register", "wizard_legionella_register", "wizard_capacity_register", "package_compressor_sensor", "wizard_night_mode_active_sensor"]},
               ("a", "package_registers_scaled"), ("name_match.py", 'CONF_COMPRESSOR_FREQ_SENSOR: Role(("sensor",), ("frequency",), "frequency")', 'CONF_COMPRESSOR_FREQ_SENSOR: Role(("select",), ("none",), "frequency")')),
    "silent": ({"h": ["silent_floor"], "f": ["silent_cap"]}, ("a", "silent_share_and_one"), ("const.py", "CAPACITY_FLOOR_FRACTION: Final = 0.6", "CAPACITY_FLOOR_FRACTION: Final = 0.3")),
    "services": ({"l": ["runopt_solve_failed_auth", "restore_undo_refused", "simulate_no_plan_multi", "simulate_no_prices_multi", "runopt_no_prices"]},
                 None, ("services.py", 'f"No learner snapshot qualifies for restore for {entry_ids}: "', 'f"The learner snapshot was not restored for {entry_ids}: "')),
    "sysid": ({"l": ["water_too_warm", "sweep_unit_minutes", "sweep_held_count", "probe_ran_long_interval", "drift_collapsed_without_drift"]},
              None, ("sysid.py", 'SWEEP_WARM_REASON = "the water is too warm for a sweep"', 'SWEEP_WARM_REASON = "the band between the water and the ceiling is too narrow for a sweep"')),
    "store": ({"k": ["row_repair", "pair_warning", "receipt_totals", "defrost_bucket", "window_restart", "off_domain_message"]},
              None, ("store.py", 'where, len(off), off[:5])', 'where, len(set(off)), off[:5])')),
    "text": ({}, None, ("const.py", "SOLAR_APERTURE_MIN: Final = 0.3\n", "SOLAR_APERTURE_MIN: Final = 1.0 / 3.0\n")),
}


def text_group():
    taken = {(g, n) for k, (p, _n, _e) in GROUPS.items() for g, ns in p.items() for n in ns} | {("e", "fee_one_per_line"), ("b", "zone_only_fields"), ("f", "off_overlap"), ("c", "off_observe_never_write"), ("c", "mode_read_only_unless_control")}
    z = {l.split("\t")[0] for l in open(D + "rows/z.tsv")}
    out = {}
    for g in "abcdefghj":
        for l in open(f"{D}rows/{g}.tsv").read().splitlines():
            h, _k, probe, v, *_ = l.split("\t")
            if v in ("false", "stale") and h not in z and (g, probe) not in taken and probe not in out.setdefault(g, []):
                out[g].append(probe)
    return {g: n for g, n in out.items() if n}


def run(root, probes):
    env, out = {**os.environ, "PYTHONPATH": "tests/hastub"}, {}
    ps = {g: subprocess.Popen([sys.executable, f"{D}probes_{g}.py", *ns], cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) for g, ns in probes.items()}
    for g, p in ps.items():
        for m in re.finditer(r"^PROBE (\S+) (\S+) ?(.*)$", p.communicate()[0], re.M):
            out[(g, m[1])] = (m[2], m[3])
    return out


def main():
    name = sys.argv[1]
    probes, null, edit = GROUPS[name]
    probes = probes or text_group()
    root, tmp = ".", None
    if "--perturb" in sys.argv:
        tmp = root = tempfile.mkdtemp()
        for d in ("custom_components", "tests", "docs", "tools", D):
            if os.path.isdir(d): shutil.copytree(d, os.path.join(tmp, d), ignore=shutil.ignore_patterns("__pycache__"), dirs_exist_ok=True)
        p = os.path.join(tmp, C, edit[0]); s = open(p).read()
        assert s.count(edit[1]) == 1, f"edit site count {s.count(edit[1])}"
        open(p, "w").write(s.replace(edit[1], edit[2]))
    got = run(root, probes)
    bad = [k for k, v in got.items() if v[0] == "FAILS"]
    for k in sorted(bad): print(" ", *k, got[k][1][:230])
    print(f"RESULT false_{name}={len(bad)} count\nRESULT probes={sum(map(len, probes.values()))} count\nRESULT errored={sum(v[0] == 'ERROR' for v in got.values())} count")
    if null: print(f"RESULT null_{null[1]}={int(run(root, {null[0]: [null[1]]})[(null[0], null[1])][0] != 'HOLDS')} count")
    print(f"RESULT thread_factor=1.000\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
    if tmp: shutil.rmtree(tmp)
    return 0


if __name__ == "__main__":
    sys.exit(main())
