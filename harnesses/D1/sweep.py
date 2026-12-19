#!/usr/bin/env python3
"""Sweep every file of a list against dev/audit/README.md's harness contract.

    python3 sweep.py TREE LIST OUT.tsv

Per file: kind; header fields (metric, command, expected, baseline SHA, machine);
thread pin before the first numeric import; RESULT lines printed (and
thread_factor / load1 / swapins); temp-path refusals by tools/audit/seat/tmp_paths.py's
own classifier; os.chdir / cd; and reachability from a check (measured closure read,
non-comment reference in a workflow / tests / tools file, bugclasses detector/barrier,
comment-only mention, none).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

TREE = Path(sys.argv[1]).resolve()
FILES = [l.strip() for l in open(sys.argv[2]) if l.strip()]
OUT = sys.argv[3]
sys.path.insert(0, str(TREE / "tests"))
sys.path.insert(0, str(TREE / "tools/audit/seat"))
import harness_headers as hh  # noqa: E402
import tmp_paths as tp  # noqa: E402

PIN = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
       "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")
NUMERIC = re.compile(r"^\s*(?:import|from)\s+(numpy|scipy|heatpump_optimizer|harness|golden|stress|optimality|profiles|backtest|rolling)\b", re.M)


def header(path: Path, text: str) -> str:
    if path.suffix == ".py":
        return "\n".join(hh.header_lines(path))
    out = []
    lines = text.splitlines()
    in_block = False
    for ln in lines:
        s = ln.strip()
        if s.startswith("#!"):
            out.append(ln); continue
        if in_block:
            out.append(ln)
            if "*/" in s:
                in_block = False
            continue
        if s.startswith("/*"):
            in_block = "*/" not in s; out.append(ln); continue
        if s.startswith(("#", "//")) or s == "":
            out.append(ln); continue
        break
    return "\n".join(out)


def is_comment(line: str) -> bool:
    s = line.strip()
    return s.startswith(("#", "//", "*", "/*", '"""', "'''", "-", "|")) or s.startswith("`")


# --- reachability corpus ---------------------------------------------------
def tracked(*pathspec):
    r = subprocess.run(["git", "ls-files", "--", *pathspec], cwd=TREE, capture_output=True, text=True)
    return r.stdout.split()


corpus = {}
for f in tracked(".github", "tests", "tools", ".claude"):
    if f.startswith("tests/mutation_ledger/") or f.endswith((".png", ".gz")):
        continue
    try:
        corpus[f] = (TREE / f).read_text(errors="replace").splitlines()
    except (IsADirectoryError, FileNotFoundError):
        pass
clos = json.loads((TREE / "tests/closures.json").read_text())
measured = {}
for script, reads in clos["closures"].items():
    for x in (reads if isinstance(reads, list) else re.findall(r'"([^"]+)"', json.dumps(reads))):
        measured.setdefault(x, set()).add(script)
inert_read = {}
for script, reads in clos["inert_reads"].items():
    for x in reads:
        inert_read.setdefault(x, set()).add(script)
bc = (TREE / "dev/audit/config/bugclasses.json").read_text()
bc_obj = json.loads(bc)
bc_cites = set()


def walk(o, key=None):
    if isinstance(o, dict):
        for k, v in o.items():
            walk(v, k)
    elif isinstance(o, list):
        for v in o:
            walk(v, key)
    elif isinstance(o, str) and key in ("detector", "barrier"):
        bc_cites.update(re.findall(r"dev/audit/harnesses/[\w./-]+", o))


walk(bc_obj)


def reach(rel: str):
    exec_by, comment_by = set(), set()
    if rel in measured:
        exec_by |= {f"closure:{s}" for s in measured[rel]}
    for f, lines in corpus.items():
        if f == "tests/closures.json":
            continue
        for ln in lines:
            if rel in ln:
                (comment_by if is_comment(ln) or f.endswith((".md", ".json")) else exec_by).add(f)
                break
    cited = any(c.startswith(rel) for c in bc_cites)
    if exec_by:
        return "referenced-code", sorted(exec_by)
    if cited:
        return "bugclass-cited", ["bugclasses.json"]
    if comment_by:
        return "comment-only", sorted(comment_by)
    return "unreferenced", []


# --- temp paths, by the instrument's own classifier --------------------------
r = subprocess.run(["git", "grep", "-n", "-I", "-E", r"/tmp|/Users/|/home/|~/|\$HOME/|\$\{HOME\}/|TMPDIR|gettempdir",
                    "HEAD", "--", "dev/audit/harnesses"], cwd=TREE, capture_output=True, text=True)
lines = []
for l in r.stdout.splitlines():
    _, p, n, t = l.split(":", 3)
    lines.append((p, int(n), t))
tmp_bad, _ = tp.classify(lines)
tmp_by = {}
for b in tmp_bad:
    tmp_by.setdefault(b.split(":")[0], []).append(b.split(":")[1])

rows = []
for rel in FILES:
    path = TREE / rel
    rec = {"path": rel}
    if not path.is_file():
        rec["kind"] = "missing"; rows.append(rec); continue
    text = path.read_text(errors="replace")
    ext = path.suffix
    rec["kind"] = {".py": "py", ".mjs": "mjs", ".js": "mjs", ".sh": "sh"}.get(ext, "data")
    rec["subdir"] = rel.count("/") > 3
    rec["lines"] = text.count("\n")
    if rec["kind"] != "data":
        h = header(path, text)
        hl = h.lower()
        name = path.name
        rec["h_metric"] = bool(re.search(r"\bmetric|\bmeasur|\bcounts?\b|\bprints?\b", hl))
        rec["h_command"] = name in h and bool(re.search(r"(python3?|node|bash|sh)\s+\S*" + re.escape(name), h))
        rec["h_expected"] = "expect" in hl
        rec["h_sha"] = bool(re.search(r"\b[0-9a-f]{7,40}\b", h)) and bool(re.search(r"baseline|measured|merge base|\bat [0-9a-f]{7}|head|sha", hl))
        rec["h_machine"] = bool(re.search(r"machine|darwin|linux|apple|\bm[1-4]\b|runner|ubuntu|macos|sandbox|cloud", hl))
        rec["h_all"] = all(rec[k] for k in ("h_metric", "h_command", "h_expected", "h_sha", "h_machine"))
        rec["result"] = bool(re.search(r"RESULT [A-Za-z0-9_{$]", text[len(h):] if len(h) < len(text) else ""))
        rec["tf"] = "thread_factor" in text
        rec["load1"] = "load1" in text
        rec["swapins"] = "swapins" in text
        if rec["kind"] == "py":
            m = NUMERIC.search(text)
            rec["numeric"] = bool(m)
            pin_ok = all(re.search(re.escape(v), text[: m.start()] if m else text) for v in PIN) and "setdefault" in (text[: m.start()] if m else text)
            rec["pin"] = pin_ok if m else None
            rec["chdir"] = "os.chdir(" in text
        elif rec["kind"] == "mjs":
            rec["numeric"] = False; rec["pin"] = None
            rec["chdir"] = "process.chdir(" in text
            rec["plandata"] = ("HPO_PLANDATA" in text) if re.search(r"card_rig|buildCard|plandata", text, re.I) else None
        else:
            rec["numeric"] = bool(re.search(r"python3?\s[^|]*-c|heatpump_optimizer", text)); rec["pin"] = None
            rec["chdir"] = bool(re.search(r"^\s*cd\s+(?!\"?\$\(git rev-parse|\"?\$ROOT|\"?\$REPO|\"?\$\(repo_root)", text, re.M))
    rec["tmp_refusals"] = tmp_by.get(rel, [])
    rec["reach"], rec["reach_by"] = reach(rel)
    rec["text_scanned_by_harness_headers"] = "tests/harness_headers.py" in inert_read.get(rel, set()) or "tests/harness_headers.py" in measured.get(rel, set())
    rows.append(rec)

with open(OUT, "w") as f:
    for r_ in rows:
        f.write(json.dumps(r_) + "\n")

# summary
from collections import Counter
scripts = [r_ for r_ in rows if r_["kind"] in ("py", "mjs", "sh")]
print("files", len(rows), Counter(r_["kind"] for r_ in rows))
for k in ("h_metric", "h_command", "h_expected", "h_sha", "h_machine", "h_all", "result", "tf", "load1", "swapins"):
    print(f"{k}: {sum(1 for r_ in scripts if r_.get(k))}/{len(scripts)}")
py = [r_ for r_ in scripts if r_["kind"] == "py"]
num = [r_ for r_ in py if r_.get("numeric")]
print(f"py numeric-importing: {len(num)}; pin before import: {sum(1 for r_ in num if r_['pin'])}")
print("chdir:", sum(1 for r_ in scripts if r_.get("chdir")))
print("tmp refusals files:", sum(1 for r_ in rows if r_["tmp_refusals"]))
print("reach:", Counter(r_["reach"] for r_ in rows))
print("text-scanned by harness_headers:", sum(1 for r_ in rows if r_["text_scanned_by_harness_headers"]))
