"""family_splits: declared entity families whose names do not sort together.

Definition (RCA-BULK-4's ``name_sort_families.py`` / ``family_check.py``,
with the declaration production now carries). Over every entity name each
shipped catalogue publishes (``translations/*.json`` ->
``entity.<platform>.<translation_key>.name``, all platforms in one list, the
way the entity registry's default view sorts), a FAMILY is the set of
entities sharing the first underscore token of the translation_key (the one
in-code family declaration: ``entity_id = <platform>.heat_pump_optimizer_<key>``),
with >= 2 members across platforms -- unless ``const.ENTITY_FAMILY_OVERRIDES``
(the production declaration #1668 / #1760 landed, read here from const.py's
AST) homes the key in another family. A family is SPLIT in a language when its
members do not form one contiguous run in that language's name sort (en:
``casefold()``; sv/fi: a-ring < a-umlaut < o-umlaut after z; de: DIN 5007-1
umlaut fold; nb/da: ae < o-stroke < a-ring after z). ``tests/entities.py``
imports ``COLLATION`` from here so both share one source.

Headline: split declared families summed across every shipped catalogue.
Details: per-language splits, the legacy en/sv lead-token counts, the TRAIL
partition (last English word) for reference only -- the owner declined
renames for it at #797 -- and the extra runs.

Reads all shipped catalogues (JSON) and const.py (AST); stdlib only.
"""
from __future__ import annotations

import ast
import json
import time
from pathlib import Path

from . import common as C

SV_TAIL = str.maketrans({"å": "z\u0001", "ä": "z\u0002", "ö": "z\u0003"})
NO_TAIL = str.maketrans({"æ": "z\u0001", "ø": "z\u0002", "å": "z\u0003"})
DE_FOLD = str.maketrans("äöü", "aou")
COLLATION = {
    "en": lambda n: n.casefold(),
    "sv": lambda n: n.casefold().translate(SV_TAIL),
    # DIN 5007-1, the order HA's de frontend gives: an umlaut sorts as its
    # base vowel (casefold already folds ß to ss).
    "de": lambda n: n.casefold().translate(DE_FOLD),
    # The Finnish alphabet ends z, å, ä, ö (as Swedish); Norwegian and Danish
    # end z, æ, ø, å.
    "fi": lambda n: n.casefold().translate(SV_TAIL),
    "nb": lambda n: n.casefold().translate(NO_TAIL),
    "da": lambda n: n.casefold().translate(NO_TAIL),
}


def sort_key(lang: str):
    return COLLATION[lang]


def runs(order: list, members: set) -> int:
    pos = [i for i, row in enumerate(order) if row in members]
    if len(pos) < 2:
        return 0
    return 1 + sum(1 for a, b in zip(pos, pos[1:]) if b != a + 1)


def _import_aliases(tree: ast.Module) -> dict[str, str]:
    out: dict[str, str] = {}
    for s in ast.walk(tree):
        if isinstance(s, ast.ImportFrom) and s.level == 0 and s.module:
            for a in s.names:
                out.setdefault(a.asname or a.name, f"{s.module}.{a.name}")
        elif isinstance(s, ast.Import):
            for a in s.names:
                out.setdefault(a.asname or a.name.split(".")[0], a.name)
    return out


def _call_target(func: ast.AST, aliases: dict[str, str]) -> str | None:
    if isinstance(func, ast.Name):
        return aliases.get(func.id, func.id)
    if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
        base = aliases.get(func.value.id, func.value.id)
        return f"{base}.{func.attr}"
    return None


def _eval_override_expr(node: ast.AST, env: dict[str, object], aliases: dict[str, str]):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Tuple):
        return tuple(_eval_override_expr(e, env, aliases) for e in node.elts)
    if isinstance(node, ast.List):
        return [_eval_override_expr(e, env, aliases) for e in node.elts]
    if isinstance(node, ast.Set):
        return {_eval_override_expr(e, env, aliases) for e in node.elts}
    if isinstance(node, ast.Name):
        if node.id in env:
            return env[node.id]
        raise ValueError(f"unresolved name {node.id!r} in ENTITY_FAMILY_OVERRIDES")
    if isinstance(node, ast.Dict):
        out: dict = {}
        for k, v in zip(node.keys, node.values):
            val = _eval_override_expr(v, env, aliases)
            if k is None:
                if not isinstance(val, dict):
                    raise ValueError("non-mapping spread in ENTITY_FAMILY_OVERRIDES")
                out.update(val)
            else:
                out[_eval_override_expr(k, env, aliases)] = val
        return out
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        left = _eval_override_expr(node.left, env, aliases)
        right = _eval_override_expr(node.right, env, aliases)
        if not (isinstance(left, dict) and isinstance(right, dict)):
            raise ValueError("non-mapping operand to | in ENTITY_FAMILY_OVERRIDES")
        return {**left, **right}
    if isinstance(node, ast.Call):
        tgt = _call_target(node.func, aliases)
        if tgt in ("MappingProxyType", "types.MappingProxyType"):
            if len(node.args) != 1 or node.keywords:
                raise ValueError("unsupported MappingProxyType arguments in ENTITY_FAMILY_OVERRIDES")
            inner = _eval_override_expr(node.args[0], env, aliases)
            if not isinstance(inner, dict):
                raise ValueError("MappingProxyType argument is not a mapping in ENTITY_FAMILY_OVERRIDES")
            return dict(inner)
        if tgt in ("dict", "builtins.dict"):
            out = {}
            if len(node.args) > 1:
                raise ValueError("unsupported dict() arity in ENTITY_FAMILY_OVERRIDES")
            if node.args:
                arg = _eval_override_expr(node.args[0], env, aliases)
                out.update(arg)
            for kw in node.keywords:
                val = _eval_override_expr(kw.value, env, aliases)
                if kw.arg is None:
                    if not isinstance(val, dict):
                        raise ValueError("non-mapping **kw in ENTITY_FAMILY_OVERRIDES")
                    out.update(val)
                else:
                    out[kw.arg] = val
            return out
        if tgt in ("dict.fromkeys", "builtins.dict.fromkeys"):
            if not (1 <= len(node.args) <= 2) or node.keywords:
                raise ValueError("unsupported dict.fromkeys arguments in ENTITY_FAMILY_OVERRIDES")
            keys = _eval_override_expr(node.args[0], env, aliases)
            val = _eval_override_expr(node.args[1], env, aliases) if len(node.args) == 2 else None
            return dict.fromkeys(keys, val)
        raise ValueError(f"unsupported call {ast.unparse(node.func)!r} in ENTITY_FAMILY_OVERRIDES")
    raise ValueError(f"unsupported expression {type(node).__name__} in ENTITY_FAMILY_OVERRIDES")


def _check_no_override_mutation(tree: ast.Module) -> None:
    top_ids = {id(s) for s in tree.body}
    for n in ast.walk(tree):
        if isinstance(n, (ast.Assign, ast.AnnAssign)) and id(n) not in top_ids:
            targets = n.targets if isinstance(n, ast.Assign) else [n.target]
            if any(isinstance(t, ast.Name) and t.id == "ENTITY_FAMILY_OVERRIDES" for t in targets):
                raise ValueError("ENTITY_FAMILY_OVERRIDES assigned outside module top level")
        if isinstance(n, ast.AugAssign) and isinstance(n.target, ast.Name) \
                and n.target.id == "ENTITY_FAMILY_OVERRIDES":
            raise ValueError("ENTITY_FAMILY_OVERRIDES mutated via augmented assignment")
        if isinstance(n, ast.Subscript) and isinstance(n.ctx, (ast.Store, ast.Del)) \
                and isinstance(n.value, ast.Name) and n.value.id == "ENTITY_FAMILY_OVERRIDES":
            raise ValueError("ENTITY_FAMILY_OVERRIDES mutated via subscript")
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) \
                and isinstance(n.func.value, ast.Name) and n.func.value.id == "ENTITY_FAMILY_OVERRIDES" \
                and n.func.attr in C.MUTATORS:
            raise ValueError(f"ENTITY_FAMILY_OVERRIDES mutated via .{n.func.attr}()")


def overrides(root: Path) -> dict[str, str]:
    p = Path(root) / C.PKG_REL / "const.py"
    if not p.exists():
        return {}
    tree = ast.parse(p.read_text())
    aliases = _import_aliases(tree)
    _check_no_override_mutation(tree)
    env: dict[str, object] = {}
    found: dict[str, str] | None = None
    for s in tree.body:
        if isinstance(s, ast.Assign):
            targets, val = s.targets, s.value
        elif isinstance(s, ast.AnnAssign):
            targets, val = [s.target], s.value
        else:
            continue
        is_ov = any(isinstance(t, ast.Name) and t.id == "ENTITY_FAMILY_OVERRIDES" for t in targets)
        if is_ov:
            if found is not None or len(targets) != 1 or val is None:
                raise ValueError("ENTITY_FAMILY_OVERRIDES must have one direct assignment")
            raw = _eval_override_expr(val, env, aliases)
            if not isinstance(raw, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in raw.items()):
                raise ValueError("ENTITY_FAMILY_OVERRIDES must evaluate to dict[str, str]")
            found = raw
            env["ENTITY_FAMILY_OVERRIDES"] = raw
        elif len(targets) == 1 and isinstance(targets[0], ast.Name) and val is not None:
            try:
                env[targets[0].id] = _eval_override_expr(val, env, aliases)
            except (ValueError, TypeError):
                pass
    return found if found is not None else {}


OV: dict[str, str] = {}


def families(rows, how):
    fam: dict[str, set] = {}
    for plat, key, en, _sv in rows:
        if how == "DECLARED":
            tok = OV.get(key, key.split("_")[0])
        else:
            tok = key.split("_")[0] if how == "KEY" else en.split()[-1].strip("()").casefold()
        fam.setdefault(tok, set()).add((plat, key))
    return {k: v for k, v in fam.items() if len(v) >= 2}


def split(rows, how, lang):
    idx = 2 if lang == "en" else 3
    order = [(p, k) for p, k, *_ in sorted(rows, key=lambda r: sort_key(lang)(r[idx]))]
    out = []
    for tok, members in sorted(families(rows, how).items()):
        r = runs(order, members)
        if r > 1:
            out.append((tok, r, sorted(row[idx] for row in rows if (row[0], row[1]) in members)))
    return out


def _split_catalogue(cat_rows, fam_map, lang: str):
    key_fn = sort_key(lang)
    order = [(p, k) for p, k, _names in sorted(cat_rows, key=lambda r: key_fn(r[2][lang]))]
    out = []
    for tok, members in sorted(fam_map.items()):
        r = runs(order, members)
        if r > 1:
            out.append((tok, r, sorted(row[2][lang] for row in cat_rows if (row[0], row[1]) in members)))
    return out


def load_langs(root: Path) -> list[str]:
    d = Path(root) / C.PKG_REL / "translations"
    return sorted(p.stem for p in d.glob("*.json"))


def load_catalogue(root: Path) -> tuple[list[str], list[tuple[str, str, dict[str, str]]]]:
    d = Path(root) / C.PKG_REL / "translations"
    langs = load_langs(root)
    tables = {lang: json.loads((d / f"{lang}.json").read_text())["entity"] for lang in langs}
    en = tables["en"]
    rows = [
        (plat, key, {lang: tables[lang].get(plat, {}).get(key, {}).get("name", "~" + key) for lang in langs})
        for plat, ents in en.items()
        for key in ents
    ]
    return langs, rows


def load_rows(root: Path):
    d = Path(root) / C.PKG_REL / "translations"
    en = json.loads((d / "en.json").read_text())["entity"]
    sv = json.loads((d / "sv.json").read_text())["entity"]
    return [(plat, key, body["name"], sv.get(plat, {}).get(key, {}).get("name", "~" + key))
            for plat, ents in en.items() for key, body in ents.items()]


def measure(root: Path) -> dict:
    t0 = time.perf_counter()
    langs, cat_rows = load_catalogue(root)
    rows = [(p, k, names["en"], names.get("sv", "~" + k)) for p, k, names in cat_rows]
    OV.clear()
    OV.update(overrides(root))
    fams = {how: families(rows, how) for how in ("DECLARED", "KEY", "TRAIL")}
    res = {}
    for how in ("DECLARED", "KEY", "TRAIL"):
        for lang in langs:
            res[(how, lang)] = _split_catalogue(cat_rows, fams[how], lang)
    decl_by_lang = {lang: res[("DECLARED", lang)] for lang in langs}
    total_splits = sum(len(v) for v in decl_by_lang.values())
    all_decl = [item for v in decl_by_lang.values() for item in v]
    return {
        "metric": "family_splits",
        "value": total_splits,
        "details": {
            "names": len(rows),
            "languages": langs,
            "declared_families": len(fams["DECLARED"]),
            "overrides": len(OV),
            "raw_lead_token_splits_en_sv": [len(res.get(("KEY", "en"), [])), len(res.get(("KEY", "sv"), []))],
            "declared_split_en": [f"{t} ({r} runs): {n}" for t, r, n in decl_by_lang.get("en", [])],
            "declared_split_sv": [f"{t} ({r} runs): {n}" for t, r, n in decl_by_lang.get("sv", [])],
            "declared_splits_by_lang": {
                lang: [f"{t} ({r} runs): {n}" for t, r, n in items]
                for lang, items in decl_by_lang.items()
                if items
            },
            "extra_runs": sum(r - 1 for _, r, _ in all_decl),
            "trail_split_en_reference": len(res.get(("TRAIL", "en"), [])),
            "trail_split_sv_reference": len(res.get(("TRAIL", "sv"), [])),
        },
        "runtime_s": round(time.perf_counter() - t0, 3),
    }


