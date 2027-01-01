"""D10-s2 static checks: Gold rules exception-translations, repair-issues (text side),
docs-*, discovery / dynamic-devices / stale-devices exemptions, quality_scale rows.

Metric: per rule the number of sites that violate it (counts, 0 = holds).
Run:  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 \
      dev/audit/rounds/round13/D10/s2/static_rules.py [--verbose]
Expected: see REPORT.md, exact counts.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64, 4 CPU.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import entity_census
import yaml

ROOT = Path("custom_components/heatpump_optimizer")
HA_EXC = {"HomeAssistantError", "ServiceValidationError", "UpdateFailed", "ConfigEntryNotReady",
          "ConfigEntryAuthFailed", "ConfigEntryError"}
FIELD = re.compile(r"{(\w+)}")


def trees():
    for p in sorted(ROOT.glob("*.py")):
        if not p.name.startswith("._"):  # AppleDouble leftovers of the export
            yield p, ast.parse(p.read_text())


def show(title, items):
    print(f"RESULT {title}={len(items)} count")
    if items:
        print("   ", items if "--verbose" in sys.argv or len(items) < 25 else items[:25])


def main():
    strings = json.loads((ROOT / "strings.json").read_text())
    langs = {p.stem: json.loads(p.read_text()) for p in sorted((ROOT / "translations").glob("*.json"))}
    exc = strings["exceptions"]
    keyless, dynamic, missing, mods, sites = [], [], [], [], 0
    for p, t in trees():
        for n in ast.walk(t):
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                src = ast.unparse(n)
                if re.search(r"zeroconf|ssdp|dhcp|bluetooth|\busb\b|homekit|hassio|components\.mqtt", src):
                    mods.append(f"{p.name}:{n.lineno} {src}")
            if isinstance(n, ast.Raise) and isinstance(n.exc, ast.Call):
                name = ast.unparse(n.exc.func).split(".")[-1]
                if name not in HA_EXC:
                    continue
                sites += 1
                kw = {k.arg: k.value for k in n.exc.keywords}
                if "translation_key" not in kw or "translation_domain" not in kw:
                    keyless.append(f"{p.name}:{n.lineno}")
                elif isinstance(kw["translation_key"], ast.Constant):
                    key = kw["translation_key"].value
                    if key not in exc:
                        missing.append(key)
                    elif isinstance(kw.get("translation_placeholders"), ast.Dict):
                        d = kw["translation_placeholders"]
                        if None not in d.keys:
                            given = {k.value for k in d.keys if isinstance(k, ast.Constant)}
                            if set(FIELD.findall(exc[key]["message"])) - given:
                                missing.append(f"{key} placeholders")
                else:
                    dynamic.append(f"{p.name}:{n.lineno} {ast.unparse(kw['translation_key'])}")
    print(f"RESULT raise_sites={sites} count")
    show("exception_keyless", keyless)
    show("exception_key_or_placeholder_missing", missing)
    show("exception_dynamic_keys", dynamic)
    for section, fields in (("exceptions", ("message",)), ("issues", ("title", "description", "fix_flow"))):
        bad = []
        for lang, d in langs.items():
            for key, want in strings[section].items():
                got = d.get(section, {}).get(key)
                for f in fields:
                    if f not in want:
                        continue
                    if not (got or {}).get(f):
                        bad.append(f"{lang}:{key}.{f}")
                    elif sorted(set(FIELD.findall(json.dumps(want[f])))) != sorted(set(FIELD.findall(json.dumps(got[f])))):
                        bad.append(f"{lang}:{key}.{f} placeholders")
        show(f"{section}_translation_gaps", bad)
    show("discovery_imports", mods)
    manifest = json.loads((ROOT / "manifest.json").read_text())
    show("manifest_discovery_keys", [k for k in ("zeroconf", "ssdp", "dhcp", "bluetooth", "usb", "homekit", "mqtt") if k in manifest])
    src = "\n".join(p.read_text() for p, _ in trees())
    show("device_registry_create_or_remove_sites", re.findall(r"async_get_or_create\(|async_remove_device\(|async_update_device\(", src))
    # quality_scale rows against the official tiers
    rules = yaml.safe_load((ROOT / "quality_scale.yaml").read_text())["rules"]
    tiers = json.loads((Path(__file__).parent / "tiers.json").read_text())
    official = {r if isinstance(r, str) else r["id"] for t in tiers.values() for r in t}
    show("rules_without_row", sorted(official - set(rules)))
    show("rows_without_rule", sorted(set(rules) - official))
    show("rows_not_done_or_exempt", [k for k, v in rules.items() if (v if isinstance(v, str) else v["status"]) not in ("done", "exempt")])
    show("exempt_without_comment", [k for k, v in rules.items() if v == "exempt" or (isinstance(v, dict) and v["status"] == "exempt" and not v.get("comment"))])
    # docs-supported-functions: every registrable entity named in the README
    readme = Path("README.md").read_text()
    flat = re.sub(r"\s+", " ", readme)
    names = {f"{p}.{k}": v["name"] for p, ks in strings["entity"].items() for k, v in ks.items() if "name" in v}
    show("entity_names_not_in_readme", sorted(f"{k} = {n}" for k, n in names.items() if n not in flat))
    rows = entity_census.census()
    table = {}
    for line in readme.splitlines():
        if line.startswith("| ") and line.count("|") >= 3:
            cells = [c.strip() for c in line.strip("|\n ").split("|")]
            table.setdefault(cells[0], line)
    unit_bad, diag_bad, dis_bad, no_row = [], [], [], []
    m = re.search(r"\nDisabled by default: (.*?)\.\n", readme, re.S)
    listed = {s.strip() for s in re.split(r", | and ", re.sub(r"\s+", " ", m[1]))}
    for r in rows:
        name = strings["entity"][r["platform"]][r["key"]]["name"]
        line = table.get(name)
        if line is None:
            no_row.append(name)
            continue
        if r["platform"] == "sensor":
            unit = [c.strip() for c in line.strip("| ").split("|")][1].replace("CUR", "SEK")
            if unit != (r["unit"] or "—"):
                unit_bad.append(f"{name}: doc {unit} code {r['unit']}")
        if r["platform"] in ("sensor", "binary_sensor") and ("Diagnostic" in line) != (r["category"] == "diagnostic"):
            diag_bad.append(name)
        if r["enabled"] == (name in listed):
            dis_bad.append(f"{name} enabled={r['enabled']}")
    show("readme_no_table_row", no_row)
    show("readme_unit_mismatch", unit_bad)
    show("readme_diagnostic_mismatch", diag_bad)
    show("readme_disabled_list_mismatch", dis_bad)
    # docs-troubleshooting / repair-issues: which repair titles the README names
    titles = {k: v["title"] for k, v in strings["issues"].items()}
    show("issue_titles_not_in_readme", sorted(f"{k} = {t}" for k, t in titles.items() if t not in flat))
    services = yaml.safe_load((ROOT / "services.yaml").read_text())
    show("services", sorted(services))
    show("services_not_in_readme", [s for s in services if f"`{s}`" not in readme and f"heatpump_optimizer.{s}" not in readme])
    # docs-examples: every blueprint is linked, and each README blueprint link exists in the tree
    bps = [p.name for p in Path("blueprints/automation").rglob("*.yaml")]
    docs = readme + Path("docs/automations.md").read_text()
    show("blueprints", bps)
    show("blueprints_unlinked", [b for b in bps if b not in docs])
    show("blueprint_links_dead", [u for u in set(re.findall(r"blueprints/automation/[\w/.-]+\.yaml", docs)) if not Path(u).exists()])
    broken = []
    for doc in [Path("README.md"), *Path("docs").glob("*.md")]:
        for link in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", doc.read_text()):
            if "://" not in link and not link.startswith("mailto") and not (doc.parent / link).exists():
                broken.append(f"{doc}: {link}")
    show("doc_links_broken", broken)
    heads = "\n".join(re.findall(r"^#+ .*", docs + Path("docs/how-it-works.md").read_text(), re.M))
    show("docs_rule_sections_missing", [h for h in ("Known limitations", "Supported heat pumps", "Troubleshooting",
         "Blueprints", "Entities", "The planning cycle") if h.lower() not in heads.lower()])
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")


if __name__ == "__main__":
    main()
