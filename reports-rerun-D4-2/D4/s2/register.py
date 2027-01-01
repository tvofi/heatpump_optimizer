"""D4-s2: German texts that address the user as Sie beside texts that say du, in one integration.

METRIC: German leaves (config, options, issues, services, exceptions) with an unambiguous formal form, and with an informal one; and pages holding both.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/register.py
EXPECTED: the RESULT lines in REPORT.md, exact. BASELINE 9b111749abb5. MACHINE: cloud box B6, 4 cores.
INSTRUMENTED: translations/de.json as the options flow's pages load it (config_flow:_OPTION_PAGES)
PERTURBATION: --perturb rewrites the options menu's description to du -> formal goes down by one.
"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rig
d = rig.T["de"]
if "--perturb" in sys.argv: d["options"]["step"]["init"]["description"] = "Wähle, was du ändern möchtest."
FORMAL = re.compile(r"\b(Ihnen|Ihr|Ihre[nmrs]?)\b|\b[A-Za-zäöüß]+en Sie\b")
INFORMAL = re.compile(r"\b([Dd]u|[Dd]ein|[Dd]eine[nmrs]?|[Dd]ir|[Dd]ich)\b")
f, i, pages = [], [], {}
def walk(n, p):
    for k, v in n.items():
        if isinstance(v, dict): walk(v, f"{p}.{k}"); continue
        F, I = FORMAL.search(v), INFORMAL.search(v); page = ".".join(p.split(".")[:3])
        if F: f.append(f"{p}.{k}"); pages.setdefault(page, set()).add("Sie")
        if I: i.append(f"{p}.{k}"); pages.setdefault(page, set()).add("du")
for part in ("config", "options", "issues", "services", "exceptions"): walk(d[part], part)
both = sorted(p for p, s in pages.items() if len(s) == 2 and ".step." in p)
print("PAGES WITH BOTH", both); print("FORMAL", f)
print(f"RESULT formal={len(f)} leaves\nRESULT informal={len(i)} leaves\nRESULT pages_with_both={len(both)} pages")
rig.tail()
