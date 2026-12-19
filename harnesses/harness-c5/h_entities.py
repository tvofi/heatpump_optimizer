"""D5-k3-c5 entities.py: count comment claims the tree contradicts (stale counts, paths, file:line refs).
usage (from the worktree root): python3 <this> [path-to-entities.py]   -- prints one integer.
Key: each listed claim counts 1 while its comment text is present AND the tree predicate contradicts it."""
import os, re, sys
ent = sys.argv[1] if len(sys.argv) > 1 else "tests/entities.py"
t = open(ent, encoding="utf-8").read()
langs = [p for p in os.listdir("custom_components/heatpump_optimizer/translations") if p.endswith(".json")]
cats = 1 + len(langs)                       # strings.json + every shipped translation the code loops
plat = re.search(r"PLATFORMS: Final = \[(.*?)\]", open("custom_components/heatpump_optimizer/const.py").read(), re.S).group(1).count('"') // 2
m = re.search(r"# Round trip: set all four.*?_sig_values = \{(.*?)\n\}", t, re.S)
sig = m.group(1).count("const.CONF_") if m else 4
def line(p, n):
    L = open(p, encoding="utf-8").read().splitlines(); return L[n - 1] if n <= len(L) else ""
claims = [
    ("in all three files." in t and cats != 3),
    ("only compares the three files" in t and cats != 3),
    ("covers all three files" in t and cats != 3),
    ("in all three string files" in t and cats != 3),
    ("English and Swedish name sorts" in t and len(langs) > 2),
    ("pins every family in both languages" in t and len(langs) > 2),
    ("Read sv.json, the catalogue the frontend loads" in t and len(langs) > 2),
    ("on any of the four platforms" in t and plat != 4),
    ("Round trip: set all four" in t and sig != 4),
    ("keeps `docs/HANDOVER.md` out of INERT" in t and not os.path.exists("docs/HANDOVER.md")),
    ('CLAUDE.md under "One living handover"' in t and "One living handover" not in open("CLAUDE.md").read()),
    ("for `docs/HANDOVER.md`: it is what keeps" in t and not os.path.exists("docs/HANDOVER.md")),
    ("`tools/audit/briefs/fixer.md` step 11" in t and not os.path.exists("tools/audit/briefs/fixer.md")),
    ("tools/audit/w5-partition/coverage_tree.sh over" in t and not os.path.exists("tools/audit/w5-partition/coverage_tree.sh")),
    ("dev/audit/rounds/round5/D3/resource_r5.py derived" in t and not os.path.exists("dev/audit/rounds/round5/D3/resource_r5.py")),
    ("resource_r5.py's pair predicate" in t and not os.path.exists("dev/audit/rounds/round5/D3/resource_r5.py")),
    ("`nightly_ha.py:544` sets" in t and "log_file" not in line("tests/nightly_ha.py", 544)),
    ("`thermal_model.py:2683` (`T_room * dt`" in t and "T_room * dt" not in line("custom_components/heatpump_optimizer/thermal_model.py", 2683)),
]
if os.environ.get("NULL"):
    # null control: a sibling count comment that is true -- "the ten checks" (A5 4 + A8 3 + A9 3)
    nm = re.search(r"demand the ten checks.*?A5_INSIDE\)\n    == \{(.*?)\}.*?A8_INSIDE\)\n    == \{(.*?)\}.*?A9_INSIDE\)\n    == \{(.*?)\}", t, re.S)
    print(int(sum(g.count('"') // 2 for g in nm.groups()) != 10)); sys.exit()
print(sum(map(bool, claims)))
