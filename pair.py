"""The guard's own judges on two trees that differ by the ORDER of one sum in the objective and by nothing a house could notice.
usage: pair.py <tree> solve <out.json> [label ...]   every row of the sweep and each kind's quick solve, one reading (with labels: median of three)
       pair.py <tree> judge <base.json> <head.json> [<base again.json> <head again.json>]"""
import json
import os
import sys

TREE = os.path.abspath(sys.argv[1])
if os.path.abspath(os.getcwd()) != TREE:
    here = os.path.dirname(os.path.abspath(__file__))
    os.chdir(TREE)
    os.environ["PYTHONPATH"] = f"{TREE}/tests:{TREE}/tests/hastub:{here}"
    os.execv(sys.executable, [sys.executable, os.path.abspath(__file__), *sys.argv[1:]])

import statistics as st
import stress
import pop as S

by = {c["label"]: {k: v for k, v in c.items() if k != "label"} for c in stress.sweep_combinations()}


def row(r):
    return {"evals": int(r["solver_evals"]), "simulate": int(r["solver_simulate_steps"]), "objective": float(r["result"].objective_value), "solve_cpu_ms": float(r["solve_cpu_ms"]), "wet": int(r["solver_dhw"][0])}


def solve(labels, rounds):
    out = {}
    stress.build_case(**by["summer/1z/space"])
    for lb in sorted(labels, key=lambda lb: float(S.table[lb]["ratio"])):
        whole, quick = [], []
        for _ in range(rounds):
            run = stress.build_case(**by[lb])
            whole.append(row(run))
            if lb in S.quick:
                quick.append(row(stress.solve_again(stress, run, quick=True)))
        for name, got in ((lb, whole), (lb + S.Q, quick)):
            if got:
                out[name] = {**got[0], "solve_cpu_ms": st.median(g["solve_cpu_ms"] for g in got)}
    return out


if sys.argv[2] == "solve":
    labels = sys.argv[4:]
    got = solve({lb.replace(S.Q, "") for lb in labels} or by, 3 if labels else 1)
    json.dump(got, open(sys.argv[3], "w"))
    print("DONE", len(got), "rows", stress.__file__.split("/")[-3], round(sum(g["solve_cpu_ms"] for g in got.values()) / 1000, 1), "s", flush=True)
else:
    base, head = (json.load(open(p)) for p in sys.argv[3:5])
    again = [json.load(open(p)) for p in sys.argv[5:7]]
    kinds = {lb: names for lb, names in S.kinds.items()}
    for lb in S.quick:
        kinds[lb + S.Q] = (S.kinds[lb][0] + S.Q,)
    ms, ev, si = ({lb: r[k] for lb, r in head.items()} for k in ("solve_cpu_ms", "evals", "simulate"))
    covered = [lb for lb in head if stress.same_basin(head[lb]["objective"], base[lb]["objective"])]
    print(f"{len(head)} solves, {len(covered)} on the same plan; exactly the same objective {sum(head[lb]['objective'] == base[lb]['objective'] for lb in head)}")
    worst = sorted(((abs(head[lb]["objective"] - base[lb]["objective"]) / max(1e-9, abs(base[lb]["objective"]))), lb) for lb in head)[-3:]
    print("largest relative change of the objective", worst)
    print(f"sum of CPU {sum(ms.values()) / sum(r['solve_cpu_ms'] for r in base.values()):.3f}x; evaluations {sum(ev.values()) / sum(r['evals'] for r in base.values()):.3f}x")
    for lb in sorted(head):
        e, s = ev[lb] / base[lb]["evals"], si[lb] / base[lb]["simulate"]
        if max(e, s) > 1.3 or min(e, s) < 0.7:
            print(f"   {lb:52s} same plan {lb in covered}  evaluations {base[lb]['evals']} -> {ev[lb]} {e:.2f}x  steps {s:.2f}x  time {ms[lb] / base[lb]['solve_cpu_ms']:.2f}x")
    print("RED by a count, same plan:", [lb for lb in covered if max(ev[lb] / base[lb]["evals"], si[lb] / base[lb]["simulate"]) > stress.SCENARIO_WORK_FACTOR])
    asked = []

    def look_ms(labels):
        asked.extend(labels)
        if again:
            return {lb: (again[1][lb]["solve_cpu_ms"], again[0][lb]["solve_cpu_ms"]) for lb in labels if lb in again[0]}, "second look"
        return None, "no second look"

    def look_ratios(labels):
        asked.extend(labels)
        if again:
            here, there = ({lb: a[lb] for lb in labels if lb in a} for a in (again[1], again[0]))
            return stress.solve_cpu_ratios({lb: r["solve_cpu_ms"] for lb, r in here.items()}, {lb: r["evals"] for lb, r in here.items()},
                                           {lb: r["simulate"] for lb, r in here.items()}, there, list(here)), "second look"
        return None, "no second look"

    slow, _ = stress.judge_solve_cpu(stress.solve_cpu_ratios(ms, ev, si, base, covered), look_ratios)
    print("RED by a scenario's time per work:", slow)
    times, unread, note = stress.judge_kind_time(ms, base, kinds, look_ms)
    print("RED by a kind's time:", [f"{k} {r:.2f}x of {n}" for k, (r, n) in times.items() if stress.solve_cpu_over_verdict(r)], note)
    print("solved again:", " ".join(json.dumps(x) for x in sorted(set(asked))))
    print("DONE", flush=True)
