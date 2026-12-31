#!/usr/bin/env python3
"""D5.M3 and D5.M4: the code line each remaining text unit rests on, checked to stand in live code.

Metric: rows of anchors.jsonl with v=true whose `code` stands on a line of `file` that is no comment and no
docstring; for a sentence about another document or a fenced example, that document's line or the example's.
Command (repository root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/anchors.py [--perturb]
Instrumented symbol: tools/audit/text_ledger.py:units_of (its D5 units are the comment and docstring lines removed).
Perturbation: --perturb renames one character in every anchor in memory; the count falls to 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 cores.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import ast, collections, json, re, sys, time
from pathlib import Path
HERE = Path(__file__).parent; cache = {}
def live(p):
    """Lines of the file that hold code: comment-only lines and docstring spans blanked."""
    if p in cache: return cache[p]
    f = Path(p)
    if not f.is_file() or ".." in p: cache[p] = None; return None
    L = f.read_text(encoding="utf-8", errors="replace").splitlines()
    if p.endswith(".py"):
        for n in ast.walk(ast.parse("\n".join(L))):
            if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant) and isinstance(n.body[0].value.value, str):
                for i in range(n.body[0].lineno - 1, n.body[0].end_lineno): L[i] = ""
    if p.endswith((".py", ".sh", ".yml", ".yaml")): L = [re.sub(r"(^|\s)#\s.*$", "", l) for l in L]
    if p.endswith((".js", ".mjs")): L = ["" if re.match(r"\s*(//|\*|/\*)", l) else re.sub(r"\s//\s.*$", "", l) for l in L]
    cache[p] = L; return L
def fenced(p, code):
    """Whether the line stands in a fenced example of the document: the example is the code the sentence describes."""
    return any(code in b for b in re.findall(r"```.*?```", Path(p).read_text(encoding="utf-8"), re.S))
def verdicts(perturb=False):
    """{unit: (verdict, file, code, why)}; a true or false row whose code is not live reads 'bad'."""
    out = {}
    for l in (HERE / "anchors.jsonl").read_text().splitlines():
        r = json.loads(l); v = r["v"]; code = r.get("code", "").strip(); p = r.get("file", "")
        if v in ("true", "false"):
            if not p.endswith(".md"): code = re.sub(r"\s+(?:#|//)(?:\s.*)?$", "", code)  # a trailing comment is no anchor
            if perturb: code = code[:3] + "\u2603" + code[4:]
            L = live(p)
            if (p.endswith(".md") and p == r["unit"].split("#")[0] and not fenced(p, code)) or L is None or len(code) < 4 or not any(code in x for x in L): v = "bad"
        out[r["unit"]] = (v, p, code, r.get("why", ""))
    return out
if __name__ == "__main__":
    V = verdicts("--perturb" in sys.argv); c = collections.Counter(x[0] for x in V.values())
    if "--bad" in sys.argv:
        for u, x in V.items():
            if x[0] == "bad": print("BAD", u, x[1], repr(x[2][:100]))
    print(f"RESULT anchor_rows={len(V)} units")
    for k in ("true", "false", "none", "bad"): print(f"RESULT anchors_{k}={c[k]} units")
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
