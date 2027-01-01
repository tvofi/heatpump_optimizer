"""Put each changed function back as it was before the change, alone, and ask the census whether it notices.

    python3 putback.py REPO BASE HEAD   (PYTHONPATH: the head tree's tests/hastub and tests)

Prints every function whose old, hand-written text the check
"every finite-float coercion is const.finite_float or a dispositioned site, in any spelling" lets back in.
"""
import ast
import pathlib
import subprocess
import sys
import tempfile

import finite_boundary as fb

repo, base, head = sys.argv[1:4]
PKG = "custom_components/heatpump_optimizer"


def git(*args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout


def sources(rev):
    names = [n for n in git("ls-tree", "--name-only", rev, f"{PKG}/").split() if n.endswith(".py")]
    return {n.rsplit("/", 1)[1]: git("show", f"{rev}:{n}") for n in names}


def functions(text):
    """Every function by its qualified name: its first and last line and its tree."""
    out = {}

    def walk(node, where):
        for c in ast.iter_child_nodes(node):
            if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                q = f"{where}.{c.name}".lstrip(".")
                if not isinstance(c, ast.ClassDef):
                    first = min([c.lineno, *(d.lineno for d in c.decorator_list)])
                    out[q] = (first, c.end_lineno, ast.dump(c))
                walk(c, q)
            else:
                walk(c, where)
    walk(ast.parse(text), "")
    return out


class Heard:
    def __init__(self):
        self.said = []

    def check(self, name, ok, detail=""):
        self.said.append((name, bool(ok), detail))
        return bool(ok)


def census(files):
    """What the real check says about ``files``: (green, its detail)."""
    with tempfile.TemporaryDirectory() as where:
        for name, text in files.items():
            (pathlib.Path(where) / name).write_text(text)
        was, fb.PKG = fb.PKG, pathlib.Path(where)
        held, fb.R = fb.R, Heard()
        try:
            fb._finite_float_census()
            name, ok, detail = fb.R.said[0]
        finally:
            fb.PKG, fb.R = was, held
    return ok, detail


_reads, _known = fb._hand_reads, {}


def remembered(files):
    """``_hand_reads``, each file read once: only the file put back changes between two questions."""
    found = fb.Counter()
    for item in files.items():
        if item not in _known:
            _known[item] = _reads(dict([item]))
        found.update(_known[item])
    return found


fb._hand_reads = remembered
old, new = sources(base), sources(head)
print("the head as it is:", census(new)[0])
quiet = []
loud = 0
for name in new:
    a, b = functions(old.get(name, "")), functions(new[name])
    for q, (first, last, tree) in a.items():
        if q in b and b[q][2] == tree:
            continue
        before = old[name].split("\n")[first - 1:last]
        lines = new[name].split("\n")
        if q in b:
            lines[b[q][0] - 1:b[q][1]] = before
        else:
            lines += ["", "", *before] if not before[0].startswith(" ") else ["", "", "class Back:", *before]
        ok, detail = census({**new, name: "\n".join(lines)})
        loud += not ok
        if ok:
            quiet.append(f"{name}::{q}")
print(f"RESULT put_back_and_noticed={loud}")
print(f"RESULT put_back_and_not_noticed={len(quiet)}")
for site in quiet:
    print("  NOT NOTICED", site)
