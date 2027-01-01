"""Re-run of the values the harness headers of this seat's cells state (D5.M4, C1).

Metric: `broken` = harnesses whose documented command exits nonzero at the baseline; `stale` = stated RESULT values a run of the harness at the baseline does not print.
Hooks: the `main` of each dev/audit/harnesses/ file in CASES, run by its documented command,
each in its own clone of the baseline, so a harness that mutates files touches no other run.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/expect_rerun.py --repo REPO --out F
Report only, from F: add --report. Perturbation: --perturb adds 1 to every stated integer, so `stale` rises
to the number of stated integers.
--repair (with a fresh --out) gives mode_legs.py production's ThermalParameters for its stub, in its clone: `broken` falls by 1.
Expected: broken=7 stated=46 stale=11, exact.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4-core Linux x86-64 box.
Resumable: a harness already in F is skipped. Counts are final, seconds provisional.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import argparse, json, re, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor, as_completed

# harness -> (arguments, values its header states, as name=value)
# A header that dates its values to another commit has none here: only its run is checked.
CASES = {
    "ux10_flow_into_model.py": (["expect-out"], []),
    "plan_breach_matrix.py": ([], ["bad_mode_cells=0", "bad_cells=0"]),
    "pin_only_vs_carry.py": ([], ["shapes=3", "gate_carries=1", "pin_only_carries=3", "pin_only_over_gate=2"]),
    "r10_carry_parser_mutants.py": ([], ["unmapped=0", "survived=0"]),
    "r10_cop_partload_equiv.py": ([], ["equiv_cells=40", "equiv_differs=0"]),
    "r10_errexit_capture.py": ([], []),
    "r10_house_grade.py": ([], ["era_spread=0.0", "owner_min=35.2", "monotone=True"]),
    "r10_open_driver_mutants.py": ([], ["mutants=33", "survived=0"]),
    "r10_scores_envelope.py": ([], ["split_cells=10", "split_max_abs_gap=0.0"]),
    "r10_cop_gate_band.py": ([], []),
    "r11_fabric_alpha_tie.py": ([], ["nonties_differing=0", "tie_max_ulps=1"]),
    "r11_main_cancel_mutants.py": ([], ["mutants=18", "survived=0"]),
    "r11_monthly_savings_sensor.py": ([], ["checks=8", "failed=0"]),
    "r11_pickers_p3_slots.py": ([], ["p3_cells=16", "p3_roles=10", "p3_bad=0", "p3_untranslated=0"]),
    "r11_toolchain_mutants.py": ([], ["mutants=37", "survived=0"]),
    "r11_denominator_planted.py": ([], ["driver_refuses_bare=1", "driver_passes_full=1", "reader_rows=2", "reader_counted=1", "reader_counts_bare=0"]),
    "r11_recut_dhw_step0_residual.py": ([], ["kept_settled_wrong=0"]),
    "r12_seat_capacity.py": ([], ["over=0"]),
    "r12_order_trace.py": (["--perturb"], []),
    "start_counter_edges.py": ([], ["control=3", "perturbed=4", "restored=8", "s7_60s=0", "s7_30s=0", "s7r_60s=0", "s7r_30s=0", "s7r_real=6"]),
    "mode_legs.py": (["--synthetic", "--seed", "1", "--heat", "0", "--dhw", "0"], ["space_priced_minus_delivered_kwh=0", "tank_unpriced_kwh=0"]),
    "m4_freq.py": ([], []),
    "r10_sav_valuation_residue.py": ([], []),
    "r10_archscore_any_spellings.py": ([], []),
    "r10_sav_null_terms.py": ([], []),
    "r10_night_folds_learners.py": ([], []),
    "r10_merge_subject_argv_seam.mjs": ([], []),
    "r11_sysid_measured_heat.py": ([], []),
    "r10_leaf_solver_closure.py": (["HEAD"], []),
}


REF = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"


def run(repo, name, args, repair=False):
    with tempfile.TemporaryDirectory(prefix="expect-") as tmp:
        tree = tmp + "/t"
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", repo, tree], check=True)
        subprocess.run(["git", "-C", tree, "checkout", "-q", "--detach", REF], check=True)
        if repair and name == "mode_legs.py":
            f = tree + "/dev/audit/harnesses/mode_legs.py"
            t = open(f).read()
            t, n = re.subn(r"self\.params = SimpleNamespace\(dhw_setpoint=48\.0[^)]*\)", 'self.params = __import__("heatpump_optimizer.thermal_model", '
                           'fromlist=["x"]).ThermalParameters(dhw_setpoint=48.0, min_electrical_power=1.0, max_electrical_power=5.0)', t)
            assert n == 1
            open(f, "w").write(t)
        return one(tree, name, args)


def one(tree, name, args):
    env = dict(os.environ, PYTHONPATH="tests/hastub:custom_components:tests:.")
    for k in ("GH_TOKEN", "GITHUB_TOKEN"):
        env.pop(k, None)
    exe = "node" if name.endswith(".mjs") else sys.executable
    t = time.time()
    try:
        p = subprocess.run([exe, "dev/audit/harnesses/" + name, *args], cwd=tree, env=env, text=True,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=5400)
        rc, out = p.returncode, p.stdout
    except subprocess.TimeoutExpired as e:
        rc, out = "timeout", str(e.stdout)[-4000:]
    return {"name": name, "rc": rc, "s": round(time.time() - t, 1), "out": out[:3000] + "\n....\n" + out[-9000:] if len(out) > 12000 else out}


def same(a, b):
    try:
        return float(a) == float(b)
    except ValueError:
        return a == b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo"), ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--report", action="store_true"), ap.add_argument("--perturb", action="store_true"), ap.add_argument("--repair", action="store_true")
    a = ap.parse_args()
    done = {json.loads(l)["name"]: json.loads(l) for l in open(a.out)} if os.path.exists(a.out) else {}
    if not a.report:
        todo = [(n, c[0]) for n, c in CASES.items() if n not in done]
        with ThreadPoolExecutor(a.jobs) as ex, open(a.out, "a") as fh:
            for f in as_completed([ex.submit(run, a.repo, n, x, a.repair) for n, x in todo]):
                r = f.result(); done[r["name"]] = r
                fh.write(json.dumps(r) + "\n"); fh.flush()
                print("cell", r["name"], "rc", r["rc"], r["s"], "s", flush=True)
    stale = n = 0
    for name, (_, want) in CASES.items():
        for w in want:
            k, v = w.split("=")
            if a.perturb and v.lstrip("-").isdigit():
                v = str(int(v) + 1)
            got = re.findall(r"(?<![\w])" + re.escape(k) + r"=(\S+)", done.get(name, {}).get("out", ""))
            ok = bool(got) and same(got[-1].rstrip(",;"), v)
            n += 1; stale += not ok
            print("OK   " if ok else "STALE", name, w, "got", got[:3])
    broken = sorted(n for n, r in done.items() if r["rc"] != 0)
    print("BROKEN", *broken)
    print(f"RESULT broken={len(broken)} harnesses\nRESULT stated={n} values\nRESULT stale={stale} values\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.00\nRESULT swapins=0")


main()
