#!/usr/bin/env python3
"""Enumerate every text unit a D5 or D6 seat must judge, and refuse a ledger that skips one.

Usage:
  $ text_ledger.py units --dim D6|D5 [--root DIR] FILE... | --seat D<k>-s<n> --repo R --ref X
  $ text_ledger.py check --dim D6|D5 LEDGER.tsv [--root DIR] [--plant] FILE... | --seat ...
  $ text_ledger.py outline [--root DIR] FILE... | --seat D<k>-s<n> --repo R --ref X
  $ text_ledger.py --self-test

A unit is what one ledger row judges (dev/governance/dimensions/D6.md step 1, D5.md step 4).
D6: every sentence of a document (Markdown, HTML, YAML, text; a fenced code block is one unit). Also
every sentence of every JSON string leaf (strings.json, translations), and every string literal
of two or more words in Python and JavaScript, the user-visible text the code builds. D5: every
comment block (consecutive comment lines) and every docstring in Python, JavaScript and shell.
A file yielding none (an image, a stylesheet with no prose) is one unit of kind `file`, so every
file in a seat's cells has at least one row. The id is `<path>#<sha1 of the normalized text>[:10]`,
`.<k>` on its k-th repeat, so it survives a line move and a later round diffs ledgers by id.

The ledger is TSV with the header `unit line kind command result verdict truth`. Its kind is `claim`
or `no-claim`; a claim carries the executed command, its result and a verdict (true, false, stale,
unverifiable), `truth` filled when the verdict is not true. A no-claim row carries verdict `-`.
`check` prints RESULT lines (units, rows, claims, each verdict, unrowed, orphan, malformed) and
exits 1 on any unrowed unit, orphan row or malformed row, naming each. `--plant` re-enumerates with
one sentence planted in a copy of the first file whose plant yields a unit under the dimension and
exits 1 unless that unit is refused as unrowed: the per-seat null control that an omission is
visible.

`outline` prints the structure D5.md steps 1 and 2 judge, one row per item. It prints a `document`
row for each Markdown or HTML file, a `heading` row (`h<n> <text>`) for each heading and a `link`
row for each link or image target, fenced code skipped; any other file prints nothing.

The splitter is textual: a sentence ending in an abbreviation can split early. The unit is still
rowed, which is the property this instrument owns. The truth of each row is the seat's, by executed
check.
"""
import argparse, ast, hashlib, io, json, re, subprocess, sys, tempfile, tokenize
from pathlib import Path

VERDICTS = {"true", "false", "stale", "unverifiable"}
HEADER = ["unit", "line", "kind", "command", "result", "verdict", "truth"]
SENT = re.compile(r"(?<=[.!?])[\"')\]]*\s+(?=[A-Z0-9`*\[(\"'])")
BLOCK_START = re.compile(r"^\s*(#{1,6}\s|[-*+]\s|\d+[.)]\s|\||>)")
WORDS = re.compile(r"[^\W\d_]{2,}")
PROSE = re.compile(r"[^\W\d_]{2,}[,.:;!?]?\s+[^\W\d_]{2,}")
CSS = re.compile(r"[\w-]+\s*:\s*[^;{}]+;")
# The suffixes D5's rule reads comments from; check_scopes.py refuses a D5 `classify` missing one.
D5_SUFFIXES = (".py", ".js", ".mjs", ".sh")


def user_text(s):
    """The prose a literal shows a reader, or None: markup and interpolations dropped, CSS skipped."""
    if len(CSS.findall(s)) >= 2:
        return None
    t = re.sub(r"\$\{[^}]*\}|<[^>]*>", " ", s)
    return t if PROSE.search(t) else None


def sentences(text):
    t = " ".join(text.split())
    return [s for s in SENT.split(t) if WORDS.search(s)] if t else []


def prose_units(text):
    """(line, kind, text) for a document: sentences per paragraph or block line, a fence as one unit."""
    out, para, para_line, fence, fence_line = [], [], 0, None, 0
    def flush():
        nonlocal para
        if para:
            out.extend((para_line, "sentence", s) for s in sentences(" ".join(para)))
        para = []
    for n, line in enumerate(text.splitlines(), 1):
        if fence is not None:
            fence.append(line)
            if line.strip().startswith("```"):
                out.append((fence_line, "code", "\n".join(fence))); fence = None
            continue
        if line.strip().startswith("```"):
            flush(); fence, fence_line = [line], n
            continue
        if not line.strip() or BLOCK_START.match(line):
            flush()
        if line.strip():
            if not para:
                para_line = n
            para.append(line)
    flush()
    if fence is not None:
        out.append((fence_line, "code", "\n".join(fence)))
    return out


MD_HEADING = re.compile(r"^ {0,3}(#{1,6})\s+(.+?)(?:\s+#+)?\s*$")
MD_LINK = re.compile(r"\]\(\s*<?([^)\s>]+)|^ {0,3}\[[^\]]+\]:\s*<?([^\s>]+)|<a\s[^>]*?href=[\"']([^\"']+)")
HTML_HEADING = re.compile(r"(?is)<h([1-6])\b[^>]*>(.*?)</h\1>")
HTML_LINK = re.compile(r"(?i)\s(?:href|src)=[\"']([^\"']+)")


def outline(path, text):
    """(line, kind, text) of one document's structure: itself, each heading, each link target."""
    suf = Path(path).suffix.lower()
    if suf not in (".md", ".mdc", ".html", ".htm"):
        return []
    out = [(0, "document", path)]
    if suf in (".html", ".htm"):
        at = lambda m: text.count("\n", 0, m.start()) + 1
        out += [(at(m), "heading", f"h{m.group(1)} " + " ".join(re.sub(r"<[^>]*>", " ", m.group(2)).split()))
                for m in HTML_HEADING.finditer(text)]
        return sorted(out + [(at(m), "link", m.group(1)) for m in HTML_LINK.finditer(text)])
    fence = False
    for n, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith(("```", "~~~")):
            fence = not fence
        elif not fence:
            h = MD_HEADING.match(line)
            if h:
                out.append((n, "heading", f"h{len(h.group(1))} {h.group(2)}"))
            out += [(n, "link", next(g for g in m.groups() if g)) for m in MD_LINK.finditer(line)]
    return out


def html_units(text):
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", lambda m: "\n" * m.group(0).count("\n"), text)
    text = re.sub(r"(?i)<(br|p|div|li|h[1-6]|tr|td|th|section|article|header|footer|pre|ul|ol)\b[^>]*>", "\n\n", text)
    text = re.sub(r"<[^>]*>", " ", text)
    text = text.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return prose_units(text)


def yaml_units(text):
    lines = [re.sub(r"^(\s*-?\s*)[\w.-]+:\s?", r"\1", l) for l in text.splitlines()]
    return prose_units("\n".join(lines))


def json_units(text):
    out = []
    def walk(v):
        if isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
        elif isinstance(v, str):
            out.extend((0, "string", s) for s in sentences(v))
    walk(json.loads(text))
    return out


def py_units(text, dim):
    tree = ast.parse(text)
    docs = set()
    out = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                docs.add(id(first.value))
                if dim == "D5":
                    out.append((first.lineno, "docstring", first.value.value))
    if dim == "D6":
        for node in ast.walk(tree):
            if isinstance(node, ast.JoinedStr):
                s = "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in node.values)
                if user_text(s):
                    out.append((node.lineno, "string", s))
                for v in node.values:
                    docs.add(id(v))
        for node in ast.walk(tree):
            if (isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs
                    and user_text(node.value)):
                out.append((node.lineno, "string", node.value))
        return out
    block, start, last = [], 0, -2
    for tok in tokenize.generate_tokens(io.StringIO(text).readline):
        if tok.type == tokenize.COMMENT and not tok.string.startswith("#!"):
            ln = tok.start[0]
            if block and ln != last + 1:
                out.append((start, "comment", "\n".join(block))); block = []
            if not block:
                start = ln
            block.append(tok.string); last = ln
    if block:
        out.append((start, "comment", "\n".join(block)))
    return out


# After one of these words, or a character of OPERAND_NEXT, an operand follows: a slash there opens a regex literal.
OPERAND_WORDS = frozenset("return typeof case do else in of new delete void throw yield await instanceof".split())
OPERAND_NEXT = frozenset("(,=:[!&|?{};+-*/%<>~^")
WORD = re.compile(r"[\w$]+")
# One line's regex literal: escapes, and classes in which a slash does not close it.
REGEX = re.compile(r"/(?![*/])(?:[^\\/\[\n]|\\.|\[(?:[^\]\\\n]|\\.)*\])+/[\w$]*")


def skip_quoted(text, i, line, breaks):
    """(index of the closing quote, its line) of the literal opened at `i`; a raw newline ends it unless `breaks`."""
    c, j, n = text[i], i + 1, len(text)
    while j < n and text[j] != c:
        if text[j] == "\\":
            if j + 1 < n and text[j + 1] == "\n":
                line += 1
            j += 1
        elif text[j] == "\n":
            line += 1
            if not breaks:
                break
        j += 1
    return j, line


def scan_sh(text):
    """Raw (line, text) comments and strings of shell; a trailing comment starts with NUL."""
    comments, strings, i, n, line = [], [], 0, len(text), 1
    while i < n:
        c = text[i]
        if c == "\n":
            line += 1; i += 1
        elif c == "#" and (i == 0 or text[i - 1] in " \t\n;(") and not text.startswith("#!", i) and not text.startswith("${#", i - 2):
            j = text.find("\n", i)
            j = n if j < 0 else j
            comments.append((line, own_line(text, i) + text[i:j])); i = j
        elif c in "'\"`":
            j, end = skip_quoted(text, i, line, True)
            strings.append((line, text[i + 1:j])); i, line = j + 1, end
        else:
            i += 1
    return comments, strings


def own_line(text, i):
    """The mark of a comment at `i`: NUL when code precedes it on its line, else nothing."""
    return "\0" if text[text.rfind("\n", 0, i) + 1:i].strip() else ""


def scan_js(text):
    """Raw (line, text) comments and strings of JavaScript; a trailing comment starts with NUL.

    A slash is a regex literal where an operand is expected and a division elsewhere. `operand` holds
    that state. `opened` holds, for each open bracket, whether an operand follows its close: after a
    block or an `if (...)` head it does, after an object literal or a call it does not. A template's
    `${` pushes the template itself, so its closing brace resumes the template's text.
    """
    comments, strings, i, n, line = [], [], 0, len(text), 1
    operand, word, opened, template, last = True, "", [], None, ""
    while i < n:
        c = text[i]
        if template is not None:   # inside a template's text
            if c == "`":
                strings.append((template[0], template[1], text[template[0] + 1:i]))
                template, operand = None, False
            elif text.startswith("${", i):
                opened.append(template)
                template, operand, word, last = None, True, "", "{"
                i += 1
            elif c == "\\" and text[i + 1:i + 2] != "\n":
                i += 1
            line += c == "\n"; i += 1
        elif c.isspace():
            line += c == "\n"; i += 1
        elif text.startswith("//", i) or text.startswith("#!", i) and i == 0:
            j = text.find("\n", i)
            j = n if j < 0 else j
            if c == "/":
                comments.append((line, own_line(text, i) + text[i:j]))
            i = j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            comments.append((line, text[i:j])); line += text.count("\n", i, j); i = j
        elif c == "`":
            template = (i, line)
            word, last = "", c; i += 1
        elif c in "'\"":
            j, end = skip_quoted(text, i, line, False)
            strings.append((i, line, text[i + 1:j]))
            operand, word, last = False, "", c; i, line = j + 1, end
        elif c == "/" and operand and (m := REGEX.match(text, i)):
            operand, word, last = False, "", c; i = m.end()
        elif m := WORD.match(text, i):
            member = last == "."
            word = "" if member else m.group()
            operand, last = word in OPERAND_WORDS, "w"; i = m.end()
        else:
            if c == "(":
                opened.append(word in ("if", "while", "for", "with")); operand = True
            elif c == "[":
                opened.append(False); operand = True
            elif c == "{":   # a block where a statement can start or a body follows, else an object literal
                opened.append(not operand or last in ("", ";", "{", "}", ")", "=>") or word == "else")
                operand = True
            elif c in ")]}":
                was = opened.pop() if opened else c == "}"
                if isinstance(was, tuple):
                    template = was
                else:
                    operand = was
            elif text.startswith(("++", "--"), i):
                i += 1   # after a value it leaves a value, before one an operand still follows
            else:
                operand = c in OPERAND_NEXT or text.startswith("...", i - 2)
            last = "=>" if c == ">" and last == "=" else c
            word = ""; i += 1
    if template is not None:
        strings.append((template[0], template[1], text[template[0] + 1:]))
    return comments, [(ln, t) for _at, ln, t in sorted(strings)]


def scan_c_like(text, hash_comments):
    """(line, kind, text) comments and string literals of JavaScript (or shell when hash_comments)."""
    comments, strings = scan_sh(text) if hash_comments else scan_js(text)
    blocks, prev = [], None
    for ln, t in comments:
        if t.startswith("\0"):
            blocks.append((ln, t[1:])); prev = None
            continue
        if blocks and prev is not None and ln == prev + 1 and t.lstrip().startswith(("//", "#")) and blocks[-1][1].lstrip().startswith(("//", "#")):
            blocks[-1] = (blocks[-1][0], blocks[-1][1] + "\n" + t)
        else:
            blocks.append((ln, t))
        prev = ln + t.count("\n")
    return [(l, "comment", t) for l, t in blocks], [(l, "string", t) for l, t in strings if user_text(t)]


def units_of(path, text, dim):
    """[(unit_id, line, kind, text)] for one file under one dimension's rule."""
    suf = Path(path).suffix.lower()
    try:
        if dim == "D5":
            if suf == ".py":
                raw = py_units(text, "D5")
            elif suf in D5_SUFFIXES:
                raw = scan_c_like(text, suf == ".sh")[0]
            else:
                raw = []
        elif suf == ".py":
            raw = py_units(text, "D6")
        elif suf in (".js", ".mjs"):
            raw = scan_c_like(text, False)[1]
        elif suf == ".json":
            raw = json_units(text)
        elif suf in (".html", ".htm"):
            raw = html_units(text)
        elif suf in (".yaml", ".yml"):
            raw = yaml_units(text)
        elif suf in (".md", ".txt", "") or suf == ".mdc":
            raw = prose_units(text)
        else:
            raw = []
    except (SyntaxError, ValueError, tokenize.TokenError):
        raw = prose_units(text)
    if not raw:
        raw = [(0, "file", path)]
    seen, out = {}, []
    for line, kind, t in raw:
        h = hashlib.sha1(" ".join(t.split()).encode()).hexdigest()[:10]
        k = seen.get(h, 0)
        seen[h] = k + 1
        out.append((f"{path}#{h}" + (f".{k}" if k else ""), line, kind, t))
    return out


def read(root, path):
    try:
        return (Path(root) / path).read_text(encoding="utf-8")
    except (UnicodeDecodeError, IsADirectoryError):
        return ""


def seat_files(seat, repo, ref):
    out = subprocess.check_output([sys.executable, str(Path(__file__).with_name("check_scopes.py")),
                                   "--repo", repo, "--ref", ref, "--seat", seat], text=True)
    return sorted({l.split("\t")[2] for l in out.splitlines() if l.count("\t") >= 2})


def enumerate_units(root, files, dim):
    return [u for f in files for u in units_of(f, read(root, f), dim)]


def parse_ledger(text):
    rows = [l.split("\t") for l in text.splitlines() if l.strip()]
    if not rows or rows[0] != HEADER:
        return None
    return rows[1:]


def check(units, rows):
    """Counts and refusals: every unit rowed, no orphan, every row well formed."""
    ids = {u[0] for u in units}
    by_id, malformed = {}, []
    for r in rows:
        if len(r) != len(HEADER):
            malformed.append(("\t".join(r)[:80], f"{len(r)} fields, want {len(HEADER)}")); continue
        unit, _line, kind, cmd, res, verdict, truth = r
        if kind == "claim":
            if not cmd.strip() or not res.strip():
                malformed.append((unit, "claim without an executed command and its result"))
            elif verdict not in VERDICTS:
                malformed.append((unit, f"verdict {verdict!r} not one of {sorted(VERDICTS)}"))
            elif verdict != "true" and not truth.strip():
                malformed.append((unit, f"verdict {verdict} without the truth"))
        elif kind == "no-claim":
            if verdict != "-":
                malformed.append((unit, "no-claim row with a verdict"))
        else:
            malformed.append((unit, f"kind {kind!r} not claim or no-claim"))
        by_id[unit] = r
    unrowed = sorted(ids - set(by_id))
    orphan = sorted(set(by_id) - ids)
    claims = [r for r in by_id.values() if len(r) == len(HEADER) and r[2] == "claim"]
    counts = {"units": len(ids), "rows": len(by_id), "claims": len(claims)}
    for v in sorted(VERDICTS):
        counts[v] = sum(r[5] == v for r in claims)
    counts.update(unrowed=len(unrowed), orphan=len(orphan), malformed=len(malformed))
    return counts, unrowed, orphan, malformed


PLANTED = {
    ".py": ('\n# Planted: this module never reads an entity.\nPLANTED_TEXT_LEDGER = "Planted user text never shown"\n'),
    ".js": '\n// Planted: this card never renders a chart.\nconst PLANTED = "Planted user text never shown";\n',
    ".mjs": '\n// Planted: this card never renders a chart.\nconst PLANTED = "Planted user text never shown";\n',
    ".sh": "\n# Planted: this script never exits non-zero.\n",
}


def plant(path, text):
    suf = Path(path).suffix.lower()
    if suf == ".json":
        try:
            d = json.loads(text)
            if isinstance(d, dict):
                d["planted_text_ledger"] = "The optimizer never writes a planted set-point."
                return json.dumps(d)
        except ValueError:
            pass
    return text + PLANTED.get(suf, "\n\nThe optimizer never writes a planted set-point.\n")


def run_check(root, files, dim, ledger_text, do_plant, out=print):
    rows = parse_ledger(ledger_text)
    if rows is None:
        out(f"REFUSE ledger header is not {' '.join(HEADER)}")
        return 1
    units = enumerate_units(root, files, dim)
    counts, unrowed, orphan, malformed = check(units, rows)
    for k, v in counts.items():
        out(f"RESULT {k}={v}")
    for u in unrowed[:50]:
        out(f"   unrowed {u}")
    for u in orphan[:50]:
        out(f"   orphan {u}")
    for u, why in malformed[:50]:
        out(f"   malformed {u}: {why}")
    rc = 1 if (unrowed or orphan or malformed) else 0
    if do_plant and files:
        existing = {x[0] for x in units}
        f0, planted = files[0], []
        for cand in files:
            got = [u for u in units_of(cand, plant(cand, read(root, cand)), dim) if u[0] not in existing]
            if got:
                f0, planted = cand, got
                break
        refused = bool(planted) and not set(u[0] for u in planted) & {r[0] for r in rows}
        out(f"RESULT plant_refused={int(refused)} planted_units={len(planted)} in {f0}")
        rc |= 0 if refused else 1
    return rc


def JS_CASES():
    """[(source, [(line, comment)])]: where a slash opens a regex, where it divides, and templates with code in them."""
    regexes = ["/'/", '/"/g', "/`/", "/[/'\"]/u", "/\\/'/", "/[\\]'/]/", "/'\\\\/", "/(?:\"|x)/.source"]
    opens = ["a = {};", "f({});", "f(1, {});", "a = [{}];", "a = !{}.test(b);", "a = b && {}.test(b);", "a = b ? {} : {};",
             "a = {{ k: {} }};", "const f = () => {};", "function f() {{ return {}; }}", "f(typeof {});", "a = [...{}.exec(b)];",
             "if (b) {}.test(b);", "while (f(b)) {}.exec(b);", "if (b) {{ a = 1; }}\n{}.test(b);", "{{ a = 1; }}\n{}.test(b);", "a = b\n  || {}.test(b);",
             "a = b + /* note's */ {};", "a = `${{b.replace({}, '')}} it's`;", "for (const m of {}[Symbol.matchAll](b)) f(m);"]
    divides = ["a = b / c;", "a = (b) / c;", "a = b[0] / c;", "a = 2 / c;", "a = 2. / c;", "a = b++ / c;", "a = b.of / c;",
               "a = {{ k: 1 }} / c;", "a = 'b' / c;", "a = `b` / c;", "a = /b/.lastIndex / c;", "a = b\n  / c;", "a = f({{}}) / c;",
               "a = b.if(c) / c;", "a = b /* c */ / c;", "a = $ / c;", "a = this / c;", "a = `${{b}}` / c;"]
    templates = ["a = `x ${{b ? `it's ${{c}}` : '}}'}} y`;", "a = `${{ {{ k: '}}' }}.k }}\"`;", "a = `\\${{'`;", "a = `$'`;",
                 "a = `${{f(() => {{ return `\"`; }})}}`;"]
    srcs = [o.format(r, r) for o in opens for r in regexes]
    # A quoted pair after the division: read as a regex, the slashes would swallow the first quote.
    srcs += [d.format() + tail for d in divides for tail in ("", " b = 'x/y';", ' b = "//";', " b = c / '//'.length;")]
    srcs += [t.format() for t in templates]
    # One spelling per keyword, operator and bracket rule, each closed by a quote that a misread slash would leave open.
    srcs += ["switch (s) { case /'/.source: break; }", "do /'/.test(s); while (0)", "if (a) {} else /'/.test(s);", "'a' in /'/;",
             "new /'/.constructor();", "delete /'/.x;", "void /'/;", "throw /'/;", "function* g() { yield /'/; }", "await /'/;",
             "a instanceof /'/.constructor;", "a();/'/.test(s);", "/'/.test(s);", "x = a$of / 2; // it's", "a = 'x\\'// y';",
             "a = `\\``;", "x = `s` > {} / 2; c = '/';", "x = 's' > {} / 2; c = '/';", "x = /s/ > {} / 2; c = '/';", "a = /x/ / 2; b = '/';",
             "function f() { return {} / 2 + '/'; }", "for (;;) /'/.test(s);", "x = {a: [1]} / 2; b = '/';", "a = [1] / 2; b = '/';",
             "x[/'/.source] = 1;", "a = b\n{}\n/'/.test(s);", "a();{} /'/.test(s);", "{{} /'/.test(s)}", "{}{} /'/.test(s);",
             "a = () => {}\n/'/.test(s);", "if (a) b(); else {} /'/.test(s);",
             "function f() { /'/.test(s) }", "if (a[0]) /'/.test(s);", "a = i-- / 2; b = '/';", "if (i++) /'/.test(s);",
             "a = i++/2; b = '/';", "a = b > {} / 2; c = '/';", "if ((a) / 2 > b.indexOf('/')) f();", "a = `${/'/.source}`;",
             "a = /[\\]/']/;"] + [f"a = b {op} /'/.x;" for op in "-*/%<>^&|"] + ["a = ~/'/.x;", "a = b ? /'/ : 0;"]
    out = []
    for src in srcs:
        n = src.count("\n") + 1
        note = [(1, "/* note's */")] if "/* note's */" in src else [(1, "/* c */")] if "/* c */" in src else []
        if src.endswith("// it's"):
            note = [(n, "// it's")]
        elif not note:   # on the source's own line: a raw newline would close a string opened by mistake
            src, note = src + " // e", [(n, "// e")]
        out.append((f"{src}\n// it's c\nb = 1; // d\n", note + [(n + 1, "// it's c"), (n + 2, "// d")]))
    out.append(("a = `${b /* in */ + 1}`;\n// c\n", [(1, "/* in */"), (2, "// c")]))
    out.append(("a = `x\n${b // in\n}`;\n// c\n", [(2, "// in"), (4, "// c")]))
    out += [("#!/usr/bin/env -S node /*\nf(); // c\n", [(2, "// c")]), ("#!/usr/bin/env node", []), ("a(); // c", [(1, "// c")]),
            ("/*\n*/\nx(); // c\n", [(1, "/*\n*/"), (3, "// c")]), ("a = `${//c\n1}`;\n", [(1, "//c")]),
            ("  // a\n  // b\n", [(1, "// a\n// b")]), ("with (a) /'/.test(s); // c\n", [(1, "// c")])]
    return out


SH_CASES = [("# c", [(1, "# c")]), ("x=1\t# c\n", [(1, "# c")]), ("x=1;# c\n", [(1, "# c")]), ("(# c\n)\n", [(1, "# c")]),
            ("echo a!# 'x'\n", []), ("x=1 # c", [(1, "# c")]), ('echo "a # b"\n', []), ("echo 'a # b'\n", []),
            ("echo `echo a # b`\n", []), ("echo 'a\nb # c'\n", []), ('echo "a\nb" # c\n# d\n', [(2, "# c"), (3, "# d")])]


def self_test():
    ok, results = True, []
    def arm(name, cond):
        nonlocal ok
        ok &= bool(cond)
        results.append(f"   {'ok' if cond else 'FAIL'} {name}")
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        files = {
            "docs/a.md": "# Title\n\nThe optimizer reads prices. It never sleeps.\n\n```\nrun me\n```\n- A list item claims one thing.\n",
            "c/strings.json": json.dumps({"config": {"step": {"user": {"data_description": {
                "space_setpoint_entity": "Optional. A number entity. The optimizer never writes a recommended space set-point."}}}}}),
            "c/mod.py": '"""Module doc."""\n# one\n# two\nx = 1\n\n# three\nMSG = "Pump duty is unavailable"\nf = f"Heat {x} now please"\n',
            "c/card.js": "// card comment\n// continued\nconst s = 'Next start in';\n/* block\n */\nconst u = 'http://x//y';\n",
            "t/run.sh": "#!/bin/bash\n# does a thing\necho \"#not a comment\" # trailing\nn=${#arr[@]}\n",
            "img/x.png": "",
        }
        for p, t in files.items():
            (root / p).parent.mkdir(parents=True, exist_ok=True)
            (root / p).write_text(t)
        u6 = enumerate_units(root, ["docs/a.md", "c/strings.json", "c/mod.py", "c/card.js", "img/x.png"], "D6")
        u5 = enumerate_units(root, ["c/mod.py", "c/card.js", "t/run.sh"], "D5")
        texts6 = [u[3] for u in u6]
        arm("the round-10 miss: a strings.json description sentence is a unit",
            "The optimizer never writes a recommended space set-point." in texts6)
        arm("markdown: two sentences, a fence, a list item",
            {"The optimizer reads prices.", "It never sleeps.", "- A list item claims one thing."} <= set(texts6)
            and any(u[2] == "code" for u in u6))
        arm("python user text: literal and f-string, docstring excluded",
            "Pump duty is unavailable" in texts6 and "Heat {} now please" in texts6 and "Module doc." not in texts6)
        arm("javascript user text, a URL's // is not a comment", "Next start in" in texts6)
        arm("a file with no text is one unit", [u[2] for u in u6 if u[0].startswith("img/")] == ["file"])
        k5 = {(u[0].split("#")[0], u[2], u[3]) for u in u5}
        arm("D5 python: docstring and two comment blocks",
            ("c/mod.py", "docstring", "Module doc.") in k5 and ("c/mod.py", "comment", "# one\n# two") in k5
            and ("c/mod.py", "comment", "# three") in k5)
        arm("D5 javascript: a line block and a block comment",
            ("c/card.js", "comment", "// card comment\n// continued") in k5 and any(t.startswith("/* block") for _, _, t in k5))
        sh = sorted(t for f, _, t in k5 if f == "t/run.sh")
        arm("D5 shell: shebang, quoted # and ${#} are not comments", sh == ["# does a thing", "# trailing"])
        # #4551: every reported line holds the reported text, over each way a string meets a newline.
        lost = []
        cases = [(q + body + end, False) for q in "'\"`" for body in ("x", "x\\\ny", "x\\\\", "\\\n", "x\\\r\n", "")
                 for end in (q, "") if q != "`" or end] + [("'a\nb'", True), ('"a\\\nb"', True), ("`a\nb`", False)]
        for lit, sh_like in cases:
            mark = "# c" if sh_like else "// c"
            src = f"a={lit}\n{mark}\nb={lit}\n{mark}2\n"
            want = [(n, t) for n, t in enumerate(src.split("\n"), 1) if t.startswith(mark)]
            if [(ln, t) for ln, _, t in scan_c_like(src, sh_like)[0]] != want:
                lost.append(src)
        lost += [t for t in ('// c\na = "x\\', "// c\na = 'x") if scan_c_like(t, False)[0] != [(1, "comment", "// c")]]
        arm(f"a comment after an unterminated string or an escaped newline keeps its line ({len(cases)} spellings)", not lost)
        # D5-s8-10: a quote inside a regular expression literal opens no string, and a division opens no regex.
        cases = JS_CASES()
        lost = [src for src, want in cases if [(ln, t) for ln, _, t in scan_c_like(src, False)[0]] != want]
        arm(f"a comment after a regex literal, a division or a template is listed on its line ({len(cases)} spellings)"
            + "".join(f"; lost {src!r}" for src in lost[:3]), not lost)
        lost = [src for src, want in SH_CASES if [(ln, t) for ln, _, t in scan_c_like(src, True)[0]] != want]
        arm(f"a shell comment is told from a quoted or joined # ({len(SH_CASES)} spellings){lost}", not lost)
        arm("shell and JavaScript strings are listed whole, in the order they open",
            scan_c_like("echo 'Pump duty now'\n", True)[1] == [(1, "string", "Pump duty now")]
            and [t for _, _, t in scan_c_like("a = 'Pump is off' + `Duty run now`;", False)[1]] == ["Pump is off", "Duty run now"])
        tpl = [t for _, _, t in scan_c_like("s = `Heat ${on ? `pump\"s run on` : 'pump is off'} now`;\nt = 'Pump duty now';", False)[1]]
        arm("a template with a nested literal is one string, and the literals inside its expression are listed too",
            tpl == ["Heat ${on ? `pump\"s run on` : 'pump is off'} now", "pump\"s run on", "pump is off", "Pump duty now"])
        files6 = ["docs/a.md", "c/strings.json", "c/mod.py", "c/card.js", "img/x.png"]
        good = "\n".join(["\t".join(HEADER)] + [
            "\t".join([u[0], str(u[1]), "claim", "grep -n x const.py", "x = 1", "true", ""]) if i % 2 else
            "\t".join([u[0], str(u[1]), "no-claim", "", "", "-", ""]) for i, u in enumerate(u6)])
        sink = []
        arm("null control: the complete ledger passes, and its plant is refused",
            run_check(root, files6, "D6", good, False, sink.append) == 0
            and run_check(root, files6, "D6", good, True, sink.append) == 0)
        miss = next(u[0] for u in u6 if "never writes a recommended" in u[3])
        dropped = "\n".join(l for l in good.splitlines() if not l.startswith(miss + "\t"))
        sink = []
        arm("a dropped row is refused by its unit id",
            run_check(root, files6, "D6", dropped, False, sink.append) == 1 and f"   unrowed {miss}" in sink)
        for name, sub in (("an unknown verdict", ("\ttrue\t", "\tmaybe\t")), ("a claim without a command", ("\tgrep -n x const.py\t", "\t\t")),
                          ("a false verdict without the truth", ("\ttrue\t", "\tfalse\t")),
                          ("a short row", (good.splitlines()[1], good.splitlines()[1].rsplit("\t", 1)[0])),
                          ("a no-claim row with a verdict", ("\tno-claim\t\t\t-\t", "\tno-claim\t\t\ttrue\t")),
                          ("an unknown kind", ("\tno-claim\t", "\tbogus\t"))):
            bad = good.replace(*sub, 1)
            sink = []
            arm(f"{name} is refused", run_check(root, files6, "D6", bad, False, sink.append) == 1 and any(s.startswith("   malformed ") for s in sink))
        sink = []
        arm("an orphan row is refused", run_check(root, files6, "D6", good + "\nnone#0\t0\tno-claim\t\t\t-\t", False, sink.append) == 1)
        sink = []
        arm("a wrong header is refused", run_check(root, files6, "D6", good.replace("verdict", "verdikt", 1), False, sink.append) == 1)
        # The plant arm's own control: a ledger that already rows the planted
        # unit must fail --plant, or the arm passes whatever the ledger holds.
        p_units = [u for u in units_of("docs/a.md", plant("docs/a.md", files["docs/a.md"]), "D6") if u[0] not in {x[0] for x in u6}]
        rowed_plant = good + "".join("\n" + "\t".join([u[0], "0", "no-claim", "", "", "-", ""]) for u in p_units)
        sink = []
        arm("--plant fails a ledger that already rows the planted unit",
            run_check(root, files6, "D6", rowed_plant, True, sink.append) == 1 and "RESULT plant_refused=0" in "\n".join(sink))
        md = "# Top\n\nSee [setup](setup.md#install) and ![fig](img/a.svg).\n\n```\n# not a heading [x](no.md)\n```\n## Next ##\n[ref]: https://example.org/x\n"
        arm("outline of Markdown: document, headings, inline, image and reference links; a fence is skipped",
            outline("d.md", md) == [(0, "document", "d.md"), (1, "heading", "h1 Top"), (3, "link", "setup.md#install"),
                                    (3, "link", "img/a.svg"), (8, "heading", "h2 Next"), (9, "link", "https://example.org/x")])
        arm("outline of HTML: a heading across lines and its links; a non-document prints nothing",
            outline("i.html", '<h2 id="a">One\n<b>two</b></h2>\n<a class="c" href="#a">x</a><img src="i.svg">') ==
            [(0, "document", "i.html"), (1, "heading", "h2 One two"), (3, "link", "#a"), (3, "link", "i.svg")]
            and outline("c/mod.py", files["c/mod.py"]) == [])
        same = [u[0] for u in units_of("docs/a.md", "\n\n" + files["docs/a.md"], "D6") if u[2] != "code"]
        arm("ids survive a line move", same == [u[0] for u in u6 if u[0].startswith("docs/a.md") and u[2] != "code"])
        # D5-s8-07 (#3770): escaped newline and unterminated non-template string keep line numbers exact.
        c_esc, _ = scan_c_like('a = "x\\\ny";\n// after esc\n', False)
        c_brk, _ = scan_c_like('a = "x\ny";\n// after brk\n', False)
        arm("scan_c_like preserves line numbers across escaped and line-broken strings",
            c_esc == [(3, "comment", "// after esc")] and c_brk == [(3, "comment", "// after brk")])
        # D5-s2-07 (#3761): --plant skips a leading file whose plant yields no D5 unit (README.md).
        u5_md = enumerate_units(root, ["docs/a.md", "c/card.js"], "D5")
        l5_md = "\n".join(["\t".join(HEADER)] + [f"{u[0]}\t{u[1]}\tno-claim\t-\t-\t-\t-" for u in u5_md])
        sink = []
        rc_skip = run_check(root, ["docs/a.md", "c/card.js"], "D5", l5_md, True, sink.append)
        arm("D5 --plant skips a non-yielding leading file and plants into the next yielding file",
            rc_skip == 0 and any("RESULT plant_refused=1" in s and "in c/card.js" in s for s in sink))
        u5_only_md = enumerate_units(root, ["docs/a.md"], "D5")
        l5_only_md = "\n".join(["\t".join(HEADER)] + [f"{u[0]}\t{u[1]}\tno-claim\t-\t-\t-\t-" for u in u5_only_md])
        sink = []
        rc_none = run_check(root, ["docs/a.md"], "D5", l5_only_md, True, sink.append)
        arm("D5 --plant still refuses when no file yields a planted unit",
            rc_none == 1 and any("RESULT plant_refused=0 planted_units=0 in docs/a.md" in s for s in sink))
    print("\n".join(results))
    print(f"text_ledger self-test: {len(results)} checks, {sum(r.startswith('   FAIL') for r in results)} failed")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", choices=["units", "check", "outline"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--dim", choices=["D5", "D6"])
    ap.add_argument("--root", default=".")
    ap.add_argument("--seat")
    ap.add_argument("--repo")
    ap.add_argument("--ref", default="HEAD")
    ap.add_argument("--plant", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        sys.exit(self_test())
    if not a.cmd or not a.dim and a.cmd != "outline":
        ap.error("units|check and --dim are required")
    args = list(a.args)
    ledger = args.pop(0) if a.cmd == "check" and args else None
    files = seat_files(a.seat, a.repo or a.root, a.ref) if a.seat else args
    if a.cmd == "outline":
        for f in files:
            for line, kind, t in outline(f, read(a.root, f)):
                print("\t".join([f, str(line), kind, " ".join(t.split())[:200]]))
        sys.exit(0)
    if a.cmd == "units":
        for uid, line, kind, t in enumerate_units(a.root, files, a.dim):
            print("\t".join([uid, str(line), kind, " ".join(t.split())[:200]]))
        sys.exit(0)
    if ledger is None:
        ap.error("check needs a ledger path")
    sys.exit(run_check(a.root, files, a.dim, Path(ledger).read_text(encoding="utf-8"), a.plant))


if __name__ == "__main__":
    main()
