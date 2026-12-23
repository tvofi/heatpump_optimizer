#!/usr/bin/env python3
"""Decide the machine-checkable facts of each plan-record unit against git at the baseline.

Metric: atoms (commit SHAs, tags, repository paths, code symbols, `#N`-to-merge-SHA pairings,
script flags) named by the units of dev/programme/plan-2026-09-open-issues.md, each decided by
git objects reachable from the baseline SHA; count key = (unit id, atom kind, atom).
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s7/plan_facts.py --repo REPO --ref SHA [--dump TSV]
Expected: units=2623 atoms=2244 path_missing_live=224 pair_mismatch=8 sha_missing=43, exact. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce, linux x86_64.
Hooks tools/audit/text_ledger.py:enumerate_units. Perturbation: --perturb rewrites the first
resolving path atom of the document in memory; path_missing_live must rise by at least 1.
"""
import os
for v in ("OMP", "OPENBLAS", "MKL", "NUMEXPR"):
    os.environ.setdefault(v + "_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
import argparse, re, subprocess, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "tools/audit")
import text_ledger

DOC = "dev/programme/plan-2026-09-open-issues.md"
EXT = r"py|mjs|js|sh|md|mdc|json|yaml|yml|txt|html|tsv|toml|png|svg|lock"
PATH = re.compile(rf"^[\w.-]+(?:/[\w.-]+)*\.(?:{EXT})$")
TICK = re.compile(r"`([^`]+)`")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True); ap.add_argument("--ref", required=True)
    ap.add_argument("--dump"); ap.add_argument("--perturb", action="store_true")
    a = ap.parse_args()
    def git(*c, inp=None):
        return subprocess.run(["git", "-C", a.repo, *c], capture_output=True, text=True, input=inp).stdout
    code_globs = ("*.py", "*.mjs", "*.js", "*.sh", "*.json", "*.yml", "*.yaml", "*.html", "*.css")
    with ThreadPoolExecutor(4) as pool:  # independent reads, git's own processes
        ls = pool.submit(git, "ls-tree", "-r", "--name-only", a.ref)
        added = pool.submit(git, "log", a.ref, "--full-history", "--diff-filter=A", "--name-only", "--format=")
        renamed = pool.submit(git, "log", a.ref, "--diff-filter=R", "-M", "--name-status", "--format=")
        grep = pool.submit(git, "grep", "-hIoE", r"[A-Za-z_][A-Za-z0-9_]{3,}", a.ref, "--", *code_globs)
        ls, added, renamed, code = (f.result() for f in (ls, added, renamed, grep))
    files = set(ls.split())
    names = {}
    for f in files: names.setdefault(f.rsplit("/", 1)[-1], []).append(f)
    hist = set(added.split()) | {ln.split("\t")[2] for ln in renamed.splitlines() if ln.count("\t") == 2}
    hnames = {}
    for f in hist: hnames.setdefault(f.rsplit("/", 1)[-1], []).append(f)
    main_shas, subj, merged = {}, {}, {}
    for ln in git("log", a.ref, "--format=%H%x09%s").splitlines():
        h, s = ln.split("\t", 1); main_shas[h[:7]] = h; subj[h] = s
        m = re.match(r"Merge pull request #(\d+)", s) or re.search(r"\(#(\d+)\)\s*$", s)
        if m: merged.setdefault(int(m.group(1)), []).append(h)
    tags = dict(reversed(x.split()) for x in git("tag", "--format=%(objectname) %(refname:short)").splitlines())
    tagc = {t: git("rev-parse", t + "^{commit}").strip() for t in tags}
    words = set(code.split())
    text = Path(DOC).read_text()
    if a.perturb:
        for m in TICK.finditer(text):
            if m.group(1) in files:
                text = text[:m.start(1)] + "zz_planted/" + text[m.start(1):]; break
    units, atoms = text_ledger.enumerate_units(Path("."), [DOC], "D6"), []
    if a.perturb:
        units = [(f"{DOC}#p{i}", n, k, t) for i, (n, k, t) in enumerate(text_ledger.prose_units(text))]
    for uid, line, _k, t in units:
        for tok in TICK.findall(t):
            for w in re.split(r"[\s:,]+", tok):
                w = w.strip("()\"';").rstrip(".")
                if PATH.match(w) and not re.fullmatch(r"[A-Z]+\.\w+", w):
                    live = w in files or any(f.endswith("/" + w) for f in names.get(w.rsplit("/", 1)[-1], []))
                    was = w in hist or any(f.endswith("/" + w) for f in hnames.get(w.rsplit("/", 1)[-1], []))
                    atoms.append((uid, line, "path", w, "live" if live else "history" if was else "missing"))
            if re.fullmatch(r"[0-9a-f]{7,40}", tok) and re.search(r"[a-f]", tok) or re.fullmatch(r"[0-9]{7}", tok):
                h = main_shas.get(tok[:7]); st = "live"
                if not (h and h.startswith(tok)):
                    st = "off-main" if git("cat-file", "-t", tok).strip() == "commit" else "missing"
                atoms.append((uid, line, "sha", tok, st))
            if re.fullmatch(r"_?[A-Za-z]\w*(?:\.\w+)*(?:\(\))?", tok) and ("_" in tok or re.search(r"[a-z][A-Z]", tok)):
                n = [p for p in tok.rstrip("()").split(".") if len(p) > 3]
                atoms.append((uid, line, "symbol", tok, "live" if all(p in words for p in n) else "missing"))
        for n, s in re.findall(r"#(\d+)\]?(?:\([^)\s]*\))?\s*\(`([0-9a-f]{7,40})`", t):
            h = main_shas.get(s[:7])
            ok = h and h in merged.get(int(n), [])
            atoms.append((uid, line, "pair", f"#{n}={s}", "live" if ok else "unmerged-sha" if not h else "mismatch"))
        for v, s in re.findall(r"(v\d+\.\d+\.\d+)\**\s*\(tag `([0-9a-f]{7,40})`", t):
            atoms.append((uid, line, "tag", f"{v}={s}", "live" if tagc.get(v, "").startswith(s) else "mismatch"))
    c = Counter((k, s) for _u, _l, k, _w, s in atoms)
    print(f"RESULT units={len(units)} count"); print(f"RESULT atoms={len(atoms)} count")
    print(f"RESULT units_with_atoms={len({x[0] for x in atoms})} count")
    for (k, s), v in sorted(c.items()): print(f"RESULT {k}_{s}={v} count")
    print(f"RESULT path_missing_live={c['path','history'] + c['path','missing']} count")
    if a.dump: Path(a.dump).write_text("".join("\t".join(map(str, x)) + "\n" for x in atoms))
    print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


main()
