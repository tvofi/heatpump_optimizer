#!/usr/bin/env python3
"""V2 for D5-s2-03, -06..-14, -36, -66, -67, -69: each statement, read whole, against the code by this verifier's own check.
Metric: statements my check contradicts (-66: 0.01 kW grid points idle to the plan and not to the card; -67: units with a sentence over 40 words by my own splitter).
Run from the tree root: PYTHONPATH=tests/hastub:custom_components:tests:. python3 <this file>"""
import ast, collections, io, json, re, runpy, subprocess, sys, tokenize
from pathlib import Path
sys.path[:0] = ["custom_components", "tests/hastub", "tests", "tools/pr"]
C = Path("custom_components/heatpump_optimizer"); W = (C / "www/heatpump-optimizer-card.js").read_text(encoding="utf-8")
src = lambda p: Path(p).read_text(encoding="utf-8")
def jsfn(name):
    i = W.index(f"\nfunction {name}("); return W[i:W.index("\n}\n", i)]
OUT = collections.defaultdict(list)
def row(i, what, fn, bad):
    try: v = fn(); b = bool(bad(v))
    except Exception as e: v, b = f"ERROR {type(e).__name__}: {e}", None
    OUT[i].append(b); print(f"{i}\t{'CONTRADICTED' if b else 'UNDECIDED' if b is None else 'holds'}\t{what}\t{v}")
en = lambda k: re.search(r'"%s": "([^"]*)"' % re.escape(k), W)[1]
row(3, "planning pill 'at most one optimization interval': seconds the bound adds", lambda: __import__("heatpump_optimizer.coordinator", fromlist=["x"]).PROCESS_REPLY_TIMEOUT_S, lambda v: v > 0)
row(3, "lane label", lambda: en("slots.lane_aria"), lambda v: "add a slot" not in v)
row(3, "heading 'More advice, once turned on' (first mention)", lambda: en("advisor.optin_heading"), lambda v: v != "More advice, once turned on")
row(3, "'only Simulate, Save and Apply reach Home Assistant': timer that calls run()", lambda: re.findall(r"setTimeout\(\(\) => this\.run\(\), (\d+)\)", W), lambda v: v)
row(3, "pressed pill reads Starting...: element carrying the text", lambda: re.findall(r"<(\w+) class=\"([\w-]+)\">\$\{esc\(L\(\"boost\.starting\"\)\)\}", W), lambda v: v and v[0][0] != "button")
def zoom():
    f = re.search(r"const maxSpan = (Math\.max\([\s\S]*?\n\s*\));", W)[1]
    js = f"const VIEW_MIN_SPAN_MS=1,defaultStart=0,dataEnd=48;const r=[24,72].map(defaultSpan=>{f});console.log(JSON.stringify(r))"
    return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
row(3, "zoom-out stops at the plan's extent (48 h) 'rather than the configured width': max span at width 24 h / 72 h", zoom, lambda v: v[0] != 48)
def wood():
    from heatpump_optimizer import price_tiles
    return [price_tiles.schedule_figure(10.0, 9.0, 1.0, x, 24.0)["monthly_steady_cost_delta"] for x in (0.0, 5.0)]
row(3, "a wood change 'adds nothing to this figure': the figure without / with 5 kr of wood", wood, lambda v: v[0] != v[1])
row(3, "heading (second mention)", lambda: en("advisor.optin_heading"), lambda v: v != "More advice, once turned on")
row(3, "'the card computes no figure of its own': the peak it computes and prints", lambda: ("Math.max(...kw)" in jsfn("healthGainsRow"), "kw: top.toFixed(1)" in jsfn("healthGainsRow")), all)
row(3, "'everything clickable is a real button': non-button elements given role=button", lambda: dict(collections.Counter(re.findall(r"<(rect|g|span|div)\b(?:(?!>).){0,400}?role=\"button\"", W, re.S))), lambda v: v)
row(3, "'the id you configured, if that entity exists': tests beside existence", lambda: re.findall(r"if \(cfgState && (isPlanEntityForKind)\(", W), lambda v: v)
def fa():
    t = ast.parse(src("tests/features_actuation.py")); s = src("tests/features_actuation.py"); return t, s
row(6, "'every case's null control is the first row': null-control rows in that table", lambda: [m[0] for m in re.findall(r'\("(null control[^"]*)", "([\w-]+)"', fa()[1].split("E4. No write")[1].split("\n):")[0])], lambda v: len(v) > 1)
row(6, "minute 17 on _SA_T0", lambda: "%02d:17" % __import__("plants")._SA_T0.hour, lambda v: v != "14:17")
def warm():
    s = fa()[1]; a = float(re.search(r'"max_temperature": ([\d.]+)', s.split("def _ts_coord")[1])[1]); b = float(re.search(r'"sensor.indoor", FakeState\("([\d.]+)"', s.split("async def _ts_let_go")[1])[1]); return a - b
row(6, "'5 K colder than the top'", warm, lambda v: v != 5.0)
def default_arg():
    f = re.search(r"\nrun\(\) \{.*?\n\}", src("tools/pr/app_comment.sh"), re.S)[0]
    sh = f'W=$(mktemp -d); R=$W; IDDIR=$W; mkdir -p $W/c; printf \'echo "$#"\\n\' > $W/self; SELF=$W/self\n{f}\nrun c o/r 7; cat $W/c/out'
    return subprocess.run(["bash", "-c", sh], capture_output=True, text=True).stdout.strip()
row(7, "'the last arg defaults': argument count the callee sees for `run c o/r 7`", default_arg, lambda v: v != "3")
row(8, "stub gh answers 'only the open-pull-request query': case patterns", lambda: re.findall(r'^\s*"([^"]+)"\)', src("tools/pr/app_push.sh").split("# The stub gh: only")[1].split("esac")[0], re.M), lambda v: len(v) != 1)
def drivers(): return sorted(set(re.findall(r"tools/audit/seat/(r10_\w+_mutants\.py) --self-test", src(".github/workflows/governance.yml"))))
row(9, "'the four drivers': drivers mutant_preds reads off governance.yml", lambda: len(drivers()), lambda v: v != 4)
row(9, "'every one but agreement's and GRADER_EXEMPT's': filters in grader_runs", lambda: sorted({n.id for n in ast.walk(next(f for f in ast.walk(ast.parse(src("tools/pr/ci_predict.py"))) if isinstance(f, ast.FunctionDef) and f.name == "grader_runs")) if isinstance(n, ast.Name) and n.id.isupper()}), lambda v: "GRADER_EXEMPT_PROGS" in v)
row(10, "'skips only when EVERY file is INERT': python leg on one .py outside the package", lambda: runpy.run_path("tools/pr/codeql_scope.py", run_name="x")["decide"]("python", "pull_request", ["tools/pr/hunks.py"])[0], lambda v: v == "skip")
def jobs():
    import yaml; return sorted(yaml.safe_load(src(".github/workflows/codeql.yml"))["jobs"])
row(10, "codeql.yml's `scope` job", jobs, lambda v: "scope" not in v)
row(11, "exit 0 always: rc on a malformed --diff", lambda: subprocess.run([sys.executable, "tools/pr/lang_subsets.py", "--diff", "HEAD"], capture_output=True, text=True).returncode, lambda v: v != 0)
row(12, "'each body produced by the writer itself': the carry text copied as a literal / in its writer", lambda: [src(p).count("Carried by the train's clean recarry from") for p in ("tools/pr/outside.py", "tools/audit/seat/merge_train.py")], lambda v: v[0] > 0)
row(13, "fix-review.md's `Before step 1:` line", lambda: src("dev/governance/roles/fix-review.md").count("Before step 1"), lambda v: v == 0)
row(14, "pr-contract runs `preflight.sh ... || true`", lambda: [l.strip()[:90] for l in src(".github/workflows/pr-contract.yml").split("\n") if "preflight.sh" in l and "|| true" in l and not l.strip().startswith("#")], lambda v: not v)
def order():
    L = src("tools/pr/prepr.sh").split("\n"); return next(i for i, l in enumerate(L, 1) if "EARLY_REDS_LINE=$(reds_arm" in l), next(i for i, l in enumerate(L, 1) if l.strip().startswith("# --- 7b"))
row(14, "7c 'runs after 7b': line of the read / of step 7b", order, lambda v: v[0] < v[1])
def fg():
    t = src("tools/pr/prepr.sh"); a = t[re.search(r"(?m)^# --- 3\. ", t).start():re.search(r"(?m)^# --- 4\. ", t).start()]
    return [m for m in re.findall(r"(?m)^[A-Z_]+=\$\((\w+_line)\)", a) if re.search(r"python3|node|bash", re.search(r"(?ms)^%s\(\) \{.*?^\}" % m, t)[0])]
row(14, "'no step from 3 to 3h runs a program in the foreground': functions called in $() there that start one", fg, lambda v: v)
def selftests():
    s = src("dev/audit/harnesses/r10_plan_page_mutants.py"); f = {n: re.search(rf'(?m)^{n} = "([^"]+)"', s)[1] for n in ("PAGE", "PLAN", "STATE", "PHASES")}
    run = re.search(r"for s in \(([^)]*)\)", s)[1].split(", ")
    return {n: (n in run, subprocess.run([sys.executable, "-I", p, "--self-test"], capture_output=True, text=True).stdout.count("\n")) for n, p in f.items()}
row(36, "M0 runs every file's own --self-test: {file: (run for M0, output lines its --self-test prints)}", selftests, lambda v: any(not r and n for r, n in v.values()))
def idle():
    from heatpump_optimizer.thermal_model import channel_heating_steps as c
    import numpy as np
    g = [round(0.01 * k, 2) for k in range(0, 21)]; plan = [bool(np.asarray(c(np.array([x]), np.array([0.0])))[0]) for x in g]
    lim = float(re.search(r"const RUNNING_KW = ([\d.]+);", W)[1]); card = ["row.value > RUNNING_KW" in jsfn("idleWhyHtml") and x > lim for x in g]
    return [x for x, p, k in zip(g, plan, card) if k and not p]
row(66, "draws the plan calls idle and the card's hover leaves unexplained", idle, lambda v: v)
def long_units():
    s = src("tests/features_actuation.py"); blocks, cur, last = [], [], -9
    for t in tokenize.generate_tokens(io.StringIO(s).readline):
        if t.type == tokenize.COMMENT:
            own = t.line.strip().startswith("#")
            if own and t.start[0] == last + 1: cur.append(t.string.lstrip("# "))
            else: blocks.append(" ".join(cur)); cur = [t.string.lstrip("# ")]
            last = t.start[0] if own else -9
    blocks.append(" ".join(cur))
    blocks += [ast.get_docstring(n) or "" for n in ast.walk(ast.parse(s)) if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))]
    words = lambda b: max((len(x.split()) for x in re.split(r"[.!?;]\s+", b)), default=0)
    strict = lambda b: max((len(x.split()) for x in re.split(r"[.!?][\"')]*\s+", b)), default=0)
    return {"over 40, split at . ! ?": sum(strict(b) > 40 for b in blocks), "also split at ;": sum(words(b) > 40 for b in blocks), "blocks": len(blocks)}
row(67, "units with a sentence over 40 words", long_units, lambda v: v["over 40, split at . ! ?"] > 0)
row(69, "'each names the mutant it kills': arms after the comment / labels or comments there naming one", lambda: (lambda a: (len(re.findall(r'check\(f?"sweep', a)), len(re.findall("mutant", a))))(src("tools/pr/cancel_superseded.py").split("(each names the mutant it kills).")[1]), lambda v: v[1] < v[0])
for i, b in OUT.items(): print(f"RESULT D5-s2-{i:02d} contradicted={sum(x is True for x in b)} of {len(b)}")
