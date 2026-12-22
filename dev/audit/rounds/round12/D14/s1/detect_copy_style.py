#!/usr/bin/env python3
"""D14-s1 detector for N-copy-style.

Metric: count of user-facing strings mixing straight quotes (`"`/`'`) and
typographic quotes or using inconsistent degree notation across shipped
translation files and card STRINGS.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_copy_style.py
Expected: mixed_quote_files + mixed_card_langs on baseline; increases under --perturb.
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

_TYPO_CHARS = ("\u201c", "\u201d", "\u2018", "\u2019", "\u201e", "\u201a", "\u00ab", "\u00bb")
# Match quoted spans (two matching quotes enclosing non-space text, not apostrophes inside words).
_STRAIGHT_DQ = re.compile(r'"[^"\n]{1,80}"')
_STRAIGHT_SQ_SPAN = re.compile(r"(?<!\w)'[^'\n]{1,80}'(?!\w)")


def _walk_strings(obj: object) -> list[str]:
    out: list[str] = []
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, dict):
        for v in obj.values():
            out.extend(_walk_strings(v))
    elif isinstance(obj, list):
        for v in obj:
            out.extend(_walk_strings(v))
    return out


_HTML_TAG = re.compile(r"<[^>]+>")


def _analyze_strings(strs: list[str]) -> tuple[int, int, int]:
    """Return (straight_quoted_strings, typo_quoted_strings, bad_deg_strings)."""
    straight = 0
    typo = 0
    bad_deg = 0
    for raw in strs:
        s = _HTML_TAG.sub("", raw).replace('\\"', '"')
        if any(c in s for c in _TYPO_CHARS):
            typo += 1
        if _STRAIGHT_DQ.search(s) or _STRAIGHT_SQ_SPAN.search(s):
            straight += 1
        if re.search(r"\bdeg\s*C\b|\bdegrees\s+C\b", s, re.I):
            bad_deg += 1
    return straight, typo, bad_deg


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Inject a mixed typographic quote in en.json strings in memory")
    ap.add_argument("--clean", action="store_true", help="Run against a uniform-quote synthetic fixture")
    args = ap.parse_args()

    meter = _common.Meter()
    if args.clean:
        strs = ['Set "Target"', "Check 'Mode'", "Limit 20 °C"]
        if args.perturb:
            strs.append("Set \u201cTarget\u201d")
        st, ty, bd = _analyze_strings(strs)
        mixed = int(st > 0 and ty > 0)
        m = meter.finish()
        _common.emit_results([
            ("files_checked", 1, "count"),
            ("mixed_quote_locales", mixed, "count"),
            ("straight_quoted_spans", st, "count"),
            ("typo_quoted_spans", ty, "count"),
            ("bad_degree_strings", bd, "count"),
        ], m)
        return 0

    trans_files = sorted(Path("custom_components/heatpump_optimizer/translations").glob("*.json"))
    mixed_locales = 0
    total_straight = 0
    total_typo = 0
    total_bad_deg = 0
    for tf in trans_files:
        data = json.loads(tf.read_text(encoding="utf-8"))
        strs = _walk_strings(data)
        if args.perturb and tf.stem == "en":
            strs.append("Mixed \u201cstyle\u201d quote")
        st, ty, bd = _analyze_strings(strs)
        total_straight += st
        total_typo += ty
        total_bad_deg += bd
        is_mixed = st > 0 and ty > 0
        if is_mixed:
            mixed_locales += 1
            print(f"MIXED_QUOTES {tf.as_posix()} straight={st} typo={ty}")
        else:
            print(f"LOCALE {tf.stem} straight={st} typo={ty} bad_deg={bd}")
        if bd:
            print(f"BAD_DEG {tf.as_posix()} count={bd}")

    # Check card.js STRINGS blocks per language.
    card_path = Path("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js")
    card_txt = card_path.read_text(encoding="utf-8") if card_path.is_file() else ""
    card_mixed = 0
    # Split rough STRINGS sections by top-level language marker `  en: {`, `  sv: {`, etc.
    for lang in ("en", "sv", "de", "fi", "nb", "da"):
        m_lang = re.search(rf"^\s{{2}}{lang}:\s*\{{", card_txt, re.M)
        if not m_lang:
            continue
        chunk = card_txt[m_lang.end():m_lang.end() + 45000]
        # Extract JSON string values on `"key": "value"` lines.
        vals = re.findall(r':\s*"((?:[^"\\]|\\.)*)"', chunk)
        st, ty, bd = _analyze_strings(vals)
        is_mixed = st > 0 and ty > 0
        if is_mixed:
            card_mixed += 1
            print(f"CARD_MIXED_QUOTES {card_path.as_posix()} lang={lang} straight={st} typo={ty}")
        else:
            print(f"CARD_LOCALE {lang} straight={st} typo={ty} bad_deg={bd}")

    m = meter.finish()
    _common.emit_results([
        ("files_checked", len(trans_files) + 1, "count"),
        ("mixed_quote_locales", mixed_locales, "count"),
        ("card_mixed_quote_locales", card_mixed, "count"),
        ("straight_quoted_spans", total_straight, "count"),
        ("typo_quoted_spans", total_typo, "count"),
        ("bad_degree_strings", total_bad_deg, "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
