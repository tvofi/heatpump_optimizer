"""Score vector of a tree plus each arm's local contribution, from one run.

    arms.py one ROOT [--repo REPO] [--plain]
    arms.py batch REPO TREES.txt OUTDIR [--shard i/n] [--plain]

The metrics are the scorer's own (REPO/tools/audit/archscore and REPO/tests/structure.py); this file
only wraps them to keep what passes through. --repo defaults to the current directory. --plain turns
every speed-up off. TREES.txt lines are ``<package-tree-sha> <commit>``.

What a local value counts:
  duplication_copies   clone-class MEMBERS written in the function (vector: members less one per class)
  shape_copies, literal_clone_copies, card_clone_copies, card_rule_copies   class members in the function
  coordinator_multiassigned_attrs   multi-writer attributes the function writes
  coordinator_private_reach         reach sites, a write weighing 3
  family_splits, family_orphan_overrides   whole tree: in "module" only
"""
from __future__ import annotations

import argparse
import ast
import gc
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import traceback
from collections import Counter, deque
from pathlib import Path

PKG = "custom_components/heatpump_optimizer"
MODULE = "<module>"
FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


# ---------------------------------------------------------------- faster stdlib walks, same order
def _iter_child_nodes(node):
    for name in node._fields:
        v = getattr(node, name, None)
        if isinstance(v, ast.AST):
            yield v
        elif isinstance(v, list):
            for x in v:
                if isinstance(x, ast.AST):
                    yield x


def _walk(node, AST=ast.AST):
    todo = deque((node,))
    pop, push = todo.popleft, todo.append
    while todo:
        node = pop()
        for name in node._fields:
            v = getattr(node, name, None)
            if isinstance(v, list):
                for x in v:
                    if isinstance(x, AST):
                        push(x)
            elif isinstance(v, AST):
                push(v)
        yield node


def sha(*parts: bytes) -> str:
    h = hashlib.sha1()
    for p in parts:
        h.update(str(len(p)).encode() + b":" + p)
    return h.hexdigest()


# ---------------------------------------------------------------- the flattened tree's functions
class Index:
    """Outermost functions of the tree the scorer really read."""

    def __init__(self, pkgdir: Path, complexity):
        self.spans, self.quals, self.size, self.trees, self.hashes = {}, {}, {}, {}, {}
        for p in sorted(pkgdir.rglob("*.py")):
            rel = p.relative_to(pkgdir).as_posix()
            raw = p.read_bytes()
            tree = ast.parse(raw.decode())
            self.trees[rel], self.hashes[str(p)] = tree, sha(raw)
            spans, inside = [], set()
            total_cc = [0]

            def visit(node, prefix):
                for c in ast.iter_child_nodes(node):
                    if isinstance(c, FUNCS):
                        q = prefix + c.name
                        first = min([c.lineno] + [d.lineno for d in c.decorator_list])
                        spans.append((first, c.end_lineno, q, c))
                        nodes = list(ast.walk(c))
                        inside.update(map(id, nodes))
                        cc = sum(complexity(n) for n in nodes if isinstance(n, FUNCS))
                        total_cc[0] += cc
                        stmts = sum(isinstance(n, ast.stmt) for n in nodes) - 1
                        key = f"{rel}::{q}"
                        old = self.size.get(key, [0, 0, 0])
                        self.size[key] = [old[0] + c.end_lineno - first + 1, old[1] + stmts, old[2] + cc]
                    elif isinstance(c, ast.ClassDef):
                        visit(c, f"{prefix}{c.name}.")
                    else:
                        visit(c, prefix)
            visit(tree, "")
            self.spans[rel] = spans
            self.quals[rel] = {s[2] for s in spans}
            lines = raw.decode().count("\n")
            covered = set()
            for a, b, *_ in spans:
                covered.update(range(a, b + 1))
            stmts = sum(isinstance(n, ast.stmt) for n in ast.walk(tree))
            outside = sum(isinstance(n, ast.stmt) and id(n) not in inside for n in ast.walk(tree))
            self.size[f"{rel}::{MODULE}"] = [lines - len(covered), outside, 0]
            self.size[rel] = [lines, stmts, total_cc[0]]

    def at(self, rel: str, line: int) -> str:
        for a, b, q, _ in self.spans.get(rel, ()):
            if a <= line <= b:
                return f"{rel}::{q}"
        return f"{rel}::{MODULE}"

    def named(self, rel: str, qual: str) -> str:
        """``Cls.fn.nested`` or ``Cls.fn@12`` to the outermost function's key."""
        qual = qual.split("@")[0]
        have = self.quals.get(rel, ())
        parts = qual.split(".")
        for n in range(1, len(parts) + 1):
            q = ".".join(parts[:n])
            if q in have:
                return f"{rel}::{q}"
        for q in sorted(have):
            if q.endswith("." + qual):
                return f"{rel}::{q}"
        return f"{rel}::{MODULE}"

    def qual(self, qual: str) -> str:
        """``mod:Cls.fn``."""
        mod, _, name = qual.partition(":")
        return self.named(file_of(mod), name)

    def dotted(self, name: str) -> str:
        """``mod.Cls.fn``."""
        parts = name.split(".")
        for n in range(len(parts) - 1, 0, -1):
            rel = "/".join(parts[:n]) + ".py"
            if rel in self.spans:
                return self.named(rel, ".".join(parts[n:]))
        return f"{name}::{MODULE}"

    def by_base(self, base: str, line: int) -> str:
        rels = [r for r in self.spans if r.rsplit("/", 1)[-1] == base]
        return self.at(rels[0] if rels else base, line)


def file_of(mod: str) -> str:
    return mod.replace(".", "/") + ".py"


def strip(rel: str) -> str:
    return rel[len(PKG) + 1:] if rel.startswith(PKG + "/") else rel


class Arms:
    """The wrappers, the speed-up caches and one worker's state."""

    def __init__(self, repo: Path, plain: bool = False):
        self.plain = plain
        repo = repo.resolve()
        if not plain:
            ast.walk, ast.iter_child_nodes = _walk, _iter_child_nodes
        sys.path.insert(0, str(repo / "tools" / "audit"))
        from archscore import vector  # noqa: PLC0415
        self.V, self.K, self.C = vector, vector.K, vector.C
        self.cap: dict = {}
        self.done: dict = {}       # package input hash -> output
        self.card_memo: dict = {}  # www hash -> (result, full lists)
        self.forms: dict = {}
        self.shapes: dict = {}
        self._wrap()

    # ------------------------------------------------------------ wrapping
    def _keep(self, owner, name, key, pick=lambda args, out: out):
        orig = getattr(owner, name)

        def wrapped(*a, **kw):
            out = orig(*a, **kw)
            self.cap[key] = pick(a, out)
            return out
        setattr(owner, name, wrapped)

    def _wrap(self):
        V, K, C = self.V, self.K, self.C
        flatten = K.flatten

        def flat(src, dst, inline=True):
            n = flatten(src, dst, inline)
            self.cap["flat"] = Path(dst) / PKG
            self.cap["index"] = Index(self.cap["flat"], self.complexity)
            self.cap["card_files"] = self._card(self.cap["flat"])
            return n
        K.flatten = flat

        load = V.load_structure
        self.complexity = load(Path(".")).cyclomatic_complexity

        def load_structure(root):
            S = load(root)
            self._keep(S, "coordinator_writers", "writers")
            self._keep(S, "measure", "tables", lambda a, out: out["tables"])
            if not self.plain:
                self._trim(S)
            return S
        V.load_structure = load_structure

        for mod, key in ((V.hub_solve_writes, "hub"), (V.shared_inplace_writes, "shared"),
                         (V.public_surface, "public"), (V.layering, "layering"),
                         (V.family_splits, "family"), (V.footprint, "footprint")):
            self._keep(mod, "measure", key)
        self._keep(V.footprint, "coord_footprint", "fp_pkg", lambda a, out: a[0])
        self._keep(V.footprint, "params_over_10_sites", "params")
        self._keep(V.literal_clones, "specs", "literal")
        self._keep(V.shapes, "classes", "shape")
        returned = V.untyped_payload_keys.Flow.returned_keys
        producer = f"{C.COORD_MODULE}:{C.COORD_CLASS}._async_update_data"

        def returned_keys(flow, qual, stack=frozenset()):
            out = returned(flow, qual, stack)
            if qual == producer and not stack:
                self.cap["produced"] = out[0]
            return out
        V.untyped_payload_keys.Flow.returned_keys = returned_keys
        card = V.card
        self._keep(card, "clone_copies", "card_clone")
        self._keep(card, "rule_copies", "card_rule")
        self._keep(card, "dead_definitions", "card_dead")
        measure_card = card.measure

        def card_measure(root):
            key = self._hash(Path(root) / PKG, "www/*.js")
            if not self.plain and key in self.card_memo:
                out, lists = self.card_memo[key]
                self.cap.update(lists)
                return out
            out = measure_card(root)
            self.card_memo = {key: (out, {k: self.cap.get(k, []) for k in
                                          ("card_clone", "card_rule", "card_dead")})}
            return out
        card.measure = card_measure
        if not self.plain:
            self._memoise()

    def _trim(self, S):
        """Skip structure.py rows the vector never reads, and cache the role roots."""
        S.in_function_copies = lambda trees, *a, **kw: []
        S.unloaded_package_imports = lambda trees: []
        S.class_excess = lambda trees, helpers: (0, [])
        S.module_excess = lambda trees: 0
        S.const_names_read = lambda tree: set()
        R = S.CoordinatorRoles
        init, roots = R.__init__, R.roots

        def new_init(this, pkg):
            init(this, pkg)
            this._cache = {}

        def cached(this, fid):
            memo = getattr(this, "_cache", None)
            if memo is None:  # still propagating
                return roots(this, fid)
            if fid not in memo:
                memo[fid] = frozenset(roots(this, fid))
            return set(memo[fid])
        R.__init__, R.roots = new_init, cached

    def _memoise(self):
        """Per-file-content caches of the two costly pure helpers."""
        K, C, shapes = self.K, self.C, self.V.shapes

        def mark(tree, digest):
            for n in ast.walk(tree):
                if isinstance(n, ast.stmt):
                    n._file = digest

        gapped, form = K.gapped_clones, K._statement_form

        def gapped_clones(S, trees, gap=None):
            for path, tree in trees:
                mark(tree, self.cap["index"].hashes[str(path)])
            return gapped(S, trees, gap)

        def statement_form(S, s, local, modalias):
            key = (s._file, s.lineno, s.col_offset, s.end_lineno, s.end_col_offset,
                   frozenset(local), frozenset(modalias))
            hit = self.forms.get(key)
            if hit is None:
                hit = self.forms[key] = form(S, s, local, modalias)
            return hit
        K.gapped_clones, K._statement_form = gapped_clones, statement_form

        classes, shape = shapes.classes, shapes.shape

        def classes_marked(root):
            for m in C.load(str(root)).mods.values():
                mark(m.tree, self.cap["index"].hashes[str(m.path)])
            return classes(root)

        def cached_shape(fn, floor=None, modalias=frozenset()):
            key = (fn._file, fn.lineno, fn.col_offset, fn.end_lineno, floor, modalias)
            if key not in self.shapes:
                self.shapes[key] = shape(fn, floor, modalias)
            return self.shapes[key]
        shapes.classes, shapes.shape = classes_marked, cached_shape

    # ------------------------------------------------------------ one tree
    @staticmethod
    def _hash(pkgdir: Path, *globs: str) -> str:
        parts = []
        for g in globs:
            for p in sorted(pkgdir.glob(g)):
                parts += [p.relative_to(pkgdir).as_posix().encode(), p.read_bytes()]
        return sha(*parts)

    def one(self, root: Path) -> dict:
        key = self._hash(Path(root) / PKG, "**/*.py", "www/*.js", "translations/*.json")
        if not self.plain and key in self.done:
            return self.done[key]
        self.cap = {}
        # the collector only costs time while the parse trees are all alive
        if not self.plain:
            gc.disable()
        try:
            vector = self.V.measure(Path(root))
            out = self._local(vector)
        finally:
            live = set(self.cap.get("index").hashes.values()) if self.cap.get("index") else set()
            self.forms = {k: v for k, v in self.forms.items() if k[0] in live}
            self.shapes = {k: v for k, v in self.shapes.items() if k[0] in live}
            self.cap = {}
            self.C.load.cache_clear()
            self.C.reset_caches()
            gc.enable()
            gc.collect()
        self.done = {**dict(list(self.done.items())[-7:]), key: out}
        return out

    def _card(self, pkgdir: Path):
        """Tokens of the card files: the functions and dead names per file."""
        card = self.V.card
        toks, files = [], []
        for p in sorted((pkgdir / "www").glob("*.js")):
            own = card.tokenize(p.read_text(), True)
            files.append((f"www/{p.name}", len(toks), len(toks) + len(own), own))
            toks += own

        def file_at(i):
            return next(rel for rel, a, b, _ in files if a <= i < b)
        fns = [(name, file_at(start), end - start + 1) for name, start, _b, end in card.functions(toks)]
        return files, fns

    def _local(self, vector: dict) -> dict:
        cap, ix = self.cap, self.cap["index"]
        arms = list(self.V.SCORE_METRICS) + list(self.V.GATE_ONLY)
        local = {a: Counter() for a in arms}
        whole = {a: Counter() for a in ("family_splits", "family_orphan_overrides")}
        size = dict(ix.size)

        def add(arm, key, n=1):
            local[arm][key] += n

        t = cap.get("tables")
        if t:
            for group in t["clones"]:
                for rel, _name, line in group:
                    add("duplication_copies", ix.at(strip(rel), line))
            for group in t["import_cycles"]:
                for mod in group:
                    add("import_cycle_modules", f"{file_of(mod)}::{MODULE}")
            for rel, line, _member, kind, _fn in t["private_reach"]:
                add("coordinator_private_reach", ix.at(strip(rel), line), 3 if kind == "write" else 1)
            for rel, _cls, _name, line in t["dead_methods"]:
                add("dead_members", ix.at(strip(rel), line))
            for rel, line, name in t["dead_symbols"]:
                rel = strip(rel)
                add("dead_members", f"{rel}::{name}" if name in ix.quals.get(rel, ()) else f"{rel}::{MODULE}")
        for where in cap.get("writers", {}).values():
            if len(where) > 1:
                for key in {ix.qual(w) for w in where}:
                    add("coordinator_multiassigned_attrs", key)
        if "hub" in cap:
            for s in cap["hub"]["details"]["sites"]:
                base, line = s.split(" ")[0].split(":")
                add("hub_solve_writes", ix.by_base(base, int(line)))
        if "shared" in cap:
            for s in cap["shared"]["details"]["sites"]:
                base, line = s.split(" ")[0].split(":")
                add("shared_inplace_writes", ix.by_base(base, int(line)))
            for s in cap["shared"]["details"]["borrow_restore"]:
                add("shared_inplace_writes", ix.qual(s.split(" ")[0]))
        for _k, (typed, origin) in cap.get("produced", {}).items():
            if not typed:
                base, _, line = origin.partition(":")
                add("untyped_payload_keys", ix.by_base(base, int(line)) if line else
                    ix.named("coordinator.py", f"{self.C.COORD_CLASS}._async_update_data"))
        if "public" in cap:
            for name in cap["public"]["details"]["unused_names"]:
                add("public_unused", ix.dotted(name))
        for site in cap.get("params", ()):
            add("params_over_10", ix.dotted(site))
        for members in cap.get("literal", {}).values():
            for mod, line in members:
                add("literal_clone_copies", ix.at(file_of(mod), line))
        for group in cap.get("shape", ()):
            for member in group:
                add("shape_copies", ix.qual(member))
        self._footprint(add)
        self._layering(add, ix)
        self._tripwires(add, ix)
        self._card_arms(add, size)
        fam = cap.get("family")
        if fam:
            for lang in ("en", "sv"):
                n = len(fam["details"][f"declared_split_{lang}"])
                if n:
                    whole["family_splits"][f"translations/{lang}.json"] += n
        if vector.get("family_orphan_overrides"):
            whole["family_orphan_overrides"]["const.py"] = vector["family_orphan_overrides"]

        module, check = {}, {}
        for arm in arms:
            m = Counter(whole.get(arm, {}))
            for key, n in local[arm].items():
                m[key.split("::")[0]] += n
            module[arm] = dict(sorted(m.items()))
            total = None if arm in ("duplication_copies", "coordinator_multiassigned_attrs") \
                or vector.get(arm) is None else sum(m.values())
            check[arm] = [total, vector.get(arm)]
        return {"vector": vector, "size": dict(sorted(size.items())),
                "local": {a: dict(sorted(local[a].items())) for a in arms},
                "module": module, "check": check}

    def _footprint(self, add):
        """Method and charged-function logic statements; the class's own rest is module level."""
        cap, fpm = self.cap, self.V.footprint
        if "footprint" not in cap:
            return
        pkg = cap["fp_pkg"]
        ix = cap["index"]
        cls = pkg.classes[pkg.coord_key].node
        rel = file_of(self.C.COORD_MODULE)
        rest = fpm.logic_stmts(cls)
        for s in cls.body:
            if isinstance(s, FUNCS):
                n = fpm.logic_stmts(s)
                rest -= n
                if n:
                    add("coord_footprint", f"{rel}::{cls.name}.{s.name}", n)
        if rest:
            add("coord_footprint", f"{rel}::{MODULE}", rest)
        for entry in cap["footprint"]["charged"]:
            name, n = entry.rsplit(":", 1)
            if int(n):
                add("coord_footprint", ix.dotted(name), int(n))

    def _layering(self, add, ix):
        if "layering" not in self.cap:
            return
        d = self.cap["layering"]["details"]
        for v in d["violations"]:
            add("layer_violations", f"{file_of(v.split(' ')[0])}::{MODULE}")
        for v in d["unused_boundary_imports"]:
            add("unused_boundary_imports", f"{file_of(v.split(':')[0])}::{MODULE}")
        for c in d["crossings"]:
            src, target = c.split(" -> ")
            rel, name = file_of(src), target.rsplit(".", 1)[-1]
            holders = set()
            for n in ast.walk(ix.trees[rel]):
                if (isinstance(n, ast.Attribute) and n.attr == name) \
                        or (isinstance(n, ast.alias) and n.name.split(".")[-1] == name) \
                        or (isinstance(n, ast.Constant) and n.value == name):
                    holders.add(ix.at(rel, n.lineno))
            add("private_cross_module", holders.pop() if len(holders) == 1 else f"{rel}::{MODULE}")

    def _tripwires(self, add, ix):
        K = self.K
        for arm, fn in (("reflective_writes", K.reflective_writes),
                        ("computed_attr_access", K.computed_attr_access)):
            total = 0
            for rel, tree in ix.trees.items():
                if "/" in rel:  # the scorer reads top-level modules only
                    continue
                whole = fn({"m": tree})
                total += whole
                for _a, _b, q, node in ix.spans[rel]:
                    n = fn({"m": node})
                    if n:
                        add(arm, f"{rel}::{q}", n)
                        whole -= n
                if whole:
                    add(arm, f"{rel}::{MODULE}", whole)
            assert total == self._expect(arm, total), arm
        top = {r: t for r, t in ix.trees.items() if "/" not in r}
        loaded = set()
        for t in top.values():
            for x in ast.walk(t):
                if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load):
                    loaded.add(x.id)
                elif isinstance(x, ast.Attribute):
                    loaded.add(x.attr)
                elif isinstance(x, ast.ImportFrom):
                    loaded |= {a.name for a in x.names}
        total = 0
        for rel, t in top.items():
            for s in t.body:
                tg = s.targets if isinstance(s, ast.Assign) else [s.target] if isinstance(s, ast.AnnAssign) else []
                for x in tg:
                    if isinstance(x, ast.Name) and x.id.startswith("_") and not x.id.startswith("__") \
                            and x.id not in loaded:
                        add("unread_private_globals", f"{rel}::{MODULE}")
                        total += 1
        assert total == K.unread_private_globals({r[:-3]: t for r, t in top.items()})

    def _expect(self, arm, total):
        fn = getattr(self.K, arm)
        return fn({r: t for r, t in self.cap["index"].trees.items() if "/" not in r})

    def _card_arms(self, add, size):
        files, fns = self.cap["card_files"]
        for rel, _a, _b, toks in files:
            size[rel] = len(toks)
        for name, rel, n in fns:
            size[f"{rel}::{name}"] = size.get(f"{rel}::{name}", 0) + n

        def key(member):
            unit = member.split(":")[0]
            if "@" not in unit:  # the module's own code spans every card file
                return f"{files[0][0] if len(files) == 1 else 'www/*.js'}::{MODULE}"
            name, rel, _n = fns[int(unit.rsplit("@", 1)[1])]
            return f"{rel}::{name}"
        for arm, cap in (("card_clone_copies", "card_clone"), ("card_rule_copies", "card_rule")):
            for group in self.cap.get(cap, ()):
                for member in group:
                    add(arm, key(member))
        for name in self.cap.get("card_dead", ()):
            rel = next(r for r, _a, _b, toks in files if name in toks)
            add("card_dead_definitions", f"{rel}::{name}")


def write_atomic(path: Path, text: str):
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-")
    with os.fdopen(fd, "w") as fh:
        fh.write(text)
    os.replace(tmp, path)


def materialise(repo: Path, commit: str, dst: Path):
    git = subprocess.Popen(["git", "-C", str(repo), "archive", "--format=tar", commit, "--", PKG],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    tar = subprocess.run(["tar", "-x", "-C", str(dst)], stdin=git.stdout, capture_output=True)
    git.stdout.close()
    err = git.stderr.read().decode()
    if git.wait() or tar.returncode:
        raise RuntimeError(f"git archive {commit}: {err}{tar.stderr.decode()}")


def batch(arms: Arms, repo: Path, listing: Path, outdir: Path, shard: str):
    """Shard i of n (0-based) is the i-th contiguous run of the list, so neighbours share caches."""
    i, n = map(int, shard.split("/"))
    rows = [line.split() for line in listing.read_text().splitlines() if line.strip()]
    outdir.mkdir(parents=True, exist_ok=True)
    for tree, commit in rows[len(rows) * i // n: len(rows) * (i + 1) // n]:
        out = outdir / f"{tree}.json"
        if out.exists():
            continue
        t0 = time.perf_counter()
        try:
            with tempfile.TemporaryDirectory(prefix="arms-") as tmp:
                materialise(repo, commit, Path(tmp))
                write_atomic(out, json.dumps(arms.one(Path(tmp)), sort_keys=True))
            (outdir / f"{tree}.err").unlink(missing_ok=True)
            print(f"{tree} {commit} {time.perf_counter() - t0:.1f}s", flush=True)
        except Exception:
            write_atomic(outdir / f"{tree}.err", f"{commit}\n{traceback.format_exc()}")
            print(f"{tree} {commit} ERR", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("one")
    a.add_argument("root", type=Path)
    a.add_argument("--repo", type=Path, default=Path("."))
    b = sub.add_parser("batch")
    b.add_argument("repo", type=Path)
    b.add_argument("trees", type=Path)
    b.add_argument("outdir", type=Path)
    b.add_argument("--shard", default="0/1")
    for s in (a, b):
        s.add_argument("--plain", action="store_true")
    args = p.parse_args()
    sys.dont_write_bytecode = True
    arms = Arms(args.repo, args.plain)
    if args.cmd == "one":
        print(json.dumps(arms.one(args.root), sort_keys=True))
    else:
        batch(arms, args.repo, args.trees, args.outdir, args.shard)


if __name__ == "__main__":
    main()
