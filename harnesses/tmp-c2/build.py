import json, collections, re
SP = "/tmp/claude-0/-home-user-heatpump-optimizer/bc152de2-d7fa-5c5a-8ed8-97cd8b2e7127/scratchpad"
units = [l.rstrip("\n").split("\t") for l in open(f"{SP}/chunks/c2_units.tsv")]
c5 = collections.defaultdict(list)
for l in open(f"{SP}/tmp-c2/c5list.tsv"):
    uid, line, n, head = l.rstrip("\n").split("\t"); c5[uid].append(int(n))
special = {
 "custom_components/heatpump_optimizer/inputs.py#9eb7252b86": ("C1", "says it reports the same readings as details(); a quiet stale reading is in problem_entity_ids but not in details()"),
 "custom_components/heatpump_optimizer/heat_price.py#467c5d1e13": ("C1", "'Hot water keeps the bare dhw_cop' contradicts dhw_heat_cops (derated by partload_at) which coordinator.py:4938 publishes"),
 "tools/audit/seat/plan_table.py#edc3e23673": ("C2", "names gen_table_rev3.py, absent from the tree"),
 "tools/audit/prepare_baseline.sh#e661a0cc0a": ("C2", "tests/entities.py:12140 is unrelated code; the RELEASE_NOTES read is at :26141"),
 "tools/audit/prepare_baseline.sh#32bf6e10c0": ("C1", "'read three times below': $ISOLATED_DIMS is read four times (lines 254, 295, 301, 309)"),
 "tools/audit/machinery_ratchet.py#9ede06e053": ("C1", "'the base reads 3 of 4' but the window is w=5 and the check reads 3 nonproduction of 5"),
 "tools/audit/carry_audit.py#2565f8c976": ("C5", "'(the sweep's own.py)' is an undefined term no reader of the code can resolve"),
}
rows = []
for uid, line, kind, text in units:
    crit = []; note = []
    if uid in special:
        crit.append(special[uid][0]); note.append(special[uid][1])
    if uid in c5:
        if "C5" not in crit: crit.append("C5")
        note.append("sentence(s) of %s words (>40)" % ",".join(map(str, sorted(c5[uid]))))
    if crit:
        rows.append((uid, "fail:" + "+".join(crit), "; ".join(note)))
    else:
        t = text.strip()
        if re.fullmatch(r"#\s*(mut|ret):\S+", t): n = "mutant marker; its name is referenced by the self-test"
        elif "noqa" in t and len(t) < 90: n = "lint directive with its reason"
        elif re.fullmatch(r"#\s*-{2,}.*", t) or re.fullmatch(r"#\s*-+\s*\w[\w\s()'-]*-*", t): n = "section divider"
        elif kind == "docstring": n = "read against the function/module body; true, names resolve"
        else: n = "read against the adjacent code; true, names resolve"
        rows.append((uid, "ok", n))
with open(f"{SP}/out/c2_ledger.tsv", "w") as f:
    for r in rows: f.write("\t".join(r) + "\n")
print(len(rows), sum(r[1] != "ok" for r in rows))
json.dump({u: v for u, v in c5.items()}, open(f"{SP}/tmp-c2/c5map.json", "w"))
