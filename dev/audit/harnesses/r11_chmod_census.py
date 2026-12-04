#!/usr/bin/env python3
"""Every file-mode site in the tracked Python, against CodeQL py/overly-permissive-file.

The class of code-scanning alert #70 (``tests/case_select.py``, closed by the
r11-hotfix-security-alerts pull request) is a mode granting group or other
bits. THE RULE enumerates its seams by syntax, not by example: every call in a
tracked ``*.py`` file (``git ls-files``) whose callee is an attribute named
``chmod``, ``fchmod`` or ``lchmod``, or is ``os.open`` with a mode argument.
Each site falls in exactly one bucket:

    owner_only  the mode folds to a constant with no group/other bit (0o077 clear)
    sink        ``os.chmod``/``os.open`` with an integer-literal mode carrying a
                group/other bit: what the query's ``chmod_call``/``open_call``
                predicates match (``IntegerLiteral``), so CodeQL alerts on it
    computed    ``os.chmod``/``os.open`` with a group/other bit, mode not an
                integer literal (``0o600 | 0o044``): not an ``IntegerLiteral``,
                no alert; each is listed by line
    path        ``<path>.chmod(...)`` (``pathlib``) with a group/other bit: the
                query models only ``os.chmod`` and ``os.open``, no alert
    unknown     a mode the census cannot fold (a name, a call): listed by line

Null control: ``--self-test`` runs the rule over a planted source holding one
site of every bucket and refuses unless each lands where stated; the base
commit's ``tests/case_select.py`` line (``os.chmod(q, 0o755)``) is a ``sink``.

    python3 dev/audit/harnesses/r11_chmod_census.py [--self-test] [--list BUCKET]
"""
import ast
import subprocess
import sys
import warnings
from collections import Counter

BUCKETS = ("owner_only", "sink", "computed", "path", "unknown")


def _fold(node):
    """The integer a mode expression folds to, or None."""
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return node.value
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.BitOr, ast.BitAnd, ast.Add)):
        a, b = _fold(node.left), _fold(node.right)
        if a is None or b is None:
            return None
        return {ast.BitOr: a | b, ast.BitAnd: a & b, ast.Add: a + b}[type(node.op)]
    return None


def sites(source):
    """[(line, bucket, mode text)] for one module's source."""
    out = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        tree = ast.parse(source)
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call) or not isinstance(n.func, ast.Attribute):
            continue
        name = n.func.attr
        is_os = isinstance(n.func.value, ast.Name) and n.func.value.id == "os"
        if name in ("chmod", "fchmod", "lchmod"):
            pos = 1 if is_os else 0
            kw = "mode"
        elif name == "open" and is_os:
            pos, kw = 2, "mode"
        else:
            continue
        mode = n.args[pos] if len(n.args) > pos else next(
            (k.value for k in n.keywords if k.arg == kw), None)
        if mode is None:
            continue  # os.open with no mode: default 0o777 & ~umask, not a chmod
        value = _fold(mode)
        text = ast.get_source_segment(source, mode) or ast.unparse(mode)
        if value is None:
            bucket = "unknown"
        elif value & 0o077 == 0:
            bucket = "owner_only"
        elif not is_os:
            bucket = "path"
        elif isinstance(mode, ast.Constant):
            bucket = "sink"
        else:
            bucket = "computed"
        out.append((n.lineno, bucket, text))
    return out


def census():
    files = subprocess.run(["git", "ls-files", "-z", "*.py"], capture_output=True,
                           check=True, text=True).stdout.split("\0")
    rows = []
    for f in filter(None, files):
        try:
            with open(f, encoding="utf-8") as fh:
                src = fh.read()
            rows += [(f, *s) for s in sites(src)]
        except (OSError, SyntaxError, UnicodeDecodeError):
            rows.append((f, 0, "unknown", "<unparsed>"))
    return sorted(rows)


PLANTED = '''
import os, pathlib
os.chmod(p, 0o755)
os.chmod(p, 0o700)
os.chmod(p, 0o600 | 0o044)
pathlib.Path(p).chmod(0o755)
pathlib.Path(p).chmod(0o600)
os.chmod(p, m)
os.open(p, os.O_CREAT, 0o644)
os.open(p, os.O_RDONLY)
'''
PLANTED_WANT = ["sink", "owner_only", "computed", "path", "owner_only", "unknown", "sink"]


def main(argv):
    if "--self-test" in argv:
        got = [b for _, b, _ in sorted(sites(PLANTED))]
        ok = got == PLANTED_WANT
        print(f"CHMOD-CENSUS SELF-TEST: {'PASSED' if ok else 'FAILED'} {got}")
        return 0 if ok else 1
    rows = census()
    want = argv[argv.index("--list") + 1] if "--list" in argv else None
    for f, line, bucket, text in rows:
        if want is None and bucket != "owner_only" or bucket == want:
            print(f"{bucket:10} {f}:{line}  {text}")
    counts = Counter(b for _, _, b, _ in rows)
    for b in BUCKETS:
        print(f"RESULT {b}={counts.get(b, 0)}")
    print(f"RESULT sites={len(rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
