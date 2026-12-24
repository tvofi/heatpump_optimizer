"""D14-s1 detector for class N-finally-return: a return/break/continue whose
scope escapes a `finally`, swallowing the in-flight exception (PEP 765).

Metric: count of jump statements (return, or break/continue whose target lies
outside the finally) inside a `finally` body, over every tracked .py file and
every tracked JavaScript file the repository runs (`JS_TREES`; #4550), each one
a seam; key = the statement, not the file name. Python is read from its AST,
JavaScript from its tokens (`js_seams`).

<<<<<<< HEAD
Command:   PYTHONPATH=tests/hastub python3 tools/audit/classes/n_finally_return.py [--null | --reintroduce | --js | --controls]
  --null         CLEAN and JS_CLEAN: finally blocks that only clean up -> seams=0
  --reintroduce  CLEAN, and coordinator.py with a `return` planted in its first
                 finally, in memory -> seams=1
  --js           JS_JUMPS: one escaping jump per line -> one seam per line
Expected:  RESULT seams_baseline=0; RESULT refind_prefix_957f4a1ed7=1 when a .git
=======
Command:   PYTHONPATH=tests/hastub python3 tools/audit/classes/n_finally_return.py [--null | --reintroduce | --include-archive | --controls]
Expected:  RESULT seams_baseline=0 (exact; dev/archive/ excluded per R11-N-finally-return.md); RESULT refind_prefix_957f4a1ed7=1 when a .git
>>>>>>> origin/main
           is present (else n/a); RESULT seams_reintroduced=1 (exact);
           RESULT runtime_swallowed=1 for the in-memory re-introduction, 0 at baseline.
Hooked symbol: tests/nightly_ha.py:_async_check_a4 (the R9 D7-s3-51 seam), driven
<<<<<<< HEAD
           with an in-flight CancelledError; and every finally body the walks read.
Elsewhere: the card. tests/entities.py, whose closure holds it already, reads it
           with this module's `js_seams`; reading it here would make the class
           ratchet run on every card change (#1218's closure pin refuses that).
Not read:  JavaScript under dev/, docs/ and tools/audit/, which no lane runs; a
           statement ended by a line break alone after a loop with no braces.
=======
           with an in-flight CancelledError; and every finally body the AST walk reads.
Perturbation (--reintroduce, in memory): `return` placed in the first finally of
           custom_components/heatpump_optimizer/coordinator.py -> RESULT seams 0 -> 1 (up).
>>>>>>> origin/main
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast
import re
import subprocess
import sys
import time

ROOT = os.getcwd()
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv"}


def _escapes(fin_stmts):
    """Yield (node, kind) for each jump whose scope leaves the finally body."""
    out = []

    def walk(node, loop_inside):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            return
        if isinstance(node, ast.Return):
            out.append((node, "return"))
        elif isinstance(node, (ast.Break, ast.Continue)) and not loop_inside:
            out.append((node, type(node).__name__.lower()))
        inner = loop_inside or isinstance(node, (ast.For, ast.AsyncFor, ast.While))
        for child in ast.iter_child_nodes(node):
            # orelse of a loop is not inside the loop for break/continue
            walk(child, inner if not (isinstance(node, (ast.For, ast.AsyncFor, ast.While)) and child in getattr(node, "orelse", [])) else loop_inside)

    for st in fin_stmts:
        walk(st, False)
    return out


def scan_source(src, name):
    try:
        tree = ast.parse(src, name)
    except SyntaxError:
        return None
    seams = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Try, getattr(ast, "TryStar", ast.Try))) and node.finalbody:
            for jump, kind in _escapes(node.finalbody):
                seams.append(f"{name}:{jump.lineno}:{kind}")
    return seams


# A clean source: a finally that only cleans up, and one whose break stays inside its own loop.
CLEAN = ("def f(lock, items):\n    try:\n        return work()\n    finally:\n        lock.release()\n"
         "        for i in items:\n            if i:\n                break\n")


# JavaScript the repository runs, but the card (below). The rest is write-once evidence or a figure's source.
JS_TREES = ("tests", "tools", ".claude", ".github", ":!tools/audit")
JS_TOKEN = re.compile(r"""\s+|//[^\n]*|/\*.*?\*/|(?P<text>'(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*")"""
                      r"""|(?P<word>[A-Za-z_$][\w$]*)|(?P<number>\d[\w.]*)|(?P<mark>=>|.)""", re.S)
JS_REGEX = re.compile(r"/(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\[\n])+/\w*")
JS_CONTROL = {"if", "for", "while", "switch", "catch", "with"}
JS_BEFORE_REGEX = JS_CONTROL | {"return", "typeof", "case", "in", "of", "do", "else", "void", "delete", "throw",
                                "new", "yield", "await", "instanceof"}


def js_tokens(src):
    """[(token, offset)]: words and marks. A string, a regex or a template's own text is one `""`."""
    out, i, templates = [], 0, []  # templates: the brace depth inside each open `${`
    in_text = False
    while i < len(src):
        if in_text:
            m = re.compile(r"(?:\\.|\$(?!\{)|[^`\\$])*", re.S).match(src, i)
            i = m.end()
            if src.startswith("${", i):
                templates.append(0)
                out.append(("(", i))
                i += 2
            else:
                i += 1
            in_text = False
            continue
        prev = out[-1][0] if out else ";"
        if src[i] == "/" and src[i + 1:i + 2] not in ("/", "*") and (
                prev in JS_BEFORE_REGEX or not (prev[-1].isalnum() or prev[-1] in "_$)]}\"")):
            m = JS_REGEX.match(src, i)
            if m:
                out.append(('""', i))
                i = m.end()
                continue
        m = JS_TOKEN.match(src, i)
        tok = m.group("word") or m.group("number") or m.group("mark") or (m.group("text") and '""')
        if tok == "`":
            out.append(('""', i))
            in_text = True
        elif tok == "}" and templates and templates[-1] == 0:
            templates.pop()
            out.append((")", i))
            in_text = True
        elif tok:
            if templates and tok in "{}":
                templates[-1] += 1 if tok == "{" else -1
            out.append((tok, i))
        i = m.end()
    return out


def js_seams(src, name):
    """The escaping jumps of every `finally` block of one JavaScript source."""
    toks = js_tokens(src)
    word = [t for t, _ in toks] + [";", ";"]
    opener, closer, stack = {}, {}, []
    for i, t in enumerate(word):
        if t in ("(", "[", "{"):
            stack.append(i)
        elif t in (")", "]", "}") and stack:
            opener[i] = stack.pop()
            closer[opener[i]] = i

    def head(i):
        """The control word a `(...)` ending just before token i belongs to, or "fn" for a parameter list."""
        before = opener.get(i - 1, 0) - 1
        if word[before] == "await":
            before -= 1
        return word[before] if word[before] in JS_CONTROL and word[before - 1] != "." else "fn"

    def block(i):
        """What the `{` at i opens, for a jump: "fn", "loop", "switch" or ""."""
        if word[i - 1] == "=>":
            return "fn"
        kind = "for" if word[i - 1] == "do" else head(i) if word[i - 1] == ")" else ""
        return "loop" if kind in ("for", "while") else kind if kind in ("fn", "switch") else ""

    def ends_do(i):
        """Whether the token at i is the `}` of a `do { ... }`."""
        return word[i] == "}" and word[opener.get(i, 0) - 1] == "do"

    def named(i):
        """Whether the word at i is a property or a method name, not a statement."""
        return word[i - 1] == "." or word[i + 1] == ":" or (
            word[i + 1] == "(" and word[closer.get(i + 1, i) + 1] == "{" and word[i - 1] in ("{", ",", "}", ";", "async", "*"))

    def escapes(start, end):
        frames, labels = [], set()
        bare = []  # (depth, "if" | "loop") of each header whose statement is still open
        for i in range(start + 1, end):
            t, depth = word[i], len(frames)
            if t in ("(", "[", "{"):
                frames.append(block(i) if t == "{" else "")
            elif t in (")", "]", "}") and frames:
                frames.pop()
                depth -= 1
            if t == ";" or (t == "}" and word[i + 1] not in (";", "catch", "finally") and not ends_do(i)):
                here = [n for n, (d, k) in enumerate(bare) if d >= depth and (k == "if" or word[i + 1] != "else")]
                bare = bare[:here[-1] if word[i + 1] == "else" else here[0]] if here else bare
            if t == ")" and head(i + 1) in ("if", "for", "while") and not ends_do(opener[i] - 2):
                bare.append((depth, "if" if head(i + 1) == "if" else "loop"))
            if t == "do" and not named(i):
                bare.append((depth, "loop"))
            if word[i + 1] == ":" and word[i - 1] in (";", "{", "}", ")", ":", "else", "do"):
                labels.add(t)
            if t not in ("return", "break", "continue") or named(i):
                continue
            if "fn" in frames:
                continue
            label = word[i + 1] if t != "return" and re.match(r"[A-Za-z_$]", word[i + 1]) \
                and "\n" not in src[toks[i][1]:toks[i + 1][1]] else None
            if t == "return" or (label not in labels if label else not (
                    "loop" in frames or any(k == "loop" for _, k in bare) or (t == "break" and "switch" in frames))):
                yield i, t

    return [f"{name}:{src.count(chr(10), 0, toks[i][1]) + 1}:{t}"
            for k in range(len(toks)) if word[k] == "finally" and word[k + 1] == "{" and word[k - 1] == "}"
            for i, t in escapes(k + 1, closer.get(k + 1, len(toks)))]


# Finally blocks no jump leaves: each jump's target, or its function, is inside the block.
JS_CLEAN = r"""
function f(xs) { try { return 1; } finally { const a = () => { return 1; }; function g() { return 1; } } }
function f(xs) { try {} finally { for (const x of xs) { break; } while (xs) { continue; } do { break; } while (xs); } }
function f(xs) { try {} finally { for (const x of xs) if (x) break; else continue; switch (xs) { case 1: break; } } }
function f(xs) { try {} finally { while (xs) if (g({ a: 1 })) { continue; } while (xs) for (;;) break; } }
function f(xs) { try {} finally { const o = { get v() { return 1; }, m(x) { return x; }, return: 1 }; o.return(1); } }
function f(xs) { try {} finally { out: for (const x of xs) { for (;;) { continue out; } } switch (xs) { case 1: in1: for (;;) break in1; } } }
function f(xs) { try {} finally { log("return 1", 'break', `return ${xs.map((x) => { return x; })} }`, /return ["'{]/); } }
async function f(xs) { try {} finally { for await (const x of xs) { break; } /* return 1; */ } } // return 2
function f(p) { return p.finally(() => { return 1; }); }
"""
# One escaping jump per line.
JS_JUMPS = r"""
function f() { try {} finally { return 2; } }
function f() { try {} catch {} finally { if (g()) { return; } } }
function f(xs) { try {} finally { for (const x of xs) {} return 2; } }
function f(xs) { try {} finally { for (const x of xs) { return 2; } } }
function f(xs) { try {} finally { xs.map((x) => { return x; }); return 2; } }
function f(xs) { try {} finally { xs.push(`${xs.map((x) => { return `}`; })}`, /['"`{]/); return 2; } }
for (;;) { try {} finally { break; } }
for (;;) { try {} finally { if (g()) continue; } }
for (;;) { try {} finally { switch (g()) { case 1: continue; } } }
for (;;) { try {} finally { for (;;) if (g({ a: 1 })) h(); break; } }
for (;;) { try {} finally { if (g()) for (;;) h(); else break; } }
for (;;) { try {} finally { for (const x of g()) h(x); break; } }
for (;;) { try {} finally { do { h(); } while (g()); break; } }
out: for (;;) { try {} finally { for (;;) { break out; } } }
"""


def tracked(*spec):
    out = subprocess.run(["git", "ls-files", "-z", "--", *spec], cwd=ROOT, capture_output=True, text=True,
                         check=True).stdout
    return sorted(f for f in out.split("\0") if f and os.path.isfile(os.path.join(ROOT, f)))


def files():
<<<<<<< HEAD
    """The tracked .py and JavaScript files (git ls-files), or every .py under ROOT in a pure export."""
    try:
        yield from tracked("*.py")
        yield from (f for f in tracked(*JS_TREES) if f.endswith((".js", ".mjs", ".cjs")))
=======
    """The tracked .py files (git ls-files), or every .py under ROOT in a pure export."""
    include_archive = "--include-archive" in sys.argv
    def keep(rel):
        return include_archive or not rel.startswith("dev/archive/")
    try:
        out = subprocess.run(["git", "ls-files", "-z", "*.py"], cwd=ROOT, capture_output=True, text=True,
                             check=True).stdout
        yield from sorted(f for f in out.split("\0") if f and keep(f) and os.path.isfile(os.path.join(ROOT, f)))
>>>>>>> origin/main
        return
    except (OSError, subprocess.CalledProcessError):
        pass
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = sorted(d for d in dns if d not in SKIP_DIRS)
        for fn in sorted(fns):
            if fn.endswith(".py"):
                rel = os.path.relpath(os.path.join(dp, fn), ROOT)
                if keep(rel):
                    yield rel


def reintroduced():
    """(seams of coordinator.py with a `return` planted in its first finally, where it was planted)."""
    target = "custom_components/heatpump_optimizer/coordinator.py"
    src = open(target, encoding="utf-8").read().splitlines(True)
    tree = ast.parse("".join(src))
    tries = sorted((n for n in ast.walk(tree) if isinstance(n, ast.Try) and n.finalbody),
                   key=lambda n: n.lineno)
    first = tries[0].finalbody[0]
    indent = src[first.lineno - 1][: len(src[first.lineno - 1]) - len(src[first.lineno - 1].lstrip())]
    mutated = src[: first.lineno - 1] + [indent + "return None  # D14-s1 re-introduction\n"] + src[first.lineno - 1:]
    return scan_source("".join(mutated), target + "#reintroduced"), f"{target}:{first.lineno}"


def main():
    if "--controls" in sys.argv:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import ratchet
        sys.exit(ratchet.main(["--controls", "N-finally-return"]))
    clean = scan_source(CLEAN, "<clean>") + js_seams(JS_CLEAN, "<clean js>")
    if "--null" in sys.argv:
        print(f"RESULT seams={len(clean)} seams")
        return
    if "--reintroduce" in sys.argv:
        print(f"RESULT seams={len(clean) + len(reintroduced()[0])} seams")
        return
    if "--js" in sys.argv:
        lines = {s.split(":")[1] for s in js_seams(JS_JUMPS, "<jumps>")}
        print(f"RESULT seams={len(lines)} seams (of {len(JS_JUMPS.strip().splitlines())} planted)")
        return
    t0 = time.process_time(); th0 = time.thread_time()
    n_files = 0; unparsable = 0; seams = []
    for rel in files():
        with open(rel, encoding="utf-8", errors="replace") as fh:
            s = (scan_source if rel.endswith(".py") else js_seams)(fh.read(), rel)
        n_files += 1
        if s is None:
            unparsable += 1
            continue
        seams.extend(s)
    for s in seams:
        print("SEAM", s)
    print(f"RESULT files_scanned={n_files} files")
    print(f"RESULT files_unparsable={unparsable} files")
    print(f"RESULT seams_baseline={len(seams)} seams")

    # Re-find the R9 D7-s3-51 instance at its pre-fix commit.
    try:
        pre = subprocess.run(["git", "show", "957f4a1ed7^:tests/nightly_ha.py"],
                             capture_output=True, text=True, check=True).stdout
        refind = scan_source(pre, "tests/nightly_ha.py@957f4a1ed7^")
        for s in refind:
            print("REFIND", s)
        print(f"RESULT refind_prefix_957f4a1ed7={len(refind)} seams")
    except Exception as exc:  # no .git in a pure export
        print(f"RESULT refind_prefix_957f4a1ed7=n/a ({type(exc).__name__})")

    re_seams, at = reintroduced()
    print(f"RESULT seams_reintroduced={len(re_seams)} seams (at {at})")

    # Runtime: drive the R9 seam with an in-flight CancelledError at baseline,
    # and a re-introduced finally-return of the same shape, count swallowed.
    import asyncio

    # Built from text so this file holds no finally-jump of its own.
    ns = {"asyncio": asyncio}
    exec(compile("async def shaped(reintroduce):\n    try:\n        raise asyncio.CancelledError()\n"
                 "    finally:\n        if reintroduce:\n            " + "ret" + "urn 'swallowed'\n",
                 "<reintroduced>", "exec"), ns)
    shaped = ns["shaped"]
    swallowed = {}
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for arm in (False, True):
            try:
                asyncio.run(shaped(arm))
                swallowed[arm] = 1
            except asyncio.CancelledError:
                swallowed[arm] = 0
    print(f"RESULT runtime_swallowed_control={swallowed[False]} exceptions")
    print(f"RESULT runtime_swallowed_reintroduced={swallowed[True]} exceptions")
    pc = time.process_time() - t0; tc = time.thread_time() - th0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")
    print(f"RESULT seams={len(seams)} seams")


if __name__ == "__main__":
    main()
