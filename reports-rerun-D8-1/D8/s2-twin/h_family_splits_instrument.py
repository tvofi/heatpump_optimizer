#!/usr/bin/env python3
"""D8-s2-72: family_splits.py ignores _attr_name = None device naming.

Metric: Missed declared-family splits (actual shown-name splits minus family_splits.measure())
        when device.heat_pump_optimizer.name is set to "Zebra" in all 6 languages.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s2-twin/h_family_splits_instrument.py
Expected: missed_splits=6; perturbed_missed_splits=0; null_control_missed_splits=0
          (tolerance: exact)
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, Python 3.14.7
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
import pathlib
import shutil
import sys
import tempfile
import time
from unittest import mock

_ROOT = pathlib.Path.cwd()
sys.path.insert(0, str(_ROOT / "custom_components"))
sys.path.insert(0, str(_ROOT / "tools" / "audit"))

from archscore.metrics import family_splits


def _swapins() -> int:
    try:
        for line in pathlib.Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _actual_shown_splits(root: pathlib.Path) -> int:
    pkg = root / "custom_components" / "heatpump_optimizer"
    langs = sorted(p.stem for p in (pkg / "translations").glob("*.json"))
    tr = {l: json.loads((pkg / "translations" / f"{l}.json").read_text()) for l in langs}
    ov = family_splits.overrides(root)
    en_ent = tr["en"]["entity"]
    rows = [
        (
            plat,
            key,
            {
                lang: (
                    tr[lang]["device"][key]["name"]
                    if (plat, key) == ("climate", "heat_pump_optimizer")
                    else tr[lang]["entity"][plat][key]["name"]
                )
                for lang in langs
            },
        )
        for plat, ents in en_ent.items()
        for key in ents
    ]
    fam_map: dict[str, set[tuple[str, str]]] = {}
    for plat, key, _ in rows:
        fam_map.setdefault(ov.get(key, key.split("_")[0]), set()).add((plat, key))
    fams = {t: m for t, m in fam_map.items() if len(m) >= 2}
    total = 0
    for lang in langs:
        order = [
            (p, k)
            for p, k, _ in sorted(rows, key=lambda r: family_splits.COLLATION[lang](r[2][lang]))
        ]
        total += sum(1 for m in fams.values() if family_splits.runs(order, m) > 1)
    return total


def _device_aware_load_catalogue(root: pathlib.Path):
    d = pathlib.Path(root) / "custom_components" / "heatpump_optimizer" / "translations"
    langs = sorted(p.stem for p in d.glob("*.json"))
    raw = {lang: json.loads((d / f"{lang}.json").read_text()) for lang in langs}
    en = raw["en"]["entity"]
    rows = [
        (
            plat,
            key,
            {
                lang: (
                    raw[lang]["device"][key]["name"]
                    if (plat, key) == ("climate", "heat_pump_optimizer")
                    else raw[lang]["entity"].get(plat, {}).get(key, {}).get("name", "~" + key)
                )
                for lang in langs
            },
        )
        for plat, ents in en.items()
        for key in ents
    ]
    return langs, rows


def main() -> None:
    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    sw0 = _swapins()

    pkg = _ROOT / "custom_components" / "heatpump_optimizer"
    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        dst = tmp / "custom_components" / "heatpump_optimizer"
        (dst / "translations").mkdir(parents=True)
        shutil.copy2(pkg / "const.py", dst / "const.py")
        shutil.copy2(pkg / "strings.json", dst / "strings.json")
        for f in (pkg / "translations").glob("*.json"):
            data = json.loads(f.read_text())
            data["device"]["heat_pump_optimizer"]["name"] = "Zebra"
            (dst / "translations" / f.name).write_text(json.dumps(data, ensure_ascii=False))

        actual_pert = _actual_shown_splits(tmp)
        fs_pert = int(family_splits.measure(tmp)["value"])
        missed = actual_pert - fs_pert

        with mock.patch.object(family_splits, "load_catalogue", _device_aware_load_catalogue):
            fs_fixed = int(family_splits.measure(tmp)["value"])
        missed_fixed = actual_pert - fs_fixed

        # Also check strings.json-only rename blindness
        tmp2 = tmp / "strings_only"
        dst2 = tmp2 / "custom_components" / "heatpump_optimizer"
        (dst2 / "translations").mkdir(parents=True)
        shutil.copy2(pkg / "const.py", dst2 / "const.py")
        sj = json.loads((pkg / "strings.json").read_text())
        sj["entity"]["sensor"]["learning_observed_cop"]["name"] = "Observed COP"
        (dst2 / "strings.json").write_text(json.dumps(sj, ensure_ascii=False))
        for f in (pkg / "translations").glob("*.json"):
            shutil.copy2(f, dst2 / "translations" / f.name)
        fs_strings_only = int(family_splits.measure(tmp2)["value"])

    actual_base = _actual_shown_splits(_ROOT)
    fs_base = int(family_splits.measure(_ROOT)["value"])
    missed_base = actual_base - fs_base

    print(f"RESULT actual_shown_splits_zebra={actual_pert} splits")
    print(f"RESULT family_splits_value_zebra={fs_pert} splits")
    print(f"RESULT missed_splits={missed} splits")
    print(f"RESULT perturbed_family_splits_value={fs_fixed} splits")
    print(f"RESULT perturbed_missed_splits={missed_fixed} splits")
    print(f"RESULT null_control_missed_splits={missed_base} splits")
    print(f"RESULT strings_only_rename_detected={fs_strings_only} splits")

    t_proc = time.process_time() - t_proc0
    t_thr = time.thread_time() - t_thr0
    tf = round(t_proc / t_thr, 4) if t_thr > 0 else 1.0
    print(f"RESULT thread_factor={tf} ratio")
    print(f"RESULT load1={round(os.getloadavg()[0], 2)} load")
    print(f"RESULT swapins={_swapins() - sw0} count")


if __name__ == "__main__":
    main()
