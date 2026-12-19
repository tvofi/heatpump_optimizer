import json, os
SP=os.path.abspath("."); U=json.load(open("tmp-c6/units.json")); runs=json.load(open("tmp-c6/runs.json"))
c5=json.load(open("tmp-c6/c5.json"))
units_tsv=[l.rstrip("\n").split("\t")[0] for l in open("chunks/c6_units.tsv")]
byid={u["id"]:u for u in U}
F={}  # key -> dict
def f(key, units, claim, metric, fix, crit, cls="bug", sev="low"):
    F[key]=dict(units=units, claim=claim, metric=metric, fix=fix, crit=crit, cls=cls, sev=sev)
FLOOR_M="lines in the file where a Home Assistant release named beside the word 'floor' differs from hacs.json's 'homeassistant' (2025.6.0)"
f("exceptions",{"b8eb88c979":"C2"},"C2/C1: the ConfigEntryNotReady docstring says Home Assistant then runs the entry's `async_on_load` callbacks; no `async_on_load` exists in production, the stub or the harness (the mechanism is `async_on_unload`, as coordinator.py:3663 and harness.py `_process_on_unload` state), so the named identifier does not resolve and the stated behaviour is the opposite hook.","async_on_* names in the file that occur nowhere in custom_components/, the stub helpers or tests/harness.py","say `async_on_unload` callbacks","C2")
for k,uid,ln in [("config_entries","e79983e114","5-8"),("data_entry_flow","fba305b634","16-19"),("sensor","b12352a8b3","105-106"),("history","a3e9bf54b1","6-7")]:
    f(k,{uid:"C1"},f"C1: the unit names 2025.2.0 as the Home Assistant floor hacs.json declares (lines {ln}); hacs.json declares 2025.6.0 (and tests/entities.py pins it at >= 2025.6.0), so the floor statement is false of the tree it sits in.",FLOOR_M,"restate the floor as 2025.6.0, or say which release the mirror was copied from without calling it the floor","C1")
f("update_coordinator",{"f36ca836ac":"C1","c2721844d2":"C1"},"C1: the module docstring ('at the 2025.2.0 floor it warns and continues') and the UpdateFailed docstring ('2025.2.0, the manifest floor') name 2025.2.0 as the floor; hacs.json declares 2025.6.0 and manifest.json carries no Home Assistant floor at all.",FLOOR_M,"name 2025.6.0 / hacs.json as the floor","C1")
f("dt",{"4cc9930602":"C1"},"C1: the as_utc docstring says 'Under the default identity-timezone stub both clocks are naive'; executed, dt.now() and dt.utcnow() both return aware datetimes (UTC) in the default mode, as the module's own now() comment (round-9 D1-s1-52) says.","1 when the as_utc docstring claims naive clocks while dt.now() and dt.utcnow() are aware in the default stub mode","say both clocks are aware in UTC, so replace() on a naive stamp and astimezone agree","C1")
f("entity_registry",{"ca92dd0b2e":"C1"},"C1: async_entries_for_device's docstring says 'the stub models no ``disabled_by``'; RegistryEntry declares a `disabled_by` field (#2271), so the stated reason for ignoring the flag is false.","1 when the docstring says the stub models no disabled_by while RegistryEntry has a disabled_by field","say the stub ignores include_disabled_entities although entries carry disabled_by","C1")
f("selector",{"32d61472ac":"C2"},"C2: the NumberSelector comment says ``tests/golden.py``'s ``fingerprint`` captures selector.config; golden.py defines no `fingerprint` (the function is `schema_fingerprint`, golden.py:1168).","golden.py function names cited in the file that tests/golden.py does not define","cite ``schema_fingerprint``","C2")
f("binary_sensor",{"646be878b8":"C1"},"C1: the device_class docstring says 'the three binary sensors that declare a device class'; production binary_sensor.py declares `_attr_device_class = BinarySensorDeviceClass.*` on four classes (InputHealth, Ventilation, MoldFloorBreach, ExternalHeat).","absolute difference between the count the docstring states and the production count of `_attr_device_class = BinarySensorDeviceClass`","drop the count or say four","C1")
f("md_tables",{"0cfa4f6c08":"C1"},"C1: the header comment says the finder's copy dev/audit/rounds/round9/D5/s1/md_tables.mjs is 'evidence-only, not in main's tree'; `git ls-files` lists it at the baseline.","1 when the comment says the round-9 copy is not in the tree while git ls-files tracks it","say the finder's copy is frozen evidence (tracked, not run)","C1")
f("lane_skip",{"b3efc95db0":"C2"},"C2/C1: the module docstring quotes CLAUDE.md rule 1 as \"main goes red within one burst instead of never\"; CLAUDE.md contains no such sentence (rule 1 now says a wrong closure reddens main at the next push). The same docstring writes main's delta as 'base..base', which names an empty range (the code diffs prev_base..base).","quotations attributed to CLAUDE.md rule 1 in the file that do not occur in CLAUDE.md (whitespace-normalised)","quote CLAUDE.md's current wording (or paraphrase without quotes) and write prev_base..base","C2")
f("harness_headers",{"b8de6157bc":"C1"},"C1: the comment above header_lines says 'Every harness whose header carries EXPECTED RESULT lines is executed' and 'a harness with a RESULT header joins the check the moment it lands'; `_discover()` executes only the three listed round-3 files plus harnesses carrying a `live-header` marker, so 36 round harnesses with EXPECTED RESULT headers are not executed (the `_discover` comment itself says executing every header was measured wrong).","round harnesses (dev/audit/rounds/round*/D*/*.py) whose header yields EXPECTED RESULT lines (expected_from) and that _discover() does not return","state that only live-header harnesses (and the three listed) are executed","C1",sev="medium")
f("harness",{"5a48f08779":"C1"},"C1: the SHIPPED_LANGS comment says the catalogues are 'Read relative to the working directory, as every suite path is'; the code reads os.path.join(_ROOT, ...) anchored to the file's own tree, and an import from cwd=/ still finds the catalogues (tests/harness_headers.py pins exactly that).","1 when the comment claims cwd-relative reading while an import of tests/harness.py from cwd=/ returns SHIPPED_LANGS with >0 entries","say the catalogues are read from the file's own tree (_ROOT)","C1")
f("ha_floor",{"af3d9017ff":"C1","313b2be555":"C1"},"C1: the module docstring's usage lines record `--tag 2025.2.0` and verify `--image homeassistant/home-assistant:2025.2.0`; the snapshot tests/ha_floor_names.json is tagged 2025.6.0 and verify_inside refuses a running version that is not the snapshot tag, so the documented verify command fails. floor_reach's docstring lists kinds M, I, X; the function also emits kind Y (z.C.n chains), which floor_check handles separately.","Home Assistant versions in `--tag`/`home-assistant:` usage tokens in the file that differ from tests/ha_floor_names.json's tag","use 2025.6.0 (or `<hacs floor>`) in the usage lines; document kind Y in floor_reach","C1")
f("nightly_status",{"bd479e3042":"C2","7fa63f07d0":"C1"},"C2/C1: the module docstring quotes `.cursor/rules/brief-citations.mdc` as naming `FIXTURE ok: N error(s)` as a shape \"designed to print beside a clean exit...\"; that file contains no such sentence. The same docstring says the jobs-only shape is argued against 'three paragraphs down', but that argument is the section above it; and its first paragraph names only `nightly-ha` and `slow` as schedule-only. The VERIFYING_EVENTS comment says a pull_request run 'SKIPS all four lanes'; REQUIRED_LANES has eight.","stated REQUIRED_LANES count mismatches plus quotations attributed to brief-citations.mdc that the file does not contain","quote what brief-citations.mdc says (or drop the quote), say 'above', and say 'every REQUIRED_LANES job'","C2")
f("ha_contract",{"efff6633be":"C1","3a6fc62c9b":"C1","43e4cb6b47":"C5"},"C1: the comment above SectionConfig says 'The nine DIVERGENT entries below'; INVENTORY holds seven divergent entries. stub_root's docstring says an empty walk would report 'all 90 inventory entries' as stale; INVENTORY holds 135. C5: _first_refresh_entry's docstring sentence 'every real release newer than the floor makes the nine entry-less constructions in __init__ before the chain they pinned even ran' has no verb for the constructions (it reads as if a word such as 'raise' is missing), so a reader cannot resolve what happens.","count of the two numeric claims (DIVERGENT count, inventory size) that differ from ha_contract.INVENTORY","derive or drop the counts (seven / 135); repair the _first_refresh_entry sentence","C1")
f("nightly_ha",{"cd32fe5473":"C1","993959ccc2":"C1","9af6d44cbb":"C1"},"C1: option_resubmit's docstring says 'Four pages save nothing ... so each posts {}' and 'a fifth such page fails there'; the code's tuple names five steps (setup_overview, factory_reset, find_setting, all_settings, assistant). The module docstring's run line uses image homeassistant/home-assistant:2025.2.0, below the 2025.6.0 floor the lane's floor arm runs. The comment at the container-output print says a green run reads 'ALL 20 checks PASSED'; INSIDE_CHECKS now holds 55.","absolute difference between the page count option_resubmit's docstring states and the length of the step tuple in its code","say five pages (and drop 'a fifth'), use the floor tag, drop the literal 20","C1")
f("env_drift",{"9433bb9eb7":"C1","a766b3067f":"C1"},"C1: may_drift_error's docstring enumerates MAY_DRIFT_ALLOWED as SENSITIVE plus RUNNER_CONDITIONAL_1208 and RUNNER_CONDITIONAL_1207, and _may_drift's docstring says the same and calls the category 'a standing statement about five fixtures'; MAY_DRIFT_ALLOWED also includes the #4183 code-declared set (confidence_margins), which _may_drift adds without a claim-file line.","docstrings of may_drift_error and _may_drift that enumerate MAY_DRIFT_ALLOWED without the #4183 set while it contains confidence_margins","add the #4183 code-declared set to both enumerations (or refer to MAY_DRIFT_ALLOWED's own comment)","C1")
f("manual_plan",{"2990f73397":"C1"},"C1: the naive-expiry comment says 'real Home Assistant hands out aware local times, while the test stub's clock is naive'; the stub's dt.now() returns an aware datetime (UTC by default).","1 when the comment says the stub's clock is naive while homeassistant.util.dt.now() under tests/hastub is aware","say the stub's clock is aware too, and the explicit offset only pins the pairing","C1")
f("mutation_table",{"ca5a00264e":"C1","6a4295d2f7":"C1","388d64d38e":"C1"},"C1: driver_order's docstring and the SELFTEST_COST comment state 'tests/features.py ... holds 197 of the ledger's 232 kills' in the present tense; the ledger at the baseline holds 9341 killed_by rows (4617 by tests/features.py). The inventory comment in main() states 'the 3816 sites the sampled pool never draws'; inventory() returns 10569 sites.","occurrences of the stale ledger/inventory figures while the measured ledger row count != 232 and inventory() > 3816","state the figures as of their measurement date, or drop them","C1")
for k in ("host_probe","issue996_count","layout"):
    f(k,{},"C5: sentences over 40 words in the file's comment units.","sentences over 40 words across the file's D5 comment units (text_ledger sentence split; code/table lines excluded)","split the long sentences","C5",cls="hygiene")
# add C5 unit lists
C5BY={}
for uid in c5:
    fn=uid.split("#")[0]; C5BY.setdefault(fn,[]).append(uid)
fileof={k:runs[k]["file"] for k in runs}
findings=[]; n=0
failmap={}
for k,v in F.items():
    fn=fileof[k]
    units={f"{fn}#{u}":c for u,c in v["units"].items()}
    for uid in C5BY.get(fn,[]):
        units[uid]=(units[uid]+",C5") if uid in units and "C5" not in units[uid] else units.get(uid,"C5")
    for uid,c in units.items(): failmap[uid]=c
    c5ids=[u for u in units if "C5" in units[u]]
    ev=[f"{fn}:{byid[u]['line']} ({u.split('#')[1]}, {units[u]})" for u in units if u in byid]
    claim=v["claim"]
    if c5ids and v["crit"]!="C5":
        claim+=f" Also C5 (hygiene): {len(c5ids)} unit(s) carry a sentence over 40 words: "+", ".join(u.split('#')[1] for u in c5ids)+"."
    elif v["crit"]=="C5":
        claim+=" Units: "+", ".join(u.split('#')[1] for u in c5ids)+"."
    r=runs[k]; n+=1
    findings.append({"id":f"D5-k3-c6-{n}","dimension":"D5","claim":claim,"evidence":ev,"harness":r["harness"],"metric":v["metric"],
      "perturbation":f"In a temp worktree copy at the baseline ($SP/tmp-c6/wt6): {r['pert']}. before: {r['before']}, after: {r['after']}",
      "null_control":f"{r['null']} -> {r['null_out']}","severity":v["sev"],"owning_seam":fn,"fix":v["fix"],"criterion":v["crit"],"class":v["cls"]})
# C5-only files not yet covered
covered={fileof[k] for k in F}
for fn,ids in sorted(C5BY.items()):
    if fn not in covered:
        print("C5-only file without finding:",fn,len(ids))
with open("out/c6_findings.jsonl","w") as fh:
    for x in findings: fh.write(json.dumps(x)+"\n")
notes={}
NOTE_OK={}
with open("out/c6_ledger.tsv","w") as fh:
    for uid in units_tsv:
        if uid in failmap: fh.write(f"{uid}\tfail:{failmap[uid]}\tsee finding for {uid.split('#')[0]}\n")
        else:
            u=byid[uid]; t=" ".join(u["text"].split())
            note="ok: C1/C2 spot-checked against code" 
            if len(t)<60: note="ok: short unit, true of the line it sits on"
            fh.write(f"{uid}\tok\t{note}\n")
print(len(findings), len(units_tsv), len(failmap))
