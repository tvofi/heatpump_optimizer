"""R11-HOTFIX-SOLVE-COST: the stress sweep's deterministic solver work and shipped objective, per scenario.

Carry 0's sweep_counts.py / cmp_counts.py (the bisecting fixer's bench) in one
file, plus the shipped plan's ``objective_value`` and two arms:

    python3 dev/audit/harnesses/r11_solve_cost_sweep.py sweep ROOT OUT.json [--uncommit] [--hinge-kw W] [--tariff-only]
    python3 dev/audit/harnesses/r11_solve_cost_sweep.py cmp A.json B.json [UNCOMMITTED.json]

``sweep`` runs ROOT's own ``tests/stress.py`` sweep (ROOT a checkout root) and
records evaluations, calls, simulate steps, a plan digest and the objective
per scenario. ``--uncommit`` patches ``optimizer._charge_runs`` to return
None (hot-water charges uncommitted: the per-scenario bound E0 of the
design's section 6.1); ``--hinge-kw`` sets ``tariff.DESCENT_HINGE_KW`` on a
tree that has it. ``cmp`` lists every scenario whose record differs between
A and B, with the objective's relative change, and the sweep totals.
Null control: ``cmp`` of a tree against itself lists no scenario.
"""
import argparse
import hashlib
import json
import os
import sys


def sweep(root, out, uncommit, hinge_kw, tariff_only):
    out = os.path.abspath(out)
    os.chdir(root)
    for part in ("custom_components", os.path.join("tests", "hastub"), "tests"):
        sys.path.insert(0, os.path.join(root, part))
    import stress  # noqa: E402
    from heatpump_optimizer import optimizer, tariff  # noqa: E402
    if uncommit:
        optimizer._charge_runs = lambda *a, **k: None
    if hinge_kw is not None:
        tariff.DESCENT_HINGE_KW = hinge_kw
        optimizer.DESCENT_HINGE_KW = hinge_kw
    rows = {}
    for combo in stress.sweep_combinations():
        combo = dict(combo)
        label = combo.pop("label")
        if tariff_only and "tariff" not in label:
            continue
        run = stress.build_case(**combo)
        res = run["result"]
        plan = repr([round(float(x), 9) for x in (getattr(res, "power_schedule", None) or [])])
        rows[label] = {
            "evals": run.get("solver_evals"),
            "calls": run.get("solver_calls"),
            "sim": run.get("solver_simulate_steps"),
            "plan": hashlib.sha1(plan.encode()).hexdigest()[:12],
            "obj": round(float(getattr(res, "objective_value", float("nan"))), 9),
        }
    with open(out, "w") as fh:
        json.dump(rows, fh, indent=1, sort_keys=True)
    print(f"RESULT scenarios={len(rows)}")
    print(f"RESULT evals={sum(r['evals'] or 0 for r in rows.values())}")


def cmp(a_path, b_path, unc_path):
    with open(a_path) as fh:
        a = json.load(fh)
    with open(b_path) as fh:
        b = json.load(fh)
    unc = {}
    if unc_path:
        with open(unc_path) as fh:
            unc = json.load(fh)
    moved = [k for k in sorted(a) if a[k] != b.get(k)]
    for k in moved:
        oa, ob = a[k]["obj"], b[k]["obj"]
        rel = (ob - oa) / abs(oa) * 100 if oa else float("nan")
        e0 = unc.get(k, {}).get("evals")
        print(f"{k}: evals {a[k]['evals']} -> {b[k]['evals']}"
              + (f" (E0 {e0}: {a[k]['evals'] / e0:.3f}x -> {b[k]['evals'] / e0:.3f}x)" if e0 else "")
              + f", plan {'same' if a[k]['plan'] == b[k]['plan'] else 'moved'},"
              f" objective {oa} -> {ob} ({rel:+.4f} %)")
    print(f"RESULT scenarios={len(a)}")
    print(f"RESULT differing={len(moved)}")
    print(f"RESULT evals_a={sum(r['evals'] or 0 for r in a.values())}")
    print(f"RESULT evals_b={sum(r['evals'] or 0 for r in b.values())}")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sweep")
    s.add_argument("root")
    s.add_argument("out")
    s.add_argument("--uncommit", action="store_true")
    s.add_argument("--hinge-kw", type=float)
    s.add_argument("--tariff-only", action="store_true")
    c = sub.add_parser("cmp")
    c.add_argument("a")
    c.add_argument("b")
    c.add_argument("uncommitted", nargs="?")
    args = p.parse_args()
    if args.cmd == "sweep":
        sweep(os.path.abspath(args.root), args.out, args.uncommit, args.hinge_kw, args.tariff_only)
    else:
        cmp(args.a, args.b, args.uncommitted)


if __name__ == "__main__":
    main()
