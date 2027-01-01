#!/usr/bin/env python3
"""Independent second AST census for D7.M1 (C1: all six role/type/seam rows + module reach).

Metric definition: independent recount (no imports of tests/structure.py engines) of
coordinator_attrs, coordinator_multiassigned_attrs, coordinator_private_reach,
coordinator_module_reach, dead_methods, name_kept_members, and seam_cut_total,
reporting exact deltas vs tests/structure.py's definitions.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1-twin/independent_census.py
Expected at baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894:
  indep_coordinator_private_reach=0, indep_coordinator_module_reach_direct=9,
  indep_coordinator_module_reach_with_attrgetter=16, indep_dead_methods=0,
  indep_coordinator_attrs_direct=101, indep_coordinator_multiassigned_direct=70,
  indep_name_kept_members=102, indep_seam_cut_raw=298, indep_seam_cut_dotted_views=275
  (tolerance 0 on exact structural counts).
Machine: linux cloud container, Python 3.14.
"""
from __future__ import annotations

import os

for _pin in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_pin, "1")

import ast
import copy
import json
import re
import resource
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

PKG_DIR = Path("custom_components/heatpump_optimizer")
SEAM_MAP_PATH = Path("tests/seam_map.json")
SEAM_LABELS = ("dhw", "learning", "fetch", "grid", "views")
COORD_MOD = "coordinator"
COORD_CLS = "HeatPumpOptimizerCoordinator"
CTX_ATTR = "_ctx"
WRITE_WEIGHT = 3
MUTATORS = frozenset({
    "append", "extend", "insert", "pop", "remove", "clear", "update",
    "setdefault", "add", "discard", "popitem", "sort", "reverse",
})
BUILTIN_ATTRS = frozenset().union(
    *(dir(t) for t in (str, bytes, dict, list, set, frozenset, tuple, int, float, object))
)
HA_ENTITY_METHODS = frozenset({
    "async_added_to_hass", "async_will_remove_from_hass", "async_update",
    "async_turn_on", "async_turn_off", "async_press", "async_set_value",
    "async_set_temperature", "async_set_hvac_mode", "async_set_preset_mode",
    "async_select_option", "async_set_fan_mode", "async_set_swing_mode",
    "async_set_humidity", "async_set_percentage", "async_open_cover",
    "async_close_cover", "async_stop_cover", "async_set_cover_position",
    "async_toggle", "async_lock", "async_unlock", "handle_event",
    "device_info", "extra_state_attributes", "native_value", "available",
    "should_poll", "state", "is_on", "icon", "name", "unique_id",
    "entity_registry_enabled_default", "suggested_object_id", "options",
    "current_temperature", "target_temperature", "hvac_mode", "hvac_modes",
    "hvac_action", "native_current_temperature", "native_target_temperature",
    "preset_mode", "preset_modes", "min_temp", "max_temp", "current_value",
    "native_min_value", "native_max_value", "native_step", "native_unit_of_measurement",
    "device_class", "state_class", "entity_category", "translation_key",
    "translation_placeholders", "suggested_display_precision",
})
HA_FLOW_METHODS = frozenset({
    "async_step_user", "async_step_init", "async_step_reconfigure",
    "async_step_reauth", "async_step_reauth_confirm", "async_step_confirm",
    "async_get_options_flow", "async_get_reconfigure_flow",
    "async_get_supported_subentry_types", "is_matching", "async_on_unload",
})
HA_CONVENTION_METHODS = frozenset({
    "_handle_coordinator_update", "_async_update_data", "_async_setup",
    "_async_refresh", "async_config_entry_first_refresh", "async_refresh",
    "async_shutdown", "async_request_refresh", "async_write_ha_state",
})
HA_STORE_METHODS = frozenset({"_async_migrate_func"})
ENTITY_BASES = ("CoordinatorEntity", "Entity", "SensorEntity", "BinarySensorEntity",
                "SwitchEntity", "ClimateEntity", "ButtonEntity", "DateTimeEntity",
                "NumberEntity", "SelectEntity", "RestoreEntity", "RestoreSensor")
FLOW_BASES = ("ConfigFlow", "OptionsFlow", "OptionsFlowWithReload", "SchemaOptionsFlowHandler", "RepairsFlow")
STORE_BASES = ("Store",)


def _params(fn: ast.AST) -> list[str]:
    a = fn.args  # type: ignore[attr-defined]
    return [p.arg for p in (*a.posonlyargs, *a.args, *a.kwonlyargs)]


def _is_static(fn: ast.AST) -> bool:
    return any(isinstance(d, ast.Name) and d.id == "staticmethod"
               for d in getattr(fn, "decorator_list", ()))


def _is_classmethod(fn: ast.AST) -> bool:
    return any(isinstance(d, ast.Name) and d.id == "classmethod"
               for d in getattr(fn, "decorator_list", ()))


def _is_property(fn: ast.AST) -> bool:
    for d in getattr(fn, "decorator_list", ()):
        if isinstance(d, ast.Name) and d.id in ("property", "cached_property"):
            return True
        if isinstance(d, ast.Attribute) and d.attr == "cached_property":
            return True
    return False


def _target_names(t: ast.AST) -> list[str]:
    if isinstance(t, ast.Name):
        return [t.id]
    if isinstance(t, (ast.Tuple, ast.List)):
        out = []
        for e in t.elts:
            out.extend(_target_names(e))
        return out
    if isinstance(t, ast.Starred):
        return _target_names(t.value)
    return []


def _dotted_parts(val: ast.AST) -> list[str] | None:
    if isinstance(val, ast.Constant) and isinstance(val.value, str):
        parts = val.value.split(".")
        if parts and all(p.isidentifier() for p in parts):
            return parts
    return None


def _const_str(val: ast.AST) -> str | None:
    if isinstance(val, ast.Constant) and isinstance(val.value, str):
        return val.value
    return None


def _is_priv(name: str) -> bool:
    return name.startswith("_") and not name.startswith("__") and name != CTX_ATTR


def load_package() -> dict[str, tuple[str, ast.Module]]:
    mods: dict[str, tuple[str, ast.Module]] = {}
    for p in sorted(PKG_DIR.rglob("*.py")):
        mod = p.relative_to(PKG_DIR).as_posix()[:-3].replace("/", ".")
        mods[mod] = (p.as_posix(), ast.parse(p.read_text(encoding="utf-8"), p.as_posix()))
    return mods


class CodeIndex:
    """Independent package index."""

    def __init__(self, mods: dict[str, tuple[str, ast.Module]]):
        self.mods = mods
        self.top_defs: dict[tuple[str, str], ast.AST] = {}
        self.classes: dict[tuple[str, str], ast.ClassDef] = {}
        self.funcs: dict[int, tuple[str, str | None, ast.AST]] = {}
        self.sym_imports: dict[tuple[str, str], tuple[str, str]] = {}
        self.mod_imports: dict[tuple[str, str], str] = {}
        self._mro_cache: dict[tuple[str, str], list[tuple[str, str]]] = {}

        for mod, (_rel, tree) in mods.items():
            for n in tree.body:
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    self.top_defs.setdefault((mod, n.name), n)
                    self.funcs[id(n)] = (mod, None, n)
                elif isinstance(n, ast.ClassDef):
                    self.top_defs.setdefault((mod, n.name), n)
            for n in ast.walk(tree):
                if isinstance(n, ast.ClassDef):
                    self.classes.setdefault((mod, n.name), n)
                    for item in n.body:
                        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            self.funcs[id(item)] = (mod, n.name, item)
            for n in ast.walk(tree):
                if isinstance(n, ast.ImportFrom):
                    target = self._resolve_import_from(mod, n)
                    if target is None:
                        continue
                    for al in n.names:
                        if al.name == "*":
                            continue
                        bound = al.asname or al.name
                        if target == "" and al.name in mods:
                            self.mod_imports.setdefault((mod, bound), al.name)
                        elif target in mods:
                            sub = f"{target}.{al.name}"
                            if sub in mods:
                                self.mod_imports.setdefault((mod, bound), sub)
                            else:
                                self.sym_imports.setdefault((mod, bound), (target, al.name))
                elif isinstance(n, ast.Import):
                    for al in n.names:
                        if al.name.startswith("custom_components.heatpump_optimizer."):
                            sub = al.name[len("custom_components.heatpump_optimizer."):]
                            if sub in mods and al.asname:
                                self.mod_imports.setdefault((mod, al.asname), sub)

    def _resolve_import_from(self, mod: str, n: ast.ImportFrom) -> str | None:
        if n.level == 1:
            return n.module or ""
        if n.level == 0 and n.module:
            prefix = "custom_components.heatpump_optimizer"
            if n.module == prefix:
                return ""
            if n.module.startswith(prefix + "."):
                return n.module[len(prefix) + 1:]
        return None

    def resolve_sym(self, mod: str, name: str) -> tuple[str, str]:
        seen = set()
        cur = (mod, name)
        while cur not in self.top_defs and cur in self.sym_imports and cur not in seen:
            seen.add(cur)
            cur = self.sym_imports[cur]
        return cur

    def bases(self, key: tuple[str, str]) -> list[tuple[str, str]]:
        if key in self._mro_cache:
            return self._mro_cache[key]
        out: list[tuple[str, str]] = []
        queue = [key]
        seen = {key}
        while queue:
            m, c = queue.pop(0)
            cls = self.classes.get((m, c))
            if cls is None:
                continue
            for b in cls.bases:
                while isinstance(b, ast.Subscript):
                    b = b.value
                cand = None
                if isinstance(b, ast.Name):
                    cand = self.resolve_sym(m, b.id)
                elif isinstance(b, ast.Attribute) and isinstance(b.value, ast.Name):
                    target = self.mod_imports.get((m, b.value.id))
                    if target:
                        cand = (target, b.attr)
                if cand and cand in self.classes and cand not in seen:
                    seen.add(cand)
                    out.append(cand)
                    queue.append(cand)
        self._mro_cache[key] = out
        return out

    def ext_bases(self, key: tuple[str, str]) -> set[str]:
        out = set()
        for m, c in [key, *self.bases(key)]:
            cls = self.classes.get((m, c))
            if cls is None:
                continue
            for b in cls.bases:
                while isinstance(b, ast.Subscript):
                    b = b.value
                name = b.id if isinstance(b, ast.Name) else b.attr if isinstance(b, ast.Attribute) else None
                if name and self.resolve_sym(m, name) not in self.classes:
                    out.add(name)
        return out

    def family(self, key: tuple[str, str]) -> set[tuple[str, str]]:
        fam = {key, *self.bases(key)}
        for k in self.classes:
            if key in self.bases(k):
                fam.add(k)
        return fam


def _ann_names_coord(ann: ast.AST | None) -> bool:
    if ann is None:
        return False
    if isinstance(ann, ast.Constant) and isinstance(ann.value, str):
        try:
            return _ann_names_coord(ast.parse(ann.value, mode="eval").body)
        except SyntaxError:
            return False
    if isinstance(ann, ast.Name):
        return ann.id == COORD_CLS
    if isinstance(ann, ast.Attribute):
        return ann.attr == COORD_CLS
    if isinstance(ann, ast.BinOp) and isinstance(ann.op, ast.BitOr):
        return _ann_names_coord(ann.left) or _ann_names_coord(ann.right)
    if isinstance(ann, ast.Subscript):
        head = ann.value.id if isinstance(ann.value, ast.Name) else ann.value.attr if isinstance(ann.value, ast.Attribute) else ""
        if head in ("Optional", "Union", "Annotated"):
            sl = ann.slice.elts if isinstance(ann.slice, ast.Tuple) else [ann.slice]
            return any(_ann_names_coord(e) for e in sl)
    return False


def _collect_literal_strings(fn: ast.AST) -> dict[str, set[str]]:
    """Names bound strictly to string literals (including `for name in ('a', 'b'):`)."""
    bound_lits: dict[str, set[str]] = defaultdict(set)
    non_lits: set[str] = set()
    for n in ast.walk(fn):
        if isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Name):
                    s = _const_str(n.value)
                    if s is not None:
                        bound_lits[t.id].add(s)
                    else:
                        non_lits.add(t.id)
        elif isinstance(n, ast.For) and isinstance(n.target, ast.Name):
            if isinstance(n.iter, (ast.Tuple, ast.List)) and all(_const_str(e) is not None for e in n.iter.elts):
                bound_lits[n.target.id].update(_const_str(e) for e in n.iter.elts if _const_str(e) is not None)
            else:
                non_lits.add(n.target.id)
        elif isinstance(n, (ast.AugAssign, ast.AnnAssign)):
            t = n.target
            if isinstance(t, ast.Name):
                v = n.value if isinstance(n, ast.AnnAssign) else None
                s = _const_str(v) if v is not None else None
                if s is not None:
                    bound_lits[t.id].add(s)
                else:
                    non_lits.add(t.id)
    for k in non_lits:
        bound_lits.pop(k, None)
    return bound_lits


def _collect_attrgetter_helpers(idx: CodeIndex) -> tuple[
    dict[tuple[str, str, str], dict[str, list[str]]],
    dict[tuple[str, str, str], int],
]:
    """Find class-dict `attrgetter('a.b')` entries and static/class helpers returning `attrgetter(param)(obj)`."""
    dict_ag: dict[tuple[str, str, str], dict[str, list[str]]] = {}
    wrapper_ag: dict[tuple[str, str, str], int] = {}
    for (mod, cname), cls in idx.classes.items():
        for stmt in cls.body:
            if isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Dict):
                entries: dict[str, list[str]] = {}
                for k, v in zip(stmt.value.keys, stmt.value.values):
                    if isinstance(v, ast.Call) and (
                        (isinstance(v.func, ast.Name) and v.func.id == "attrgetter")
                        or (isinstance(v.func, ast.Attribute) and v.func.attr == "attrgetter")
                    ) and len(v.args) == 1:
                        parts = _dotted_parts(v.args[0])
                        ks = _const_str(k) if k is not None else str(len(entries))
                        if parts and ks is not None:
                            entries[ks] = parts
                if entries:
                    for t in stmt.targets:
                        if isinstance(t, ast.Name):
                            dict_ag[(mod, cname, t.id)] = entries
            elif isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                ps = _params(stmt)
                if len(ps) >= 2:
                    for sub in ast.walk(stmt):
                        if (isinstance(sub, ast.Call) and isinstance(sub.func, ast.Call)
                                and ((isinstance(sub.func.func, ast.Name) and sub.func.func.id == "attrgetter")
                                     or (isinstance(sub.func.func, ast.Attribute) and sub.func.func.attr == "attrgetter"))
                                and len(sub.func.args) == 1 and isinstance(sub.func.args[0], ast.Name)
                                and len(sub.args) == 1 and isinstance(sub.args[0], ast.Name)):
                            p_path = sub.func.args[0].id
                            if p_path in ps:
                                wrapper_ag[(mod, cname, stmt.name)] = ps.index(p_path)
    return dict_ag, wrapper_ag


def _attr_events_in_unit(
    fn: ast.AST,
    mod: str,
    cls: str | None,
    coord_vars: set[str],
    idx: CodeIndex,
    dict_ag: dict[tuple[str, str, str], dict[str, list[str]]],
    wrapper_ag: dict[tuple[str, str, str], int],
    *,
    include_literal_loops: bool = False,
    include_attrgetter_indirect: bool = False,
) -> list[tuple[int, str, str, str]]:
    """Return list of (line, attr, kind, via) on coordinator values in fn.

    kind is 'read', 'write', 'del', or 'mutate'.
    """
    events: list[tuple[int, str, str, str]] = []
    lits = _collect_literal_strings(fn) if include_literal_loops else {}
    entity_classes = {
        k for k in idx.classes if "CoordinatorEntity" in idx.ext_bases(k)
    }

    def is_coord_expr(e: ast.AST) -> bool:
        if isinstance(e, ast.Name):
            return e.id in coord_vars
        if isinstance(e, ast.Attribute):
            if e.attr == "runtime_data":
                return True
            if e.attr == CTX_ATTR:
                return is_coord_expr(e.value)
            if e.attr == "coordinator" and cls and isinstance(e.value, ast.Name) and e.value.id == "self":
                if (mod, cls) in entity_classes:
                    return True
        if isinstance(e, ast.Call):
            if (isinstance(e.func, ast.Name) and e.func.id == COORD_CLS) or (
                isinstance(e.func, ast.Attribute) and e.func.attr == COORD_CLS
            ):
                return True
            if isinstance(e.func, ast.Name) and e.func.id == "getattr" and len(e.args) >= 2:
                if _const_str(e.args[1]) == "runtime_data":
                    return True
                if _const_str(e.args[1]) == CTX_ATTR and is_coord_expr(e.args[0]):
                    return True
        return False

    # Collect in-place mutation targets
    mutated_ids: set[int] = set()
    for n in ast.walk(fn):
        targets = n.targets if isinstance(n, (ast.Assign, ast.Delete)) else \
            [n.target] if isinstance(n, (ast.AugAssign, ast.AnnAssign)) else []
        for t in targets:
            for x in (t.elts if isinstance(t, (ast.Tuple, ast.List)) else [t]):
                if isinstance(x, (ast.Attribute, ast.Subscript)):
                    mutated_ids.add(id(x.value))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in MUTATORS:
            mutated_ids.add(id(n.func.value))

    # Track `for name, read in cls.DICT.items():` for indirect attrgetter
    ag_loop_vars: dict[str, list[tuple[int, str]]] = defaultdict(list)
    if include_attrgetter_indirect and cls is not None:
        for n in ast.walk(fn):
            if isinstance(n, ast.For) and isinstance(n.iter, ast.Call) and isinstance(n.iter.func, ast.Attribute) and n.iter.func.attr == "items":
                if isinstance(n.iter.func.value, ast.Attribute) and isinstance(n.iter.func.value.value, ast.Name) and n.iter.func.value.value.id in ("cls", "self"):
                    dname = n.iter.func.value.attr
                    key = (mod, cls, dname)
                    if key in dict_ag and isinstance(n.target, ast.Tuple) and len(n.target.elts) == 2 and isinstance(n.target.elts[1], ast.Name):
                        vname = n.target.elts[1].id
                        for _k, parts in dict_ag[key].items():
                            ag_loop_vars[vname].append((n.lineno, parts[0]))

    for n in ast.walk(fn):
        if isinstance(n, ast.Attribute) and is_coord_expr(n.value):
            if isinstance(n.ctx, ast.Store):
                events.append((n.lineno, n.attr, "write", "attr"))
            elif isinstance(n.ctx, ast.Del):
                events.append((n.lineno, n.attr, "del", "attr"))
            elif id(n) in mutated_ids:
                events.append((n.lineno, n.attr, "mutate", "attr"))
            elif isinstance(n.ctx, ast.Load):
                events.append((n.lineno, n.attr, "read", "attr"))
        elif isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Name) and f.id in ("getattr", "hasattr", "setattr", "delattr") and len(n.args) >= 2:
                if is_coord_expr(n.args[0]):
                    s = _const_str(n.args[1])
                    names = [s] if (s and s.isidentifier()) else (
                        sorted(lits[n.args[1].id]) if (include_literal_loops and isinstance(n.args[1], ast.Name) and n.args[1].id in lits) else []
                    )
                    for nm in names:
                        if f.id == "getattr" and nm == CTX_ATTR and len(n.args) == 3:
                            continue
                        if f.id in ("getattr", "hasattr"):
                            events.append((n.lineno, nm, "read", f.id))
                        elif f.id == "setattr":
                            events.append((n.lineno, nm, "write", f.id))
                        elif f.id == "delattr":
                            events.append((n.lineno, nm, "del", f.id))
            elif isinstance(f, ast.Attribute) and f.attr in ("__setattr__", "__delattr__", "__getattribute__"):
                is_obj = isinstance(f.value, ast.Name) and f.value.id == "object"
                args = n.args if is_obj else [f.value, *n.args]
                if len(args) >= 2 and is_coord_expr(args[0]):
                    s = _const_str(args[1])
                    if s and s.isidentifier():
                        kind = "write" if f.attr == "__setattr__" else "del" if f.attr == "__delattr__" else "read"
                        events.append((n.lineno, s, kind, f.attr))
            elif isinstance(f, ast.Call) and len(n.args) == 1 and is_coord_expr(n.args[0]):
                if ((isinstance(f.func, ast.Name) and f.func.id == "attrgetter")
                        or (isinstance(f.func, ast.Attribute) and f.func.attr == "attrgetter")):
                    for a in f.args:
                        parts = _dotted_parts(a)
                        if parts:
                            events.append((n.lineno, parts[0], "read", "attrgetter"))
            elif include_attrgetter_indirect:
                if isinstance(f, ast.Name) and f.id in ag_loop_vars and len(n.args) == 1 and is_coord_expr(n.args[0]):
                    for _dl, root_attr in ag_loop_vars[f.id]:
                        events.append((n.lineno, root_attr, "read", "attrgetter_dict"))
                elif cls is not None and isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id in ("cls", "self"):
                    wkey = (mod, cls, f.attr)
                    if wkey in wrapper_ag and len(n.args) >= 2 and is_coord_expr(n.args[0]):
                        pidx = wrapper_ag[wkey]
                        if pidx < len(n.args):
                            parts = _dotted_parts(n.args[pidx])
                            if parts:
                                events.append((n.lineno, parts[0], "read", "attrgetter_helper"))
            # vars(coord) / coord.__dict__ subscript or get/update/setdefault
            if isinstance(f, ast.Attribute) and f.attr in ("get", "update", "setdefault"):
                holder = f.value.args[0] if (isinstance(f.value, ast.Call) and isinstance(f.value.func, ast.Name) and f.value.func.id == "vars" and len(f.value.args) == 1) else (
                    f.value.value if (isinstance(f.value, ast.Attribute) and f.value.attr == "__dict__") else None
                )
                if holder is not None and is_coord_expr(holder):
                    if f.attr == "get" and n.args and (s := _const_str(n.args[0])) and s.isidentifier():
                        events.append((n.lineno, s, "read", "dict.get"))
                    elif f.attr == "setdefault" and n.args and (s := _const_str(n.args[0])) and s.isidentifier():
                        events.append((n.lineno, s, "write", "dict.setdefault"))
                    elif f.attr == "update":
                        for kw in n.keywords:
                            if kw.arg:
                                events.append((n.lineno, kw.arg, "write", "dict.update"))
        elif isinstance(n, ast.Subscript):
            holder = n.value.args[0] if (isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name) and n.value.func.id == "vars" and len(n.value.args) == 1) else (
                n.value.value if (isinstance(n.value, ast.Attribute) and n.value.attr == "__dict__") else None
            )
            if holder is not None and is_coord_expr(holder) and (s := _const_str(n.slice)) and s.isidentifier():
                kind = "write" if isinstance(n.ctx, ast.Store) else "del" if isinstance(n.ctx, ast.Del) else "read"
                events.append((n.lineno, s, kind, "dict_sub"))
    return events


def propagate_coord_roles(idx: CodeIndex) -> tuple[dict[int, set[str]], set[int], set[int]]:
    """Independent fixpoint returning (coord_vars_by_fid, coord_method_fids, coord_helper_fids)."""
    coord_methods: set[int] = set()
    coord_vars: dict[int, set[str]] = defaultdict(set)
    coord_slots: set[tuple[str, str, str]] = set()
    returns_coord: set[int] = set()

    for (mod, cname), cls in idx.classes.items():
        if cname == COORD_CLS:
            for owner in [(mod, cname), *idx.bases((mod, cname))]:
                for item in idx.classes[owner].body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        coord_methods.add(id(item))
                        ps = _params(item)
                        if ps and not _is_static(item):
                            coord_vars[id(item)].add(ps[0])
        if "CoordinatorEntity" in idx.ext_bases((mod, cname)):
            coord_slots.add((mod, cname, "coordinator"))

    for fid, (_mod, _cls, fn) in idx.funcs.items():
        a = fn.args  # type: ignore[attr-defined]
        for p in (*a.posonlyargs, *a.args, *a.kwonlyargs):
            if _ann_names_coord(p.annotation):
                coord_vars[fid].add(p.arg)
        if _ann_names_coord(fn.returns):  # type: ignore[attr-defined]
            returns_coord.add(fid)

    def expr_is_coord(e: ast.AST, fid: int) -> bool:
        mod, cls, _fn = idx.funcs[fid]
        if isinstance(e, ast.Name):
            return e.id in coord_vars[fid]
        if isinstance(e, (ast.Await, ast.NamedExpr)):
            return expr_is_coord(e.value, fid)
        if isinstance(e, ast.IfExp):
            return expr_is_coord(e.body, fid) or expr_is_coord(e.orelse, fid)
        if isinstance(e, ast.BoolOp):
            return any(expr_is_coord(v, fid) for v in e.values)
        if isinstance(e, ast.Attribute) and isinstance(e.ctx, ast.Load):
            if e.attr == "runtime_data":
                return True
            if e.attr == CTX_ATTR:
                return expr_is_coord(e.value, fid)
            if e.attr == "coordinator" and cls and isinstance(e.value, ast.Name) and e.value.id == "self":
                return any((m, c, "coordinator") in coord_slots for m, c in idx.family((mod, cls)))
            if cls and isinstance(e.value, ast.Name) and e.value.id == "self":
                return any((m, c, e.attr) in coord_slots for m, c in idx.family((mod, cls)))
        if isinstance(e, ast.Call):
            if (isinstance(e.func, ast.Name) and e.func.id == COORD_CLS) or (
                isinstance(e.func, ast.Attribute) and e.func.attr == COORD_CLS
            ):
                return True
            if isinstance(e.func, ast.Name) and e.func.id == "getattr" and len(e.args) >= 2:
                if _const_str(e.args[1]) == "runtime_data":
                    return True
                if _const_str(e.args[1]) == CTX_ATTR and expr_is_coord(e.args[0], fid):
                    return True
            if isinstance(e.func, ast.Name) and e.func.id == "cast" and len(e.args) >= 2:
                return _ann_names_coord(e.args[0]) or expr_is_coord(e.args[1], fid)
            if isinstance(e.func, ast.Name):
                rm, rn = idx.resolve_sym(mod, e.func.id)
                t = idx.top_defs.get((rm, rn))
                if t is not None and id(t) in returns_coord:
                    return True
            elif isinstance(e.func, ast.Attribute) and isinstance(e.func.value, ast.Name):
                target = idx.mod_imports.get((mod, e.func.value.id))
                if target:
                    t = idx.top_defs.get((target, e.func.attr))
                    if t is not None and id(t) in returns_coord:
                        return True
        return False

    def resolve_call(call: ast.Call, fid: int) -> tuple[ast.AST, int, ast.Call] | None:
        mod, cls, _fn = idx.funcs[fid]
        f = call.func
        # unwrap partial / async_add_executor_job
        if ((isinstance(f, ast.Name) and f.id == "partial")
                or (isinstance(f, ast.Attribute) and f.attr in ("partial", "async_add_executor_job"))) and call.args:
            sub = ast.Call(func=call.args[0], args=call.args[1:], keywords=call.keywords if (isinstance(f, ast.Name) or f.attr == "partial") else [])
            return resolve_call(sub, fid)
        if isinstance(f, ast.Name):
            rm, rn = idx.resolve_sym(mod, f.id)
            t = idx.top_defs.get((rm, rn))
            if isinstance(t, (ast.FunctionDef, ast.AsyncFunctionDef)):
                return (t, 0, call)
        elif isinstance(f, ast.Attribute):
            if isinstance(f.value, ast.Name) and (target := idx.mod_imports.get((mod, f.value.id))):
                t = idx.top_defs.get((target, f.attr))
                if isinstance(t, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    return (t, 0, call)
            if isinstance(f.value, ast.Name) and f.value.id == "self" and cls:
                for m, c in [(mod, cls), *idx.bases((mod, cls))]:
                    for item in idx.classes[(m, c)].body:
                        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == f.attr:
                            return (item, 0 if _is_static(item) else 1, call)
            if isinstance(f.value, ast.Name) and f.value.id == "cls" and cls:
                for m, c in [(mod, cls), *idx.bases((mod, cls))]:
                    for item in idx.classes[(m, c)].body:
                        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == f.attr:
                            return (item, 0 if _is_static(item) else 1, call)
            if isinstance(f.value, ast.Name):
                ckey = idx.resolve_sym(mod, f.value.id)
                if ckey in idx.classes:
                    for m, c in [ckey, *idx.bases(ckey)]:
                        for item in idx.classes[(m, c)].body:
                            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == f.attr:
                                return (item, 1 if _is_classmethod(item) else 0, call)
            if (isinstance(f.value, ast.Attribute) and f.value.attr == CTX_ATTR
                    and (mod, cls) == (COORD_MOD, COORD_CLS)
                    and (COORD_MOD, "CoordinatorContext") in idx.classes):
                for item in idx.classes[(COORD_MOD, "CoordinatorContext")].body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == f.attr:
                        return (item, 0 if _is_static(item) else 1, call)
            if (isinstance(f.value, ast.Call) and isinstance(f.value.func, ast.Name)
                    and f.value.func.id == "_ctx_of" and (COORD_MOD, "CoordinatorContext") in idx.classes):
                for item in idx.classes[(COORD_MOD, "CoordinatorContext")].body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == f.attr:
                        return (item, 0 if _is_static(item) else 1, call)
        return None

    changed = True
    while changed:
        changed = False
        for fid, (mod, cls, fn) in idx.funcs.items():
            cv = coord_vars[fid]
            for n in ast.walk(fn):
                if isinstance(n, ast.Assign) and expr_is_coord(n.value, fid):
                    for t in n.targets:
                        for nm in _target_names(t):
                            if nm not in cv:
                                cv.add(nm)
                                changed = True
                        if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "self" and cls:
                            slot = (mod, cls, t.attr)
                            if slot not in coord_slots:
                                coord_slots.add(slot)
                                changed = True
                elif isinstance(n, ast.AnnAssign) and n.value is not None and expr_is_coord(n.value, fid):
                    for nm in _target_names(n.target):
                        if nm not in cv:
                            cv.add(nm)
                            changed = True
                    if isinstance(n.target, ast.Attribute) and isinstance(n.target.value, ast.Name) and n.target.value.id == "self" and cls:
                        slot = (mod, cls, n.target.attr)
                        if slot not in coord_slots:
                            coord_slots.add(slot)
                            changed = True
                elif isinstance(n, ast.NamedExpr) and expr_is_coord(n.value, fid):
                    if n.target.id not in cv:
                        cv.add(n.target.id)
                        changed = True
                elif isinstance(n, ast.Return) and n.value is not None and expr_is_coord(n.value, fid):
                    if fid not in returns_coord:
                        returns_coord.add(fid)
                        changed = True
                elif isinstance(n, ast.Call):
                    res = resolve_call(n, fid)
                    if res is not None:
                        target_fn, skip, inner_call = res
                        tfid = id(target_fn)
                        if tfid in idx.funcs:
                            tmod, tcls, _tfn = idx.funcs[tfid]
                            tps_raw = _params(target_fn)
                            town = tps_raw[0] if tcls is not None and tps_raw and not _is_static(target_fn) and not _is_classmethod(target_fn) else None
                            tps = [None if p == town else p for p in tps_raw[skip:]]
                            tcv = coord_vars[tfid]
                            for pname, arg in [*zip(tps, inner_call.args), *((k.arg, k.value) for k in inner_call.keywords)]:
                                if pname and pname in tps and pname not in tcv and expr_is_coord(arg, fid):
                                    tcv.add(pname)
                                    changed = True
                elif isinstance(n, (ast.For, ast.AsyncFor)) and isinstance(n.iter, ast.Call) and isinstance(n.target, ast.Tuple):
                    res = resolve_call(n.iter, fid)
                    if res is not None:
                        target_fn, _skip, _ic = res
                        # Check whether target returns a tuple containing a coordinator element
                        tmod, _tcls, _tfn = idx.funcs.get(id(target_fn), (mod, None, target_fn))
                        for ret in ast.walk(target_fn):
                            if isinstance(ret, ast.Return) and isinstance(ret.value, ast.ListComp) and isinstance(ret.value.elt, ast.Tuple):
                                for idx_e, elt in enumerate(ret.value.elt.elts):
                                    if idx_e < len(n.target.elts) and isinstance(n.target.elts[idx_e], ast.Name):
                                        if isinstance(elt, ast.Attribute) and elt.attr == "runtime_data":
                                            nm = n.target.elts[idx_e].id
                                            if nm not in cv:
                                                cv.add(nm)
                                                changed = True
                            elif isinstance(ret, ast.Return) and isinstance(ret.value, ast.List):
                                for item in ret.value.elts:
                                    if isinstance(item, ast.Tuple):
                                        for idx_e, elt in enumerate(item.elts):
                                            if idx_e < len(n.target.elts) and isinstance(n.target.elts[idx_e], ast.Name):
                                                if isinstance(elt, ast.Attribute) and elt.attr == "runtime_data":
                                                    nm = n.target.elts[idx_e].id
                                                    if nm not in cv:
                                                        cv.add(nm)
                                                        changed = True
                        # Also handle return annotation list[tuple[..., HeatPumpOptimizerCoordinator]]
                        if isinstance(getattr(target_fn, "returns", None), ast.Subscript) and isinstance(target_fn.returns.slice, ast.Subscript):
                            tup_sl = target_fn.returns.slice.slice
                            if isinstance(tup_sl, ast.Tuple):
                                for idx_e, elt in enumerate(tup_sl.elts):
                                    if idx_e < len(n.target.elts) and isinstance(n.target.elts[idx_e], ast.Name) and _ann_names_coord(elt):
                                        nm = n.target.elts[idx_e].id
                                        if nm not in cv:
                                            cv.add(nm)
                                            changed = True

    coord_helpers = {
        fid for fid, (mod, cls, _fn) in idx.funcs.items()
        if mod == COORD_MOD and cls is None and bool(coord_vars[fid])
        and any(p in coord_vars[fid] for p in _params(idx.funcs[fid][2]))
    }
    return coord_vars, coord_methods, coord_helpers


def independent_member_census(idx: CodeIndex) -> tuple[list[tuple[str, str, str]], list[tuple[str, str, str]]]:
    """Independent receiver-resolved member reachability census (dead_methods, name_kept_members)."""
    members: dict[tuple[str, str, str], tuple[str, int]] = {}
    by_name: dict[str, set[tuple[str, str, str]]] = defaultdict(set)
    for (mod, cname), cls in idx.classes.items():
        for item in cls.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                k = (mod, cname, item.name)
                members[k] = (idx.mods[mod][0], item.lineno)
                by_name[item.name].add(k)

    def is_root(k: tuple[str, str, str]) -> bool:
        m, c, name = k
        if name.startswith("__") and name.endswith("__"):
            return True
        if name in HA_CONVENTION_METHODS:
            return True
        fam_eb = set().union(*(idx.ext_bases(fk) for fk in idx.family((m, c))))
        if (fam_eb & set(ENTITY_BASES)) and name in HA_ENTITY_METHODS:
            return True
        if (fam_eb & set(FLOW_BASES)) and (name in HA_FLOW_METHODS or name.startswith("async_step_")):
            return True
        if (fam_eb & set(STORE_BASES)) and name in HA_STORE_METHODS:
            return True
        return False

    # Independent lightweight class-type map from annotations, constructors, and returns
    fn_returns: dict[tuple[str, str], set[tuple[str, str]]] = defaultdict(set)
    attr_types: dict[tuple[str, str, str], set[tuple[str, str]]] = defaultdict(set)

    def ann_classes(mod: str, ann: ast.AST | None) -> set[tuple[str, str]]:
        if ann is None:
            return set()
        if isinstance(ann, ast.Constant) and isinstance(ann.value, str):
            try:
                return ann_classes(mod, ast.parse(ann.value, mode="eval").body)
            except SyntaxError:
                return set()
        if isinstance(ann, ast.Name):
            rk = idx.resolve_sym(mod, ann.id)
            return {rk} if rk in idx.classes else set()
        if isinstance(ann, ast.Attribute) and isinstance(ann.value, ast.Name):
            tgt = idx.mod_imports.get((mod, ann.value.id))
            if tgt and (tgt, ann.attr) in idx.classes:
                return {(tgt, ann.attr)}
        if isinstance(ann, ast.BinOp) and isinstance(ann.op, ast.BitOr):
            return ann_classes(mod, ann.left) | ann_classes(mod, ann.right)
        if isinstance(ann, ast.Subscript):
            sl = ann.slice.elts if isinstance(ann.slice, ast.Tuple) else [ann.slice]
            out = set()
            for s in sl:
                out |= ann_classes(mod, s)
            return out
        return set()

    for fid, (mod, cls, fn) in idx.funcs.items():
        if fn.returns is not None:  # type: ignore[attr-defined]
            cs = ann_classes(mod, fn.returns)  # type: ignore[attr-defined]
            if cs:
                fn_returns[(mod, fn.name)].update(cs)
                if cls is not None and _is_property(fn):
                    attr_types[(mod, cls, fn.name)].update(cs)
        if cls is not None:
            for item in ast.walk(fn):
                if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Attribute) and isinstance(item.target.value, ast.Name) and item.target.value.id == "self":
                    cs = ann_classes(mod, item.annotation)
                    if cs:
                        attr_types[(mod, cls, item.target.attr)].update(cs)
    for (mod, cname), cls in idx.classes.items():
        for item in cls.body:
            if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                cs = ann_classes(mod, item.annotation)
                if cs:
                    attr_types[(mod, cname, item.target.id)].update(cs)

    def expr_classes(recv: ast.AST, mod: str, cls: str | None, self_name: str | None,
                     local_types: dict[str, set[tuple[str, str]]]) -> set[tuple[str, str]]:
        if cls and isinstance(recv, ast.Name) and recv.id == self_name:
            return {(mod, cls)}
        if isinstance(recv, ast.Name):
            if recv.id in local_types:
                return set(local_types[recv.id])
            rk = idx.resolve_sym(mod, recv.id)
            if rk in idx.classes:
                return {rk}
            return set()
        if isinstance(recv, ast.Attribute):
            owners = expr_classes(recv.value, mod, cls, self_name, local_types)
            out: set[tuple[str, str]] = set()
            for ow in owners:
                for m2, c2 in [ow, *idx.bases(ow)]:
                    out |= attr_types.get((m2, c2, recv.attr), set())
            return out
        return set()

    def unique_m(k: tuple[str, str, str]) -> bool:
        return len(by_name[k[2]]) == 1 and k[2] not in BUILTIN_ATTRS

    edges: list[tuple[tuple[str, str, str] | None, set[tuple[str, str, str]], bool]] = []
    for mod, (_rel, tree) in idx.mods.items():
        def walk_node(node: ast.AST, cls: str | None, unit: tuple[str, str, str] | None,
                      self_name: str | None, local_types: dict[str, set[tuple[str, str]]]) -> None:
            if isinstance(node, ast.ClassDef):
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        ps = _params(item)
                        sn = ps[0] if ps and not _is_static(item) else None
                        lt = dict(local_types)
                        a = item.args
                        for p in (*a.posonlyargs, *a.args, *a.kwonlyargs):
                            cs = ann_classes(mod, p.annotation)
                            if cs:
                                lt[p.arg] = cs
                        for st in item.body:
                            walk_node(st, node.name, (mod, node.name, item.name), sn, lt)
                    else:
                        walk_node(item, node.name, unit, None, local_types)
                return
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                lt = dict(local_types)
                a = node.args
                for p in (*a.posonlyargs, *a.args, *a.kwonlyargs):
                    cs = ann_classes(mod, p.annotation)
                    if cs:
                        lt[p.arg] = cs
                for st in node.body:
                    walk_node(st, cls, unit, self_name, lt)
                return
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
                cname = None
                if isinstance(node.value.func, ast.Name):
                    rk = idx.resolve_sym(mod, node.value.func.id)
                    if rk in idx.classes:
                        cname = {rk}
                    elif (mod, node.value.func.id) in fn_returns:
                        cname = fn_returns[(mod, node.value.func.id)]
                if cname:
                    for t in node.targets:
                        if isinstance(t, ast.Name):
                            local_types[t.id] = cname
            name = recv = None
            if isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load):
                name, recv = node.attr, node.value
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("getattr", "hasattr") and len(node.args) >= 2:
                s = _const_str(node.args[1])
                if s and s.isidentifier():
                    name, recv = s, node.args[0]
            if name is not None and name in by_name and recv is not None:
                owners = expr_classes(recv, mod, cls, self_name, local_types)
                is_proto = any("Protocol" in idx.ext_bases(ow) for ow in owners)
                if owners and not is_proto:
                    fam = set()
                    for ow in owners:
                        fam |= idx.family(ow)
                    edges.append((unit, {k for k in by_name[name] if (k[0], k[1]) in fam}, True))
                else:
                    edges.append((unit, set(by_name[name]), False))
            for ch in ast.iter_child_nodes(node):
                walk_node(ch, cls, unit, self_name, local_types)

        walk_node(tree, None, None, None, {})

    live = {k for k in members if is_root(k)}
    typed_live: set[tuple[str, str, str]] = set()
    changed = True
    while changed:
        changed = False
        for src, dsts, typed in edges:
            if src is not None and src not in live:
                continue
            for k in dsts:
                if k not in live:
                    live.add(k)
                    changed = True
                if typed or unique_m(k):
                    typed_live.add(k)

    dead = sorted(k for k in members if k not in live)
    name_kept = sorted(k for k in live if k not in typed_live and not is_root(k))
    return dead, name_kept


def independent_seam_cut(
    idx: CodeIndex,
    coord_helpers: set[int],
    seams: dict[str, str],
    *,
    resolve_dotted_views: bool = False,
) -> tuple[int, dict[str, tuple[int, int, int, int, int]]]:
    """Independent seam-cut computation over HeatPumpOptimizerCoordinator methods + coordinator.py helpers."""
    coord_cls = idx.classes[(COORD_MOD, COORD_CLS)]
    methods: dict[str, list[ast.AST]] = defaultdict(list)
    for item in coord_cls.body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            methods[item.name].append(item)
    helper_map: dict[str, tuple[str, ast.AST]] = {}
    for fid in coord_helpers:
        _m, _c, fn = idx.funcs[fid]
        helper_map[fn.name] = (f"{COORD_MOD}.{fn.name}", fn)

    # Descriptor table on coordinator body
    descriptors: dict[str, tuple[set[str], set[str]]] = {}
    for stmt in coord_cls.body:
        if not isinstance(stmt, (ast.Assign, ast.AnnAssign)) or stmt.value is None:
            continue
        attrs: set[str] = set()
        via: set[str] = set()
        for n in ast.walk(stmt.value):
            if isinstance(n, ast.Call):
                for a in [*n.args, *(k.value for k in n.keywords)]:
                    s = _const_str(a)
                    if not s:
                        continue
                    if s.isidentifier():
                        attrs.add(s)
                    elif resolve_dotted_views:
                        parts = _dotted_parts(a)
                        if parts:
                            attrs.add(parts[0])
            elif isinstance(n, ast.Lambda) and (ps := _params(n)):
                for r in ast.walk(n.body):
                    if isinstance(r, ast.Attribute) and isinstance(r.value, ast.Name) and r.value.id == ps[0]:
                        attrs.add(r.attr)
            elif isinstance(n, ast.Name) and n.id in methods:
                via.add(n.id)
        # Follow _view("solve_failures") -> _view("_solve_failures") -> _view("_pipeline.hub.failures") if resolve_dotted_views
        via |= attrs & set(methods)
        attrs -= set(methods)
        if attrs or via:
            tgts = stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]
            for t in tgts:
                if isinstance(t, ast.Name):
                    descriptors[t.id] = (attrs, via)
    if resolve_dotted_views:
        changed = True
        while changed:
            changed = False
            for dname, (attrs, via) in list(descriptors.items()):
                for a in list(attrs):
                    if a in descriptors:
                        attrs.remove(a)
                        attrs |= descriptors[a][0]
                        via |= descriptors[a][1]
                        changed = True

    units: dict[str, tuple[ast.AST, set[str]]] = {}
    for mname, fns in methods.items():
        fn = next((f for f in fns if _is_property(f)), fns[0])
        ps = _params(fn)
        roots = {ps[0]} if ps and not _is_static(fn) else set()
        units[mname] = (fn, roots)
    for hname, (key, fn) in helper_map.items():
        ps = _params(fn)
        units[key] = (fn, {p for p in ps if p in ("coord", "coordinator", "self") or "coord" in p})

    buckets = {u: seams[u] for u in units}

    # Lightweight per-unit attr/call extraction with _ctx hop and descriptor expansion
    attr_refs: dict[str, set[str]] = defaultdict(set)
    attr_owners: dict[str, set[str]] = defaultdict(set)
    call_pairs: set[tuple[str, str]] = set()

    for uname, (fn, roots) in units.items():
        b = buckets[uname]
        # include local aliases of self / _ctx / _ctx_of(self)
        local_roots = set(roots)
        for n in ast.walk(fn):
            if isinstance(n, ast.Assign):
                is_r = (
                    (isinstance(n.value, ast.Name) and n.value.id in local_roots)
                    or (isinstance(n.value, ast.Attribute) and n.value.attr == CTX_ATTR and isinstance(n.value.value, ast.Name) and n.value.value.id in local_roots)
                    or (isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name) and n.value.func.id == "_ctx_of" and n.value.args and isinstance(n.value.args[0], ast.Name) and n.value.args[0].id in local_roots)
                    or (isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name) and n.value.func.id == "getattr" and len(n.value.args) >= 2 and _const_str(n.value.args[1]) == CTX_ATTR and isinstance(n.value.args[0], ast.Name) and n.value.args[0].id in local_roots)
                )
                if is_r:
                    for t in n.targets:
                        if isinstance(t, ast.Name):
                            local_roots.add(t.id)

        def is_root_expr(e: ast.AST) -> bool:
            if isinstance(e, ast.Name):
                return e.id in local_roots
            if isinstance(e, ast.Attribute) and e.attr == CTX_ATTR:
                return is_root_expr(e.value)
            if isinstance(e, ast.Call) and isinstance(e.func, ast.Name) and e.func.id == "_ctx_of" and e.args:
                return is_root_expr(e.args[0])
            if isinstance(e, ast.Call) and isinstance(e.func, ast.Name) and e.func.id == "getattr" and len(e.args) >= 2 and _const_str(e.args[1]) == CTX_ATTR:
                return is_root_expr(e.args[0])
            return False

        for n in ast.walk(fn):
            if isinstance(n, ast.Attribute) and is_root_expr(n.value):
                if n.attr in descriptors:
                    da, dv = descriptors[n.attr]
                    for a in da:
                        attr_refs[a].add(b)
                        if isinstance(n.ctx, ast.Store):
                            attr_owners[a].add(b)
                    for u in dv:
                        call_pairs.add((b, u))
                elif n.attr in methods:
                    call_pairs.add((b, n.attr))
                elif n.attr != CTX_ATTR and not (n.attr.startswith("__") and n.attr.endswith("__")):
                    attr_refs[n.attr].add(b)
                    if isinstance(n.ctx, ast.Store):
                        attr_owners[n.attr].add(b)
            elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in helper_map:
                if any(is_root_expr(a) for a in [*n.args, *(k.value for k in n.keywords)]):
                    call_pairs.add((b, helper_map[n.func.id][0]))

    rows: dict[str, tuple[int, int, int, int, int]] = {}
    total = 0
    for label in SEAM_LABELS:
        owned = {a for a, ow in attr_owners.items() if label in ow}
        xattr = sum(
            len(refs - {label}) if a in owned else int(label in refs)
            for a, refs in attr_refs.items()
        )
        xmeth = sum(1 for c, t in call_pairs if (c == label) != (buckets[t] == label))
        cut = xattr + xmeth
        total += cut
        rows[label] = (sum(1 for bk in buckets.values() if bk == label), len(owned), xattr, xmeth, cut)
    return total, rows


def main() -> int:
    t0 = time.thread_time()
    p0 = time.process_time()

    mods = load_package()
    idx = CodeIndex(mods)
    seams = json.loads(SEAM_MAP_PATH.read_text(encoding="utf-8"))["seams"]
    dict_ag, wrapper_ag = _collect_attrgetter_helpers(idx)
    coord_vars, coord_methods, coord_helpers = propagate_coord_roles(idx)

    # 1. Private reach & module reach
    priv_strict = []
    mod_direct = []
    mod_with_ag = []
    writers_direct: dict[str, set[str]] = defaultdict(set)
    writers_plus_loops: dict[str, set[str]] = defaultdict(set)
    writers_plus_del: dict[str, set[str]] = defaultdict(set)
    writers_plus_mut: dict[str, set[str]] = defaultdict(set)

    for fid, (mod, cls, fn) in idx.funcs.items():
        if not coord_vars[fid] and mod != COORD_MOD:
            # still check direct .runtime_data / .coordinator inside
            pass
        evs_base = _attr_events_in_unit(
            fn, mod, cls, coord_vars[fid], idx, dict_ag, wrapper_ag,
            include_literal_loops=False, include_attrgetter_indirect=False,
        )
        evs_full = _attr_events_in_unit(
            fn, mod, cls, coord_vars[fid], idx, dict_ag, wrapper_ag,
            include_literal_loops=True, include_attrgetter_indirect=True,
        )
        where = f"{mod}:{cls + '.' if cls else ''}{fn.name}"
        for _ln, attr, kind, _via in evs_base:
            if attr != CTX_ATTR:
                if kind == "write":
                    writers_direct[attr].add(where)
        for _ln, attr, kind, _via in evs_full:
            if attr != CTX_ATTR:
                if kind == "write":
                    writers_plus_loops[attr].add(where)
                if kind in ("write", "del"):
                    writers_plus_del[attr].add(where)
                if kind in ("write", "del", "mutate"):
                    writers_plus_mut[attr].add(where)

        is_charged = fid in coord_methods or fid in coord_helpers
        is_beside = mod == COORD_MOD and cls is not None and fid not in coord_methods
        if not is_charged:
            for ln, attr, kind, via in evs_base:
                is_w = kind in ("write", "del", "mutate")
                if _is_priv(attr) or (attr == CTX_ATTR and is_w):
                    rec = (idx.mods[mod][0], ln, attr, "write" if is_w else "read", fn.name, via)
                    if is_beside:
                        mod_direct.append(rec)
                    else:
                        priv_strict.append(rec)
            for ln, attr, kind, via in evs_full:
                is_w = kind in ("write", "del", "mutate")
                if _is_priv(attr) or (attr == CTX_ATTR and is_w):
                    if is_beside:
                        mod_with_ag.append((idx.mods[mod][0], ln, attr, "write" if is_w else "read", fn.name, via))

    # Deduplicate same-site events by (file, line, attr, kind)
    def weight(recs):
        seen = {}
        for r in recs:
            k = (r[0], r[1], r[2], r[3])
            seen[k] = r
        return sum(WRITE_WEIGHT if r[3] == "write" else 1 for r in seen.values()), sorted(seen.values())

    priv_w, priv_list = weight(priv_strict)
    mod_d_w, mod_d_list = weight(mod_direct)
    mod_ag_w, mod_ag_list = weight(mod_with_ag)

    # 2. Dead methods & name-kept members
    dead_m, name_kept_m = independent_member_census(idx)

    # 3. Seam cut (raw vs dotted descriptors)
    seam_raw, seam_raw_rows = independent_seam_cut(idx, coord_helpers, seams, resolve_dotted_views=False)
    seam_dot, seam_dot_rows = independent_seam_cut(idx, coord_helpers, seams, resolve_dotted_views=True)

    # 4. Also check coordinator_private_reach in module-level statements (outside any def)
    mod_level_priv = []
    for mod, (rel, tree) in mods.items():
        for stmt in tree.body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            for n in ast.walk(stmt):
                if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Attribute) and n.value.attr == "runtime_data" and _is_priv(n.attr):
                    mod_level_priv.append((rel, n.lineno, n.attr))

    print("=== INDEPENDENT CENSUS DETAILS ===")
    print(f"coord_methods={len(coord_methods)} coord_helpers={len(coord_helpers)}")
    print(f"module_level_private_reach={mod_level_priv}")
    print(f"coordinator_private_reach_sites={priv_list}")
    print(f"coordinator_module_reach_direct_sites ({mod_d_w}):")
    for r in mod_d_list:
        print(" ", r)
    print(f"coordinator_module_reach_with_attrgetter_sites ({mod_ag_w}):")
    for r in mod_ag_list:
        print(" ", r)
    print(f"writers_direct={len(writers_direct)} multi={sum(1 for w in writers_direct.values() if len(w) > 1)}")
    print(f"writers_plus_loops={len(writers_plus_loops)} multi={sum(1 for w in writers_plus_loops.values() if len(w) > 1)}")
    print(f"writers_plus_del={len(writers_plus_del)} multi={sum(1 for w in writers_plus_del.values() if len(w) > 1)}")
    print(f"writers_plus_mut={len(writers_plus_mut)} multi={sum(1 for w in writers_plus_mut.values() if len(w) > 1)}")
    extra_del = sorted(set(writers_plus_del) - set(writers_direct))
    extra_mut = sorted(set(writers_plus_mut) - set(writers_plus_del))
    print(f"extra_del_attrs={extra_del}")
    print(f"extra_mut_attrs={extra_mut}")
    print(f"dead_methods ({len(dead_m)}): {dead_m}")
    print(f"name_kept_members ({len(name_kept_m)}): sample={name_kept_m[:10]}")
    print(f"seam_raw={seam_raw} rows={seam_raw_rows}")
    print(f"seam_dotted_views={seam_dot} rows={seam_dot_rows}")

    p1 = time.process_time()
    t1 = time.thread_time()
    tf = (p1 - p0) / max(t1 - t0, 1e-9)
    load1 = os.getloadavg()[0]
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_majflt

    print(f"RESULT indep_coordinator_private_reach={priv_w} count")
    print(f"RESULT indep_coordinator_module_reach_direct={mod_d_w} count")
    print(f"RESULT indep_coordinator_module_reach_with_attrgetter={mod_ag_w} count")
    print(f"RESULT indep_coordinator_attrs_direct={len(writers_direct)} count")
    print(f"RESULT indep_coordinator_multiassigned_direct={sum(1 for w in writers_direct.values() if len(w) > 1)} count")
    print(f"RESULT indep_coordinator_attrs_plus_mut={len(writers_plus_mut)} count")
    print(f"RESULT indep_coordinator_multiassigned_plus_mut={sum(1 for w in writers_plus_mut.values() if len(w) > 1)} count")
    print(f"RESULT indep_dead_methods={len(dead_m)} count")
    print(f"RESULT indep_name_kept_members={len(name_kept_m)} count")
    print(f"RESULT indep_seam_cut_raw={seam_raw} count")
    print(f"RESULT indep_seam_cut_dotted_views={seam_dot} count")
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
