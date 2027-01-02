#!/usr/bin/env python3
r"""Code-scanning alerts #78 #80 #81 #82: each rewrite against its original.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/codescan_1217_regex.py

Each original is its pattern literal at BASE (main before the rewrites), read by
`git show` and AST; PREV is the first rewrite's literal (head ecf6a934, which
CodeQL still flagged for #78 #80 #81). The tree's implementation is read by AST:
`seat_gen.is_session` (#78), `entities._pt_progs` (#80), `entities._nha_spec_lines`
(#81), `standards_scorecard.write_blocks_in` (#82); where a site's function is
gone, its pattern literal in the tree is used instead, so a revert of any site
shows here. Prints, per site:

  NESTED <site> regexes=<n> nested=<n>
      every regex the site's tree implementation compiles, parsed by `re._parser`:
      nested counts a repeat (`*` `+` `?` `{m,n}`) holding another repeat in its
      body -- the shape CodeQL's py/redos model needs to report a pump, whatever
      the engine (`(X+)*`, `(\s+-\S+)*`, `(\S+/)?`). A string parse holds none.

  REAL <site> inputs=<n> matches_old=<n> matches_new=<n> mismatches=<n>
      over the repository's own inputs: every .github/workflows/*.yml text
      (#80 per line and whole file, #81 tests.yml, #82 per file) and, for #78,
      every `ps -eo args` line of this box plus the self-test's paths.
  CORPUS <site> size=<n> mismatches=<n> stated_class=<n> unclassified=<n>
      an enumerated corpus over the site's own delimiter alphabet; a mismatch
      in the rewrite's stated domain change is classed, any other printed:
      #80 a path beginning with `-` (node and python read it as an option);
      #81 a blank or whitespace-only line inside the continued path list, or
      indentation holding whitespace other than space and tab (`\r`, `\v`);
      #82 `write` on the line after its `<scope>:`, or an unindented line after
      a blank one, which the original's `\s+` read as indented by the blank
      line's newline (a YAML block ends there). Each corpus holds CodeQL's
      pump for the site, and `prev_mismatches` counts inputs where the tree
      differs from PREV (0: the string parses keep every PREV match).
  TIME <site> <old|new> n=<n> s=<seconds>
      the pathological input at two sizes, each in a forked child killed past
      LIMIT_S; old superlinear for #78 (exponential) and #82 (quadratic).
  TIME <site> pump x=<'\x7f'|'x7f'> n=<PUMP_N> s=<seconds>
      the tree's implementation on CodeQL's own pump string for #78 #80 #81,
      PUMP_N repetitions, its `x7f` read as DEL and as the letters.
  RESULT nested=<n> real_mismatches=<n> corpus_unclassified=<n> prev_mismatches=<n> over_ceiling_old=<n> over_ceiling_new=<n>
      over_ceiling counts #78 and #82 whose larger input took over CEIL_S (and,
      for new, any CodeQL pump over PUMP_CEIL_S); exit 1 on any nested, mismatch,
      unclassified, prev mismatch, or over_ceiling_new.

EXPECTED (tolerance: exact): nested=0 real_mismatches=0 corpus_unclassified=0
prev_mismatches=0 over_ceiling_old=2 over_ceiling_new=0. Perturbation: restore any
PREV pattern in the tree and its NESTED line reads nested=1 (at PREV, nested=3);
restore a BASE one and its TIME new line also grows like its old line.
"""
from __future__ import annotations

import ast
import itertools
import re
import re._parser as _sre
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
PUMP_N = 50_000  # repetitions of CodeQL's pump, the size the 4335-r3 brief names
PUMP_CEIL_S = 0.1  # each pump's ceiling at PUMP_N

BASE = "99d5cea938fce3eb7836ee9f6c272274def7d642"  # main before the rewrites
PREV = "ecf6a9340e729cdb9aaa868eec7ffad7196acab3"  # the first rewrite, still flagged for #78 #80 #81
TREE_FN = {  # site -> (file, the top-level names its tree implementation is, function last)
    "78": ("tools/audit/seat/seat_gen.py", ("_SESSION_NAME", "_APP", "_token", "_dirs", "_app_binary", "is_session")),
    "80": ("tests/entities.py", ("_PT_PROG_PATH", "_pt_progs")),
    "81": ("tests/entities.py", ("_nha_spec_lines",)),
    "82": ("dev/audit/rounds/round4/D11/standards_scorecard.py", ("write_blocks_in",)),
}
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


def _tree_fn(site: str):
    """The site's tree implementation and the regex sources it compiles, by AST (no import: the
    scorecard's module imports a `d11lib` not beside it, entities.py runs the suite); None when gone."""
    rel, names = TREE_FN[site]
    nodes = {}
    for n in ast.parse((ROOT / rel).read_text(encoding="utf-8")).body:
        key = n.name if isinstance(n, ast.FunctionDef) else (
            n.targets[0].id if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) else None)
        if key in names:
            nodes[key] = n
    if names[-1] not in nodes or set(names) - set(nodes):
        return None, []
    ns = {"re": re}
    exec(compile(ast.Module(body=[nodes[k] for k in names], type_ignores=[]), rel, "exec"), ns)
    return ns[names[-1]], _regex_sources(nodes.values())


def _regex_sources(nodes) -> "list[str]":
    """Every string literal passed first to an `re.<fn>` call under `nodes`."""
    out = []
    for top in nodes:
        for n in ast.walk(top):
            if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)
                    and n.func.value.id == "re" and n.args and isinstance(n.args[0], ast.Constant)
                    and isinstance(n.args[0].value, str)):
                out.append(n.args[0].value)
    return out


_REPEATS = {_sre.MAX_REPEAT, _sre.MIN_REPEAT} | ({_sre.POSSESSIVE_REPEAT} if hasattr(_sre, "POSSESSIVE_REPEAT") else set())


def nested_repeats(source: str) -> int:
    """How many repeats in `source`'s parse hold another repeat in their body."""
    def walk(items, inside):
        hits = 0
        for op, av in items:
            if op in _REPEATS:
                hits += inside > 0
                hits += walk(av[2], inside + 1)
            elif op == _sre.SUBPATTERN:
                hits += walk(av[-1], inside)
            elif op == _sre.BRANCH:
                hits += sum(walk(alt, inside) for alt in av[1])
            elif op in (_sre.ASSERT, _sre.ASSERT_NOT):
                hits += walk(av[1], inside)
            elif op == getattr(_sre, "ATOMIC_GROUP", None):
                hits += walk(av, inside)
        return hits
    return walk(_sre.parse(source), 0)


def main() -> int:
    OLD = {k: _pattern(k, BASE) for k in SITES}
    PRV = {k: _pattern(k, PREV) for k in ("78", "80", "81")}
    if None in OLD.values() or None in PRV.values():
        raise SystemExit("codescan_1217_regex: a pattern literal is gone at BASE or PREV")
    new, srcs = {}, {}
    for k in SITES:
        fn, srcs[k] = _tree_fn(k)
        if fn is None and k != "82" and (pat := _pattern(k, None)) is not None:  # a revert to a regex
            fn, srcs[k] = _as_regex(k, pat), [pat.pattern]
        if fn is None:
            raise SystemExit(f"codescan_1217_regex: site {k}'s implementation is gone from the tree")
        new[k] = fn
    new["78"] = (lambda f: lambda s: bool(f(s)))(new["78"])
    prev = {k: _as_regex(k, PRV[k]) for k in PRV}
    nested = 0
    for k in SITES:
        hits = sum(nested_repeats(src) for src in srcs[k])
        nested += hits
        print(f"NESTED {k} regexes={len(srcs[k])} nested={hits}")
    old = {k: _as_regex(k, OLD[k]) for k in ("78", "80", "81")}
    old["82"] = lambda s: len(OLD["82"].findall(s))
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
    # CodeQL's pumps at PREV (check-run 154709428607), its `x7f` read both as DEL and as the letters.
    pumps = {
        "78": lambda n, x: "/Antigravity.app/Contents/" + "!/" * n,
        "80": lambda n, x: "node\t-" + f"!{x}-" * n,
        "81": lambda n, x: git81 + f"\t{x}! \\\n" * n,
    }
    pump_cases = {k: [g(n, x) + tail for n in (1, 2, 3, 8) for x in ("\x7f", "x7f")
                      for tail in ("", "!", " a.py", "\tb \\\n a; then\n  echo \"nightly_ha=false\"",
                                   "antigravity", "MacOS/x")]
                  for k, g in pumps.items()}
    corpus = {
        # #78: tails of up to four tokens behind the Frameworks/ and Contents/ prefixes (old is exponential past ~14).
        "78": [p + "".join(t) for p in ("/Antigravity.app/Contents/Frameworks/", "/Antigravity.app/Contents/", "")
               for L in range(0, 5) for t in itertools.product(["/", "a", " ", "MacOS/", "claude", "\n"], repeat=L)]
        # the string parse's own seams: `Google `, the bundle's head dirs, the Frameworks/ and named tails.
        + ["/" + "".join(t) + "Antigravity.app/Contents/" + "".join(u)
           for L in range(0, 3) for t in itertools.product(["a/", "/", "Google ", "Google\t\t", "a b/"], repeat=L)
           for M in range(0, 4) for u in itertools.product(["Frameworks/", "/", "MacOS/", "x", " ", "\n",
                                                            "language_server_a", "antigravity-cli", "claude"], repeat=M)]
        + pump_cases["78"],
        # #80: tokens after the program; a path beginning with `-` is the stated class.
        "80": ["node" + "".join(t) for L in range(0, 4)
               for t in itertools.product([" ", "\n", "-x", "a.py", "-a.py", "\t", "b.mjs"], repeat=L)]
        # the word parse's own seams: a bare `-`, `python3`, a glued word, a non-ASCII space, a suffix.
        + ["".join(t) for L in range(1, 5)
           for t in itertools.product(["node", "python3", " ", " -", " a.py.x", "pythonx", "\u3000", "\x1c", " c.mjs;", "\n-x"],
                                      repeat=L)]
        + pump_cases["80"],
        # #81: continuation lines; a blank or whitespace-only line inside the list is the stated class.
        "81": [git81 + "".join(t) + ' then\n  echo "nightly_ha=false"' for L in range(0, 5)
               for t in itertools.product([" a \\\n", " b;", "\n", "\t", " \\\n"], repeat=L)]
        # the line parse's own seams: a word with spaces, a missing echo, a second marker, \r and \v.
        + [git81 + "".join(t) for L in range(1, 5)
           for t in itertools.product(["\ta \\\n", " a b \\\n", " c; then\n", " echo \"nightly_ha=false\"", "echo \"nightly_ha=false\"",
                                       "\n", "\r", "\x0b", git81], repeat=L)]
        + pump_cases["81"],
        # #82: block lines; `write` on a line after its `<scope>:` is the stated class.
        "82": ["".join(t) for L in range(0, 6)
               for t in itertools.product(["permissions:\n", "  c: write\n", "  r: read\n", "x\n", "\n", "  c:\n write\n",
                                           "permissions: read-all\n", "c: write\n"],
                                          repeat=L)],
    }
    stated = {
        "78": lambda s: False,
        "80": lambda s: [m for m in old["80"](s) if not m.startswith("-")] == new["80"](s),
        "81": lambda s: re.search(r"\n[ \t]*\n", s) is not None
        or re.search(r"\n[ \t]*[^\S\n \t]", s) is not None,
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

    prev_mis = 0
    for k in prev:
        bad = [s for s in corpus[k] + real[k] if prev[k](s) != new[k](s)]
        prev_mis += len(bad)
        print(f"PREV {k} inputs={len(corpus[k]) + len(real[k])} prev_mismatches={len(bad)}"
              + (f" first={bad[0]!r}" if bad else ""))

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
    for k, g in pumps.items():
        for x in ("\x7f", "x7f"):
            secs = _timed(new[k], g(PUMP_N, x) + "!")
            print(f"TIME {k} pump x={x!r} n={PUMP_N} s=" + (f"{secs:.4f}" if secs is not None else f">{LIMIT_S}"))
            over["new"] += secs is None or secs > PUMP_CEIL_S
    print(f"RESULT nested={nested} real_mismatches={real_mis} corpus_unclassified={cor_mis} prev_mismatches={prev_mis} "
          f"over_ceiling_old={over['old']} over_ceiling_new={over['new']}")
    return 1 if nested or real_mis or cor_mis or prev_mis or over["new"] else 0


def _as_regex(site: str, pat: "re.Pattern"):
    """A pattern literal read as its site's caller reads it."""
    if site == "78":
        return lambda s: bool(pat.search(s))
    if site == "80":
        return lambda s: pat.findall(s)
    return lambda s: (m.group(1) if (m := pat.search(s)) else None)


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
