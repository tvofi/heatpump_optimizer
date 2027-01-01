#!/usr/bin/env python3
"""Split the judged register's table into one pack per seam for the survey seats.

    make_packs.py --table TABLE.tsv --out work/packs

A finding goes to exactly one pack: the first seam in SEAMS whose module names
match any of its files; what is left of the package is the cycle's. D5/D6 text
goes to the text packs by surface. The split is a reading order, never the
grouping: a seat may say that a finding belongs to another seam.
"""
import argparse
import collections
import csv
import pathlib
import re

PK = "custom_components/heatpump_optimizer/"
SEAMS = [
    ("plant", "thermal_model zone_physics zone_groups thermal_learning emitter_learning emitters sysid "
              "fabric_learning dhw_learning draw_range dhw_charges learning_freeze valve_store heat_energy "
              "batchmath solar comfort_band presets".split()),
    ("solver", "optimizer zone_solver dhw_planner price_model tariff solve_gate solver_worker wood_fuel "
               "accuracy grid_fee mold plan_step ledger".split()),
    ("actuation", "pump_arbiter boost off_restore supply_hold legionella circulation mixing_valve heat_curve "
                  "pump_signals fault_hold defrost manual_plan".split()),
    ("surface", "sensor binary_sensor entity climate number switch select button config_flow strings services "
                "topology assistant device_prefill issues notifier schedule en da de fi no sv nb calendar".split()),
]
COLS = ["id", "severity", "kind", "class", "issue", "files", "title"]


def pack(row: dict) -> str:
    dim = row["id"].split("-")[0]
    files = [f.strip() for f in row["files"].split(",") if f.strip()]
    if dim in ("D5", "D6"):
        f = files[0] if files else ""
        if f.startswith(PK):
            if "/www/" in f:
                return "text-card"
            return "text-strings" if "translations" in f or f.endswith(("strings.json", "services.yaml")) \
                else "text-package"
        if f.startswith("tests/"):
            return "text-tests"
        if f.startswith(("docs/", "blueprints/")) or f == "README.md":
            return "text-docs"
        if f.startswith(("tools/", ".claude/", ".github/")):
            return "text-tools"
        return "text-dev"
    product = [f for f in files if f.startswith((PK, "blueprints/"))]
    if not product:
        return "governance"
    stems = {re.sub(r"\..*", "", f.split("/")[-1]) for f in product}
    for name, mods in SEAMS:
        if stems & set(mods):
            return name
    return "surface" if any("/www/" in f for f in product) else "cycle"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = list(csv.DictReader(open(a.table), delimiter="\t"))
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    packs = collections.defaultdict(list)
    for r in rows:
        packs[pack(r)].append(r)
    for name, rs in packs.items():
        lines = ["\t".join(COLS)]
        for r in sorted(rs, key=lambda r: (r["files"], r["id"])):
            lines.append("\t".join(r[c].replace(PK, "~/") for c in COLS))
        (out / f"{name}.tsv").write_text("\n".join(lines) + "\n")
    ids = {r["id"] for r in rows}
    if not sum(map(len, packs.values())) == len(rows) == len(ids):
        raise SystemExit("a finding id is doubled in the table, or a pack lost one")
    print({k: len(v) for k, v in sorted(packs.items())}, "total", len(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
