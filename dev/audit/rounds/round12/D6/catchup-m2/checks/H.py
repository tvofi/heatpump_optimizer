"""Group H: governance and development text against the repository's own tools, tests and CI."""
import ast, glob, json, os, re, subprocess, sys, tempfile
import yaml
from lib import claim, ROOT
for p in ("tools/ci", "tools/pr", "tests", "tools/audit/seat", "tools/policy"):
    sys.path.insert(0, str(ROOT / p))
import text_ledger

R = lambda f: (ROOT / f).read_text(errors="replace")
def sh(*a):
    r = subprocess.run(a, cwd=ROOT, capture_output=True, text=True, timeout=60)
    return r.returncode, r.stdout + r.stderr
def wf(n): return yaml.safe_load(R(f".github/workflows/{n}.yml"))
def on(n): return wf(n)[True]

# ---------- scoped gate ----------
def selected(*files):
    with tempfile.TemporaryDirectory(dir=ROOT) as d:
        sh(sys.executable, "tests/closure.py", "select", "--files", *files, "--workdir", d)
        return sorted(os.path.basename(x) for x in open(d + "/scope.run").read().split())

CC = "custom_components/heatpump_optimizer/"
@claim("tests/README.md", "| a change to `RELEASE_NOTES.md` | 1 —", 1, "tests/closure.py:select")
def row_notes(): return len(selected("RELEASE_NOTES.md"))
@claim("tests/README.md", "| a change to `tests/card.mjs` | 3 —", 3, "tests/closure.py:select")
def row_cardmjs(): return len(selected("tests/card.mjs"))
@claim("tests/README.md", "| a change to the card's JavaScript | 5 —", 5, "tests/closure.py:select")
def row_cardjs(): return len(selected(CC + "www/heatpump-optimizer-card.js"))
@claim("tests/README.md", "| a config-flow change", 4, "tests/closure.py:select")
def row_flow(): return len(selected(*[CC + x for x in ("config_flow.py", "strings.json", "translations/en.json", "translations/sv.json")]))
@claim("tests/README.md", "14 — everything but `frontend.py` and `open_meteo.py`", (14, ["frontend.py", "open_meteo.py"]), "tests/closure.py:select")
def row_opt():
    got = selected(CC + "optimizer.py")
    every = json.loads(R("tests/closures.json"))["closures"]
    return len(got), sorted(os.path.basename(k) for k in every if os.path.basename(k) not in got)
@claim("tests/README.md", "genuinely needs `card.mjs`, `plan_view.py` and `frontend.py`", True, "tests/closure.py:select")
def card_needs_frontend(): return "frontend.py" in selected(CC + "www/heatpump-optimizer-card.js")
@claim("tests/README.md", "A card-only change costs 430 s and not five, because `features.py` and `entities.py`", (True, True, False), "tests/closure.py:select")
def card_why():
    s = selected(CC + "www/heatpump-optimizer-card.js")
    return "features.py" in s, "entities.py" in s, "frontend.py" in s

# ---------- prelude / CI ----------
def prelude_out(event, ev, rng=None):
    import prelude
    ctx = prelude.context(event, ev, {"GITHUB_SHA": "H", "GITHUB_REF": "refs/heads/main", "GITHUB_REPOSITORY": "o/r", "GITHUB_RUN_ID": "50"})
    return prelude.outputs(ctx, None, lambda p, q=None: (200, {}, {"workflow_runs": []}),
                           push_range=lambda c, g: rng, selftests=lambda c: "none")[0]
@claim("tests/README.md", "On **pull requests only**, the gate runs just the scripts", ["pull_request"], "tools/ci/prelude.py:outputs")
def scoped_events():
    got = []
    if prelude_out("pull_request", {"action": "opened", "pull_request": {"number": 1, "base": {"ref": "main", "sha": "B"}}})["scope"] == "auto": got.append("pull_request")
    if prelude_out("merge_group", {"merge_group": {"head_sha": "H", "base_ref": "refs/heads/main", "head_ref": "x"}})["scope"] == "auto": got.append("merge_group")
    if prelude_out("push", {"before": "B"}, ("B", ["docs/usage.md"]))["scope"] == "auto": got.append("light push")
    return got
@claim("docs/CONTRIBUTING.md", "Once merged, the push to `main` always runs the CodeQL analysis", True, "tools/ci/prelude.py:outputs")
def codeql_push():
    legs = json.loads(prelude_out("push", {"before": "B"}, ("B", ["docs/usage.md"]))["legs"])
    return all(v == "analyze" for v in legs.values())
@claim("docs/CONTRIBUTING.md", "runs every lane in full when it touches the product", ["full"] * 5, "tools/ci/prelude.py:outputs")
def push_full(): return [prelude_out("push", {"before": "B"}, ("B", [f]))["scope"] for f in (CC + "const.py", "README.md", "hacs.json", "LICENSE", ".github/CODEOWNERS")]
@claim("docs/CONTRIBUTING.md", "skips the CodeQL analysis for a diff touching neither", ("skip", "analyze"), "tools/pr/codeql_scope.py:decide")
def codeql_pr():
    import codeql_scope as c
    return c.decide("python", "pull_request", ["docs/a.md"])[0], c.decide("python", "pull_request", [CC + "const.py"])[0]
@claim("tests/README.md", "is run by its own `tests / browser` job", False, "tools/ci/prelude.py:stand_down")
def browser_never_scoped():
    # the sentence: on every push and pull request, never scoped. Delivered: is it ever stood down?
    import prelude
    return "browser" in prelude.stand_down(["docs/usage.md"], False)

# ---------- goldens, sweep, validate ----------
@claim("tests/README.md", "it pins 55 fixtures (49 plan scenarios, 5 coordinator captures and the config-flow schema)", (55, 49, 5), "tests/golden.py:SCENARIOS")
def golden_counts():
    import golden
    js = [os.path.basename(f) for f in glob.glob(str(ROOT / "tests/golden/*.json"))]
    return len(js), len(golden.SCENARIOS), len([f for f in js if f.startswith("coord_")])
@claim("tests/README.md", "# 54 combinations, 17 edge cases, economics", (54, 17), "tests/stress.py:sweep_combinations")
def stress_counts():
    code = "import sys;sys.path.insert(0,'tests');import stress;print(len(stress.sweep_combinations()))"
    n = int(sh(sys.executable, "-c", code)[1].split()[-1])
    for node in ast.walk(ast.parse(R("tests/stress.py"))):
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "edges" and isinstance(node.value, ast.Dict):
            return n, len(node.value.keys)
@claim("tests/README.md", "# 22 seasonal scenarios, asserts invariants", 22, "tests/validate.py")
def validate_count(): return len(re.findall(r"(?m)^run\(", R("tests/validate.py")))
@claim("tests/README.md", "`profiles.py` holds Nord Pool SE3 price curves", True, "tests/profiles.py")
def profiles(): return all(s in R("tests/profiles.py") for s in ("winter", "summer", "shoulder"))

# ---------- leases ----------
def lease(s):
    with tempfile.NamedTemporaryFile("w", dir=ROOT) as f:
        f.write(s); f.flush()
        return sh(sys.executable, "tests/gate_lock.py", "needs-lease", f.name)[1].strip()
@claim(".claude/workflows/web-fragments.md", "so every other script runs unleased", ["none", "none"], "tests/gate_lock.py:needs_lease")
def others_unleased(): return [lease("tests/harness_headers.py"), lease("tests/features.py")]
@claim("dev/governance/roles/orchestrator.md", "Take it only when `MODE: FULL` or `scope.run` names `tests/stress.py`", "none", "tests/gate_lock.py:needs_lease")
def orch_lease(): return lease("tests/harness_headers.py")
@claim("dev/governance/rules/gate-scoping.md", "`slot`, one of `$HPO_HEAVY_SLOTS` (four)", (4, 69, 1800, 75, 76), "tests/gate_lock.py")
def lock_consts():
    import gate_lock as g
    return g.HEAVY_SLOTS, g.SLOT_MIN_SECONDS, g.LEASE_SECONDS, g.RENEW_REFUSED_RC, g.WAIT_BOUND_RC
@claim("tests/README.md", "python3 tests/gate_lock.py take --label <your-label>", [0] * 4, "tests/gate_lock.py --help")
def lock_cmds(): return [sh(sys.executable, "tests/gate_lock.py", c, "--help")[0] for c in ("take", "renew", "release", "status")]
@claim("dev/governance/rules/comment-readback.md", "`post` and `patch` write, then fetch the comment", [0] * 3, "tools/pr/gh_comment.py --help")
def ghc(): return [sh(sys.executable, "tools/pr/gh_comment.py", c, "--help")[0] for c in ("post", "patch", "verify")]

# ---------- contributing paths ----------
@claim("docs/CONTRIBUTING.md", ["| `custom_components/`, `blueprints/`, `README.md`", "| Other files under `tests/` and `docs/`", "| Everything else: `.github/`"],
       "FFFFF|OOOOO|RRRRRRRRRRRR", "tools/pr/outside.py:Rules.classify")
def contrib_paths():
    import outside
    r = outside.Rules("x", codeowners=R(".github/CODEOWNERS"))
    g = lambda *p: "".join(r.classify(x, 7) for x in p)
    return "|".join((g(CC + "const.py", "blueprints/a.yaml", "README.md", "dev/programme/delivery/7.md", "docs/usage.md"),
        g("tests/features.py", "tests/entities.py", "docs/index.html", "docs/site/a.js", "docs/img/x.py"),
        g(".github/a.yml", "tools/a.py", ".claude/a", ".cursor/a", "tests/README.md", "x_budgets.json", "tests/closures.json", "tests/golden/a.json",
          "tests/mutation_ledger/a", "tests/run.sh", "hacs.json", "newdir/a")))
@claim("docs/CONTRIBUTING.md", "Letters, digits, dot, underscore, dash and slash only", [True, True, False, False], "tools/pr/outside.py:HEAD_REF")
def head_ref():
    import outside
    return [bool(outside.HEAD_REF.fullmatch(s)) for s in ("fix/issue-12", "a" * 100, "a" * 101, "-x")]

# ---------- dev/ pages ----------
@claim("dev/README.md", "`ci.yml` carries three more jobs: `cancel-superseded`", ["cancel-superseded", "refresh", "sweep-self"], ".github/workflows/ci.yml:jobs")
def extra_jobs():
    drawn = {"prelude", "tests", "codeql", "governance", "hassfest", "validate", "kernel-points", "arch-score", "budget-raise-gate", "pr-contract", "gate"}
    return sorted(set(wf("ci")["jobs"]) - drawn)
@claim("dev/README.md", "start on a `v*` tag or a manual dispatch", [["v*"], ["v*"]], "release.yml, pages.yml:on")
def tags(): return [on(n)["push"]["tags"] for n in ("release", "pages")]
@claim("dev/README.md", "touches one of its three path filters", 3, "dependency-graph.yml:on")
def dep(): return len(on("dependency-graph")["push"]["paths"])
@claim("dev/README.md", "calls the two Home Assistant validators", ["hassfest", "validate"], "marketplace.yml:jobs")
def market(): return sorted(wf("marketplace")["jobs"])
@claim("dev/README.md", "events, opened and closed: `reviewer-fire`", sorted("reviewer-fire verdict-unposted approve-held-runs dispatch train-stop postmerge-owed".split()), "tools/audit/seat/ledger.py:KINDS")
def kinds():
    import ledger
    return sorted(k for k, v in ledger.KINDS.items() if v == "event")
@claim("dev/audit/README.md", "the stateless seat instruments; each carries --self-test", [], "tools/audit/seat/*.py,*.sh")
def all_selftest():
    return sorted(os.path.basename(f) for f in glob.glob(str(ROOT / "tools/audit/seat/*.[ps][yh]")) if "self-test" not in open(f, errors="replace").read()
                  and "selftest" not in open(f, errors="replace").read())
@claim(".claude/workflows/web-fragments.md", "so the four `web-*.js` scripts each carry a copy", 4, ".claude/workflows")
def webjs(): return len(glob.glob(str(ROOT / ".claude/workflows/web-*.js")))
@claim("dev/governance/roles/fixer.md", "`docs/decisions/0011-app-authored-identity.md`", True, "source tree")
def path11(): return (ROOT / "docs/decisions/0011-app-authored-identity.md").is_file()
@claim("dev/governance/roles/orchestrator.md", "docs/decisions/0010-merge-commits-on-main.md", True, "source tree")
def path10(): return (ROOT / "docs/decisions/0010-merge-commits-on-main.md").is_file()
@claim("dev/governance/roles/fixer.md", "the first 40 mutants of added `.py` lines", "40", "tools/pr/prepr.sh:MUTANT_MAX")
def mutmax(): return re.search(r'--max-mutants "\$\{MUTANT_MAX:-(\d+)\}"', R("tools/pr/prepr.sh")).group(1)
@claim("dev/governance/rules/ci-autofix.md", "`closures-autofix` goes red on `skip-failed-recording`", True, "tests/closure.py:autofix_repair_failed")
def autofix_red():
    import closure
    return all(closure.autofix_repair_failed("closures-autofix", s) for s in "skip-failed-recording skip-merge-failed skip-still-fails skip-unchanged skip-classifier-disagrees skip-manual-repair-owed".split()) \
        and not any(closure.autofix_repair_failed("closures-autofix", s) for s in "changed skip-clean skip-not-under-scoped".split())
@claim("dev/governance/rules/ci-autofix.md", "Those subjects are loop guards", True, ".github/workflows/tests.yml")
def subjects():
    t = R(".github/workflows/tests.yml") + R("tests/closure.py") + R("tests/env_drift.py") + R("tests/mutation_table.py")
    return all(s in t for s in ("ci: re-record closures", "ci: drop inherited claims", "ci: pin killed mutants"))

# ---------- cited names in the dimension briefs ----------
def enum_ok(u): return sh(sys.executable, "tools/audit/enumerate.py", u)[0] == 0
@claim("dev/governance/dimensions/D9.md", ["tools/audit/enumerate.py d9-solves", "enumerate.py d9-collections", "enumerate.py d9-attributes"], [True] * 3, "tools/audit/enumerate.py")
def d9enum(): return [enum_ok(u) for u in ("d9-solves", "d9-collections", "d9-attributes")]
@claim("dev/governance/dimensions/D15.md", "tools/audit/enumerate.py d15-installs", True, "tools/audit/enumerate.py")
def d15enum(): return enum_ok("d15-installs")
@claim("dev/governance/dimensions/D15.md", "against `store.DOMAINS`", (True, True), "heatpump_optimizer.store")
def d15store():
    from heatpump_optimizer import store
    return hasattr(store, "DOMAINS"), hasattr(store, "_sanitize")

# ---------- class check: every flag an instrument card names is accepted by a script it names ----------
SCRIPTS = {}
for base in ("tools", "tests", "dev/audit/harnesses", ".claude"):
    for dp, _, fn in os.walk(ROOT / base):
        for f in fn:
            if f.endswith((".py", ".sh", ".mjs", ".js")): SCRIPTS.setdefault(f, os.path.join(dp, f))
def card_check(card):
    body = R(card); name = os.path.basename(card)[:-3]
    named = {name} | {os.path.basename(x) for x in re.findall(r"[\w./-]+\.(?:py|sh|mjs|js)\b", body)}
    src = "".join(open(SCRIPTS[n], errors="replace").read() for n in named if n in SCRIPTS)
    if name.startswith("shims_") or name.startswith("beatd_shims"):
        src += "".join(open(f, errors="replace").read() for d in ("shims", "beatd_shims") for f in glob.glob(str(ROOT / "tools/audit/seat" / d / "*")) if os.path.isfile(f))
    return sorted(f for f in set(re.findall(r"(?<![\w-])--[a-z][a-z0-9-]*[a-z0-9]", body)) if f not in src)
for _c in sorted(glob.glob(str(ROOT / "tools/audit/seat/instruments/*.md"))):
    rel = os.path.relpath(_c, ROOT)
    units = [" ".join(t.split()) for _, _, k, t in text_ledger.enumerate_units(str(ROOT), [rel], "D6")]
    flagged = [u for u in units if re.search(r"(?<![\w-])--[a-z]", u)]
    if not flagged: continue
    fn = (lambda c=rel: card_check(c))
    fn.__name__ = "card_" + re.sub(r"\W", "_", os.path.basename(rel)[:-3])
    claim(rel, flagged, [], "flags of " + os.path.basename(rel)[:-3])(fn)
