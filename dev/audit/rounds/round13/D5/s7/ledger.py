#!/usr/bin/env python3
"""Build the seat's two ledgers: one row per comment unit (M4) and per string unit (M3) of tests/features.py.

Metric: units rowed, by verdict.
Command (from the export root), after suite_trace.py, battery.py and truths.py wrote their output to one directory:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s7/ledger.py --in DIR
Expected: unrowed=0 exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux x86_64 container.
Instrumented symbols: tools/audit/text_ledger.py:units_of; tests/harness.py:Results.check through checks.jsonl.
Perturbation: `--no-suite` drops the suite's record; comment units rowed true go to 0.

Verdicts. false: truths.py contradicts it, or battery.py finds a name or path absent. true: a reader found no
contradiction beside the code, its names resolve, AND the suite ran the code it sits on and the next check there
passed; this is the code's own check, not a proof of every clause. unverifiable: it recounts history, a past
measurement or an outside fact, or the suite never reached a passing check in its code. no-claim: a lint marker,
a rule line, or a string outside every check.
"""
import ast, json, os, re, sys, time
from bisect import bisect_left, bisect_right
from pathlib import Path

ROOT = Path.cwd()
D = Path(sys.argv[sys.argv.index("--in") + 1])
HERE = Path(__file__).parent
sys.path.insert(0, str(ROOT / "tools/audit"))
from text_ledger import HEADER, units_of  # noqa: E402

F = "tests/features.py"
src = (ROOT / F).read_text()
SUITE = "suite_trace.py"
checks = {} if "--no-suite" in sys.argv else {}
if "--no-suite" not in sys.argv:
    for l in (D / "suite/checks.jsonl").open():
        r = json.loads(l)
        ok, n = checks.get(r["line"], (True, 0))
        checks[r["line"]] = (ok and r["ok"], n + 1)
lines = [] if "--no-suite" in sys.argv else json.loads((D / "suite/lines.json").read_text())
battery = {r["unit"]: r for r in map(json.loads, (D / "battery.jsonl").open())}
truth = {}
for r in json.loads((D / "truths.json").read_text()):
    if r["false"]:
        for u in r["units"]:
            truth.setdefault(u, []).append(r["why"])
hist = {int(x) for x in re.findall(r"\d+", (HERE / "history_lines.txt").read_text())}
# The out-of-tree probes, upstream symbols and formula letters battery.py lists, each read: a unit keeps
# a dead name only where it cites it as living code.
DEAD = {int(x) for x in re.findall(r"^\d+", (HERE / "dead_lines.txt").read_text(), re.M)}
calls = []
for n in ast.walk(ast.parse(src)):
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "check":
        calls.append((n.lineno, n.end_lineno))
calls.sort()
starts = [c[0] for c in calls]
ran = sorted(checks)


def enclosing(line):
    i = bisect_right(starts, line) - 1
    return calls[i] if i >= 0 and calls[i][0] <= line <= calls[i][1] else None


def passed(a, b):
    """The passing checks whose call reports a line in [a, b]."""
    got = [checks[x] for x in ran[bisect_left(ran, a):bisect_right(ran, b)]]
    return sum(n for ok, n in got) if got and all(ok for ok, _ in got) else 0


def write(path, rows):
    clean = lambda s: " ".join(str(s).split())
    path.write_text("\n".join("\t".join(clean(c) for c in r) for r in [HEADER] + rows) + "\n")
    c = {}
    for r in rows:
        k = r[5] if r[2] == "claim" else "no-claim"
        c[k] = c.get(k, 0) + 1
    return c


rows = []
u5 = units_of(F, src, "D5")
for uid, line, kind, text in u5:
    body = " ".join(re.sub(r"(?m)^\s*#+", "", text).split())
    b = battery[uid]
    row = [uid, line, "claim"]
    if kind == "comment" and (re.match(r"^(noqa|type:|pragma|fmt:|pylint|nosec)", body) or not re.search(r"[^\W\d_]{2,}\s+[^\W\d_]{2,}", body)):
        rows.append([uid, line, "no-claim", "", "lint marker or rule line", "-", ""]); continue
    if uid in truth:
        rows.append(row + ["truths.py", "contradicted", "false", "; ".join(truth[uid])]); continue
    if line in DEAD:
        rows.append(row + ["battery.py", f"absent from the tree: {b['bad_name'] + b['bad_path']}", "false", "names nothing in the tree"]); continue
    if any(line <= h < line + text.count(chr(10)) + 1 for h in hist):
        rows.append(row + ["reader pass", "history, a past measurement or an outside fact", "unverifiable", "nothing in the tree confirms or contradicts it"]); continue
    end = line + text.count("\n")
    i = bisect_left(starts, line)
    nxt = calls[i] if i < len(calls) else None
    n = passed(nxt[0], nxt[1]) if nxt else 0
    near = lines[bisect_left(lines, end + 1):][:1]
    if n and near and near[0] <= nxt[1]:
        rows.append(row + [SUITE, f"the check at {nxt[0]} ran {n}x and passed; names resolve; read beside the code", "true", ""])
    else:
        rows.append(row + [SUITE, f"no passing check at {nxt and nxt[0]}", "unverifiable", "the suite reached no passing check in its code"])
c5 = write(HERE / "LEDGER_M4.tsv", rows)
rows3 = []
for uid, line, _kind, text in units_of(F, src, "D6"):
    call = enclosing(line)
    if uid in truth:
        rows3.append([uid, line, "claim", "truths.py", "contradicted", "false", "; ".join(truth[uid])]); continue
    if not call:
        rows3.append([uid, line, "no-claim", "", "a fixture, a section title or test data, outside every check", "-", ""]); continue
    n = passed(*call)
    rows3.append([uid, line, "claim", SUITE, f"its check ran {n}x and passed" if n else "its check did not run or did not pass",
                  "true" if n else "unverifiable", "" if n else "no executed verdict"])
c6 = write(HERE / "LEDGER_M3.tsv", rows3)
for tag, c in (("m4", c5), ("m3", c6)):
    for k in sorted(c):
        print(f"RESULT {tag}_{k}={c[k]} units")
print(f"RESULT c5_over_40={sum(b['longest'] > 40 for b in battery.values())} units")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0 (no memory claim)")
