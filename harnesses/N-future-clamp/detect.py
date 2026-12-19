#!/usr/bin/env python3
"""N-future-clamp detector (D14, R12 slice 1).

Command (from a tree root):
  PYTHONPATH=tests/hastub python3 harnesses/N-future-clamp/detect.py --repo .

Property: a persisted instant whose writer legitimately stamps it in the FUTURE (an expiry, a due time, a
return time, a slot end) must survive the store's load unchanged; the load's clock-ahead bound
(store.QuarantiningStore.async_load -> store._bound_instants, limit = now + the store's ``lead`` + the field's
``ahead_h``) may rewrite only instants that record something that happened.
Seam  = every (QuarantiningStore/LedgerStore construction site, instant field reachable in that store's
        DOMAINS trie, aliases followed) pair: the construction is found by AST, its key's store name by
        production store.store_name, its ``lead`` by evaluating the keyword in the module's namespace.
Future-semantic field = the field's own name (last non-index path segment) begins or ends with a FUTURE word.
Count key: instance = a future-semantic seam whose leaf, set to now + 60 s, the PRODUCTION
        store._bound_instants rewrites (it lands in ``hits``) under that construction's lead -- i.e. the
        value the load delivers, not the label. guarded = the leaf survives (or lead=None: no bound).
        A past-semantic seam is listed as n/a (a clamp there is the guard, not the defect).
Expected at baseline 20d2f3a9e5: see result.json. Tolerance 0 (a count).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse
import ast
import importlib
import logging
import sys
from datetime import timedelta
from pathlib import Path

FUTURE = {"until", "expires", "expiry", "expire", "end", "ends", "due", "return", "deadline", "next",
          "resume", "finish", "pending", "scheduled"}
CTORS = {"QuarantiningStore", "LedgerStore"}


def key_suffix(node, modns):
    """The store key's trailing literal text, or None."""
    if isinstance(node, ast.JoinedStr):
        last = node.values[-1]
        return last.value if isinstance(last, ast.Constant) else None
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Name) and isinstance(modns.get(node.id), str):
        return modns[node.id]
    return None


def instant_leaves(node, path, seen, out):
    if id(node) in seen:
        return
    seen = seen | {id(node)}
    d = node.get("")
    if d is not None and getattr(d, "kind", None) == "instant":
        out.append(("/".join(path), d))
    for k, child in node.items():
        if k in ("", "~") or not isinstance(child, dict):
            continue
        instant_leaves(child, path + [k], seen, out)


def build(segs, leaf):
    if not segs:
        return leaf
    s, rest = segs[0], segs[1:]
    if s == "#":
        return [build(rest, leaf)]
    if s.isdigit():
        lst = [None] * (int(s) + 1)
        lst[int(s)] = build(rest, leaf)
        return lst
    return {("k" if s == "*" else s): build(rest, leaf)}


def future_semantic(path):
    """The field's own name -- its last non-index segment -- heads or ends with a FUTURE word
    (``expires_at``, ``return_time``, ``lead_pending``, ``until``, ``end``). A word inside a name
    (``night_end_hour``, a register whose write TIME is the leaf) is not the instant's meaning."""
    segs = [s for s in path.split("/") if s not in ("#", "*") and not s.isdigit()]
    if not segs:
        return False
    words = segs[-1].split("_")
    return words[0] in FUTURE or words[-1] in FUTURE


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    a = ap.parse_args()
    repo = Path(a.repo).resolve()
    os.chdir(repo)
    sys.path.insert(0, str(repo / "tests"))
    logging.disable(logging.CRITICAL)
    import harness  # noqa: F401
    store = importlib.import_module("heatpump_optimizer.store")
    from homeassistant.util import dt as dt_util
    tries = store._tries()
    pdir = repo / "custom_components" / "heatpump_optimizer"
    seams, inst, unresolved = [], 0, []
    now = dt_util.as_utc(dt_util.now()).replace(microsecond=0)
    for p in sorted(pdir.glob("*.py")):
        tree = ast.parse(p.read_text(), str(p))
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and (
            (isinstance(n.func, ast.Name) and n.func.id in CTORS) or
            (isinstance(n.func, ast.Attribute) and n.func.attr in CTORS))]
        if not calls:
            continue
        mod = importlib.import_module(f"heatpump_optimizer.{p.stem}" if p.stem != "__init__" else "heatpump_optimizer")
        modns = dict(vars(mod))
        modns.setdefault("timedelta", timedelta)
        for c in calls:
            rel = f"custom_components/heatpump_optimizer/{p.name}:{c.lineno}"
            if len(c.args) < 3:
                continue  # the class body's own super() and annotations
            suffix = key_suffix(c.args[2], modns)
            if suffix is None and isinstance(c.args[2], ast.Attribute) and c.args[2].attr == "key":
                # slab_keep: self.key assigned in __init__ from an f-string
                for n in ast.walk(tree):
                    if isinstance(n, ast.Assign) and isinstance(n.value, ast.Tuple):
                        for t, v in zip(getattr(n.targets[0], "elts", []), n.value.elts):
                            if isinstance(t, ast.Attribute) and t.attr == "key":
                                suffix = key_suffix(v, modns)
            name = store.store_name("x" + suffix) if suffix else None
            if name is None:
                unresolved.append(rel)
                print(f"unresolved {rel} (store key not resolvable)")
                continue
            lead = timedelta(0)
            for kw in c.keywords:
                if kw.arg == "lead":
                    lead = eval(compile(ast.Expression(kw.value), rel, "eval"), modns)
            leaves = []
            instant_leaves(tries.get(name, {}), [], frozenset(), leaves)
            for path, dom in leaves:
                tag = f"{rel} store={name} field={path} lead={lead} ahead_h={dom.ahead_h}"
                if not future_semantic(path):
                    seams.append(tag)
                    print(f"n/a      {tag} (past-semantic)")
                    continue
                if lead is None:
                    seams.append(tag)
                    print(f"guarded  {tag} (lead=None: unbounded)")
                    continue
                leaf = (now + timedelta(seconds=60)).isoformat()
                payload = build(path.split("/"), leaf)
                hits = []
                store._bound_instants(payload, now + lead, "detect", None, hits, (), tries.get(name, {}))
                seams.append(tag)
                if hits:
                    inst += 1
                    print(f"instance {tag} (now+60s rewritten at {hits[0]})")
                else:
                    print(f"guarded  {tag}")
    print(f"RESULT unresolved={len(unresolved)}")
    print(f"RESULT seams={len(seams)} instances={inst}")


if __name__ == "__main__":
    main()
