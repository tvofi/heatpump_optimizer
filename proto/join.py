"""join.py: the card's source modules <-> the one file Home Assistant loads. Standard library alone.

join.py cut CARD SRC GRAPH CUTS   first landing: write one ES module per cut, with its import and export lines, and SRC/order.txt
join.py build SRC CARD            join: modules in the order of order.txt, import lines dropped, `export ` dropped, nothing added
join.py check SRC CARD            refuse a stale or hand-edited CARD, an unlisted or missing module, a cycle, a name used and not imported
join.py back SRC CARD             put edits made in CARD into the modules that own the lines (a branch cut before the split)
join.py where SRC LINE..          module:line of a line in CARD, as a stack trace gives it
"""
import difflib, json, re, sys
from pathlib import Path

IMPORT = re.compile(r'import \{([^}]*)\} from "\./([\w-]+)\.js";\n')
EXPORT = re.compile(r"^export (?=(?:const|let|function|class|async function)\b)", re.M)
DECL = re.compile(r"^(?:export )?(?:const|let|class|(?:async )?function) (?:\{([^}]*)\}|([\w$]+))", re.M)
# strings, comments, templates and regexes are blanked before names are read; ${..} stays, since its names are uses
SKIP = re.compile(r"""//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|(?<=[=(,:!&|?{};\n])(?<!\*/)\s*/(?![/*])(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n\[])+/[a-z]*""", re.S)


def order(src):
    return (src / "order.txt").read_text().split()


def body(text):
    """(number of header lines, the module without its import and export words)"""
    at = 0
    while (m := IMPORT.match(text, at)):
        at = m.end()
    return text[:at].count("\n"), EXPORT.sub("", text[at:])


def join(src):
    return "".join(body((src / f"{m}.js").read_text())[1] for m in order(src))


def code(text):
    """`text` with comments, strings and the literal parts of templates blanked."""
    out, i, stack = [], 0, []
    while i < len(text):
        c = text[i]
        if c == "`" and not (stack and stack[-1] == "`"):
            stack.append("`"); i += 1; continue
        if stack and stack[-1] == "`":
            if c == "\\": i += 2; continue
            if c == "`": stack.pop(); i += 1; continue
            if text.startswith("${", i): stack.append(0); out.append(" ("); i += 2; continue
            i += 1; continue
        m = SKIP.match(text, i)
        if m and m.end() > i: out.append(" "); i = m.end(); continue
        if stack:
            if c == "{": stack[-1] += 1
            elif c == "}":
                if stack[-1] == 0: stack.pop(); out.append(") "); i += 1; continue
                stack[-1] -= 1
        out.append(c); i += 1
    return "".join(out)


def uses(text):
    """Every name read in `text`: not a property after a dot, not a key of an object."""
    out = set()
    for m in re.finditer(r"[A-Za-z_$][\w$]*", text):
        i, j = m.start() - 1, m.end()
        if i >= 0 and (text[i].isalnum() or text[i] in "_$"): continue
        while i >= 0 and text[i].isspace(): i -= 1
        while j < len(text) and text[j].isspace(): j += 1
        if i >= 0 and text[i] == "." and text[i - 2:i + 1] != "...": continue
        if text[j:j + 1] == ":" and i >= 0 and text[i] in "{,": continue
        out.add(m[0])
    return out


def names(text):
    out = set()
    for a, b in DECL.findall(text):
        out |= {x.split(":")[-1].strip() for x in a.split(",")} if a else {b}
    return out


def faults(src, card):
    bad, mods = [], order(src)
    have = {p.stem for p in src.glob("*.js")}
    bad += [f"{m}.js is not in order.txt" for m in sorted(have - set(mods))]
    bad += [f"order.txt names {m}, and there is no such module" for m in mods if m not in have]
    if bad: return bad
    text = {m: (src / f"{m}.js").read_text() for m in mods}
    own, public, deps = {}, {}, {}
    for m, t in text.items():
        for n in names(t):
            if n in own: bad.append(f"{n} is declared in {own[n]} and in {m}")
            own[n] = m
        public[m] = {n for a, b in re.findall(r"^export (?:const|let|class|(?:async )?function) (?:\{([^}]*)\}|([\w$]+))", t, re.M) for n in ([b] if b else a.replace(" ", "").split(","))}
    for m, t in text.items():
        got = {}
        for a, frm in IMPORT.findall(t):
            for n in a.replace(" ", "").split(","): got[n] = frm
        deps[m] = set(got.values())
        bad += [f"{m} imports {n} from {f}, which does not give it" for n, f in got.items() if n not in public.get(f, ())]
        used = uses(code(t))
        bad += [f"{m} uses {n} of {own[n]} and does not import it" for n in sorted(used & set(own)) if own[n] != m and n not in got and (m, n) not in SHADOWS]
        bad += [f"{m} imports {n} and does not use it" for n in sorted(got) if n not in used]
    done = {}
    def walk(m, path):
        if done.get(m) == 2: return
        if m in path: bad.append("import cycle: " + " -> ".join([*path[path.index(m):], m])); return
        for d in sorted(deps.get(m, ())): walk(d, [*path, m])
        done[m] = 2
    for m in mods: walk(m, [])
    want, got = join(src), card.read_text()
    if want != got:
        a, b = want.split("\n"), got.split("\n")
        i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        bad.append(f"{card.name} is not what the modules give: first at line {i + 1} ({where(src, i + 1)}). Edited a module: run build. Edited the card: run back.")
    return bad


# A local that wears another module's public name reads as a use of it. Exact scope reading needs a parser; renaming the local costs one line.
SHADOWS = {("history-source", "byId"), ("history-source", "stop"), ("process-network", "L"), ("layout-tidy", "ordered")}  # the card's own today; the second part renames them


def where(src, line):
    at = 0
    for m in order(src):
        head, b = body((src / f"{m}.js").read_text()); n = b.count("\n")
        if line <= at + n: return f"{m}.js:{line - at + head}"
        at += n
    return "past the end"


def back(src, card):
    """Edits to the joined file go to the module that owns the lines; one across a border is refused."""
    old, new = join(src).splitlines(True), card.read_text().splitlines(True)
    mods, start, span = order(src), 0, []
    for m in mods:
        t = (src / f"{m}.js").read_text(); head, b = body(t); n = b.count("\n"); span.append((start, start + n, m, head)); start += n
    edits = {}
    for op, a, b, c, d in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes() if len(old) < 400 else hunks(old, new):
        if op == "equal": continue
        own = [s for s in span if s[0] <= a < s[1] or (a == b and s[0] < a <= s[1])][:1]
        if not own or b > own[0][1]: sys.exit(f"back: the edit at lines {a + 1}-{b} crosses a module border; make it in the modules")
        edits.setdefault(own[0], []).append((a, b, new[c:d]))
    for (s, _, m, head), es in edits.items():
        L = (src / f"{m}.js").read_text().splitlines(True)
        for a, b, put in sorted(es, reverse=True):
            cut = L[a - s + head:b - s + head]; ex = {EXPORT.sub("", x): x for x in cut if EXPORT.match(x)}
            L[a - s + head:b - s + head] = [ex.get(x, x) for x in put]
        (src / f"{m}.js").write_text("".join(L)); print("back:", m)


def hunks(old, new):
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as d:
        for n, x in (("a", old), ("b", new)): Path(d, n).write_text("".join(x))
        out = subprocess.run(["git", "diff", "--no-index", "-U0", "a", "b"], cwd=d, capture_output=True, text=True).stdout
    for m in re.finditer(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", out, re.M):
        a, an, c, cn = int(m[1]), int(m[2] or 1), int(m[3]), int(m[4] or 1)
        a, c = a - (an > 0), c - (cn > 0)
        yield "replace", a, a + an, c, c + cn


def cut(card, src, graph, cuts):
    g = json.loads(Path(graph).read_text()); L = card.read_text().split("\n"); own = {n: r["i"] for r in g for n in r["names"]}
    st = [(own.get(n, 0), m) for m, n in (l.split() for l in Path(cuts).read_text().splitlines())]
    M, k = {}, 0
    for r in g:
        while k + 1 < len(st) and st[k + 1][0] <= r["i"]: k += 1
        M[r["i"]] = st[k][1]
    need, public = {}, set()
    for r in g:
        for n in r["uses"]:
            if M[own[n]] != M[r["i"]]: need.setdefault(M[r["i"]], {}).setdefault(M[own[n]], set()).add(n); public.add(n)
    src.mkdir(parents=True, exist_ok=True); order_ = [m for _, m in st]
    for m in order_:
        rs = [r for r in g if M[r["i"]] == m]; a, b = rs[0]["from"], rs[-1]["to"]
        if m == order_[-1]: b = len(L)
        t = L[a - 1:b]
        for r in rs:
            if public & set(r["names"]): t[r["start"] - a] = "export " + t[r["start"] - a]
        imp = [f'import {{ {", ".join(sorted(need[m][d]))} }} from "./{d}.js";' for d in order_ if d in need.get(m, {})]
        (src / f"{m}.js").write_text("\n".join(imp + t) + ("" if m == order_[-1] else "\n"))
    (src / "order.txt").write_text("\n".join(order_) + "\n")


if __name__ == "__main__":
    c, *a = sys.argv[1:] or ["help"]
    if c == "cut": cut(Path(a[0]), Path(a[1]), a[2], a[3])
    elif c == "build": Path(a[1]).write_text(join(Path(a[0])))
    elif c == "check":
        bad = faults(Path(a[0]), Path(a[1])); print("\n".join(bad) or "ok: the card is what its modules give"); sys.exit(bool(bad))
    elif c == "back": back(Path(a[0]), Path(a[1]))
    elif c == "where": [print(x, where(Path(a[0]), int(x))) for x in a[1:]]
    else: sys.exit(__doc__)
