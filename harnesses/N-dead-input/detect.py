#!/usr/bin/env python3
"""D14 detector, class N-dead-input (production).

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 harnesses/N-dead-input/detect.py --repo .

Property: every configuration key the setup/options flow offers (a producer)
has at least one runtime reader outside the flow, so changing it can change
the plan. A SEAM is one ``CONF_*`` key defined in ``const.py`` and referenced by
a flow module (``config_flow.py``, ``assistant_flow.py``). It is GUARDED when a
runtime reader exists: the ``CONF_*`` name loaded, or its stored string read
as a literal subscript/``.get`` key, or the ``EntryConfig`` field of that name
read as an attribute, in any production module other than the flow modules,
``const.py``, ``diagnostics.py``, ``entry_config.py``'s own declaration and
functions whose name contains ``migrat`` (a rename of a key is not a read);
or the key's suffix resolved as ``getattr(const, f"CONF_{key}")`` from a runtime
table; or the flow itself consulting the stored entry
(``entry.options/.data.get(CONF_X)``) or applying the value through another
production module (``grid_fee.apply_catalog(x.get(CONF_X))``).
An INSTANCE is a flow-offered key with no such reader.

Count key: the reader set is keyed on the AST loads of the key in runtime
modules; deleting the one runtime read of an offered key moves the count up.
Limitation (stated by the round-11 RCA): a key that is read but whose value is
then overwritten (the outdoor-sensor case) is not seen by a static reader test.

Prints one line per seam, then ``RESULT seams=<N> instances=<M>``.
"""
from __future__ import annotations

import argparse
import ast
import os
import sys

PKG = "custom_components/heatpump_optimizer"
FLOW = {"config_flow", "assistant_flow"}
NOT_READERS = FLOW | {"const", "diagnostics"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    args = ap.parse_args()
    root = os.path.join(args.repo, PKG)
    trees = {}
    for fn in sorted(os.listdir(root)):
        if fn.endswith(".py"):
            with open(os.path.join(root, fn), encoding="utf-8") as fh:
                trees[fn[:-3]] = ast.parse(fh.read(), filename=fn)
    keys = {}  # CONF name -> (stored string, lineno)
    for n in trees["const"].body:
        tgt = n.target if isinstance(n, ast.AnnAssign) else (n.targets[0] if isinstance(n, ast.Assign) and len(n.targets) == 1 else None)
        if isinstance(tgt, ast.Name) and tgt.id.startswith("CONF_") and isinstance(getattr(n, "value", None), ast.Constant) \
                and isinstance(n.value.value, str):
            keys[tgt.id] = (n.value.value, n.lineno)
    # EntryConfig field names
    fields = set()
    for n in ast.walk(trees.get("entry_config", ast.Module(body=[], type_ignores=[]))):
        if isinstance(n, ast.ClassDef) and n.name == "EntryConfig":
            fields = {b.target.id for b in n.body if isinstance(b, ast.AnnAssign) and isinstance(b.target, ast.Name)}

    produced = set()
    names_read, strings_read, attrs_read = {}, {}, {}

    def scan(mod, node, in_migration):
        for ch in ast.iter_child_nodes(node):
            mig = in_migration or (isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)) and "migrat" in ch.name)
            if isinstance(ch, ast.Name) and isinstance(ch.ctx, ast.Load) and ch.id in keys:
                if mod in FLOW:
                    produced.add(ch.id)
                elif mod not in NOT_READERS and not mig:
                    names_read.setdefault(ch.id, f"{mod}.py:{ch.lineno}")
            elif isinstance(ch, ast.Attribute) and isinstance(ch.ctx, ast.Load):
                if ch.attr in keys and mod in FLOW:
                    produced.add(ch.attr)  # const.CONF_X
                elif ch.attr in keys and mod not in NOT_READERS and not mig:
                    names_read.setdefault(ch.attr, f"{mod}.py:{ch.lineno}")
                elif ch.attr in fields and mod not in NOT_READERS and mod != "entry_config" and not mig:
                    attrs_read.setdefault(ch.attr, f"{mod}.py:{ch.lineno}")
            elif isinstance(ch, ast.Constant) and isinstance(ch.value, str) and mod not in NOT_READERS and mod != "entry_config" and not mig:
                strings_read.setdefault(ch.value, f"{mod}.py:{ch.lineno}")
            scan(mod, ch, mig)

    for mod, tree in trees.items():
        scan(mod, tree, False)
    # (d) a table of key suffixes resolved by getattr(const, f"CONF_{key}") in a runtime module
    suffix_read = {f"CONF_{v}": where for v, where in strings_read.items() if f"CONF_{v}" in keys}
    # (e) the flow consults the stored entry (entry.options/.data.get(CONF_X)) or applies the
    #     value through another production module (mod.fn(... x.get(CONF_X) ...))
    flow_read = {}
    prod = set(trees) - {"const"}
    for mod in FLOW & set(trees):
        for n in ast.walk(trees[mod]):
            if not isinstance(n, ast.Call):
                continue
            f = n.func
            if isinstance(f, ast.Attribute) and f.attr == "get" and n.args and isinstance(n.args[0], ast.Name) \
                    and n.args[0].id in keys and isinstance(f.value, ast.Attribute) and f.value.attr in ("options", "data"):
                flow_read.setdefault(n.args[0].id, f"{mod}.py:{n.lineno}")
            if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id in prod:
                for a in n.args + [k.value for k in n.keywords]:
                    for g in ast.walk(a):
                        if isinstance(g, ast.Call) and isinstance(g.func, ast.Attribute) and g.func.attr == "get" \
                                and g.args and isinstance(g.args[0], ast.Name) and g.args[0].id in keys:
                            flow_read.setdefault(g.args[0].id, f"{mod}.py:{n.lineno}")
    # entry_config reads a key into a field; the field must then be read
    ec_names = set()
    if "entry_config" in trees:
        for n in ast.walk(trees["entry_config"]):
            if isinstance(n, ast.Attribute) and n.attr in keys:
                ec_names.add(n.attr)
            elif isinstance(n, ast.Name) and n.id in keys:
                ec_names.add(n.id)
    inst = 0
    for name in sorted(produced):
        value, line = keys[name]
        reader = names_read.get(name) or attrs_read.get(value) or strings_read.get(value) or suffix_read.get(name) \
            or flow_read.get(name)
        if reader is None and name in ec_names:
            # the declaration reads it under another field name: look for any field read spelled like the key
            reader = attrs_read.get(value)
        st = f"guarded:read@{reader}" if reader else "INSTANCE:no-runtime-reader"
        inst += reader is None
        print(f"{PKG}/const.py:{line} {name}={value!r} {st}")
    print(f"RESULT seams={len(produced)} instances={inst}")


if __name__ == "__main__":
    sys.exit(main())
