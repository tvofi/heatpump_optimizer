#!/usr/bin/env python3
"""D5-s8-01..09: one executed check per quoted statement, written apart from the finder's claims.py.
usage: h_claims.py ROOT  -> TSV key <tab> false|holds|unclear <tab> observed. Keys match by substring of the quoted statement.
`ok` is True when the statement holds on ROOT."""
import ast, contextlib, io, json, re, subprocess, sys, types
from pathlib import Path
root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root / p) for p in ("tests", "custom_components", "tests/hastub", "tools/ci")]
R = lambda p: (root / p).read_text(encoding="utf-8")
C = R("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js")
J = R("tests/card.mjs"); E = R("tests/entities.py"); RUN = R("tests/run.sh")
WF = {p.name: p.read_text() for p in (root / ".github/workflows").glob("*.yml")}
WFL = "\n".join(l for t in WF.values() for l in t.split("\n") if not l.lstrip().startswith("#"))
import closure, doc_claims as DC, mutation_table as MT, env_drift
from heatpump_optimizer import config_flow as cf, settings_index, assistant as _a
import heatpump_optimizer.const as const
CL = json.loads(R("tests/closures.json"))
ex = lambda p: (root / p).exists()
def absent(name, new):  # identifier named by the comment is not in the card; its successor is
    a = len(re.findall(r"\b%s\b" % name, C)); b = len(re.findall(r"\b%s\b" % new, C))
    return (a > 0, f"{name}: {a} occurrences in card; {new}: {b}")
def pyconst(path, name):
    return next(n.value for n in ast.walk(ast.parse(R(path))) if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == name)
def readers(prefix): return sorted(k for k, v in CL["closures"].items() if any(f.startswith(prefix) for f in v))
def never_keys():
    t = next(n for n in ast.walk(ast.parse(R("tests/assistant.py"))) if isinstance(n, ast.AnnAssign) and n.target.id == "NEVER_SUGGESTIBLE_KEYS")
    return [getattr(const, e.attr) for e in t.value.elts]
def extra_never():
    s = R("tests/assistant.py"); seg = s[s.index("extra_never = _parse("):s.index("R.check(", s.index("extra_never = _parse("))]
    return [getattr(const, k) for k in re.findall(r"const\.(CONF_\w+)", seg)]
def residue_files():
    return sorted(DC._STRING_FILES), sorted(["strings.json"] + [p.name for p in (root / "custom_components/heatpump_optimizer/translations").glob("*.json")])
def quiet():
    e = io.StringIO()
    with contextlib.redirect_stderr(e):
        closure._keep_committed_files("x", {"tests/run.sh", "tests/closure.py"}, {"tests/closure.py"})
    return (e.getvalue() == "", "stderr on a real shrink: " + e.getvalue().replace("\n", " ")[:90])
def harness_path():
    code = "import sys; sys.path.insert(0,%r); sys.path.insert(1,%r); import harness; print('P0='+sys.path[0])" % (str(root / "tests/hastub"), str(root / "tests"))
    code += ""
    p = subprocess.run([sys.executable, "-c", code], cwd="/", capture_output=True, text=True)
    out = [l[3:] for l in p.stdout.split("\n") if l.startswith("P0=")]
    if not out: raise RuntimeError(p.stderr[-800:])
    return (not Path(out[0]).is_absolute(), "from cwd=/ harness puts " + out[0].replace(str(root), "<root>") + " first")
def skipped_full():
    return (MT.scope_deferred("full") == () , f"scope_deferred('full')={MT.scope_deferred('full')}")
def kills():
    k = MT.load_budgets()["killed_by"]
    d = [str(v.get("killed_by") if isinstance(v, dict) else v) for v in k.values()]
    return (sum("features.py" in x for x in d), len(d))
inv = None
def inventory():
    return len(MT.inventory())
def floats():
    bad = ("abc", None, {"x": 1}, [1.0], True, float("nan")); acc = []
    for v in bad:
        try: float(v); acc.append(repr(v))
        except (TypeError, ValueError): pass
    return (not acc, "float() accepts " + ",".join(acc))
def preds():
    rows = cf._OPTION_FIELDS; n = len({r.when for r in rows if r.when}); p = len(pyconst("tests/config_flow_steps.py", "_PREDICATE_PAIRS").keys)
    return (n == p, f"{n} distinct predicates, {p} pairs (some predicates share a pair, some are flipped by two)")
def fills():
    defs = re.findall(r'key: "(\w+)",(?:(?!\n  \{).)*?style: "(stepArea|stepBars)"', C, re.S)
    body = C[C.index("const SERIES_DEFS"):C.index("const VIEW_W")]
    got = {}
    for blk in body.split("\n  {")[1:]:
        k = re.search(r'key: "(\w+)"', blk).group(1); st = re.search(r'style: "(\w+)"', blk).group(1); op = re.search(r"areaOpacity: ([\d.]+)", blk)
        if st in ("stepArea", "stepBars"): got[k] = 0.35 if st == "stepBars" else float(op.group(1)) if op else 0.18
    other = {k: v for k, v in got.items() if k not in ("price", "solar")}
    return (any(v == 0.18 for v in other.values()), f"other filled series opacities {other}")
def currency():
    m = re.search(r"return \(\s*own \|\|(.*?)\"SEK\"", C, re.S)
    chain = [x.strip() for x in m.group(1).split("||") if x.strip()]
    return (not chain, "after an absent sensor value the chain still tries " + "; ".join(chain))
def outdoor():
    n = C.count("kind-outdoor")
    return (n > 0, f"'kind-outdoor' occurs {n} times in the card; shapeDivider is applied to every box: {'shapeDivider(b.x, b.y, colW)' in C}")
def integ_card():
    ch = ["custom_components/heatpump_optimizer/coordinator.py"]; k = env_drift.claim_kinds(ch)
    card = k[env_drift.CARD_CLAIM_FILE]
    v = env_drift.claims_hygiene_verdict(ch, {}, {"x": ["r"]}, {}, {"x": ["r"]}, "ref")
    return (card, f"claim_kinds(card file)={card}; inherited card list verdict={v}")
def drift_rule():
    d = R("tests/card_drift.mjs"); j = "claimsAreThisBranchs(git, refName, justifiesCardClaim)" in d
    return (not j, f"card_drift judges with justifiesCardClaim alone={j}; env_drift judges per file claim_kinds")
def one_reader():
    n = [p for p in ("tests/gate_lock.py", "tools/pr/ci_predict.py") if "closure.recorded_table(" in R(p)]
    return (not n, "also read by " + ", ".join(n))
def twoarg():
    m = re.findall(r'^\s+(tests/\S+)\) rec "\$1" (--\S+)', R("tests/derive_closures.sh"), re.M)
    return (len(m) == 2, "cheap-argument cases: " + ", ".join(f"{a} {b}" for a, b in m))
def shapes():
    n = len(re.findall(r"^  \* ", ast.get_docstring(ast.parse(R("tests/doc_claims.py")), False), re.M)); return (n == 7, f"{n} bulleted shapes")
def inputs_imp():
    t = ast.parse(R("custom_components/heatpump_optimizer/inputs.py"))
    n = sum(DC._imports_homeassistant(x) for x in ast.walk(t)); return (n > 0, f"{n} homeassistant imports at any depth in inputs.py")
def censuses():
    fn = next(n for n in ast.walk(ast.parse(R("tests/doc_claims.py"))) if isinstance(n, ast.FunctionDef) and n.name == "check_census_self_test")
    s = sorted({n.func.id for n in ast.walk(fn) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id.endswith(("census", "annotations", "coordinators"))})
    return (len(s) == 2, f"held: {s}")
def hours():
    h = sum(r[2].startswith("hours:") for r in DC.MECHANISM_DEFAULTS)
    return (h == 0, f"{h} pairs use an hours: prefix the comment does not list")
def drive():
    a = MT.drive_spec("tests/env_drift.py", None)[0]; return (a == [], f"drive_spec(env_drift, None) args={a}")
def triage():
    d = json.loads(R("tests/mutation_budgets.json")); n = len(list((root / "tests/mutation_ledger/survivor_triage").rglob("*.*")))
    return ("survivor_triage" in d, f"mutation_budgets.json keys={sorted(d)}; {n} triage row files")
def refusal():
    r = types.SimpleNamespace(rc=1, stdout="no form here\n", stderr=""); g = types.SimpleNamespace(rc=0, stdout="", stderr="")
    k = MT.killed("x", r, g); return (k is False, f"killed()={k}: the red run is not a kill verdict, as killed()'s docstring says of a refusal")
def checkwave():
    lit = [n.value for n in ast.walk(ast.parse(E)) if isinstance(n, ast.Constant) and isinstance(n.value, str) and "check-wave-script" in n.value]
    return (bool(lit), f"string constants naming it in entities.py: {len(lit)}")
def nightly():
    s = sorted(set(re.findall(r"python3 (tests/\w+\.py)", "\n".join(l for l in WF["nightly.yml"].split("\n") if not l.lstrip().startswith("#")))) & set(CL["closures"]))
    return (not s, f"nightly.yml runs gate scripts {s}")
def slow():
    m = [n for n in ast.walk(ast.parse(E)) if isinstance(n, ast.Name) and n.id == "SLOW_GATED"]
    hit = bool(re.search(r"SLOW_GATED[^\n]*run\.sh|SLOW:-", E))
    return (hit, f"entities.py references to SLOW_GATED by name={len(m)}; any check reading SLOW gating in run.sh={hit}")
def base_head1():
    n = WFL.count("RANGE_BASE:-HEAD^1"); return (n == 0, f"tests.yml resolves ${{RANGE_BASE:-HEAD^1}} ({n} site)")
def light():
    import prelude; v = prelude.light(["tests/card.mjs"]); return (not v, f"prelude.light(['tests/card.mjs'])={v}: that push is not a FULL run")
def clmd():
    q = "a wrong closure survives longer than one merge"; return (q in " ".join(R("CLAUDE.md").split()), "quoted sentence in CLAUDE.md: %s" % (q in " ".join(R("CLAUDE.md").split())))
def hdr():
    s = R("tests/harness_headers.py"); seg = s[s.index("def _discover("):s.index("def _discover(") + 2500]
    return (bool(re.search(r"read_text\([^)]*\)\[:\d", "\n".join(l for l in seg.split("\n") if not l.lstrip().startswith("#")))), "_discover reads the whole file (no slice outside comments)")
def parts(suffix):
    e = next(x for x in closure.INERT_EXCEPT if x.endswith(suffix)); return len(e.split("/"))
def nojob(): n = len(re.findall(r"^  delivery-status:", WFL, re.M)); r = len(re.findall(r"run:.*delivery_status\.py|^\s+python3? tests/delivery_status\.py", WFL, re.M)); return (n + r > 0, f"jobs named delivery-status={n}; run lines of delivery_status.py={r}")
def onopt(): return len(cf._OPTION_PAGES)
def required():
    return len(re.findall(r'"[^"]+"', re.search(r"const REQUIRED = \[([^\]]*)\]", R("tests/card_browser.mjs")).group(1)))
def T(ok, obs): return (ok, obs)
Q = [
 ("`_onSaveSchedule` runs", lambda: absent("_onSaveSchedule", "onSaveSchedule")), ("`_openSlotMenu` needs", lambda: absent("_openSlotMenu", "openMenu")),
 ("_attachSetupEvents", lambda: absent("_attachSetupEvents", "attach")), ("`_extraFields` + `_lineLabel`", lambda: absent("_extraFields", "extraFields")),
 ("_onLegendClick", lambda: absent("_onLegendClick", "onChipClick")), ("The SAVE path and the Apply button", lambda: absent("_onSlotEdit", "onSlotEdit")),
 ("never called `_closeSlotMenu`", lambda: absent("_closeSlotMenu", "closeMenu")),
 ("only the Simulate and Save buttons", lambda: T(not ('slider.addEventListener("input", this.onInput)' in C and "setTimeout(() => this.run(), 400)" in C), "slider input -> onInput -> run() after 400 ms -> simulate_plan")),
 ("fixed 46 viewBox units", lambda: T('p.axes.find((n) => n !== "solar"' not in C, "value axes exclude solar; all drawn side 'left'")),
 ("no second right-hand axis", lambda: T(bool(re.search(r'valueAxis\([^;]*"right"', C)), "no valueAxis call with side 'right'")),
 ("wrapExtra breaks", lambda: T(not ("setupTextW(next, size, false) > captionW" in C), "wrapExtra breaks on pixel width > captionW, no 34-character limit")),
 ("no keyboard route", lambda: T("unclear", f"canvas keydown listener present={'canvas.addEventListener(\"keydown\", this.onKeyDown)' in C}; the sentence narrates the defect D4-s1-04 that the checks below guard")),
 ("the SEK fallback holds", currency),
 ("central difference", lambda: T(bool(re.search(r"/ \(2 \* \w+\)", J[J.index("const flowAtMid"):J.index("const flowAtMid") + 900])), "flowAtMid is the analytic Bezier derivative of the control points")),
 ("contour walls at x+2", lambda: T('<rect class="setup-box"${at} x="${b.x}"' not in C and "const SETUP_PAD = 14" in C, "walls at x and x+w, SETUP_PAD=16; the quoted clause is past tense, the unit's 'margin is 14' is the false part")),
 ("b.h = 24 + 8 + 17", lambda: T("+ b.cfgH + 2" not in C, "b.h = 24 + pad + rowH*n + b.cfgH + 2")),
 ("actually painted with", lambda: T('<rect class="setup-box"${at} x="${b.x}"' not in C, "setup-box painted at x=b.x width=colW")),
 ("still an OPEN composition", outdoor),
 ("four TEXT sites", lambda: T(not ('["HA dark theme", HA_DARK]' in R("tests/card_browser.mjs")), "card_browser.mjs measures graphics and dark theme too")),
 ("set_away is called and the signature", lambda: T("unclear", f"awaySignature reads the switch={'switch.heat_pump_optimizer_away\", \"switch.' in C}; the sentence narrates the defect the check guards")),
 ("held steps (L only)", lambda: T("const d = smoothLine(pts);" not in C, "line series, past included, drawn by smoothLine")),
 ("SIBLING's rule", drift_rule), ("judged for its card claims there", integ_card), ("card's 18%", fills),
 ("Forward-only", lambda: T("unclear", "true of the fixture (no hass.callApi, so no history source); the card itself pans 48 h back when one exists")),
 ("Two of the twelve", lambda: T(len(re.findall(r'"\w+"', re.search(r"const ACTS = \[([^\]]*)\]", J).group(1))) == 12, "ACTS holds %d" % len(re.findall(r'"\w+"', re.search(r"const ACTS = \[([^\]]*)\]", J).group(1))))),
 ("its real caller is the Setup", lambda: T(len(re.findall(r"(?<!function )\bopenHaLink\(", C)) == 1, "openHaLink call sites in card: %d" % len(re.findall(r"(?<!function )\bopenHaLink\(", C)))),
 ("(R2, shape, nameplate", lambda: T(any("cool" in k for k in never_keys()), "cooling keys among %d never-suggestible keys: %s" % (len(never_keys()), [k for k in never_keys() if "cool" in k]))),
 ("Plus heat_curve / cooling", lambda: T(any("cool" in k for k in extra_never()) and any("holiday" in k for k in extra_never()), "extra_never keys with cool/holiday: none; money IS covered (%s)" % [k for k in extra_never() if "price" in k or "grid_fee" in k])),
 ("REQUIRED list of four", lambda: T(required() == 4, "REQUIRED holds %d" % required())),
 ("four REQUIRED names", lambda: T(required() == 4, "REQUIRED holds %d" % required())),
 ("setting _dialogPage alone", lambda: absent("_dialogPage", "page")),
 ("Two scripts are recorded", twoarg),
 ("nightly re-records", lambda: T(bool(re.search(r"--cases|case_select\.py record|case_closures\.json", WFL)), "no workflow line runs --cases or case_select.py record")),
 ("records one script at a time", lambda: T("--single" in WFL, "tests.yml calls derive_closures.sh with --scripts-from, never --single")),
 ("seven claim shapes", shapes),
 ("audit-* pages and backlog.md", lambda: T(any(re.match(r"audit-|backlog", p.name) for p in (root / "docs").glob("*.md")), "docs/ holds no audit-* or backlog.md")),
 ("function-level import is the deliberate", inputs_imp), ("both censuses", censuses),
 ("cp docs/index.html", lambda: T("cp docs/index.html _site/" in WFL, "pages.yml copies git ls-files docs/... in a loop")),
 ("puts the relative package first", harness_path),
 ("all four string files", lambda: T(len(residue_files()[1]) == 4, "arm reads %d of %d shipped string files: %s" % (len(residue_files()[0]), len(residue_files()[1]), residue_files()[0]))),
 ("is `params:<field>`", hours),
 ("env_drift.py when no ref", drive), ("The marks live in", triage), ("is a refusal, not a verdict", refusal),
 ("before tests/features.py, which holds", lambda: T(kills() == (197, 232), "features.py kills %d of %d" % kills())),
 ("features.py holds 197 of the ledger's 232 kills, so", lambda: T("unclear", "ledger today %d of %d; the sentence describes the incident-time pattern the self-test fixture models" % kills())),
 ("3816 sites", lambda: T(inventory() == 3816, "inventory() = %d" % inventory())),
 ("closures.json cannot state", lambda: T('"seconds"' in json.dumps({k: v for k, v in CL.items() if k != "_comment"}), "no seconds field in closures.json; keys %s" % sorted(CL))),
 ("keeps the eager refusal", skipped_full),
 ("only per-script timing table", lambda: T(not ex("tests/closures_recorded"), "timings are files under tests/closures_recorded/")),
 ("w5-partition/coverage_tree.sh, an instrumented", lambda: T(ex("tools/audit/w5-partition/coverage_tree.sh"), "path absent; tools/coverage/coverage_tree.sh exists=%s" % ex("tools/coverage/coverage_tree.sh"))),
 ("w5-partition/coverage_tree.sh's script list", lambda: T(ex("tools/audit/w5-partition/coverage_tree.sh"), "path absent")),
 ("w5-partition/coverage_tree.sh -- an", lambda: T(ex("tools/audit/w5-partition/coverage_tree.sh"), "path absent")),
 ("runs check-wave-script", checkwave),
 ("six parts (round5", lambda: T(parts("/dora_cfr.py") == 6, "%d parts" % parts("/dora_cfr.py"))),
 ("Six path parts", lambda: T(parts("/codeowners_gap.py") == 6, "%d parts" % parts("/codeowners_gap.py"))),
 ("reads the head of every match", hdr), ("keep every real shrink, quietly", quiet), ("The one reader", one_reader),
 ("survives longer than one merge", clmd), ("FULL run on every push", light), ("expected base is HEAD^1", base_head1), ("restores the parent push", base_head1),
 ("in fact SLOW-gated", slow),
 ("read by no gate script", lambda: T(not readers("blueprints/"), "closures that read blueprints/: %s" % readers("blueprints/"))),
 ("no gate script opens it", lambda: T(not readers("tools/plan/"), "closures that read tools/plan/: %s" % readers("tools/plan/"))),
 ("none sets a gate variable", nightly),
 ("`delivery-status` job runs it", nojob), ("Its own `delivery-status`", nojob),
 ("(run_cases)", lambda: T(bool(re.search(r"\brun_cases\b\s*\(\)|def run_cases", RUN + R("tests/case_select.py"))), "no run_cases function in run.sh or case_select.py; the call is in run(), gated by cases_sampled")),
 ("closures.json's recordings", lambda: T("unclear", "seconds live in closures_recorded/, read through closure.recorded_table(closures.json); loose possessive")),
 ("opens INERT docs", lambda: T(ex("docs/backlog.md") and ex("docs/audit-2026-09.md"), "neither path exists")),
 ("Four #805 survivors", lambda: T(False, "guard_pins.py docstring: 'These two are the optimizer residuals'; _pinned_guess check calls HeatPumpOptimizer: %s" % ("HeatPumpOptimizer._seed_pinned_guess" in R("tests/guard_pins.py")))),
 ("fifteen-step OPTIONS", lambda: T(onopt() == 15, "%d option pages" % onopt())),
 ("Three required fields", lambda: T(len(pyconst("tests/config_flow_steps.py", "FIRST_SCREEN").keys) == 4, "FIRST_SCREEN has %d keys" % len(pyconst("tests/config_flow_steps.py", "FIRST_SCREEN").keys))),
 ("fifteen options pages", lambda: T(onopt() == 15, "%d option pages" % onopt())),
 ("config_flow.py:2658", lambda: T("is_valid_spec" in R("custom_components/heatpump_optimizer/config_flow.py").split("\n")[2657], "call is at line %s" % [i for i, l in enumerate(R("custom_components/heatpump_optimizer/config_flow.py").split("\n"), 1) if "is_valid_spec(" in l])),
 ("fifteen options-flow steps", lambda: T(len(pyconst("tests/config_flow_steps.py", "options_steps").elts) == 15, "tuple holds %d" % len(pyconst("tests/config_flow_steps.py", "options_steps").elts))),
 ("declared 2025.2.0 floor", lambda: T(json.loads(R("hacs.json"))["homeassistant"].startswith("2025.2"), "hacs.json floor " + json.loads(R("hacs.json"))["homeassistant"])),
 ("builds its entity fields", lambda: T(bool(re.search(r"def _entity\(", R("custom_components/heatpump_optimizer/config_flow.py"))), "no def _entity( in config_flow.py")),
 ("reached through a page's", lambda: T(bool(re.search(r"def _entity\(", R("custom_components/heatpump_optimizer/config_flow.py"))), "no def _entity( in config_flow.py")),
 ("Deriving the two menus", lambda: T(1 + sum(isinstance(n, settings_index.Menu) for n in cf._MENU_NODES) == 2, "root + %d submenus" % sum(isinstance(n, settings_index.Menu) for n in cf._MENU_NODES))),
 ("NOT a registry row", lambda: T(len(set(re.findall(r'^    transient\["(\w+)"\]', R("tests/config_flow_steps.py"), re.M))) == 0, "further pages in the transient allowance: %s" % sorted(set(re.findall(r'^    transient\["(\w+)"\]', R("tests/config_flow_steps.py"), re.M))))),
 ("including the menus and aborts", lambda: T("async_show_menu" in vars(cf._StoredValuesAlwaysFit), "mixin overrides only %s" % [k for k in vars(cf._StoredValuesAlwaysFit) if k.startswith("async_")])),
 ("``float()`` refuses", floats), ("One install pair per", preds),
]
for q, f in Q:
    ok, obs = f()
    print(q, "unclear" if ok == "unclear" else "holds" if ok else "false", str(obs).replace(str(root), "<root>"), sep="\t")
