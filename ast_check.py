#!/usr/bin/env python3
"""Verify only comments/docstrings changed between <base> and <head>."""
from __future__ import annotations

import ast
import subprocess
import sys


def _strip_docstrings(tree: ast.AST) -> ast.AST:
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if (
                node.body
                and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Constant)
                and isinstance(node.body[0].value.value, str)
            ):
                node.body = node.body[1:]
    return tree


def _collect_strings(tree: ast.AST) -> list[str]:
    out: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            out.append(node.value)
    return out


def _collect_print_strings(tree: ast.AST) -> list[str]:
    out: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            name = ""
            if isinstance(fn, ast.Name):
                name = fn.id
            elif isinstance(fn, ast.Attribute):
                name = fn.attr
            if name in ("print", "check", "section", "warn", "error", "info", "debug"):
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                        out.append(sub.value)
    return out


def _show(ref: str, path: str) -> str:
    return subprocess.check_output(["git", "show", f"{ref}:{path}"], text=True)


def check_python(base: str, head: str, path: str) -> tuple[bool, bool, str]:
    old_src = _show(base, path)
    new_src = _show(head, path)
    old_tree = _strip_docstrings(ast.parse(old_src, filename=f"{base}:{path}"))
    new_tree = _strip_docstrings(ast.parse(new_src, filename=f"{head}:{path}"))
    ast_eq = ast.dump(old_tree, include_attributes=False) == ast.dump(new_tree, include_attributes=False)
    old_strs = _collect_strings(old_tree)
    new_strs = _collect_strings(new_tree)
    str_eq = old_strs == new_strs
    old_p = _collect_print_strings(old_tree)
    new_p = _collect_print_strings(new_tree)
    p_eq = old_p == new_p
    if ast_eq and str_eq and p_eq:
        return True, True, (
            f"AST equal without docstrings; {len(old_strs)} non-docstring strings "
            f"and {len(old_p)} printed/check strings identical"
        )
    if not ast_eq:
        return False, (str_eq and p_eq), "AST DIFFERS without docstrings"
    return False, False, "non-docstring/printed strings DIFFER"


def _split_inline_js(line: str) -> tuple[str, str]:
    quote = None
    escaped = False
    i = 0
    while i < len(line):
        ch = line[i]
        if escaped:
            escaped = False
            i += 1
            continue
        if ch == "\\" and quote:
            escaped = True
            i += 1
            continue
        if quote:
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch in ("\x27", "\"", "`"):
            quote = ch
        elif ch == "/" and i + 1 < len(line) and line[i + 1] == "/":
            return line[:i], line[i:]
        i += 1
    return line, ""


def _split_inline_hash(line: str) -> tuple[str, str]:
    quote = None
    escaped = False
    for i, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and quote == "\"":
            escaped = True
            continue
        if quote:
            if ch == quote:
                quote = None
            continue
        if ch in ("\x27", "\""):
            quote = ch
        elif ch == "#":
            return line[:i], line[i:]
    return line, ""


def _is_comment_line(line: str, ext: str) -> bool:
    s = line.lstrip()
    if not s:
        return True
    if ext in (".sh", ".yml", ".yaml", ".txt"):
        if s.startswith("#!"):
            return False
        return s.startswith("#")
    if ext in (".mjs", ".js"):
        return s.startswith("//") or s.startswith("/*") or s.startswith("*") or s.startswith("*/")
    return False


def check_comment_diff(base: str, head: str, path: str, ext: str) -> tuple[bool, bool, str]:
    diff = subprocess.check_output(
        ["git", "diff", "-U0", f"{base}..{head}", "--", path], text=True
    )
    hunks: list[tuple[list[str], list[str]]] = []
    cur_r: list[str] = []
    cur_a: list[str] = []
    for line in diff.splitlines():
        if line.startswith("@@"):
            if cur_r or cur_a:
                hunks.append((cur_r, cur_a))
                cur_r, cur_a = [], []
        elif line.startswith("---") or line.startswith("+++"):
            continue
        elif line.startswith("-"):
            cur_r.append(line[1:])
        elif line.startswith("+"):
            cur_a.append(line[1:])
    if cur_r or cur_a:
        hunks.append((cur_r, cur_a))
    splitter = _split_inline_hash if ext in (".sh", ".yml", ".yaml", ".txt") else _split_inline_js
    for r_lines, a_lines in hunks:
        r_nc = []
        a_nc = []
        for rl in r_lines:
            if not _is_comment_line(rl, ext):
                code, com = splitter(rl)
                if not com:
                    return False, False, f"removed non-comment line: {rl!r}"
                r_nc.append(code.rstrip())
        for al in a_lines:
            if not _is_comment_line(al, ext):
                code, com = splitter(al)
                if not com:
                    return False, False, f"added non-comment line: {al!r}"
                a_nc.append(code.rstrip())
        if r_nc != a_nc:
            return False, False, f"code prefix changed: {r_nc!r} != {a_nc!r}"
    return True, True, f"comment-only diff ({len(hunks)} hunks); code/strings untouched"


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: ast_check.py <base> <head>", file=sys.stderr)
        return 2
    base, head = sys.argv[1], sys.argv[2]
    files = [
        f for f in subprocess.check_output(
            ["git", "diff", "--name-only", f"{base}..{head}"], text=True
        ).splitlines() if f.strip()
    ]
    ok = True
    py_count = 0
    str_ok = 0
    other_count = 0
    for path in files:
        if path.endswith(".py"):
            py_count += 1
            good, seq, msg = check_python(base, head, path)
            if seq:
                str_ok += 1
        elif path.endswith((".mjs", ".js", ".sh", ".yml", ".yaml", ".txt")):
            other_count += 1
            ext = "." + path.rsplit(".", 1)[1]
            good, seq, msg = check_comment_diff(base, head, path, ext)
            if seq:
                str_ok += 1
        else:
            good, seq, msg = False, False, "unexpected file type"
        label = "OK  " if good else "FAIL"
        print(f"{label} {path}: {msg}")
        if not good:
            ok = False
    verdict = "PASS" if ok else "FAIL"
    print(f"Checked {len(files)} file(s) ({py_count} .py, {other_count} non-.py), strings identical: {str_ok}/{len(files)}: {verdict}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
