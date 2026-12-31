#!/usr/bin/env python3
"""D8.M3 full universe sweep: entity ordering, declared families, and translations.

Metric: Count of declared-family splits across all 6 languages (catalogue/shown name)
        and within-platform entity_id sorts, plus strings.json vs translations parity.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s2-twin/h_m3_sweep.py
Expected: universe_cells=1152 examined_cells=1152 entities=92 declared_splits_default=0
          missing_translation_keys=0 (tolerance: exact)
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, Python 3.14.7, Node 22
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

import asyncio
import importlib
import json
import pathlib
import re
import subprocess
import sys
import time
import unicodedata
from collections import defaultdict
from unittest import mock

_ROOT = pathlib.Path.cwd()
sys.path.insert(0, str(_ROOT / "custom_components"))
sys.path.insert(0, str(_ROOT / "tests"))
sys.path.insert(0, str(_ROOT / "tools" / "audit"))

import golden
from archscore.metrics import family_splits
from harness import FakeEntry, FakeHass
from heatpump_optimizer import const, pump_arbiter
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.entity import HeatPumpOptimizerEntity


def _swapins() -> int:
    try:
        for line in pathlib.Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _flatten(mapping: dict, prefix: str = "") -> dict:
    out = {}
    for k, v in mapping.items():
        path = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            out.update(_flatten(v, path))
        else:
            out[path] = v
    return out


async def _collect_all() -> tuple[list[tuple[str, object]], int]:
    cfg = dict(golden.coordinator_scenarios()["coord_all_features"])
    cfg.update(
        {
            const.CONF_HYBRID_SOURCE_ENABLED: True,
            const.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.room1", "sensor.room2"],
            const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON,
            const.CONF_PUMP_DUTY_MODE: pump_arbiter.DUTY_CONTROL,
            const.CONF_UPPER_EMITTER: const.EMITTER_FLOOR,
            const.CONF_LOWER_EMITTER: const.EMITTER_FLOOR,
        }
    )
    hass = FakeHass()
    entry = FakeEntry(data=cfg, entry_id="audit_entry")
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord

    pin_calls = 0
    orig_pin = HeatPumpOptimizerEntity._pin_identity

    def _wrapped_pin(self, *args, **kwargs):
        nonlocal pin_calls
        pin_calls += 1
        return orig_pin(self, *args, **kwargs)

    out: list[tuple[str, object]] = []
    with mock.patch.object(HeatPumpOptimizerEntity, "_pin_identity", _wrapped_pin):
        for plat in ("binary_sensor", "button", "climate", "datetime", "sensor", "switch"):
            mod = importlib.import_module(f"heatpump_optimizer.{plat}")
            ents: list[object] = []
            await mod.async_setup_entry(
                hass, entry, lambda es, update_before_add=False, _e=ents: _e.extend(es)
            )
            for ent in ents:
                out.append((plat, ent))
    return out, pin_calls


def main() -> None:
    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    sw0 = _swapins()

    pkg = _ROOT / "custom_components" / "heatpump_optimizer"
    sj = json.loads((pkg / "strings.json").read_text())
    langs = sorted(p.stem for p in (pkg / "translations").glob("*.json"))
    tr = {l: json.loads((pkg / "translations" / f"{l}.json").read_text()) for l in langs}

    enum_lines = subprocess.check_output(
        [sys.executable, "tools/audit/enumerate.py", "d8-cells", "--repo", "."],
        text=True,
    ).splitlines()

    ents, pin_calls = asyncio.run(_collect_all())
    code_keys = {(p, getattr(e, "_attr_translation_key", None)) for p, e in ents}
    sj_keys = {(p, k) for p, d in sj["entity"].items() for k in d}

    # Verify every d8-cells facet exists across all languages.
    # climate.heat_pump_optimizer attr=preset_mode has state map without attr .name leaf.
    examined_cells = 0
    missing_cells = 0
    for line in enum_lines:
        lang, rest = line.split(" ", 1)
        pk, facet = rest.split(" ", 1)
        pl, key = pk.split(".", 1)
        body = tr[lang].get("entity", {}).get(pl, {}).get(key)
        if body is None:
            missing_cells += 1
        elif facet == "name":
            if "name" not in body:
                missing_cells += 1
        elif facet.startswith("state="):
            sk = facet.removeprefix("state=")
            if sk not in body.get("state", {}):
                missing_cells += 1
        elif ":state=" in facet:
            attr, sk = facet.removeprefix("attr=").split(":state=", 1)
            if sk not in body.get("state_attributes", {}).get(attr, {}).get("state", {}):
                missing_cells += 1
        elif facet.startswith("attr="):
            attr = facet.removeprefix("attr=")
            if attr not in body.get("state_attributes", {}):
                missing_cells += 1
        examined_cells += 1

    # strings.json vs translations/*.json full leaf parity & checks
    sf_all = _flatten(sj)
    ph_re = re.compile(r"\{[a-zA-Z0-9_]+\}")
    missing_keys = extra_keys = en_diffs = placeholder_diffs = nfd_count = dup_state_labels = 0
    empty_entity_leaves = 0
    for lang in langs:
        tf_all = _flatten(tr[lang])
        missing_keys += len(set(sf_all) - set(tf_all))
        extra_keys += len(set(tf_all) - set(sf_all))
        for k, v in sf_all.items():
            tv = tf_all.get(k)
            if not isinstance(tv, str):
                continue
            if lang == "en" and tv != v:
                en_diffs += 1
            if set(ph_re.findall(v)) != set(ph_re.findall(tv)):
                placeholder_diffs += 1
            if unicodedata.normalize("NFC", tv) != tv:
                nfd_count += 1
            if k.startswith("entity.") and not tv.strip():
                empty_entity_leaves += 1
        for pl, ents_d in tr[lang]["entity"].items():
            for k, body in ents_d.items():
                inv: dict[str, list[str]] = defaultdict(list)
                for sk, sv in body.get("state", {}).items():
                    inv[sv.casefold().strip()].append(sk)
                dup_state_labels += sum(1 for v in inv.values() if len(v) > 1)
                for ab in body.get("state_attributes", {}).values():
                    if isinstance(ab, dict) and "state" in ab:
                        inv2: dict[str, list[str]] = defaultdict(list)
                        for sk, sv in ab["state"].items():
                            inv2[sv.casefold().strip()].append(sk)
                        dup_state_labels += sum(1 for v in inv2.values() if len(v) > 1)

    # Options parity for all ENUM sensors
    enum_option_mismatches = 0
    for p, e in ents:
        opts = getattr(e, "_attr_options", None)
        tk = getattr(e, "_attr_translation_key", None)
        if opts is not None:
            st_keys = set(sj["entity"][p][tk].get("state", {}))
            if set(opts) != st_keys:
                enum_option_mismatches += 1

    # Shared IDs across platforms
    by_oid: dict[str, list[str]] = defaultdict(list)
    by_uid: dict[str, list[str]] = defaultdict(list)
    for p, e in ents:
        by_oid[e.entity_id.split(".", 1)[1]].append(e.entity_id)
        by_uid[e._attr_unique_id].append(e.entity_id)
    shared_oid_across_platforms = sum(1 for v in by_oid.values() if len(v) > 1)
    shared_uid_across_platforms = sum(1 for v in by_uid.values() if len(v) > 1)

    # Declared families & within-platform entity_id sorts & cross-platform entity_id splits
    ov = family_splits.overrides(_ROOT)
    fam_map: dict[str, set[tuple[str, str]]] = defaultdict(set)
    for p, e in ents:
        tk = e._attr_translation_key
        fam_map[ov.get(tk, tk.split("_")[0])].add((p, tk))
    decl_fams = {t: m for t, m in fam_map.items() if len(m) >= 2}
    singletons = {t for t, m in fam_map.items() if len(m) == 1}

    within_plat_eid_splits = 0
    for plat in sorted({p for p, _ in ents}):
        sub = [(p, e) for p, e in ents if p == plat]
        order_p = [(p, e._attr_translation_key) for p, e in sorted(sub, key=lambda pe: pe[1].entity_id)]
        for tok, m in decl_fams.items():
            pm = {(p, k) for p, k in m if p == plat}
            if len(pm) >= 2 and family_splits.runs(order_p, pm) > 1:
                within_plat_eid_splits += 1

    order_eid = [(p, e._attr_translation_key) for p, e in sorted(ents, key=lambda pe: pe[1].entity_id)]
    cross_plat_eid_splits = sum(1 for m in decl_fams.values() if family_splits.runs(order_eid, m) > 1)

    # family_splits.measure() default + perturbation
    fs_res = family_splits.measure(_ROOT)
    decl_splits_default = int(fs_res["value"])

    _, cat_rows = family_splits.load_catalogue(_ROOT)
    pert_rows = [
        (p, k, {**names, "en": "Observed COP"} if names["en"] == "Learning Observed COP" else names)
        for p, k, names in cat_rows
    ]
    pert_en_order = [
        (p, k)
        for p, k, _ in sorted(pert_rows, key=lambda r: family_splits.COLLATION["en"](r[2]["en"]))
    ]
    pert_splits = sum(1 for m in decl_fams.values() if family_splits.runs(pert_en_order, m) > 1)

    # Compare Python COLLATION against Node Intl.Collator on all 92 live entities
    node_payload = {
        "langs": langs,
        "rows": [
            {
                "id": f"{p}.{k}",
                "names": names,
                "shown": {
                    l: (tr[l]["device"]["heat_pump_optimizer"]["name"] if p == "climate" else names[l])
                    for l in langs
                },
            }
            for p, k, names in cat_rows
        ],
    }
    node_js = (
        "const d=JSON.parse(require('fs').readFileSync(0,'utf8'));"
        "const o={};"
        "for(const l of d.langs){"
        "const c=new Intl.Collator(l,{numeric:true});"
        "o[l]={names:[...d.rows].sort((a,b)=>c.compare(a.names[l],b.names[l])).map(r=>r.id),"
        "shown:[...d.rows].sort((a,b)=>c.compare(a.shown[l],b.shown[l])).map(r=>r.id)};}"
        "console.log(JSON.stringify(o));"
    )
    node_out = json.loads(
        subprocess.check_output(["node", "-e", node_js], input=json.dumps(node_payload), text=True)
    )
    icu_order_diffs = 0
    for lang in langs:
        py_n = [f"{p}.{k}" for p, k, _ in sorted(cat_rows, key=lambda r: family_splits.COLLATION[lang](r[2][lang]))]
        py_s = [
            f"{p}.{k}"
            for p, k, _ in sorted(
                cat_rows,
                key=lambda r: family_splits.COLLATION[lang](
                    tr[lang]["device"]["heat_pump_optimizer"]["name"] if r[0] == "climate" else r[2][lang]
                ),
            )
        ]
        if py_n != node_out[lang]["names"]:
            icu_order_diffs += 1
        if py_s != node_out[lang]["shown"]:
            icu_order_diffs += 1

    # Synthetic COLLATION vs Intl.Collator probe (5 pairs)
    syn_pairs = [
        ("da", "Aarhus", "Århus"),
        ("nb", "Aarhus", "Århus"),
        ("de", "Masse", "Maße"),
        ("de", "Uber", "Über"),
        ("en", "Plan 2", "Plan 10"),
    ]
    syn_js = (
        "const ps=JSON.parse(require('fs').readFileSync(0,'utf8'));"
        "console.log(JSON.stringify(ps.map(([l,a,b])=>{"
        "const c=new Intl.Collator(l,{numeric:true}).compare(a,b);"
        "return c===0?0:(c<0?-1:1);})));"
    )
    syn_icu = json.loads(
        subprocess.check_output(["node", "-e", syn_js], input=json.dumps(syn_pairs), text=True)
    )
    syn_diffs = 0
    for (l, a, b), icu_c in zip(syn_pairs, syn_icu):
        ka, kb = family_splits.COLLATION[l](a), family_splits.COLLATION[l](b)
        py_c = -1 if ka < kb else (1 if ka > kb else 0)
        if py_c != icu_c:
            syn_diffs += 1

    print(f"RESULT universe_cells={len(enum_lines)} cells")
    print(f"RESULT examined_cells={examined_cells} cells")
    print(f"RESULT missing_cells={missing_cells} cells")
    print(f"RESULT entities={len(ents)} entities")
    print(f"RESULT pin_identity_calls={pin_calls} calls")
    print(f"RESULT code_vs_strings_diff={len(code_keys ^ sj_keys)} keys")
    print(f"RESULT declared_families={len(decl_fams)} families")
    print(f"RESULT singleton_families={len(singletons)} families")
    print(f"RESULT strings_leaves_total={len(sf_all)} leaves")
    print(f"RESULT missing_translation_keys={missing_keys} keys")
    print(f"RESULT extra_translation_keys={extra_keys} keys")
    print(f"RESULT en_vs_strings_diffs={en_diffs} keys")
    print(f"RESULT placeholder_diffs={placeholder_diffs} keys")
    print(f"RESULT nfd_strings={nfd_count} strings")
    print(f"RESULT empty_entity_leaves={empty_entity_leaves} leaves")
    print(f"RESULT dup_state_labels={dup_state_labels} labels")
    print(f"RESULT enum_option_mismatches={enum_option_mismatches} enums")
    print(f"RESULT shared_oid_across_platforms={shared_oid_across_platforms} ids")
    print(f"RESULT shared_uid_across_platforms={shared_uid_across_platforms} ids")
    print(f"RESULT within_platform_eid_splits={within_plat_eid_splits} splits")
    print(f"RESULT cross_platform_eid_splits={cross_plat_eid_splits} splits")
    print(f"RESULT declared_splits_default={decl_splits_default} splits")
    print(f"RESULT declared_splits_perturbed_rename={pert_splits} splits")
    print(f"RESULT live_icu_order_diffs={icu_order_diffs} orderings")
    print(f"RESULT synthetic_icu_collation_diffs={syn_diffs} pairs")

    t_proc = time.process_time() - t_proc0
    t_thr = time.thread_time() - t_thr0
    tf = round(t_proc / t_thr, 4) if t_thr > 0 else 1.0
    print(f"RESULT thread_factor={tf} ratio")
    print(f"RESULT load1={round(os.getloadavg()[0], 2)} load")
    print(f"RESULT swapins={_swapins() - sw0} count")


if __name__ == "__main__":
    main()
