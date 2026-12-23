"""Group H, second pass: instrument cards' exit codes and numbers, dimension briefs, role cross-references, HANDOVER/rules names, dead paths."""
import ast, glob, json, os, re, subprocess, sys, tempfile
import yaml
from lib import claim, ROOT
for p in ("tools/audit/seat", "tests", "tools/pr"):
    sys.path.insert(0, str(ROOT / p))
import text_ledger
R = lambda f: (ROOT / f).read_text(errors="replace")
S = "tools/audit/seat/"
C = S + "instruments/"

def run(*argv, env=None, stdin=""):
    """rc of a refusal/usage path, state and temp confined to a throwaway directory inside the tree."""
    with tempfile.TemporaryDirectory(dir=ROOT) as d:
        e = {"PATH": os.environ["PATH"], "HOME": d, "TMPDIR": d, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(ROOT / "tests/hastub")}
        e.update({k: v.replace("@", d) for k, v in (env or {}).items()})
        r = subprocess.run([a.replace("@", d) for a in argv], cwd=ROOT, env=e, input=stdin, capture_output=True, text=True, timeout=30)
        return r.returncode
PY = sys.executable

# ---------- driven exit codes ----------
def rc_claim(card, quote, expect, name, fn):
    fn.__name__ = name
    claim(C + card, quote, expect, "driven: " + name)(fn)
rc_claim("beatd.py.md", "`held` is `beatd.lock`'s one reader", 1, "beatd_held_free", lambda: run(PY, S + "beatd.py", "held", "--state", "@"))
rc_claim("agy_wake.sh.md", "Requires `HPO_STATE_DIR`", (2, 1), "agy_wake", lambda: (run("bash", S + "agy_wake.sh"), run("bash", S + "agy_wake.sh", env={"HPO_STATE_DIR": "@"})))
rc_claim("hpo_exec.sh.md", "failing closed rc 2 when unset", 2, "hpo_exec", lambda: run("bash", S + "hpo_exec.sh", "--env-only"))
rc_claim("heartbeat.sh.md", "Refusal: unknown option, a non-numeric", (2, 2), "heartbeat", lambda: (run("bash", S + "heartbeat.sh", "--watch", "--max-age", "x"), run("bash", S + "heartbeat.sh", "--bogus")))
rc_claim("role_pack.py.md", "an unknown role exits 2", 2, "role_pack", lambda: run(PY, "tools/policy/role_pack.py", "nosuchrole"))
rc_claim("cloud_relay.sh.md", "(rc 0 held, 1 not, 2 malformed)", (1, 0, 2), "relay_held", lambda: _held())
def _held():
    with tempfile.TemporaryDirectory(dir=ROOT) as d:
        e = dict(os.environ, HPO_STATE_DIR=d, HOME=d)
        go = lambda: subprocess.run(["bash", S + "cloud_relay.sh", "held", "7"], cwd=ROOT, env=e, capture_output=True, text=True, timeout=30).returncode
        a = go()
        hold = os.path.join(d, "cloud-handoff-hold")
        open(hold, "w").write("7\n")
        b = go()
        open(hold, "w").write("x7\n")
        return a, b, go()
rc_claim("preflight.sh.md", "mechanical checks", 0, "preflight_empty", lambda: run("bash", "tools/pr/preflight.sh"))

# ---------- numbers ----------
def mod(n):
    import importlib
    return importlib.import_module(n)
def num(card, quote, expect, name, fn):
    fn.__name__ = name
    claim(C + card, quote, expect, "constant: " + name)(fn)
num("gh_read.py.md", "4 reads settling 5/15/45 s", (4, 5, 45), "gh_read", lambda: (mod("gh_read").READ_TRIES, mod("gh_read").READ_SLEEP_S, mod("gh_read").WAIT_CAP_S))
num("churn_guard.py.md", "from `max(created_at, now - 72 h)`", (72, 600, 6, 6), "churn", lambda: (mod("churn_guard").WINDOW_S // 3600, mod("churn_guard").PUSH_GAP_S, mod("churn_guard").REMIND_S // 3600, mod("churn_guard").LV_AGE_S // 3600))
num("sweep_gantt.py.md", "`LATE` (a group's finish moved over 6 h", (6.0, 2.0, 12.0), "gantt", lambda: (mod("sweep_gantt").GROUP_H, mod("sweep_gantt").CLOSURE_H, mod("sweep_gantt").LIVE_H))
num("open_driver.py.md", "a failed one retries after 30 min doubling to 2 h", (1800, 7200, 3, 2, 7200), "opendrv", lambda: (mod("open_driver").BACKOFF_S, mod("open_driver").BACKOFF_MAX_S, mod("open_driver").MAX_TRIES, mod("open_driver").DEFAULT_CAP, mod("open_driver").STARVE_S))
num("prune_refs.py.md", "a tip younger than 6 h", (6, 24), "prune", lambda: (mod("prune_refs").YOUNG_TIP_S // 3600, mod("prune_refs").YOUNG_DISPATCH_S // 3600))
num("bottleneck_check.py.md", "first-pass yield under 0.6 over 24 h", [(0.6, 5), (0.30, 3), (2.0, 3), 0.7, (0.30, 5)], "bottleneck",
    lambda: [(t := mod("bottleneck_check").THRESHOLDS)["yield"], t["skip-share"], t["merge-wait"], t["throughput"][0], t["block-class"]])
num("merge_train.py.md", "`--main-moved-tries` (default 3; 0 is the old stop)", 3, "movedtries", lambda: mod("merge_train").MAIN_MOVED_TRIES)
num("mutant_run.py.md", "at least 60 s, unless `--timeout`", (60.0, 0.5), "mutrun", lambda: (mod("mutant_run").TIMEOUT_FLOOR_S, mod("mutant_run").FORKCAP_POLL_S))
def beat(*names): 
    rows = json.loads(R(S + "beatd.jobs.json")); rows = rows.get("jobs", rows)
    by = {r["name"]: r for r in rows} if isinstance(rows, list) else rows
    return [by[n]["interval_s"] for n in names]
for _card, _q, _job, _v in (("churn_guard.py.md", "next 900 s pass", "churn", 900), ("bottleneck_check.py.md", "row runs it every 30 minutes", "bottleneck", 1800),
        ("sweep_gantt.py.md", "`gantt` row (`beat_jobs.py`) every 30 minutes", "gantt", 1800), ("verdict_audit.py.md", "row (`beat_jobs.py`) every 30 minutes", "verdict-audit", 1800),
        ("selftest_absorb.py.md", "by the beatd row `selftest-absorb` every 1800 s", "selftest-absorb", 1800), ("beat_jobs.py.md", "every 1800 s, `UNREADABLE` on failed", "pr-unowned", 1800)):
    num(_card, _q, [_v], "beat_" + _job.replace("-", "_") + "_" + _card[:4], lambda j=_job: beat(j))
def shdef(f, var): return int(re.search(r"\$\{" + var + r":-(\d+)\}", R(f)).group(1))
for _card, _q, _f, _var, _v in (("tick_loop.sh.md", "HPO_TICK_RELAY_WAIT", "tick_loop.sh", "HPO_TICK_RELAY_WAIT", 30), ("tick_loop.sh.md", "HPO_TICK_STALE_BOUND", "tick_loop.sh", "HPO_TICK_STALE_BOUND", 25),
        ("tick_loop.sh.md", "HPO_TICK_RELAY_GAP", "tick_loop.sh", "HPO_TICK_RELAY_GAP", 120), ("cloud_relay.sh.md", "HPO_RELAY_TRIES", "cloud_relay.sh", "HPO_RELAY_TRIES", 3),
        ("cloud_relay.sh.md", "HPO_PUSH_STUCK_SECS", "cloud_relay.sh", "HPO_PUSH_STUCK_SECS", 900), ("cloud_relay.sh.md", "HPO_RELAY_NORETURN_SECS", "cloud_relay.sh", "HPO_RELAY_NORETURN_SECS", 7200),
        ("cloud_relay.sh.md", "HPO_RELAY_NOBODY_SECS", "cloud_relay.sh", "HPO_RELAY_NOBODY_SECS", 3600), ("cloud_relay.sh.md", "HPO_RELAY_UPDATE_SLOTS", "cloud_relay.sh", "HPO_RELAY_UPDATE_SLOTS", 1),
        ("cloud_relay.sh.md", "HPO_RELAY_CONFIRM_TRIES", "cloud_relay.sh", "HPO_RELAY_CONFIRM_TRIES", 3), ("pr_args.sh.md", "PR_SELFTEST_SECONDS", "pr_args.sh", "PR_SELFTEST_SECONDS", 1200),
        ("shims_seat-gh.md", "HPO_GH_LOG_MAX", "shims/seat-gh", "HPO_GH_LOG_MAX", 1048576), ("beatd_shims_git.md", "HPO_GIT_RETRIES", "beatd_shims/git", "HPO_GIT_RETRIES", 2)):
    num(_card, _q, _v, "env_" + _var, lambda f=_f, v=_var: shdef(S + f, v))

# ---------- INSTRUMENTS.md headings ----------
@claim("tools/audit/seat/INSTRUMENTS.md", "## tools/audit/", [], "source tree")
def under_tools_audit():
    body = R(S + "INSTRUMENTS.md").split("\n## tools/audit/\n")[1].split("\n## tools/audit/seat/")[0]
    return [n for n, note in re.findall(r"(?m)^- \[`([\w.-]+)`( \(tools/\w+/\))?\]", body) if not note and not (ROOT / "tools/audit" / n).exists()]
@claim("tools/audit/seat/INSTRUMENTS.md", "Each linked line below indexes one instrument", [[], []], "source tree")
def index_complete():
    linked = set(re.findall(r"\(instruments/([\w.-]+\.md)\)", R(S + "INSTRUMENTS.md")))
    cards = {os.path.basename(f) for f in glob.glob(str(ROOT / C / "*.md"))}
    return [sorted(cards - linked), sorted(linked - cards)]

# ---------- dimension briefs and criteria ----------
D = "dev/governance/dimensions/"
@claim(D + "criteria/D10-criteria.md", "`manifest.json` already declares it", "platinum", "manifest.json:quality_scale")
def scale(): return json.loads(R("custom_components/heatpump_optimizer/manifest.json"))["quality_scale"]
@claim(D + "D9.md", "The two existing", 2, "optimizer.py source")
def sleeps(): return len(re.findall(r"\bsleep\(0\.002\)", R("custom_components/heatpump_optimizer/optimizer.py")))
@claim(D + "D7.md", "the terminal cost through `last_buffer_trajectory`", True, "package source")
def lbt(): return any(re.search(r"(self\.|\b)last_buffer_trajectory\s*(=|:)", open(f).read()) for f in glob.glob(str(ROOT / "custom_components/heatpump_optimizer/*.py")))
@claim(D + "D8.md", "`HeatpumpOptimizerSensorBase.__init_subclass__` scrubs", True, "heatpump_optimizer.sensor")
def sensorbase():
    from heatpump_optimizer import sensor
    return hasattr(sensor, "HeatpumpOptimizerSensorBase")
@claim(D + "criteria/D9-criteria.md", "optimisation interval the options flow accepts (10 min)", 10, "config_flow tuning field")
def interval_min(): return int(re.search(r"CONF_OPTIMIZATION_INTERVAL, DEFAULT_OPTIMIZATION_INTERVAL, _number\((\d+),", R("custom_components/heatpump_optimizer/config_flow.py")).group(1))
def enum(u, *a):
    r = subprocess.run([PY, "tools/audit/enumerate.py", u, *a], cwd=ROOT, env=dict(os.environ, PYTHONPATH="tests/hastub"), capture_output=True, text=True, timeout=40)
    return r.returncode == 0 and bool(r.stdout.strip())
for _f, _us in (("D0.md", ["d0-grid"]), ("D1.md", ["d1-lifecycle", "d1-stores", "d1-inputs", "d1-solve-state", "d1-excepts", "d1-parsers"]), ("D2.md", ["d2-identities"]),
                ("D8.md", ["d8-cells"]), ("D12.md", ["d12-cells"]), ("D16.md", ["d16-writes"]), ("D17.md", ["d17-features"])):
    fn = lambda us=_us: [enum(u) for u in us]; fn.__name__ = "enum_" + _f[:-3]
    claim(D + _f, [u if u != "d17-features" else "enumerate.py d17-features" for u in _us], [True] * len(_us), "tools/audit/enumerate.py")(fn)
@claim(D + "D0.md", "Two plants are there because round 10 drove neither", [True, True], "tools/audit/enumerate.py d0-grid")
def plants():
    o = subprocess.run([PY, "tools/audit/enumerate.py", "d0-grid"], cwd=ROOT, env=dict(os.environ, PYTHONPATH="tests/hastub"), capture_output=True, text=True, timeout=40).stdout
    return ["flow-setpoint-behind-valve" in o, "manual-valve-buffer" in o]

# ---------- dev/audit/README reuse table ----------
def golden():
    import golden as g
    return g
@claim("dev/audit/README.md", "5 topologies (`coord_minimal`", 5, "tests/golden.py:coordinator_scenarios")
def topologies(): return len(golden().coordinator_scenarios())
@claim("dev/audit/README.md", "The 51-combination sweep (`sweep_combinations()`)", 51, "tests/stress.py:sweep_combinations")
def sweep():
    r = subprocess.run([PY, "-c", "import sys;sys.path.insert(0,'tests');import stress;print(len(stress.sweep_combinations()))"], cwd=ROOT,
                       env=dict(os.environ, PYTHONPATH="tests/hastub:custom_components"), capture_output=True, text=True, timeout=40)
    return int(r.stdout.split()[-1])
@claim("dev/audit/README.md", "price profiles `winter_typical`", True, "tests/profiles.py")
def profs():
    import profiles, datetime
    t = datetime.datetime(2026, 1, 15)
    for p in "winter_typical winter_extreme summer_typical summer_negative shoulder winter_narrow winter_moderate flat".split(): profiles.prices(p, t)
    for w in "winter_cold winter_mild summer_warm summer_cool shoulder".split(): profiles.weather(w, t)
    return True
@claim("dev/audit/README.md", "the DOM stub returns a constant 900×400 rectangle", True, "tests/dom_stub.mjs")
def rect(): return "return {width:900,height:400" in R("tests/dom_stub.mjs")
@claim("dev/audit/README.md", "have `__main__` guards", ([1] * 7, [0] * 5), "tests/*.py")
def guards():
    g = lambda f: int(any(isinstance(n, ast.If) and "__name__" in ast.dump(n.test) for n in ast.parse(R(f"tests/{f}.py")).body))
    return [g(f) for f in "golden env_drift closure frontend manual_plan stress structure".split()], [g(f) for f in "entities features rolling backtest optimality".split()]

# ---------- generated: every `file:symbol` citation is defined in that file ----------
SKIP = {"d5d8c4a"}
def spans(f): return [" ".join(x.split()) for x in re.findall(r"`([^`]+)`", re.sub(r"```.*?```", "", R(f), flags=re.S))]
FILES = ["tests/README.md", "docs/CONTRIBUTING.md", "SECURITY.md", "dev/README.md", "tools/pr/README.md", "CLAUDE.md", "AGENTS.md", ".claude/skills/steward/SKILL.md",
         ".claude/workflows/web-fragments.md", ".github/PULL_REQUEST_TEMPLATE.md", "dev/audit/README.md", "dev/programme/HANDOVER.md", "tools/audit/seat/INSTRUMENTS.md"]
for g in "dev/governance/rules/*.md dev/governance/dimensions/*.md dev/governance/dimensions/criteria/*.md dev/governance/roles/*.md tools/audit/seat/instruments/*.md".split():
    FILES += sorted(os.path.relpath(f, ROOT) for f in glob.glob(str(ROOT / g)))
BASE = {}
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in ("node_modules", "__pycache__", "_box")]
    for f in fn: BASE.setdefault(f, []).append(os.path.relpath(os.path.join(dp, f), ROOT))
def units(f): return [" ".join(t.split()) for _, _, k, t in text_ledger.enumerate_units(str(ROOT), [f], "D6")]
SYM = re.compile(r"([\w./-]+\.(?:py|mjs)):([A-Za-z_]\w*)")
def defined(path, sym):
    hits = [path] if (ROOT / path).is_file() else [x for x in BASE.get(os.path.basename(path), []) if x.endswith(path)]
    return any(re.search(r"(?m)(\b(def|class|function|const|let)\s+%s\b|^\s*(export\s+)?%s\s*[:=]|\b%s\s*\(.*\)\s*\{)" % (sym, sym, sym), R(h)) for h in hits)
# Exceptions, each read: not a path in this tree on purpose.
HISTORIC = {"tools/audit/round1", "round2/HARNESSES.md", "dev/programme/carries/carry-201.json", "docs/handovers", "k/SKILL.md", "rules/AGENTS.md",
            "beatd/launch.json", "ev/HEAD.txt", "ev/head.txt", "DIR/plan/index.html", "devices/fisher_water_heatpump.yaml", "models/000004k4z6.py"}
PREFIX = ("tools", "tests", "dev", "docs", "custom_components", ".claude", ".github", ".cursor", "blueprints")
def paths_in(f):
    out = []
    for s in spans(f):
        for w in s.split(" "):
            w = w.lstrip("(\"'").rstrip(".,;:()\"'/")
            w = re.sub(r":\d+(-\d+)?$", "", w)
            if re.search(r"[<>*{}$~…|=\[\]:]", w) or w.startswith(("/", "-", "http", "S/", "state/")) or ".." in w: continue
            if "/" in w and w.split("/")[0] in PREFIX or "/" in w and re.search(r"\.(py|sh|mjs|js|json|md|yml|yaml)$", w):
                out.append(w)
    return list(dict.fromkeys(out))
def resolves(p, f):
    return p in HISTORIC or any((ROOT / b / p).exists() for b in ("", os.path.dirname(f), "tools/audit", "dev")) or any(x.endswith("/" + p) for x in BASE.get(os.path.basename(p), []))
for f in FILES:
    pi = paths_in(f)
    si = [m for x in spans(f) for m in SYM.finditer(x) if m.group(1) != "d5d8c4a"]
    for kind, items, bad in (("path", pi, sorted(p for p in pi if not resolves(p, f))),
                             ("sym", [m.group(0) for m in si], sorted({m.group(0) for m in si if not defined(m.group(1), m.group(2))}))):
        if not items: continue
        u = units(f)
        badu = [x for x in u if any(i in x for i in bad)]
        good = [x for x in u if x not in badu and any(i in x for i in items)]
        nm = kind + "_" + re.sub(r"\W", "_", f)
        for suffix, q, keys in (("_ok", good, [i for i in items if i not in bad]), ("_bad", badu, bad)):
            if not q: continue
            if kind == "path":
                fn = lambda f=f, k=keys: sorted(p for p in k if not resolves(p, f))
            else:
                fn = lambda k=keys: sorted({s for s in k if not defined(*s.split(":", 1))})
            fn.__name__ = nm + suffix
            claim(f, q, [], kind + "s resolve in the tree")(fn)

# ---------- generated: "<file>.md section N / step N" resolves ----------
IDX = {os.path.basename(p): p for p in [os.path.relpath(x, ROOT) for x in glob.glob(str(ROOT / "dev/governance/**/*.md"), recursive=True)] + ["CLAUDE.md", "dev/audit/README.md"]}
REF = re.compile(r"`?([\w-]+\.(?:md|mdc))`?(?:'s)?,? (sections?|steps?) (\d+[a-z]?)(?:(?:[-–]| and |, )(\d+[a-z]?))?")
def bad_refs(f):
    out = []
    for m in REF.finditer(" ".join(R(f).split())):
        name = m.group(1).replace(".mdc", ".md")
        if name not in IDX: continue
        t = R(IDX[name])
        for n in [x for x in m.groups()[2:] if x]:
            pat = r"(?m)^#{1,4} %s[.:\s]" % n if m.group(2).startswith("section") else r"(?m)(^\s{0,3}%s[.)]\s|^#{1,4} .*[Ss]tep %s\b)" % (n, n)
            if not re.search(pat, t): out.append(f"{name} {m.group(2)} {n}")
    return out
for f in FILES:
    q = [x for x in units(f) if REF.search(x)]
    if q:
        fn = lambda f=f: bad_refs(f); fn.__name__ = "ref_" + re.sub(r"\W", "_", f)
        claim(f, q, [], "cross-references")(fn)

# ---------- rules ----------
@claim("dev/governance/rules/brief-citations.md", "which `brief_lint.mjs --repin` rewrites", True, "tools/policy/brief_lint.mjs")
def repin(): return "--repin" in R("tools/policy/brief_lint.mjs")
@claim("dev/governance/rules/claim-files.md", "routes both to the", True, ".gitattributes")
def attrs(): return all(re.search(r"(?m)^tests/golden/%s\s.*merge=claimnotes" % f, R(".gitattributes")) for f in ("claimed_drift.txt", "card_claimed_drift.txt"))
@claim("dev/governance/rules/ratchet-budgets.md", "The five aggregate caps", 5, "policy_budgets.json")
def five():
    d = json.loads(R("dev/governance/config/policy_budgets.json"))
    return sum(k in d for k in ("always_loaded_tokens", "corpus_tokens")) + len(d["roles"])
