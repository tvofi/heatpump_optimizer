"""Run a flat test script as K-of-N lanes: each block (`R.section`) in one lane, with the statements it needs.

    blocks.py record SCRIPT --rec R.json [--twin Q.json]   the whole script; writes who changed what, seconds, checks, input digests
    blocks.py plan   SCRIPT --rec R.json --of N       what each lane would hold; runs nothing
    blocks.py lane   SCRIPT --rec R.json --lane K/N --receipt F [--no-inputs]
    blocks.py join   SCRIPT --rec R.json --receipts F...   refuses unless the receipts are the whole script, once
    blocks.py selftest

`tests/case_select.py` links whole sections by the names they share; the scratch names of `tests/features.py` tie nearly all of them
together (its lanes would hold 93 % of the script). Here a link joins two top-level STATEMENTS, and it is recorded: before and after each
statement the objects behind every name it can reach are fingerprinted, and whoever changed an object is a need of its later readers. What
no fingerprint shows (a file written through a path, a registration in sys.modules) is read from the text. A module attribute, environment
variable or working directory changed and put back ties both statements; one never put back is run by every lane.

A lane is red when a check fails, a block does not end or prints fewer checks than recorded, or a statement of its own reads an input of
another kind or size than in the whole run. Such a difference is not excused, as a check could pass for another reason; what is
not compared is an input that also differs between two whole runs (`--twin`, one made in another hour), and the names listed in HISTORY. `--no-inputs` is for a head that changes production, where inputs differ honestly. Set PYTHONHASHSEED to one value for `record` and `lane`.
"""
from __future__ import annotations

import __future__
import argparse
import ast
import bisect
import builtins
import collections
import difflib
import dis
import functools
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import traceback
import types
from pathlib import Path

HEADER = "<header>"
DEFS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
IMPORTS = (ast.Import, ast.ImportFrom)
SCALARS = (type(None), bool, int, float, complex, str, bytes)
UNMOVED = (types.ModuleType, types.FunctionType, type)
MUTATORS = {"append", "add", "update", "extend", "insert", "pop", "clear", "remove", "setdefault", "discard", "sort", "popitem"}
STDLIB_PATCHED = ("time", "random", "subprocess", "json", "asyncio", "datetime")
# Tables a repository module keeps for the whole process, so that any earlier block may have filled them, and what their readers can tell from
# an entry. store.py waits for a read that is in flight; a finished one and none are the same to it.
PROCESS_TABLES = {("heatpump_optimizer.store", "_READS"): lambda e: bool(e.tasks) or e.latest is not None and not e.latest.done()}
# Inputs that show how much ran earlier in the process, each looked at by hand: script -> name -> why no check can pass or fail by it. A name
# that is not here is refused, so a new one is a decision and never a side effect of a run.
HISTORY = {
    "features.py": {
        "_pa_saves": "the test store's running count of saves; the check takes the difference over its own calls",
        "_wr_base": "that count before the block's own saves; the checks subtract it",
        "_fl_base": "that count before the block's own saves; the check subtracts it",
        "_ghcp_saves": "that count; the checks take differences over their own calls",
        "_r11ar_saves": "that count; read under the block's own entries only",
        "_ghcp_disk": "the test store's files of the whole process; read under the block's own entry names",
        "_pa_disk": "those files; read under the block's own key",
        "_pa_wa_key": "that key: it holds a number that counts the coordinators made so far",
        "_ghc_latches": "the failures held for every entry of the process; the check reads its own entry's",
    },
}
CHECK_LINE = re.compile(r"\s+(ok|FAIL|SKIP)\s")


def digest(text: str) -> str:
    return hashlib.md5(text.encode(), usedforsecurity=False).hexdigest()[:12]


# ---- the script's text -------------------------------------------------------------------------------------------------------------------


def section_title(node: ast.stmt) -> str | None:
    call = getattr(node, "value", None)
    if isinstance(node, ast.Expr) and isinstance(call, ast.Call) and getattr(call.func, "attr", "") == "section" and call.args:
        first = call.args[0]
        return str(first.value) if isinstance(first, ast.Constant) else ast.unparse(first)
    return None


@functools.lru_cache(None)
def names_loaded(code: types.CodeType) -> frozenset:
    out = {i.argval for i in dis.get_instructions(code) if i.opname.startswith(("LOAD_NAME", "LOAD_GLOBAL"))}
    for const in code.co_consts:
        if isinstance(const, types.CodeType):
            out |= names_loaded(const)
    return frozenset(out)


def names_read_first(code: types.CodeType) -> frozenset:
    """Names some path of the bytecode loads (or deletes) before storing them, and all its inner code loads. What `_c` held before
    `for _c in ...` is no input; counting it would link every block that uses a common scratch name to every earlier one."""
    ins = list(dis.get_instructions(code))
    at = {x.offset: k for k, x in enumerate(ins)}
    if not any(x.opname in ("STORE_NAME", "STORE_GLOBAL") for x in ins):
        return names_loaded(code)
    handlers = [(e.start, e.end, at[e.target]) for e in dis._parse_exception_table(code)]
    bound = {0: frozenset()}
    todo, out = [0], set()
    while todo:
        k = todo.pop()
        x, have = ins[k], bound[k]
        after = have | {x.argval} if x.opname in ("STORE_NAME", "STORE_GLOBAL") else have - {x.argval} if x.opname == "DELETE_NAME" else have
        go = [(target, have) for start, end, target in handlers if start <= x.offset < end]
        if x.opcode in dis.hasjrel or x.opcode in dis.hasjabs:
            go.append((at[x.argval], after))
        if k + 1 < len(ins) and not x.opname.startswith(("RETURN", "RAISE", "RERAISE", "JUMP_FORWARD", "JUMP_BACKWARD")):
            go.append((k + 1, after))
        for target, names in go:
            met = bound[target] & names if target in bound else names
            if bound.get(target) != met:
                bound[target] = met
                todo.append(target)
    for k, have in bound.items():
        if ins[k].opname in ("LOAD_NAME", "LOAD_GLOBAL", "DELETE_NAME", "DELETE_GLOBAL") and ins[k].argval not in have:
            out.add(ins[k].argval)
    for const in code.co_consts:
        if isinstance(const, types.CodeType):
            out |= names_loaded(const)
    return frozenset(out)


def names_bound(code: types.CodeType, top: bool = True) -> set:
    ops = ("STORE_NAME", "DELETE_NAME", "STORE_GLOBAL") if top else ("STORE_GLOBAL",)
    out = {x.argval for x in dis.get_instructions(code) if x.opname in ops}
    for const in code.co_consts:
        if isinstance(const, types.CodeType):
            out |= names_bound(const, False)
    return out


def root_name(node: ast.AST) -> str | None:
    while isinstance(node, (ast.Attribute, ast.Subscript)):
        node = node.value
    return node.id if isinstance(node, ast.Name) else None


def patched(node: ast.stmt) -> set:
    """Attribute names and constant keys a statement writes into other objects, not counting what it only defines; None stands for a name
    that is not in the text."""
    out, todo = set(), [] if isinstance(node, DEFS) else [node]
    while todo:
        x = todo.pop()
        if isinstance(x, DEFS + (ast.Lambda,)):
            continue
        todo += ast.iter_child_nodes(x)
        if isinstance(x, ast.Attribute) and isinstance(x.ctx, (ast.Store, ast.Del)):
            out.add(x.attr)
        elif isinstance(x, ast.Subscript) and isinstance(x.ctx, (ast.Store, ast.Del)) and isinstance(x.value, ast.Attribute):
            out.add(x.slice.value if isinstance(x.slice, ast.Constant) else None)
        elif isinstance(x, ast.Call) and getattr(x.func, "id", "") in ("setattr", "delattr") and len(x.args) > 1:
            out.add(x.args[1].value if isinstance(x.args[1], ast.Constant) else None)
    return out


def opens_to_write(call: ast.Call) -> bool:
    return getattr(call.func, "id", getattr(call.func, "attr", "")) == "open" and any(
        isinstance(a, ast.Constant) and isinstance(a.value, str) and re.fullmatch("[rbt]*[wax+][rwbtax+]*", a.value)
        for a in [*call.args, *(k.value for k in call.keywords)])


class Script:
    def __init__(self, path: str):
        self.path = path
        self.src = Path(path).read_text(encoding="utf-8")
        self.nodes = ast.parse(self.src).body
        flags = 0
        for n in self.nodes:
            if isinstance(n, ast.ImportFrom) and n.module == "__future__":
                for a in n.names:
                    flags |= getattr(__future__, a.name).compiler_flag
        self.code = [compile(ast.Module([n], []), path, "exec", flags=flags, dont_inherit=True) for n in self.nodes]
        self.sha = hashlib.sha256(self.src.encode()).hexdigest()[:16]
        self.text = [digest(ast.dump(n)) for n in self.nodes]
        self.block, seen, now = [], collections.Counter(), None   # per statement: its block, or None in the header
        for n in self.nodes:
            title = section_title(n)
            if title is not None:
                seen[title] += 1
                now = f"{title}#{seen[title]}"
            self.block.append(now)
        self.blocks = list(dict.fromkeys(b for b in self.block if b))
        self.tail = {i for i, n in enumerate(self.nodes) if i > len(self.nodes) - 6 and "exit" in ast.dump(n)[:400]}
        # the results counter: every check raises it and no code under test reads it
        self.counter = {n.value.func.value.id for n in self.nodes if section_title(n) is not None and isinstance(n.value.func.value, ast.Name)}
        self.counter.add("__annotations__")
        self.reads = [names_read_first(c) for c in self.code]
        self.binds = [frozenset(names_bound(c)) for c in self.code]
        self.own = {n.name for n in self.nodes if isinstance(n, DEFS)}
        self.imported = {x for i, n in enumerate(self.nodes) if isinstance(n, IMPORTS) for x in self.binds[i]}
        self.patched = [patched(n) for n in self.nodes]
        self.made_from = collections.defaultdict(set)
        for n in self.nodes:
            if isinstance(n, ast.Assign) and isinstance(n.value, (ast.Call, ast.Attribute, ast.Subscript)):
                for t in n.targets:
                    if isinstance(t, ast.Name):
                        found = {y.id for y in ast.walk(n.value) if isinstance(y, ast.Name)}
                        self.made_from[t.id] |= found - self.counter - self.imported - self.own - {t.id}
        self.held = collections.defaultdict(set)   # name -> names the functions, classes and lambdas of its statement read when they run
        for i, c in enumerate(self.code):
            inner = [k for k in c.co_consts if isinstance(k, types.CodeType)]
            for x in self.binds[i] if inner else ():
                self.held[x] |= set().union(*map(names_loaded, inner))

    def reach(self, i: int) -> set:
        """Names statement i can read, through whatever functions it can call."""
        out, todo = set(), list(self.reads[i])
        while todo:
            x = todo.pop()
            if x not in out:
                out.add(x)
                todo += self.held.get(x, ())
        return out

    def writes_by_text(self, i: int) -> set:
        """Names whose object statement i stores into, or hands to a call made only for its effect: a file written through a path, a module
        filled by exec_module(m) or registered in sys.modules, an attribute set on a class of the script. Also what those were made from."""
        n = self.nodes[i]
        if isinstance(n, DEFS):
            return set()
        out = set()
        registry = lambda x: isinstance(x, ast.Attribute) and x.attr == "modules" and getattr(x.value, "id", "").endswith("sys")
        for x in ast.walk(n):
            if isinstance(x, (ast.Attribute, ast.Subscript)) and isinstance(x.ctx, (ast.Store, ast.Del)):
                out.add(root_name(x))
            elif isinstance(x, ast.Assign) and isinstance(x.value, ast.Name) and any(isinstance(t, ast.Subscript) and registry(t.value) for t in x.targets):
                out.add(x.value.id)
            elif isinstance(x, ast.Call):
                if isinstance(x.func, ast.Attribute) and x.func.attr in MUTATORS:
                    out.add(root_name(x.func))
                if isinstance(x.func, ast.Attribute) and registry(x.func.value):
                    out |= {y.id for y in x.args if isinstance(y, ast.Name)}
                if opens_to_write(x):
                    out |= {a.id for a in ast.walk(x) if isinstance(a, ast.Name)}
            elif isinstance(x, ast.Expr) and isinstance(x.value, ast.Call) and root_name(x.value.func) not in self.counter:
                out |= {a.id for a in x.value.args if isinstance(a, ast.Name)}
                if isinstance(x.value.func, ast.Attribute):
                    out.add(root_name(x.value.func))
                if x is n:   # (Path(tmp) / "m.py").write_text(...): tmp's files
                    out |= {a.id for a in ast.walk(x.value) if isinstance(a, ast.Name)} - self.own
        out -= {None} | self.counter | self.imported | set(dir(builtins))
        for x in ast.walk(n):
            if isinstance(x, ast.Attribute) and isinstance(x.value, ast.Name) and x.value.id in self.own:
                if isinstance(x.ctx, ast.Store) or isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and n.value.func is x:
                    out.add(x.value.id)
        return out | {y for x in out for y in self.made_from.get(x, ())}


# ---- running statements ------------------------------------------------------------------------------------------------------------------


def shape(o, exact: bool, depth: int = 4, left: list | None = None):
    """A fingerprint of an object. exact: values and identities, good within one process. Else kinds and sizes four levels deep, values only
    of plain top-level numbers and short strings, no floats: comparable between processes."""
    left = left if left is not None else [2500]
    left[0] -= 1
    if left[0] < 0:
        return "+"
    if not exact and depth < 4 and isinstance(o, (int, float, str, bytes)) and not isinstance(o, bool):
        return type(o).__name__
    if not exact:
        for (module, name), told in PROCESS_TABLES.items():
            table = getattr(sys.modules.get(module), name, None)
            if table and type(o) in {type(e) for e in table.values()} and any(o is e for e in table.values()):
                return (name, told(o))
    if isinstance(o, float):
        return repr(o) if exact else "f"
    if isinstance(o, (str, bytes)):
        return hash(o) if exact else (o if len(o) < 60 and not re.search(r"/|0x|\d{4}-\d\d", str(o)) else "s")
    if isinstance(o, SCALARS):
        return o if exact or not isinstance(o, int) or abs(o) < 10**6 else "i"
    if isinstance(o, types.ModuleType):
        return "m:" + o.__name__
    if isinstance(o, (types.FunctionType, types.BuiltinFunctionType, types.MethodType, type)):
        return id(o) if exact else "q:" + getattr(o, "__qualname__", "?")
    kind = type(o)
    if kind.__name__ in ("Logger", "RootLogger") and not exact:
        return "logger"
    tag = id(kind) if exact else kind.__name__
    if kind.__module__ == "numpy" and hasattr(o, "shape"):
        return (tag, o.shape, hash(o.tobytes()) if exact and o.dtype != object else 0)
    opaque = (tag, id(o) if exact else 0)
    if depth == 0:
        return opaque
    try:
        if isinstance(o, dict):
            return (tag, len(o), tuple((shape(k, exact, 1, left), shape(v, exact, depth - 1, left)) for k, v in list(o.items())[:400]))
        if isinstance(o, (list, tuple, collections.deque)):
            return (tag, len(o), tuple(shape(v, exact, depth - 1, left) for v in list(o)[:400]))
        if isinstance(o, (set, frozenset)):
            return (tag, len(o))
        inside = getattr(o, "__dict__", None)
        if isinstance(inside, dict):
            return (tag, len(inside), tuple((k, shape(x, exact, depth - 1, left)) for k, x in list(inside.items())[:200]))
    except Exception:  # an object under test may refuse to be looked at
        pass
    return opaque


def outside(hold: list, root: str) -> dict:
    """Rebindable state outside the script: attributes of this repository's modules and classes and of a few standard ones, environment,
    working directory. `hold` keeps the objects alive, so that an id is not used twice."""
    s = {}
    for name, m in list(sys.modules.items()):
        file = getattr(m, "__file__", None) or ""
        if m is sys.modules["__main__"] or not (file.startswith(root) or name in STDLIB_PATCHED):
            continue
        for k, v in list(vars(m).items()):
            if k.startswith("__") or isinstance(v, types.ModuleType):
                continue
            s[name, k] = id(v)
            hold.append(v)
            if isinstance(v, type) and v.__module__ == name:
                for a, x in list(vars(v).items()):
                    if not a.startswith(("__", "_abc")):
                        s[name, k, a] = id(x)
                        hold.append(x)
    s.update({("env", k): v for k, v in os.environ.items()})
    s["cwd",], s["path",] = os.getcwd(), tuple(sys.path)
    return s


class Tee:
    """Passes output on and books each check line to the block that printed it."""

    def __init__(self, out):
        self.out, self.rest, self.now, self.lines = out, "", HEADER, collections.defaultdict(list)

    def write(self, s: str) -> int:
        self.out.write(s)
        *whole, self.rest = (self.rest + s).split("\n")
        self.lines[self.now] += [line.strip() for line in whole if CHECK_LINE.match(line)]
        return len(s)

    def __getattr__(self, a):
        return getattr(self.out, a)


class Runner:
    """Executes statements of a script in a `__main__` of its own."""

    def __init__(self, script: Script):
        self.s, self.main = script, types.ModuleType("__main__")
        self._kept = sys.modules["__main__"]
        self.g = self.main.__dict__
        self.g.update({"__builtins__": builtins, "__file__": os.path.abspath(script.path)})
        self.seconds = [0.0] * len(script.nodes)
        self.ended, self.rc = set(), 0

    def live_reach(self, i: int) -> set:
        """Script.reach through the functions and classes as they are bound now; only names that exist."""
        out, todo = set(), list(self.s.reads[i])
        while todo:
            x = todo.pop()
            if x in out or x not in self.g:
                continue
            out.add(x)
            v = self.g[x]
            if isinstance(v, types.FunctionType) and v.__globals__ is self.g:
                todo += names_loaded(v.__code__)
            elif isinstance(v, type) and v.__module__ == "__main__":
                for m in vars(v).values():
                    m = getattr(m, "__func__", getattr(m, "fget", m))
                    if isinstance(m, types.FunctionType):
                        todo += names_loaded(m.__code__)
        return out

    def inputs(self, names: set) -> dict:
        return {x: digest(repr(shape(self.g[x], False)))[:10] for x in sorted(names) if not isinstance(self.g[x], UNMOVED)}

    def run(self, order: list, before=None, after=None) -> Tee:
        s, last = self.s, {self.s.block[i]: i for i in order}
        sys.modules["__main__"] = self.main
        sys.argv = [s.path]
        sys.path.insert(0, os.path.dirname(os.path.abspath(s.path)))
        tee, stdout = Tee(sys.stdout), sys.stdout
        sys.stdout = tee
        try:
            for i in order:
                tee.now = s.block[i] or HEADER
                if before:
                    before(i)
                started = time.perf_counter()
                try:
                    exec(s.code[i], self.g)
                finally:
                    self.seconds[i] = time.perf_counter() - started
                if after:
                    after(i)
                if last[s.block[i]] == i:
                    self.ended.add(s.block[i])
        except SystemExit as e:
            self.rc = e.code if isinstance(e.code, int) else int(e.code is not None)
            if i in s.tail:
                self.ended.add(s.block[i])
        except BaseException:  # the lane is red, and says where
            traceback.print_exc()
            self.rc = 1
        finally:
            sys.stdout = stdout
            sys.modules["__main__"] = self._kept
        return tee


class Recorder:
    """Who changed what: watches a whole run and yields each statement's links."""

    def __init__(self, runner: Runner, root: str):
        self.r, self.s, self.root = runner, runner.s, root
        self.inputs = collections.defaultdict(list)     # name -> [statement, digest] where a reader first saw another digest
        self.wrote = collections.defaultdict(set)       # statement -> names whose object it changed
        self.last = {}                                  # name -> (statement, fingerprint) when last looked at
        self.hold: list = []
        self.state = outside(self.hold, root)
        self.open = {}                                  # outside key -> [(statement that changed it, value before)]
        self.back = collections.defaultdict(set)
        self.reach, self.pre = set(), {}

    def watched(self, x: str) -> bool:
        return not isinstance(self.r.g[x], SCALARS + UNMOVED)

    def before(self, i: int) -> None:
        self.reach, self.pre = self.r.live_reach(i), {}
        for x in self.reach:
            if not self.watched(x):
                continue
            self.pre[x] = shape(self.r.g[x], True)
            if x in self.last and self.last[x][1] != self.pre[x]:   # changed by a statement that did not name it: any since the last look
                for j in range(self.last[x][0] + 1, i):
                    if not isinstance(self.s.nodes[j], DEFS + IMPORTS):
                        self.wrote[j].add(x)
        if not isinstance(self.s.nodes[i], DEFS):
            for x, h in self.r.inputs(self.reach).items():
                if not self.inputs[x] or self.inputs[x][-1][1] != h:
                    self.inputs[x].append([i, h])

    def after(self, i: int) -> None:
        g, node = self.r.g, self.s.nodes[i]
        for x in self.s.binds[i]:
            self.last.pop(x, None)
        for x, was in self.pre.items():
            if x not in g or x in self.s.binds[i]:
                continue
            now = shape(g[x], True)
            self.last[x] = (i, now)
            if now != was:
                for y, v in list(g.items()):
                    if v is g[x]:
                        self.last[y] = (i, now)
                        self.wrote[i].add(y)
        if isinstance(node, DEFS):
            return
        for x in self.reach:
            if x in g and x not in self.last and self.watched(x):
                self.last[x] = (i, shape(g[x], True))
        if any(isinstance(z, (ast.Call, ast.Attribute, ast.With, ast.Subscript)) for z in ast.walk(node)):
            self.look_outside(i)

    def look_outside(self, i: int) -> None:
        now = outside(self.hold, self.root)
        for k in self.state.keys() | now.keys() if now != self.state else ():
            was, val = self.state.get(k), now.get(k)
            if was == val or (was is None and len(k) > 1 and k[0] != "env" and not self.open.get(k)):
                continue   # a new attribute shadows nothing; one deleted before is put back
            hist = self.open.setdefault(k, [])
            hit = next((q for q, (_, old) in enumerate(hist) if old == val), None)
            if hit is None:
                hist.append((i, was))
                continue
            tied = {j for j, _ in hist[hit:]} | {i}
            for j in tied:
                self.back[j] |= tied - {j}
            del hist[hit:]
        self.state = now

    def result(self) -> dict:
        kept = {"|".join(map(str, k)): [j for j, _ in h] for k, h in self.open.items() if h}
        return {"back": {str(i): sorted(j for j in tied if j > i) for i, tied in self.back.items()}, "wrote": {str(i): sorted(w) for i, w in self.wrote.items()}, "gkeys": kept,
                "all": sorted({j for js in kept.values() for j in js}), "inputs_seen": self.inputs}


def receipt(s: Script, r: Runner, tee: Tee, names: list, differ: list) -> dict:
    seconds = collections.Counter()
    for i, t in enumerate(r.seconds):
        seconds[s.block[i] or HEADER] += t
    return {"script": s.path, "sha": s.sha, "rc": r.rc, "inputs": differ,
            "blocks": [{"name": b, "lines": tee.lines[b], "end": b == HEADER or b in r.ended, "s": round(seconds[b], 2)} for b in [*names, HEADER]]}


# ---- links and lanes ---------------------------------------------------------------------------------------------------------------------


class Links:
    """The recording, laid on the script as it reads now. A statement the head did not edit keeps its recorded links. A touched one (its text
    or a function it can reach is new) is linked to every writer of what it reads, and every later reader of what it can reach to it."""

    def __init__(self, s: Script, rec: dict):
        self.s, self.rec, n = s, rec, len(s.nodes)
        new = {}
        for a, b, size in difflib.SequenceMatcher(None, rec["text"], s.text, autojunk=False).get_matching_blocks() if rec["sha"] != s.sha else [(0, 0, n)]:
            new.update({a + k: b + k for k in range(size)})
        self.old = {b: a for a, b in new.items()}
        reach = [s.reach(i) for i in range(n)]
        fresh = {x.name for i, x in enumerate(s.nodes) if isinstance(x, DEFS) and i not in self.old}
        self.touched = {i for i in range(n) if i not in self.old or reach[i] & fresh}
        self.dep: list = [set() for _ in range(n)]
        moved = lambda js: {new[j] for j in js if j in new}
        self.kept = moved(rec["all"])
        self.link(reach, moved)
        self.windows()
        for i, d in enumerate(self.dep):
            for j in [j for j in d if j > i]:
                self.dep[j].add(i)
        self.same_block(moved(rec["gkeys"].get("path", ())))
        seconds = rec["seconds"]
        dear = sorted(seconds)[int(0.9 * len(seconds))]
        self.seconds = [seconds[self.old[i]] if i in self.old else dear for i in range(n)]
        self.base = {i for i, b in enumerate(s.block) if b is None} | s.tail | self.everywhere(moved)

    def link(self, reach: list, moved) -> None:
        s, inert = self.s, self.s.own | self.s.imported | set(dir(builtins)) | self.s.counter
        binder, writers = {}, collections.defaultdict(set)
        self.until = [0] * len(s.nodes)     # the later statement that puts back what this one changed outside
        for i, node in enumerate(s.nodes):
            self.dep[i] = {binder[x] for x in reach[i] if x in binder} | {j for x in reach[i] - s.counter for j in writers[x]}
            wrote = s.writes_by_text(i)
            if i in self.old:
                ahead = {j for j in moved(self.rec["back"].get(str(self.old[i]), ())) if j > i}
                self.dep[i] |= ahead
                self.until[i] = max(ahead - {i + 1}, default=0)
                seen = set(self.rec["wrote"].get(str(self.old[i]), ()))
                wrote |= seen | {y for x in seen for y in s.made_from.get(x, ())}
            if i in self.touched and not isinstance(node, DEFS):
                wrote |= reach[i] - inert
            for x in s.binds[i]:
                binder[x], writers[x] = i, set()
            for x in wrote:
                writers[x].add(i)

    def windows(self) -> None:
        """Between a statement that patches something outside and the one that puts it back, every statement ran under the patch."""
        for i, j in [(i, j) for i, d in enumerate(self.dep) for j in d if j > i + 1 and (self.s.patched[i] - {None}) & self.s.patched[j]]:
            for k in range(i + 1, j):
                self.dep[k] |= {i, j}

    def same_block(self, path_writers: set) -> None:
        s = self.s
        in_block = collections.defaultdict(list)
        for i, b in enumerate(s.block):
            in_block[b].append(i)
        for i, node in enumerate(s.nodes):
            mates = in_block[s.block[i]]
            if not isinstance(node, DEFS) and any(isinstance(x, IMPORTS) for x in ast.walk(node)):
                self.dep[i] |= {j for j in mates if j < i and j in path_writers}
            writes = s.patched[i]
            if s.block[i] and i in self.kept and writes - {None}:   # its undoing by an equal but new object was not recognised
                for j in mates:
                    if j > i and writes - {None} & s.patched[j]:
                        self.dep[i].add(j)
                        self.dep[j].add(i)
            if s.block[i] and i in self.touched and writes:
                self.dep[i] |= {j for j in mates if j > i and (None in writes or writes & s.patched[j])}

    def everywhere(self, moved) -> set:
        """Statements whose change outside was never put back. One that only left sys.path longer without naming sys.path is not among them:
        a missing path entry stops an import, loudly."""
        other = moved(j for k, js in self.rec["gkeys"].items() if k != "path" for j in js)
        return {j for j in self.kept if j in other or "sys.path" in ast.unparse(self.s.nodes[j])}

    def closure(self, some) -> set:
        keep = set(some)
        todo = list(keep)
        while todo:
            for d in self.dep[todo.pop()] - keep:
                keep.add(d)
                todo.append(d)
        return keep

    def standing(self, blocks: set) -> set:
        """What a call changed outside and a later statement undid (dt.freeze(t) ... dt.freeze(None)) does not show in the text. A block that ran
        while one stood gets the statement that set it last."""
        need, last = set(), {}
        for k, until in enumerate(self.until):
            last = {end: i for end, i in last.items() if end > k}
            if self.s.block[k] in blocks:
                need |= set(last.values())
            if until:
                last[until] = k
        return need

    def lanes(self, of: int) -> list:
        """[(statements, blocks)]: the dearest block first, to the lane that ends shortest with it; a shared statement counts once per lane."""
        s, cost = self.s, lambda some: sum(self.seconds[i] for i in some)
        base = self.closure(self.base)
        own = {b: self.closure(i for i, x in enumerate(s.block) if x == b and i not in s.tail) for b in s.blocks}
        lanes = [(set(base), []) for _ in range(of)]
        for b in sorted(s.blocks, key=lambda b: (-cost(own[b] - base), b)):
            keep, names = min(lanes, key=lambda lane: (cost(lane[0] | own[b]), len(lane[1])))
            keep |= own[b]
            names.append(b)
        for keep, names in lanes:
            keep |= self.closure(self.standing(set(names)))
        return [(keep, [b for b in s.blocks if b in set(names)]) for keep, names in lanes]


# ---- commands ----------------------------------------------------------------------------------------------------------------------------


def record(path: str) -> dict:
    s = Script(path)
    r = Runner(s)
    watch = Recorder(r, os.getcwd())
    tee = r.run(list(range(len(s.nodes))), watch.before, watch.after)
    return {**receipt(s, r, tee, s.blocks, []), **watch.result(), "seconds": r.seconds, "text": s.text}


def seen_at(rec: dict, name: str, i: int) -> str | None:
    """The digest `name` had when statement i of the whole run read it."""
    seen = rec["inputs_seen"].get(name, [])
    at = bisect.bisect_right(seen, i, key=lambda e: e[0])
    return seen[at - 1][1] if at else None


def settle(rec: dict, twin: dict) -> list:
    """Stops comparing, in `rec`, every input that differs between it and another whole run of the same text. -> their names"""
    if twin["sha"] != rec["sha"]:
        raise ValueError("the twin records another text of the script")
    varies = []
    for x, seen in rec["inputs_seen"].items():
        both = []
        for i in sorted({i for i, _ in seen} | {i for i, _ in twin["inputs_seen"].get(x, ())}):
            h = seen_at(rec, x, i)
            both.append([i, h if h == seen_at(twin, x, i) else None])
        if any(h is None for _, h in both):
            varies.append(x)
            rec["inputs_seen"][x] = both
    return varies


def lane(path: str, rec: dict, k: int, of: int, inputs: bool = True) -> dict:
    s = Script(path)
    links = Links(s, rec)
    keep, names = links.lanes(of)[k - 1]
    r, differ, history = Runner(s), [], set()
    known = HISTORY.get(os.path.basename(path), {})

    def before(i: int) -> None:
        if s.block[i] not in names or i in s.tail or i in links.touched or isinstance(s.nodes[i], DEFS):
            return
        # None: it varies between whole runs, or no statement had read it yet. A name that is missing here raises when it is read
        bad = sorted(x for x, h in r.inputs(r.live_reach(i)).items() if x not in s.counter and seen_at(rec, x, links.old[i]) not in (h, None))
        history.update(x for x in bad if x in known)
        bad = [x for x in bad if x not in known]
        if bad:
            differ.append([s.nodes[i].lineno, s.block[i], bad])
            print(f"  LANE-INPUT line {s.nodes[i].lineno}: {', '.join(bad[:6])} differ from the whole run")

    tee = r.run(sorted(keep), before if inputs else None)
    return {**receipt(s, r, tee, names, differ), "lane": k, "of": of, "history": sorted(history), "touched": sorted({s.block[i] or HEADER for i in links.touched})}


def join_faults(s: Script, rec: dict, receipts: list) -> list:
    """Why the receipts are not one whole run of the script; empty when they are."""
    out, owner = [], collections.Counter()
    want = {b["name"]: b["lines"] for b in rec["blocks"]} if rec["sha"] == s.sha else {}
    of = {q["of"] for q in receipts}
    if len(of) != 1 or sorted(q["lane"] for q in receipts) != list(range(1, max(of, default=0) + 1)):
        out.append(f"lanes {sorted((q['lane'], q['of']) for q in receipts)} are not 1..N of one N")
    for q in receipts:
        at = f"lane {q['lane']}"
        out += [f"{at}: of another text of the script"] * (q["sha"] != s.sha) + [f"{at}: rc {q['rc']}"] * (q["rc"] != 0)
        out += [f"{at}: line {n}: other inputs than the whole run: {', '.join(x)}" for n, _, x in q["inputs"]]
        for b in q["blocks"]:
            owner[b["name"]] += b["name"] != HEADER
            if not b["end"]:
                out.append(f"{at}: block {b['name']!r} did not end")
            less = check_names(want.get(b["name"], [])) - check_names(b["lines"])
            out += [f"{at}: block {b['name']!r} lost: {x}" for x in less.elements()]
    out += [f"block {b!r} ran in {owner[b]} lanes" for b in s.blocks if owner[b] != 1]
    return out


def check_names(lines: list) -> collections.Counter:
    """Check lines without their measured detail."""
    return collections.Counter(re.sub(r"\s+", " ", x.split(" [")[0]).strip() for x in lines)


# ---- selftest ----------------------------------------------------------------------------------------------------------------------------

FIXTURE = '''import functools, json, os, sys
from pathlib import Path
class _R:
    bad = 0
    def section(self, t): print("--", t)
    def check(self, name, ok): self.bad += not ok; print("  ok  " if ok else "  FAIL", name)
R = _R()
KEEP = json.dumps
KEPT = json.detect_encoding
tmp = os.path.dirname(os.path.abspath(__file__))
box = {"a": 1}
bag = {}
def grow(b): b["g"] = 1; return 1
def freeze(v): json.detect_encoding = v or KEPT
%s
sys.exit(1 if R.bad else 0)
'''

# rule, the blocks, a block, what it needs besides itself
LINK_CASES = (
    ("a name is linked to the statement that bound it, and on from there", ["p = 1", "q = p + 1", 'R.check("q", q == 2)'], 3, {1, 2}),
    ("a scratch name a statement binds before it reads it is no link", ["for _c in (1,): pass", 'for _c in (3,): R.check("c", _c == 3)'], 2, set()),
    ("a change only the recording sees", ["n = grow(box)", 'R.check("g", "g" in box)'], 2, {1}),
    ("a change only the text shows", ['(Path(tmp) / "x").write_text("1")', 'R.check("x", (Path(tmp) / "x").exists())'], 2, {1}),
    ("an unread change is no link", ["n = grow(box)", 'R.check("a", bag == {})'], 2, set()),
    ("a patch brings what puts it back", ['json.dumps = lambda x: "p"', "json.dumps = KEEP"], 1, {2}),
    ("a statement that puts back brings the patch", ['json.dumps = lambda x: "p"', "json.dumps = KEEP"], 2, {1}),
    ("a block between the two ran under the patch", ['json.dumps = lambda x: "p"', 'R.check("p", True)', "json.dumps = KEEP"], 2, {1, 3}),
    ("a block after the two did not", ['json.dumps = lambda x: "p"', "json.dumps = KEEP", 'R.check("p", json.dumps(1) == "1")'], 3, set()),
    ("a change a call made stands until a call undoes it", ["freeze(5)", 'R.check("five", json.detect_encoding == 5)', "freeze(None)"], 2, {1, 3}),
    ("a call that puts back brings the call that changed", ["freeze(5)", "w = freeze(None) or 2", 'R.check("w", w == 2)'], 3, {1, 2}),
    ("a value read under a patch brings the patch and its end", ['json.dumps = lambda x: "p"', "v = json.dumps(1)", "json.dumps = KEEP", 'R.check("v", v == "p")'], 4, {1, 2, 3}),
    ("a variable that is never taken back is run by all", ['os.environ["HPO_BLOCKS_T"] = "1"', 'R.check("t", True)'], 2, {1}),
    ("an undoing with a new object comes along", ['json.dumps = lambda x: "p"\njson.dumps = functools.partial(KEEP)', 'R.check("1", json.dumps(1) == "1")'], 2, {1}),
    ("an import brings its path", ['Path(tmp, "hpo_m_t.py").write_text("v = 1")\nsys.path.insert(0, tmp)\nPLACE = sys.path\nimport hpo_m_t', 'R.check("m", hpo_m_t.v == 1)'], 2, {1}),
)


def selftest() -> int:
    bad, count = 0, 0

    def check(name: str, ok: bool, detail: object = "") -> None:
        nonlocal bad, count
        count, bad = count + 1, bad + (not ok)
        print(f"  {'ok  ' if ok else 'FAIL'} {name}" + (f" [{detail}]" if detail != "" and not ok else ""))

    env, path0, js = dict(os.environ), list(sys.path), dict(vars(json))

    def fresh(fn, *a):
        out, err = sys.stdout, sys.stderr
        sys.stdout = sys.stderr = open(os.devnull, "w")
        try:
            return json_copy(fn(*a))
        finally:
            sys.stdout, sys.stderr = out, err
            os.environ.clear()
            os.environ.update(env)
            sys.path[:] = path0
            sys.modules.pop("hpo_m_t", None)
            vars(json).update(js)

    def json_copy(x):
        return KEEP_LOADS(KEEP_DUMPS(x))

    KEEP_LOADS, KEEP_DUMPS = json.loads, json.dumps

    def script(blocks: list) -> str:
        return FIXTURE % "\n".join(f'R.section("{n}")\n{b}' for n, b in enumerate(blocks, 1))

    with tempfile.TemporaryDirectory() as tmp:
        f = os.path.join(tmp, "flat.py")

        def put(text: str) -> Script:
            Path(f).write_text(text, encoding="utf-8")
            return Script(f)

        def recorded(blocks: list) -> tuple:
            s = put(script(blocks))
            rec = fresh(record, f)
            rec["seconds"] = [1.0] * len(s.nodes)       # the lanes must not depend on this run's timing
            return s, rec

        def needs(links: Links, block: int) -> set:
            name, s = f"{block}#1", links.s
            keep = next(keep for keep, names in links.lanes(len(s.blocks)) if names == [name])
            return {int(s.block[i].split("#")[0]) for i in keep if s.block[i] and i not in s.tail} - {block}

        for rule, blocks, block, want in LINK_CASES:
            s, rec = recorded(blocks)
            got = needs(Links(s, rec), block)
            check(rule, rec["rc"] == 0 and got == want, (rec["rc"], got))
        s, rec = recorded(LINK_CASES[-2][1])
        links = Links(s, rec)
        check("both halves of an undoing with a new object are in every lane", sum(s.block[i] == "1#1" for i in links.closure(links.base)) == 2)
        s, rec = recorded(LINK_CASES[-1][1])
        links = Links(s, rec)
        at = next(i for i, n in enumerate(s.nodes) if isinstance(n, ast.Import) and n.names[0].name == "hpo_m_t")
        check("an import needs the statement that lengthened sys.path", any("sys.path.insert" in ast.unparse(s.nodes[i]) for i in links.closure({at})))

        text = ["n = grow(box)", 'R.check("two", True)\nk = 5', 'R.check("three says nothing", len(box) >= 1)', 'R.check("four", bag == {})', "R.section('4')\nR.check('again', 1)"]
        s, rec = recorded(text)
        check("the whole run records every block, check and end", rec["rc"] == 0 and [len(b["lines"]) for b in rec["blocks"]] == [0, 1, 1, 1, 0, 1, 0]
              and all(b["end"] for b in rec["blocks"]), rec["blocks"])
        check("two sections of one title are two blocks", "4#2" in s.blocks, s.blocks)
        runs = [fresh(lane, f, rec, k, 3) for k in (3, 1, 2)]
        check("three lanes in another order are the whole run", join_faults(s, rec, runs) == [], join_faults(s, rec, runs))
        check("a lane that is missing is refused", any("not 1..N" in x for x in join_faults(s, rec, runs[1:])))
        check("a block that ran in no lane is refused", any("ran in 0 lanes" in x for x in join_faults(s, rec, runs[1:])))
        check("a lane that ran twice is refused", any("ran in 2 lanes" in x for x in join_faults(s, rec, [*runs, runs[0]])))

        def spoiled(change) -> list:
            copy = json_copy(runs)
            q = next(q for q in copy if any(b["name"] == "3#1" for b in q["blocks"]))
            change(q, next(b for b in q["blocks"] if b["name"] == "3#1"))
            return join_faults(s, rec, copy)

        check("a lost check line is refused by name", any("three says nothing" in x for x in spoiled(lambda q, b: b["lines"].clear())))
        check("a block without its end is refused", any("did not end" in x for x in spoiled(lambda q, b: b.update(end=False))))
        check("a red lane is refused", any("rc 1" in x for x in spoiled(lambda q, b: q.update(rc=1))))
        check("a lane of another text is refused", any("another text" in x for x in spoiled(lambda q, b: q.update(sha="0"))))

        cut = json_copy(rec)            # the link of block 3 to block 1 lost; its check passes all the same
        cut["wrote"] = {i: [x for x in w if x != "box"] for i, w in cut["wrote"].items()}
        of = len(s.blocks)
        lost = join_faults(s, rec, [fresh(lane, f, cut, k, of) for k in range(1, of + 1)])
        check("a lost link is refused although every check passes", bool(lost) and all("other inputs" in x and "box" in x for x in lost), lost)
        twin = json_copy(rec)
        twin["inputs_seen"]["box"][-1][1] = "other"
        settled = json_copy(cut)
        check("only an input that varies between whole runs is settled", settle(settled, twin) == ["box"] and settle(json_copy(rec), rec) == [])
        eased = join_faults(s, rec, [fresh(lane, f, settled, k, of) for k in range(1, of + 1)])
        check("a settled input is not compared", eased == [], eased)

        HISTORY["flat.py"] = {"box": "for this case"}
        named = [fresh(lane, f, cut, k, of) for k in range(1, of + 1)]
        del HISTORY["flat.py"]
        check("a name listed in HISTORY passes and is reported", join_faults(s, rec, named) == [] and any(q["history"] == ["box"] for q in named))

        s2 = put(script([text[0], text[1].replace("k = 5", "k = grow(bag)"), *text[2:]]))
        check("an edited statement is linked to the later readers of what it can reach", needs(Links(s2, rec), 4) == {2}, needs(Links(s2, rec), 4))
        s2 = put(script([*text[:3], text[3].replace("== {}", "== 0"), text[4]]))
        reds = [fresh(lane, f, rec, k, 3)["rc"] for k in (1, 2, 3)]
        check("a fault in an edited block is red in its lane alone", sorted(reds) == [0, 0, 1], reds)
        put(script(["1 / 0", 'R.check("x", True)']))
        check("a script that raises is red", fresh(record, f)["rc"] == 1)

    module = types.ModuleType("heatpump_optimizer.store")
    entry = lambda done, tasks=(): types.SimpleNamespace(latest=None if done is None else types.SimpleNamespace(done=lambda: done), tasks=tasks)
    before = sys.modules.get(module.__name__)
    sys.modules[module.__name__] = module
    try:
        none, done, going, task = entry(None), entry(True), entry(False), entry(True, ("t",))
        module._READS = {"a": none, "b": done, "c": going, "d": task}
        a, b, c, d = (repr(shape({"r": x}, False)) for x in (none, done, going, task))
        check("a finished read and none are one input, a read in flight is another", a == b != c and c == d, (a, b, c, d))
        check("only what the table holds is read that way", repr(shape({"r": entry(None)}, False)) != repr(shape({"r": entry(True)}, False)))
    finally:
        sys.modules.pop(module.__name__)
        if before:
            sys.modules[module.__name__] = before
    print(f"{f'ALL {count}' if not bad else f'{bad} of {count}'} blocks pins {'PASSED' if not bad else 'FAILED'}")
    return int(bad > 0)


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("mode", choices=("record", "plan", "lane", "join", "selftest"))
    ap.add_argument("script", nargs="?")
    ap.add_argument("--rec")
    ap.add_argument("--twin")
    ap.add_argument("--of", type=int, default=4)
    ap.add_argument("--lane")
    ap.add_argument("--receipt")
    ap.add_argument("--receipts", nargs="+", default=[])
    ap.add_argument("--no-inputs", action="store_true")
    a = ap.parse_args()
    if a.mode == "selftest":
        return selftest()
    if not a.script or not a.rec:
        ap.error(f"{a.mode} needs SCRIPT and --rec")
    if a.mode == "record":
        rec = record(a.script)
        varies = settle(rec, json.loads(Path(a.twin).read_text(encoding="utf-8"))) if a.twin else []
        Path(a.rec).write_text(json.dumps(rec), encoding="utf-8")
        short = [b["name"] for b in rec["blocks"] if not b["end"]]
        print(f"BLOCKS: recorded {len(rec['blocks']) - 1} blocks, {sum(len(b['lines']) for b in rec['blocks'])} checks, rc {rec['rc']}, no end {short}, not compared {varies}")
        return rec["rc"] or int(bool(short))
    rec = json.loads(Path(a.rec).read_text(encoding="utf-8"))
    if a.mode == "plan":
        links = Links(Script(a.script), rec)
        whole = sum(links.seconds)
        shares = [round(sum(links.seconds[i] for i in keep) / whole, 3) for keep, _ in links.lanes(a.of)]
        print(f"BLOCKS: {a.script}: {whole:.0f} s, lanes hold {shares} of it; {len(links.touched)} statement(s) touched")
        return 0
    if a.mode == "lane":
        k, of = map(int, (a.lane or "").split("/"))
        got = lane(a.script, rec, k, of, not a.no_inputs)
        Path(a.receipt).write_text(json.dumps(got), encoding="utf-8")
        return got["rc"] or int(any(not b["end"] for b in got["blocks"])) or int(bool(got["inputs"]))
    faults = join_faults(Script(a.script), rec, [json.loads(Path(f).read_text(encoding="utf-8")) for f in a.receipts])
    print("\n".join(f"BLOCKS: REFUSE {x}" for x in faults) or f"BLOCKS: {len(a.receipts)} lanes are the whole of {a.script}")
    return int(bool(faults))


if __name__ == "__main__":
    sys.exit(main())
