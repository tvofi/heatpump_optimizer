#!/usr/bin/env python3
"""Enumerator for class N-unreleased-hold (#3749), promoted from void.

Mechanism: an actuator the optimizer took over has no release or restore owner
on some exit (stale plan, Off, unload, remove, cooling, or failed restore), so
the device keeps the optimizer's last write.

Static rule (custom_components/heatpump_optimizer):
  1. write-site: every ``services.async_call(...)``, or call of the write door, targeting an actuator (not a
     read-only call with ``return_response=True`` or domain in
     ``READ_ONLY_DOMAINS``) and every ``DisinfectionSwitch(...)`` construction.
     A write site is wired iff its enclosing function or a package caller
     (within 2 hops) calls ``off_restore.async_arm`` / ``async_arm``, its
     module registers an ``off_restore`` consumer/release (or calls
     ``_register_number_restore``), or -- for ``DisinfectionSwitch`` -- both
     ``.release`` and ``.release_blind`` are called in the package.
  2. exit-path: when ``off_restore.py`` exists in the package, every automatic
     release exit must be wired outside ``off_restore.py`` (direct call or
     ``_async_lazy(..., "off_restore").<exit>``):
       - ``cycle-off``     ``off_restore.async_cycle`` with non-False ``off``
       - ``cycle-stale``   ``off_restore.async_cycle`` with non-False ``stale``
       - ``cycle-cooling`` ``off_restore.async_cycle`` with non-False ``cooling``
       - ``mode-off``      ``off_restore.async_mode_change``
       - ``unload``        ``off_restore.async_unload``
       - ``setup-grace``   ``off_restore.async_setup``
       - ``expire``        ``off_restore.async_expire``
       - ``forget``        ``off_restore.async_forget``
  3. hold-release: when ``fault_hold`` holds/consults actuator writes
     (``holding`` / ``consult`` / ``hold``), ``fault_hold.release`` must be
     called in the package.

Usage:
  python3 tools/audit/classes/n_unreleased_hold.py [PKG]
  --null      clean fixture with wired actuator, hold, and all exits: seams=0
  --perturb [cycle-off|cycle-stale|cycle-cooling|unload|unwired-write|hold-release]
              breaks one named site in the clean fixture: seams=1
  --controls  runs the class ratchet controls via ratchet.py
"""
from __future__ import annotations

import argparse
import ast
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from service_calls import domain_node, door_names, sender  # noqa: E402

READ_ONLY_DOMAINS = frozenset({"weather", "ai_task", "recorder", "persistent_notification"})
EXIT_FUNCS = ("async_mode_change", "async_unload", "async_setup", "async_expire", "async_forget")
HOLD_TRIGGERS = frozenset({"holding", "consult", "hold"})
REGISTER_FUNCS = frozenset({"register_consumer", "register_release"})


def _call_name(node: ast.Call) -> str | None:
    f = node.func
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute):
        return f.attr
    return None


def _is_off_restore_target(node: ast.expr) -> bool:
    if isinstance(node, ast.Name) and node.id in ("off_restore", "restore_mod"):
        return True
    if isinstance(node, ast.Await) and isinstance(node.value, ast.Call):
        fn = _call_name(node.value)
        if fn == "_async_lazy" and len(node.value.args) >= 2:
            arg = node.value.args[1]
            return isinstance(arg, ast.Constant) and arg.value == "off_restore"
    return False


def _is_lazy_off_restore_assign(stmt: ast.AST) -> str | None:
    if not isinstance(stmt, ast.Assign) or len(stmt.targets) != 1 or not isinstance(stmt.targets[0], ast.Name):
        return None
    val = stmt.value
    if isinstance(val, ast.Attribute) and _is_off_restore_target(val.value):
        return f"{stmt.targets[0].id}:{val.attr}"
    if _is_off_restore_target(val):
        return f"{stmt.targets[0].id}:*"
    return None


def _const_domain(call: ast.Call, door: set[str]) -> str | None:
    arg = domain_node(call, door)
    return arg.value if isinstance(arg, ast.Constant) and isinstance(arg.value, str) else None


def _has_return_response(call: ast.Call) -> bool:
    return any(
        kw.arg == "return_response" and isinstance(kw.value, ast.Constant) and kw.value.value is True
        for kw in call.keywords
    )


def _is_services_async_call(node: ast.AST, door: set[str]) -> ast.Call | None:
    """``node`` where it sends a service call, itself or through the write door (``service_calls``)."""
    return node if isinstance(node, ast.Call) and sender(node.func, door) is not None else None


def _is_falsey_const(node: ast.expr | None) -> bool:
    if node is None:
        return True
    return isinstance(node, ast.Constant) and node.value in (False, None)


def _arg_for(call: ast.Call, index: int, name: str) -> ast.expr | None:
    for kw in call.keywords:
        if kw.arg == name:
            return kw.value
    return call.args[index] if len(call.args) > index else None


def _is_arm_call(call: ast.Call) -> bool:
    f = call.func
    if isinstance(f, ast.Attribute) and f.attr == "async_arm":
        return isinstance(f.value, ast.Name) and f.value.id == "off_restore"
    return isinstance(f, ast.Name) and f.id == "async_arm"


def _is_register_call(call: ast.Call) -> bool:
    f = call.func
    return (
        isinstance(f, ast.Attribute)
        and f.attr in REGISTER_FUNCS
        and isinstance(f.value, ast.Name)
        and f.value.id == "off_restore"
    )


def _collect_functions(tree: ast.Module) -> list[tuple[str, ast.AST]]:
    out: list[tuple[str, ast.AST]] = []

    def walk(node: ast.AST, prefix: str) -> None:
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                q = f"{prefix}{ch.name}"
                out.append((q, ch))
                walk(ch, q + ".")
            elif isinstance(ch, ast.ClassDef):
                walk(ch, f"{prefix}{ch.name}.")
            else:
                walk(ch, prefix)

    walk(tree, "")
    return out


def _call_targets(fn_node: ast.AST) -> set[str]:
    targets: set[str] = set()
    for n in ast.walk(fn_node):
        if isinstance(n, ast.Call):
            nm = _call_name(n)
            if nm:
                targets.add(nm)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
            targets.add(n.id)
        elif isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load):
            targets.add(n.attr)
    return targets


def scan(pkg: Path) -> tuple[int, int, list[tuple[str, str]]]:
    """Return (write_sites, exits_checked, seams[(kind, detail)])."""
    trees = {p: ast.parse(p.read_text(encoding="utf-8"), filename=str(p)) for p in sorted(pkg.rglob("*.py"))}
    root = pkg.parent.parent if len(pkg.parents) >= 2 and pkg.parent.name == "custom_components" else pkg.parent

    # Build call graph (by bare function name), arming functions, registrations, and exit calls.
    fn_arms: set[str] = set()
    fn_calls: dict[str, set[str]] = defaultdict(set)
    mod_registers: set[Path] = set()
    mod_arms: set[Path] = set()
    helper_reg_mods: set[str] = set()
    write_sites: list[tuple[Path, str, str, int, str]] = []
    disinfection_sites: list[tuple[Path, str, int]] = []
    disinfection_release = False
    disinfection_release_blind = False
    fault_hold_used = False
    fault_hold_released = False
    exit_seen: dict[str, bool] = {
        "cycle-off": False,
        "cycle-stale": False,
        "cycle-cooling": False,
        **{k: False for k in EXIT_FUNCS},
    }
    has_off_restore_mod = any(p.name == "off_restore.py" for p in trees)

    for p, t in trees.items():
        if p.name != "off_restore.py":
            for n in ast.walk(t):
                if isinstance(n, ast.Call):
                    if _is_register_call(n):
                        mod_registers.add(p)
                    if _is_arm_call(n):
                        mod_arms.add(p)
        door = door_names(t)
        for q, fn in _collect_functions(t):
            bare = q.rsplit(".", 1)[-1]
            fn_calls[bare] |= _call_targets(fn)
            if p.name != "off_restore.py":
                for n in ast.walk(fn):
                    if isinstance(n, ast.Call) and _is_arm_call(n):
                        fn_arms.add(bare)
                    if isinstance(n, ast.Call) and _is_register_call(n):
                        helper_reg_mods.add(p.stem)
            for n in ast.walk(fn):
                if isinstance(n, ast.Call):
                    nm = _call_name(n)
                    if nm == "DisinfectionSwitch":
                        disinfection_sites.append((p, q, n.lineno))
                    elif nm == "release" and isinstance(n.func, ast.Attribute):
                        if any(tok in ast.unparse(n.func.value).lower() for tok in ("switch", "disinfect")):
                            disinfection_release = True
                        if isinstance(n.func.value, ast.Name) and n.func.value.id == "fault_hold":
                            fault_hold_released = True
                    elif nm == "release_blind":
                        disinfection_release_blind = True
                    elif isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) and n.func.value.id == "fault_hold":
                        if n.func.attr in HOLD_TRIGGERS:
                            fault_hold_used = True
                    sc = _is_services_async_call(n, door)
                    if sc is not None:
                        dom = _const_domain(sc, door)
                        if dom in READ_ONLY_DOMAINS or _has_return_response(sc):
                            continue
                        write_sites.append((p, q, bare, sc.lineno, dom or "?"))
                elif isinstance(n, ast.Attribute) and n.attr == "async_call":
                    # Passed callback form (e.g. DisinfectionSwitch(..., hass.services.async_call, ...))
                    if isinstance(n.value, ast.Attribute) and n.value.attr == "services":
                        if any(_call_name(c) == "DisinfectionSwitch" for c in ast.walk(fn) if isinstance(c, ast.Call)):
                            continue

        if p.name == "off_restore.py":
            continue

        # Collect lazy bindings to off_restore (e.g., restore = (await _async_lazy(hass, "off_restore")).async_unload).
        lazy_aliases: dict[str, str] = {}
        for n in ast.walk(t):
            bound = _is_lazy_off_restore_assign(n)
            if bound:
                var, attr = bound.split(":", 1)
                lazy_aliases[var] = attr

        for n in ast.walk(t):
            if not isinstance(n, ast.Call):
                continue
            f = n.func
            target_attr = None
            if isinstance(f, ast.Attribute) and _is_off_restore_target(f.value):
                target_attr = f.attr
            elif isinstance(f, ast.Name) and f.id in lazy_aliases and lazy_aliases[f.id] != "*":
                target_attr = lazy_aliases[f.id]
            elif isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and lazy_aliases.get(f.value.id) == "*":
                target_attr = f.attr
            if target_attr in EXIT_FUNCS:
                exit_seen[target_attr] = True
            elif target_attr == "async_cycle":
                if not _is_falsey_const(_arg_for(n, 3, "off")):
                    exit_seen["cycle-off"] = True
                if not _is_falsey_const(_arg_for(n, 4, "stale")):
                    exit_seen["cycle-stale"] = True
                if not _is_falsey_const(_arg_for(n, 5, "cooling")):
                    exit_seen["cycle-cooling"] = True

    # Reverse call graph: callee -> callers (2 hops).
    callers: dict[str, set[str]] = defaultdict(set)
    for caller, callees in fn_calls.items():
        for callee in callees:
            callers[callee].add(caller)

    def _wired_by_callgraph(bare: str) -> bool:
        if bare in fn_arms:
            return True
        frontier = {bare}
        seen = {bare}
        for _ in range(2):
            nxt: set[str] = set()
            for fn_name in frontier:
                for caller in callers.get(fn_name, ()):
                    if caller in fn_arms:
                        return True
                    if caller not in seen:
                        seen.add(caller)
                        nxt.add(caller)
            frontier = nxt
        return False

    seams: list[tuple[str, str]] = []

    for p, q, bare, ln, dom in write_sites:
        rel = str(p.relative_to(root)) if p.is_relative_to(root) else str(p)
        wired = (
            bare in fn_arms
            or _wired_by_callgraph(bare)
            or (p in mod_registers and p in mod_arms)
            or any(
                m in helper_reg_mods and (bare in fn_calls.get(m, set()) or f"{m}" in (p.read_text(encoding="utf-8")))
                for m in helper_reg_mods
            )
            and p in mod_arms
        )
        # Also accept module-local helper whose caller module imports it and registers/arms via off_restore.
        if not wired and p in mod_registers and any(
            bare in fn_calls.get(caller, set()) and caller in fn_arms for caller in callers.get(bare, ())
        ):
            wired = True
        # Cross-module helper (e.g. inputs.write_setpoint, pump_mode.write_mode): check if any module
        # calling this helper also registers a release/consumer with off_restore.
        if not wired:
            for mod_p in mod_registers:
                if mod_p != p and bare in _call_targets(trees[mod_p]):
                    wired = True
                    break
        if not wired:
            seams.append(("write", f"{rel}:{ln} {q} domain={dom} (no off_restore arm/register/release owner)"))

    for p, q, ln in disinfection_sites:
        rel = str(p.relative_to(root)) if p.is_relative_to(root) else str(p)
        if not (disinfection_release and disinfection_release_blind):
            missing = []
            if not disinfection_release:
                missing.append("release")
            if not disinfection_release_blind:
                missing.append("release_blind")
            seams.append(("write", f"{rel}:{ln} {q} DisinfectionSwitch missing {'+'.join(missing)}"))

    exits_checked = 0
    if has_off_restore_mod:
        for name, ok in exit_seen.items():
            exits_checked += 1
            if not ok:
                seams.append(("exit", f"off_restore.{name} (exit path not wired in package)"))

    if fault_hold_used:
        exits_checked += 1
        if not fault_hold_released:
            seams.append(("hold", "fault_hold (holding/consult used without fault_hold.release)"))

    seams.sort()
    return len(write_sites) + len(disinfection_sites), exits_checked, seams


CLEAN_FILES = {
    "off_restore.py": """\
async def async_arm(hass, entry, config, key):
    return True
def register_consumer(key, factory, *, stale=False, cooling=False):
    pass
async def async_cycle(hass, entry, config, off, stale, cooling=False):
    return 0
async def async_mode_change(hass, entry, config, old, new):
    return 0
async def async_unload(hass, entry, config, *, final=False):
    pass
async def async_setup(hass, entry, config):
    pass
async def async_expire(hass, entry):
    pass
async def async_forget(hass, entry_id):
    pass
""",
    "fault_hold.py": """\
def holding(entry):
    return False
def release(hass, entry):
    pass
""",
    "actuator.py": """\
from . import off_restore
async def _send(hass, entity_id, val):
    await hass.services.async_call("switch", "turn_off", {"entity_id": entity_id})
async def command(hass, entry, config, entity_id):
    if not await off_restore.async_arm(hass, entry, config, "pump"):
        return
    await _send(hass, entity_id, 0)
off_restore.register_consumer("pump", lambda c: None, stale=True, cooling=True)
""",
    "coordinator.py": """\
from . import off_restore, fault_hold
async def apply_action(hass, entry, config, off, stale):
    if fault_hold.holding(entry):
        return
    await off_restore.async_cycle(hass, entry, config, off=off, stale=stale, cooling=True)
async def set_mode(hass, entry, config, old, new):
    await off_restore.async_mode_change(hass, entry, config, old, new)
def clear_fault(hass, entry):
    fault_hold.release(hass, entry)
""",
    "__init__.py": """\
from . import off_restore
async def async_setup_entry(hass, entry):
    await off_restore.async_setup(hass, entry, {})
async def async_unload_entry(hass, entry):
    await off_restore.async_unload(hass, entry, {}, final=False)
async def async_remove_entry(hass, entry):
    await off_restore.async_expire(hass, entry)
    await off_restore.async_forget(hass, entry.entry_id)
""",
}

PERTURBS = {
    "cycle-off": ("coordinator.py", "off=off", "off=False"),
    "cycle-stale": ("coordinator.py", "stale=stale", "stale=False"),
    "cycle-cooling": ("coordinator.py", "cooling=True", "cooling=False"),
    "unload": ("__init__.py", "    await off_restore.async_unload(hass, entry, {}, final=False)\n", "    pass\n"),
    "unwired-write": (
        "coordinator.py",
        "    fault_hold.release(hass, entry)\n",
        "    fault_hold.release(hass, entry)\nasync def rogue(hass):\n    await hass.services.async_call(\"number\", \"set_value\", {})\n",
    ),
    "hold-release": ("coordinator.py", "    fault_hold.release(hass, entry)\n", "    pass\n"),
}


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import ratchet
        return ratchet.main(["--controls", "N-unreleased-hold"])
    ap = argparse.ArgumentParser()
    ap.add_argument("pkg", nargs="?", default="custom_components/heatpump_optimizer")
    ap.add_argument("--null", action="store_true")
    ap.add_argument("--perturb", nargs="?", const="cycle-stale", choices=sorted(PERTURBS))
    args = ap.parse_args(argv)
    if args.null or args.perturb:
        with tempfile.TemporaryDirectory(prefix="unreleased-hold-") as td:
            pkg = Path(td) / "custom_components" / "fixture"
            pkg.mkdir(parents=True)
            files = dict(CLEAN_FILES)
            if args.perturb:
                fname, old, new = PERTURBS[args.perturb]
                assert old in files[fname], args.perturb
                files[fname] = files[fname].replace(old, new, 1)
            for name, content in files.items():
                (pkg / name).write_text(content, encoding="utf-8")
            n_writes, n_exits, seams = scan(pkg)
    else:
        n_writes, n_exits, seams = scan(Path(args.pkg))
    for kind, detail in seams:
        print(f"SEAM {kind} {detail}")
    print(f"RESULT write_sites={n_writes} exits_checked={n_exits} seams={len(seams)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
