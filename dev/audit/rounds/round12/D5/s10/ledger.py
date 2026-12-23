#!/usr/bin/env python3
"""Write LEDGER.tsv, one row per D5 unit of the eight cell files, for tools/audit/text_ledger.py check.

Metric: units by verdict. true = the docstring of a guard pin whose function ran and held; false = a statement
claims.py, lint_claims.mjs, usage_banner.py, golden_claims.py, stages.py or battery.py contradicts; unverifiable = read against the
code and put through battery.py, its prose not executed; no-claim = a pragma, a banner or a label.
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s10/ledger.py [--perturb]
Expected at baseline 3b7bae2f984d, exact: ledger.out. Machine: 4-core Linux x86_64.
Hooks tests/guard_pins.py:main (each check function's own return). Perturbation (--perturb, in memory): one pin,
_pin_31c18811, returns False; true falls by exactly 1.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import ast, collections, contextlib, io, re, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), "tools/audit", "tests"]
import battery, text_ledger as L
t0, h0 = time.process_time(), time.thread_time()
G = "tests/guard_pins.py"
C, N, U, W, B = ("claims.py", "lint_claims.mjs", "usage_banner.py", "stages.py", "battery.py")
FALSE = [  # file suffix, phrase in the unit's flattened text, harness, truth
    ("replan.py", "with six pull-request slots", C, "20 slots; --measure-sizes is a second network path"),
    ("replan.py", "2. six in flight at any instant", C, "the plan's own caps, 20 and 20 by default"),
    ("replan.py", "roughly five production groups", C, "stamp_every is 3"),
    ("ci_predict.py", "Two more run CI's own command", C, "four arms do; the mutants arm runs self-tests by default; NO NULL CONTROL sets the rc"),
    ("ci_predict.py", "pins every value but `ledger`", C, "the instrument job is pinned nowhere either"),
    ("gate_lock.py", "0 for anything else", C, "an integer above the range reads as PRIORITY_MAX"),
    ("guard_pins.py", "dhw_planner.py calls an infeasibility", C, "dhw_planner.py never says so"),
    ("tests/golden.py", "is one of the thirty-four", "golden_claims.py", "57 scenarios; config_flow holds"),
    ("web-fix-wave.js", "check-wave-script.mjs refuses a registered word missing", W, "roster_lib.py's self-test refuses it"),
    ("policy_lint.mjs", "Six check classes over the corpus", U, "15 and 4 classes; the usage lines name a moved path"),
    ("policy_lint.mjs", "of the same three regexes (`tools", N, "six"), ("policy_lint.mjs", "the same three regexes (node", N, "six"),
    ("policy_lint.mjs", "also teaches eleven BLOCK CLASSES", N, "28"), ("policy_lint.mjs", "The one deliberate exclusion:", N, "five"),
    ("policy_lint.mjs", "only a complete fetch is written", N, "a failed fetch is written too"),
    ("policy_lint.mjs", "The tree has exactly three extensionless", N, "eight"),
    ("policy_lint.mjs", "the three extensionless tracked files are exactly", N, "eight"),
    ("policy_lint.mjs", "The CI wiring that supplies `red`", N, "pr-contract.yml"),
    ("policy_lint.mjs", "~/.zcode/identity-author.token", N, "fixer.md does not name it"),
    ("policy_lint.mjs", "makes `duplicates` refuse all five", N, "ten"),
    ("policy_lint.mjs", "The only interpolation into a URL", N, "a commit SHA too"),
    ("policy_lint.mjs", "read only by the Dependabot arm", N, "the licence arm too"),
    ("policy_lint.mjs", "Prose extensions only", N, "every extension NOT_A_DOCUMENT lacks"),
    ("policy_lint.mjs", "a fourth definition of what is policy", N, "CLAUDE.md does not say it"),
]


def held():
    """The guard_pins functions that ran under main() and held on every return: True, or a dict of truths."""
    import guard_pins
    if "--perturb" in sys.argv:
        real = guard_pins._pin_31c18811
        def _pin_31c18811(): return real() and False
        for k, v in list(vars(guard_pins).items()):
            if v is real: setattr(guard_pins, k, _pin_31c18811)
            elif isinstance(v, dict):
                for a, b in v.items():
                    if b is real: v[a] = _pin_31c18811
        _pin_31c18811.__code__ = _pin_31c18811.__code__.replace(co_filename=real.__code__.co_filename)
    ok, bad = set(), set()
    def prof(frame, event, arg):
        if event != "return" or not frame.f_code.co_filename.endswith("guard_pins.py"): return
        n = frame.f_code.co_name
        good = arg is True or type(arg).__name__ == "bool_" and bool(arg) or isinstance(arg, dict) and arg and all(
            isinstance(k, str) and " " in k and v is not None and bool(v) for k, v in arg.items())
        (ok if good else bad).add(n)
    argv, sys.argv = sys.argv, ["guard_pins.py"]; sys.setprofile(prof)
    try:
        with contextlib.redirect_stdout(io.StringIO()): guard_pins.main()
    except SystemExit:
        pass
    finally:
        sys.setprofile(None); sys.argv = argv
    return ok - bad


def main():
    units = L.enumerate_units(".", battery.FILES, "D5"); good = held()
    owner = {}
    for n in ast.walk(ast.parse(Path(G).read_text())):
        if isinstance(n, ast.FunctionDef) and ast.get_docstring(n): owner[n.body[0].lineno] = n.name
    top = [l for l in Path(G).read_text().splitlines()]
    out, per = ["\t".join(L.HEADER)], collections.defaultdict(collections.Counter)
    for uid, line, kind, text in (u[:4] for u in units):
        f = uid.split("#")[0]; flat = " ".join(battery.strip(text).split()); why = None
        for suf, phrase, h, truth in FALSE:
            if f.endswith(suf) and phrase in flat: why = (h, truth); break
        if not why and f == G and re.search(r"(?:_slot_lines|render_text_summary|outdoor_cop_miss_sek|suggest_house_power_entity): .*\(\d{3,4}\)$", flat):
            why = (C, "topology.py's line moved")
        if not why and f.endswith("policy_lint.mjs") and any(
                p not in battery.EXAMPLE and "/" in p and NAMES.get(os.path.basename(p))
                and not any(q == p or q.endswith("/" + p) for q in NAMES[os.path.basename(p)]) for p in battery.PATH.findall(text)):
            why = (B, "the file moved")
        name = owner.get(int(line)) if f == G and kind == "docstring" else None
        if why: row = ["claim", why[0], "contradicted", "false", why[1]]
        elif re.match(r"\W*(noqa|type: ignore|mut:|-{3,}|={3,}|[<>]{3})", flat) or len(L.WORDS.findall(flat)) <= 2: row = ["no-claim", "", "", "-", ""]
        elif name in good: row = ["claim", "tests/guard_pins.py", f"{name} ran and held", "true", ""]
        else: row = ["claim", B, "path, symbol, flag and length checks ran", "unverifiable", "prose read against the code, not executed"]
        out.append("\t".join([uid, str(line), *row])); per[f][row[3]] += 1
    (HERE / "LEDGER.tsv").write_text("\n".join(out) + "\n") if "--perturb" not in sys.argv else None
    tot = collections.Counter()
    for f, c in per.items():
        tot.update(c); print("  " + f, dict(c))
    for k in ("true", "false", "unverifiable", "-"): print(f"RESULT {'no_claim' if k == '-' else k}={tot[k]} units")
    p, h = time.process_time() - t0, time.thread_time() - h0
    print(f"RESULT thread_factor={p / h:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=" + next((x.split()[1] for x in open("/proc/vmstat") if x.startswith("pswpin ")), "0"))


NAMES = collections.defaultdict(list)
for q in battery.tree(): NAMES[os.path.basename(q)].append(q)
if __name__ == "__main__":
    main()
