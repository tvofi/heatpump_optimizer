#!/usr/bin/env python3
"""D12-s1, evidence of a disproved lead: a plan that moves with a unit moves as much with a rounding error.

Metric (one line): nudge_pct = change of predicted_cost, percent, when every numeric sensor state is scaled by 1+1e-12.
Expected about 2.8 for house 8 (another BLAS kernel may land elsewhere). Hooks: _async_update_data, the real solve.
Null control: the same house twice, again_pct=0. Perturbation: the scale itself, 1 gives 0.
H is what python3 tests/generality_matrix.py --emit-houses H writes.
Run (repository root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/solver_nudge.py H [house]
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: cloud container, 4 vCPU, Linux 6.18. Counts only.
"""
import os, sys  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json
import plant_cycle as pc
import generality_matrix as g


def main():
    i, spec = int(sys.argv[2]) if len(sys.argv) > 2 else 8, g.load_population()[2]
    row = {**json.load(open(sys.argv[1]))["houses"][i], **pc.UNITS, "operation_mode": "auto"}
    cfg, _ = g.gate_switches_by_forms(g.house_config(row, spec))
    real, base = pc.in_unit, pc.drive(cfg, row, cycles=2)["cost"]
    again = pc.drive(cfg, row, cycles=2)["cost"]
    pc.in_unit = lambda q, v, u: real(q, v, u) * (1 + 1e-12)
    nudged = pc.drive(cfg, row, cycles=2)["cost"]
    print(f"RESULT again_pct={100 * (again / base - 1):.3f} %\nRESULT nudge_pct={100 * (nudged / base - 1):.3f} %\nRESULT costs={base:.4f},{nudged:.4f}")


if __name__ == "__main__":
    main()
