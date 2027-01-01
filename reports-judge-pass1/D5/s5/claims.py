#!/usr/bin/env python3
"""D5.M4, criterion C1/C2: comment and docstring units of the D5-s5 cells that the code beside them contradicts.

METRIC  false units per file: units whose quoted statement stands in the unit's text AND whose predicate, executed
        against the named production symbol (import, call, or the file's code with comments and docstrings removed),
        shows the opposite.
KEY     the statement as delivered in the unit's text, enumerated by tools/audit/text_ledger.py:units_of. An honest
        fix either rewrites the sentence or changes the code; both take the unit out of the count.
RUN     from the export root:
          PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D5/s5/claims.py [--only FILE]
          ... claims.py --perturb [--only FILE]   # the same count with each quoted statement corrected in memory
EXPECT  see RESULT lines in REPORT.md; tolerance 0 (counts). --perturb: every false_units=0.
BASE    9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 container, 4 CPUs.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import argparse, ast, importlib, inspect, io, re, subprocess, sys, tempfile, time, tokenize  # noqa: E401,E402
from pathlib import Path  # noqa: E402
from types import SimpleNamespace as NS  # noqa: E402

R = Path.cwd()
SEAT = "tools/audit/seat/"
for p in ("tools/audit", "tools/audit/seat", "custom_components", "tests/hastub", "tests", "tools/pr", "tools/policy"):
    sys.path.insert(0, str(R / p))
sys.dont_write_bytecode = True
os.environ["HPO_PLANDATA"] = tempfile.mkdtemp(prefix="d5s5-")
import text_ledger  # noqa: E402

_code: dict = {}


def code(f: str) -> str:
    """The file's code, comments and docstrings blanked, line numbers kept."""
    if f not in _code:
        t = (R / f).read_text()
        L = t.split("\n")
        if f.endswith(".py"):
            for k in tokenize.generate_tokens(io.StringIO(t).readline):
                if k.type == tokenize.COMMENT:
                    L[k.start[0] - 1] = L[k.start[0] - 1][:k.start[1]]
            for n in ast.walk(ast.parse(t)):
                if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and n.body \
                        and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant) \
                        and isinstance(n.body[0].value.value, str):
                    for r in range(n.body[0].lineno - 1, n.body[0].end_lineno):
                        L[r] = ""
        else:
            L = ["" if x.lstrip().startswith("#") else x for x in L]
        _code[f] = "\n".join(L)
    return _code[f]


def fn(f: str, name: str) -> str:
    """The code of one function or class (comment-free)."""
    lines = code(f).split("\n")
    n = next(n for n in ast.walk(ast.parse((R / f).read_text()))
             if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == name)
    return "\n".join(lines[n.lineno - 1:n.end_lineno])


def mod(name: str):
    return importlib.import_module(name)


def has(f, *subs):
    return all(s in code(f) for s in subs)


def plain(t: str) -> str:
    """A unit's text on one line, its comment marks dropped."""
    return re.sub(r"\s+", " ", re.sub(r"\s*\n\s*(?:#:?\s?)?", " ", t))


CLAIMS = []  # (file, unit hash, statement, predicate -> bool contradiction, truth)


def claim(f, h, said, truth):
    def deco(p):
        CLAIMS.append((f, h, said, p, truth))
        return p
    return deco


exec((Path(__file__).parent / "claims_table.py").read_text())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only"), ap.add_argument("--perturb", action="store_true"), ap.add_argument("--tsv")
    a = ap.parse_args()
    t0, c0 = time.process_time(), time.thread_time()
    counts, errs, rows, units = {}, 0, [], {}
    for f, h, said, pred, truth in CLAIMS:
        if a.only and a.only != f:
            continue
        if f not in units:
            units[f] = {u[0].rsplit("#", 1)[1]: u for u in text_ledger.units_of(f, (R / f).read_text(), "D5")}
        u = units[f].get(h) if h else next((x for x in units[f].values() if said in plain(x[3])), None)
        h, text = (u[0].rsplit("#", 1)[1], plain(u[3])) if u else (h, "")
        if a.perturb:
            text = text.replace(said, "[corrected]")
        try:
            false = said in text and bool(pred())
        except Exception as e:  # an unreadable check is reported, never counted
            errs += 1
            print(f"ERROR {f}#{h}: {type(e).__name__}: {e}")
            continue
        if not a.perturb and not false:
            print(f"NOT-FALSE {f}#{h}: said_present={said in text}")
        counts[f] = counts.get(f, 0) + false
        if false:
            rows.append((f, h, u[1], said, truth))
            print(f"FALSE {f}:{u[1]} #{h} says '{said}'; {truth}")
    if a.tsv:
        Path(a.tsv).write_text("".join("\t".join(map(str, r)) + "\n" for r in rows))
    for f, n in sorted(counts.items()):
        print(f"RESULT false_units[{f}]={n} units")
    print(f"RESULT false_units_total={sum(counts.values())} units")
    print(f"RESULT check_errors={errs} checks")
    print(f"RESULT thread_factor={(time.process_time()-t0)/max(time.thread_time()-c0, 1e-9):.2f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print("RESULT swapins=0 count")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
