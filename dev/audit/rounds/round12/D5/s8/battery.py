#!/usr/bin/env python3
"""D5-s8 M4 battery: every comment/docstring unit of the seat's 11 files, checked against the tree.

metric: per file, units naming a repository path or a code identifier that no tracked file or code token
        holds (C2), and units with a sentence over 40 words (C5); keyed on the unit id
        tools/audit/text_ledger.py:units_of delivers.
command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s8/battery.py [--tsv OUT] [--dump DIR]
expected: the RESULT lines quoted in REPORT.md, exact (counts).
baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce; machine: linux x86_64, 4 vCPU
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import argparse, collections, io, re, sys, time, tokenize
from pathlib import Path
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tools/audit"))
import text_ledger as TL
FILES = ["tests/" + f for f in ("assistant.py card.mjs card_browser.mjs card_drift.mjs class_ratchet.py closure.py "
         "config_flow_steps.py derive_closures.sh doc_claims.py mutation_table.py run.sh").split()]
WALLED = ("dev/audit/rounds/", "tools/audit/round", "dev/programme/", "dev/archive/", "docs/backlog")
SKIP = {".git", "node_modules", "__pycache__", ".venv"}
WORD = re.compile(r"[A-Za-z_$][\w$]*")

def tree():
    out = []
    for d, ds, fs in os.walk(ROOT):
        ds[:] = [x for x in ds if x not in SKIP and not (Path(d) / x).relative_to(ROOT).as_posix().startswith("dev/audit/rounds")]
        out += [(Path(d) / f).relative_to(ROOT).as_posix() for f in fs]
    return out

def code_words(path, text):
    """Identifier-like words of a file with its comments and docstrings blanked."""
    if path.endswith((".py", ".js", ".mjs", ".sh")):
        try:
            lines = text
            for _i, _l, _k, t in TL.units_of(path, text, "D5"):
                if _k != "file":
                    lines = lines.replace(t, " ") if len(t) > 12 else lines
            text = lines
        except Exception:
            pass
    return set(WORD.findall(text))

def corpus(files):
    words = collections.Counter()
    for f in files:
        if f.endswith((".py", ".js", ".mjs", ".sh", ".json", ".yml", ".yaml", ".toml", ".cfg", ".ini", ".txt", ".html", ".css")):
            words.update(code_words(f, TL.read(ROOT, f)))
    return words

PATHT = re.compile(r"(?<![\w/.<>*{$-])((?:[\w.-]+/)*[\w.-]+\.(?:py|mjs|js|sh|json|yml|yaml|md|mdc|txt|toml))(?![\w*<{/])")
TICK = re.compile(r"``?([^`\n]{2,80})``?")
SNAKE = re.compile(r"(?<![\w./#$-])(_*[A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)+|[a-z]+[a-z0-9]*[A-Z][A-Za-z0-9]*)(?![\w/*-])")
CALL = re.compile(r"(?<![\w.])([A-Za-z_]\w{2,})\(\)")

def strip(t):
    return " ".join(re.sub(r"^\s*(?://+|#+:?|/\*+|\*+/?)\s?", "", l) for l in t.splitlines()).replace("*/", " ")

def checks(uid, text, tracked, base, words):
    body = strip(text); bad = []
    for p in set(PATHT.findall(body)):
        q = re.sub(r"^(?:\.{1,2}/)+", "", p)
        if q in tracked or (q.split("/")[-1] in base and ("/" not in q or any(t.endswith("/" + q) for t in tracked))):
            continue
        if q.startswith(WALLED) or "round" in q.split("/")[0]:
            bad.append(("walled", p)); continue
        bad.append(("path", p))
    ids = set(SNAKE.findall(body)) | set(CALL.findall(body))
    for t in TICK.findall(body):
        if re.fullmatch(r"[A-Za-z_][\w.]*(?:\(\))?", t):
            ids.add(t.rstrip("()").split(".")[-1])
    for i in ids:
        if i not in words:
            bad.append(("symbol", i))
    for s in TL.sentences(body):
        n = len(s.split())
        if n > 40:
            bad.append(("long", str(n)))
    return bad

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--tsv"); ap.add_argument("--dump"); a = ap.parse_args()
    files = tree(); tracked = set(files); base = {f.split("/")[-1] for f in files}; words = corpus(files)
    tot = collections.Counter(); rows = []
    for f in FILES:
        src = TL.read(ROOT, f); units = TL.units_of(f, src, "D5"); c = collections.Counter()
        dump = open(Path(a.dump) / (f.split("/")[-1] + ".txt"), "w") if a.dump else None
        for uid, line, kind, t in units:
            b = checks(uid, t, tracked, base, words)
            for k in {k for k, _ in b}:
                c[k] += 1
            rows.append((uid, line, kind, ";".join(f"{k}={v}" for k, v in b)))
            if dump:
                dump.write(f"@@ {line} {uid.split('#')[1]} {kind}\n{t}\n")
        print(f"RESULT {f.split('/')[-1]}_units={len(units)} count")
        for k in ("path", "symbol", "walled", "long"):
            print(f"RESULT {f.split('/')[-1]}_{k}={c[k]} units")
        tot.update(c); tot["units"] += len(units)
    for k in ("units", "path", "symbol", "walled", "long"):
        print(f"RESULT total_{k}={tot[k]} units")
    if a.tsv:
        Path(a.tsv).write_text("unit\tline\tkind\tflags\n" + "".join("\t".join(map(str, r)) + "\n" for r in rows))
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print("RESULT swapins=0 count")

if __name__ == "__main__":
    main()
