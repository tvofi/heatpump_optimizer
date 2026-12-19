#!/usr/bin/env python3
"""D14 R12 detector, class N-untranslated-splice.

Property: a localized message the integration owns is wholly in the viewer's
language: no translation placeholder (Python) or card L()/localize argument
(JS) is fed text the integration does not translate -- an exception's str()/
repr()/message, a backend result's free-text `error` field, or an English
prose literal.

Seams (Python, AST, custom_components/heatpump_optimizer/**/*.py):
  every value of a dict literal passed as translation_placeholders= or
  placeholders= (or bound to a local name that is), every dict literal
  returned by a function whose name contains "placeholder", and every
  non-literal value expression passed there (`opaque`, its origin is outside
  this rule).
Seams (JS, the card www/*.js): every property value of an object literal that
  is the second argument of L(...) or hass.localize(...).
instance = the value (after resolving same-function local assignments, depth 4)
  contains: an except-bound exception name (bare, str()/repr()/f-string, or an
  attribute other than a structured one: placeholders/values/code/key/
  translation_key/kind/status); str(self)/repr(self) inside an exception
  class; a str literal of >= 3 English words. JS: `.message`, String(err|e|
  error), `${err}`, a bare `err`/`e`/`error` identifier, or `.error` of a
  backend result -- unless wrapped by serviceFailureText(...) (the card's
  localize-first helper).
marked   = an instance-shaped value whose placeholder name appears in every
  sv/de template only right after "teknisk detalj:"/"technisches Detail:"
  (a deliberately labelled raw technical detail, #3798), counted apart.
guarded  = none of the above (owned values: ids, numbers, entity ids, keys).
  Also seams: every keyword at a call of a package function that forwards
  its **kwargs as translation_placeholders (e.g. _raise_update_failed).
Count key: the expression's AST/source shape.
Run (from a tree root):
  python3 <abs>/detect.py --repo <tree>
"""
import ast
import os
import re
import sys

args = sys.argv[1:]
REPO = os.path.abspath(args[args.index("--repo") + 1] if "--repo" in args else ".")
BASE = os.path.join(REPO, "custom_components", "heatpump_optimizer")
SAFE_ATTRS = {"placeholders", "values", "code", "key", "translation_key", "kind", "status",
              "price_placeholders", "price_suffix", "translation_placeholders", "field", "entity_id"}
EXC_BASES = {"Exception", "BaseException", "ValueError", "RuntimeError", "TypeError", "HomeAssistantError",
             "ServiceValidationError", "OSError", "LookupError", "KeyError"}
ENGLISH = re.compile(r"[A-Za-z]{2,} [A-Za-z]{2,} [A-Za-z]{2,}")

rows = []
FORWARDERS = {}   # function name -> set of its own named params (not placeholders)
MARKED = set()    # placeholder names that every sv/de template shows after a technical-detail marker


def load_marked():
    import json
    occ, marked = {}, {}
    rx = re.compile(r"\{(\w+)\}")
    mk = re.compile(r"(teknisk detalj|technisches Detail):?\s*\(?$", re.I)
    for lang in ("sv", "de"):
        fp = os.path.join(BASE, "translations", f"{lang}.json")
        if not os.path.exists(fp):
            continue

        def walk(o):
            if isinstance(o, dict):
                for v in o.values():
                    yield from walk(v)
            elif isinstance(o, str):
                yield o
        for t in walk(json.load(open(fp, encoding="utf-8"))):
            for m in rx.finditer(t):
                k = m.group(1)
                occ[k] = occ.get(k, 0) + 1
                if mk.search(t[:m.start()]):
                    marked[k] = marked.get(k, 0) + 1
    MARKED.update(k for k in occ if marked.get(k) == occ[k])


def find_forwarders(tree):
    for fn in ast.walk(tree):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) and fn.args.kwarg:
            kw = fn.args.kwarg.arg
            for n in ast.walk(fn):
                if isinstance(n, ast.keyword) and n.arg in ("translation_placeholders", "placeholders") \
                        and isinstance(n.value, ast.Name) and n.value.id == kw:
                    FORWARDERS[fn.name] = {a.arg for a in fn.args.args + fn.args.kwonlyargs}


def handler_names(fn):
    out = {a.arg for a in fn.args.args + fn.args.kwonlyargs if a.annotation is not None and any(
        t in EXC_BASES or t.endswith("Error") or t.endswith("Exception")
        for t in re.findall(r"\w+", ast.unparse(a.annotation)))}
    for n in ast.walk(fn):
        if isinstance(n, ast.ExceptHandler) and n.name:
            out.add(n.name)
    return out


def assignments(fn):
    a = {}
    for n in ast.walk(fn):
        if isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Name):
                    a.setdefault(t.id, []).append(n.value)
                elif isinstance(t, ast.Tuple) and isinstance(n.value, ast.Tuple) and len(t.elts) == len(n.value.elts):
                    for tt, vv in zip(t.elts, n.value.elts):
                        if isinstance(tt, ast.Name):
                            a.setdefault(tt.id, []).append(vv)
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.value is not None:
            a.setdefault(n.target.id, []).append(n.value)
        elif isinstance(n, ast.NamedExpr):
            a.setdefault(n.target.id, []).append(n.value)
    return a


def taint(e, ctx, depth=0):
    """Return a reason string when e carries untranslated text, else None."""
    exc, asg, in_exc_class = ctx
    for n in ast.walk(e):
        if isinstance(n, ast.Name) and n.id in exc:
            par = getattr(n, "_parent", None)
            if isinstance(par, ast.Attribute) and par.attr in SAFE_ATTRS:
                continue
            return f"exception {n.id}"
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("str", "repr") and \
                n.args and isinstance(n.args[0], ast.Name) and n.args[0].id == "self" and in_exc_class:
            return "str(self) of an exception"
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and ENGLISH.search(n.value):
            par = getattr(n, "_parent", None)
            if isinstance(par, ast.Dict) and n in par.keys:
                continue
            return f"English literal {n.value[:40]!r}"
        if isinstance(n, ast.Name) and depth < 4 and n.id in asg and n.id not in exc:
            for v in asg[n.id]:
                r = taint(v, ctx, depth + 1)
                if r:
                    return f"{n.id} <- {r}"
    return None


def mark(tree):
    for n in ast.walk(tree):
        for c in ast.iter_child_nodes(n):
            c._parent = n


def verdict(key, r):
    if not r:
        return "guarded", None
    if key in MARKED:
        return "marked", f"{r}; every sv/de template shows {{{key}}} after a technical-detail marker"
    return "instance", r


def seam_dict(rel, d, ctx, where):
    for k, v in zip(d.keys, d.values):
        key = "**" if k is None else (k.value if isinstance(k, ast.Constant) else ast.unparse(k))
        v2, r = verdict(key, taint(v, ctx))
        rows.append((rel, v.lineno, f"py {where}[{key}]", v2, r or ast.unparse(v)[:50]))


def py_file(path, rel):
    tree = ast.parse(open(path, encoding="utf-8").read())
    mark(tree)
    exc_classes = {c.name for c in ast.walk(tree) if isinstance(c, ast.ClassDef)
                   and any(ast.unparse(b).split(".")[-1] in EXC_BASES or ast.unparse(b) == "str" for b in c.bases)}
    funcs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    owner = {}
    for c in ast.walk(tree):
        if isinstance(c, ast.ClassDef):
            for f in c.body:
                if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    owner[id(f)] = c.name
    done = set()
    for fn in funcs:
        ctx = (handler_names(fn), assignments(fn), owner.get(id(fn)) in exc_classes)
        for n in ast.walk(fn):
            if id(n) in done:
                continue
            if isinstance(n, ast.Call) and (n.func.id if isinstance(n.func, ast.Name) else getattr(n.func, "attr", None)) in FORWARDERS:
                own = FORWARDERS[n.func.id if isinstance(n.func, ast.Name) else n.func.attr]
                for kw in n.keywords:
                    if kw.arg in own:
                        continue
                    key = kw.arg or "**"
                    v2, r = verdict(key, taint(kw.value, ctx))
                    if kw.arg is None and not r:
                        v2 = "opaque"
                    rows.append((rel, kw.value.lineno, f"py forwarded {key}=", v2, r or ast.unparse(kw.value)[:50]))
            if isinstance(n, ast.Call):
                for kw in n.keywords:
                    if kw.arg in ("translation_placeholders", "placeholders"):
                        done.add(id(n))
                        v = kw.value
                        if isinstance(v, ast.Dict):
                            seam_dict(rel, v, ctx, kw.arg)
                        elif isinstance(v, ast.Name) and v.id in ctx[1] and any(isinstance(x, ast.Dict) for x in ctx[1][v.id]):
                            for x in ctx[1][v.id]:
                                if isinstance(x, ast.Dict):
                                    seam_dict(rel, x, ctx, f"{kw.arg}:{v.id}")
                        else:
                            r = taint(v, ctx)
                            rows.append((rel, v.lineno, f"py {kw.arg}=<expr>", "instance" if r else "opaque",
                                         r or ast.unparse(v)[:50]))
            if isinstance(n, ast.Return) and "placeholder" in fn.name and isinstance(n.value, ast.Dict):
                seam_dict(rel, n.value, ctx, f"return {fn.name}")


# ---- JS ----------------------------------------------------------------
JS_BAD = [
    (re.compile(r"\.message\b"), ".message"),
    (re.compile(r"String\(\s*(err|e|error|ex)\s*\)"), "String(err)"),
    (re.compile(r"\$\{\s*(err|e|error|ex)\s*\}"), "${err}"),
    (re.compile(r"^\s*(err|e|error|ex)\s*$"), "bare err"),
    (re.compile(r"\.error\b"), "backend .error field"),
]


def balanced(s, i):
    """s[i] is an opening bracket; return index after its match (strings skipped)."""
    pairs = {"(": ")", "{": "}", "[": "]"}
    stack = [pairs[s[i]]]
    j = i + 1
    while j < len(s) and stack:
        ch = s[j]
        if ch in "\"'`":
            q = ch
            j += 1
            while j < len(s) and s[j] != q:
                if s[j] == "\\":
                    j += 1
                j += 1
        elif ch in pairs:
            stack.append(pairs[ch])
        elif ch == stack[-1]:
            stack.pop()
        j += 1
    return j


def split_top(s):
    parts, depth, cur, j = [], 0, "", 0
    while j < len(s):
        ch = s[j]
        if ch in "\"'`":
            k = j + 1
            while k < len(s) and s[k] != ch:
                if s[k] == "\\":
                    k += 1
                k += 1
            cur += s[j:k + 1]
            j = k + 1
            continue
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
        j += 1
    if cur.strip():
        parts.append(cur)
    return parts


CALL = re.compile(r"(?<![\w.$])L\(|hass\.localize\(|\.localize\(")


def js_file(path, rel):
    s = open(path, encoding="utf-8").read()
    for m in CALL.finditer(s):
        o = m.end() - 1
        end = balanced(s, o)
        argstr = s[o + 1:end - 1]
        a = split_top(argstr)
        if len(a) < 2:
            continue
        obj = a[1].strip()
        if not obj.startswith("{"):
            continue
        line = s.count("\n", 0, m.start()) + 1
        for prop in split_top(obj[1:obj.rfind("}")] if "}" in obj else obj[1:]):
            if not prop.strip():
                continue
            if ":" in prop and not prop.strip().startswith("..."):
                k, v = prop.split(":", 1)
            else:
                k, v = prop, prop  # shorthand {err} or spread
            k, v = k.strip(), v.strip()
            why = None
            if "serviceFailureText(" not in v:
                for rx, label in JS_BAD:
                    if rx.search(v) or (label == "bare err" and rx.search(k) and k == v):
                        why = label
                        break
            rows.append((rel, line, f"js L[{k}]", "instance" if why else "guarded", why or v[:50]))


def main():
    load_marked()
    for dp, dn, fn in os.walk(BASE):
        dn[:] = sorted(d for d in dn if d not in ("translations", "__pycache__"))
        for f in sorted(fn):
            if f.endswith(".py"):
                find_forwarders(ast.parse(open(os.path.join(dp, f), encoding="utf-8").read()))
    for dp, dn, fn in os.walk(BASE):
        dn[:] = sorted(d for d in dn if d not in ("translations", "__pycache__"))
        for f in sorted(fn):
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, REPO)
            if f.endswith(".py"):
                py_file(p, rel)
            elif f.endswith(".js"):
                js_file(p, rel)
    rows.sort()
    for rel, ln, kind, v, why in rows:
        print(f"{v:8} {rel}:{ln}  {kind}  ({why})")
    inst = sum(r[3] == "instance" for r in rows)
    op = sum(r[3] == "opaque" for r in rows)
    mk = sum(r[3] == "marked" for r in rows)
    print(f"RESULT guarded={len(rows) - inst - op - mk} marked={mk} opaque={op}")
    print(f"RESULT seams={len(rows)} instances={inst}")


if __name__ == "__main__":
    main()
