#!/usr/bin/env python3
"""N-uncleared-issue detector (D14).

Command (from a tree root):
  PYTHONPATH=tests/hastub python3 harnesses/N-uncleared-issue/detect.py --repo .
Property: every repair issue id the integration RAISES (ir.async_create_issue,
  issues.create_issue / its coordinator alias _create_issue, issues.set_issue
  whose raise_it is not literally False, issues.note_price_outage) must have
  at least one CLEAR site for the same id in the package (ir.async_delete_issue,
  issues.clear_issue, or set_issue whose raise_it is not literally True -- that
  call clears when the condition is false). A fixable issue (is_fixable/fixable
  True) is cleared by Home Assistant when its repair flow finishes, so it counts
  as guarded.
Count's key: the normalised issue id (f-string holes become '{}', names are
  resolved to the module constant they hold) -- one seam per raised id.
  instance = raised id with no clear site, not fixable, raised is_persistent
  (it survives every restart, so nothing ever withdraws it); run-scoped = no
  clear site but not persistent (listed, not counted: it ends at restart);
  guarded otherwise. Helper-forwarded ids (a parameter passed to set_issue /
  clear_issue) are resolved through every call of the helper, one level.
Expected at baseline 20d2f3a9e5: see RESULT line (seams/instances exact, no tolerance).
Machine: any; stdlib only, AST, no imports of production code.
"""
import argparse, ast, os, sys

RAISE_FUNCS = {"async_create_issue", "create_issue", "_create_issue"}
CLEAR_FUNCS = {"async_delete_issue", "clear_issue"}


def fname(call):
    f = call.func
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute):
        return f.attr
    return None


def collect_consts(trees):
    consts = {}  # name -> set(values)
    for mod, tree in trees.items():
        for node in tree.body:
            if isinstance(node, (ast.Assign, ast.AnnAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                val = node.value
                if isinstance(val, ast.Constant) and isinstance(val.value, str):
                    for t in targets:
                        if isinstance(t, ast.Name):
                            consts.setdefault(t.id, {})[mod] = val.value
    return consts


def norm(node, consts, mod):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        out = ""
        for v in node.values:
            if isinstance(v, ast.Constant):
                out += str(v.value)
            elif isinstance(v, ast.FormattedValue):
                inner = norm(v.value, consts, mod)
                out += inner if inner and "{" not in inner and not inner.startswith("?") else "{}"
        return out
    name = node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else None
    if name and name in consts:
        vals = consts[name]
        if mod in vals:
            return vals[mod]
        if len(set(vals.values())) == 1:
            return next(iter(vals.values()))
    return "?" + (name or type(node).__name__)


def kw(call, name):
    for k in call.keywords:
        if k.arg == name:
            return k.value
    return None


def is_true(n):
    return isinstance(n, ast.Constant) and n.value is True


def is_false(n):
    return isinstance(n, ast.Constant) and n.value is False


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
            trees[fn[:-3]] = (ast.parse(open(p, encoding="utf-8").read(), p))
    consts = collect_consts(trees)
    raises, clears, fixable, persistent = {}, set(), set(), set()
    # forwarded: (helper function name, param index excl. self) -> kind
    fwd = []  # (func_name, param_idx, kind, site, fixable)
    defs = {}  # name -> list of param names excluding self/cls

    def params_of(fn):
        ps = [x.arg for x in fn.args.args]
        if ps and ps[0] in ("self", "cls"):
            ps = ps[1:]
        return ps

    def record(kind, iid, site, fix, encl):
        if iid.startswith("?") and encl is not None:
            ps = params_of(encl)
            if iid[1:] in ps:
                fwd.append((encl.name, ps.index(iid[1:]), iid[1:], kind, site, fix))
                return
        if kind == "raise":
            raises.setdefault(iid, []).append(site)
            if fix:
                fixable.add(iid)
        else:
            clears.add(iid)

    for mod, tree in trees.items():
        if mod == "issues":  # the writer's own helpers forward a parameter
            continue
        stack = []

        def visit(node, encl):
            for ch in ast.iter_child_nodes(node):
                if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    defs.setdefault(ch.name, params_of(ch))
                    visit(ch, ch)
                    continue
                if isinstance(ch, ast.Call):
                    handle(ch, encl)
                visit(ch, encl)

        def handle(node, encl):
            n = fname(node)
            site = f"{a.package}/{mod}.py:{node.lineno}"
            if n in RAISE_FUNCS and len(node.args) >= 3:
                iid = norm(node.args[2], consts, mod)
                record("raise", iid, site, is_true(kw(node, "is_fixable")), encl)
                if is_true(kw(node, "is_persistent")):
                    persistent.add(iid)
            elif n == "set_issue" and len(node.args) >= 3:
                iid = norm(node.args[1], consts, mod)
                ri = node.args[2]
                if not is_false(ri):
                    record("raise", iid, site, is_true(kw(node, "fixable")), encl)
                    if is_true(kw(node, "persistent")):
                        persistent.add(iid)
                if not is_true(ri):
                    record("clear", iid, site, False, encl)
            elif n == "note_price_outage":
                record("raise", "price_feed_stale", site, False, None)
            elif n in CLEAR_FUNCS:
                idx = 2 if n == "async_delete_issue" else 1
                if len(node.args) > idx:
                    record("clear", norm(node.args[idx], consts, mod), site, False, encl)

        visit(tree, None)

    # resolve forwarded ids through every call of the helper (one level)
    for mod, tree in trees.items():
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            n = fname(node)
            for (hname, idx, pname, kind, site, fix) in fwd:
                if n != hname:
                    continue
                arg = node.args[idx] if len(node.args) > idx else kw(node, pname)
                if arg is None:
                    continue
                iid = norm(arg, consts, mod)
                csite = f"{a.package}/{mod}.py:{node.lineno}"
                if kind == "raise":
                    raises.setdefault(iid, []).append(f"{csite}(via {hname} {site})")
                    if fix:
                        fixable.add(iid)
                else:
                    clears.add(iid)
    # a clear whose id is a forwarded parameter (unresolved, '?name') clears any id
    # raised through the same helper; record them so they are visible, not silent
    unresolved_clears = sorted(c for c in clears if c.startswith("?"))
    unresolved_raised = {r for r in raises if r.startswith("?")}
    seams = inst = 0
    for iid in sorted(raises):
        seams += 1
        sites = ",".join(raises[iid])
        if iid in clears or (iid.startswith("?") and iid in clears):
            state = "guarded"
        elif iid in fixable:
            state = "guarded(fixable)"
        elif iid in persistent:
            state = "instance"
            inst += 1
        else:
            state = "run-scoped"  # no clear, but not persistent: ends at restart
        state += "\tpersistent" if iid in persistent else "\t-"
        print(f"{state}\t{iid}\t{sites}")
    for c in unresolved_clears:
        print(f"note\tunresolved clear id {c}")
    print(f"RESULT seams={seams} instances={inst}")


if __name__ == "__main__":
    main()
