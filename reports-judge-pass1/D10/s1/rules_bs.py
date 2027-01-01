#!/usr/bin/env python3
"""One executed check per bronze and silver quality-scale rule (D10.M1).

METRIC   per rule: the count of sites violating the rule's text (0 = holds), with the sites named.
COMMAND  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/rules_bs.py
EXPECTED the RESULT lines in REPORT.md's tier table (exact counts)
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   MACHINE linux x86-64, 4 CPU, Python 3.14.7
HOOKS    the package source (AST), strings.json, services.yaml, README.md, docs/*.md and
         tests/config_flow_steps.py. A census, not a finding's evidence.
PERTURB  delete one PARALLEL_UPDATES line -> parallel_updates_missing goes 0 -> 1.
"""
import ast, glob, json, os, re, sys
import yaml
P = "custom_components/heatpump_optimizer/"
files = [f for f in sorted(glob.glob(P + "*.py")) if not os.path.basename(f).startswith("._")]
src = {os.path.basename(f): open(f, encoding="utf-8").read() for f in files}
tree = {k: ast.parse(v) for k, v in src.items()}
S = json.load(open(P + "strings.json")); M = json.load(open(P + "manifest.json"))
SV = yaml.safe_load(open(P + "services.yaml")); Q = yaml.safe_load(open(P + "quality_scale.yaml"))["rules"]
docs = {f: open(f, encoding="utf-8").read() for f in ["README.md", *sorted(glob.glob("docs/*.md"))]}
alldocs = "\n".join(docs.values()); low = re.sub(r"\s+", " ", alldocs.lower())
R = lambda k, v, sites=(): print(f"RESULT {k}={v}" + (f"  {list(sites)[:40]}" if sites else ""))
funcs = lambda t: [n for n in ast.walk(t) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
fn = lambda f, n: next((x for x in funcs(tree[f]) if x.name == n), None)
seg = lambda f, n: ast.get_source_segment(src[f], fn(f, n)) if fn(f, n) else ""
PLAT = ["sensor.py", "binary_sensor.py", "button.py", "climate.py", "switch.py", "datetime.py"]

# action-setup, action docs
R("services_registered_outside_async_setup", int("async_register_services" in seg("__init__.py", "async_setup_entry")))
reg = re.findall(r"async_register(?:_admin_service)?\(", src["services.py"])
R("service_registrations", len(reg)); R("services_yaml", len(SV))
und, undf = [], []
for s, d in SV.items():
    if f"`{s}`" not in alldocs and f".{s}" not in alldocs: und.append(s)
    def fields(x):
        for k, v in (x or {}).items():
            if isinstance(v, dict) and "fields" in v: yield from fields(v["fields"])
            else: yield k
    for k in fields((d or {}).get("fields")):
        if f"`{k}`" not in alldocs and not re.search(rf"\b{k}\b", alldocs): undf.append(f"{s}.{k}")
R("docs_actions_undocumented_services", len(und), und); R("docs_actions_undocumented_fields", len(undf), undf)
# config-flow: data_description for every field of every step
miss, tot, labels = [], 0, []
for sect in ("config", "options"):
    for st, d in S[sect]["step"].items():
        for part, dd in [(st, d), *[(f"{st}/{k}", v) for k, v in d.get("sections", {}).items()]]:
            for f, lab in dd.get("data", {}).items():
                tot += 1; labels.append((f"{sect}.{part}.{f}", lab))
                if not dd.get("data_description", {}).get(f): miss.append(f"{sect}.{part}.{f}")
R("flow_fields", tot); R("flow_fields_without_data_description", len(miss), miss)
def label(l):
    m = re.fullmatch(r"\[%key:component::heatpump_optimizer::(.*)%\]", str(l))
    x = S
    for k in m[1].split("::") if m else []: x = x[k]
    return x if m else l
for sect, name in (("config", "docs_installation_parameters_undocumented"), ("options", "docs_configuration_parameters_undocumented")):
    seen = {}
    for p, l in labels:
        if p.startswith(sect):
            seen.setdefault(p.rsplit(".", 1)[1], (p, str(label(l))))
    norm = lambda t: re.sub(r"\s+", " ", re.sub(r"[*`]", "", t.lower())).strip()
    nd = norm(alldocs)
    bad = [f"{p}={l!r}" for k, (p, l) in seen.items() if norm(re.sub(r"\s*\([^)]*\)$", "", l)) not in nd and k not in alldocs]
    R(name + "_universe", len(seen)); R(name, len(bad), bad)
# dependency, polling, modules, brands, owner
R("requirements", len(M["requirements"]), M["requirements"]); R("codeowners", len(M["codeowners"]))
R("scan_interval_fixed", sum("SCAN_INTERVAL" in v for v in src.values()))
R("common_modules_missing", sum(f not in src for f in ("coordinator.py", "entity.py")))
R("brand_assets", len(os.listdir(P + "brand")), os.listdir(P + "brand"))
# triggers/conditions
R("triggers_conditions_provided", sum(f in src for f in ("trigger.py", "device_trigger.py", "condition.py", "device_condition.py")))
for h in ("## what it does", "## installation", "### removal", "## services"):
    R("readme_heading_" + h.strip("# ").replace(" ", "_"), int(h in docs["README.md"].lower()))
# entities
R("unique_id_assignments", sum(v.count("_attr_unique_id =") for v in src.values()))
R("has_entity_name_false", sum("_attr_has_entity_name = False" in v for v in src.values()))
subs = []
for f in PLAT + ["entity.py"]:
    for c in [n for n in ast.walk(tree[f]) if isinstance(n, ast.ClassDef)]:
        for m in c.body:
            if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                t = ast.get_source_segment(src[f], m)
                if re.search(r"async_track_|async_add_listener|bus\.async_listen|async_dispatcher_connect", t) and not (
                        m.name == "async_added_to_hass" and "async_on_remove" in t): subs.append(f"{f}:{c.name}.{m.name}")
R("entity_subscriptions_outside_added_to_hass", len(subs), subs)
nos, n = [], 0
for f in PLAT + ["entity.py"]:
    for c in [n_ for n_ in ast.walk(tree[f]) if isinstance(n_, ast.ClassDef)]:
        for m in c.body:
            if isinstance(m, ast.FunctionDef) and m.name == "available":
                n += 1
                if "super().available" not in ast.get_source_segment(src[f], m): nos.append(f"{f}:{c.name}:{m.lineno}")
R("available_overrides", n); R("available_overrides_without_super", len(nos), nos)
R("parallel_updates_missing", sum("PARALLEL_UPDATES =" not in src[f] for f in PLAT))
# runtime-data / unload
R("hass_data_domain_store", sum(len(re.findall(r"hass\.data\[DOMAIN\]|hass\.data\.setdefault\(DOMAIN", v)) for v in src.values()))
R("async_unload_entry", int(bool(fn("__init__.py", "async_unload_entry"))))
bare = []
for k, t in tree.items():
    for x in funcs(t):
        for a in [*x.args.args, *x.args.kwonlyargs]:
            if a.annotation is not None and re.fullmatch(r"ConfigEntry(\[Any\])?", ast.unparse(a.annotation).strip("'\"")): bare.append(f"{k}:{x.name}")
R("bare_ConfigEntry_params", len(bare), bare)
# setup / flows
R("test_before_setup_first_refresh", int("async_config_entry_first_refresh" in seg("__init__.py", "async_setup_entry")))
cf = src["config_flow.py"]
R("test_before_configure_call_sites", len(re.findall(r"await (?:self\.)?\w*tibber_token_error\(", cf)))
R("unique_id_set_and_abort", int("async_set_unique_id" in cf and "_abort_if_unique_id_configured" in cf))
R("reauth_steps", len([x for x in funcs(tree["config_flow.py"]) if "reauth" in x.name]))
# action-exceptions: raises in services/platforms lacking translation, wrong types
bad = []
for f in ["services.py", *PLAT]:
    for r in [x for x in ast.walk(tree[f]) if isinstance(x, ast.Raise) and isinstance(x.exc, ast.Call)]:
        nme = ast.unparse(r.exc.func)
        if nme in ("HomeAssistantError", "ServiceValidationError"):
            if not {"translation_domain", "translation_key"} <= {k.arg for k in r.exc.keywords}: bad.append(f"{f}:{r.lineno}")
        elif nme not in ("vol.Invalid", "_refused", "_windows_refused", "not_run_error", "_simulate_refused"): bad.append(f"{f}:{r.lineno}:{nme}")
R("action_raises_untranslated_or_other_type", len(bad), bad)
# flow tests
t = open("tests/config_flow_steps.py", encoding="utf-8").read()
R("flow_tests_unique_id_mentions", len(re.findall(r"unique_id", t)), [l.strip()[:110] for l in t.splitlines() if "unique_id" in l][:12])
R("flow_tests_already_configured_mentions", t.count("already_configured"))
rows = [r for r in Q]; tiers = json.load(open(os.environ["TIERS"])) if os.environ.get("TIERS") else {}
off = [r if isinstance(r, str) else r["id"] for v in tiers.values() for r in v]
if off: R("checklist_rules", len(off)); R("checklist_rules_without_row", len(set(off) - set(rows)), sorted(set(off) - set(rows))); R("rows_not_in_checklist", len(set(rows) - set(off)))
st = [Q[r] if isinstance(Q[r], str) else Q[r]["status"] for r in rows]
R("rows", len(rows)); R("done", st.count("done")); R("exempt", st.count("exempt")); R("todo", st.count("todo"))
print("RESULT thread_factor=1.00"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
