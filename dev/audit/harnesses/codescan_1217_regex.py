#!/usr/bin/env python3
r"""Code-scanning alerts #78 #80 #81 #82: each rewritten pattern against its original.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/codescan_1217_regex.py

The originals are literals below (main 99d5cea938); the rewrites are read from
the tree (the `_PT_PROG` and nightly-ha `re.search` literals of tests/entities.py
by AST, `seat_gen.SESSION_RE` and `standards_scorecard.write_blocks_in` by
AST, its module importing a `d11lib` not beside it), so a revert of any site shows here. Prints, per site:

  REAL <site> inputs=<n> matches_old=<n> matches_new=<n> mismatches=<n>
      over the repository's own inputs: every .github/workflows/*.yml text
      (#80 per line and whole file, #81 tests.yml, #82 per file) and, for #78,
      every `ps -eo args` line of this box plus the self-test's paths.
  CORPUS <site> size=<n> mismatches=<n> stated_class=<n> unclassified=<n>
      an enumerated corpus over the site's own delimiter alphabet; a mismatch
      in the rewrite's stated domain change is classed, any other printed:
      #80 a path beginning with `-` (node and python read it as an option);
      #81 a blank or whitespace-only line inside the continued path list;
      #82 `write` on the line after its `<scope>:`, or an unindented line after
      a blank one, which the original's `\s+` read as indented by the blank
      line's newline (a YAML block ends there).
  TIME <site> <old|new> n=<n> s=<seconds>
      the pathological input at two sizes; old superlinear, new linear.
  RESULT real_mismatches=<n> corpus_unclassified=<n>

EXPECTED (tolerance: exact): real_mismatches=0 corpus_unclassified=0. Perturbation: restore any original pattern in the
tree and its TIME new line grows like its old line.
"""
from __future__ import annotations

import ast
import importlib.util
import itertools
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

OLD = {
    "78": re.compile(
        r"(?:^(?:\S*/)?(?:claude|[Aa]ntigravity(?:-(?:ide|cli|server|agent))?|language_server(?:_[A-Za-z0-9_.-]+)?)(?:\s|$)"
        r"|^/(?:[^\s/]+/)*(?:Google\s+)?Antigravity\.app/Contents/(?:MacOS/\S+|Frameworks/(?:[^\n]+/)*MacOS/\S+|(?:\S+/)*(?:[Aa]ntigravity(?:-(?:ide|cli|server|agent))?|language_server(?:_[A-Za-z0-9_.-]+)?))(?:\s|$))"
    ),
    "80": re.compile(r"(?:^|\s)(?:node|python3?)(?:\s+-\S+)*\s+([\w./-]+\.(?:mjs|py))", re.M),
    "81": re.compile(r'git diff --quiet "\$BASE"\.\.\."\$HEAD" -- \\\n((?:\s+\S+ \\\n)*\s+\S+); then\n'
                     r'\s+echo "nightly_ha=false"'),
    "82": re.compile(r"permissions:\s*\n(?:\s+\S.*\n)*?\s+\S+:\s*write"),
}


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    spec.loader.exec_module(mod)
    return mod


def _scorecard_fn():
    """`write_blocks_in` alone: the scorecard's module imports `d11lib`, which is not beside it."""
    src = (ROOT / "dev/audit/rounds/round4/D11/standards_scorecard.py").read_text(encoding="utf-8")
    fn = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "write_blocks_in"]
    if not fn:
        raise SystemExit("codescan_1217_regex: write_blocks_in is gone from standards_scorecard.py")
    ns = {"re": re}
    exec(compile(ast.Module(body=fn, type_ignores=[]), "standards_scorecard.py", "exec"), ns)
    return ns["write_blocks_in"]


def _entities_literals():
    tree = ast.parse((ROOT / "tests/entities.py").read_text(encoding="utf-8"))
    pt = nha = None
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "_PT_PROG" for t in node.targets):
            pt = re.compile(node.value.args[0].value, re.M)
        if (isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "search" and node.args
                and isinstance(node.args[0], ast.Constant) and "nightly_ha=false" in str(node.args[0].value)):
            nha = re.compile(node.args[0].value)
    if pt is None or nha is None:
        raise SystemExit("codescan_1217_regex: a rewritten literal is gone from tests/entities.py")
    return pt, nha


def main() -> int:
    pt, nha = _entities_literals()
    sess = _load(ROOT / "tools/audit/seat/seat_gen.py", "seat_gen").SESSION_RE
    wbi = _scorecard_fn()
    new = {
        "78": lambda s: bool(sess.search(s)),
        "80": lambda s: pt.findall(s),
        "81": lambda s: (m.group(1) if (m := nha.search(s)) else None),
        "82": wbi,
    }
    old = {
        "78": lambda s: bool(OLD["78"].search(s)),
        "80": lambda s: OLD["80"].findall(s),
        "81": lambda s: (m.group(1) if (m := OLD["81"].search(s)) else None),
        "82": lambda s: len(OLD["82"].findall(s)),
    }
    wf = sorted((ROOT / ".github/workflows").glob("*.y*ml"))
    texts = [p.read_text(encoding="utf-8") for p in wf]
    ps = subprocess.run(["ps", "-eo", "args"], capture_output=True, text=True).stdout.splitlines()[1:]
    real = {
        "78": ps + ["claude", "/usr/bin/claude --x", "/Applications/Antigravity.app/Contents/MacOS/Electron",
                    "/Applications/Antigravity.app/Contents/Frameworks/A B.framework/Helpers/MacOS/x",
                    "/Applications/Google Antigravity.app/Contents/Resources/bin/language_server_macos_arm",
                    "/Applications/Antigravity.app/Contents/Resources/x/antigravity-cli y", "bash -c claude"],
        "80": texts + [ln for t in texts for ln in t.splitlines()],
        "81": [(ROOT / ".github/workflows/tests.yml").read_text(encoding="utf-8")],
        "82": texts,
    }
    truthy = {"78": bool, "80": len, "81": lambda v: v is not None, "82": bool}
    real_mis = 0
    for k in ("78", "80", "81", "82"):
        mis = sum(old[k](s) != new[k](s) for s in real[k])
        real_mis += mis
        mo = sum(1 for s in real[k] if truthy[k](old[k](s)))
        mn = sum(1 for s in real[k] if truthy[k](new[k](s)))
        print(f"REAL {k} inputs={len(real[k])} matches_old={mo} matches_new={mn} mismatches={mis}")

    git81 = 'git diff --quiet "$BASE"..."$HEAD" -- \\\n'
    corpus = {
        # #78: 3-token tails behind the Frameworks/ and Contents/ prefixes (old is exponential past ~14).
        "78": [p + "".join(t) for p in ("/Antigravity.app/Contents/Frameworks/", "/Antigravity.app/Contents/", "")
               for L in range(0, 5) for t in itertools.product(["/", "a", " ", "MacOS/", "claude", "\n"], repeat=L)],
        # #80: tokens after the program; a path beginning with `-` is the stated class.
        "80": ["node" + "".join(t) for L in range(0, 4)
               for t in itertools.product([" ", "\n", "-x", "a.py", "-a.py", "\t", "b.mjs"], repeat=L)],
        # #81: continuation lines; a blank or whitespace-only line inside the list is the stated class.
        "81": [git81 + "".join(t) + ' then\n  echo "nightly_ha=false"' for L in range(0, 5)
               for t in itertools.product([" a \\\n", " b;", "\n", "\t", " \\\n"], repeat=L)],
        # #82: block lines; `write` on a line after its `<scope>:` is the stated class.
        "82": ["".join(t) for L in range(0, 6)
               for t in itertools.product(["permissions:\n", "  c: write\n", "  r: read\n", "x\n", "\n", "  c:\n write\n"],
                                          repeat=L)],
    }
    stated = {
        "78": lambda s: False,
        "80": lambda s: [m for m in old["80"](s) if not m.startswith("-")] == new["80"](s),
        "81": lambda s: re.search(r"\n[ \t]*\n", s) is not None,
        "82": lambda s: re.search(r":[ \t]*\n\s*write", s) is not None
        or re.search(r"\n[ \t]*\n\S", s) is not None,
    }
    cor_mis = 0
    for k, items in corpus.items():
        bad = [s for s in items if old[k](s) != new[k](s)]
        loose = [s for s in bad if not stated[k](s)]
        cor_mis += len(loose)
        print(f"CORPUS {k} size={len(items)} mismatches={len(bad)} stated_class={len(bad) - len(loose)} "
              f"unclassified={len(loose)}" + (f" first={loose[0]!r}" if loose else ""))

    patho = {
        "78": (lambda n: "/Antigravity.app/Contents/Frameworks/" + "//" * n + "!", (12, 16), (4000, 8000)),
        "80": (lambda n: " node -x" * n + "!", (2000, 4000), (2000, 4000)),
        "81": (lambda n: git81 + " a \\\n" * n + "!", (2000, 4000), (2000, 4000)),
        "82": (lambda n: " permissions:\n" * n + "x", (2000, 4000), (2000, 4000)),
    }
    for k, (gen, n_old, n_new) in patho.items():
        for side, fn, ns in (("old", old[k], n_old), ("new", new[k], n_new)):
            for n in ns:
                t0 = time.perf_counter()
                fn(gen(n))
                print(f"TIME {k} {side} n={n} s={time.perf_counter() - t0:.4f}")
    print(f"RESULT real_mismatches={real_mis} corpus_unclassified={cor_mis}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
