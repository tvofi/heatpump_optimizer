"""big_arms.py <card.js>: the whole-mechanism arms for drawing_ablate.mjs, as text edits (each old text occurs once)."""
import json, sys
S = open(sys.argv[1]).read()
def between(a, b, new=""):  # from a up to, not including, b
    i = S.index(a); assert S.count(a) == 1, a; j = S.index(b, i + 1); return [S[i:j], new]
arms = []
def arm(kind, fn, *edits): arms.append({"kind": kind, "fn": fn, "edits": [e for e in edits]})
M = "processInsertManifolds"; T = "processTagRouting"
s1 = between("  // 1) two_tank_4way + combi: split", "  // 2) single_tank_valve + combi")
s2 = between("  const jBufTop = junctions.find((j) => j.id === \"j_buf_top\");\n  if (jBufTop && (isVuds", "  // 3) If j_buf_bot has degree > 4")
s3 = between("  const jBufBot = junctions.find((j) => j.id === \"j_buf_bot\");\n  if (jBufBot && (degOf", "  // 4) Carry dr-12(d)")
s4 = between("  const jRetMv = junctions.find((j) => j.id === \"j_return_mixing_valve\");\n  if (jRetMv && degOf", "  // 5) Guarantee no remaining")
s5 = between("  for (const j of [...junctions]) {\n    if (degOf(j.id) <= 4) continue;", "}\n\n/**\n * Assign deterministic")
ca = between("  // Catch-all: guarantee fanInOut === 1", "  // Paired-tee splits")
arm("B1 split 1 (two tanks + combi)", M, s1)
arm("B2 split 2a+2b (top tee)", M, s2)
arm("B3 split 3 (bottom tee)", M, s3)
arm("B4 split 4+4b (valve return tee)", M, s4)
arm("B5 split 5 (degree bound)", M, s5)
arm("B6 splits 3 and 4, split 5 alone bounds", M, s3, s4)
arm("B7 all five splits", M, s1, s2, s3, s4, s5)
arm("B8 catch-all tee", M, ca)
arm("B9 named nozzle tees, catch-all alone", M, between("  for (const [ref, teeId, side, lane] of named) {", "  // Catch-all"))
arm("B10 all manifold work", "processNetwork", ["  processInsertManifolds(plant, parts, junctions, segs, add);", ""] if S.count("  processInsertManifolds(plant, parts, junctions, segs, add);") == 1 else ["\nfunction processInsertManifolds(plant, parts, junctions, segs, add) {", "\nfunction processInsertManifolds(plant, parts, junctions, segs, add) { return;"])
arm("B11 joined tanks: j_c already-teed branch", "processCouple", between("  if (jc && jbb && hasSeg(segs, jc.id, bottoms[0])", "  // Option B `buffer_bottom` joined"))
arm("B12 joined tanks: j_bottom branch", "processCouple", between("  if (jRetMv && jBufBot && hasSeg(segs, jRetMv.id, bottoms[0])", "  let tee = junctions.find((j) => bottoms.every"))
arm("B13 joined tanks: the old generic tee and j_inlet", "processCouple", between("  let tee = junctions.find((j) => bottoms.every", "}\n\n/**\n * Interpose manifold"))
arm("B14 every hint of the rules table", T, ["      if (matchOne(s.from, f) && matchOne(s.to, t)) Object.assign(s, props);", ""])
arm("B15 every junction anchor of the table", T, ["  for (const [id, props] of jTable) setJ(id, props);", ""])
arm("B16 all routing tags", T, ["\nfunction processTagRouting(plant, parts, junctions, segs) {", "\nfunction processTagRouting(plant, parts, junctions, segs) { return;"])
arm("B17 trailing per-pipe overrides after the table", T, between("    if (s.from === \"dhw_tank.coil_out\" && (s.to === \"j_hp_return\"", "  }\n}\n\n/** The node a segment end"))
arm("NULL-PLANT needless branch", T, ["  const hasWood = parts.has(\"wood_tank\");\n  const hasBufStored", "  const hasWood = parts.has(\"wood_tank\") || (parts.has(\"wood_boiler\") && !parts.has(\"heat_pump\"));\n  const hasBufStored"])
json.dump(arms, open(sys.argv[2], "w")); print(len(arms))
