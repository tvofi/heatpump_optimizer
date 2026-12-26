#!/usr/bin/env python3
"""Readings of the round-12 structure-counter findings (D7-s1-01, D7-s1-02, D10-s3-02, the import carry).

Usage: python3 -I dev/audit/harnesses/r12_structure_counters_f.py [ROOT]

ROOT is the tree to read (default: this one), so one copy reads both ends.
Its own ``tests/structure.py`` and archscore engine do the counting:

* cycles: which spellings of the edge ``b -> a`` close the cycle ``a -> b -> a``;
  the last two forms are nulls, imports that never run;
* roles: coordinator parameters the scorer's engine names and the ratchet's does not;
* entries: parameters named as a config entry and typed ``Any`` or not at all;
* carry: whether a symbol used only through an import inside a function reads dead.
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else repo_root(__file__)
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools" / "audit")]

import structure as S  # noqa: E402
from archscore.metrics import common as C  # noqa: E402

GUARD = "from typing import TYPE_CHECKING"
BODY = "if TYPE_CHECKING:\n    from .a import f\n"
CYCLES = {
    "relative": "from .a import f\n",
    "absolute": "from custom_components.heatpump_optimizer.a import f\n",
    "import_module": "import importlib\nimportlib.import_module('.a', __package__)\n",
    "import_module, built name": "import importlib\nimportlib.import_module(f'{__package__}.a')\n",
    "__import__": "__import__('custom_components.heatpump_optimizer.a')\n",
    "under a rebound flag": f"{GUARD}\nTYPE_CHECKING = True\n{BODY}",
    "under the module's own flag": f"TYPE_CHECKING = True\n{BODY}",
    "null: under typing's flag": f"{GUARD}\n{BODY}",
    "null: under an alias of typing's flag": f"{GUARD} as TC\nif TC:\n    from .a import f\n",
}


def parsed(**mods: str) -> list[tuple[Path, ast.Module]]:
    return [(S.PACKAGE_DIR / f"{name}.py", ast.parse(src)) for name, src in mods.items()]


def missed_roles() -> tuple[int, list[str]]:
    package = S.Package(S.module_trees())
    roles = S.CoordinatorRoles(package)
    ratchet = {(mod, fn.name, fn.lineno, p) for fid, (mod, _cls, fn) in package.units.items()
               for p in roles.params.get(fid, ())}
    scored = C.load(str(ROOT))
    roles_of, _reached = C.engine(scored).propagate(None)
    scorer = {(fn.mod, fn.name, fn.node.lineno, p) for qual, fn in scored.funcs.items() for p in fn.params
              if C.COORD in roles_of.get(qual, {}).get(p, frozenset())}
    return len(scorer), [f"{mod}.{fn}({p})" for mod, fn, _line, p in sorted(scorer - ratchet)]


def untyped_entries() -> list[str]:
    out = []
    for path, tree in S.module_trees():
        for fn in ast.walk(tree):
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for p in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs:
                    if p.arg in ("entry", "config_entry", "_entry") \
                            and (p.annotation is None or ast.unparse(p.annotation) == "Any"):
                        out.append(f"{path.stem}.{fn.name}")
    return out


def carried_symbol_reads_dead() -> bool:
    trees = parsed(low="def floor(): pass\n",
                   sensor="def async_setup_entry():\n    from .low import floor\n    return floor()\n")
    package = S.Package(trees)
    dead = S.live_census(trees, package, S.ReceiverTypes(package), ha_loaded=frozenset({"sensor"}))[0]
    return any(name == "floor" for _rel, _line, name in dead)


def main() -> int:
    for name, src in CYCLES.items():
        print(f"cycle, {name}: {len(S.import_cycle_modules(parsed(a='from .b import g', b=src)))}")
    scored, missed = missed_roles()
    print(f"coordinator parameters the scorer sees: {scored}; missed by the ratchet: {len(missed)}")
    print("".join(f"  {m}\n" for m in missed), end="")
    entries = untyped_entries()
    in_scope = [e for e in entries if e.split(".")[0] in ("circulation", "config_flow", "scenario_offer")]
    print(f"untyped entry parameters: {len(entries)}, in D10-s3-02's three modules: {len(in_scope)}")
    print(f"a function-scope import's symbol reads dead: {carried_symbol_reads_dead()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
