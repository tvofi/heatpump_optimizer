#!/usr/bin/env python3
"""N-entry-data-placement detector (D14).

Command (from a tree root):
  PYTHONPATH=tests/hastub python3 harnesses/N-entry-data-placement/detect.py --repo .
Property: every write to ConfigEntry.data -- hass.config_entries.async_update_entry(..., data=X),
  a ConfigFlow's self.async_create_entry(data=X), async_update_reload_and_abort(data=/data_updates=X)
  -- stores only DATA_ONLY keys, i.e. X is provably the data half of
  entry_config.placed(...) (the one splitter that keeps every options-editable key out of data),
  a dict literal whose keys are all in entry_config.DATA_ONLY, {} or None.
Proof rule (AST, interprocedural one level each way): placed(...) and its subscripts; a local
  name bound from a proven value (incl. tuple unpack); a call to a package function whose every
  `return` is proven; a parameter whose argument at every call site of its function is proven;
  an IfExp whose both arms are proven.
Count's key: one seam per data-write call site; instance = X not proven; guarded = proven.
  (Options-flow writes and RepairsFlow results are options / flow results, not entry data,
  and are not seams.)
Expected at baseline 20d2f3a9e5: see RESULT line (exact count, no tolerance). Stdlib only.
"""
import argparse, ast, os


def fname(call):
    f = call.func
    return f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--package", default="custom_components/heatpump_optimizer")
    a = ap.parse_args()
    pkg = os.path.join(a.repo, a.package)
    trees = {}
    for fn in sorted(os.listdir(pkg)):
        if fn.endswith(".py"):
            p = os.path.join(pkg, fn)
            trees[fn[:-3]] = ast.parse(open(p, encoding="utf-8").read(), p)

    data_only = set()
    funcs = {}    # name -> list of FunctionDef
    parent = {}
    for mod, t in trees.items():
        for node in ast.walk(t):
            for ch in ast.iter_child_nodes(node):
                parent[ch] = node
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                funcs.setdefault(node.name, []).append(node)
        for node in t.body:
            tgt = node.target if isinstance(node, ast.AnnAssign) else (node.targets[0] if isinstance(node, ast.Assign) else None)
            if isinstance(tgt, ast.Name) and tgt.id == "DATA_ONLY":
                for c in ast.walk(node.value):
                    if isinstance(c, ast.Constant) and isinstance(c.value, str):
                        data_only.add(c.value)
    calls_by_name = {}
    for mod, t in trees.items():
        for node in ast.walk(t):
            if isinstance(node, ast.Call):
                calls_by_name.setdefault(fname(node), []).append(node)

    def enclosing(node):
        n = parent.get(node)
        while n is not None and not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            n = parent.get(n)
        return n

    def proven(e, fn, depth=0, seen=None):
        seen = set() if seen is None else seen
        if depth > 6:
            return False
        if isinstance(e, ast.Constant) and e.value is None:
            return True
        if isinstance(e, ast.Dict):
            return all(isinstance(k, ast.Constant) and k.value in data_only for k in e.keys)
        if isinstance(e, ast.IfExp):
            return proven(e.body, fn, depth + 1, seen) and proven(e.orelse, fn, depth + 1, seen)
        if isinstance(e, ast.Subscript):
            return proven(e.value, fn, depth + 1, seen)
        if isinstance(e, ast.Call):
            n = fname(e)
            if n == "placed":
                return True
            defs = funcs.get(n)
            if not defs or (n, "ret") in seen:
                return False
            seen.add((n, "ret"))
            for d in defs:
                rets = [r for r in ast.walk(d) if isinstance(r, ast.Return) and enclosing(r) is d]
                if not rets or not all(r.value is not None and proven(r.value, d, depth + 1, seen) for r in rets):
                    return False
            return True
        if isinstance(e, ast.Name) and fn is not None:
            # local binding(s)
            binds = []
            for node in ast.walk(fn):
                if isinstance(node, ast.Assign) and enclosing(node) is fn:
                    for t in node.targets:
                        if isinstance(t, ast.Name) and t.id == e.id:
                            binds.append(node.value)
                        elif isinstance(t, ast.Tuple) and any(isinstance(x, ast.Name) and x.id == e.id for x in t.elts):
                            binds.append(node.value)
            if binds:
                return all(proven(b, fn, depth + 1, seen) for b in binds)
            params = [x.arg for x in fn.args.args]
            if e.id in params:
                idx = params.index(e.id)
                if params and params[0] in ("self", "cls"):
                    idx -= 1
                sites = calls_by_name.get(fn.name, [])
                if not sites or (fn.name, e.id) in seen:
                    return False
                seen.add((fn.name, e.id))
                for c in sites:
                    arg = c.args[idx] if 0 <= idx < len(c.args) else next((k.value for k in c.keywords if k.arg == e.id), None)
                    if arg is None or not proven(arg, enclosing(c), depth + 1, seen):
                        return False
                return True
        return False

    def is_config_flow(node):
        n = parent.get(node)
        while n is not None and not isinstance(n, ast.ClassDef):
            n = parent.get(n)
        if n is None:
            return False
        bases = [b.id if isinstance(b, ast.Name) else getattr(b, "attr", "") for b in n.bases]
        return any("ConfigFlow" in b for b in bases) and not any("Options" in b for b in bases)

    seams = inst = 0
    for mod, t in trees.items():
        for node in ast.walk(t):
            if not isinstance(node, ast.Call):
                continue
            n = fname(node)
            keys = []
            if n == "async_update_entry":
                keys = ["data"]
            elif n == "async_update_reload_and_abort":
                keys = ["data", "data_updates"]
            elif n == "async_create_entry" and is_config_flow(node):
                keys = ["data"]
            for k in node.keywords:
                if k.arg in keys:
                    seams += 1
                    ok = proven(k.value, enclosing(node))
                    state = "guarded" if ok else "instance"
                    inst += 0 if ok else 1
                    print(f"{state}\t{a.package}/{mod}.py:{node.lineno}\t{n}({k.arg}={ast.unparse(k.value)})")
    print(f"RESULT seams={seams} instances={inst}")


if __name__ == "__main__":
    main()
