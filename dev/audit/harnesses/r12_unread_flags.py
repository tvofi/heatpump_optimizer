#!/usr/bin/env python3
"""Options a tracked tool parses or documents and that have no effect: the class of D5-k2-28 (#4380).

    python3 -I dev/audit/harnesses/r12_unread_flags.py <sha> [PATH...]   # from the repository root

Metric: `RESULT open=<n> known=<n>`, the rows read at <sha> (a commit or tree; default HEAD) that
KNOWN does not name, and the rows it does. KNOWN is keyed on file and option; an entry that matches
no row in a scanned file prints STALE KNOWN.

Python: each add_argument option whose destination is never read off a namespace name (a parse_args
target, or a parameter such a name is passed to in the same file). UNREAD = no such read; vars(ns), a
namespace handed to another module, and getattr with a constant are followed or listed as ESCAPES.
CHOICE = unread by design: one arm of a mutually exclusive group whose other arm is read, a required
switch (an acknowledgement), or a positional with one choice.
UNPARSED = an option on the file's own usage line that no code outside comments and docstring names.
Shell: `--x) VAR=...` arms, and JS `flag('--x')`-style constants, whose variable occurs once.
The SCANNED line counts what was read, so an empty result is told from a scan that read nothing.
Not seen: an option read and then ignored further on, and a namespace handed to another file.
"""
import ast, contextlib, io, multiprocessing, re, subprocess, sys
REV = sys.argv[1] if len(sys.argv) > 1 else "HEAD"
ONLY = tuple(sys.argv[2:]) or ("",)               # path prefixes, for a control on one file
ROOTS = ("tools/", "dev/audit/", "tests/", ".claude/", ".githooks/", ".github/")
def git(*a): return subprocess.run(("git",) + a, capture_output=True, text=True, errors="replace", check=True).stdout
files = [f for f in git("ls-tree", "-r", "--name-only", REV).split("\n")
         if f.startswith(ROOTS) and f.startswith(ONLY) and not f.startswith("dev/audit/rounds/")   # a round's evidence, not run again
         and f.endswith((".py", ".sh", ".mjs", ".js"))]
n = {"told": 0, "py": 0, "options": 0, "sh": 0, "js": 0}
# Rows that are not defects, each with the reason: (file, option) -> why.
ARM = "the required switch, or the arm of an exclusive group whose other arm is read"
LOOP = "added in a loop, as f'--{name}'"
PASS = "the arguments are handed on to another program"
SEAT, H = "tools/audit/seat/", "dev/audit/harnesses/"
KNOWN = {
    **{(H + "drain_admission_probe.py", f): PASS for f in ("--drain", "--jobs", "--max", "--scope", "--seed")},
    **{(H + "r10_fly_raise_reviewable.py", f): PASS for f in ("--pr", "--repo")},
    (H + "r11_kernel_step_agree.py", "--only"): PASS,
    (H + "mode_legs.py", "--synthetic"): ARM,
    (H + "r10_sweep_token_actor.py", "mode"): ARM,
    (H + "r10_tick_selftest_checkout.sh", "--self-test"): "Python in a here-document that quotes shell text",
    ("tools/audit/classes/ratchet.py", "--class"): "main takes the bare ids after any -- word",
    **{(SEAT + "gantt_drift.py", f"--{f}"): LOOP
       for f in ("acks", "baseline", "fired", "now", "out", "plan", "prs", "refs", "roster")},
    **{(SEAT + "token_ledger.py", f"--{f}"): LOOP for f in ("dimension", "group", "model", "role", "seat")},
    (SEAT + "roster_queue.py", "--report"): LOOP,
    **{("tools/pr/cancel_superseded.py", f): LOOP for f in ("--branch", "--sender")},
    **{("tools/site/build_docs.mjs", f): "every --name value pair is taken"
       for f in ("--mermaid", "--out", "--root", "--tree")},
    (SEAT + "ci_probe.py", "--approve"): ARM,
    (SEAT + "prune_refs.py", "--dry-run"): ARM,
    (SEAT + "scorecard.py", "cmd"): ARM,
    (SEAT + "sweep_driver.py", "--nochain"): ARM,
    ("tools/ci/ruleset_cutover.py", "--apply"): ARM,
    ("tools/ci/gate.py", "--base"): "kept by decision: ci.yml passes it and tests/entities.py pins the call",
}
def terminal(c):                                  # the called name of a Call
    return c.func.attr if isinstance(c.func, ast.Attribute) else getattr(c.func, "id", "")
def python(f, t):
    tree = ast.parse(t); scope = {}                # node -> its innermost function (None: module)
    def mark(node, d):
        for x in ast.iter_child_nodes(node):
            scope[x] = d; mark(x, x if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)) else d)
    mark(tree, None)
    nodes = list(scope); calls = [c for c in nodes if isinstance(c, ast.Call)]
    defs = {d.name: d for d in nodes if isinstance(d, (ast.FunctionDef, ast.AsyncFunctionDef))}
    assigns = [a for a in nodes if isinstance(a, ast.Assign)]
    group = {}                                     # mutually exclusive group name (by scope) -> its destinations
    mutex = {(scope[a], x.id) for a in assigns if isinstance(a.value, ast.Call) and terminal(a.value) == "add_mutually_exclusive_group"
             for x in a.targets if isinstance(x, ast.Name)}
    opts = []
    for c in calls:
        if terminal(c) != "add_argument" or not isinstance(c.func, ast.Attribute): continue
        names = [a.value for a in c.args if isinstance(a, ast.Constant) and isinstance(a.value, str)]
        kw = {k.arg: k.value for k in c.keywords}; act = getattr(kw.get("action"), "value", None)
        if not names or act in ("help", "version"): continue
        long = next((x for x in names if x.startswith("--")), names[0])
        dest = kw["dest"].value if isinstance(kw.get("dest"), ast.Constant) else long.lstrip("-").replace("-", "_")
        g = (scope[c], getattr(c.func.value, "id", None)); g = g if g in mutex else None
        if g: group.setdefault(g, []).append(dest)
        choice = "choices" in kw and not long.startswith("-") and len(getattr(kw["choices"], "elts", "..")) == 1
        ack = act == "store_true" and getattr(kw.get("required"), "value", False) is True
        opts.append((c.lineno, long, dest, g, choice or ack))
    if not opts: return
    n["py"] += 1; n["options"] += len(opts)
    ns = set(); esc = set()                        # ns: (function, name) pairs that hold a parsed namespace
    returns = set()                                # functions that return one
    slots = set()                                  # attributes that store one (self.a = a)
    called = {id(c.func) for c in calls}
    values = {x.id for x in nodes if isinstance(x, ast.Name) and id(x) not in called}   # functions used as values
    classes = {k.name: next((d for d in k.body if isinstance(d, ast.FunctionDef) and d.name == "__init__"), None)
               for k in nodes if isinstance(k, ast.ClassDef)}
    def holds(v):
        if isinstance(v, ast.Attribute): return v.attr in slots
        if isinstance(v, ast.Name):
            d = scope.get(v)
            while d is not None and (d, v.id) not in ns: d = scope.get(d)   # a closure reads the enclosing name
            return (d, v.id) in ns
        return isinstance(v, ast.Call) and (terminal(v) in ("parse_args", "parse_known_args", "parse_intermixed_args") or terminal(v) in returns)
    while True:
        size = len(ns) + len(returns) + len(slots)
        for a in assigns:
            pairs = [(x, a.value) for x in a.targets]
            for x, v in list(pairs):
                if isinstance(x, ast.Tuple): pairs += zip(x.elts, v.elts) if isinstance(v, ast.Tuple) else [(x.elts[0], v)]
            slots |= {x.attr for x, v in pairs if isinstance(x, ast.Attribute) and holds(v)}
            ns |= {(scope[a], x.id) for x, v in pairs if isinstance(x, ast.Name) and holds(v)}
        for r in nodes:
            if isinstance(r, ast.Return) and r.value is not None and holds(r.value.elts[0] if isinstance(r.value, ast.Tuple) and r.value.elts else r.value): returns.add(getattr(scope[r], "name", ""))
        for c in calls:
            for i, a in [*enumerate(c.args), *((k.arg, k.value) for k in c.keywords)]:
                if not holds(a): continue
                d = classes.get(terminal(c)) or defs.get(terminal(c))
                if d is None and (terminal(c) in ("", "func", "fn", "run", "handler") or not isinstance(c.func, ast.Attribute)):
                    # a dispatch table or a stored handler: every function used as a value may be the callee
                    ns |= {(h, h.args.args[i].arg) for h in defs.values() if h.name in values and isinstance(i, int) and i < len(h.args.args)}; continue
                if d is None: esc.add(terminal(c)); continue
                names = [x.arg for x in d.args.posonlyargs + d.args.args + d.args.kwonlyargs]
                if isinstance(i, str): ns |= {(d, i)}
                elif i + (names[:1] == ["self"]) < len(names): ns.add((d, names[i + (names[:1] == ["self"])]))
        if any(terminal(c) == "set_defaults" for c in calls):   # a sub-command's handler gets the namespace first
            for c in calls:
                for k in c.keywords if terminal(c) == "set_defaults" else ():
                    d = k.value if isinstance(k.value, ast.Lambda) else defs.get(getattr(k.value, "id", None))
                    if d is not None and d.args.args: ns.add((d, d.args.args[0].arg))
        if len(ns) + len(returns) + len(slots) == size: break
    esc -= {"print", "getattr", "hasattr", "setattr", "func", "fn"}
    read = {x.attr for x in nodes if isinstance(x, ast.Attribute) and isinstance(x.ctx, ast.Load) and holds(x.value)}
    read |= {c.args[1].value for c in calls if terminal(c) in ("getattr", "hasattr") and len(c.args) > 1 and isinstance(c.args[1], ast.Constant)}
    for line, flag, dest, g, ack in opts:
        if dest in read: continue
        kind = "CHOICE" if ack or g and any(d in read for d in group[g]) else "UNREAD"
        print(f"{kind} {f}:{line} {flag}" + (f" (namespace also passed to {sorted(esc)})" if esc else ""))
def usage(f, t):
    """Options on the file's own usage lines (with their continuations) that its code never names."""
    base = re.escape(f.rsplit("/", 1)[1]); told = set(); more = False
    if f.endswith(".py"):
        try: doc = ast.get_docstring(ast.parse(t)) or ""
        except SyntaxError: return
        code = t.replace(doc, "", 1) if doc in t else t.split('"""', 2)[-1]
        head = doc; code = "\n".join(l for l in code.split("\n") if not l.lstrip().startswith("#"))
    else:
        mark = "#" if f.endswith(".sh") else ("//", "*", "/*")
        head = "\n".join(l for l in t.split("\n") if l.lstrip().startswith(mark))
        code = "\n".join(l for l in t.split("\n") if not l.lstrip().startswith(mark))
    for l in head.split("\n"):
        own = re.search(r"(?:python3|node|bash|sh)\s[^`]*?" + base + r"\s(.*)", l)
        if own or more:
            body = (own[1] if own else l).split("  #")[0]
            told |= set(re.findall(r"(?<![\w-])--[a-z][a-z0-9-]*[a-z0-9]", body))
            more = l.rstrip().endswith("\\")
    for flag in sorted(told):
        n["told"] += 1
        if not re.search(re.escape(flag) + r"(?![\w-])", code): print(f"UNPARSED {f} {flag}")
def shell(f, t):
    n["sh"] += 1
    for i, l in enumerate(t.split("\n"), 1):
        for flag, var in re.findall(r"(--[a-z][a-z-]*)(?:=\*)?\)\s*([A-Za-z_]\w*)=", l):
            if not re.search(r"\$\{?[!#]?" + var + r"\b|\(\(.*\b" + var + r"\b", t): print(f"UNREAD {f}:{i} {flag} (${var})")
def js(f, t):
    n["js"] += 1
    for i, l in enumerate(t.split("\n"), 1):
        m = re.search(r"(?:const|let|var)\s+(\w+)\s*=.*['\"](--[a-z][a-z-]*)", l)
        if m and len(re.findall(r"\b" + re.escape(m[1]) + r"\b", t)) == 1: print(f"UNREAD {f}:{i} {m[2]} ({m[1]})")
def blobs(names):                                 # one batch read; a process a file took 24 s
    p = subprocess.run(["git", "cat-file", "--batch"], input="".join(f"{REV}:{f}\n" for f in names).encode(), capture_output=True, check=True).stdout
    i = 0
    for f in names:
        j = p.index(b"\n", i); size = int(p[i:j].split()[2]); yield f, p[j + 1:j + 1 + size].decode("utf-8", "replace"); i = j + 2 + size
def one(job):                                     # one file in a worker: its lines and its counts
    f, t = job; out = io.StringIO()
    n.update(dict.fromkeys(n, 0))
    with contextlib.redirect_stdout(out):
        usage(f, t)
        if f.endswith(".py"):
            if "add_argument" in t: python(f, t)
        elif f.endswith(".sh"): shell(f, t)
        else: js(f, t)
    return out.getvalue(), dict(n)
if __name__ == "__main__":
    total = dict.fromkeys(n, 0); seen = set(); opened = known = 0
    with multiprocessing.Pool() as pool:
        for text, k in pool.imap(one, blobs(files), chunksize=16):
            total = {x: total[x] + k[x] for x in total}
            for row in text.splitlines():
                _, where, flag = row.split()[:3]
                key = (where.split(":")[0], flag)
                if key in KNOWN:
                    seen.add(key); known += 1; print(f"KNOWN {row} ({KNOWN[key]})")
                else:
                    opened += 1; print(row)
    for f, flag in sorted(set(KNOWN) - seen):
        if f.startswith(ONLY):
            print(f"STALE KNOWN {f} {flag}")
    print(f"SCANNED {len(files)} files: {total['py']} argparse files, {total['options']} options, "
          f"{total['sh']} shell, {total['js']} js, {total['told']} options on usage lines")
    print(f"RESULT open={opened} known={known}")
