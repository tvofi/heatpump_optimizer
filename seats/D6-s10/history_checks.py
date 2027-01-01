#!/usr/bin/env python3
"""Claims about this repository's past and Home Assistant's releases, against git history and PyPI.

Metric: stated facts the history contradicts. Instrumented: climate:HeatPumpOptimizerClimate._attr_max_temp at v5.1.6 and
v5.1.7, hacs.json's homeassistant floor per commit. RUN (network, full git history):
  python3 dev/audit/rounds/round13/D6/s10/history_checks.py REPO WHEELDIR [--perturb] [--tsv OUT]
REPO is a full clone with tags v5.1.6 and v5.1.7; WHEELDIR holds homeassistant wheels 2024.5.0, 2024.6.0, 2025.2.0.
Perturbation --perturb: reads v5.1.7's climate.py in place of v5.1.6's; the slider fact must fail. Expected exact.
Machine: linux x86_64 cloud container; counts only. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import json, re, subprocess, sys, urllib.request, zipfile
from pathlib import Path
repo, wheels = sys.argv[1], Path(sys.argv[2]); P = "--perturb" in sys.argv
git = lambda *a: subprocess.check_output(["git", "-C", repo, *a], text=True)
req = lambda v: json.load(urllib.request.urlopen(f"https://pypi.org/pypi/homeassistant/{v}/json", timeout=30))["info"]["requires_python"]
whl = lambda v, f: zipfile.ZipFile(wheels / f"homeassistant-{v}-py3-none-any.whl").read("homeassistant/" + f).decode()
floor = lambda c: json.loads(git("show", f"{c}:hacs.json"))["homeassistant"]
climate = lambda t: git("show", f"{t}:custom_components/heatpump_optimizer/climate.py")


def slider():
    old, new = climate("v5.1.7" if P else "v5.1.6"), climate("v5.1.7")
    f = lambda s: re.search(r"self\._attr_max_temp = .*", s)[0]
    body = lambda s: s[s.index("async def async_set_temperature"):].split("\n    async def ")[0].split("\n    def ")[0]
    return f(old).endswith("+ 1") and not f(new).endswith("+ 1") and "raise" not in body(old)


def drifted():
    m = git("log", "-1", "--format=%B", "404057529c")
    return "silently changed" in " ".join(m.split()) and "space heating objective" in " ".join(m.split())


F = "translations/fi.json#"; A = "docs/architecture.md#"
ci = git("grep", "-hE", "python-version:", "36b71ddf56~1", "--", ".github/workflows")
CHECKS = [
    (A + "f2665a0d86", "404057529c: with hot water on, the space-heating objective had silently changed", drifted),
    (A + "8dd900f067", "hacs.json said 2024.6.0, the first release whose ConfigEntry has runtime_data",
     lambda: floor("36b71ddf56~1") == "2024.6.0" and "runtime_data" in whl("2024.6.0", "config_entries.py") and "runtime_data" not in whl("2024.5.0", "config_entries.py")),
    (A + "772ab5b3cc", "2024.6.0 needs Python 3.12, CI ran only 3.13, and 36b71ddf56 names a user on 3.14",
     lambda: req("2024.6.0") == ">=3.12.0" and set(re.findall(r'"(3\.\d+)"', ci)) == {"3.13"} and "runs Python 3.14" in git("log", "-1", "--format=%B", "36b71ddf56")),
    (A + "fa561975a2", "36b71ddf56 set 2025.2.0 from Home Assistant's Python floor",
     lambda: floor("36b71ddf56") == "2025.2.0" and "first at >=3.13.0" in git("log", "-1", "--format=%B", "36b71ddf56")),
    (A + "283b302ddf", "requires_python: 2025.2.0 >=3.13.0, 2025.1.0 and 2024.12.0 >=3.12.0",
     lambda: [req(v) for v in ("2025.2.0", "2025.1.0", "2024.12.0")] == [">=3.13.0", ">=3.12.0", ">=3.12.0"]),
    (A + "02063cb797", "2025.2.0 is the lowest at >=3.13 and lies above 2024.6.0", lambda: req("2025.1.0") < ">=3.13" <= req("2025.2.0")),
    (A + "d2361803d6", "2025.6.0 requires_python >=3.13.2", lambda: req("2025.6.0") == ">=3.13.2"),
    (A + "23251ad25f", "data_entry_flow.section is absent in 2024.6.0 and present in 2025.2.0",
     lambda: "class section" not in whl("2024.6.0", "data_entry_flow.py") and "class section" in whl("2025.2.0", "data_entry_flow.py")),
] + [(F + "8108905123" + s, "v5.1.6's slider ends one degree over max_temp and saves without a bound; v5.1.7's ends at it", slider)
     for s in ("", ".1", ".2", ".3", ".4", ".5", ".6")]
rows = []
for u, fact, fn in CHECKS:
    try: v = "HOLDS" if fn() else "CONTRADICTS"
    except Exception as e: v = "ERROR " + repr(e)[:120]
    rows.append((u, fact, v)); print(v, u, fact, sep="\t", flush=True)
if "--tsv" in sys.argv: Path(sys.argv[sys.argv.index("--tsv") + 1]).write_text("".join("\t".join(r) + "\n" for r in rows))
print(f"RESULT history_contradicts={sum(r[2] != 'HOLDS' for r in rows)} facts")
