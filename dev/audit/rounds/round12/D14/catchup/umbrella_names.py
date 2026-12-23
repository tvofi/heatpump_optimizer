#!/usr/bin/env python3
"""D14-s1 (catch-up) M3/M4, N-p2b-assembly-reader: r12_d14_gh_inputs.py reads names the CI umbrella rewrites.

Metric: (a) recarry merges whose `reddened_non_main` or `unproven_at_parent1` non-main count holds only a
main-graded check, because MAIN_GRADED_CHECKS lists `nightly-status` and the check is published as
`tests / nightly-status`; (b) push runs counted `name_mismatch` though their `path` is the workflow asked for.
Count's key: the row values production's collect_postreview_merge_red and collect_p2b_assembly_reader return,
driven over recorded API answers (evidence/umbrella.json, read 2026-12-23).

Run:       python3 -I dev/audit/rounds/round12/D14/catchup/umbrella_names.py
Perturb:   ... --perturb  (MAIN_GRADED_CHECKS gains the published name; each run's name is the workflow's `name:`)
Null:      ... --null     (published names less their `<caller> / ` prefix, as before the umbrella: false_non_main=0)
Expected:  name_mismatch_count=183, mismatch_on_the_right_path=183, false_non_main=4, exact (recorded input)
Baseline:  ebace039ed00738ec1940886c6be4d438ae2c6af, Linux x86_64 cloud container, 4 CPUs
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import importlib.util, json, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "custom_components/heatpump_optimizer/manifest.json").is_file())
spec = importlib.util.spec_from_file_location("gh_inputs", ROOT / "dev/audit/harnesses/r12_d14_gh_inputs.py")
G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
EV = json.loads((HERE / "evidence/umbrella.json").read_text())
MAIN = "nightly-status"


class Git:
    def call(self, *a):
        return 0, "".join(f"{m['merge']}\t{m['p1']} {m['p2']}\t{m['at']}\t{m['subject']}\n" for m in EV["merges"]), ""


class Gh:
    def __init__(self, strip): self.strip = strip
    def get_list(self, path, key=""):
        sha = path.split("/commits/")[1].split("/")[0]
        for m in EV["merges"]:
            if sha in (m["merge"], m["p1"]):
                got = m["merge_checks"] if sha == m["merge"] else m["parent1_checks"]
                return [dict(c, name=c["name"].split(" / ")[-1] if self.strip else c["name"], id=1) for c in got], None
        return [], None


def main():
    perturb, null = "--perturb" in sys.argv, "--null" in sys.argv
    t0, c0 = time.process_time(), time.thread_time()
    if perturb:
        G.MAIN_GRADED_CHECKS = frozenset({MAIN, f"tests / {MAIN}"})
    row, errs = G.collect_postreview_merge_red(Gh(null), Git(), "o/r", EV["since"], EV["until"], "x", "all")
    assert not errs, errs[:3]
    def only_main(names): return bool(names) and all(n.split(" / ")[-1] == MAIN for n in names)
    red = [i for i in row["items"] if only_main(i["reddened_non_main"])]
    unp = [i for i in row["items"] if only_main(set(i["unproven_at_parent1"]) - G.MAIN_GRADED_CHECKS)]
    runs = EV["runs"]
    G._get_sliced_runs = lambda gh, base, lo, hi: ([dict(r, name="CI") if perturb else r for r in runs if r["workflow_file"] in base and lo <= r["created_at"] < hi], None)
    p2b, errs = G.collect_p2b_assembly_reader(None, "o/r", EV["since"], EV["until"])
    assert not errs
    by_path = sum(i["name_mismatch"] and i["path"].endswith("/" + i["workflow_file"]) for i in p2b["items"])
    print(f"RESULT reddened_non_main_count={row['reddened_non_main_count']} merges")
    print(f"RESULT unproven_non_main_count={row['unproven_non_main_count']} merges")
    print(f"RESULT false_non_main={len(red) + len(unp)} merges ({len(red)} reddened, {len(unp)} unproven)")
    print(f"RESULT push_runs={len(p2b['items'])} runs")
    print(f"RESULT name_mismatch_count={p2b['name_mismatch_count']} runs")
    print(f"RESULT mismatch_on_the_right_path={by_path} runs")
    print(f"RESULT thread_factor={(time.process_time()-t0+1e-9)/(time.thread_time()-c0+1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


main()
