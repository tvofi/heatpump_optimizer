#!/usr/bin/env python3
"""D5-s6 mechanical criteria over every D5 comment unit and every D6 string unit of the seat's cells.

Metrics (one line each):
  bare_carry_units   units citing `carry <n>` / `P<nnn>` / `CARRY <n>` with no group id, issue or decision in the unit (C5, undefined term)
  restated_units     units flagged by a reader whose every content word is in the adjacent statement (C3)
  long_units         units holding a sentence over 40 words, text_ledger's own splitter (C5)
  flags_unresolved   `<tool> ... --flag` citations whose flag the named tool's code never mentions, of flags_checked (C2)
  false_reason_strings  reasons in ref_privacy.py's table saying a module runs no git or no subprocess, while that module calls subprocess (C1)
  dead_string_paths  `tools/...` paths a shipped pull-request body template names that the tree lacks (S05606's class)
Run (repository root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/mechanical.py --repo REPO --ref SHA
  ... --fix bare|restated|strings|reasons     perturbation, in memory: name a group / strike the unit / correct the path -> that metric 0
Expected: EXPECT.json, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Counts only. Linux x86_64.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import argparse, collections, re, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, "tools/audit"); sys.path.insert(0, str(Path(__file__).parent))
import text_ledger as T

CARRY = re.compile(r"\b(?:CARRY|[Cc]arry|[Cc]arries) \d+\b|\bP\d{3}\b|\bK\d+ \([a-z]\)")
NAMED = re.compile(r"\bR\d+-[A-Z]|#\d{3,}|\b00\d\d\b|[Dd]ecision|\bD\d+-|\bRCA r\d")
RESTATED = [("tools/audit/seat/prune_refs.py", "--keep-residue keeps the residue"),
            ("tools/audit/seat/resume_doc.py", "PR rows, pipe-safe."), ("tools/audit/seat/resume_doc.py", "traps verbatim.")]
STOP = set("the a an of to in on for and or is are be it its per".split())
flat = lambda t: " ".join(re.sub(r"(?m)^\s*(?:#:?|//|\*)\s?", " ", t).split())


def stem(w):
    w = w.lower()
    return next((w[:-len(s)] for s in ("ing", "ied", "ies", "ed", "es", "s") if w.endswith(s) and len(w) > len(s) + 2), w)


def words(t):
    return {stem(w) for w in re.findall(r"[A-Za-z0-9]+", t.replace("_", " ")) if w.lower() not in STOP}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True); ap.add_argument("--ref", required=True); ap.add_argument("--fix", default="")
    a = ap.parse_args()
    t0, c0 = time.process_time(), time.thread_time()
    files = T.seat_files("D5-s6", a.repo, a.ref)
    units = T.enumerate_units(".", files, "D5"); strings = T.enumerate_units(".", files, "D6")
    print(f"RESULT d5_units={len(units)} units\nRESULT d6_units={len(strings)} units")
    bare = collections.Counter(); long_, lf = 0, set()
    for u, line, _k, text in units:
        t = flat(text)
        raw = t
        t = re.sub(r"`[^`]*`", "", t)  # a quoted grammar example cites no carry
        if a.fix == "bare":
            t = CARRY.sub(lambda m: "R11-GROUP " + m[0], t)
        if CARRY.search(t) and not NAMED.search(raw if a.fix != "bare" else t):
            bare[u.split("#")[0]] += 1; print(f"UNIT {u} line={line} bare {CARRY.search(t)[0]!r}")
        if any(len(s.split()) > 40 for s in T.sentences(raw)):
            long_ += 1; lf.add(u.split("#")[0])
    print(f"RESULT bare_carry_units={sum(bare.values())} units\nRESULT bare_carry_files={len(bare)} files")
    n = 0
    for f, s in RESTATED:
        L = Path(f).read_text().split("\n")
        i = next(i for i, l in enumerate(L) if l.strip().lstrip("# ").strip() == s)
        miss = words(s) - words("\n".join(L[max(0, i - 1):i] + L[i + 1:i + 5]))
        hit = not miss and a.fix != "restated"
        n += hit; print(f"UNIT {f}:{i + 1} restated={int(hit)} uncovered={sorted(miss)}")
    print(f"RESULT restated_units={n} units")
    print(f"RESULT long_units={long_} units\nRESULT long_files={len(lf)} files")
    tree = subprocess.check_output(["git", "-C", a.repo, "ls-tree", "-r", "--name-only", a.ref], text=True).split("\n")
    by = collections.defaultdict(list)
    for p in tree:
        by[p.rsplit("/", 1)[-1]].append(p)
    from comment_truth import code
    cache, checked, badf = {}, 0, []
    for u, line, _k, text in units + strings:
        for m in re.finditer(r"[\w./-]*?([\w-]+\.(?:py|sh|mjs))((?:[ \t]+[^\n`;|#()]+)?)", text):
            ps = by.get(m[1], [])
            if len(ps) != 1 or not Path(ps[0]).exists():
                continue
            if ps[0] not in cache:
                cache[ps[0]] = code(ps[0])
            for fl in re.findall(r"(?<![\w-])--([a-z][\w-]+)", m[2].split(". ")[0]):
                checked += 1
                if not re.search(r"(?:--|[\"' .])" + re.escape(fl) + r"\b|\b" + fl.replace("-", "_") + r"\b", cache[ps[0]]) and "startsWith('--')" not in cache[ps[0]]:
                    badf.append((u, line, ps[0], fl))
    for b in badf:
        print("FLAG", *b)
    print(f"RESULT flags_checked={checked} citations\nRESULT flags_unresolved={len(badf)} citations")
    dead = 0
    for u, line, _k, text in strings:
        if not u.startswith("tools/audit/seat/record_row.py"):
            continue
        for p in re.findall(r"`(tools/audit/seat/[\w./-]+)`", text):
            p = "tools/audit/seat/record_row.py" if a.fix == "strings" and p == "tools/audit/seat/row" else p
            if p not in tree and not any(x.startswith(p + "/") for x in tree):
                dead += 1; print(f"UNIT {u} line={line} dead path {p}")
    print(f"RESULT dead_string_paths={dead} units")
    import ast
    wrong = 0
    for n in ast.walk(ast.parse(Path("tools/audit/seat/ref_privacy.py").read_text())):
        for k, v in zip(n.keys, n.values) if isinstance(n, ast.Dict) else ():
            if not (isinstance(k, ast.Constant) and isinstance(v, ast.Tuple) and isinstance(v.elts[-1], ast.Constant) and Path(str(k.value)).is_file()):
                continue
            if a.fix != "reasons" and re.search(r"the module runs no (?:git|subprocess)", str(v.elts[-1].value)):
                calls = [c.lineno for c in ast.walk(ast.parse(Path(k.value).read_text())) if isinstance(c, ast.Call)
                         and ast.unparse(c.func) in ("subprocess.run", "subprocess.check_output", "subprocess.Popen")]
                wrong += bool(calls); print(f"UNIT ref_privacy.py:{v.lineno} says {k.value} runs none; it calls subprocess at lines {calls[:4]}")
    print(f"RESULT false_reason_strings={wrong} units")
    cpu, th = time.process_time() - t0, time.thread_time() - c0
    print(f"RESULT thread_factor={cpu / th:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=" + next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")), "0"))


if __name__ == "__main__":
    main()
