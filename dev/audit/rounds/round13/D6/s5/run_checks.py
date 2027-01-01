#!/usr/bin/env python3
"""Execute the per-claim checks of seat D6-s5 and build LEDGER.tsv.

metric: number of D6-s5 units whose statement the baseline tree contradicts, per file
command: HPO_GIT=<clone with history> PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py [--file DOC.md] [--perturb] [--mismatch] [--tree DIR]
expected: RESULT lines as committed in RESULTS.txt, exact
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
machine: cloud container, 4 cores, linux x86_64

Each checks/*.jsonl row: u (unit id), k (claim|no-claim), cmd (read-only shell command, run from
the tree root), want (regex the output must match for the verdict to stand), v, why.
A false or stale unit is counted while (1) text_ledger.units_of still yields it from the document and (2) its command
still prints the contradicting line of the deciding code, so correcting either side moves the count; --perturb drops
the contradicted sentences in memory and the count goes to 0. Four worker threads run the commands, so thread_factor
is above 1 by design; every RESULT is a count.
A claim whose command does not produce `want` is printed as MISMATCH and never rowed as decided.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, collections, json, re, shlex, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
OK = {"grep", "sed", "ls", "test", "wc", "jq", "find", "cat", "head", "tail", "awk", "python3", "sort", "uniq",
      "cut", "tr", "git", "echo", "[", "true", "node", "basename", "xargs", "diff", "env"}
GIT_READ = {"show", "log", "cat-file", "ls-tree", "merge-base", "rev-list", "rev-parse", "diff", "grep", "blame"}
BAD = re.compile(r"(?<![0-9&=<-])>(?!&|=)(?!\s*/dev/null)|`|\bsed\s+(-\w+\s+)*-i|-delete|-exec|\bgh\b\s+(api|pr|issue)|\bcurl\b|\brm\b|write_text|unlink|\brmtree\b")


def refused(cmd):
    bare = re.sub(r"'[^']*'|\"(?:\\.|[^\"\\])*\"", "Q", cmd)
    if BAD.search(bare) or re.search(r"write_text|unlink|rmtree|os\.remove|os\.system|subprocess|open\([^)]*['\"][wa]", cmd):
        return "unsafe"
    for g in re.findall(r"\bgit\b(?:\s+-C\s+\S+)?\s+(\S+)", bare):
        if g not in GIT_READ:
            return "git " + g
    for part in re.split(r"\|\||&&|\||;", bare):
        w = part.strip().lstrip("!( ").split()
        while w and re.fullmatch(r"\w+=\S*", w[0]):
            w = w[1:]
        if w and w[0] not in OK:
            return "command " + w[0]
    return None


def run(row, tree):
    if row["k"] != "claim" or row["v"] == "unverifiable":
        return row, "", True
    why = refused(row.get("cmd", ""))
    if why or not row.get("cmd"):
        return row, "REFUSED " + str(why), False
    env = dict(os.environ, PYTHONPATH="tests/hastub", PYTHONDONTWRITEBYTECODE="1")  # $HPO_GIT: a clone holding main's history, for claims on past commits
    if "$HPO_GIT" in row["cmd"] and not env.get("HPO_GIT"):
        return row, "needs HPO_GIT=<clone with history>", False
    try:
        p = subprocess.run(["bash", "-c", row["cmd"]], cwd=tree, env=env, capture_output=True, text=True, timeout=150)
        out = (p.stdout + p.stderr).strip() + f" [exit {p.returncode}]"
    except subprocess.TimeoutExpired:
        return row, "TIMEOUT", False
    try:
        return row, out, bool(re.search(row.get("want") or r"(?!)", out, re.S))
    except re.error as e:
        return row, f"BADREGEX {e}", False


def live_units(tree, files, drop):
    """The unit ids tools/audit/text_ledger.py:units_of yields from the tree's documents now, less `drop`:
    a contradicted sentence counts only while the document still says it."""
    sys.path.insert(0, str(Path(tree) / "tools/audit"))
    import text_ledger
    ids = set()
    for f in files:
        ids |= {x[0] for x in text_ledger.units_of(f, text_ledger.read(tree, f), "D6")}
    return ids - drop


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--tree", default=str(HERE.parents[5]))
    a.add_argument("--units", default=str(HERE / "units.tsv"))
    a.add_argument("--only", default="*")
    a.add_argument("--file", help="count only this document's contradicted units; writes no ledger")
    a.add_argument("--perturb", action="store_true", help="drop the contradicted sentences from the documents in memory")
    a.add_argument("--mismatch", action="store_true")
    a = a.parse_args()
    lines = [l.split("\t", 3) for l in open(a.units, encoding="utf-8").read().split("\n") if l]
    units = {l[0]: l for l in lines}
    rows = {}
    for f in sorted((HERE / "checks").glob(a.only + ".jsonl")):
        for n, l in enumerate(f.read_text(encoding="utf-8").split("\n"), 1):
            if l.strip():
                try:
                    r = json.loads(l); r["_f"] = f.name; rows[r["u"]] = r
                except (ValueError, KeyError) as e:
                    print("BADROW", f.name, n, e)
    if a.file:
        rows = {u: r for u, r in rows.items() if u.split("#")[0] == a.file}
        units = {u: l for u, l in units.items() if u.split("#")[0] == a.file}
    live = live_units(a.tree, sorted({u.split("#")[0] for u in rows}),
                      {u for u, r in rows.items() if r["v"] in ("false", "stale")} if a.perturb else set())
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(lambda r: run(r, a.tree), rows.values()))
    by = {r["u"]: (r, o, ok) for r, o, ok in res}
    cl = lambda s: " ".join(str(s).split())[:400]
    tot, files, bad = collections.Counter(), collections.Counter(), 0
    out = ["\t".join(["unit", "line", "kind", "command", "result", "verdict", "truth"])]
    for u, l in units.items():
        if u not in by:
            tot["unrowed"] += 1; continue
        r, o, ok = by[u]
        v, why = r["v"], cl(r.get("why", ""))
        if not ok:
            bad += 1
            if a.mismatch: print("MISMATCH", r["_f"], u, v, "|", cl(r.get("cmd", "")), "|", cl(r.get("want", "")), "->", cl(o)[:160])
            v, why = "unverifiable", "check did not decide: " + cl(o)[:120]
        if r["k"] == "no-claim":
            out.append("\t".join([u, l[1], "no-claim", "-", "-", "-", ""])); tot["no-claim"] += 1; continue
        if u not in live:
            tot["gone"] += 1; continue
        tot[v] += 1
        if v in ("false", "stale"): files[u.split("#")[0]] += 1
        out.append("\t".join([u, l[1], "claim", cl(r.get("cmd") or "none"), cl(o) or "none", v, "" if v == "true" else (why or "no deciding source in the tree")]))
    if a.only == "*" and not a.file and not a.perturb:
        (HERE / "LEDGER.tsv").write_text("\n".join(out) + "\n", encoding="utf-8")
    for k, n in sorted(tot.items()): print(f"RESULT {k}={n} units")
    if a.file: print(f"RESULT contradicted_in_file={files[a.file]} units")
    for f, n in sorted(files.items()): print(f"RESULT contradicted[{f}]={n} units")
    print(f"RESULT undecided_checks={bad} units")
    print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.2f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    sw = [l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")]
    print(f"RESULT swapins={sw[0] if sw else 0}")


if __name__ == "__main__":
    main()
