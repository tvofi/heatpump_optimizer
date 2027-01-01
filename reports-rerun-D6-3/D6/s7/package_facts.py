#!/usr/bin/env python3
"""Statements the briefs make about outside products, read from the published packages (seat D6-s7, part 2).

Metric: number of those statements the published package contradicts.
Command: python3 dev/audit/rounds/round13/D6/s7/package_facts.py DIR
         DIR holds homeassistant-{2024.6.4,2024.7.0,2026.2.3} wheels (pip download --no-deps) and scorecard.zip
         (https://proxy.golang.org/github.com/ossf/scorecard/v5/@v/<latest>.zip).
Expected: contradicted=0 of 5, exact.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   Machine: linux x86_64 container, 4 CPUs
Hooks: homeassistant/config_entries.py, components/recorder/db_schema.py, loader.py, data_entry_flow.py; scorecard checks/*.go.
Perturbation: --limit N states another recorder limit than 16384: contradicted 0 -> 1.
"""
import glob, re, sys, zipfile
d = sys.argv[1]; limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 16384
ha = lambda v, p: zipfile.ZipFile(glob.glob(f"{d}/homeassistant-{v}-*.whl")[0]).read("homeassistant/" + p).decode()
ce, db, lo = ha("2026.2.3", "config_entries.py"), ha("2026.2.3", "components/recorder/db_schema.py"), ha("2026.2.3", "loader.py")
def body(name):
    return re.search(r"    async def %s\(.*?(?=\n    (?:async )?def |\n    @)" % name, ce, re.S).group(0)
z = zipfile.ZipFile(f"{d}/scorecard.zip")
go = "".join(z.read(n).decode(errors="replace") for n in z.namelist() if "/checks/" in n and n.endswith(".go"))
want = "Branch-Protection Code-Review Dangerous-Workflow Token-Permissions Pinned-Dependencies CI-Tests SAST Maintained Security-Policy Signed-Releases".split()
S = [
 ("D1.md#828cd7d54b", "set-up and unload of one entry wait on that entry's setup_lock", "self.setup_lock" in body("async_setup_locked") and len(re.findall(r"async with entry\.setup_lock", ce)) >= 3 and "ConfigEntryState" in ce),
 ("D9-criteria.md#0eeb4c6116", f"recorder attribute limit is {limit} bytes", f"MAX_STATE_ATTRS_BYTES = {limit}\n" in db),
 ("D10.md#e54928b6a9", "a custom integration's tier is always read as 'custom'", bool(re.search(r'if not self\.is_built_in or self\.overwrites_built_in:\s+return "custom"', lo))),
 ("D11.md#fa13b6de4c", "the ten named Scorecard checks exist", all(f'"{w}"' in go for w in want)),
 ("plan #d423178979 (part)", "section is in data_entry_flow.py from 2024.7.0", "class section" not in ha("2024.6.4", "data_entry_flow.py") and "class section" in ha("2024.7.0", "data_entry_flow.py")),
]
for u, t, ok in S:
    print(f"{'holds' if ok else 'CONTRADICTED'}\t{u}\t{t}")
print(f"RESULT contradicted={sum(not ok for *_, ok in S)} statements\nRESULT statements={len(S)} statements\nRESULT thread_factor=1.00")
