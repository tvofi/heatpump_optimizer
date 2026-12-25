#!/usr/bin/env python3
"""Which Home Assistant calls the package makes start a task inside Home Assistant (N-untracked-task).

The enumerator `tools/audit/classes/n_untracked_task.py` knows spawners by name. This reads the names off
Home Assistant's own source instead: every `async_*` function (and `ServiceRegistry.call`) in core.py,
config_entries.py and helpers/ whose body calls a spawner, that the package also calls by name.

    python3 dev/audit/harnesses/ha_task_spawners.py <directory holding homeassistant/> [package directory]

One `KNOWN` line per such name the enumerator reads, one `LEFT` line per name it does not, with where Home
Assistant defines it and where the package calls it. Every `LEFT` name needs a reason, since the match is
by name: the package may define a function of that name itself. A Home Assistant tree without core.py exits 1.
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


ROOT = repo_root(__file__)
sys.path.insert(0, str(ROOT / "tools" / "audit" / "classes"))
import n_untracked_task as enumerator  # noqa: E402


def called(tree: ast.AST) -> dict[str, list[int]]:
    """The names `tree` calls or hands on as an attribute, with their lines."""
    out: dict[str, list[int]] = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Attribute):
            out.setdefault("services.call" if n.attr == "call" and enumerator._terminal(n.value) == "services" else n.attr, []).append(n.lineno)
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
            out.setdefault(n.func.id, []).append(n.lineno)
    return out


def main(argv: list[str]) -> int:
    if not argv:
        raise SystemExit("usage: ha_task_spawners.py <directory holding homeassistant/> [package directory]")
    ha = Path(argv[0]) / "homeassistant"
    pkg = Path(argv[1]) if len(argv) > 1 else ROOT / "custom_components" / "heatpump_optimizer"
    if not (ha / "core.py").is_file():
        raise SystemExit(f"no Home Assistant source under {argv[0]}")
    spawning: dict[str, list[str]] = {}
    for path in [ha / "core.py", ha / "config_entries.py", *sorted((ha / "helpers").rglob("*.py"))]:
        for fn in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) and enumerator.SPAWNERS & set(called(fn)):
                name = "services.call" if fn.name == "call" else fn.name
                if name.startswith("async_") or name == "services.call":
                    spawning.setdefault(name, []).append(f"{path.relative_to(ha)}:{fn.lineno}")
    sites: dict[str, list[str]] = {}
    for path in sorted(pkg.rglob("*.py")):
        for name, lines in called(ast.parse(path.read_text(encoding="utf-8"))).items():
            sites.setdefault(name, []).extend(f"{path.relative_to(pkg)}:{line}" for line in lines)
    known = enumerator.NAMED | {"services.call"}
    met = sorted(set(spawning) & set(sites))
    for name in met:
        print(f"{'KNOWN' if name in known else 'LEFT'} {name} defined {' '.join(spawning[name])} called {' '.join(sites[name])}")
    print(f"RESULT known={len(known & set(met))} left={len(set(met) - known)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
