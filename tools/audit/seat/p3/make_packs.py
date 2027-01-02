#!/usr/bin/env python3
"""Split the judged register into one pack per seam, and look up records by id.

    make_packs.py --register JUDGE.json --out work/packs [--all]
    make_packs.py --table TABLE.tsv --out work/packs
    make_packs.py find --register JUDGE.json <id> [<id> ...]
    make_packs.py --self-test

A finding goes to exactly one pack: the first seam in SEAMS whose module names
match any of its files; what is left of the package is the cycle's. D5/D6 text
goes to the text packs by surface. The split is a reading order, never the
grouping: a seat may say that a finding belongs to another seam.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import pathlib
import re
import sys
import tempfile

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
SURVIVING = {"verified", "weakened"}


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


def _load_records(register_path: str) -> list[dict]:
    raw = json.loads(pathlib.Path(register_path).read_text())
    items = raw.get("verdicts", raw) if isinstance(raw, dict) else raw
    if not isinstance(items, list):
        raise ValueError(f"{register_path}: expected a list of verdict records")
    return items


def rows_from_register(records: list[dict], *, include_all: bool = False) -> list[dict[str, str]]:
    """Project `JUDGE.json` records onto `COLS` (keeping verified/weakened unless `include_all`)."""
    rows: list[dict[str, str]] = []
    for rec in records:
        if not include_all and "verdict" in rec and rec.get("verdict") not in SURVIVING:
            continue
        files_val = rec.get("files", "")
        files = ", ".join(str(x) for x in files_val) if isinstance(files_val, list) else str(files_val or "")
        rows.append({
            "id": str(rec.get("id", "")),
            "severity": str(rec.get("severity") or ""),
            "kind": str(rec.get("kind") or rec.get("stop_rule_class") or ""),
            "class": str(rec.get("class") or ""),
            "issue": "" if rec.get("issue") is None else str(rec.get("issue")),
            "files": files,
            "title": str(rec.get("title") or rec.get("class_mechanism") or rec.get("note") or ""),
        })
    return rows


def find_records(records: list[dict], ids: list[str]) -> tuple[list[dict], list[str]]:
    """Return matching judge records for `ids` in order, plus any unknown ids."""
    by_id = {str(r.get("id", "")): r for r in records}
    found: list[dict] = []
    missing: list[str] = []
    for wanted in ids:
        if wanted in by_id:
            found.append(by_id[wanted])
        else:
            missing.append(wanted)
    return found, missing


def write_packs(rows: list[dict[str, str]], out_dir: pathlib.Path) -> dict[str, int]:
    """Write one TSV per seam into `out_dir`; raise ValueError on doubled or lost ids."""
    ids = {r["id"] for r in rows}
    if len(ids) != len(rows):
        counts = collections.Counter(r["id"] for r in rows)
        dupes = sorted(k for k, v in counts.items() if v > 1)
        raise ValueError(f"a finding id is doubled in the input: {', '.join(dupes)}")
    out_dir.mkdir(parents=True, exist_ok=True)
    packs: dict[str, list[dict[str, str]]] = collections.defaultdict(list)
    for r in rows:
        packs[pack(r)].append(r)
    for name, rs in packs.items():
        lines = ["\t".join(COLS)]
        for r in sorted(rs, key=lambda r: (r["files"], r["id"])):
            lines.append("\t".join(r[c].replace(PK, "~/") for c in COLS))
        (out_dir / f"{name}.tsv").write_text("\n".join(lines) + "\n")
    if sum(map(len, packs.values())) != len(rows):
        raise ValueError("a pack lost a finding")
    return {k: len(v) for k, v in sorted(packs.items())}


def self_test() -> int:
    n = failed = 0

    def t(name: str, ok: bool) -> None:
        nonlocal n, failed
        n += 1
        failed += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")

    sample_reg = [
        {"id": "D0-s1-01", "verdict": "verified", "severity": "high", "stop_rule_class": "bug", "class": "P4", "files": [f"{PK}optimizer.py"], "title": "solver gap"},
        {"id": "D5-s1-02", "verdict": "weakened", "severity": "low", "stop_rule_class": "hygiene", "class": "T1", "files": "docs/how-it-works.md", "title": "doc claim"},
        {"id": "D7-s1-03", "verdict": "refuted", "severity": "low", "stop_rule_class": "hygiene", "class": "P2", "files": [f"{PK}coordinator.py"], "title": "dropped"},
        {"id": "D11-s1-04", "verdict": "verified", "severity": "medium", "stop_rule_class": "bug", "class": "I2", "files": ["tools/audit/enumerate.py"], "title": "stale"},
    ]
    rows = rows_from_register(sample_reg)
    t("rows_from_register keeps surviving findings and drops refuted", [r["id"] for r in rows] == ["D0-s1-01", "D5-s1-02", "D11-s1-04"])
    with tempfile.TemporaryDirectory() as td:
        counts = write_packs(rows, pathlib.Path(td))
        t("write_packs routes solver, text-docs, and governance", counts == {"governance": 1, "solver": 1, "text-docs": 1})
        doubled_refused = False
        try:
            write_packs(rows + [rows[0]], pathlib.Path(td))
        except ValueError as err:
            doubled_refused = "doubled" in str(err) and "D0-s1-01" in str(err)
        t("write_packs refuses a doubled finding id by name", doubled_refused)
    found, missing = find_records(sample_reg, ["D0-s1-01", "NOPE-9"])
    t("find_records returns known records and names unknown ids", [r["id"] for r in found] == ["D0-s1-01"] and missing == ["NOPE-9"])
    t("find CLI refuses unknown id by name", _run_find_with_records(sample_reg, ["NOPE-9"])[0] == 1 and "NOPE-9" in _run_find_with_records(sample_reg, ["NOPE-9"])[1])
    print(f"make_packs self-test: {n} checks, {failed} failed")
    return 1 if failed else 0


def _run_find_with_records(records: list[dict], ids: list[str]) -> tuple[int, str]:
    found, missing = find_records(records, ids)
    if missing:
        return 1, f"unknown finding id(s): {', '.join(missing)}"
    return 0, json.dumps(found, indent=1) + "\n"


def main(argv: list[str] | None = None) -> int:
    args_list = sys.argv[1:] if argv is None else argv
    if "--self-test" in args_list:
        return self_test()
    if args_list and args_list[0] == "find":
        ap = argparse.ArgumentParser(prog="make_packs.py find")
        ap.add_argument("--register", required=True)
        ap.add_argument("ids", nargs="+")
        a = ap.parse_args(args_list[1:])
        rc, text = _run_find_with_records(_load_records(a.register), a.ids)
        print(text, file=sys.stderr if rc else sys.stdout, end="" if not rc else "\n")
        return rc
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--register")
    src.add_argument("--table")
    ap.add_argument("--all", action="store_true", help="include non-surviving rows when reading --register")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(args_list)
    if a.register:
        rows = rows_from_register(_load_records(a.register), include_all=a.all)
    else:
        with open(a.table) as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
    try:
        counts = write_packs(rows, pathlib.Path(a.out))
    except ValueError as err:
        raise SystemExit(str(err)) from err
    print(counts, "total", len(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
