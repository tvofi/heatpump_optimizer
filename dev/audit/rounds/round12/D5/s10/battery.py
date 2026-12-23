#!/usr/bin/env python3
"""D5.M4 battery: one row per comment/docstring unit of the seat's eight changed files.

Metric: units failing C2 (a named path, call or flag that resolves nowhere else in the tree), C5 (a
sentence over 40 words) or C3 (every content word readable from the next statement).
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s10/battery.py [--perturb] [--detail FILE]
Expected at baseline 3b7bae2f984d: the RESULT lines of battery.out, exact. Machine: 4-core Linux x86_64.
Key: the unit text tools/audit/text_ledger.py:enumerate_units returns, against the tree's own text.
Hooks tools/audit/text_ledger.py:enumerate_units. Perturbation (--perturb, in memory): one unit per file
gets a sentence naming an absent path and an absent call, over 40 words long; the instance counts
i_path, i_symbol and i_long each rise by exactly 8 (moved, C3 and units stay).
A walled path (a file under dev/audit/rounds/ the finder export strips) is listed in WALLED, not failed.
"moved": the path is absent and its file name is tracked in another directory of the export.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import collections, re, sys, time
from pathlib import Path
ROOT = Path.cwd(); sys.path.insert(0, "tools/audit")
import text_ledger as L
FILES = [".claude/workflows/web-fix-wave.js", "tests/gate_lock.py", "tests/golden.py", "tests/guard_pins.py",
         "tools/plan/replan.py", "tools/policy/check-wave-script.mjs", "tools/policy/policy_lint.mjs", "tools/pr/ci_predict.py"]
EXT = r"(?:py|mjs|js|sh|md|mdc|json|yml|yaml|txt|html|tsv|toml)"
PATH = re.compile(r"(?<![\w/<*{$.-])((?:\.?[\w-]+/)*[\w.-]*\w\." + EXT + r")(?![\w/*])")
CALL = re.compile(r"\b([A-Za-z_]\w{3,})\(\)")
TICK = re.compile(r"`([A-Za-z_]\w*(?:[._]\w+)+|[a-z]+[A-Z]\w+)`")
FLAG = re.compile(r"(?<![\w-])(--[a-z][a-z0-9-]+)")
# Tracked at the baseline (git ls-tree) under dev/audit/rounds/, stripped from a finder export.
WALLED = {"m5_sysid.py", "codeowners_gap.py", "dev/audit/rounds/round11/D3/pins-fabric/run.sh", "dev/audit/rounds/round11/D3/pins-inputs/run.sh"}
# Names a unit itself introduces as an example, a pattern or a run-time output, never as a tracked file.
EXAMPLE = {"plan.json", "-groups.json", "a.sh", "c.sh", "d.sh", "x.sh", "file.mdc", "b.md", "a/b.md", "CaSe.md", "docs/plan.md", "docs/X.md",
           "docs/Zednotes.md", "Zednotes.md", "docs/COMMON.md", "docs/fixer.md", "docs/gate-scoping.md", "docs/NOTES.txt", "JUDGE.json",
           "docs/POLICY-NOTES.md", "POLICY-NOTES.md", "tests/POLICY-NOTES.md", "REPORT.md", "BASELINE.md", "docs/delivery/N.md"}
BREAK = re.compile(r"^\s*$|^\s*([-*+]|\d+[.)]|\.\.\.|[a-z-]+\s{3,})\s?")


def strip(text):
    return re.sub(r"^\s*(#+|//+|/\*+|\*+/?)\s?", "", text, flags=re.M)


def long_sentences(raw):
    """Word counts over 40, a blank line, a list item or an aligned row ending a sentence as a reader sees it."""
    paras, cur = [], []
    for ln in strip(raw).splitlines():
        if BREAK.match(ln) and cur: paras.append(" ".join(cur)); cur = []
        cur.append(ln)
    paras.append(" ".join(cur)); out = []
    for q in paras:
        for s in L.sentences(q):
            n = len([w for w in s.split() if re.search(r"\w", w)])
            if n > 40: out.append(n)
    return out


STOP = set("the a an and or of to in is are be for it its this that with by on at as from not no so if then than when which one each every".split())


def tree():
    out = {}
    for d, ds, fs in os.walk("."):
        ds[:] = [x for x in ds if x not in {"__pycache__", "node_modules", ".git"} and not (d == "./dev/audit" and x == "rounds")]
        for f in fs:
            p = os.path.relpath(os.path.join(d, f), ".")
            try:
                out[p] = Path(p).read_text(errors="replace") if os.path.getsize(p) < 3_000_000 else ""
            except OSError:
                out[p] = ""
    return out


def words(s):
    return re.findall(r"[a-z0-9]+", re.sub(r"([a-z])([A-Z])", r"\1 \2", s).lower())


SRC = {}


def raw_of(f, line, kind, text):
    """The unit's own source lines, so paragraph breaks survive; the ledger's text when they cannot be read back."""
    src = SRC.setdefault(f, Path(f).read_text().splitlines()); want = "".join(strip(text).split()); got = []
    for ln in src[line - 1:line + 400]:
        got.append(ln)
        have = "".join(strip("\n".join(got)).split()).replace('"""', "")
        if want[:4000] and have.endswith(want[-40:]) and abs(len(have) - len(want)) <= 6: return "\n".join(got).replace('"""', "")
    return text


def main():
    t0, h0 = time.process_time(), time.thread_time()
    detail = sys.argv[sys.argv.index("--detail") + 1] if "--detail" in sys.argv else None
    texts = tree(); names = {os.path.basename(p) for p in texts}
    corpus = collections.Counter(w for t in texts.values() for w in re.findall(r"[A-Za-z_]\w*", t))
    flags = collections.Counter(w for t in texts.values() for w in FLAG.findall(t))
    units = L.enumerate_units(".", FILES, "D5")
    seen, rows = set(), []
    for u in units:
        uid, line, kind, text = u[:4]
        f = uid.split("#")[0]
        if "--perturb" in sys.argv and f not in seen:
            seen.add(f); text += " See tools/absent_zz.py and absentzz_call() " + "word " * 40 + "."
        own = collections.Counter(re.findall(r"[A-Za-z_]\w*", text)); fails = []; ran = []
        for p in sorted(set(PATH.findall(text))):
            ran.append("path")
            hit = any(q == p or q.endswith("/" + p) for q in texts) if "/" in p else p in names
            if hit or p in WALLED or p in EXAMPLE: continue
            fails.append(("C2 moved " if "/" in p and os.path.basename(p) in names else "C2 path ") + p)
        for s in sorted(set(CALL.findall(text)) | {x for t in TICK.findall(text) for x in t.split(".") if len(x) > 3}):
            ran.append("symbol")
            if corpus[s] - own[s] <= 0: fails.append("C2 symbol " + s)
        for g in sorted(set(FLAG.findall(text))):
            ran.append("flag")
            if flags[g] - len(re.findall(re.escape(g) + r"(?![\w-])", text)) <= 0: fails.append("C2 flag " + g)
        clean = strip(text)
        for n in long_sentences(raw_of(f, int(line), kind, u[3]) + text[len(u[3]):]): fails.append(f"C5 {n}")
        if kind == "comment":
            src = texts[f].splitlines(); i = int(line) - 1
            while i < len(src) and re.match(r"\s*(#|//|\*|/\*|$)", src[i]): i += 1
            code = set(words(re.split(r"\s(?:#|//)\s", src[i])[0])) if i < len(src) else set()
            cw = [] if re.match(r"\W*(noqa|type: ignore|mut:|-{5,}|={5,})", clean) else [w for w in words(clean) if w not in STOP]
            if cw and all(w in code or w.rstrip("s") in code for w in cw): fails.append("C3")
        rows.append((uid, line, kind, len(set(ran)), "; ".join(fails), " ".join(text.split())))
    c = collections.Counter()
    for r in rows:
        c["units"] += 1; c["resolvable_claim_units"] += bool(r[3])
        for k in ("C2 path", "C2 moved", "C2 symbol", "C2 flag", "C5", "C3"): c[k] += k in r[4]
        for k, n in (("i_path", "C2 path"), ("i_moved", "C2 moved"), ("i_symbol", "C2 symbol"), ("i_long", "C5 ")): c[k] += r[4].count(n)
        c["file " + r[0].split("#")[0]] += 1
        if "C5" in r[4]: c["c5 " + r[0].split("#")[0]] += 1
    if detail:
        Path(detail).write_text("".join("\t".join(map(str, r)) + "\n" for r in rows))
    for k, v in sorted(c.items()): print(f"RESULT {k.replace(' ', '_')}={v} units")
    p, h = time.process_time() - t0, time.thread_time() - h0
    print(f"RESULT thread_factor={p / h:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}")
    sw = [x.split()[1] for x in open("/proc/vmstat") if x.startswith("pswpin ")] if os.path.exists("/proc/vmstat") else ["0"]
    print(f"RESULT swapins={sw[0]}")


if __name__ == "__main__":
    main()
