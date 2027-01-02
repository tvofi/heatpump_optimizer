"""family_splits: declared entity families whose names do not sort together.

Definition (the enumerator of dev/audit/rca/RCA-BULK-4.md,
with the declaration production now carries). Over every entity name each
shipped catalogue publishes (``translations/*.json`` ->
``entity.<platform>.<translation_key>.name``, or the device's name for an
entity class that says ``_attr_name = None``; all platforms in one list, the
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


TABLE = "ENTITY_FAMILY_OVERRIDES"


def _mentions(tree: ast.AST, name: str) -> list[ast.AST]:
    """Every node that spells ``name``: a name, an attribute, an import of it, or a string that is it
    (``globals()["..."]``, ``setattr(const, "...")``)."""
    return [n for n in C.walk(tree)
            if (isinstance(n, ast.Name) and n.id == name) or (isinstance(n, ast.Attribute) and n.attr == name)
            or (isinstance(n, ast.alias) and name in (n.name, n.asname))
            or (isinstance(n, ast.Constant) and n.value == name)]


def _refuse_written_elsewhere(pkg_dir: Path) -> None:
    """No other module may write the table: a store to it, a delete of it, or a mutating call on it."""
    for p in sorted(pkg_dir.rglob("*.py")):
        tree = C.parsed(p, pkg_dir.parents[1])
        if p == pkg_dir / "const.py" or not _mentions(tree, TABLE):
            continue
        imports = C.external_imports(tree)
        names = {TABLE} | {a.asname for a in C.walk(tree) if isinstance(a, ast.alias) and a.name == TABLE and a.asname}

        def is_table(e: ast.AST) -> bool:
            return (isinstance(e, ast.Name) and e.id in names) or (isinstance(e, ast.Attribute) and e.attr == TABLE)
        for n in C.walk(tree):
            hit = C.mutation_of(n, imports) if isinstance(n, ast.Call) else None
            stored = n.value if isinstance(n, ast.Subscript) else n
            if (hit and is_table(hit[0])) or (is_table(stored) and isinstance(n.ctx, (ast.Store, ast.Del))) \
                    or (isinstance(n, ast.Constant) and n.value == TABLE):
                raise ValueError(f"{TABLE} written in {p.name}:{n.lineno}")


def overrides(root: Path) -> dict[str, str]:
    """The table production reads, evaluated from const.py's AST, or a refusal. Readable is one spelling:
    a single module-level ``TABLE = <expression>``, over literals and module constants, and no other mention
    of the table there. A constant the expression reads is held to the same rule when it is mutable, so no
    alias can change the table after it is read. Anything else raises: an unreadable table is no empty one."""
    p = Path(root) / C.PKG_REL / "const.py"
    if not p.exists():
        return {}
    tree = C.parsed(p, Path(root))
    mentions = _mentions(tree, TABLE)
    if not mentions:
        if any(isinstance(n, ast.alias) and n.name == "*" for n in C.walk(tree)):
            raise ValueError(f"{TABLE} may come from a star import")
        return {}
    direct = {id(t): (s, t) for s in tree.body if isinstance(s, (ast.Assign, ast.AnnAssign)) and s.value is not None
              for t in (s.targets if isinstance(s, ast.Assign) else [s.target]) if isinstance(t, ast.Name)}
    if len(mentions) != 1 or id(mentions[0]) not in direct:
        raise ValueError(f"{TABLE} must be named once in const.py, by one direct module-level assignment")
    _refuse_written_elsewhere(p.parent)
    stmt, _target = direct[id(mentions[0])]
    bound: dict[str, list] = {}
    for t, v, ops in C.bindings(tree):
        if isinstance(t, ast.Name):
            bound.setdefault(t.id, []).append((t, v, ops))
    loads: dict[str, int] = {}
    for n in C.walk(tree):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
            loads[n.id] = loads.get(n.id, 0) + 1
    aliases = C.external_imports(tree)

    class Constants(dict):
        """Module constants by name, each evaluated when the table reads it."""

        def __contains__(self, name) -> bool:
            return len(bound.get(name, ())) == 1 and id(bound[name][0][0]) in direct

        def __missing__(self, name):
            value = _eval_override_expr(bound[name][0][1], self, aliases)
            if isinstance(value, (dict, list, set)) and loads.get(name, 0) != 1:
                raise ValueError(f"{TABLE} reads {name}, a mutable constant const.py names elsewhere too")
            return value

    raw = _eval_override_expr(stmt.value, Constants(), aliases)
    if not isinstance(raw, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in raw.items()):
        raise ValueError(f"{TABLE} must evaluate to dict[str, str]")
    return raw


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


def device_named(root: Path) -> set[tuple[str, str]]:
    """(platform, translation_key) of each entity class that sets ``_attr_name = None``: Home Assistant shows it
    under the device's own name and never reads its catalogue name (#5216)."""
    out = set()
    for p in sorted((Path(root) / C.PKG_REL).glob("*.py")):
        for cls in (n for n in C.walk(C.parsed(p, Path(root))) if isinstance(n, ast.ClassDef)):
            said = {t.id: s.value.value for s in cls.body if isinstance(s, (ast.Assign, ast.AnnAssign)) and isinstance(s.value, ast.Constant)
                    for t in (s.targets if isinstance(s, ast.Assign) else [s.target]) if isinstance(t, ast.Name)}
            if "_attr_name" in said and said["_attr_name"] is None and "_attr_translation_key" in said:
                out.add((p.stem, said["_attr_translation_key"]))
    return out


def load_catalogue(root: Path) -> tuple[list[str], list[tuple[str, str, dict[str, str]]]]:
    d = Path(root) / C.PKG_REL / "translations"
    langs = load_langs(root)
    whole = {lang: json.loads((d / f"{lang}.json").read_text()) for lang in langs}
    tables = {lang: whole[lang]["entity"] for lang in langs}
    en, by_device = tables["en"], device_named(root)

    def shown(lang: str, plat: str, key: str) -> str:
        own = tables[lang].get(plat, {}).get(key, {}).get("name", "~" + key)
        return whole[lang].get("device", {}).get(key, {}).get("name", own) if (plat, key) in by_device else own
    rows = [
        (plat, key, {lang: shown(lang, plat, key) for lang in langs})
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


