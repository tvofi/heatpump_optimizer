#!/usr/bin/env python3
"""Round-11 class sweep P11 (D14 steps 3-4): every write the package records as made.

Class P11: the only oracle for an external counterpart is a test double written
from what the code needed. D16-s1-05 is the instance this round: Home Assistant's
entity service call SKIPS an entity whose state is unavailable (no error raised;
homeassistant/helpers/service.py entity_service_call drops entities that are not
`available`), while tests/harness.py:FakeServices.async_call records and dispatches
every call. So a production write path that books "written" after the call agrees
with the double and disagrees with Home Assistant.

SEAM: a function that performs a write -- `<x>.services.async_call(...)`,
`<x>.async_call(...)`, or a package function that (transitively) does, e.g.
`write_setpoint`, `switch_supply`, `_send`, `_write` -- and AFTER it, in the same
function, records the write: an assignment/augassign to an attribute or subscript,
or a call named note_command / append / _record_write / _report_write.
Writers are `services.async_call` and the package functions that call it directly or
through up to two wrappers (write_setpoint -> write_setpoint_c -> _valve_write_problem).
FLAG: the function's code (comments and docstring excluded) never tests the target's
availability: no "unavailable" / STATE_UNAVAILABLE / `.available`, and no
`inputs.number_reading(...)` (None for a non-numeric state) with an `is None` test
before the write.

  python3 p11_write_record.py [--pkg DIR] [--null] [--perturb]
--null: a clean fixture (the recorder checks availability first) -> flagged 0.
--perturb: the same fixture with the one availability line removed -> flagged 1.
"""
from __future__ import annotations

import argparse
import ast
import re
import sys
import tempfile
from pathlib import Path

RECORD_CALLS = {"note_command", "append", "_record_write", "_report_write"}
READ_ONLY_DOMAINS = {"weather"}
AVAIL = re.compile(r"unavailable|STATE_UNAVAILABLE|\.available\b|\bdelivers_to\(")
READER = re.compile(r"number_reading\(")  # inputs.number_reading: None for a non-numeric (unavailable) state


def name_of(call):
    f = call.func
    return f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)


def functions(tree):
    out = []

    def walk(node, prefix):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                out.append((prefix + ch.name, ch))
                walk(ch, prefix + ch.name + ".")
            elif isinstance(ch, ast.ClassDef):
                walk(ch, prefix + ch.name + ".")
            else:
                walk(ch, prefix)
    walk(tree, "")
    return out


def own(fn):
    stack, out = list(ast.iter_child_nodes(fn)), []
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            continue
        out.append(n)
        stack.extend(ast.iter_child_nodes(n))
    return out


def _is_service_write(call: ast.Call) -> bool:
    """True when ``call`` is a non-read-only ``*.services.async_call(...)``."""
    if not (isinstance(call.func, ast.Attribute) and call.func.attr == "async_call"):
        return False
    if not (isinstance(call.func.value, ast.Attribute) and call.func.value.attr == "services"):
        return False
    if any(k.arg == "return_response" and isinstance(k.value, ast.Constant) and k.value.value is True
           for k in call.keywords):
        return False
    dom_node = call.args[0] if call.args else next((k.value for k in call.keywords if k.arg == "domain"), None)
    if isinstance(dom_node, ast.Constant) and isinstance(dom_node.value, str) and dom_node.value in READ_ONLY_DOMAINS:
        return False
    return True


def _module_imports(tree: ast.AST) -> tuple[dict[str, tuple[str, str]], dict[str, str]]:
    """Return ({local_name: (mod_file, orig_name)}, {mod_alias: mod_file}) for relative imports."""
    sym_map: dict[str, tuple[str, str]] = {}
    mod_map: dict[str, str] = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom) and n.level >= 1:
            if n.module:
                mod_file = n.module.split(".")[0] + ".py"
                for a in n.names:
                    sym_map[a.asname or a.name] = (mod_file, a.name)
            else:
                for a in n.names:
                    mod_map[a.asname or a.name] = a.name + ".py"
    return sym_map, mod_map


def scan(pkg: Path):
    mods = {p: p.read_text() for p in sorted(pkg.glob("*.py"))}
    fns = []
    trees: dict[str, ast.AST] = {}
    imports: dict[str, tuple[dict[str, tuple[str, str]], dict[str, str]]] = {}
    by_key: dict[tuple[str, str], tuple[Path, str, ast.AST, str]] = {}
    for p, src in mods.items():
        tree = ast.parse(src)
        trees[p.name] = tree
        imports[p.name] = _module_imports(tree)
        for q, fn in functions(tree):
            body = list(fn.body)
            if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant):
                body = body[1:]  # the docstring is no guard
            seg = "\n".join(ast.unparse(b) for b in body)
            fns.append((p, q, fn, seg))
            by_key[(p.name, q)] = (p, q, fn, seg)

    def resolve_call(caller_file: str, caller_q: str, call: ast.Call) -> tuple[str, str] | None:
        f = call.func
        sym_map, mod_map = imports[caller_file]
        if isinstance(f, ast.Name):
            parts = caller_q.split(".")
            for i in range(len(parts) - 1, -1, -1):
                cand = ".".join((*parts[:i], f.id))
                if (caller_file, cand) in by_key:
                    return (caller_file, cand)
            if f.id in sym_map:
                target = sym_map[f.id]
                if (target[0], target[1]) in by_key:
                    return (target[0], target[1])
            return None
        if isinstance(f, ast.Attribute):
            if isinstance(f.value, ast.Name) and f.value.id in ("self", "cls"):
                if "." in caller_q:
                    cls_prefix = caller_q.rsplit(".", 1)[0]
                    cand = f"{cls_prefix}.{f.attr}"
                    if (caller_file, cand) in by_key:
                        return (caller_file, cand)
            elif isinstance(f.value, ast.Name) and f.value.id in mod_map:
                mod_file = mod_map[f.value.id]
                if (mod_file, f.attr) in by_key:
                    return (mod_file, f.attr)
            elif isinstance(f.value, ast.Name) and f.value.id in sym_map:
                mod_file, orig = sym_map[f.value.id]
                cand = f"{orig}.{f.attr}"
                if (mod_file, cand) in by_key:
                    return (mod_file, cand)
        return None

    # writers: qualified fixed point over (file, qualname) keys
    writer_keys: set[tuple[str, str]] = set()
    for _depth in range(4):  # direct callers and up to three wrapper levels
        new: set[tuple[str, str]] = set()
        for p, q, fn, _ in fns:
            key = (p.name, q)
            if key in writer_keys or q.split(".")[-1] == "async_call_later":
                continue
            for n in own(fn):
                if not isinstance(n, ast.Call):
                    continue
                if _is_service_write(n):
                    new.add(key)
                    break
                tgt = resolve_call(p.name, q, n)
                if tgt is not None and tgt in writer_keys:
                    new.add(key)
                    break
        if not new:
            break
        writer_keys |= new

    seams = []
    for p, q, fn, seg in fns:
        nodes = own(fn)
        write_calls = []
        for n in nodes:
            if not isinstance(n, ast.Call):
                continue
            if _is_service_write(n):
                write_calls.append(n)
            else:
                tgt = resolve_call(p.name, q, n)
                if tgt is not None and tgt in writer_keys:
                    write_calls.append(n)
        if not write_calls:
            continue
        first_call = min(write_calls, key=lambda n: n.lineno)
        first = first_call.lineno
        rec = []
        for n in nodes:
            ln = getattr(n, "lineno", 0)
            if ln <= first:
                continue
            if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
                tgts = n.targets if isinstance(n, ast.Assign) else [n.target]
                if any(isinstance(t, (ast.Attribute, ast.Subscript)) for t in tgts):
                    rec.append(ln)
            elif isinstance(n, ast.Call) and name_of(n) in RECORD_CALLS:
                rec.append(ln)
        if not rec:
            continue
        before = seg.split(ast.unparse(first_call))[0]
        guarded = bool(AVAIL.search(seg)) or bool(READER.search(before) and "is None" in before)
        seams.append((str(p.name), q, first, min(rec), not guarded))
    return seams


FIXTURE = '''
async def write(hass, held, entity_id, value, now):
    state = hass.states.get(entity_id)
    if state is None or state.state == "unavailable":
        return
    await hass.services.async_call("number", "set_value", {"entity_id": entity_id, "value": value})
    held.written = (value, now)
'''
PERTURB = ('    if state is None or state.state == "unavailable":', "    if state is None:")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pkg", default="custom_components/heatpump_optimizer")
    ap.add_argument("--null", action="store_true")
    ap.add_argument("--perturb", action="store_true")
    a = ap.parse_args()
    pkg = Path(a.pkg)
    if a.null or a.perturb:
        pkg = Path(tempfile.mkdtemp())
        src = FIXTURE.replace(*PERTURB) if a.perturb else FIXTURE
        (pkg / "fixture.py").write_text(src)
    seams = scan(pkg)
    for f, q, w, r, flag in seams:
        print(f"SEAM {f}::{q} write@{w} record@{r} {'FLAG' if flag else 'ok'}")
    print(f"RESULT seams={len(seams)}")
    print(f"RESULT flagged={sum(1 for s in seams if s[4])}")
    return 0


if __name__ == "__main__":
    if "--controls" in sys.argv:  # the class's null control and perturbation (ratchet.py)
        sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
        import ratchet
        sys.exit(ratchet.main(["--controls", "P11"]))
    sys.exit(main())
