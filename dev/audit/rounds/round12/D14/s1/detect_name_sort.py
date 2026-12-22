#!/usr/bin/env python3
"""D14-s1 detector for N-name-sort (C2, C24).

Metric: count of entity-family sort splits across shipped translation languages
(en, sv, da, de, fi, nb) plus card label groups.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_name_sort.py
Expected: integer split count across all 6 languages (increases under --perturb).
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: linux-x86_64
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common

_common.pin_threads()

import argparse
import json
import re

from custom_components.heatpump_optimizer import const


def _fam_token(key: str) -> str:
    return const.ENTITY_FAMILY_OVERRIDES.get(key, key.split("_")[0])


def _fam_runs(order: list[tuple[str, str]], members: set[tuple[str, str]]) -> int:
    pos = [i for i, row in enumerate(order) if row in members]
    if not pos:
        return 0
    return 1 + sum(1 for a, b in zip(pos, pos[1:]) if b != a + 1)


def _entity_rows(data: dict) -> dict[tuple[str, str], str]:
    out: dict[tuple[str, str], str] = {}
    entity = data.get("entity") or {}
    for plat, items in entity.items():
        if not isinstance(items, dict):
            continue
        for key, spec in items.items():
            if isinstance(spec, dict) and isinstance(spec.get("name"), str):
                out[(plat, key)] = spec["name"]
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Rename one member's leading token in memory")
    ap.add_argument("--clean", action="store_true", help="Run on a synthetic contiguous-prefix fixture")
    args = ap.parse_args()

    meter = _common.Meter()

    if args.clean:
        rows = {
            ("sensor", "learning_alpha"): "Learning alpha",
            ("sensor", "learning_beta"): "Learning beta",
            ("sensor", "price_now"): "Price now",
            ("sensor", "price_next"): "Price next",
        }
        if args.perturb:
            rows[("sensor", "learning_alpha")] = "Zeta learning alpha"
        order = sorted(rows, key=lambda k: (rows[k].casefold(), k[0], k[1]))
        fams: dict[str, set[tuple[str, str]]] = {}
        for pk in rows:
            fams.setdefault(_fam_token(pk[1]), set()).add(pk)
        splits = sum(1 for m in fams.values() if len(m) >= 2 and _fam_runs(order, m) > 1)
        m = meter.finish()
        _common.emit_results([("languages_checked", 1, "count"), ("family_splits", splits, "count")], m)
        return 0

    trans_dir = Path("custom_components/heatpump_optimizer/translations")
    lang_files = sorted(trans_dir.glob("*.json"))
    total_splits = 0
    total_families_lang = 0
    total_entities = 0
    split_details: list[str] = []

    for lf in lang_files:
        lang = lf.stem
        data = json.loads(lf.read_text(encoding="utf-8"))
        rows = _entity_rows(data)
        total_entities = max(total_entities, len(rows))
        if args.perturb and lang == "en":
            # Perturb one real family member in memory so its lead token breaks contiguity.
            target = next((pk for pk in sorted(rows) if _fam_token(pk[1]) == "learning"), None)
            if target is not None:
                rows[target] = "Zzz " + rows[target]
        fams: dict[str, set[tuple[str, str]]] = {}
        for pk in rows:
            fams.setdefault(_fam_token(pk[1]), set()).add(pk)
        fams = {t: mem for t, mem in fams.items() if len(mem) >= 2}
        total_families_lang += len(fams)
        order = sorted(rows, key=lambda pk: (rows[pk].casefold(), pk[0], pk[1]))
        lang_splits = 0
        for tok, mem in sorted(fams.items()):
            runs = _fam_runs(order, mem)
            if runs > 1:
                lang_splits += 1
                total_splits += 1
                names = [f"{k}={rows[(p, k)]!r}" for p, k in sorted(mem)]
                split_details.append(f"SPLIT {lang} family={tok} runs={runs} members={', '.join(names[:5])}")
        print(f"LANG {lang} entities={len(rows)} families={len(fams)} splits={lang_splits}")

    for line in split_details:
        print(line)

    # Also check card STRINGS entity/section labels referencing split tokens.
    card_path = Path("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js")
    card_txt = card_path.read_text(encoding="utf-8") if card_path.is_file() else ""
    card_lang_blocks = len(re.findall(r"^\s*(?:en|sv|de|da|fi|nb)\s*:\s*\{", card_txt, re.M))

    m = meter.finish()
    _common.emit_results([
        ("languages_checked", len(lang_files), "count"),
        ("entities_per_lang", total_entities, "count"),
        ("family_lang_pairs", total_families_lang, "count"),
        ("family_splits", total_splits, "count"),
        ("card_lang_blocks", card_lang_blocks, "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
