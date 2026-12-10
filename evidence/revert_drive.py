#!/usr/bin/env python3
"""Reviewer-built driver: apply each LINE_REVERT spec from vacuous_probe --spec-out,
run the file's closure scripts (python only, priority first, 4 in parallel), first
failing script = KILLED; none fails = SURVIVED. Restores the file after each mutant."""
import json, os, subprocess, sys, concurrent.futures as cf

WT, SPEC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
PRIO = ["tests/features_inputs.py", "tests/features_model.py", "tests/features_surface.py",
        "tests/features.py", "tests/features_actuation.py", "tests/features_plan.py",
        "tests/config_flow_steps.py", "tests/golden.py", "tests/entities.py"]
EXTRA = ["tests/plants.py", "tests/replay.py", "tests/block_duty.py", "tests/cycle_lane.py", "tests/boost_duration.py", "tests/guard_pins.py"]
SKIP = {"tests/features.py", "tests/arch_score_head.py", "tests/doc_claims.py", "tests/env_drift.py",
        "tests/deployment_shape.py", "tests/mutation_table.py", "tests/closure.py"}
clos = json.load(open(os.path.join(WT, "tests/closures.json")))["closures"]
env = dict(os.environ, PYTHONPATH="tests/hastub", OPENBLAS_CORETYPE="Haswell")
specs = json.load(open(SPEC))
out = open(OUT, "a")

def run(script):
    try:
        r = subprocess.run([sys.executable, script], cwd=WT, env=env, capture_output=True,
                           text=True, timeout=900)
        return script, r.returncode, (r.stdout + r.stderr)[-300:]
    except subprocess.TimeoutExpired:
        return script, "timeout", ""

for s in specs:
    path = os.path.join(WT, s["file"])
    src = open(path).read()
    if src.count(s["old"]) != 1:
        print(f"{s['name']} UNAPPLIED count={src.count(s['old'])}", file=out, flush=True); continue
    scripts = [k for k, v in clos.items() if s["file"] in v and k.endswith(".py") and k not in SKIP]
    scripts = [p for p in PRIO if p in scripts] + [p for p in EXTRA if p in scripts]
    open(path, "w").write(src.replace(s["old"], s["new"]))
    verdict = None
    tos = []
    try:
        for i in range(0, len(scripts), 4):
            with cf.ThreadPoolExecutor(4) as ex:
                res = list(ex.map(run, scripts[i:i + 4]))
            fails = [r for r in res if r[1] not in (0, "timeout")]
            tos.extend(r[0] for r in res if r[1] == "timeout")
            if fails:
                f = fails[0]
                verdict = f"KILLED by {f[0]} rc={f[1]} :: {f[2].strip().splitlines()[-1] if f[2].strip() else ''}"
                break
    finally:
        open(path, "w").write(src)
    print(f"{s['name']} {verdict or 'SURVIVED over ' + str(len(scripts)) + ' scripts' + (' (timeout: ' + ','.join(tos) + ')' if tos else '')}", file=out, flush=True)
print("DONE", file=out, flush=True)
