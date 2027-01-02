#!/usr/bin/env python3
"""Enumerator for class N-uncleared-issue (round 11, D14 steps 3-4).

Lists every repair issue the package raises and, per issue id, its clear
sites. A seam is an issue id that is
  - persistent (is_persistent=True / persistent=True): it survives a restart,
    so its clear must be reachable from a fresh process (the seam_rule of
    D1-s1-01), or
  - raised with no clear site at all, or
  - persistent, with every clear behind a test of state a fresh process starts
    empty (``restart_gated``).
Ids raised through ``ConfigNotices.report`` are folded into one ``$issue_id`` entry.
Usage: n_uncleared_issue.py [PKG_DIR] [--json] | --null | --perturb | --perturb-modules | --controls
"""
from __future__ import annotations
import ast, json, sys
from pathlib import Path

RAISE = {"async_create_issue", "create_issue", "_create_issue"}
CLEAR = {"async_delete_issue", "clear_issue"}


def _name(f):
    return f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)


def _const_map(trees):
    m = {}
    bare = {}
    conflicts = set()
    for p, t in trees.items():
        stem = p.stem
        for n in t.body:
            if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str):
                targets = [tg for tg in n.targets if isinstance(tg, ast.Name)]
            elif (isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name)
                  and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str)):
                targets = [n.target]
            else:
                continue
            val = n.value.value
            for tg in targets:
                m[f"{stem}.{tg.id}"] = val
                if tg.id in bare and bare[tg.id] != val:
                    conflicts.add(tg.id)
                else:
                    bare[tg.id] = val
    for k, v in bare.items():
        if k not in conflicts:
            m[k] = v
    return m


def _iid(node, consts, mod=None):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Name):
        return consts.get(f"{mod}.{node.id}", consts.get(node.id, "$" + node.id))  # its own module's first
    if isinstance(node, ast.Attribute):
        if isinstance(node.value, ast.Name):
            qual = f"{node.value.id}.{node.attr}"
            if qual in consts:
                return consts[qual]
        if node.attr in consts:
            return consts[node.attr]
        return "?" + ast.unparse(node)
    if isinstance(node, ast.JoinedStr):
        return "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in node.values)
    return "?" + ast.unparse(node)


def _module_globals(tree):
    g = set()
    for n in tree.body:
        if isinstance(n, (ast.Assign, ast.AnnAssign)):
            for tg in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                if isinstance(tg, ast.Name):
                    g.add(tg.id)
    return g


def _fresh_attrs(trees):
    """Attributes an ``__init__`` or ``_init*`` initialiser sets to a literal 0/None/False/empty: in-memory state a restart resets."""
    out = set()
    for t in trees.values():
        for f in ast.walk(t):
            if isinstance(f, ast.FunctionDef) and (f.name == "__init__" or f.name.startswith("_init")):
                for a in ast.walk(f):
                    tg = a.targets[0] if isinstance(a, ast.Assign) else (a.target if isinstance(a, ast.AnnAssign) else None)
                    v = getattr(a, "value", None)
                    if isinstance(tg, ast.Attribute) and (
                        (isinstance(v, ast.Constant) and not v.value)
                        or (isinstance(v, (ast.Dict, ast.List, ast.Set)) and not getattr(v, "keys", getattr(v, "elts", [1])))
                    ):
                        out.add(tg.attr)
    return out


FRESH: set = set()


def _enclosing_ifs(func, call):
    hits = []
    for st in ast.walk(func):
        if isinstance(st, ast.If) and any(n is call for b in st.body for n in ast.walk(b)):
            hits.append(st)
    return hits


def _restart_gated(func, call, globs):
    """The clear sits behind a test of state a fresh process starts empty:
    an `if <module global>: return` before it, or an enclosing `if` on an
    attribute ``__init__`` sets to 0/None/False/empty."""
    if func is None:
        return False
    for st in _enclosing_ifs(func, call):
        if {x.attr for x in ast.walk(st.test) if isinstance(x, ast.Attribute)} & FRESH:
            return True
    for st in ast.walk(func):
        if isinstance(st, ast.If) and st.lineno < call.lineno and any(isinstance(b, ast.Return) for b in st.body):
            names = {x.id for x in ast.walk(st.test) if isinstance(x, ast.Name)}
            # Adds locals bound from a global (cause = G.pop(..)); `names & globs` below ignores
            # them.
            for a in ast.walk(func):
                if isinstance(a, ast.Assign) and a.lineno < st.lineno:
                    src = {x.id for x in ast.walk(a.value) if isinstance(x, ast.Name)}
                    if src & globs:
                        names |= {t.id for t in a.targets if isinstance(t, ast.Name)}
            if names & globs:
                return True
    return False


def enumerate_pkg(pkg: Path):
    trees = {p: ast.parse(p.read_text(), str(p)) for p in sorted(pkg.rglob("*.py"))}
    consts = _const_map(trees)
    FRESH.clear(); FRESH.update(_fresh_attrs(trees))
    issues: dict[str, dict] = {}
    for p, t in trees.items():
        if p.name == "issues.py":
            # the writer itself; its literal raises are note_price_outage and note_shortened
            pass
        globs = _module_globals(t)
        parents = {}
        for f in ast.walk(t):
            if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for c in ast.walk(f):
                    parents.setdefault(id(c), f) if False else None
                    if isinstance(c, ast.Call):
                        parents[id(c)] = f  # innermost wins (walk is outer-first)
        for c in ast.walk(t):
            if not isinstance(c, ast.Call):
                continue
            nm = _name(c.func)
            func = parents.get(id(c))
            fname = func.name if func else "<module>"
            if nm in RAISE or nm in CLEAR:
                # (hass, domain, id) or (hass, id)
                args = c.args
                if nm in ("clear_issue",):
                    idn = args[1] if len(args) > 1 else None
                else:
                    idn = args[2] if len(args) > 2 else None
                if idn is None or (p.name == "issues.py" and fname in ("create_issue", "clear_issue")):
                    continue
                iid = _iid(idn, consts, p.stem)
                e = issues.setdefault(iid, {"raises": [], "clears": [], "persistent": False})
                site = f"{p.name}:{c.lineno}:{fname}"
                if nm in RAISE:
                    e["raises"].append(site)
                    if any(k.arg == "is_persistent" and isinstance(k.value, ast.Constant) and k.value.value for k in c.keywords):
                        e["persistent"] = True
                else:
                    e["clears"].append({"site": site, "restart_gated": _restart_gated(func, c, globs)})
            elif nm == "set_issue" and len(c.args) >= 3:
                iid = _iid(c.args[1], consts, p.stem)
                e = issues.setdefault(iid, {"raises": [], "clears": [], "persistent": False})
                site = f"{p.name}:{c.lineno}:{fname}"
                rv = c.args[2]
                if not (isinstance(rv, ast.Constant) and not rv.value):
                    e["raises"].append(site)
                if not (isinstance(rv, ast.Constant) and rv.value):
                    e["clears"].append({"site": site, "restart_gated": _restart_gated(func, c, globs)})
                if any(k.arg == "persistent" and not (isinstance(k.value, ast.Constant) and not k.value.value) for k in c.keywords):
                    e["persistent"] = True
            elif nm == "note_price_outage":
                e = issues.setdefault("price_feed_stale", {"raises": [], "clears": [], "persistent": False})
                e["raises"].append(f"{p.name}:{c.lineno}:{fname}")
    seams = []
    for iid, e in sorted(issues.items()):
        if not e["raises"]:
            continue
        reasons = []
        if e["persistent"]:
            reasons.append("persistent")
        if not e["clears"]:
            reasons.append("no_clear")
        elif e["persistent"] and all(x["restart_gated"] for x in e["clears"]):
            reasons.append("restart_gated")
        if reasons:
            seams.append({"issue_id": iid, "reasons": reasons, **e})
    return issues, seams


# A clean fixture: one issue raised on a failure and cleared on the recovery path, ungated.
CLEAN = ("from homeassistant.helpers import issue_registry as ir\nDOMAIN = \"x\"\n"
         "def check(hass, bad):\n    if bad:\n        ir.async_create_issue(hass, DOMAIN, \"thing_bad\", is_fixable=False)\n"
         "    else:\n        ir.async_delete_issue(hass, DOMAIN, \"thing_bad\")\n")
# One planted instance: an issue raised with no clear site anywhere.
PLANT = ("\n\ndef _planted_issue(hass):\n"
         "    ir.async_create_issue(hass, DOMAIN, \"planted_uncleared\", is_fixable=False)\n")


# One constant name in two modules, two issue ids: the one a.py clears is not the one b.py leaves raised.
MODULES = {"a.py": CLEAN.replace("def check", 'ISSUE = "a_bad"\n\n\ndef check').replace('"thing_bad"', "ISSUE"),
           "b.py": ("from homeassistant.helpers import issue_registry as ir\nDOMAIN = \"x\"\nISSUE = \"b_bad\"\n"
                    "def warn(hass):\n    ir.async_create_issue(hass, DOMAIN, ISSUE, is_fixable=False)\n")}


def scratch_pkg(perturb, modules=False):
    """The clean fixture (--null), MODULES (--perturb-modules), or a copy of the package with PLANT appended to coordinator.py."""
    import shutil
    import tempfile
    d = Path(tempfile.mkdtemp(prefix="uncleared-")) / "pkg"
    if perturb:
        shutil.copytree("custom_components/heatpump_optimizer", d, ignore=shutil.ignore_patterns("__pycache__", "www"))
        with open(d / "coordinator.py", "a", encoding="utf-8") as fh:
            fh.write(PLANT)
    else:
        d.mkdir()
        for name, text in (MODULES if modules else {"a.py": CLEAN}).items():
            (d / name).write_text(text)
    return d


if __name__ == "__main__":
    if "--controls" in sys.argv:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import ratchet
        sys.exit(ratchet.main(["--controls", "N-uncleared-issue"]))
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if {"--null", "--perturb", "--perturb-modules"} & set(sys.argv):
        pkg = scratch_pkg("--perturb" in sys.argv, "--perturb-modules" in sys.argv)
    else:
        pkg = Path(a[0] if a else "custom_components/heatpump_optimizer")
    issues, seams = enumerate_pkg(pkg)
    if "--json" in sys.argv:
        print(json.dumps({"issues": issues, "seams": seams}, indent=1))
    else:
        for s in seams:
            print(f"SEAM {s['issue_id']} {','.join(s['reasons'])} raises={s['raises']} clears={[c['site']+('!gated' if c['restart_gated'] else '') for c in s['clears']]}")
        print(f"issues_raised={sum(1 for e in issues.values() if e['raises'])} seams={len(seams)} restart_gated={sum('restart_gated' in s['reasons'] for s in seams)}")
