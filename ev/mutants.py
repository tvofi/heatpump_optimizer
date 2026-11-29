import subprocess, sys, os, shutil
S = sys.argv[1]; WT = f"{S}/wt"; F = f"{WT}/custom_components/heatpump_optimizer/sysid.py"
orig = open(F).read()
MUTS = {
 "none": None,
 "armable_not_missed": ("waits is None and not probe_missed and probe.learned_max_kw", "waits is None and probe.learned_max_kw"),
 "begin_bounded_mark": ('fits within the comfort bound")\n            experiment.probe_missed = True\n', 'fits within the comfort bound")\n'),
 "may_start_false": ("if experiment.kind == KIND_PROBE and reason == PROBE_FLAT_REASON", "if False and experiment.kind == KIND_PROBE and reason == PROBE_FLAT_REASON"),
 "arm_clear": ("self.probe_missed = self.probe_missed and kind != KIND_FIT", "self.probe_missed = self.probe_missed"),
 "fit_waits_true": ("experiment.config, now, experiment.last_run, learner_samples,\n    ) is None:", "experiment.config, now, experiment.last_run, learner_samples,\n    ) is None or True:"),
}
START = "# --- R10-DRAW-MAP-EVIDENCE part B (design"; END = 'R.section("Room history and the identifiability report")'
for name, m in MUTS.items():
    src = orig
    if m:
        assert src.count(m[0]) == 1, name
        src = src.replace(m[0], m[1])
    open(F, "w").write(src)
    try:
        p = subprocess.run([sys.executable, "tools/audit/seat/features_block.py", "--prelude", f'exec(open("{S}/prelude.py").read())', START, END],
                           cwd=WT, env={**os.environ, "PYTHONPATH": "tests/hastub"}, capture_output=True, text=True)
        out = p.stdout + p.stderr
        open(f"{S}/ev_mut_{name}.log", "w").write(out)
        fails = [l for l in out.splitlines() if "FAIL" in l]
        print(f"MUTANT {name}: rc={p.returncode} " + " | ".join(fails[-6:])[:1500], flush=True)
    finally:
        open(F, "w").write(orig)
