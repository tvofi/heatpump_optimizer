#!/usr/bin/env python3
"""Independent strict verifier for comment/docstring-only diffs."""
from __future__ import annotations

import ast
import io
import re
import subprocess
import sys
import tokenize

DIRECTIVE_RE = re.compile(
    r"#\s*(?:type:\s*ignore|noqa|pragma:|pylint:|mypy:|ruff:|fmt:|isort:|pyright:|bandit:|nosec|coding[:=])",
    re.IGNORECASE,
)


def _git_show(ref: str, path: str) -> str:
    return subprocess.check_output(["git", "show", f"{ref}:{path}"], text=True)


def _docstring_ranges(tree: ast.AST) -> set[tuple[int, int, int, int]]:
    ranges: set[tuple[int, int, int, int]] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if (
                node.body
                and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Constant)
                and isinstance(node.body[0].value.value, str)
            ):
                c = node.body[0].value
                ranges.add((c.lineno, c.col_offset, c.end_lineno, c.end_col_offset))
    return ranges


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


def _collect_all_strings(tree: ast.AST) -> list[str]:
    return [
        n.value for n in ast.walk(tree)
        if isinstance(n, ast.Constant) and isinstance(n.value, str)
    ]


def _collect_directive_comments(src: str) -> list[str]:
    out: list[str] = []
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.type == tokenize.COMMENT and DIRECTIVE_RE.search(tok.string):
            out.append(tok.string.strip())
    return out


def _tokens_no_comments_or_docstrings(src: str, doc_ranges: set[tuple[int, int, int, int]]) -> list[tuple[int, str]]:
    out: list[tuple[int, str]] = []
    skip_nl_after_doc = False
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.type in (tokenize.COMMENT, tokenize.NL, tokenize.ENCODING):
            continue
        if tok.type == tokenize.STRING and (tok.start[0], tok.start[1], tok.end[0], tok.end[1]) in doc_ranges:
            skip_nl_after_doc = True
            continue
        if skip_nl_after_doc and tok.type == tokenize.NEWLINE:
            skip_nl_after_doc = False
            continue
        skip_nl_after_doc = False
        out.append((tok.type, tok.string))
    return out


def check_py(base: str, head: str, path: str) -> tuple[bool, str]:
    old_src = _git_show(base, path)
    new_src = _git_show(head, path)
    old_tree = ast.parse(old_src, filename=f"{base}:{path}")
    new_tree = ast.parse(new_src, filename=f"{head}:{path}")

    old_docs = _docstring_ranges(old_tree)
    new_docs = _docstring_ranges(new_tree)
    old_toks = _tokens_no_comments_or_docstrings(old_src, old_docs)
    new_toks = _tokens_no_comments_or_docstrings(new_src, new_docs)

    old_dir = _collect_directive_comments(old_src)
    new_dir = _collect_directive_comments(new_src)

    old_stripped = _strip_docstrings(old_tree)
    new_stripped = _strip_docstrings(new_tree)
    ast_eq = ast.dump(old_stripped, include_attributes=False) == ast.dump(new_stripped, include_attributes=False)

    old_strs = _collect_all_strings(old_stripped)
    new_strs = _collect_all_strings(new_stripped)

    issues = []
    if not ast_eq:
        issues.append("AST differs without docstrings")
    if old_strs != new_strs:
        issues.append("non-docstring string constants differ")
    if old_toks != new_toks:
        issues.append(f"token stream differs (old={len(old_toks)}, new={len(new_toks)})")
    if old_dir != new_dir:
        issues.append(f"directive comments differ: {old_dir!r} vs {new_dir!r}")

    if issues:
        return False, "; ".join(issues)
    return True, (
        f"AST+tokens equal (excl. docstrings/comments); "
        f"{len(old_strs)} non-doc strings, {len(old_dir)} directives unchanged"
    )


def _strip_js_comments_bytes(src: str) -> str:
    """Replace // line comments and /* */ block comments with spaces, preserving newlines."""
    out: list[str] = []
    i = 0
    n = len(src)
    in_str: str | None = None
    while i < n:
        ch = src[i]
        if in_str:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(src[i + 1])
                i += 2
                continue
            if ch == in_str:
                in_str = None
            i += 1
            continue
        if ch in ("'", '"', "`"):
            in_str = ch
            out.append(ch)
            i += 1
            continue
        if ch == "/" and i + 1 < n and src[i + 1] == "/":
            while i < n and src[i] != "\n":
                i += 1
            continue
        if ch == "/" and i + 1 < n and src[i + 1] == "*":
            i += 2
            while i + 1 < n and not (src[i] == "*" and src[i + 1] == "/"):
                if src[i] == "\n":
                    out.append("\n")
                i += 1
            i += 2
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def check_mjs(base: str, head: str, path: str) -> tuple[bool, str]:
    old_src = _git_show(base, path)
    new_src = _git_show(head, path)
    old_code = [ln.rstrip() for ln in _strip_js_comments_bytes(old_src).splitlines() if ln.strip()]
    new_code = [ln.rstrip() for ln in _strip_js_comments_bytes(new_src).splitlines() if ln.strip()]
    if old_code != new_code:
        return False, "non-comment JS lines differ"
    return True, f"JS non-comment code identical ({len(old_code)} non-empty code lines)"


def check_txt(base: str, head: str, path: str) -> tuple[bool, str]:
    old_lines = _git_show(base, path).splitlines()
    new_lines = _git_show(head, path).splitlines()
    old_nc = [ln for ln in old_lines if ln.strip() and not ln.lstrip().startswith("#")]
    new_nc = [ln for ln in new_lines if ln.strip() and not ln.lstrip().startswith("#")]
    if old_nc != new_nc:
        return False, "non-comment text lines differ"
    old_shebang = [ln for ln in old_lines if ln.startswith("#!")]
    new_shebang = [ln for ln in new_lines if ln.startswith("#!")]
    if old_shebang != new_shebang:
        return False, "shebang lines differ"
    return True, f"txt non-comment lines identical ({len(old_nc)} lines)"


def main() -> int:
    base, head = sys.argv[1], sys.argv[2]
    files = [
        f for f in subprocess.check_output(
            ["git", "diff", "--name-only", f"{base}...{head}"], text=True
        ).splitlines() if f.strip()
    ]
    ok = True
    counts = {"py": 0, "mjs": 0, "txt": 0, "other": 0}
    for path in files:
        if path.endswith(".py"):
            counts["py"] += 1
            good, msg = check_py(base, head, path)
        elif path.endswith(".mjs"):
            counts["mjs"] += 1
            good, msg = check_mjs(base, head, path)
        elif path.endswith(".txt"):
            counts["txt"] += 1
            good, msg = check_txt(base, head, path)
        else:
            counts["other"] += 1
            good, msg = False, "unexpected file type"
        print(f"{'OK  ' if good else 'FAIL'} {path}: {msg}")
        if not good:
            ok = False
    print(
        f"Checked {len(files)} file(s) "
        f"({counts['py']} .py, {counts['mjs']} .mjs, {counts['txt']} .txt, {counts['other']} other): "
        f"{'PASS' if ok else 'FAIL'}"
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
