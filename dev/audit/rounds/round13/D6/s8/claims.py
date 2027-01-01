#!/usr/bin/env python3
"""D6-s8 (round 13): check each claim of translations/sv.json and docs/dashboard-card.md against production.

Metric: number of distinct claim sentences of one file whose stated fact production contradicts; the
key is the delivered sentence text (unit id = sha1 of the text), so an honest rewrite of a sentence
removes its row from the count.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s8/claims.py [sv|card] [--unit ID] [--perturb]
Expect: see REPORT.md (exact). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86-64, CPython.
Two kinds of check: PROBE drives production (probes.py, card_probes.mjs); SRC asserts that the deciding
statement is present in an executable line (Python tokens, JS with comments removed) of the named module.
--perturb swaps one production symbol in memory (probes.py:PERTURB) and the false count must fall.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv, hashlib, io, json, re, subprocess, sys, time, tokenize
from functools import lru_cache
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = ["tests", "custom_components", "tools/audit", str(HERE)]
FILES = {"sv": "custom_components/heatpump_optimizer/translations/sv.json", "card": "docs/dashboard-card.md"}


@lru_cache(None)
def code(path):
    """``path``'s executable text: comments and docstring-only statements dropped."""
    text = Path(path).read_text(encoding="utf-8")
    if path.endswith(".py"):
        drop, last, lines = set(), tokenize.NEWLINE, text.splitlines()
        for t in tokenize.generate_tokens(io.StringIO(text).readline):
            if t.type == tokenize.COMMENT:
                r, c = t.start; lines[r - 1] = lines[r - 1][:c]
            elif t.type == tokenize.STRING and last in (tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.NL):
                drop.update(range(t.start[0], t.end[0] + 1)) if t.line.lstrip().startswith(('"""', "'''", 'r"""')) else None
            if t.type not in (tokenize.COMMENT, tokenize.NL): last = t.type
        return "\n".join(l for i, l in enumerate(lines, 1) if i not in drop)
    if path.endswith((".js", ".mjs")):
        return re.sub(r"(?m)^\s*//.*$|/\*[\s\S]*?\*/", "", text)
    return text


def rows(which):
    return [r for r in csv.DictReader(open(HERE / "evidence.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE) if r["file"] == which and r["verdict"] != "-"]


def texts(which):
    """Every unit text of the file at hand, as text_ledger splits it."""
    import text_ledger as tl
    text = Path(FILES[which]).read_text(encoding="utf-8")
    if which == "card":
        return {t for _, _, t in tl.prose_units(text)}
    out = set()
    def walk(o):
        if isinstance(o, str): out.update(tl.sentences(o))
        elif isinstance(o, dict): [walk(v) for v in o.values()]
        elif isinstance(o, list): [walk(v) for v in o]
    walk(json.loads(text))
    return out


def sha(t): return hashlib.sha1(" ".join(t.split()).encode()).hexdigest()[:10]


def judge(row, present, probes):
    """(verdict, result) of one claim row now."""
    if row["sha"] not in present: return "gone", "sentence no longer in the file"
    if row["probe"]:
        holds, result = probes(row["probe"])
        return ("true" if holds else "false"), result
    if row["verdict"] == "unverifiable": return "unverifiable", row["note"]
    if row["lit"] and row["lit"] in code(row["src"]): return row["verdict"], f"SRC {row['src']}: {row['lit']}"
    return "drift", "deciding statement not found"


def main(argv):
    import probes
    perturb = "--perturb" in argv
    which = [a for a in argv if a in FILES] or list(FILES)
    unit = argv[argv.index("--unit") + 1] if "--unit" in argv else None
    run = probes.runner(perturb)
    t0, p0 = time.thread_time(), time.process_time()
    for w in which:
        present, count = {sha(t) for t in texts(w)}, {}
        for r in rows(w):
            if unit and r["sha"] != unit: continue
            v, res = judge(r, present, run)
            count[v] = count.get(v, 0) + 1
            if v in ("false", "drift") or unit: print(f"{v.upper()} {r['sha'][:10]} {r['text'][:140]} || {res}")
        for v in ("true", "false", "unverifiable", "drift", "gone"): print(f"RESULT {w}_{v}={count.get(v, 0)} claims")
    c = time.thread_time() - t0
    print(f"RESULT thread_factor={(time.process_time() - p0) / c if c else 1:.2f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    sw = [l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")]
    print(f"RESULT swapins={sw[0] if sw else 0}")


if __name__ == "__main__": main(sys.argv[1:])
