"""Probe table of false_claims.py: each claim's words, the tree check that contradicts them, a fix."""
import json, os, re, subprocess, sys
from pathlib import Path

D, R = "dev/governance/dimensions/", "dev/governance/roles/"
CC = "custom_components/heatpump_optimizer/"
PLAN = "dev/programme/plan-2026-09-open-issues.md"
PROBES = []


def rd(p):
    return Path(p).read_text()


def flat(p):
    return " ".join(rd(p).split())


def add(pid, doc, claim, contradicted, fixed, control=False):
    PROBES.append(dict(id=pid, doc=doc, claim=claim, contradicted=contradicted, fixed=fixed, control=control))


def steps(p):
    return {int(n) for n in re.findall(r"^(\d+)\. ", rd(p), re.M)}


def gitless(*cmd):
    """Exit status of a command run here with no repository visible, as in a finder's export."""
    env = dict(os.environ, GIT_DIR=os.devnull)
    return subprocess.run([sys.executable, *cmd], capture_output=True, env=env).returncode


def ua(ratio):
    """(U+L, whole-house loss the dynamics use) from the production model at one loss ratio."""
    sys.path[:0] = [p for p in ("tests/hastub", "custom_components") if p not in sys.path]
    from heatpump_optimizer import thermal_model as tm
    params = tm.ThermalParameters()
    params.two_zone_enabled = True
    params.lower_floor_loss_ratio = ratio
    return params.upper_floor_heat_loss + params.lower_floor_heat_loss, params.house_heat_loss_base


def lit(path, pattern):
    return re.search(pattern, rd(path), re.S) is not None


# --- dimensions
add("D5-ua", D + "D5.md", "`heat_loss_kw_per_c` is (U+L), below the effective UA (`house_heat_loss_effective`) once the ratio leaves 1.",
    lambda: ua(0.5)[0] > ua(0.5)[1], "`heat_loss_kw_per_c` is (U+L), off the effective UA once the ratio leaves 1.")
add("D12-ua", D + "D12.md", "`heat_loss_kw_per_c` is (U+L), below the effective UA in a two-zone house whose ratio left 1.",
    lambda: ua(0.5)[0] > ua(0.5)[1], "`heat_loss_kw_per_c` is (U+L), off the effective UA in a two-zone house whose ratio left 1.")
for _d, _c in (("D4", "`language` row of `python3 tools/audit/check_scopes.py --repo . --population`"),
               ("D6", "is checked on each level of `python3 tools/audit/check_scopes.py --repo . --population` that decides it."),
               ("D12", "The universe is `python3 tools/audit/check_scopes.py --repo . --population`")):
    add(_d + "-population", D + _d + ".md", _c, lambda: gitless("tools/audit/check_scopes.py", "--repo", ".", "--population") != 0,
        "(run against a git checkout: --repo <repo> --ref <baseline> --population)")
add("D0-seedcells", D + "D0.md", "`_solve_space`'s DHW seed set is unguarded:", lambda: lit("tests/optimality.py", r"for \w+, \w+ in _SEED_CELLS\.items\(\)"),
    "`_solve_space`'s DHW seed set is guarded by `_SEED_CELLS`:")


def _parsers():
    r = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d1-parsers"], capture_output=True, text=True)
    return r.returncode == 0 and bool(r.stdout.strip()) and "pump_signals.py" not in r.stdout


add("D1-parsers", D + "D1.md", "ECL110 MQTT, pump-signal states, the Tibber", _parsers, "ECL110 MQTT, the Tibber")
add("D3-universe", D + "D3.md", "The universe is the unpinned sites and surviving mutants `python3 tests/mutation_table.py --scope full` prints",
    lambda: lit("tests/mutation_table.py", r'"--max", type=int, default=8') and not lit("tests/mutation_table.py", r"for \w+ in unpinned:\s*\n\s*print\("),
    "The universe is the sites `python3 tools/audit/enumerate.py d3-sites` prints")
add("D3-cpu", D + "D3.md", "Per-script wall and CPU from the gate table",
    lambda: "printf '  %6ss  %s\\n' \"$seconds\" \"$label\"" in rd("tests/run.sh"), "Per-script wall from the gate table")
add("D5-ledgerrepo", D + "D5.md", "`tools/audit/text_ledger.py` run with `--seat <your seat> --repo . --ref <baseline>`",
    lambda: gitless("tools/audit/text_ledger.py", "outline", "--seat", "D5-s1", "--repo", ".", "--ref", "HEAD") != 0,
    "`tools/audit/text_ledger.py` run with `--seat <your seat> --repo <repo> --ref <baseline>`")


def _presets():
    ua(1.0)
    from heatpump_optimizer import thermal_model as tm
    return not [n for n in (*vars(tm.ThermalModel), *vars(tm.ThermalParameters)) if "preset" in n.lower()]


add("D7-presets", D + "D7.md", "Step responses of `ThermalModel`'s three presets", _presets, "Step responses of `presets.py`'s structures")
add("D7-buffer", D + "D7.md", "the terminal cost through `last_buffer_trajectory`.",
    lambda: not any(re.search(r"self\.last_buffer_trajectory|\.last_buffer_trajectory\b", p.read_text()) for p in Path(CC).glob("*.py")), "the terminal cost.")
add("D7-writeonce", D + "D7.md", "`CoordinatorContext` is documented write-once",
    lambda: lit(CC + "coordinator.py", r'class CoordinatorContext:\n    """The five hubs[^"]*immutable') and "write-once" not in rd(CC + "coordinator.py"),
    "`CoordinatorContext` is immutable")

def _gate_confidence():
    """`adoption_decision`'s own code (docstring and comments dropped) reads no confidence."""
    import ast
    fn = next(n for n in ast.parse(rd(CC + "sysid.py")).body if getattr(n, "name", "") == "adoption_decision")
    names = {getattr(n, "attr", getattr(n, "id", "")) for n in ast.walk(fn)}
    return "confidence" not in names


add("D2-gate", D + "D2.md", "the confidence gate versus the bias it admits;", _gate_confidence, "the interval gate versus the bias it admits;")
add("D11-subject", D + "D11.md", "The merge enumerator reads a free-text subject suffix (#677):",
    lambda: lit("tools/policy/policy_lint.mjs", r"const mode = pullsBySha \? 'api' : 'subject'"), "The merge enumerator's offline fallback reads a free-text subject suffix (#677):")
add("D8-class", D + "D8.md", "`HeatpumpOptimizerSensorBase.__init_subclass__` scrubs",
    lambda: not lit(CC + "sensor.py", r"class HeatpumpOptimizerSensorBase\b") and lit(CC + "sensor.py", r"class HeatPumpOptimizerSensorBase\b"),
    "`HeatPumpOptimizerSensorBase.__init_subclass__` scrubs")
add("D9-yields", D + "D9.md", "The two existing `sleep(0.002)` yields sit between L-BFGS starts and between the DHW and space stages, not inside an iteration.",
    lambda: len(re.findall(r"^\s*_time_mod\.sleep\(0\.002\)", rd(CC + "optimizer.py"), re.M)) != 2,
    "The `sleep(0.002)` yields sit between L-BFGS starts, before a restart and between the DHW and space stages.")
add("D9-round2", D + "D9.md", "(round 2's at `d5d8c4a`; see `dev/audit/README.md`)",
    lambda: "Round 2's harnesses are at `757e164`" in flat("dev/audit/README.md"), "(round 2's at `757e164`; see `dev/audit/README.md`)")
add("D13-record", D + "D13.md", "no rule in the tree exempts record pull requests today.",
    lambda: lit(".github/workflows/nightly.yml", r"A record pull request\s+#\s+the guard passes merges with no review seat"),
    "the record predicate in nightly.yml exempts record pull requests.")
add("D13-cfr", D + "D13.md", "its change-failure rate is per *workflow*.",
    lambda: lit("dev/audit/rounds/round4/D11/dora_keys.py", r"def cfr_keyings\("), "its change-failure rate is per workflow and per check-run name.")
add("D13-excl", D + "D13.md", "a JSON file beside `policy_budgets.json` that your first round creates with a reason per job.",
    lambda: Path("dev/governance/config/cfr_exclusions.json").is_file(), "`dev/governance/config/cfr_exclusions.json`, a reason per job.")
_rev = lambda: lit("tools/policy/policy_lint.mjs", r"export function fetchWindow\(prs\)(?:(?!\n\}).)*?/pulls/\$\{pr\}/reviews")
add("D13-fetch", D + "D13.md", "`policy_lint.mjs`'s `fetchWindow` reads issue comments only.", _rev,
    "`policy_lint.mjs`'s `fetchWindow` reads issue comments and reviews.")
add("D13-invisible", D + "D13.md", "A verdict posted as a pull-request review is invisible to it and to that endpoint;", _rev,
    "A verdict posted as a pull-request review is invisible to the comments endpoint;")
add("D14-status", D + "D14.md", "a class's `status` is `open`, `detector` (a command lists seams) or `barriered` (a CI check).",
    lambda: bool({v.get("status") for v in json.loads(rd("dev/audit/config/bugclasses.json")).values() if isinstance(v, dict)}
                 - {"open", "detector", "barriered", None}),
    "a class's `status` is `open`, `detector`, `barriered` or `prototype-only`.")
add("D15-cusum", D + "D15.md", "`Cusum` and `SnapshotRing.observe_bias` against the recorded `accuracy_drift` latch.",
    lambda: "Cusum" not in rd(CC + "snapshots.py") and sorted(re.findall(r"self\.(\w+) = Cusum\(", rd(CC + "coordinator.py"))) == ["_cop_health_cusum", "_vent_cusum"],
    "`SnapshotRing.observe_bias` against the recorded `accuracy_drift` latch.")


def _away():
    step = json.loads(rd(CC + "strings.json"))["options"]["step"]
    has = {n for n, b in step.items() if {"weekend", "holiday"} <= set(b.get("sections", {}))}
    r = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d17-features", "--kind", "option"], capture_output=True, text=True)
    return has == {"comfort"} and r.returncode == 0 and not re.search(r"^option away\.\S*weekend", r.stdout, re.M)


add("D17-away", D + "D17.md", "the away step's weekend and holiday comfort fields, an `option` line (pull request 3013).", _away,
    "the comfort step's weekend and holiday sections (pull request 3013).")
add("D10c-tier", D + "criteria/D10-criteria.md", "The tier is the owner's and `manifest.json` already declares it;",
    lambda: json.loads(rd(CC + "manifest.json")).get("quality_scale") != "platinum",
    "The tier is the owner's; `manifest.json` declares gold;")

# --- roles
_api = lambda: lit(".claude/workflows/audit-find.js", r"API_DIMS = new Set\(\[[^\]]*'D13'")


def _isolated():
    return set(re.search(r'^ISOLATED_DIMS="([^"]+)"', rd("tools/audit/prepare_baseline.sh"), re.M).group(1).split())


add("COMMON-export", R + "COMMON.md", "Your tree is an export of the baseline SHA named in your task", lambda: len(_isolated()) > 0,
    "Your tree is an export (a worktree for an isolated dimension)")
add("COMMON-nogit", R + "COMMON.md", "It has no `.git`.", lambda: len(_isolated()) > 0, "An export has no `.git`.")
add("COMMON-github", R + "COMMON.md", "read GitHub (D11 excepted)", _api, "read GitHub (D11 and D13 excepted)")
add("COMMON-exposure", R + "COMMON.md", "or GitHub (D11), record it under `exposure`.", _api, "or GitHub (D11, D13), record it under `exposure`.")
add("COMMON-worktree", R + "COMMON.md", "an isolated worktree for that purpose (D3, D11, D16, and D0/D9 when instrumenting).",
    lambda: _isolated() - {"D0", "D3", "D9", "D11", "D16"} >= {"D14", "D15"}, "an isolated worktree for that purpose (`ISOLATED_DIMS`).")
add("designer-17", R + "designer.md", "by step 17's rules and `tests/seam_map.json`", lambda: 17 not in steps(R + "designer.md"),
    "by `fixer.md` step 17's rules and `tests/seam_map.json`")
add("fixreview-fork", R + "fix-review.md", "Any head move but our automatic merge of main voids the verdict.",
    lambda: any("our identities never merge into" in " ".join(p.read_text().split()) for p in Path("dev/governance/decisions").glob("0017-*.md")),
    "Any head move but the contributor's clean merge of main voids the verdict.")
add("standing-read", R + "standing.md", "Read it with `tools/audit/seat/failure_logs.sh` or",
    lambda: lit("tools/audit/seat/failure_logs.sh", r'select\(\.status == "completed"\)'), "Read it with")
add("fixer-0011", R + "fixer.md", "`docs/decisions/0011-app-authored-identity.md`", lambda: not Path("docs/decisions/0011-app-authored-identity.md").exists(),
    "`dev/governance/decisions/0011-app-authored-identity.md`")
add("fixer-d12line", R + "fixer.md", "answers each line it prints from the D12 matrix check",
    lambda: not any(re.search(r"\bD12\b", rd(p)) for p in ("tools/pr/prepr.sh", "tools/pr/ci_predict.py")), "answers each line it prints from")
add("fixer-harness", R + "fixer.md", "a round's `D*/*.py` harnesses stay out of the tree",
    lambda: "Harnesses committed in place" in rd(R + "COMMON.md"), "a round's harnesses may merge after you")
add("fixer-class", R + "fixer.md", "moves none of the first group.",
    lambda: lit("tests/structure.py", r"def coordinator_writers\(.{0,120}in or out of the class") and lit("tests/structure.py", r'"coordinator_attrs": len\(writers\)'),
    "moves none of the class's size metrics.")
add("orch-quote", R + "orchestrator.md", "*a fixer who measures with a harness they wrote is measuring themselves*",
    lambda: "measuring themselves" not in flat(R + "fix-review.md"), "(measure with the finder's harness)")
add("orch-0010", R + "orchestrator.md", "`docs/decisions/0010-merge-commits-on-main.md`", lambda: not Path("docs/decisions/0010-merge-commits-on-main.md").exists(),
    "`dev/governance/decisions/0010-merge-commits-on-main.md`")
add("orch-seats", R + "orchestrator.md", "**Two standing seats do the routine work, never you inline**",
    lambda: "round 11 has no standing seats" in flat("dev/programme/RULINGS.md"), "**Routine work is a beat job's**")
add("orch-verdicts", R + "orchestrator.md", "others refused with numbers.", lambda: "DEFER, what would change it" in flat(R + "proposal-triage.md"),
    "others deferred, refused or logged with numbers.")
add("orch-when", R + "orchestrator.md", "**Dispatch a fix's reviewer when the fixer pushes**, not when CI settles",
    lambda: "otherwise once CI is green)" in flat("dev/programme/RULINGS.md") and "no reviewer is minted; dispatch again once they conclude" in rd("tools/audit/seat/bus.sh"),
    "**Dispatch a fix's reviewer at green CI**, early only on the critical path")
add("orch-head", R + "orchestrator.md", "**only the orchestrator moves the head**",
    lambda: "only the orchestrator, the merge-main bot or `--carry` moves it" in flat(R + "fixer.md"), "**only the movers `fixer.md` names move the head**")
add("orch-anyred", R + "orchestrator.md", "**Any red check on the branch is answered in the body**",
    lambda: "Only a red on a required check is owed an answer" in flat("dev/governance/rules/defect-root-cause.md"), "**An owed red is answered in the body**")
add("orch-lease", R + "orchestrator.md", "Take it only when `MODE: FULL` or `scope.run` names `tests/stress.py`",
    lambda: lit("tests/gate_lock.py", r'MACHINE_MEASURING = \([^)]*harness_headers\.py'), "Take it as `gate_lock.py needs-lease` says")

add("orch-merge", R + "orchestrator.md", "`tools/audit/seat/merge_train.py batch` (tvofi, 2026-10-07), the only bypass:",
    lambda: "round 11 merges single pull requests through `merge_pr.sh`" in flat("dev/programme/RULINGS.md") and "gh pr merge" in rd("tools/audit/seat/merge_pr.sh"),
    "`merge_train.py batch` or `merge_pr.sh`:")

# --- docs/CONTRIBUTING.md


def _licence():
    return lit("tools/policy/policy_lint.mjs", r"function licenceProblems\(.*?holds no checkbox naming the licence")


def _codeql_light():
    """The production push grading, on a docs-only push: every CodeQL leg's decision."""
    sys.path[:0] = [p for p in ("tools/ci", "tools/pr") if p not in sys.path]
    import codeql_scope, prelude
    files = ["docs/setup.md"]
    event = "pull_request" if prelude.light(files) else "push"
    return all(codeql_scope.decide(leg, event, files)[0] == "skip" for leg in codeql_scope.LEGS)


add("contrib-body", "docs/CONTRIBUTING.md", "Each is content or `n/a: <reason>`, except `## Head`", _licence,
    "Each but `## Head` and `## Contribution licence` is content or `n/a: <reason>`")
add("contrib-codeql", "docs/CONTRIBUTING.md", "the push to `main` always runs the CodeQL analysis", _codeql_light,
    "the push to `main` runs the CodeQL analysis when it touches `custom_components/` or `.github/`")

# --- the plan record's present-tense sections
for _i, _c, _gone, _now in (
        ("plan-register", "The audit register stays `docs/audit-2026-09.md`;", "docs/audit-2026-09.md", "`dev/programme/register/audit-2026-09.md`"),
        ("plan-fixer", "**Fixer** (`tools/audit/briefs/fixer.md`)", "tools/audit/briefs/fixer.md", "**Fixer** (`dev/governance/roles/fixer.md`)"),
        ("plan-review", "per `tools/audit/briefs/fix-review.md`.", "tools/audit/briefs/fix-review.md", "per `dev/governance/roles/fix-review.md`."),
        ("plan-waveend", "`docs/audit-2026-09.md` status cells", "docs/audit-2026-09.md", "the register's status cells"),
        ("plan-handover", "corrects the record or leaves work owed | `docs/HANDOVER.md`", "docs/HANDOVER.md", "corrects the record | `dev/programme/HANDOVER.md`"),
        ("plan-standdown", "Durable state is already in `docs/HANDOVER.md`", "docs/HANDOVER.md", "Durable state is already in `dev/programme/HANDOVER.md`"),
        ("plan-wave4", "Wave 4 is `.claude/workflows/wave-4-groups.json`", ".claude/workflows/wave-4-groups.json", "Wave 4's roster is archived"),
        ("plan-row", "A pull request now writes its row as `docs/delivery/<N>.md`", "docs/delivery", "A row is `dev/programme/delivery/<N>.md`")):
    add(_i, PLAN, _c, lambda g=_gone: not Path(g).exists(), _now)
add("plan-budgetraise", PLAN, "it is not a fixer's, a reviewer's or a judge's call, so an agent that wants one stops and asks.",
    lambda: "an agent may approve a raise once no payment improving the architecture exists" in flat("CLAUDE.md"), "it needs the owner or a mandate in force.")
add("plan-stamp", PLAN, "drafted by **Sonnet 5** under orchestrator oversight", lambda: lit(".claude/workflows/web-stamp.js", r"model: 'opus'[^}]*label: 'stamp'"),
    "drafted by the model `web-stamp.js` names")


def _row771():
    row = {n: re.search(rf"^- \[#{n}\]\([^)]*\) — (.*)$", rd(PLAN), re.M).group(1) for n in (770, 771)}
    return row[770] == row[771]


add("plan-771", PLAN, "- [#771](https://github.com/tvofi/heatpump_optimizer/pull/771) — **row written before the merge**, and it is this pull request: **W5-G4, `coordinator.py` whole**",
    _row771, "- [#771](https://github.com/tvofi/heatpump_optimizer/pull/771) — **W5-G10, the legionella guard leaves the coordinator**")
add("plan-303", PLAN, "**#303 stays open on the residual of 4**", lambda: "**#303 CLOSED 2026-09-11: the census reads 0" in rd(PLAN), "**#303 closed, census 0**")


# --- controls: true claims of the same shapes
add("ctl-step", R + "designer.md", "as `fixer.md` step 8 asks of the fix", lambda: 8 not in steps(R + "fixer.md"), "", control=True)
add("ctl-path", R + "root-cause.md", "Read `.cursor/rules/defect-root-cause.mdc` first", lambda: not Path(".cursor/rules/defect-root-cause.mdc").exists(), "", control=True)
add("ctl-ua", D + "D5.md", "`heat_loss_kw_per_c` is (U+L)", lambda: ua(1.0)[0] != ua(1.0)[1], "", control=True)
