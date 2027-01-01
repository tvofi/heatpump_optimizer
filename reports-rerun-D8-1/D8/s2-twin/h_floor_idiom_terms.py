#!/usr/bin/env python3
"""D8-s2-74: Temperature "floor" and "coasting" mistranslated on plan_narrative and mold_floor_breach.

Metric: Count of unique (entity, facet, lang) rendered strings where temperature-bound "floor"
        is rendered as physical building floor (gulv/golv/lattia/boden) or SV "coasting" is
        rendered as "i medgång".
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s2-twin/h_floor_idiom_terms.py
Expected: defective_cells=9 (room_floor=4, idle_coasting=2, mold_floor_breach=3,
          sv_wrong_idiom=1); perturbed_defective_cells=0; null_control_siblings=0;
          null_control_en=0 (tolerance: exact)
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
from heatpump_optimizer import binary_sensor, sensor
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

_PHYS_FLOOR_RE = re.compile(r"gulv|golv|lattia|boden", re.I)
_SV_WRONG_COASTING_RE = re.compile(r"\bi medgång\b", re.I)


def _swapins() -> int:
    try:
        for line in pathlib.Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _evaluate(nar: sensor.PlanNarrativeSensor, mold: binary_sensor.MoldFloorBreachBinarySensor, tr: dict) -> dict[str, int]:
    langs = sorted(tr)
    by_key = {"room_floor": 0, "idle_coasting": 0, "mold_floor_breach": 0}
    sv_idiom = 0
    siblings = 0
    en_bad = 0

    for st in ("room_floor", "idle_coasting", "comfort_floor", "later_floor"):
        assert st in nar._attr_options
        for lang in langs:
            txt = tr[lang]["entity"]["sensor"]["plan_narrative"]["state"][st]
            bad_floor = lang != "en" and bool(_PHYS_FLOOR_RE.search(txt))
            bad_idiom = lang == "sv" and st == "idle_coasting" and bool(_SV_WRONG_COASTING_RE.search(txt))
            if bad_idiom:
                sv_idiom += 1
            if bad_floor or bad_idiom:
                if st in by_key:
                    by_key[st] += 1
                else:
                    siblings += 1
                if lang == "en":
                    en_bad += 1

    tk = mold._attr_translation_key
    for lang in langs:
        txt = tr[lang]["entity"]["binary_sensor"][tk]["name"]
        bad_floor = lang != "en" and bool(_PHYS_FLOOR_RE.search(txt))
        if bad_floor:
            by_key["mold_floor_breach"] += 1
            if lang == "en":
                en_bad += 1

    return {
        "total": sum(by_key.values()),
        **by_key,
        "sv_idiom": sv_idiom,
        "siblings": siblings,
        "en": en_bad,
    }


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
    nar = sensor.PlanNarrativeSensor(coord, entry)
    mold = binary_sensor.MoldFloorBreachBinarySensor(coord, entry)

    base = _evaluate(nar, mold, tr)

    tr_pert = copy.deepcopy(tr)
    tr_pert["da"]["entity"]["sensor"]["plan_narrative"]["state"]["room_floor"] = (
        "Hæver minimumstemperaturen, fordi et rum er under sit mål"
    )
    tr_pert["fi"]["entity"]["sensor"]["plan_narrative"]["state"]["room_floor"] = (
        "Nostetaan alarajaa tavoitteensa alapuolella olevan huoneen vuoksi"
    )
    tr_pert["nb"]["entity"]["sensor"]["plan_narrative"]["state"]["room_floor"] = (
        "Løfter minimumstemperaturen for et rom under målet"
    )
    tr_pert["sv"]["entity"]["sensor"]["plan_narrative"]["state"]["room_floor"] = (
        "Lyfter minimitemperaturen för ett rum under sin måltemperatur"
    )
    tr_pert["nb"]["entity"]["sensor"]["plan_narrative"]["state"]["idle_coasting"] = (
        "Over minimumstemperaturen, glir"
    )
    tr_pert["sv"]["entity"]["sensor"]["plan_narrative"]["state"]["idle_coasting"] = (
        "Över minimitemperaturen, frirullar"
    )
    tr_pert["de"]["entity"]["binary_sensor"]["mold_floor_breach"]["name"] = (
        "Schimmel-Untergrenze unterschritten"
    )
    tr_pert["nb"]["entity"]["binary_sensor"]["mold_floor_breach"]["name"] = (
        "Mugg-grense brutt"
    )
    tr_pert["sv"]["entity"]["binary_sensor"]["mold_floor_breach"]["name"] = (
        "Mögelgräns underskriden"
    )

    pert = _evaluate(nar, mold, tr_pert)

    print(f"RESULT defective_cells={base['total']} cells")
    print(f"RESULT room_floor={base['room_floor']} cells")
    print(f"RESULT idle_coasting={base['idle_coasting']} cells")
    print(f"RESULT mold_floor_breach={base['mold_floor_breach']} cells")
    print(f"RESULT sv_wrong_idiom={base['sv_idiom']} cells")
    print(f"RESULT null_control_siblings={base['siblings']} cells")
    print(f"RESULT null_control_en={base['en']} cells")
    print(f"RESULT perturbed_defective_cells={pert['total']} cells")

    t_proc = time.process_time() - t_proc0
    t_thr = time.thread_time() - t_thr0
    tf = round(t_proc / t_thr, 4) if t_thr > 0 else 1.0
    print(f"RESULT thread_factor={tf} ratio")
    print(f"RESULT load1={round(os.getloadavg()[0], 2)} load")
    print(f"RESULT swapins={_swapins() - sw0} count")


if __name__ == "__main__":
    main()
