#!/usr/bin/env python3
r"""Code-scanning alerts #78 #80 #81 #82: each rewritten pattern against its original.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/codescan_1217_regex.py

Each original is its pattern literal at BASE (main before the rewrites), read by
`git show` and AST; each rewrite is the same literal in the tree, and #82's the
tree's `standards_scorecard.write_blocks_in`, read by AST (its module imports a
`d11lib` not beside it); so a revert of any site shows here. Prints, per site:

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
      the pathological input at two sizes, each in a forked child killed past
      LIMIT_S; old superlinear for #78 (exponential) and #82 (quadratic).
  RESULT real_mismatches=<n> corpus_unclassified=<n> over_ceiling_old=<n> over_ceiling_new=<n>
      over_ceiling counts #78 and #82 whose larger input took over CEIL_S;
      exit 1 on any mismatch, any unclassified, or any over_ceiling_new.

EXPECTED (tolerance: exact): real_mismatches=0 corpus_unclassified=0
over_ceiling_old=2 over_ceiling_new=0. Perturbation: restore any original pattern in the
tree and its TIME new line grows like its old line.
"""
from __future__ import annotations

import ast
import itertools
import re
import subprocess
import sys
import time
from pathlib import Path

def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(__file__)
CEIL_S = 0.25  # a rewrite's larger pathological input; measured ~0.003 s at most
LIMIT_S = 10.0

BASE = "99d5cea938fce3eb7836ee9f6c272274def7d642"  # main before the rewrites
SITES = {  # site -> (file, a substring only that site's pattern literal holds)
    "78": ("tools/audit/seat/seat_gen.py", "Antigravity"),
    "80": ("tests/entities.py", "(?:node|python3?)"),
    "81": ("tests/entities.py", "nightly_ha=false"),
    "82": ("dev/audit/rounds/round4/D11/standards_scorecard.py", "permissions:\\s*\\n"),
}


def _pattern(site: str, rev: "str | None") -> "re.Pattern | None":
    """The site's pattern literal in `re.compile/search/findall` at `rev` (None: the tree)."""
    rel, key = SITES[site]
    src = ((ROOT / rel).read_text(encoding="utf-8") if rev is None else
           subprocess.run(["git", "-C", str(ROOT), "show", f"{rev}:{rel}"], capture_output=True,
                          text=True, check=True).stdout)
    for node in ast.walk(ast.parse(src)):
        if (isinstance(node, ast.Call) and getattr(node.func, "attr", "") in ("compile", "search", "findall")
                and node.args and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, str) and key in node.args[0].value):
            return re.compile(node.args[0].value, re.M if site == "80" else 0)
    return None


def _scorecard_fn():
    """`write_blocks_in` alone: the scorecard's module imports `d11lib`, which is not beside it."""
    src = (ROOT / "dev/audit/rounds/round4/D11/standards_scorecard.py").read_text(encoding="utf-8")
    fn = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "write_blocks_in"]
    if not fn:
        raise SystemExit("codescan_1217_regex: write_blocks_in is gone from standards_scorecard.py")
    ns = {"re": re}
    exec(compile(ast.Module(body=fn, type_ignores=[]), "standards_scorecard.py", "exec"), ns)
    return ns["write_blocks_in"]


def main() -> int:
    OLD = {k: _pattern(k, BASE) for k in SITES}
    pt, nha, sess = _pattern("80", None), _pattern("81", None), _pattern("78", None)
    if None in OLD.values() or None in (pt, nha, sess):
        raise SystemExit("codescan_1217_regex: a pattern literal is gone (base or tree)")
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

    # #80 and #81 time linear before and after (no superlinear input found), so only
    # #78 and #82 are held to the ceiling; their originals' lines are its null control.
    patho = {
        "78": (lambda n: "/Antigravity.app/Contents/Frameworks/" + "//" * n + "!", (14, 18), (4000, 8000)),
        "80": (lambda n: " node -x" * n + "!", (2000, 4000), (2000, 4000)),
        "81": (lambda n: git81 + " a \\\n" * n + "!", (2000, 4000), (2000, 4000)),
        "82": (lambda n: " permissions:\n" * n + "x", (4000, 8000), (4000, 8000)),
    }
    over = {"old": 0, "new": 0}
    for k, (gen, n_old, n_new) in patho.items():
        for side, fn, ns in (("old", old[k], n_old), ("new", new[k], n_new)):
            for n in ns:
                secs = _timed(fn, gen(n))
                print(f"TIME {k} {side} n={n} s=" + (f"{secs:.4f}" if secs is not None else f">{LIMIT_S}"))
            if k in ("78", "82") and (secs is None or secs > CEIL_S):
                over[side] += 1
    print(f"RESULT real_mismatches={real_mis} corpus_unclassified={cor_mis} "
          f"over_ceiling_old={over['old']} over_ceiling_new={over['new']}")
    return 1 if real_mis or cor_mis or over["new"] else 0


def _timed(fn, arg) -> "float | None":
    """Seconds `fn(arg)` takes in a forked child, None past LIMIT_S (a reverted #78 never ends)."""
    import multiprocessing
    ctx = multiprocessing.get_context("fork")
    out = ctx.Queue()

    def run():
        t0 = time.perf_counter()
        fn(arg)
        out.put(time.perf_counter() - t0)

    child = ctx.Process(target=run)
    child.start()
    child.join(LIMIT_S)
    if child.is_alive():
        child.kill()
        child.join()
        return None
    return out.get()


if __name__ == "__main__":
    sys.exit(main())
