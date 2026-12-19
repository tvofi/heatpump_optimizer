#!/usr/bin/env python3
"""D14 detector, class N-unbounded-retention (production).

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 harnesses/N-unbounded-retention/detect.py --repo .

Property: an instance attribute of a class in custom_components/ that holds a
container (list/dict/set/deque) and is GROWN by a method (append, add, extend,
insert, update, setdefault, appendleft, `self.x[k] = v`, `self.x += / |=`)
while no code in the class ever SHRINKS or BOUNDS it (pop/popleft/popitem/
remove/discard/clear, `del self.x[...]`, slice assignment, a re-assignment
`self.x = ...` outside __init__/__post_init__ and load paths (restore*/load*/from_*) counts as a bound,
a deque built with maxlen). Such a buffer grows with uptime.

Refinements: a keyed store (`self.x[k] = v`, setdefault, update) grows with
uptime only when its key is time-derived (a name containing day/date/time/
stamp/hour/when/ts/iso/now); other keyed stores are bounded by their key
domain and reported `guarded(keyed)`. A growth call nested under an `if`
whose test reads the same attribute (membership/len/all-dedupe) is
`guarded(test)`. A drain by another object (`obj.x = ...`, `obj.x.clear()`,
`obj.x.pop()` anywhere in the package, obj not `self`) guards attribute name x.
A membership dedupe does not guard a time-derived value; a len() cap does.
A class instantiated only into plain function locals is a per-call builder:
its attributes print as NA lines and are not seams.

Count's key: SEAM = (file, class, attribute) with at least one growth site,
reported at the attribute's first growth line. INSTANCE = a seam with no
shrink/bound site in the class; GUARDED = a seam with one. The count is read
from the AST of the delivered code, so a fix that adds eviction moves it.
The card (custom_components/**/*.js) is scanned by the same rule over
`this.<attr>` containers its constructors build (regex, class at column 0).
Static (no production import): no RESULT thread_factor is relevant; printed
as 1.0 for the contract.
"""
import argparse
import ast
import os
import re
import sys

GROW = {"append", "add", "extend", "insert", "update", "setdefault", "appendleft", "extendleft"}
SHRINK = {"pop", "popleft", "popitem", "remove", "discard", "clear"}
CONTAINER_CALLS = {"list", "dict", "set", "deque", "defaultdict", "OrderedDict", "Counter"}
INIT_NAMES = {"__init__", "__post_init__"}
# Methods that run once at load: a re-assignment there bounds the stored copy,
# not the runtime growth, so it is not a guard.
LOAD_PREFIXES = ("restore", "load", "async_load", "from_", "_restore", "_load", "async_restore", "_async_load")


def _self_attr(node):
    """Return attr name when node is `self.<attr>`."""
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "self":
        return node.attr
    return None


def _is_container_ctor(v):
    if isinstance(v, (ast.List, ast.Dict, ast.Set, ast.ListComp, ast.DictComp, ast.SetComp)):
        return True, False
    if isinstance(v, ast.Call):
        f = v.func
        name = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else None)
        if name in CONTAINER_CALLS:
            bounded = name == "deque" and (len(v.args) >= 2 or any(k.arg == "maxlen" for k in v.keywords))
            return True, bounded
        if name == "field":
            for k in v.keywords:
                if k.arg == "default_factory":
                    d = k.value
                    dn = d.id if isinstance(d, ast.Name) else (d.attr if isinstance(d, ast.Attribute) else None)
                    if dn in CONTAINER_CALLS:
                        return True, False
                    if isinstance(d, ast.Lambda):
                        return _is_container_ctor(d.body)
    return False, False


TIME_HINTS = ("day", "date", "time", "stamp", "hour", "when", "iso", "now", "ts")


def _timeish(expr):
    for n in ast.walk(expr):
        name = n.id if isinstance(n, ast.Name) else (n.attr if isinstance(n, ast.Attribute) else None)
        if name and any(h in name.lower() for h in TIME_HINTS):
            return True
    return False


def _targets(t):
    if isinstance(t, (ast.Tuple, ast.List)):
        for e in t.elts:
            yield from _targets(e)
    else:
        yield t


def _parents(fn):
    par = {}
    for n in ast.walk(fn):
        for c in ast.iter_child_nodes(n):
            par[c] = n
    return par


def _value_timeish(node):
    """Whether a growth call appends a time-derived value (a dedupe cannot bound it)."""
    if isinstance(node, ast.Call):
        return any(_timeish(a) for a in node.args)
    return False


def _len_test(test, attr):
    for n in ast.walk(test):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "len" \
                and n.args and _self_attr(n.args[0]) == attr:
            return True
    return False


def _test_guarded(node, par, attr, timeish_value=False):
    """Growth under a test reading attr: a len() cap always guards; a membership
    dedupe guards only a value that is not time-derived (a day key never repeats)."""
    cur = node
    while cur in par:
        cur = par[cur]
        if isinstance(cur, (ast.If, ast.While)) and any(_self_attr(n) == attr for n in ast.walk(cur.test)):
            if _len_test(cur.test, attr) or not timeish_value:
                return True
    return False


def scan_class(cls, external_drains=frozenset()):
    containers = {}   # attr -> bounded_at_ctor
    grow = {}         # attr -> first line (unbounded growth)
    keyed = {}        # attr -> first line (key-domain bounded)
    tested = {}       # attr -> first line (growth under a test reading attr)
    shrink = set()
    # class-level annotated fields (dataclasses)
    for st in cls.body:
        if isinstance(st, ast.AnnAssign) and isinstance(st.target, ast.Name) and st.value is not None:
            ok, b = _is_container_ctor(st.value)
            if ok:
                containers[st.target.id] = b
    for fn in [n for n in cls.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]:
        in_init = fn.name in INIT_NAMES or fn.name.startswith(LOAD_PREFIXES)
        par = _parents(fn)

        def g(a, line, node, key=None):
            if key is not None and not _timeish(key):
                keyed.setdefault(a, line)
            elif _test_guarded(node, par, a, timeish_value=_value_timeish(node)):
                tested.setdefault(a, line)
            else:
                grow.setdefault(a, line)
        for node in ast.walk(fn):
            if isinstance(node, (ast.Assign, ast.AnnAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                targets = [x for t in targets for x in _targets(t)]
                for t in targets:
                    a = _self_attr(t)
                    if a is not None and node.value is not None:
                        ok, b = _is_container_ctor(node.value)
                        if in_init and ok:
                            containers[a] = containers.get(a, False) or b
                        elif not in_init:
                            shrink.add(a)  # re-assignment outside init: a reset/bound
                    if isinstance(t, ast.Subscript):
                        a = _self_attr(t.value)
                        if a is not None:
                            if isinstance(t.slice, ast.Slice):
                                shrink.add(a)
                            else:
                                g(a, node.lineno, node, key=t.slice)
            elif isinstance(node, ast.AugAssign):
                a = _self_attr(node.target)
                if a is not None:
                    if isinstance(node.op, (ast.Add, ast.BitOr)):
                        g(a, node.lineno, node)
                    else:
                        shrink.add(a)
            elif isinstance(node, ast.Delete):
                for t in node.targets:
                    if isinstance(t, ast.Subscript):
                        a = _self_attr(t.value)
                        if a is not None:
                            shrink.add(a)
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                a = _self_attr(node.func.value)
                if a is not None:
                    if node.func.attr in ("setdefault", "update"):
                        key = node.args[0] if node.args and node.func.attr == "setdefault" else None
                        if node.func.attr == "update":
                            key = node.args[0] if node.args else ast.Constant(None)
                        g(a, node.lineno, node, key=key)
                    elif node.func.attr in GROW:
                        g(a, node.lineno, node)
                    elif node.func.attr in SHRINK:
                        shrink.add(a)
    out = []
    for a in sorted(set(grow) | set(keyed) | set(tested)):
        if a not in containers:
            continue
        if a in grow:
            line = grow[a]
            if containers[a]:
                status = "guarded(maxlen)"
            elif a in shrink:
                status = "guarded(shrink)"
            elif a in external_drains:
                status = "guarded(drained)"
            else:
                status = "instance"
        elif a in tested:
            line, status = tested[a], "guarded(test)"
        else:
            line, status = keyed[a], "guarded(keyed)"
        out.append((line, a, status))
    return sorted(out)


def _escapes(fn, name):
    """Whether local `name` leaves the function: returned, yielded, stored into an
    attribute/subscript/container, passed to a method of another object
    (`x.append(b)`, `obj.keep(b)`), or captured by a nested function/lambda.
    A plain module-function argument (`_helper(b)`) does not escape."""
    for inner in ast.walk(fn):
        if inner is not fn and isinstance(inner, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            if any(isinstance(n, ast.Name) and n.id == name for n in ast.walk(inner)):
                return True
    for node in ast.walk(fn):
        vals = []
        if isinstance(node, (ast.Return, ast.Yield, ast.YieldFrom)) and node.value is not None:
            vals.append(node.value)
        elif isinstance(node, ast.Assign) and any(not isinstance(t, ast.Name) for t in node.targets):
            vals.append(node.value)
        elif isinstance(node, ast.Call) and not isinstance(node.func, ast.Name):
            vals.extend(node.args)
            vals.extend(k.value for k in node.keywords)
        elif isinstance(node, (ast.List, ast.Tuple, ast.Set, ast.Dict)):
            vals.extend(getattr(node, "elts", None) or list(getattr(node, "values", [])))
        for v in vals:
            if isinstance(v, ast.Name) and v.id == name:
                return True
            if isinstance(v, ast.Starred) and isinstance(v.value, ast.Name) and v.value.id == name:
                return True
    return False


def local_only_classes(trees):
    """Classes every instantiation of which binds a plain local inside a function
    that never lets it escape: a per-call builder, whose containers die with the
    call (not applicable)."""
    ok_sites, calls = {}, {}
    for tree in trees:
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                calls[node.func.id] = calls.get(node.func.id, 0) + 1
        for fn in [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]:
            for node in fn.body and ast.walk(fn):
                if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call) \
                        and isinstance(node.value.func, ast.Name) and len(node.targets) == 1 \
                        and isinstance(node.targets[0], ast.Name) \
                        and not _escapes(fn, node.targets[0].id):
                    ok_sites[node.value.func.id] = ok_sites.get(node.value.func.id, 0) + 1
    # nested functions walk a site twice; a class is local only when every call is such a site
    return {n for n, k in ok_sites.items() if k >= calls.get(n, 0) > 0}


def external_drains(trees):
    names = set()
    for tree in trees:
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    for x in _targets(t):
                        if isinstance(x, ast.Attribute) and _self_attr(x) is None:
                            names.add(x.attr)
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) \
                    and node.func.attr in SHRINK and isinstance(node.func.value, ast.Attribute) \
                    and _self_attr(node.func.value) is None:
                names.add(node.func.value.attr)
    return names


JS_CTOR = re.compile(r"this\.(\w+)\s*=\s*(new (?:Map|Set)\(\)|\[\]|\{\})\s*;")
JS_GROW = re.compile(r"this\.(\w+)\.(?:push|add|set|unshift)\(")
JS_KEYED = re.compile(r"this\.(\w+)\[([^\]]+)\]\s*=[^=]")
JS_SHRINK = re.compile(r"this\.(\w+)\.(?:delete|clear|splice|shift|pop)\(|this\.(\w+)\.length\s*=[^=]|delete this\.(\w+)\[")
JS_REASSIGN = re.compile(r"this\.(\w+)\s*=[^=]")


def scan_js(path, rel):
    """The card's classes (`class X {` at column 0 to the next `}` at column 0):
    the same property over `this.<attr>` containers built in the constructor."""
    lines = open(path, encoding="utf-8").read().split("\n")
    out, i = [], 0
    while i < len(lines):
        m = re.match(r"class (\w+)", lines[i])
        if not m:
            i += 1
            continue
        start, name = i, m.group(1)
        j = i + 1
        while j < len(lines) and not lines[j].startswith("}"):
            j += 1
        body = list(enumerate(lines[start:j + 1], start + 1))
        containers, grow, keyed, shrink = set(), {}, {}, set()
        in_ctor = False
        for ln, text in body:
            if re.match(r"\s{2}constructor\(", text):
                in_ctor = True
            elif in_ctor and re.match(r"\s{2}\}", text):
                in_ctor = False
            code = text.split("//")[0]
            if in_ctor:
                for cm in JS_CTOR.finditer(code):
                    containers.add(cm.group(1))
                continue
            for gm in JS_GROW.finditer(code):
                grow.setdefault(gm.group(1), ln)
            for km in JS_KEYED.finditer(code):
                key = km.group(2).lower()
                (grow if any(h in key for h in TIME_HINTS) else keyed).setdefault(km.group(1), ln)
            for sm in JS_SHRINK.finditer(code):
                shrink.add(next(g for g in sm.groups() if g))
            for rm in JS_REASSIGN.finditer(code):
                shrink.add(rm.group(1))
        for a in sorted(set(grow) | set(keyed)):
            if a not in containers:
                continue
            if a in grow:
                out.append((grow[a], f"{name}.{a}", "guarded(shrink)" if a in shrink else "instance"))
            else:
                out.append((keyed[a], f"{name}.{a}", "guarded(keyed)"))
        out.sort()
        i = j + 1
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    args = ap.parse_args()
    root = os.path.join(args.repo, "custom_components")
    seams = inst = 0
    parsed = []
    for dp, _dn, fns in sorted(os.walk(root)):
        for fn in sorted(fns):
            if not fn.endswith(".py"):
                continue
            p = os.path.join(dp, fn)
            rel = os.path.relpath(p, args.repo)
            try:
                parsed.append((rel, ast.parse(open(p, encoding="utf-8").read(), p)))
            except SyntaxError as e:
                print(f"PARSE-ERROR {rel}: {e}", file=sys.stderr)
    drains = external_drains([t for _r, t in parsed])
    local = local_only_classes([t for _r, t in parsed])
    for rel, tree in parsed:
        for cls in [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]:
            if cls.name in local:
                for line, a, _status in scan_class(cls, drains):
                    print(f"NA {rel}:{line} {cls.name}.{a} not-applicable(local-lifetime)")
                continue
            for line, a, status in scan_class(cls, drains):
                seams += 1
                inst += status == "instance"
                print(f"SEAM {rel}:{line} {cls.name}.{a} {status}")
    for dp, _dn, fns in sorted(os.walk(root)):
        for fn in sorted(fns):
            if fn.endswith(".js"):
                p = os.path.join(dp, fn)
                rel = os.path.relpath(p, args.repo)
                for line, label, status in scan_js(p, rel):
                    seams += 1
                    inst += status == "instance"
                    print(f"SEAM {rel}:{line} {label} {status}")
    print("RESULT thread_factor=1.0")
    print(f"RESULT seams={seams} instances={inst}")


if __name__ == "__main__":
    main()
