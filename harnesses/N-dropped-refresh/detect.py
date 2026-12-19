#!/usr/bin/env python3
"""N-dropped-refresh detector (D14).

Command (from a tree root):
  PYTHONPATH=tests/hastub python3 harnesses/N-dropped-refresh/detect.py --repo .
Property: a refresh request that lands while a refresh/solve is running is never swallowed.
  Home Assistant's Debouncer.async_call returns without effect while its execute lock is held
  ("a call is in progress"), so every request must pass through a coordinator-level
  async_request_refresh override that, BEFORE delegating to super(), records the request
  against the running work (solve_gate.absorb_request / a rerun-or-trailing flag) -- and the
  update path must take that record (take_trailing / rerun) in a finally.
Seams (AST over custom_components/heatpump_optimizer): every call of, or bound-method reference
  to, async_request_refresh (a reference handed to a listener/timer is a request site too), and
  every direct Debouncer use (`_debounced_refresh.async_call`, `super().async_request_refresh()`
  outside the override).
  Plus one seam per coordinator class: its _async_update_data finally must not await between
  clearing the refreshing flag the override reads and taking the trailing record (during such
  an await the debouncer still holds its lock while the override reads "not refreshing").
Count's key: the dispatch target of each site, and the await positions in that finally. guarded = the site reaches a DataUpdateCoordinator
  subclass whose async_request_refresh calls absorb_request (or reads gate.rerun/trailing) before
  super(), and whose _async_update_data takes the trailing record in a finally; instance otherwise
  (a bypass of the override, or no such override).
Expected at baseline 20d2f3a9e5: see RESULT line (exact count). Stdlib only.
"""
import argparse, ast, os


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

    # 1. the coordinator classes and whether each guards its requests
    coords = {}
    for mod, t in trees.items():
        for c in ast.walk(t):
            if not isinstance(c, ast.ClassDef):
                continue
            bases = [ast.unparse(b) for b in c.bases]
            if not any("DataUpdateCoordinator" in b for b in bases):
                continue
            meth = {f.name: f for f in c.body if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))}
            guard = False
            o = meth.get("async_request_refresh")
            if o is not None:
                # absorb before super(): the first statement that can reach super() is gated
                src = ast.unparse(o)
                sup = src.find("super().async_request_refresh")
                ab = min([i for i in (src.find("absorb_request"), src.find(".rerun"), src.find(".trailing")) if i >= 0] or [-1])
                guard = ab >= 0 and (sup < 0 or ab < sup)
            taken = False
            u = meth.get("_async_update_data")
            if u is not None:
                for n in ast.walk(u):
                    if isinstance(n, ast.Try) and n.finalbody:
                        fsrc = "\n".join(ast.unparse(s) for s in n.finalbody)
                        if "take_trailing" in fsrc or "rerun" in fsrc:
                            taken = True
            # the refreshing flag the override reads (self.<attr> is not None)
            flag = None
            if o is not None:
                for n in ast.walk(o):
                    if isinstance(n, ast.Compare) and isinstance(n.left, ast.Attribute) and isinstance(n.left.value, ast.Name) and n.left.value.id == "self":
                        flag = n.left.attr
            windows = []
            if u is not None and flag:
                for n in ast.walk(u):
                    if not (isinstance(n, ast.Try) and n.finalbody):
                        continue
                    cleared = None
                    for st in n.finalbody:
                        txt = ast.unparse(st)
                        if cleared is None and isinstance(st, ast.Assign) and any(ast.unparse(t) == f"self.{flag}" for t in st.targets):
                            cleared = st.lineno
                            continue
                        if cleared is None:
                            continue
                        if "take_trailing" in txt:
                            break
                        if any(isinstance(x, ast.Await) for x in ast.walk(st)):
                            windows.append(st.lineno)
                    windows = windows if cleared else []
            coords[c.name] = (mod, c.lineno, guard, taken, flag, windows)
    any_guarded = any(g and t for (_, _, g, t, _, _) in coords.values())
    seams = inst = 0
    for name, (mod, line, g, t, flag, windows) in sorted(coords.items()):
        print(f"class\t{a.package}/{mod}.py:{line}\t{name}\toverride_absorbs={g}\tupdate_takes_trailing={t}\tflag={flag}")
        # the update path's flag window: an await after the refreshing flag is cleared and
        # before the trailing record is taken -- the debouncer still holds its lock, the
        # override reads 'not refreshing', and Debouncer.async_call drops the request
        seams += 1
        if windows:
            inst += 1
            print(f"instance\t{a.package}/{mod}.py:{windows[0]}\t{name}._async_update_data finally awaits after clearing self.{flag} and before take_trailing (lines {windows})")
        else:
            print(f"guarded\t{a.package}/{mod}.py:{line}\t{name}._async_update_data finally: no await between clearing the flag and take_trailing")

    # 2. every request site
    for mod, t in trees.items():
        parent = {}
        for n in ast.walk(t):
            for ch in ast.iter_child_nodes(n):
                parent[ch] = n
        for n in ast.walk(t):
            site = None
            if isinstance(n, ast.Attribute) and n.attr == "async_request_refresh":
                p = parent.get(n)
                kind = "call" if isinstance(p, ast.Call) and p.func is n else "reference"
                recv = ast.unparse(n.value)
                # skip the override's own def line (it is a FunctionDef, not an Attribute)
                if recv == "super()":
                    fn = p
                    while fn is not None and not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        fn = parent.get(fn)
                    if fn is not None and fn.name == "async_request_refresh":
                        continue  # the override's own delegation
                    site = (n.lineno, f"{kind} super().async_request_refresh outside the override", False)
                else:
                    site = (n.lineno, f"{kind} {recv}.async_request_refresh", any_guarded)
            elif isinstance(n, ast.Attribute) and n.attr == "async_call" and "debounce" in ast.unparse(n.value).lower():
                site = (n.lineno, f"direct debouncer {ast.unparse(n)}", False)
            if site is None:
                continue
            seams += 1
            line, desc, ok = site
            inst += 0 if ok else 1
            print(f"{'guarded' if ok else 'instance'}\t{a.package}/{mod}.py:{line}\t{desc}")
    print(f"RESULT seams={seams} instances={inst}")


if __name__ == "__main__":
    main()
