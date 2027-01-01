#!/usr/bin/env python3
"""Precompile all D3-s1 code-swap patches once via enclosing-function compilation and marshal cache."""
from __future__ import annotations

import __future__
import ast
import json
import marshal
import sys
import textwrap
import time
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d3_s1_fast_runner as fv  # noqa: E402

ROOT = Path.cwd().resolve()


def _find_enclosing_nodes(tree: ast.AST, line: int) -> list[ast.AST] | None:
    def walk_body(stmts: list[ast.stmt], chain: list[ast.AST]):
        for n in stmts:
            if isinstance(n, ast.ClassDef):
                if n.body and n.body[0].lineno <= line <= (n.end_lineno or n.lineno):
                    return walk_body(n.body, chain + [n])
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if n.body and n.body[0].lineno <= line <= (n.end_lineno or n.lineno):
                    return chain + [n]
            elif isinstance(n, (ast.If, ast.Try, ast.For, ast.While, ast.With)):
                for attr in ("body", "orelse", "finalbody"):
                    sub = getattr(n, attr, None)
                    if sub:
                        res = walk_body(sub, chain)
                        if res is not None:
                            return res
                for h in getattr(n, "handlers", []):
                    res = walk_body(h.body, chain)
                    if res is not None:
                        return res
        return None

    return walk_body(tree.body, [])


def fast_prepare_patch(site: dict, src_cache: dict) -> dict:
    rel = site["file"]
    if rel not in src_cache:
        abs_path = str(ROOT / rel)
        src = (ROOT / rel).read_text(encoding="utf-8")
        tree = ast.parse(src, abs_path)
        mod_co = compile(src, abs_path, "exec")
        has_ann = any(
            isinstance(n, ast.ImportFrom) and n.module == "__future__" and any(a.name == "annotations" for a in n.names)
            for n in tree.body
        )
        flags = __future__.annotations.compiler_flag if has_ann else 0
        src_cache[rel] = (src, src.splitlines(keepends=True), tree, mod_co, flags)
    orig_src, lines, tree, orig_mod_co, flags = src_cache[rel]
    ln = int(site["line"])
    if ln < 1 or ln > len(lines):
        return {"mode": "subprocess", "why": "line_oob"}
    old_line = lines[ln - 1].rstrip("\r\n")
    eol = lines[ln - 1][len(old_line):] or "\n"
    if old_line != site["old"]:
        return {"mode": "subprocess", "why": "old_mismatch"}

    chain = _find_enclosing_nodes(tree, ln)
    if not chain:
        return {"mode": "subprocess", "why": "not_in_fn_body"}

    def _dec_ln(n: ast.AST) -> int:
        decs = getattr(n, "decorator_list", None) or []
        return min([n.lineno] + [d.lineno for d in decs])

    fn_path = [
        ("class" if isinstance(n, ast.ClassDef) else "fn", n.name, n.lineno, _dec_ln(n))
        for n in chain
    ]
    orig_co = fv._find_code_obj(orig_mod_co, fn_path)
    if orig_co is None:
        return {"mode": "subprocess", "why": "code_obj_not_found"}

    fn_node = chain[-1]
    start_l = _dec_ln(fn_node)  # 1-indexed inclusive
    end_l = fn_node.end_lineno or fn_node.lineno  # 1-indexed inclusive
    abs_path = str(ROOT / rel)

    # Slice just the mutated function body and compile with matching class wrapper if nested (for super()/__class__)
    fn_lines = list(lines[start_l - 1 : end_l])
    fn_lines[ln - start_l] = site["new"] + eol
    dedented = textwrap.dedent("".join(fn_lines))
    cls_names = [n.name for n in chain[:-1] if isinstance(n, ast.ClassDef)]
    wrapper_lines = []
    for ci, cn in enumerate(cls_names):
        wrapper_lines.append("    " * ci + f"class {cn}:\n")
    indent = "    " * len(cls_names)
    wrapped_src = "".join(wrapper_lines) + textwrap.indent(dedented, indent)
    try:
        w_tree = ast.parse(wrapped_src, abs_path)
        ast.increment_lineno(w_tree, start_l - 1 - len(cls_names))
        imp_nodes = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
        w_tree.body = imp_nodes + w_tree.body
        w_co = compile(w_tree, abs_path, "exec", flags=flags)
    except SyntaxError:
        # Fallback to full-file compile for exact SyntaxError classification / edge cases
        mut_lines = list(lines)
        mut_lines[ln - 1] = site["new"] + eol
        try:
            mut_mod_co = compile("".join(mut_lines), abs_path, "exec")
        except SyntaxError as exc:
            return {"mode": "syntax_error", "why": str(exc)[:120]}
        mut_co = fv._find_code_obj(mut_mod_co, fn_path)
        if mut_co is None:
            return {"mode": "subprocess", "why": "code_obj_not_found"}
    else:
        cur = w_co
        for cn in cls_names:
            nxt = next((c for c in cur.co_consts if isinstance(c, types.CodeType) and c.co_name == cn), None)
            if nxt is None:
                cur = None
                break
            cur = nxt
        mut_co = None if cur is None else next(
            (c for c in cur.co_consts if isinstance(c, types.CodeType) and c.co_name == fn_node.name),
            None,
        )
        if mut_co is None or mut_co.co_freevars != orig_co.co_freevars or mut_co.co_firstlineno != orig_co.co_firstlineno:
            # Rare fallback: full-file compile ensures identical freevars/qualname/firstlineno
            mut_lines = list(lines)
            mut_lines[ln - 1] = site["new"] + eol
            mut_mod_co = compile("".join(mut_lines), abs_path, "exec")
            mut_co = fv._find_code_obj(mut_mod_co, fn_path)
            if mut_co is None:
                return {"mode": "subprocess", "why": "code_obj_not_found"}

    if fv._code_struct_eq(orig_co, mut_co):
        return {"mode": "bytecode_identical", "why": "orig_co==mut_co"}
    if (
        orig_co.co_freevars != mut_co.co_freevars
        or orig_co.co_argcount != mut_co.co_argcount
        or orig_co.co_posonlyargcount != mut_co.co_posonlyargcount
        or orig_co.co_kwonlyargcount != mut_co.co_kwonlyargcount
        or (orig_co.co_flags & (0x20 | 0x80 | 0x100 | 0x200)) != (mut_co.co_flags & (0x20 | 0x80 | 0x100 | 0x200))
    ):
        return {"mode": "subprocess", "why": "code_sig_differs"}
    return {
        "mode": "code_swap",
        "module": "heatpump_optimizer." + Path(rel).stem,
        "path": fn_path,
        "orig_co": orig_co,
        "mut_co": mut_co,
    }


def main() -> int:
    t0 = time.monotonic()
    sites = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out_path = Path(sys.argv[2])
    src_cache: dict = {}
    cache: dict[str, dict] = {}
    modes: dict[str, int] = {}
    for i, s in enumerate(sites):
        p = fast_prepare_patch(s, src_cache)
        cache[s["site_id"]] = p
        modes[p["mode"]] = modes.get(p["mode"], 0) + 1
        if (i + 1) % 500 == 0:
            print(f"cached {i+1}/{len(sites)} dt={time.monotonic()-t0:.1f}s", flush=True)
    # Cross-check 10 random code_swap patches against full-file prepare_patch
    checked = 0
    for s in sites[::max(1, len(sites) // 10)][:10]:
        p_fast = cache[s["site_id"]]
        p_full = fv.prepare_patch(s, {k: (v[0], v[2], v[3]) for k, v in src_cache.items()})
        assert p_fast["mode"] == p_full["mode"], (s["site_id"], p_fast["mode"], p_full["mode"])
        if p_fast["mode"] == "code_swap":
            assert fv._code_struct_eq(p_fast["mut_co"], p_full["mut_co"]), f"bytecode mismatch on {s['site_id']}"
            assert p_fast["orig_co"].co_firstlineno == p_full["orig_co"].co_firstlineno
            assert p_fast["mut_co"].co_firstlineno == p_full["mut_co"].co_firstlineno
        checked += 1
    out_path.write_bytes(marshal.dumps(cache))
    print(f"DONE cached={len(cache)} checked_exact={checked} modes={modes} size_mb={out_path.stat().st_size/1e6:.1f} wall={time.monotonic()-t0:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
