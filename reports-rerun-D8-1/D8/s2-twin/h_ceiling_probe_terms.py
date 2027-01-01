#!/usr/bin/env python3
"""D8-s2-73: "ceiling probe" rendered as roof/attic probe or test on learning_model_status.

Metric: Count of rendered entity.sensor.learning_model_status state_attribute strings
        (4 ceiling-probe codes x 6 languages = 24 cells) containing unqualified
        architectural ceiling/roof terms (loft/katto/tak) or DE noun stutter.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s2-twin/h_ceiling_probe_terms.py
Expected: defective_strings=17 (nordic_roof_term=16, nordic_physical_probe=12, de_stutter=1);
          perturbed_defective_strings=0; null_control_en=0; null_control_min_power=0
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

import copy
import json
import pathlib
import re
import sys
import time

_ROOT = pathlib.Path.cwd()
sys.path.insert(0, str(_ROOT / "custom_components"))
sys.path.insert(0, str(_ROOT / "tests"))

from harness import FakeEntry, FakeHass
from heatpump_optimizer import sensor
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

_CASES = [
    ("pump_max_power_source", {"source": "ceiling_probe", "reason": "measured_below_configured"}),
    ("pump_max_power_reason", {"source": "configured", "reason": "awaiting_probe"}),
    ("pump_max_power_reason", {"source": "configured", "reason": "lapsed"}),
    ("pump_max_power_reason", {"source": "configured", "reason": "contradicted"}),
]
_MIN_CASES = [
    ("pump_min_power_source", {"min_source": "configured", "min_reason": "awaiting"}),
    ("pump_min_power_source", {"min_source": "metered", "min_reason": "measured"}),
    ("pump_min_power_reason", {"min_source": "configured", "min_reason": "unexceeded"}),
    ("pump_min_power_reason", {"min_source": "configured", "min_reason": "cycled"}),
]

_ROOF_RE = re.compile(r"\b(?:loft|katto|tak)", re.I)
_POWER_RE = re.compile(r"effekt|teho|max|maks", re.I)
_PROBE_RE = re.compile(r"sond|koetin|koettim", re.I)
_DE_STUTTER_RE = re.compile(r"Messung der Obergrenzen-Messung")


def _swapins() -> int:
    try:
        for line in pathlib.Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _evaluate(ent: sensor.ModelStatusSensor, coord: HeatPumpOptimizerCoordinator, tr: dict, cases: list) -> dict[str, int]:
    langs = sorted(tr)
    roof = probe = stutter = total = en_bad = 0
    for attr_name, band in cases:
        coord.data = {"pump_max_power": band}
        val = ent.extra_state_attributes[attr_name]
        for lang in langs:
            txt = tr[lang]["entity"]["sensor"]["learning_model_status"]["state_attributes"][attr_name]["state"][val]
            is_roof = bool(lang in ("da", "fi", "nb", "sv") and _ROOF_RE.search(txt) and not _POWER_RE.search(txt))
            is_probe = bool(lang in ("da", "fi", "nb") and _PROBE_RE.search(txt))
            is_stutter = bool(lang == "de" and _DE_STUTTER_RE.search(txt))
            if is_roof:
                roof += 1
            if is_probe:
                probe += 1
            if is_stutter:
                stutter += 1
            if is_roof or is_stutter:
                total += 1
                if lang == "en":
                    en_bad += 1
    return {"total": total, "roof": roof, "probe": probe, "stutter": stutter, "en": en_bad}


def main() -> None:
    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    sw0 = _swapins()

    pkg = _ROOT / "custom_components" / "heatpump_optimizer"
    langs = sorted(p.stem for p in (pkg / "translations").glob("*.json"))
    tr = {l: json.loads((pkg / "translations" / f"{l}.json").read_text()) for l in langs}

    hass = FakeHass()
    entry = FakeEntry(data={}, entry_id="audit_entry")
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    ent = sensor.ModelStatusSensor(coord, entry)

    base = _evaluate(ent, coord, tr, _CASES)
    null_min = _evaluate(ent, coord, tr, _MIN_CASES)

    # Perturbation: replace the 16 Nordic architectural terms and 1 DE stutter in memory.
    tr_pert = copy.deepcopy(tr)
    replacements = {
        "da": [("loftsondens", "effektgrænsetestens"), ("loftsonden", "effektgrænsetesten")],
        "fi": [("kattokoettimella", "tehorajatestillä"), ("kattokoettimen", "tehorajatestin")],
        "nb": [("taksondens", "effektgrensetestens"), ("taksonden", "effektgrensetesten")],
        "sv": [("takprovets", "maxeffektprovets"), ("takprovet", "maxeffektprovet")],
        "de": [("Messung der Obergrenzen-Messung", "Messung der Obergrenze")],
    }
    for lang, reps in replacements.items():
        sa = tr_pert[lang]["entity"]["sensor"]["learning_model_status"]["state_attributes"]
        for attr_name, state_key in (
            ("pump_max_power_source", "ceiling_probe"),
            ("pump_max_power_reason", "awaiting_probe"),
            ("pump_max_power_reason", "lapsed"),
            ("pump_max_power_reason", "contradicted"),
        ):
            s = sa[attr_name]["state"][state_key]
            for old, new in reps:
                s = s.replace(old, new)
            sa[attr_name]["state"][state_key] = s

    pert = _evaluate(ent, coord, tr_pert, _CASES)

    # Also count non-entity exceptions.* occurrences for context (reported as a lead).
    exc_hits = 0
    for lang in ("da", "fi", "nb", "sv"):
        for k, v in tr[lang].get("exceptions", {}).items():
            if "probe" in k and isinstance(v, dict):
                msg = v.get("message", "")
                if _ROOF_RE.search(msg) and not _POWER_RE.search(msg):
                    exc_hits += 1

    print(f"RESULT defective_strings={base['total']} strings")
    print(f"RESULT nordic_roof_term={base['roof']} strings")
    print(f"RESULT nordic_physical_probe={base['probe']} strings")
    print(f"RESULT de_stutter={base['stutter']} strings")
    print(f"RESULT null_control_en={base['en']} strings")
    print(f"RESULT null_control_min_power={null_min['total']} strings")
    print(f"RESULT perturbed_defective_strings={pert['total']} strings")
    print(f"RESULT exceptions_probe_roof_hits_lead={exc_hits} strings")

    t_proc = time.process_time() - t_proc0
    t_thr = time.thread_time() - t_thr0
    tf = round(t_proc / t_thr, 4) if t_thr > 0 else 1.0
    print(f"RESULT thread_factor={tf} ratio")
    print(f"RESULT load1={round(os.getloadavg()[0], 2)} load")
    print(f"RESULT swapins={_swapins() - sw0} count")


if __name__ == "__main__":
    main()
