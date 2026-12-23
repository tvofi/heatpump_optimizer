#!/usr/bin/env python3
"""Independent verification, D6-s7 non-plan rows (54). Run from a tree root:
  HPO_GIT=<checkout> PYTHONPATH=tests/hastub:tests:custom_components python3 <this file> [--tsv OUT]
Metric: ledger sentences whose verbatim words are in the file AND whose falsity my own check executes.
HOLDS = sentence false; NOT = true / fair reading / instruction that asserts no falsehood; GONE = words absent.
"""
import ast, json, os, re, subprocess, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
for p in ("tests/hastub", "custom_components", "tools/ci", "tools/pr", "tools/audit"):
    sys.path.append(p)
D, R = "dev/governance/dimensions/", "dev/governance/roles/"
CC = "custom_components/heatpump_optimizer/"
G = os.environ.get("HPO_GIT", ".")

def rd(p): return Path(p).read_text()
def fl(p): return " ".join(rd(p).split())
def sh(*a, env=None, cwd=None, inp=None):
    r = subprocess.run(a, capture_output=True, text=True, env=env, cwd=cwd, input=inp, timeout=120)
    return r.returncode, r.stdout, r.stderr
def git(*a): return sh("git", "-C", G, *a)[1]
def has(p, s): return s in fl(p)

ROWS = []
def row(fid, f, quote):
    def deco(fn):
        ROWS.append((fid, f, quote, fn)); return fn
    return deco

# 01 D0
@row("01", D+"D0.md", "`_solve_space`'s DHW seed set is unguarded:")
def _():
    t = rd("tests/optimality.py"); i = t.index("for _seed_p, _seed_spec in _SEED_CELLS.items()")
    seg = t[t.index("_SEED_CELLS = {"):]
    pinned = "R.check(f\"DHW {_seed_p}" in t[i:i+900] and "_dhw_space_starts" in seg
    return pinned, f"optimality.py races _SEED_CELLS and R.checks it: {pinned}"
# 02 D1
@row("02", D+"D1.md", "lists every `self._*` the solve thread reads")
def _():
    out = sh(sys.executable, "tools/audit/enumerate.py", "d1-solve-state")[1].split()
    fns = sorted({l for l in out if not l.startswith("self")})
    tree = ast.parse(rd(CC+"coordinator.py"))
    # are the census functions ever handed to the executor?
    execd = [ast.unparse(c) for c in ast.walk(tree) if isinstance(c, ast.Call)
             and getattr(c.func, "attr", "") in ("async_add_executor_job", "submit")
             and any(n in ast.unparse(c) for n in fns)]
    return bool(out) and not execd, f"census functions {fns} run on the loop; passed to an executor {len(execd)} times"
@row("02", D+"D1.md", "Each line of `enumerate.py d1-parsers` that parses input the integration did not produce")
def _():
    from heatpump_optimizer import inputs
    out = sh(sys.executable, "tools/audit/enumerate.py", "d1-parsers")[1]
    lines = [n for n in ("_parse_ecl110_state", "parse_bool", "_tibber_post", "_parse_block", "parse_pv_forecast_attributes") if n in out]
    # does a printed parser receive pump-signal states? read_electric_heat -> read_bool -> parse_bool
    seen = []
    real = inputs.parse_bool
    tree = ast.parse(rd(CC+"inputs.py"))
    rb = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "read_bool")
    via = "parse_bool(" in ast.unparse(rb) and "read_bool" in rd(CC+"pump_signals.py")
    return not (len(lines) == 5 and via), f"d1-parsers prints {lines}; pump_signals reads via read_bool->parse_bool: {via}"
# 03 D11
@row("03", D+"D11.md", "The merge enumerator reads a free-text subject suffix (#677):")
def _():
    js = rd("tools/policy/policy_lint.mjs")
    fn = js[js.index("function enumerateMerges("):]; fn = fn[:fn.index("\n}\n")+2]
    rex = re.search(r"^const MERGE_SUBJECT_RE = .*$", js, re.M).group(0)
    src = rex + "\n" + fn + "\nconsole.log(JSON.stringify(enumerateMerges([{sha:'a',subject:'x (#7)'}], null)))"
    out = sh("node", "-e", src)[1]
    reads = '"7"' in out
    return not reads, f"enumerateMerges(no API) -> {out.strip()[:80]}: reads the suffix in offline mode; sentence sits under 'What has fooled people before'"
# 04/12 D12, D5
def ua():
    from heatpump_optimizer import thermal_model as tm
    p = tm.ThermalParameters(); p.two_zone_enabled = True; p.lower_floor_loss_ratio = 0.5
    return p.upper_floor_heat_loss + p.lower_floor_heat_loss, p.house_heat_loss_base
def popcheck():
    env = dict(os.environ, GIT_DIR=os.devnull)
    rc, o, e = sh(sys.executable, "tools/audit/check_scopes.py", "--repo", ".", "--population", env=env)
    return rc != 0, f"export (no .git): check_scopes --repo . --population rc={rc}"
row("04", D+"D12.md", "The universe is `python3 tools/audit/check_scopes.py --repo . --population`")(popcheck)
@row("04", D+"D12.md", "`heat_loss_kw_per_c` is (U+L), below the effective UA in a two-zone house whose ratio left 1.")
def _():
    a, b = ua(); return a > b, f"ratio 0.5: U+L={a:.3f} effective={b:.3f}"
# 05 D13
@row("05", D+"D13.md", "no rule in the tree exempts record pull requests today.")
def _():
    y = fl(".github/workflows/nightly.yml")
    r = "the guard passes merges with no review seat" in y.replace("# ", "") and has("tools/audit/seat/record_row.py", "--automerge-check")
    return r, f"nightly.yml carries a no-review-seat record predicate: {r}"
@row("05", D+"D13.md", "its change-failure rate is per *workflow*.")
def _():
    t = rd("dev/audit/rounds/round4/D11/dora_keys.py")
    ns = {}
    fn = next(n for n in ast.parse(t).body if getattr(n, "name", "") == "cfr_by_name")
    exec(compile(ast.Module([fn], []), "d", "exec"), ns)
    got = ns["cfr_by_name"]({"m1": ["fast"]}, {"h1": ["fast"], "h2": []}, 2)
    return "fast" in got, f"dora_keys.cfr_by_name -> {got}: per check-run name exists"
@row("05", D+"D13.md", "a JSON file beside `policy_budgets.json` that your first round creates")
def _():
    n = len(json.loads(rd("dev/governance/config/cfr_exclusions.json")))
    return n > 1, f"cfr_exclusions.json already present, {n} keys"
def fw():
    js = rd("tools/policy/policy_lint.mjs"); b = js[js.index("export function fetchWindow("):]; b = b[:b.index("\n}\n")+2].replace("export ", "")
    src = "const seen=[];const repoSlug=()=>'o/r';const ghGet=u=>{seen.push(u);return{ok:true,data:[]}};\n" + b + "\nfetchWindow([{pr:5}]);console.log(seen.join(' '))"
    out = sh("node", "-e", src)[1]
    return "/pulls/5/reviews" in out, f"fetchWindow requests: {out.strip()}"
row("05", D+"D13.md", "`policy_lint.mjs`'s `fetchWindow` reads issue comments only.")(fw)
row("05", D+"D13.md", "A verdict posted as a pull-request review is invisible to it and to that endpoint;")(fw)
# 06 D14
@row("06", D+"D14.md", "a class's `status` is `open`, `detector` (a command lists seams) or `barriered` (a CI check).")
def _():
    s = {v["status"] for v in json.loads(rd("dev/audit/config/bugclasses.json")).values() if isinstance(v, dict) and "status" in v}
    x = s - {"open", "detector", "barriered"}; return bool(x), f"statuses in ledger {sorted(s)}"
# 07 D15
@row("07", D+"D15.md", "`Cusum` and `SnapshotRing.observe_bias` against the recorded `accuracy_drift` latch.")
def _():
    c = "Cusum" in rd(CC+"snapshots.py")
    return False, f"instruction to re-run two monitors against the latch; asserts no wiring (Cusum in snapshots.py: {c}; Cusum class exists in the package)"
# 08 D17
@row("08", D+"D17.md", "the away step's weekend and holiday comfort fields, an `option` line (pull request 3013).")
def _():
    s = json.loads(rd(CC+"strings.json"))["options"]["step"]
    away = [k for k in [*s["away"].get("data", {}), *s["away"].get("sections", {})] if k in ("weekend", "holiday")]
    comf = [k for k in s["comfort"].get("sections", {}) if k in ("weekend", "holiday")]
    out = sh(sys.executable, "tools/audit/enumerate.py", "d17-features", "--kind", "option")[1]
    ol = re.findall(r"option away\.\S*(?:weekend|holiday_(?!calendar))\S*", out)
    return not away and len(comf) == 2 and not ol, f"away step has {away}, comfort sections {comf}, away weekend option lines {len(ol)}"
# 09 D2
@row("09", D+"D2.md", "the confidence gate versus the bias it admits;")
def _():
    fn = next(n for n in ast.parse(rd(CC+"sysid.py")).body if getattr(n, "name", "") == "adoption_decision")
    s = ast.unparse(fn)
    hw = "UA_ADOPTION_HALFWIDTH_BAR" in s and has(CC+"sysid.py", "profile-likelihood log-UA half-width bar")
    return not hw, f"adoption gate = 95% profile-likelihood half-width (a confidence-interval gate): {hw}"
# 10 D3
@row("10", D+"D3.md", "The universe is the unpinned sites and surviving mutants `python3 tests/mutation_table.py --scope full` prints")
def _():
    t = rd("tests/mutation_table.py")
    d = re.search(r'"--max", type=int, default=(\d+)', t).group(1)
    trunc = "[:20]" in t[t.index("MUTATION TABLE REFUSED -- %d" if "REFUSED -- %d" in t else "unpinned = unpinned_sites(budgets, sites)"):][:2500]
    lst = sh(sys.executable, "tools/audit/enumerate.py", "d3-sites")[1].count("\n")
    return d == "8" and trunc, f"--max default {d}; site keys printed only on refusal, first 20; d3-sites lists {lst}"
@row("10", D+"D3.md", "a mutant that moves any golden is caught there even when every assertion passes.")
def _():
    import env_drift as e
    key = "plan_key_probe"
    diff = e.may_drift_judged_diffs("flat_prices", [])
    ex = e.may_drift_exempt_diffs("flat_prices", ["flat_prices.space_power[0]: 1 != 2"])
    md = "may-drift: flat_prices" in rd("tests/golden/claimed_drift.txt")
    return md and len(ex) == 1, f"may-drift fixture plan diff exempt: {len(ex)}; flat_prices may-drift: {md}"
@row("10", D+"D3.md", "Per-script wall and CPU from the gate table")
def _():
    t = rd("tests/run.sh"); b = t[t.index("########## wall clock"):][:900]
    fmt = re.findall(r"printf '([^']*)'", b)
    return "cpu" not in b.lower(), f"gate table formats {fmt}"
row("11", D+"D4.md", "`language` row of `python3 tools/audit/check_scopes.py --repo . --population`")(popcheck)
@row("12", D+"D5.md", "`tools/audit/text_ledger.py` run with `--seat <your seat> --repo . --ref <baseline>`")
def _():
    rc = sh(sys.executable, "tools/audit/text_ledger.py", "outline", "--seat", "D5-s1", "--repo", ".", "--ref", "HEAD", env=dict(os.environ, GIT_DIR=os.devnull))[0]
    return rc != 0, f"export: text_ledger outline --repo . rc={rc}"
@row("12", D+"D5.md", "`heat_loss_kw_per_c` is (U+L), below the effective UA (`house_heat_loss_effective`) once the ratio leaves 1.")
def _():
    a, b = ua(); return a > b, f"ratio 0.5: U+L={a:.3f} effective={b:.3f}"
row("13", D+"D6.md", "is checked on each level of `python3 tools/audit/check_scopes.py --repo . --population` that decides it.")(popcheck)
# 14 D7
@row("14", D+"D7.md", "Step responses of `ThermalModel`'s three presets, fitted first-order (production) and two-exponential")
def _():
    n = len(ast.literal_eval(json.dumps(re.findall(r'^    "(\w+)": BuildingPreset', rd("tests/stress.py"), re.M))))
    t = rd(CC+"sysid.py"); route = re.search(r"entered zero times by the production", t) is not None
    two = "self.result = self.identify_slab()" in t
    return two, f"stress.BUILDINGS has {n} presets (so 'three presets' is findable there); production fits identify_slab (two-state), not first-order: {two and route}"
@row("14", D+"D7.md", "the terminal cost through `last_buffer_trajectory`.")
def _():
    n = sum("last_buffer_trajectory" in p.read_text() for p in Path(CC).glob("*.py")); return n == 0, f"package files naming it: {n}"
@row("14", D+"D7.md", "`CoordinatorContext` is documented write-once")
def _():
    t = rd("tests/entities.py"); w = "CoordinatorContext is a frozen dataclass over the five write-once hubs" in t
    rep = "self._ctx = replace(ctx" in rd(CC+"coordinator.py")
    return not (w and rep), f"tests/entities.py pins 'write-once hubs': {w}; async_update rebinds _ctx: {rep}"
# 15 D8
@row("15", D+"D8.md", "`HeatpumpOptimizerSensorBase.__init_subclass__` scrubs")
def _():
    n = sum(len(re.findall(r"class HeatpumpOptimizerSensorBase\b", p.read_text())) for p in Path(CC).glob("*.py"))
    return n == 0, f"classes of that spelling: {n}"
# 16 D9
@row("16", D+"D9.md", "the zero-range-bounds fallback (a manual pin; a DHW block consuming the whole cap)")
def _():
    import numpy as np
    from heatpump_optimizer import optimizer as o
    h, free = o._fd_steps(np.array([0.0, 1.0]), 1e-8, [(0.0, 0.0), (0.0, 3.0)])
    s = has(CC+"optimizer.py", "A zero-range entry (``lo == hi``) used to be carved out here")
    return s and list(free) == [False, True], f"pinned var takes no fallback: free={list(free)}; carve-out removed"
@row("16", D+"D9.md", "(round 2's at `d5d8c4a`; see `dev/audit/README.md`)")
def _():
    a = [x.split("/")[-1] for x in git("ls-tree", "--name-only", "d5d8c4a", "tools/audit/round2/D9/").split() if x.endswith(".py")]
    b = [x for x in git("ls-tree", "--name-only", "757e164", "tools/audit/round2/D9/").split() if x.endswith(".py")]
    return not any(x.startswith("h1_") for x in a), f"d5d8c4a D9 *.py={a}; 757e164 has {len(b)}"
@row("16", D+"D9.md", "Every Pi statement scales its M1 number by `D9-criteria.md`'s F.")
def _():
    c = has(D+"criteria/D9-criteria.md", "over its time on the host")
    return c, f"F is defined against the seat's host, not an M1: {c} (ambiguity: 'M1' could be read as step D9.M1)"
@row("16", D+"D9.md", "The two existing `sleep(0.002)` yields sit between L-BFGS starts and between the DHW and space stages")
def _():
    n = len(re.findall(r"^\s*_time_mod\.sleep\(0\.002\)", rd(CC+"optimizer.py"), re.M)); return n != 2, f"sleep(0.002) calls: {n}"
# 17 D10
@row("17", D+"criteria/D10-criteria.md", "The tier is the owner's and `manifest.json` already declares it;")
def _():
    q = json.loads(rd(CC+"manifest.json"))["quality_scale"]; return q != "platinum", f"manifest quality_scale={q}; page quotes owner asking platinum"
# 18 COMMON
def iso():
    return re.search(r'^ISOLATED_DIMS="([^"]+)"', rd("tools/audit/prepare_baseline.sh"), re.M).group(1).split()
def api():
    return re.findall(r"D\d+", re.search(r"const API_DIMS = new Set\(\[([^\]]*)\]", rd(".claude/workflows/audit-find.js")).group(1))
row("18", R+"COMMON.md", "Your tree is an export of the baseline SHA named in your task")(lambda: (len(iso()) > 0, f"isolated dims get a git worktree: {iso()}"))
row("18", R+"COMMON.md", "It has no `.git`.")(lambda: (len(iso()) > 0, f"worktrees have .git for {len(iso())} dims"))
row("18", R+"COMMON.md", "read GitHub (D11 excepted)")(lambda: ("D13" in api(), f"API_DIMS={api()}"))
row("18", R+"COMMON.md", "or GitHub (D11), record it under `exposure`.")(lambda: ("D13" in api(), f"API_DIMS={api()}"))
@row("18", R+"COMMON.md", "an isolated worktree for that purpose (D3, D11, D16, and D0/D9 when instrumenting).")
def _():
    miss = [d for d in ("D14", "D15") if d in iso() and f"{d} " in fl("tools/audit/prepare_baseline.sh")]
    return bool(miss), f"driver isolates {miss} for production mutation; list omits them"
# 19-20
@row("19", R+"designer.md", "by step 17's rules and `tests/seam_map.json`")
def _():
    s = [int(x) for x in re.findall(r"^(\d+)\. ", rd(R+"designer.md"), re.M)]; f = bool(re.search(r"^17\. ", rd(R+"fixer.md"), re.M))
    return 17 not in s, f"designer.md steps max {max(s)}; fixer.md has 17: {f}"
@row("20", R+"fix-review.md", "Any head move but our automatic merge of main voids the verdict.")
def _():
    a = has("dev/governance/decisions/0017-outside-contributors-are-adopted-on-our-machine.md", "our identities never merge into, push to or `update-branch` a contributor's fork")
    c = has("tools/pr/app_approve.sh", "there only an automatic merge of main carries")
    return a and c, f"we never merge a fork: {a}; a fork head's merge of main still carries: {c}"
# 21 fixer
@row("21", R+"fixer.md", "`docs/decisions/0011-app-authored-identity.md`")
def _(): return not Path("docs/decisions/0011-app-authored-identity.md").exists(), "path absent"
@row("21", R+"fixer.md", "answers each line it prints from the D12 matrix check")
def _():
    n = sum(len(re.findall(r"d12|matrix check", rd(p), re.I)) for p in ("tools/pr/prepr.sh", "tools/pr/ci_predict.py", "tools/policy/policy_lint.mjs")); return n == 0, f"d12/matrix-check hits in prepr, ci_predict, policy_lint: {n}"
@row("21", R+"fixer.md", "a round's `D*/*.py` harnesses stay out of the tree")
def _():
    n = len(list(Path("dev/audit/rounds").glob("*/D*/**/*.py"))) ; t = git("ls-tree", "-r", "--name-only", "3b7bae2f", "dev/audit/rounds/")
    n = len(re.findall(r"/D[^/]*/.*\.py$", t, re.M)); return n > 0, f"tracked round D*/ *.py at baseline: {n}"
@row("21", R+"fixer.md", "a method added outside that *class*, not file (`coordinator.py` holds several; `CoordinatorContext` additions), moves none of the first group.")
def _():
    r = sh(sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "v_structure.py"))[1]
    moved = re.findall(r"RESULT (\w+) .*moved=(.*)", r)
    bad = any(("'seam_cut_total'" in m or "'max_class_loc'" in m) for _, m in moved)
    return bad, f"mutants on a temp copy; class-measured rows (seam_cut_total, max_class_loc) moved: {bad}; {dict(moved)}"
# 22 orchestrator
O = R+"orchestrator.md"
row("22", O, "*a fixer who measures with a harness they wrote is measuring themselves*")(lambda: ("measuring themselves" not in fl(R+"fix-review.md"), "quoted words absent from fix-review.md step 2"))
row("22", O, "`docs/decisions/0010-merge-commits-on-main.md`")(lambda: (not Path("docs/decisions/0010-merge-commits-on-main.md").exists(), "path absent"))
row("22", O, "**Two standing seats do the routine work, never you inline**")(lambda: (has("dev/programme/RULINGS.md", "round 11 has no standing seats"), "RULINGS.md (2026-11-15) retires standing seats; line written 2026-11-11"))
row("22", O, "ACCEPTs are built before the next round's finders, others refused with numbers.")(lambda: (has(R+"proposal-triage.md", "DEFER, what would change it") and has(R+"proposal-triage.md", "LOG, evidence"), "triage also rules DEFER and LOG"))
row("22", O, "**Dispatch a fix's reviewer when the fixer pushes**, not when CI settles")(lambda: (has("dev/programme/RULINGS.md", "otherwise once CI is green)") and has("tools/audit/seat/bus.sh", "no reviewer is minted"), "ruling: once CI green; bus.sh mints none while pending"))
row("22", O, "**only the orchestrator moves the head**")(lambda: (has(R+"fixer.md", "only the orchestrator, the merge-main bot or `--carry` moves it"), "fixer.md names three movers"))
row("22", O, "`tools/audit/seat/merge_train.py batch` (tvofi, 2026-10-07), the only bypass:")(lambda: (has("dev/programme/RULINGS.md", "round 11 merges single pull requests through") and "gh pr merge" in rd("tools/audit/seat/merge_pr.sh"), "ruling permits merge_pr.sh (gh pr merge)"))
row("22", O, "**Any red check on the branch is answered in the body**")(lambda: (has("dev/governance/rules/defect-root-cause.md", "Only a red on a required check is owed an answer"), "rule: only required-check reds owed"))
@row("22", O, "Take it only when `MODE: FULL` or `scope.run` names `tests/stress.py`")
def _():
    import gate_lock
    m = gate_lock.MACHINE_MEASURING; return "tests/harness_headers.py" in m, f"gate_lock.MACHINE_MEASURING={m}"
# 23
@row("23", R+"standing.md", "Read it with `tools/audit/seat/failure_logs.sh` or")
def _():
    t = rd("tools/audit/seat/failure_logs.sh"); f = 'select(.status == "completed")' in t
    return f, f"failure_logs.sh lists completed failures only (queued/in_progress invisible): {f}"
# 25
@row("25", "docs/CONTRIBUTING.md", "Each is content or `n/a: <reason>`, except `## Head`")
def _():
    js = rd("tools/policy/policy_lint.mjs"); b = js[js.index("function licenceProblems("):]; b = b[:b.index("\n}\n")+2]
    cons = "\n".join(re.findall(r"^const (?:LICENCE_H2|LICENCE_BOX|THIRD_PARTY|CERT_LINK) = .*$", js, re.M))
    src = cons + "\n" + b + "\nconsole.log(licenceProblems(new Map([[LICENCE_H2,'n/a: nothing third-party']])).length)"
    rc, o, e = sh("node", "-e", src); return o.strip() not in ("", "0"), f"licenceProblems('n/a: ...') -> {o.strip()} refusals rc={rc}"
@row("25", "docs/CONTRIBUTING.md", "the push to `main` always runs the CodeQL analysis")
def _():
    import prelude as p, codeql_scope as q
    f = ["docs/setup.md"]; ev = "pull_request" if p.light(f) else "push"
    d = {l: q.decide(l, ev, f)[0] for l in q.LEGS}; return set(d.values()) == {"skip"}, f"docs-only push light={p.light(f)} legs={d}"

def main():
    out = []
    for fid, f, quote, fn in ROWS:
        if " ".join(quote.split()) not in fl(f):
            out.append((fid, f, quote, "GONE", "words absent")); continue
        bad, ev = fn()
        out.append((fid, f, quote, "HOLDS" if bad else "NOT", ev))
    from collections import Counter
    for r in out: print(f"D6-s7-{r[0]} {r[3]:5} {r[1].split('/')[-1]}: {r[4][:220]}")
    print("RESULT rows=%d" % len(out), dict(Counter(r[3] for r in out)))
    if "--tsv" in sys.argv:
        Path(sys.argv[sys.argv.index("--tsv")+1]).write_text("".join("\t".join(r)+"\n" for r in out))
main()
