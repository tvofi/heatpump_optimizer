"""build_table.py <census.tsv> <facts dir> <tree> <table.tsv>: one verdict row per census item. The bar of the brief, applied in this order:
 1 a named measurement (M) or a hand ruling (H) on the item; 2 serves only a house that stores zone groups: nothing at v11.1.0 writes them, so (b)
 fails today (engine: MERGE, stored schema: UNPROVEN); 3 the reader's flag, verified in code: DEAD/TRIVIAL REMOVE, DUP/PARALLEL MERGE;
 4 reason 'measured budget' with no number of its own: UNPROVEN; 5 reason none found: REMOVE when nothing is lost, else UNPROVEN; 6 KEEP: a general
 reason and a crash, wrong value or wrong write without it (argued from the code, column basis=code) or measured (basis=measured)."""
import ast, csv, collections, pathlib, re, sys
census, facts, tree, out = map(pathlib.Path, sys.argv[1:5])
P = tree / "custom_components/heatpump_optimizer"
C = [r for r in csv.reader(census.open(), delimiter="\t", quoting=csv.QUOTE_NONE) if r[2] not in ("def~", "class~")]
F = collections.defaultdict(list)
for f in sorted(facts.glob("*.tsv")):
    for r in csv.reader(f.open(), delimiter="\t", quoting=csv.QUOTE_NONE): F[(r[0], r[1], r[2])].append(r)
def br(n):
    return sum(isinstance(x, (ast.If, ast.IfExp, ast.While)) for x in ast.walk(n)) + sum(len(x.values) - 1 for x in ast.walk(n) if isinstance(x, ast.BoolOp)) \
        + sum(len(x.ifs) for x in ast.walk(n) if isinstance(x, ast.comprehension))
B = {}
for m in {r[0] for r in C}:
    for n in ast.walk(ast.parse((P / f"{m}.py").read_text())):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): B[(m, n.lineno, n.name)] = br(n)
# measurements: key -> (in, out, null, verdict, term, general rule)
LAW = ("cost 51.71 / 13.18 (flow 30 C, one zone winter / two zones shoulder)", "56.22 (+8.73%) / 14.58 (+10.63%); cold 0.98 K h more", "0.00% / 0.39%", "KEEP", "regret, operation", "is the general rule; keep one law, one gate")
CERT = ("direct_excess_kw calls 0 (two zones), 435 (one zone)", "107654, 3351; plans the same", "calls 0; CPU 2.10 to 2.48 s (+18%), 0.104 to 0.179 s (+72%); null 0.3%, 8%", "@CERT", "none (D9 budget)", "put the gate inside direct_excess_kw, once")
BES = ("hot-water shortfall base; cost 143.56 / 117.96", "+3.9 / +7.1 / +17.7 K h, coldest tap 2.3 to 6.6 K lower", "0.01 K h", "KEEP", "operation (missed hot water)", "one name for it: level_kw and beside_kw state one fact two ways")
COPF = ("cost 117.96 / 243.91 (highest derate; and 20 K colder)", "+1.40% / +1.32%; default-derate rows the same", "0.03% / 0.00%", "KEEP", "regret", "carry cop in one record with level_kw, not as a loose argument of ten functions")
COUP = ("cost 58.19 / 63.61 (joined tanks)", "+2.22% / +1.19%; tank off by 6.5 to 22 K", "0.39% / 0.05%", "KEEP", "regret, operation", "is the general rule")
OUTT = ("cost 68.16 / 69.81 (valve, outlet 45 / 40 C)", "+1.85% / -1.33%; clamp binds on no shipped plan", "0.79% / 1.39%", "UNPROVEN", "operation", "one ceiling: min(rating, outlet) through tank_charge_rate")
OUTB = ("8 rows with an outlet limit", "same plans; never binds, also inside the solve", "0", "UNPROVEN", "operation", "the taper dhw_heat_cap_kw already stops at the outlet; keep one of the two")
COMB = ("4 combi rows, heavy draw and drained store", "same plans; the floor never binds", "0", "MERGE", "operation", "one test, inside combi_net_floored_kw, for its three call sites")
TANK = ("function calls of one solve 332806", "366428 (+10.1%); plans the same", "calls 0; CPU 0.151 to 0.150 s, 0.100 to 0.104 s; null 0.149, 0.108 s", "@TANK", "none (D9 budget)", "always dhw_heat_kw")
DEADG = ("50 + 32 rows", "same plans (group G1)", "0", "REMOVE", "none", "")
GRPE = ("same house, two-floor engine: cost 86.05 68.38 58.05", "group engine 86.66 68.86 58.37 (-0.09% to +0.72%); CPU x1.05 to x2.12", "path null up to 0.83%", "MERGE", "generality (0 installs reach it at v11.1.0)", "one engine: legacy houses run as legacy_zone_groups and the two-floor and one-zone twins go, once the CPU is paid")
SCAL = ("50 + 32 rows", "same plans (group G4-identical)", "0", "MERGE", "none", "one store law: _stores_backing for scalar and batch")
M = [  # (module, regex on 'line|kind|name', measurement)
 ("valve_store", r"direct_limits|direct_excess_kw|direct_two_zone_excess|step_two_zone_excess\b(?!.*limits\[2\])", LAW), ("valve_store", r"limits\[2\]", CERT), ("thermal_model", r"^(4172|4217)\|", CERT), ("zone_physics", r"^221\|", CERT),
 ("thermal_model", r"^(3530|4028)\|", LAW),
 ("thermal_model", r"beside_kw\)|level_kw\)|^(3930|4330|2116|2308|3462)\|", BES), ("thermal_model", r"\(cop\)|\(heat_kwh\)|^(2463|2480)\|", COPF),
 ("valve_store", r"crossed_kw|q_x", COUP), ("valve_store", r"^206\|", OUTT),
 ("thermal_model", r"^(2272|2278)\|", OUTB), ("thermal_model", r"^3454\|", TANK), ("thermal_model", r"^(3723|4147)\|", COMB), ("zone_physics", r"^239\|", COMB),
 ("thermal_model", r"^(1258|1660|1469|3397|3434)\|", DEADG), ("valve_store", r"^(329|365|960|988|629)\|", DEADG), ("zone_physics", r"^(349|378|379)\|", DEADG), ("process_plant", r"^222\|.*zones or", DEADG),
 ("away", r"^(367|595|602|623)\|", DEADG), ("heat_energy", r"^(603|608|612|620|633|642|654)\|", DEADG),
 ("wood_fuel", r"^(186|426|536)\|", (*DEADG[:3], "MERGE", "none", "one predicate wood_fuel_priced(type, packing, price, efficiency)")),
 ("thermal_model", r"^1715\|", (*DEADG[:3], "MERGE", "none", "call duty_cycle_realizable")),
 ("valve_store", r"^(957|1044|1081)\|", SCAL), ("zone_physics", r"step_legacy_two_zone\b", GRPE), ("zone_groups", r"legacy_zone_groups", GRPE)]
SLOT = re.compile(r"Actuation|actuation_slot|control_mode|min_flow_share|_read_actuation_slot|^133\|")
SCHEMA = re.compile(r"_read|_check|_lost|_stored|serialize|validate|_adjacency|_entity|_number|_GROUP_ID|_ENTITY_ID|_POSITIVE|_NOT_NEGATIVE|_COMFORT|is_valid_group_id|ZONE_GROUPS_MAX|ZoneGroupSpec|_one_of")
rows = []; seen = collections.Counter()
for m, line, kind, q, name, size, text in C:
    k = (m, line, kind); f = F[k][seen[k]]; seen[k] += 1
    label = f[3]; serves, reason, ev, wo, flag = f[4:9]; key = f"{line}|{kind}|{label}"
    grp = m in ("zone_groups", "zone_physics") or re.search(r"group|nzone", serves + " " + label, re.I) is not None
    hit = next((x for mm, rx, x in M if mm == m and re.search(rx, key)), None); basis = "code"
    if m == "zone_groups" and SLOT.search(key):
        inn, outt, null, v, term, gen = ("0 readers and 0 writers in the tree and on 14 in-flight refs", "50 + 32 rows: same plans (group G2)", "0", "REMOVE", "none", "add it with the stage that acts on it"); basis = "measured"
    elif hit: inn, outt, null, v, term, gen = hit; basis = "measured"
    elif grp and m == "zone_groups" and SCHEMA.search(key):
        inn, outt, null, v, term, gen = "", "", "", "UNPROVEN", "generality (0 installs reach it at v11.1.0)", "none simpler: a stored list needs a parser; proven when the setup flow that writes it lands"
    elif grp: inn, outt, null, v, term, gen = GRPE; basis = "measured as one engine"
    else:
        inn = outt = null = gen = ""; term = {"physics": "operation", "user setting": "generality", "actuator or data safety": "operation", "Home Assistant's contract": "generality", "measured budget": "none (D9 budget)"}.get(reason, "none")
        w = flag.split()[0]
        if w in ("DEAD", "TRIVIAL"): v = "REMOVE"
        elif w in ("DUP", "PARALLEL", "NARROW"): v, gen = "MERGE", flag
        elif w == "MAGIC": v, gen = "UNPROVEN", flag
        elif reason == "measured budget": v = "UNPROVEN"
        elif reason in ("none found", "one failing row"): v = "REMOVE" if re.match(r"nothing|annotation", wo) else "UNPROVEN"
        elif m == "process_plant" and 274 <= int(line) <= 349 and re.search("two_tank|diverter", label): v, gen, term = "MERGE", "one pipe table per layout, read by one drawing loop", "none (drawing only)"
        elif m == "process_plant" or (m == "topology" and int(line) in (767, 903, 905, 933, 947, 1297, 1331)): v, gen, term = "UNPROVEN", "a drawing or a label only: no effect the bar names", "none (drawing only)"
        else: v = "KEEP"
    if kind in ("def", "class"): b = B.get((m, int(line), q.split(".")[-1]), 0)
    elif kind == "cond": b = 1 + len(re.findall(r"\b(?:and|or)\b", name))
    else: b = 0
    rows.append([f"{m}.py", line, kind, label, serves, reason, ev, term, inn, outt, null, basis, wo, size, b, gen or ("-" if v == "KEEP" else flag), v])
import json
V = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
FIX = {("valve_store.py", "1069"): ("MERGE", "read p.slab_fed_direct; drop the argument direct"), ("thermal_model.py", "2070"): ("MERGE", "one named record for the tracks: the alias covers two column orders")}
for r in rows:
    if (r[0], r[1]) in FIX: r[-1], r[-2] = FIX[(r[0], r[1])]
    if r[-1] == "REMOVE" and r[2] == "param": r[-2] = "drop the default (heat_energy: the override) that no product caller uses; the value stays"
    if r[-1] == "REMOVE" and (r[0], r[1]) in {("thermal_model.py", "1469"), ("thermal_model.py", "1660"), ("valve_store.py", "629")}: r[-2] = "drop the one operand that is implied; the rest of the condition stays"
    if r[-1].startswith("@"): r[-1] = V.get(r[-1], "UNPROVEN")
H = "file line kind item serves reason evidence term_0018 with_item without_item null basis what_happens_without lines branches general_rule verdict".split()
with out.open("w") as fh:
    fh.write("\t".join(H) + "\n"); [fh.write("\t".join(str(x).replace("\t", " ") for x in r) + "\n") for r in rows]
print("examined", len(rows), "census", len(C), collections.Counter(r[-1] for r in rows))
for m in sorted({r[0] for r in rows}): print(m, dict(collections.Counter(r[-1] for r in rows if r[0] == m)))
if "-v" in sys.argv:
    for r in rows:
        if r[0][:5] in ("heat_", "topol", "proce", "wood_", "away."): print("|".join([r[0][:9], r[1], r[2], r[3][:62], r[5][:9], r[12][:55], r[-1][:4], r[11][:4]]))
