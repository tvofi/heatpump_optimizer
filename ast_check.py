#!/usr/bin/env python3
"""Verify that a diff from base to HEAD changes comments/docstrings only.

For Python files, compares ast.dump() after stripping docstrings (and keeping
Pass() placeholder only if a docstring was the sole body statement).
For .mjs/.js/.sh/.yml/.yaml files, verifies every changed line touches only
comment text (never code, shebang, or forbidden paths).
"""

from __future__ import annotations

import ast
import re
import subprocess
import sys

FORBIDDEN_PREFIXES = (
    "custom_components/",
    ".cursor/rules/",
    ".agents/",
    ".claude/rules/",
    "dev/governance/",
    ".claude/skills/",
    "CLAUDE.md",
    "AGENTS.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".claude/workflows/web-fragments.md",
)


def strip_docstrings(tree: ast.AST) -> ast.AST:
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if (
                node.body
                and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Constant)
                and isinstance(node.body[0].value.value, str)
            ):
                node.body = node.body[1:]
                if not node.body:
                    node.body = [ast.Pass()]
    return tree


def git_show(ref: str, path: str) -> str:
    return subprocess.check_output(["git", "show", f"{ref}:{path}"], text=True)


def check_python(base: str, head: str, path: str) -> tuple[bool, str]:
    old_src = git_show(base, path)
    new_src = git_show(head, path)
    old_tree = strip_docstrings(ast.parse(old_src, filename=f"{base}:{path}"))
    new_tree = strip_docstrings(ast.parse(new_src, filename=f"{head}:{path}"))
    if ast.dump(old_tree, include_attributes=False) == ast.dump(new_tree, include_attributes=False):
        return True, "AST equal without docstrings"
    return False, "AST DIFFERS without docstrings"


def _split_inline_hash(line: str) -> tuple[str, str]:
    quote = None
    escaped = False
    for i, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and quote == '"':
            escaped = True
            continue
        if quote:
            if ch == quote:
                quote = None
            continue
        if ch in ("'", '"'):
            quote = ch
        elif ch == "#":
            return line[:i], line[i:]
    return line, ""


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
        if ch in ("'", '"', "`"):
            quote = ch
        elif ch == "/" and i + 1 < len(line) and line[i + 1] == "/":
            return line[:i], line[i:]
        i += 1
    return line, ""


def _is_comment_line(line: str, ext: str) -> bool:
    s = line.lstrip()
    if not s:
        return True
    if ext in (".sh", ".yml", ".yaml"):
        if s.startswith("#!"):
            return False
        return s.startswith("#")
    if ext in (".mjs", ".js"):
        return s.startswith("//") or s.startswith("/*") or s.startswith("*") or s.startswith("*/")
    return False


def check_comment_diff(base: str, head: str, path: str, ext: str) -> tuple[bool, str]:
    diff = subprocess.check_output(
        ["git", "diff", "-U0", f"{base}..{head}", "--", path], text=True
    )
    removed: list[str] = []
    added: list[str] = []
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

    splitter = _split_inline_hash if ext in (".sh", ".yml", ".yaml") else _split_inline_js
    for r_lines, a_lines in hunks:
        r_noncomment = []
        a_noncomment = []
        for rl in r_lines:
            if not _is_comment_line(rl, ext):
                code, com = splitter(rl)
                if not com:
                    return False, f"removed non-comment line: {rl!r}"
                r_noncomment.append(code.rstrip())
        for al in a_lines:
            if not _is_comment_line(al, ext):
                code, com = splitter(al)
                if not com:
                    return False, f"added non-comment line: {al!r}"
                a_noncomment.append(code.rstrip())
        if r_noncomment != a_noncomment:
            return False, f"code prefix changed: {r_noncomment!r} != {a_noncomment!r}"
    return True, f"comment-only diff ({len(hunks)} hunks)"


def main() -> int:
    if len(sys.argv) < 2 or len(sys.argv) > 3:
        print("usage: ast_check.py <base> [head]", file=sys.stderr)
        return 2
    base = sys.argv[1]
    head = sys.argv[2] if len(sys.argv) == 3 else "HEAD"
    files = [
        f
        for f in subprocess.check_output(
            ["git", "diff", "--name-only", f"{base}..{head}"], text=True
        ).splitlines()
        if f.strip()
    ]
    if not files:
        print("OK: 0 changed files")
        return 0
    ok = True
    for path in files:
        if any(path == p or path.startswith(p) for p in FORBIDDEN_PREFIXES):
            print(f"FAIL {path}: forbidden path")
            ok = False
            continue
        if path.endswith(".py"):
            good, msg = check_python(base, head, path)
        elif path.endswith((".mjs", ".js", ".sh", ".yml", ".yaml")):
            ext = "." + path.rsplit(".", 1)[1]
            good, msg = check_comment_diff(base, head, path, ext)
        else:
            good, msg = False, "unexpected file type"
        print(f"{'OK  ' if good else 'FAIL'} {path}: {msg}")
        if not good:
            ok = False
    print(f"Checked {len(files)} file(s): {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
