#!/usr/bin/env python3
"""Mechanical D5 criteria over every comment unit of tests/features.py.

Metric: comment units failing C2 (a path, or an identifier with an underscore or inner capital, absent from the tree) or C5 (a sentence over 40 words).
Command (from the export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s7/battery.py [--root DIR]
Writes $TMPDIR/d5s7/battery.jsonl, one row a unit (`--out DIR` moves it).
Expected: units=4452 exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux x86_64 container.
Instrumented symbol: tools/audit/text_ledger.py:units_of over tests/features.py.
Perturbation: `--split` ends a sentence at every semicolon and colon of a unit in memory; c5_units goes down.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import io, json, re, sys, tempfile, time, tokenize
from pathlib import Path

ROOT = Path(sys.argv[sys.argv.index("--root") + 1]) if "--root" in sys.argv else Path.cwd()
out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else Path(tempfile.gettempdir()) / "d5s7"
out.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "tools/audit"))
from text_ledger import units_of, sentences  # noqa: E402

F = "tests/features.py"
src = (ROOT / F).read_text()
SKIP = {".git", "node_modules", "__pycache__", "round13"}  # this seat's own output must not resolve a name
IDENT = re.compile(r"[A-Za-z_]\w*")


def code_names(text):
    """Identifiers a Python source holds outside its comments and docstrings."""
    got = set()
    for tok in tokenize.generate_tokens(io.StringIO(text).readline):
        if tok.type == tokenize.NAME:
            got.add(tok.string)
        elif tok.type in (tokenize.STRING, tokenize.FSTRING_MIDDLE) and not tok.string.lstrip("rbfuRBFU").startswith(('"""', "'''")):
            s = tok.string.strip("rbfuRBFU\"'")
            # A message that merely mentions a name does not define it; a bare name (getattr, a key) does.
            got.update(IDENT.findall(s) if not re.search(r"\s", s) else [])
    return got


paths, names_in_code = set(), set()
for d, ds, fs in os.walk(ROOT):
    ds[:] = [x for x in ds if x not in SKIP]
    for f in fs:
        p = Path(d) / f
        rel = str(p.relative_to(ROOT))
        if f.startswith("._"):   # macOS resource forks of the export, not files of the baseline
            continue
        paths.add(rel)
        if "rounds" in p.parts or "harnesses" in p.parts or rel.startswith("dev/"):
            continue
        if p.suffix == ".py":
            names_in_code |= code_names(p.read_text())
        elif p.suffix in (".js", ".mjs", ".sh", ".yaml", ".yml", ".toml", ".cfg") or p.suffix == ".json" and rel.startswith("custom_components/"):
            names_in_code.update(IDENT.findall(re.sub(r"(?m)^\s*(?://|#).*$", "", p.read_text(errors="ignore"))))
# tests/harness.py's table of moved methods (`old=new`): the old name still resolves through it.
names_in_code.update(re.findall(r"(?<![\w.])(_?[a-z]\w+)=_?[a-z]\w+(?=[\s\"])", (ROOT / "tests/harness.py").read_text()))
# Mutant names are defined by the mutants file the block cites.
names_in_code.update(IDENT.findall((ROOT / "dev/audit/harnesses/r11_honest_starts_runs_mutants.json").read_text()))
names_in_code.update(q.rsplit("/", 1)[-1].split(".")[0] for q in paths)
bases = {p.rsplit("/", 1)[-1] for p in paths}
PATH = re.compile(r"(?<![\w./*<-])((?:[\w.-]+/)*[\w-]+\.(?:py|mjs|js|sh|md|json|yml|yaml|txt|toml|mdc))(?![\w/])")
CALL = re.compile(r"(?<![\w.])(?:[A-Za-z_]\w*\.)*([A-Za-z_]\w{3,})\(\)")
TICK = re.compile(r"``?([A-Za-z_][\w.]*)(?:\([^`]*\))?``?")
BARE = re.compile(r"(?<![\w./-])(_?[a-z][a-z0-9]*(?:_[a-z0-9]+)+|_[a-z]\w{3,}|[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+)(?![\w/-]|\.(?:py|mjs|js|sh|md|json|ya?ml|txt)\b)")
rows = []
for uid, line, kind, text in units_of(F, src, "D5"):
    clean = re.sub(r"(?m)^\s*#+ ?", "", text)
    clean = re.sub(r"(?:noqa|pragma|type):.*", "", clean)
    bad_path = sorted({p for p in PATH.findall(clean) if p.removeprefix("./") not in paths and p.rsplit("/", 1)[-1] not in bases
                       or "/" in p.removeprefix("./") and not any(q == p.removeprefix("./") or q.endswith("/" + p.removeprefix("./")) for q in paths)})
    names = set(CALL.findall(clean)) | {n.split(".")[-1] for n in TICK.findall(clean)} | set(BARE.findall(clean))
    bad_name = sorted(n for n in names if ("_" in n or re.search(r"[a-z][A-Z]", n)) and n not in names_in_code)
    sents = []
    for para in re.split(r"\n\s*\n", clean):
        sents += sentences(para)
    if "--split" in sys.argv:
        sents = [x for s in sents for x in re.split(r"[;:]\s", s)]
    longest = max((len(s.split()) for s in sents), default=0)
    rows.append({"unit": uid, "line": line, "kind": kind, "words": len(clean.split()), "bad_path": bad_path,
                 "bad_name": bad_name, "longest": longest, "text": " ".join(clean.split())})
(out / "battery.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
print(f"RESULT units={len(rows)} units")
print(f"RESULT c2_path_units={sum(bool(r['bad_path']) for r in rows)} units")
print(f"RESULT c2_name_units={sum(bool(r['bad_name']) for r in rows)} units")
print(f"RESULT c5_units={sum(r['longest'] > 40 for r in rows)} units")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0 (no memory claim)")
if "--list" in sys.argv:
    for r in rows:
        if r["bad_path"] or r["bad_name"]:
            print(r["line"], r["bad_path"], r["bad_name"])
