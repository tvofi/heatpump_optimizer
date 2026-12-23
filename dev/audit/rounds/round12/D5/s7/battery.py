#!/usr/bin/env python3
"""Mechanical battery over every D5 comment unit of tests/features.py.

Metric: units (text_ledger.units_of, dim D5) for which an executed check contradicts C2, C3, C4 or C5.
Run:    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s7/battery.py [--root DIR] [--tsv OUT]
Checks: C2p a cited path is in tree_paths.txt (the baseline's tracked files);
        C2s a cited call `name()` or backticked/underscored identifier occurs as a code token
            (tokenised, comments removed) somewhere in the tree;
        C1n `NAME (<number>)`, `NAME = <number>` or `NAME of <number>` equals the module constant;
        C5  no sentence is over 40 words;  C4 more than half the sentences carry a history marker
        and none a reason marker (candidate);  C3 every word is in the statement below (candidate).
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Counts only, exact on any machine.
"""
import ast, io, os, re, sys, tokenize
from pathlib import Path
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
HERE = Path(__file__).resolve().parent
A = sys.argv[1:]
ROOT = Path(A[A.index("--root") + 1]) if "--root" in A else Path(".")
sys.path.insert(0, "tools/audit")
import text_ledger  # noqa: E402

F = "tests/features.py"
SRC = (ROOT / F).read_text().splitlines()
PATHS = set((HERE / "tree_paths.txt").read_text().split("\n"))
BASES = {p.rsplit("/", 1)[-1] for p in PATHS} | {d for p in PATHS for d in p.split("/")[:-1]}

def corpus():
    toks, consts = set(), {}
    for p in sorted(Path(".").rglob("*")):
        if not p.is_file() or "round12" in str(p) or p.suffix not in (".py", ".mjs", ".js", ".yaml", ".yml", ".json", ".sh", ".toml", ".cfg", ".txt"):
            continue
        t = (ROOT / F).read_text() if str(p) == F else p.read_text(errors="replace")
        if p.suffix == ".py":
            try:
                for k in tokenize.generate_tokens(io.StringIO(t).readline):
                    if k.type != tokenize.COMMENT:
                        toks.update(re.findall(r"[A-Za-z_]\w*", k.string))
                for n in ast.parse(t).body:
                    tg = n.targets[0] if isinstance(n, ast.Assign) else n.target if isinstance(n, ast.AnnAssign) else None
                    if isinstance(tg, ast.Name) and n.value is not None:
                        try: consts.setdefault(tg.id, set()).add(ast.literal_eval(n.value))
                        except Exception: pass
            except (SyntaxError, tokenize.TokenError):
                pass
        else:
            toks.update(re.findall(r"[A-Za-z_]\w*", re.sub(r"(?m)^\s*(//|#).*$", "", t)))
    return toks, consts

HIST = re.compile(r"\b(used to|previously|formerly|before this|was (?:added|removed|moved|fixed|measured|found)|round \d|until (?:then|v?\d)|had been|originally|no longer|the old|the review|reviewer|at the merge)\b", re.I)
WHY = re.compile(r"\b(because|so that|so |since|must|never|cannot|would|otherwise|only|unless|else|needs?|without|keeps?|has to|if |when )", re.I)

def main():
    toks, consts = corpus()
    units = text_ledger.units_of(F, (ROOT / F).read_text(), "D5")
    rows, n = [], dict.fromkeys(("C1n", "C2p", "C2s", "C5", "C3cand", "C4cand"), 0)
    checked = dict.fromkeys(("path", "symbol", "number"), 0)
    for uid, line, kind, text in units:
        t = " ".join(re.sub(r"(?m)^\s*#+ ?", "", text).split())
        bad = []
        for p in re.findall(r"(?<![\w./*<{-])((?:[\w.-]+/)*[\w-]+\.(?:py|mjs|js|md|mdc|json|yaml|yml|sh|txt))\b(?!\()", t):
            checked["path"] += 1
            if p not in PATHS and p.rsplit("/", 1)[-1] not in BASES or ("/" in p and not any(q.endswith("/" + p) or q == p for q in PATHS)):
                bad.append("C2p:" + p)
        syms = set(re.findall(r"\b([A-Za-z_]\w+)\(\)", t)) | set(re.findall(r"\b(_?[a-z]+(?:_[a-z0-9]+)+|_?[A-Z]+(?:_[A-Z0-9]+)+)\b", t))
        for q in re.findall(r"`([A-Za-z_][\w.]*)`", t):
            if q.rsplit(".", 1)[-1] not in ("py", "mjs", "js", "md", "json", "yaml", "sh", "txt"):
                syms |= set(q.split("."))
        for s in sorted(syms):
            checked["symbol"] += 1
            if s not in toks: bad.append("C2s:" + s)
        for c, v in re.findall(r"\b(_?[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+)`*(?: \(| = |=| of | is )(-?\d+(?:\.\d+)?)\b", t):
            if c in consts:
                checked["number"] += 1
                if not any(isinstance(x, (int, float)) and abs(x - float(v)) < 1e-9 for x in consts[c]): bad.append(f"C1n:{c}={v} code={consts[c]}")
        sents = [s for s in re.split(r"(?<=[.!?;])\s+(?=[A-Z`\"'(])", t) if s]
        w = max((len(s.split()) for s in sents), default=0)
        if w > 40: bad.append(f"C5:{w}")
        h = [s for s in sents if HIST.search(s)]
        if sents and len(h) * 2 > len(sents) and not any(WHY.search(s) for s in h): bad.append("C4cand")
        end = line - 1 + text.count("\n") + 1
        below = " ".join(SRC[end:end + 2]).lower() if kind == "comment" else SRC[line - 2].lower()
        cw = re.findall(r"[a-z]{3,}", t.lower())
        if cw and all(x in below or x.rstrip("s") in below for x in cw if x not in ("the", "and", "for", "with")): bad.append("C3cand")
        for k in {b.split(":")[0] for b in bad}: n[k] += 1
        rows.append((uid, str(line), kind, ";".join(bad) or "-", t))
    if "--tsv" in A:
        Path(A[A.index("--tsv") + 1]).write_text("".join("\t".join(r) + "\n" for r in rows))
    print(f"RESULT units={len(rows)} count")
    for k, v in {**{f"checked_{k}": v for k, v in checked.items()}, **{f"units_{k}": v for k, v in n.items()}}.items():
        print(f"RESULT {k}={v} count")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")

if __name__ == "__main__":
    main()
