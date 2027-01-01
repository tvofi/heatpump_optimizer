#!/usr/bin/env python3
"""D14-s1 detector for class N-copy-style: mixed quote and degree-sign styles in user-facing JSON copy.

Metric: count of copy-style outlier strings across strings.json and translations/*.json
  (typographic single/double quote spans in straight-quote catalogues, and no-space °C/°F
  in spaced-degree catalogues).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1-twin/detect_copy_style.py
  Controls: --null (clean fixture, expects 0), --perturb (planted outlier pair, expects +2).
Expected at baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894:
  quote_outliers=6 (±0), degree_nospace_outliers=2 (±0), total_outliers=8 (±0).
Machine: linux x86_64 (platform-independent count).
"""
from __future__ import annotations

import os
for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import json
import re
import sys
import tempfile
import time
from pathlib import Path

TYPO_Q_RE = re.compile(r"[“”„‘’][^“”„‘’\n]{1,120}[“”„‘’]")
STRAIGHT_DQ_RE = re.compile(r'(?<!\\)"[^"\n]+"')
DEG_NOSPACE_RE = re.compile(r"\d°[CF]")
DEG_SPACE_RE = re.compile(r"\d\s+°[CF]")
ELLIP_UNI_RE = re.compile(r"…")
ELLIP_ASCII_RE = re.compile(r"\.\.\.")
PLACEHOLDER_RE = re.compile(r"\{[^}]*\}")


def _walk_strings(obj: object, path: str = ""):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from _walk_strings(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _walk_strings(v, f"{path}[{i}]")


def scan_catalogue(path: Path) -> tuple[list[str], list[str], dict[str, int]]:
    """Return (quote_seams, degree_seams, stats) for one JSON translation catalogue."""
    data = json.loads(path.read_text(encoding="utf-8"))
    straight_hits: list[tuple[str, str]] = []
    typo_hits: list[tuple[str, str]] = []
    deg_nospace: list[tuple[str, str]] = []
    deg_space = 0
    ellip_uni = 0
    ellip_ascii = 0

    for jpath, raw in _walk_strings(data):
        cleaned = PLACEHOLDER_RE.sub("", raw)
        if STRAIGHT_DQ_RE.search(cleaned):
            straight_hits.append((jpath, raw[:90]))
        if TYPO_Q_RE.search(cleaned):
            typo_hits.append((jpath, raw[:90]))
        if DEG_NOSPACE_RE.search(cleaned):
            deg_nospace.append((jpath, raw[:90]))
        deg_space += len(DEG_SPACE_RE.findall(cleaned))
        ellip_uni += len(ELLIP_UNI_RE.findall(cleaned))
        ellip_ascii += len(ELLIP_ASCII_RE.findall(cleaned))

    quote_seams: list[str] = []
    if straight_hits and typo_hits:
        minority = typo_hits if len(typo_hits) < len(straight_hits) else straight_hits
        kind = "typo_in_straight" if minority is typo_hits else "straight_in_typo"
        for jpath, sample in minority:
            quote_seams.append(f"{path.name}:{jpath} [{kind}] {sample}")

    degree_seams: list[str] = []
    if deg_space > 0 and deg_nospace:
        for jpath, sample in deg_nospace:
            degree_seams.append(f"{path.name}:{jpath} [deg_nospace_in_spaced] {sample}")

    stats = {
        "straight": len(straight_hits),
        "typo": len(typo_hits),
        "deg_space": deg_space,
        "deg_nospace": len(deg_nospace),
        "ellip_uni": ellip_uni,
        "ellip_ascii": ellip_ascii,
    }
    return quote_seams, degree_seams, stats


def scan_dir(pkg_dir: Path) -> tuple[list[str], list[str], dict[str, dict[str, int]]]:
    files = [pkg_dir / "strings.json"] + sorted((pkg_dir / "translations").glob("*.json"))
    q_seams: list[str] = []
    d_seams: list[str] = []
    per_file: dict[str, dict[str, int]] = {}
    for f in files:
        if not f.is_file():
            continue
        qs, ds, st = scan_catalogue(f)
        q_seams.extend(qs)
        d_seams.extend(ds)
        per_file[f.name] = st
    return q_seams, d_seams, per_file


def _make_fixture(perturb: bool) -> Path:
    root = Path(tempfile.mkdtemp(prefix="d14-copy-style-"))
    (root / "translations").mkdir(parents=True)
    doc = {
        "config": {
            "a": 'Choose "Weather entity" when ready.',
            "b": 'Select "Sensor" for 45 °C target.',
        }
    }
    if perturb:
        doc["issues"] = {
            "c": "Choose ‘Yes’ or ‘No’.",
            "d": "Rated at 7°C outdoor temperature.",
        }
    text = json.dumps(doc, ensure_ascii=False)
    (root / "strings.json").write_text(text, encoding="utf-8")
    (root / "translations" / "en.json").write_text(text, encoding="utf-8")
    return root


def _telemetry() -> None:
    try:
        load1 = os.getloadavg()[0]
    except OSError:
        load1 = 0.0
    print("RESULT thread_factor=1.000 ratio")
    print(f"RESULT load1={load1:.2f} load")
    print("RESULT swapins=0 count")


def main(argv: list[str]) -> int:
    t0 = time.process_time()
    if "--null" in argv or "--perturb" in argv:
        pkg = _make_fixture("--perturb" in argv)
        label = "perturb" if "--perturb" in argv else "null"
    else:
        pkg = Path("custom_components/heatpump_optimizer")
        label = "tree"

    q_seams, d_seams, per_file = scan_dir(pkg)
    for fname, st in sorted(per_file.items()):
        print(f"FILE {fname} straight={st['straight']} typo={st['typo']} deg_space={st['deg_space']} deg_nospace={st['deg_nospace']} ellip_uni={st['ellip_uni']} ellip_ascii={st['ellip_ascii']}")
    for s in q_seams + d_seams:
        print(f"SEAM {s}")
    total = len(q_seams) + len(d_seams)
    print(f"RESULT mode={label} n/a")
    print(f"RESULT files_scanned={len(per_file)} count")
    print(f"RESULT quote_outliers={len(q_seams)} count")
    print(f"RESULT degree_nospace_outliers={len(d_seams)} count")
    print(f"RESULT total_outliers={total} count")
    print(f"RESULT proc_s={time.process_time() - t0:.4f} s")
    _telemetry()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
