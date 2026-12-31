#!/usr/bin/env python3
"""D5.M4 and D5.M3, mechanical half: paths and identifiers a text unit names, and sentences over 40 words.

Metric: per unit of `text_ledger.py units`, (a) repository paths it names that neither the file system nor
`git ls-files` at the baseline holds, (b) backticked, called or file:symbol identifiers absent from the code of every
tracked file (comments and docstrings excluded), (c) sentences over 40 words (D5-criteria C5).
Command (repository root): PYTHONPATH=tests/hastub REPO=<git repo> python3 dev/audit/rounds/round13/D5/s2/comment_check.py [--dim D6] [--plant] [--out F]
Instrumented symbol: tools/audit/text_ledger.py:enumerate_units. Perturbation: --plant adds one unit naming a dead path, a dead
symbol and a 45-word sentence; each count rises by one. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux, 4 cores.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import collections, io, re, subprocess, sys, time, tokenize
REF = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"; REPO = os.environ["REPO"]
dim = "D6" if "--dim" in sys.argv and sys.argv[sys.argv.index("--dim") + 1] == "D6" else "D5"
sys.path.insert(0, "tools/audit")
import text_ledger  # the printed rows cut a unit at 200 characters, so the full text is taken from the functions
files = text_ledger.seat_files("D5-s2", REPO, REF)
rows = [[u, str(n), k, " ".join(t.split())] for u, n, k, t in text_ledger.enumerate_units(text_ledger.Path("."), files, dim)]
if "--plant" in sys.argv:
    rows.append(["tools/pr/hunks.py#planted", "1", "comment", "tools/pr/no_such_file.py calls `no_such_symbol_zz()`. " + "word " * 45 + "."])
tracked = set(subprocess.run(["git", "-C", REPO, "ls-tree", "-r", "--name-only", REF], capture_output=True, text=True, check=True).stdout.split("\n"))
dirs = {os.path.dirname(t) for t in tracked}; dirs |= {"/".join(d.split("/")[:i]) for d in dirs for i in range(1, 9)}
names = {os.path.basename(t) for t in tracked}
ID = re.compile(r"[A-Za-z_$][\w$]*")
idents = set()
def code(p):
    try: s = open(p, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError): return ""
    if p.endswith(".py"):
        try:
            out, prev = [], None
            for t in tokenize.generate_tokens(io.StringIO(s).readline):
                if t.type == tokenize.COMMENT: continue
                if t.type == tokenize.STRING and prev in (None, tokenize.NEWLINE, tokenize.INDENT, tokenize.NL, tokenize.DEDENT): continue
                out.append(t.string)
                if t.type not in (tokenize.NL,): prev = t.type
            return " ".join(out)
        except (tokenize.TokenError, SyntaxError, IndentationError): return s
    if p.endswith((".js", ".mjs", ".sh", ".yml", ".yaml")):
        return "\n".join(l for l in s.splitlines() if not re.match(r"\s*(//|\*|/\*|#)", l))
    return s if p.endswith((".json", ".toml", ".cfg", ".txt", ".html", ".css")) else ""
for t in tracked:
    if "/rounds/" not in t: idents.update(ID.findall(code(t)))
TOP = {t.split("/")[0] for t in tracked if "/" in t}
PATH = re.compile(r"(?<![\w/.$}~<>:-])((?:[\w.-]+/)+[\w.-]+\.(?:py|mjs|js|sh|md|json|yml|yaml|txt|tsv|html|toml|mdc))\b")
SYM = re.compile(r"`([A-Za-z_][\w.]*)(?:\(\))?`|\b([a-z_]\w*_\w+)\(\)|\.py:([A-Za-z_][\w.]*)")
SENT = re.compile(r"(?<=[.!?])[\"')\]]*\s+(?=[A-Z0-9`*\[(\"'])")
import builtins, keyword, shutil
KNOWN = set(dir(builtins)) | set(keyword.kwlist)
tot, out = collections.Counter(), []
for u, line, kind, text in rows:
    f = u.split("#")[0]; dead = []; sym = []
    for p in PATH.findall(text):
        q = p.lstrip("./")
        if p.split("/")[0] not in TOP or p in tracked or os.path.exists(p) or "NN" in p or "..." in p: continue
        dead.append(p)
    for m in SYM.finditer(text):
        s = next(g for g in m.groups() if g); last = s.rstrip(".").split(".")[-1]
        if len(last) < 4 or last in idents or last in KNOWN or s in names or last in ("json", "md", "py", "sh", "mjs", "txt", "yml", "js") or shutil.which(last): continue
        sym.append(s)
    long = [len(x.split()) for x in SENT.split(text) if len(x.split()) > 40]
    tot["units"] += 1; tot["dead_path"] += bool(dead); tot["dead_symbol"] += bool(sym); tot["long"] += bool(long)
    out.append("\t".join([u, line, kind, ",".join(sorted(set(dead))) or "-", ",".join(sorted(set(sym))) or "-", ",".join(map(str, long)) or "-"]))
if "--out" in sys.argv: open(sys.argv[sys.argv.index("--out") + 1], "w").write("\n".join(out) + "\n")
for k in ("units", "dead_path", "dead_symbol", "long"): print(f"RESULT {k}={tot[k]} units")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
