#!/usr/bin/env python3
"""Prototype documentation map (probe only). Parts of documents -> facts of code, derived by machine.

library + CLI:  docmap.py census --repo R [--rev REV]
                docmap.py replay --repo R --n 200 --out replay.json
                docmap.py query  --repo R --commit SHA --doc FILE --text 'sentence'
Everything is read from git objects; nothing is checked out.
"""
import argparse, ast, collections, functools, hashlib, json, os, pickle, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

PKG = "custom_components/heatpump_optimizer/"
REPO = None
_cat = None


def git(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True, check=True).stdout.decode("utf-8", "replace")


def blob(sha):
    global _cat
    if _cat is None or _cat.poll() is not None:
        _cat = subprocess.Popen(["git", "-C", REPO, "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    _cat.stdin.write((sha + "\n").encode()); _cat.stdin.flush()
    n = int(_cat.stdout.readline().split()[2])
    d = _cat.stdout.read(n); _cat.stdout.read(1)
    return d.decode("utf-8", "replace")


@functools.lru_cache(8)
def tree(rev):
    out = {}
    for l in git("ls-tree", "-r", rev).splitlines():
        meta, p = l.split("\t", 1)
        m = meta.split()
        if m[1] == "blob":
            out[p] = m[2]
    return out


# ---------------------------------------------------------------- which documents, which code
def audience(p):
    if p == "README.md" or p in (PKG + "strings.json", PKG + "services.yaml"):
        return "user"
    if re.fullmatch(r"docs/(?!CONTRIBUTING|architecture|plan-|audit-|HANDOVER|backlog)[^/]+\.md", p):
        return "user"
    if re.fullmatch(r"blueprints/.*\.ya?ml", p):
        return "user"
    if p in ("CLAUDE.md", "docs/CONTRIBUTING.md", "docs/architecture.md", "tests/README.md", "dev/README.md"):
        return "dev"
    if re.match(r"(dev/governance/(rules|roles|dimensions)/|tools/.*\.md$|\.claude/(skills|workflows)/.*\.md$|dev/audit/README\.md)", p) and p.endswith(".md"):
        return "dev"
    return None


CODE = re.compile(r"(custom_components/.*\.(py|js|json|yaml)|tools/.*\.(py|sh|mjs|js|json)|tests/.*\.(py|sh|mjs|json)|"
                  r"\.github/workflows/.*\.yml|\.claude/workflows/.*\.(js|mjs|sh)|dev/governance/config/.*\.json)$")


def is_code(p):
    return bool(CODE.match(p)) and not p.startswith("tests/golden/") and "/translations/" not in p and audience(p) is None or p == PKG + "strings.json"


# ---------------------------------------------------------------- facts of one file: {(kind, name): hash}, refs: {string or NAME -> [symbol]}
def h(s):
    return hashlib.sha1(s.encode()).hexdigest()[:12]


def _strip(node):
    for n in ast.walk(node):
        b = getattr(n, "body", None)
        if isinstance(b, list) and b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) and isinstance(b[0].value.value, str):
            n.body = b[1:] or [ast.Pass()]
    return node


def _ids(x):
    if isinstance(x, ast.Name) and x.id.isupper():
        return x.id
    if isinstance(x, ast.Attribute) and x.attr.isupper():
        return x.attr
    if isinstance(x, ast.Constant) and isinstance(x.value, str) and re.fullmatch(r"[a-z][a-z0-9_]{3,60}", x.value):
        return x.value


def _stmts(n):
    """the simple statements of a function, and of a compound one its header alone"""
    for s in n.body:
        if hasattr(s, "body"):
            for a in ("test", "iter", "target", "subject"):
                if getattr(s, a, None) is not None:
                    yield getattr(s, a)
            for w in getattr(s, "items", ()):
                yield w.context_expr
            for a in ("body", "orelse", "finalbody"):
                if getattr(s, a, None):
                    yield from _stmts(type("B", (), {"body": getattr(s, a)}))
            for x in list(getattr(s, "handlers", ())) + list(getattr(s, "cases", ())):
                yield from _stmts(x)
        else:
            yield s


def _entries(v):
    """a table constant as its entries [(key, node dump, node)], or None when it is no table"""
    best = None
    for x in ast.walk(v):
        n = len(x.keys) if isinstance(x, ast.Dict) else len(x.elts) if isinstance(x, (ast.List, ast.Tuple, ast.Set)) else 0
        if n > 6 and (best is None or n > best[0]):
            best = (n, x)
    if not best:
        return None
    x, out = best[1], []
    for i, e in enumerate(x.keys if isinstance(x, ast.Dict) else x.elts):
        nodes = [q for q in (e, x.values[i] if isinstance(x, ast.Dict) else None) if q is not None]
        key = next((k for q in nodes for w in ast.walk(q) for k in [_ids(w)] if k and len(k) > 4 and not k.startswith("_")), None) or h("".join(map(ast.dump, nodes)))
        out.append((key, "".join(map(ast.dump, nodes)), nodes))
    return out


@functools.lru_cache(None)
def facts(sha, ext, slot):
    """slot: py | strings | other. Returns (facts, refs)"""
    src = blob(sha)
    f, refs = {}, collections.defaultdict(set)
    if ext == "py":
        try:
            t = _strip(ast.parse(src))
        except SyntaxError:
            return {("file", ""): h(src)}, {}

        def visit(body, pre):
            rest = []
            for n in body:
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    q = pre + n.name
                    f[("sym", q)] = h(ast.dump(n))
                    use = collections.defaultdict(list)
                    for st in _stmts(n):
                        d = None
                        for k in {_ids(x) for x in ast.walk(st)} - {None}:
                            d = d or h(ast.dump(st))
                            use[k].append(d)
                    for k, v in use.items():
                        refs[k].add(q); f[("use", q + "#" + k)] = h("".join(v))
                elif isinstance(n, ast.ClassDef):
                    visit(n.body, pre + n.name + ".")
                    sub = [x for x in n.body if not isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
                    f[("sym", pre + n.name)] = h("".join(map(ast.dump, n.bases + sub)))
                elif isinstance(n, (ast.Assign, ast.AnnAssign)):
                    for tg in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                        if isinstance(tg, ast.Name) and n.value is not None:
                            ent = _entries(n.value)
                            f[("const" if tg.id.isupper() else "sym", pre + tg.id)] = h(ast.dump(n.value)) if not ent else h(",".join(sorted(e[0] for e in ent)))
                            if ent:
                                for key, d, nodes in ent:
                                    nm = pre + tg.id + "[" + key + "]"
                                    f[("const", nm)] = h(d + f.get(("const", nm), ""))
                                    for q in nodes:
                                        for x in ast.walk(q):
                                            if _ids(x):
                                                refs[_ids(x)].add(nm)
                                continue
                            if tg.id.startswith("CONF_") and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str):
                                f[("conf", n.value.value)] = h(tg.id)
                            for x in ast.walk(n.value):
                                if isinstance(x, ast.Name) and x.id.isupper():
                                    refs[x.id].add(pre + tg.id)
                                elif isinstance(x, ast.Constant) and isinstance(x.value, str) and re.fullmatch(r"[a-z][a-z0-9_]{3,60}", x.value):
                                    refs[x.value].add(pre + tg.id)
        visit(t.body, "")
    elif slot == "strings":
        def leaf(o, path):
            if isinstance(o, dict):
                for k, v in o.items():
                    leaf(v, path + (k,))
            elif isinstance(o, str):
                f[("string", ".".join(path))] = h(o)
                if len(path) > 2 and path[-2] in ("data", "menu_options") or path[-1] in ("name", "title"):
                    refs["label:" + re.sub(r"\s*\([^)]*\)\s*$", "", o).strip()].add(".".join(path))
        try:
            leaf(json.loads(src), ())
        except ValueError:
            pass
    elif ext in ("js", "mjs", "sh"):
        s = re.sub(r"(?m)^\s*(//|#(?!!)|\*|/\*).*$", "", src)
        cut = list(re.finditer(r"(?m)^(?:export\s+)?(?:async\s+)?(?:function\s+([\w$]+)|(?:const|let|var|class)\s+([\w$]+)|([\w]+)\s*\(\)\s*\{|([A-Z_]{4,})=)|^  (?:static\s+|async\s+)*([\w$]+)\([^)]*\)\s*\{", s))
        for a, b in zip(cut, cut[1:] + [None]):
            nm = next(g for g in a.groups() if g)
            body = re.sub(r"\s+", "", s[a.start():b.start() if b else len(s)])
            f[("const" if nm.isupper() else "sym", nm)] = h(body + f.get(("sym", nm), ""))
            raw = s[a.start():b.start() if b else len(s)]
            for m in re.finditer(r"""(?:(\w+):\s*)?["'`]([A-Z][^"'`\n$]{3,70})["'`]""", raw):
                if m[1]:
                    f[("string", "js." + m[1])] = h(m[2])
                if m[1] or len(raw) < 20000:
                    refs["jslabel:" + m[2].strip(" .:")].add(m[1] and "key:" + m[1] or nm)
            for m in re.finditer(r"""["'`]([a-z][a-zA-Z0-9_.]{4,50})["'`]""", raw):
                if len(raw) < 20000:
                    refs["js:" + m[1]].add(nm)
    elif ext == "json":
        try:
            o = json.loads(src)
            if isinstance(o, dict):
                for k, v in o.items():
                    f[("key", k)] = h(json.dumps(v, sort_keys=True))
        except ValueError:
            pass
    elif ext in ("yml", "yaml"):
        cur, buf = None, collections.defaultdict(list)
        ind = 2 if re.search(r"(?m)^jobs:", src) else 0
        for l in src.splitlines():
            m = re.match(r"^(\s*)([\w-]+):", l)
            if m and len(m[1]) in (0, ind):
                cur = m[2]
            if cur and l.strip() and not l.strip().startswith("#"):
                buf[cur].append(l.strip())
        for k, v in buf.items():
            f[("key", k)] = h("\n".join(v))
    f[("file", "")] = h(src)
    return f, {k: sorted(v) for k, v in refs.items()}


def file_facts(p, sha):
    ext = p.rsplit(".", 1)[-1]
    return facts(sha, ext, "strings" if p == PKG + "strings.json" else "other")


@functools.lru_cache(6)
def vocab(rev):
    """name -> set of fact ids (path, kind, name) a text may mean by it; string -> symbols that use it."""
    names, refs, labels, paths = (collections.defaultdict(set) for _ in range(4))
    for p, s in tree(rev).items():
        if not is_code(p):
            continue
        base = p.rsplit("/", 1)[-1]
        paths[base].add(p); paths[p].add(p)
        prod = p.startswith("custom_components/")
        f, r = file_facts(p, s)
        for kind, nm in f:
            if kind in ("sym", "const", "key") and len(nm) > 3 and "[" not in nm:
                last = nm.rsplit(".", 1)[-1]
                names[last].add((p, kind, nm))
                if last != nm:
                    names[nm].add((p, kind, nm))
            elif kind == "conf":
                names[nm].add((p, kind, nm))
        if prod:
            for k, v in r.items():
                if k.startswith("js"):
                    refs[k] |= {q if q.startswith("key:") else (p, "const" if q.isupper() else "sym", q) for q in v}
                elif k.startswith("label:"):
                    for path in v:
                        labels[k[6:]].add(path)
                else:
                    refs[k] |= {(p, "const" if "[" in q or q.rsplit(".", 1)[-1].isupper() else "sym", q) for q in v}
    return names, refs, labels, paths


# ---------------------------------------------------------------- parts of one document
@functools.lru_cache(None)
def parts(sha, p):
    """[(kind, id, first line, text)] kind: para | row | string"""
    src, out = blob(sha), []
    if p.endswith("strings.json"):
        def leaf(o, path):
            if isinstance(o, dict):
                for k, v in o.items():
                    leaf(v, path + (k,))
            elif isinstance(o, str) and (len(o) > 60 or path[-1] == "description" or "data_description" in path):
                out.append(("string", ".".join(path), 0, o))
        try:
            leaf(json.loads(src), ())
        except ValueError:
            pass
        return out
    if p.endswith((".yaml", ".yml")):
        for m in re.finditer(r"(?m)^(\s*)(description|name):\s*(.*(?:\n\1\s+.*)*)", src):
            if len(m[3]) > 40:
                out.append(("string", f"{m[2]}@{h(m[3])}", src.count("\n", 0, m.start()) + 1, m[3]))
        return out
    head, buf, start, fence = "", [], 0, False

    def flush():
        nonlocal buf
        if buf:
            t = " ".join(x.strip() for x in buf)
            out.append(("para", head, start, t))
            buf = []
    for i, l in enumerate(src.splitlines(), 1):
        if l.lstrip().startswith("```"):
            fence = not fence
        if not fence and re.match(r"#{1,6} ", l):
            flush(); head = l.strip("# ").strip()
            continue
        if not l.strip() and not fence:
            flush(); continue
        if not fence and l.lstrip().startswith("|"):
            flush()
            if not re.fullmatch(r"[\s|:-]+", l):
                out.append(("row", head, i, l))
            continue
        if not fence and re.match(r"\s*([-*]|\d+\.) ", l):
            flush()
        if not buf:
            start = i
        buf.append(l)
    flush()
    return out


WORD = re.compile(r"[\w°%€²³/().+&,'’:-]+")
TICK = re.compile(r"`([^`\n]{3,90})`")


@functools.lru_cache(None)
def cand(text):
    """(names, paths, label n-grams) the text mentions; no vocabulary needed, so it is cached over all merges"""
    nm, pt = set(), set()
    for t in TICK.findall(text):
        t = t.strip()
        for w in re.findall(r"[\w./-]+", t):
            w = w.strip(".-/")
            if re.search(r"\.(py|js|mjs|sh|json|ya?ml)$", w):
                pt.add(w); pt.add(w.rsplit("/", 1)[-1])
            elif re.fullmatch(r"[\w.]+", w) and len(w) > 3 and ("_" in w or "." in w or w.isupper() or re.search(r"[a-z][A-Z]", w) or w == t.strip("()")):
                nm.add(w); nm.add(w.rsplit(".", 1)[-1])
                if re.match(r"(sensor|climate|switch|button|binary_sensor|datetime)\.", w):
                    nm.add(re.sub(r"^\w+\.(heat_pump_optimizer_)?", "", w))
    grams = set()
    clean = re.sub(r"[*`\"“”|>]|&quot;", " ", text)
    for seg in re.split(r"[.;:!?]\s|\s→\s|\s{2,}|,\s", clean):
        ws = seg.split()
        for i in range(len(ws)):
            if ws[i][:1].isupper():
                for n in range(2, 9):
                    if i + n <= len(ws):
                        grams.add(" ".join(ws[i:i + n]).strip(".,;:()"))
    for b in re.findall(r"\*\*([^*]{4,80})\*\*", text):
        grams.add(b.strip(" .:"))
    return nm, pt, grams


MAXREF = 12  # a string used by more symbols than this names nothing in particular


def mapping(kind, pid, text, v):
    """(files, symbols, consts) of one part under vocabulary v; each an id set"""
    names, refs, labels, paths = v
    nm, pt, grams = cand(text)
    files, syms, consts, uses = set(), set(), set(), set()

    def add(k, r):
        for fid in r:
            if isinstance(fid, str):
                continue
            (consts if fid[1] == "const" else syms).add(fid)
            uses.add(fid if fid[1] == "const" or fid[0].endswith(".js") else (fid[0], "use", fid[2] + "#" + k))
    for w in pt:
        c = paths.get(w, ())
        if len(c) <= 3:
            files |= set(c)
    keys, direct = set(), set()
    if kind == "string":
        seg = pid.split(".")
        if "data_description" in seg or "data" in seg:
            keys.add(seg[-1])
        elif seg[0] in ("entity", "services", "issues", "exceptions") and len(seg) > 2:
            keys.add(seg[2] if seg[0] == "entity" else seg[1])
            if seg[0] == "services" and "fields" in seg:
                keys.add(seg[seg.index("fields") + 1])
        elif "step" in seg:
            keys.add(seg[seg.index("step") + 1])
    for g in grams:
        for path in labels.get(g, ()):
            seg = path.split(".")
            consts.add((PKG + "strings.json", "string", path))
            keys.add(seg[-1] if seg[-1] not in ("name", "title") else seg[-2])
    for w in nm:
        for fid in names.get(w, ()):
            if len(names[w]) > 6:
                break
            (consts if fid[1] in ("const", "key", "conf") else syms).add(fid)
            direct.add(fid)
            if fid[1] == "conf":
                keys.add(w)
        if w in refs and w not in names:
            keys.add(w)
    for k in keys:
        up = k.upper()
        for c in ("CONF_" + up, "DEFAULT_" + up, "MIN_" + up, "MAX_" + up, up):
            for fid in names.get(c, ()):
                consts.add(fid)
            r = refs.get(c, ())
            if c.startswith(("CONF_", "DEFAULT_")) and 0 < len(r) <= MAXREF:
                add(c, r)
        r = refs.get(k, ())
        if 0 < len(r) <= MAXREF:
            add(k, r)
    for g in grams:
        r = refs.get("jslabel:" + g, ())
        if 0 < len(r) <= 6:
            add("", r)
            for x in r:
                if isinstance(x, str):
                    r2 = refs.get("js:" + x[4:], ())
                    consts.add((PKG + "www/heatpump-optimizer-card.js", "string", "js." + x[4:]))
                    if len(r2) <= 6:
                        add("", r2)
    uses |= direct | consts
    files |= {x[0] for x in syms | consts if x[0] != PKG + "strings.json"}
    return files, syms | consts, consts, uses


def changed(a, b):
    """ids changed between two revisions: (files by bytes, facts by meaning and by NAME so that a pure move is silent)"""
    ta, tb = tree(a), tree(b)
    fl = {p for p in ta.keys() | tb.keys() if ta.get(p) != tb.get(p) and is_code(p)}
    before, after = collections.defaultdict(set), collections.defaultdict(set)
    ids = collections.defaultdict(set)
    for p in fl:
        for t, side in ((ta, before), (tb, after)):
            if p in t:
                for (k, n), x in file_facts(p, t[p])[0].items():
                    if k != "file":
                        side[(k, n)].add(x); ids[(k, n)].add((p, k, n))
    ch = set()
    for key in ids:
        if before[key] != after[key]:
            ch |= ids[key]
    return fl, ch


def docs(rev):
    return [(p, s, audience(p)) for p, s in tree(rev).items() if audience(p)]


def fire(a, b):
    """every part at `a` that the change a..b reaches, per grain; edited = the part's text is gone at b"""
    fl, ch = changed(a, b)
    res = []
    if not fl:
        return res, 0, 0
    v, tb = vocab(a), tree(b)
    for p, s, aud in docs(a):
        bt = None
        for kind, pid, line, text in parts(s, p):
            F, S, C, N = mapping(kind, pid, text, v)
            g = ("F" if F & fl else "") + ("S" if S & ch else "") + ("C" if C & ch else "") + ("N" if N & ch else "")
            if g:
                if bt is None:
                    bt = {x[3] for x in parts(tb[p], p)} if p in tb else set()
                res.append(dict(doc=p, aud=aud, kind=kind, id=pid, line=line, text=text, grain=g, edited=text not in bt,
                                hit=sorted({f"{x[0].rsplit('/',1)[-1]}:{x[2]}" for x in (S | N) & ch})[:12], nF=len(F & fl)))
    return res, len(fl), len(ch)


def _one(arg):
    global REPO
    REPO, sha = arg
    try:
        r, nf, nc = fire(sha + "^1", sha)
    except subprocess.CalledProcessError:
        return sha, None, 0, 0
    return sha, r, nf, nc


def merges(n, rev="origin/main"):
    return [l.split("\t") for l in git("log", "--first-parent", f"-{n}", "--format=%H\t%cs\t%s", rev).splitlines()]


def main():
    global REPO
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd"); ap.add_argument("--repo", default="."); ap.add_argument("--rev", default="origin/main")
    ap.add_argument("--n", type=int, default=200); ap.add_argument("--out"); ap.add_argument("--commit"); ap.add_argument("--doc"); ap.add_argument("--text")
    a = ap.parse_args(); REPO = os.path.abspath(a.repo)
    if a.cmd == "census":
        v = vocab(a.rev); c = collections.defaultdict(collections.Counter); size = collections.Counter()
        for p, s, aud in docs(a.rev):
            for kind, pid, line, text in parts(s, p):
                F, S, C, N = mapping(kind, pid, text, v)
                k = (aud, kind); c[k]["parts"] += 1
                c[k]["file"] += bool(F); c[k]["symbol"] += bool(S); c[k]["const"] += bool(C); c[k]["unmapped"] += not (F or S or C)
                size[aud + " symbol edges"] += len(S); size[aud + " file edges"] += len(F); size[aud + " const edges"] += len(C); size[aud + " statement edges"] += len(N)
        for k in sorted(c):
            print(k, dict(c[k]))
        print(dict(size))
    elif a.cmd == "replay":
        ms = merges(a.n, a.rev); out = []
        with ProcessPoolExecutor() as ex:
            for (sha, r, nf, nc), m in zip(ex.map(_one, [(REPO, m[0]) for m in ms], chunksize=max(1, len(ms) // (os.cpu_count() * 3))), ms):
                out.append(dict(sha=sha, date=m[1], subject=m[2], fired=r, files=nf, facts=nc))
        json.dump(out, open(a.out, "w")); print(len(out), "merges", sum(o["fired"] is None for o in out), "unread")
    elif a.cmd == "query":
        r, nf, nc = fire(a.commit + "^1", a.commit)
        print(nf, nc, len(r))
        for x in r:
            if (not a.doc or x["doc"] == a.doc) and (not a.text or a.text in x["text"]):
                print(json.dumps(x)[:700])


if __name__ == "__main__":
    main()
