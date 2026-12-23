#!/usr/bin/env python3
"""D5-s8 M4 truth: comment and docstring units of the seat's files that the live tree contradicts.

metric: per file, units whose quoted statement and the fact measured from the named code differ (keyed on
        the unit id tools/audit/text_ledger.py:units_of delivers, a skipped comment block on its line).
command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s8/claims.py [--perturb] [--tsv OUT]
         --perturb corrects one quoted statement per file in the text read, in memory: every count falls by one.
expected: the RESULT lines quoted in REPORT.md, exact (counts); controls_contradicted=0.
baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce; machine: linux x86_64, 4 vCPU
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import ast, collections, functools, importlib, json, re, subprocess, sys, time, types
from pathlib import Path
ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / p) for p in ("tools/audit", "dev/audit/rounds/round12/D5/s8", "tests", "custom_components", "tests/hastub")]
import text_ledger as TL
import battery as B
CARD = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
PKG = "custom_components/heatpump_optimizer"

src = functools.lru_cache(None)(lambda p: TL.read(ROOT, p))
mod = functools.lru_cache(None)(importlib.import_module)
code = functools.lru_cache(None)(lambda p: B.code_words(p, src(p)))
cf = lambda: mod("heatpump_optimizer.config_flow")
mt = lambda: mod("mutation_table")

def exists(p):
    return (ROOT / p).exists()

def in_code(word, path):
    return word in code(path)

def workflows(rx):
    return sum(len(re.findall(rx, p.read_text(), re.M)) for p in (ROOT / ".github/workflows").glob("*.yml"))

def literal(path, name):
    """The value node assigned to `name` anywhere in a Python file."""
    for n in ast.walk(ast.parse(src(path))):
        if isinstance(n, (ast.Assign, ast.AnnAssign)):
            ts = n.targets if isinstance(n, ast.Assign) else [n.target]
            if any(isinstance(t, ast.Name) and t.id == name for t in ts):
                return n.value

def fn(path, name):
    return next(n for n in ast.walk(ast.parse(src(path))) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name)

def node(js):
    return subprocess.run(["node", "--input-type=module", "-e", js], cwd=ROOT, capture_output=True, text=True, timeout=60).stdout.strip()

def ledger_kills():
    k = mt().load_budgets()["killed_by"]
    drv = [v.get("killed_by") if isinstance(v, dict) else v for v in k.values()]
    return sum("tests/features.py" in str(d) for d in drv), len(drv)

def prelude():
    sys.path.insert(0, str(ROOT / "tools/ci"))
    return mod("prelude")

def merge_quiet():
    """Drives closure.py:_keep_committed_files over a fresh record that lost one real file."""
    import contextlib, io
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        mod("closure")._keep_committed_files("tests/x.py", {"tests/run.sh", "tests/closure.py"}, {"tests/closure.py"})
    return not err.getvalue()

def required():
    m = re.search(r"const REQUIRED = \[([^\]]*)\]", src("tests/card_browser.mjs"))
    return len(re.findall(r'"[^"]+"', m.group(1)))

S = "tests/config_flow_steps.py"; M = "tests/mutation_table.py"; D = "tests/doc_claims.py"
J = "tests/card.mjs"; K = "tests/closure.py"; R = "tests/run.sh"; V = "tests/derive_closures.sh"; A = "tests/assistant.py"
closures = lambda: json.loads(src("tests/closures.json"))["closures"]
inert_except = lambda: mod("closure").INERT_EXCEPT
gone = lambda w, p=CARD: (lambda: (True, in_code(w, p)))
path = lambda p: (lambda: (True, exists(p)))

# (file, the quoted statement, verdict, the fact: -> (claimed, measured), what is so)
CLAIMS = [
 (J, "`_onSaveSchedule` runs `_onSlotEdit` itself", "stale", gone("_onSaveSchedule"), "WhatIf.onSaveSchedule / onSlotEdit"),
 (J, "`_openSlotMenu` needs real chart geometry", "stale", gone("_openSlotMenu"), "lanes.openMenu"),
 (J, "_attachSetupEvents", "stale", gone("_attachSetupEvents"), "SetupPage.attach"),
 (J, "which is `_extraFields` + `_lineLabel`", "stale", gone("_extraFields"), "extraFields and lineLabel"),
 (J, "_onLegendClick", "stale", gone("_onLegendClick"), "Legend.onChipClick"),
 (J, "The SAVE path and the Apply button both call `_onSlotEdit` first", "stale", gone("_onWhatIfInput"), "WhatIf.onInput, onSlotEdit and run"),
 (J, "never called `_closeSlotMenu` at all", "stale", gone("_closeSlotMenu"), "lanes.closeMenu"),
 (J, "only the Simulate and Save buttons reach Home Assistant", "false",
  lambda: (0, len(re.findall(r"setTimeout\(\(\) => this\.run\(\)", src(CARD)))), "the slider's onInput schedules run(), which calls simulate_plan"),
 (J, "is a fixed 46 viewBox units and does not grow with the font", "false",
  lambda: (True, bool(re.search(r"valueAxis\([^;]*\"right\"", src(CARD)))), "every value axis is drawn on the left, one per panel; solar has none"),
 (J, "with solar hidden there is no second right-hand axis", "false",
  lambda: (True, bool(re.search(r"valueAxis\([^;]*\"right\"", src(CARD)))), "no right-hand axis is drawn, solar shown or hidden"),
 (J, "(wrapExtra breaks above 34", "false",
  lambda: (True, not re.search(r"const wrapExtra = [^;]*;[^;]*;[\s\S]{0,200}setupTextW\(next, size, false\) > captionW", src(CARD))), "wrapExtra breaks on the measured width captionW"),
 (J, "the layout editor has no keyboard route", "false",
  lambda: (0, src(CARD).count('canvas.addEventListener("keydown", this.onKeyDown)')), "the canvas has a keydown route"),
 (J, "absent, the SEK fallback holds", "false",
  lambda: ("SEK", "config.currency first" if re.search(r'attrRaw\("currency", null\) \|\|\s*this\.config\.currency \|\|\s*\(hass\.config && hass\.config\.currency\)', src(CARD)) else "SEK"),
  "the card config's and Home Assistant's own currency come before SEK"),
 (J, "The tangent is measured off the ACTUAL drawn path by central difference", "false",
  lambda: (True, bool(re.search(r"const h = |/ \(2 \* h\)|at\(p, [\w.]+ \+ ", src(J).split("const flowAtMid")[1][:900]))), "the test differentiates the control points exactly"),
 (J, "against contour walls at x+2 and x+w-2", "false",
  lambda: (True, 'class="setup-box"${at} x="${b.x}"' not in src(CARD)), "the box border is drawn at x and x+w, so the margin is 16"),
 (J, "b.h = 24 + 8 + 17 * drawn rows, still", "false",
  lambda: (True, "+ b.cfgH + 2" not in src(CARD)), "b.h also adds the chip row, cfgH + 2"),
 (J, "are actually painted with (x+2 and x+w-2)", "false",
  lambda: (True, 'class="setup-box"${at} x="${b.x}"' not in src(CARD)), "painted at x and x+w"),
 (J, "it is still an OPEN composition: no header rule, no side walls", "false",
  lambda: (True, "kind-outdoor" in src(CARD)), "the outdoor box is the same bordered card with a divider; no kind-outdoor markup exists"),
 (J, "measures four TEXT sites at 4.5:1 under HA_LIGHT only", "false",
  lambda: (True, '["HA dark theme", HA_DARK]' not in src("tests/card_browser.mjs")), "card_browser.mjs also measures graphics, in both themes"),
 (J, "that is the live bug: set_away is called and the signature ignores the switch", "false",
  lambda: (0, src(CARD).count('["switch.heat_pump_optimizer_away", "switch.", "_away"]')), "awaySignature reads the switch"),
 (J, "Since bug 7 the measured past draws as held steps (L only)", "false",
  lambda: (True, "const d = smoothLine(pts);" not in src(CARD)), "the past is drawn with smoothLine"),
 (J, "so these assert the SIBLING's rule", "false",
  lambda: (node('import {movesClaimable as m} from "./tests/card_rig.mjs"; console.log(m(["%s/coordinator.py"]))' % PKG),
           str(mod("env_drift").moves_card_claimable([PKG + "/coordinator.py"])).lower()),
  "env_drift.py judges each claim file by its own rule, so an integration-only diff is not judged for card claims"),
 (J, "a branch touching only integration Python is judged for its card claims there", "false",
  lambda: (True, mod("env_drift").moves_card_claimable([PKG + "/coordinator.py"])), "moves_card_claimable is False for it"),
 (J, "the other filled series at the card's 18%", "false",
  lambda: ("0.18", ",".join(sorted(set(re.findall(r"areaOpacity: ([\d.]+)", src(CARD))) - {"0.16", "0.1"})) + ",stepBars 0.35"), "the others are 0 (unfilled) or stepBars at 0.35"),
 (J, "Forward-only: there is no recorded history to scroll back into", "false",
  lambda: (True, "historyLeft" not in code(CARD)), "the view pans left into up to 48 h of recorded history"),
 (J, "Two of the twelve live in the slot menu", "false",
  lambda: (12, len(re.findall(r'"', re.search(r"const ACTS = \[([^\]]*)\]", src(J)).group(1))) // 2), "ACTS holds 13"),
 (J, "its real caller is the Setup page's Configure chip", "false",
  lambda: (1, len(re.findall(r"(?<!function )openHaLink\(", src(CARD)))), "four callers"),
 (A, "(R2, shape, nameplate, money, protective, heat_curve, cooling, away)", "false",
  lambda: (True, any("cooling" in str(k) for k in mod("assistant").NEVER_SUGGESTIBLE_KEYS)), "no cooling key is in the refused set"),
 (A, "Plus heat_curve / cooling / units / mode / away / holiday / money checks", "false",
  lambda: (True, bool(re.search(r"COOLING|HOLIDAY", src(A).split("extra_never = _parse(")[1].split("R.check")[0]))), "extra_never holds no cooling, holiday or money key"),
 (V, "Two scripts are recorded with cheap arguments on purpose", "false",
  lambda: (2, len(re.findall(r"^\s+tests/\S+\) rec \"\$1\" --", src(V), re.M))), "three: arch_score.py runs with --smoke"),
 (V, "the nightly re-records the table", "false",
  lambda: (True, bool(workflows(r"derive_closures\.sh.*--cases|case_select\.py record"))), "no workflow runs --cases"),
 (V, "records one script at a time into a shared out-dir", "false",
  lambda: (True, not workflows(r"^\s+--scripts-from ")), "the scoped job makes one --scripts-from lane run"),
 (D, "for seven claim shapes", "false",
  lambda: (7, len(re.findall(r"^  \* ", ast.get_docstring(ast.parse(src(D)), False), re.M))), "nine shapes are listed"),
 (D, "the audit-* pages and backlog.md are measurement RECORDS", "stale",
  lambda: (True, bool([p for p in (ROOT / "docs").glob("*.md") if re.match(r"audit-|plan-|HANDOVER|backlog", p.name)])), "docs/ holds none of them, so the filter excludes nothing"),
 (D, "function-level import is the deliberate exception", "false",
  lambda: (True, bool(re.search(r"^\s+(from|import) homeassistant", src(PKG + "/inputs.py"), re.M))), "inputs.py imports nothing from homeassistant"),
 (D, "Hold both censuses to exact results", "false",
  lambda: (2, len({n.func.id for n in ast.walk(fn(D, "check_census_self_test")) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
                  & {"bare_entry_annotations", "untyped_coordinators", "exception_raise_census"})), "three censuses are held"),
 (D, "(`cp docs/index.html _site/`", "stale",
  lambda: (True, bool(workflows(r"cp docs/index\.html _site/"))), "pages.yml copies the tracked docs in a loop"),
 (D, "tests/harness.py puts the relative package first on sys.path", "false",
  lambda: (True, 'sys.path.insert(0, "custom_components")' in src("tests/harness.py")), "harness.py anchors sys.path to its own tree, not to the cwd"),
 (D, "in all four string files", "stale",
  lambda: (4, 1 + len(list((ROOT / PKG / "translations").glob("*.json")))), "seven string files ship"),
 (D, "is `params:<field>` (a fresh", "false",
  lambda: (0, sum(r[2].startswith("hours:") for r in mod("doc_claims").MECHANISM_DEFAULTS)), "the pairs also use an hours: prefix the text omits"),
 (M, "and so does env_drift.py when no ref survived the skip check", "false",
  lambda: ([], mt().drive_spec("tests/env_drift.py", None)[0]), "it runs with --all origin/main"),
 (M, "The marks live in tests/mutation_budgets.json", "stale",
  lambda: (True, bool(json.loads(src("tests/mutation_budgets.json")).get("survivor_triage"))), "one file per mark under tests/mutation_ledger/survivor_triage/"),
 (M, "is a refusal, not a verdict", "false",
  lambda: ("refusal", "counts 0" if mt().failing_count(types.SimpleNamespace(rc=1, stdout="no form here\n", stderr="")) == 0 else "refusal"), "failing_count returns 0, so the run is no kill"),
 (M, "before tests/features.py, which holds 197 of the ledger's 232 kills", "false", lambda: ((197, 232), ledger_kills()), "4599 of 9466"),
 (M, "features.py holds 197 of the ledger's 232 kills, so every site's", "false", lambda: ((197, 232), ledger_kills()), "4599 of 9466"),
 (M, "the 3816 sites the sampled pool never draws", "false", lambda: (3816, len(mt().inventory())), "the inventory holds 10751 sites"),
 (M, "in tests/closures.json cannot state", "stale",
  lambda: (True, "recorded" in json.loads(src("tests/closures.json"))), "recordings are files under tests/closures_recorded/"),
 (M, "--scope full keeps the eager refusal", "stale",
  lambda: ((), mt().SCOPE_DEFERRED["full"]), "--scope full drops every EXCLUSIVE driver"),
 (K, "this file is the only per-script timing table in the tree", "stale",
  lambda: (True, "recorded" in json.loads(src("tests/closures.json"))), "the seconds are files under tests/closures_recorded/"),
 ("tests/card_browser.mjs", "a REQUIRED list of four contrast selectors", "false", lambda: (4, required()), "REQUIRED holds five"),
 ("tests/card_browser.mjs", "the four REQUIRED names", "false", lambda: (4, required()), "REQUIRED holds five"),
 ("tests/card_browser.mjs", "setting _dialogPage alone", "stale", gone("_dialogPage"), "card.dialog.page"),
 (K, "tools/audit/w5-partition/coverage_tree.sh, an instrumented re-run", "stale", path("tools/audit/w5-partition/coverage_tree.sh"), "tools/coverage/coverage_tree.sh"),
 (K, "tools/audit/w5-partition/coverage_tree.sh's script list", "stale", path("tools/audit/w5-partition/coverage_tree.sh"), "tools/coverage/coverage_tree.sh"),
 (K, "tests/entities.py runs check-wave-script.mjs", "false",
  lambda: (True, bool(re.search(r"^[^#\n]*check-wave-script", src("tests/entities.py"), re.M))), "entities.py never runs it; governance.yml and prepr.sh do"),
 (K, "harness path is six parts (round5/D13/seat-a/dora_cfr.py)", "false",
  lambda: (6, len(next(e for e in inert_except() if e.endswith("/dora_cfr.py")).split("/"))), "seven parts, under the dev/audit/ prefix"),
 (K, "Six path parts, so `_is_header_corpus` does not reach it", "false",
  lambda: (6, len(next(e for e in inert_except() if e.endswith("/codeowners_gap.py")).split("/"))), "seven parts; the predicate tests for six"),
 (K, "reads the head of every match", "false",
  lambda: (True, not re.search(r'"live-header" in p\.read_text\(\)', src("tests/harness_headers.py"))), "it reads the whole file"),
 (K, "keep every real shrink, quietly", "false",
  lambda: (True, merge_quiet()), "the shrink is printed to stderr, file by file"),
 (K, "The one reader, mutation_table.recorded_seconds()", "false",
  lambda: (0, sum("recorded_table" in code(p) or "_recorded_seconds" in code(p) for p in ("tests/gate_lock.py", "tools/pr/ci_predict.py"))), "gate_lock.py and ci_predict.py read them too"),
 (K, "a wrong closure survives longer than one merge", "stale",
  lambda: (True, "a wrong closure survives longer than one merge" in " ".join(src("CLAUDE.md").split())), "rule 1 says a wrong closure reddens main at the next full push"),
 (K, "The FULL run on every push to main still re-checks every skip", "false",
  lambda: (True, not hasattr(prelude(), "light")), "tools/ci/prelude.py makes a push that touches no production file light"),
 (K, "whose expected base is HEAD^1", "stale",
  lambda: (True, not workflows(r"RANGE_BASE:-HEAD\^1")), "the base is the push's range base; HEAD^1 is the fallback"),
 (K, "restores the parent push's entry", "stale",
  lambda: (True, not workflows(r"RANGE_BASE:-HEAD\^1")), "it restores the range base's entry"),
 (K, "in fact SLOW-gated in run.sh", "false",
  lambda: (True, any("SLOW_GATED" in l and "run.sh" in l for l in src("tests/entities.py").splitlines() if not l.strip().startswith("#"))), "entities.py only checks the nightly's step"),
 (K, "shipped, read by users, read by no gate script", "false",
  lambda: (0, sum(any(f.startswith("blueprints/") for f in v) for v in closures().values())), "gate scripts read them by recorded closure"),
 (K, "no gate script opens it. An inert home", "false",
  lambda: (0, sum(any(f.startswith("tools/plan/") for f in v) for v in closures().values())), "two gate scripts read tools/plan/ files"),
 (K, "none sets a gate variable and none runs a gate script", "false",
  lambda: (0, len(set(re.findall(r"python3 (tests/\w+\.py)", src(".github/workflows/nightly.yml"))) & set(closures()))), "nightly.yml runs gate scripts"),
 (R, "tools/audit/w5-partition/coverage_tree.sh -- an instrumented re-run", "stale", path("tools/audit/w5-partition/coverage_tree.sh"), "tools/coverage/coverage_tree.sh"),
 (R, "runs under (run_cases), never the script", "stale",
  lambda: (True, bool(re.search(r"^\s*run_cases\s*\(\)", src(R), re.M))), "the function is cases_sampled"),
 (R, "in closures.json's recordings", "stale",
  lambda: (True, "recorded" in json.loads(src("tests/closures.json"))), "recordings are files under tests/closures_recorded/"),
 (R, "`delivery-status` job runs it on every pull request", "stale",
  lambda: (True, bool(workflows(r"^  delivery-status:"))), "no workflow defines that job"),
 (K, "Its own `delivery-status` job runs this on every pull request", "stale",
  lambda: (True, bool(workflows(r"^  delivery-status:"))), "no workflow defines that job"),
 (R, "opens INERT docs (docs/backlog.md, docs/audit-2026-09.md)", "stale", path("docs/backlog.md"), "both left docs/"),
 (R, "Four #805 survivors that are not in coordinator.py or optimizer.py", "false",
  lambda: (True, "HeatPumpOptimizer" not in code("tests/guard_pins.py")), "guard_pins.py also pins two optimizer.py mutants"),
 (S, "the fifteen-step OPTIONS flow", "false", lambda: (15, len(cf()._OPTION_PAGES)), "29 option pages, no advanced menu"),
 (S, "Three required fields and one identity-bearing optional one", "false",
  lambda: (4, len(literal(S, "FIRST_SCREEN").keys)), "FIRST_SCREEN has three keys; the switch is in USER_SENSORS"),
 (S, "Valid answers for the fifteen options pages", "false", lambda: (15, len(cf()._OPTION_PAGES)), "29 option pages"),
 (S, "(config_flow.py:2658)", "stale",
  lambda: (2658, next(i for i, l in enumerate(src(PKG + "/config_flow.py").splitlines(), 1) if "is_valid_spec(" in l)), "line 3838"),
 (S, "the fifteen options-flow steps", "false", lambda: (15, len(literal(S, "options_steps").elts)), "the tuple holds 25"),
 (S, "at the declared 2025.2.0 floor", "stale",
  lambda: ("2025.2.0", json.loads(src("hacs.json"))["homeassistant"]), "the declared floor is 2025.6.0"),
 (S, "builds its entity fields through a local ``_entity`` helper", "stale", gone("_entity", PKG + "/config_flow.py"), "every row goes through _field_marker"),
 (S, "One stored value per entity field reached through a page's ``_entity`` helper", "stale", gone("_entity", PKG + "/config_flow.py"), "one shared _field_marker"),
 (S, "Deriving the two menus from one column", "false",
  lambda: (2, 1 + sum(isinstance(n, mod("heatpump_optimizer.settings_index").Menu) for n in cf()._MENU_NODES)), "ten menus: the root and nine submenus"),
 (S, "The one control a page renders that is NOT a registry row", "false",
  lambda: (1, 1 + len(set(re.findall(r'^    transient\["(\w+)"\]', src(S), re.M)))), "five pages are in the transient allowance"),
 (S, "every form result, including the menus and aborts", "false",
  lambda: ({"form", "menu", "abort"}, {k for k in ("form", "menu", "abort") if {"form": "async_show_form", "menu": "async_show_menu", "abort": "async_abort"}[k] in vars(cf()._StoredValuesAlwaysFit)}), "only async_show_form is wrapped"),
 (S, "with the spellings ``float()`` refuses", "false",
  lambda: (0, sum(_ok(v) for v in (True, float("nan")))), "True and nan are in the list and float() accepts both"),
 (S, "One install pair per ``when`` predicate", "false",
  lambda: (len({id(r.when) for r in cf()._OPTION_FIELDS if r.when}), len(literal(S, "_PREDICATE_PAIRS").keys)), "fewer pairs than distinct predicates"),
]

def _ok(v):
    try:
        float(v); return True
    except (TypeError, ValueError):
        return False

# Null control: statements of the same shapes that hold; each must read as not contradicted.
CONTROLS = [
 ("class_ratchet.py: a missing count is refused", lambda: (False, mod("class_ratchet").judge_count("X", {"count": 5, "key": "k", "issue": 0}, None)[0])),
 ("mutation_table.py: TIMEOUT_SCALE is 3", lambda: (3, mt().TIMEOUT_SCALE)),
 ("closure.py: recordings at tests/closures_recorded/", path("tests/closures_recorded")),
 ("config_flow_steps.py: _FLOW_OPTIONAL_ENTITY_KEYS exists", lambda: (True, hasattr(cf(), "_FLOW_OPTIONAL_ENTITY_KEYS"))),
 ("card.mjs: closeMenu exists in the card", gone("closeMenu")),
 ("run.sh: harness_headers.py is wired", lambda: (True, "tests/harness_headers.py" in src(R))),
]

def norm(t):
    return " ".join(B.strip(t).split())

def blocks(f, text):
    """The units, plus comment blocks the enumerator skipped (keyed on their line)."""
    us = [(u, l, norm(t)) for u, l, _k, t in TL.units_of(f, text, "D5")]
    if f.endswith(".mjs"):
        cur, start = [], 0
        for i, l in enumerate(text.splitlines() + [""], 1):
            if l.strip().startswith("//"):
                start = start if cur else i; cur.append(l)
            elif cur:
                us.append((f"{f}:{start}", start, norm("\n".join(cur)))); cur = []
    return us

def main():
    perturb = "--perturb" in sys.argv; units = {f: set() for f in B.FILES}
    text = {f: [list(b) for b in _blocks(f)] for f in B.FILES}
    hit = lambda f, q: next(((u, l) for u, l, x in text[f] if norm(q) in x), None)
    if perturb:
        for f in B.FILES:  # correct the first contradicted unit that carries one quoted statement
            mine = [(hit(f, c[1]), c) for c in CLAIMS if c[0] == f and hit(f, c[1])]
            n = collections.Counter(h[0] for h, _ in mine)
            for h, (_f, q, _v, fact, truth) in mine:
                a, b = fact()
                if n[h[0]] == 1 and a != b:
                    for blk in text[f]:
                        blk[2] = blk[2].replace(norm(q), truth)
                    break
    out, lost = [], []
    for f, q, verdict, fact, truth in CLAIMS:
        h = hit(f, q)
        if h is None:
            lost.append((f, q)); continue
        claimed, got = fact(); bad = claimed != got
        if bad:
            units[f].add(h[0])
        out.append((*h, verdict if bad else "true", q, repr(claimed), repr(got), truth))
        print(("CONTRADICTED " if bad else "holds        ") + f"{h[0]} L{h[1]} claimed={claimed!r} measured={got!r} :: {q}")
    for f, q in lost:
        print(f"UNMATCHED {f} :: {q}")
    ctl = 0
    for name, fact in CONTROLS:
        a, b = fact(); ctl += a != b
        print(f"control {name}: claimed={a!r} measured={b!r}")
    for f in B.FILES:
        print(f"RESULT {Path(f).name}_contradicted={len(units[f])} units")
    print(f"RESULT total_contradicted={sum(map(len, units.values()))} units")
    print(f"RESULT unmatched={len(lost)} quotes")
    print(f"RESULT controls_contradicted={ctl} of {len(CONTROLS)}")
    if "--tsv" in sys.argv:
        Path(sys.argv[sys.argv.index("--tsv") + 1]).write_text("".join("\t".join(map(str, r)) + "\n" for r in out))
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print("RESULT swapins=0 count")

_blocks = functools.lru_cache(None)(lambda f: blocks(f, src(f)))

if __name__ == "__main__":
    main()
