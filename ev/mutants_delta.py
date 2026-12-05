import subprocess, sys, pathlib
WT = pathlib.Path(sys.argv[1]); which = sys.argv[2]
N="custom_components/heatpump_optimizer/notifier.py"; LG="custom_components/heatpump_optimizer/ledger.py"
WF="custom_components/heatpump_optimizer/wood_fuel.py"; C="custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
PY="bash -c 'PYTHONPATH=tests/hastub python3 tests/features_surface.py'"
JS="node tests/card.mjs"
M = {
 "NULL_py": (N, '# the month row\'s own label', '# the month row\'s  own label', PY),
 "r1_receipt_label_from_payload": (N, '(saving or {}).get("saving_wood_cost")', '__import__("heatpump_optimizer.wood_fuel", fromlist=["x"]).saving_wood_cost(data)', PY),
 "r2_receipt_label_dropped": (N, '(saving or {}).get("saving_wood_cost")', 'None', PY),
 "m2_fuel_unscaled": (LG, '["sek"] * factor', '["sek"]', PY),
 "m4_basis_every_booking": (LG, 'if first and pending.get("wood_heated")', 'if pending.get("wood_heated")', PY),
 "m11_no_tank_top": (WF, '            and config.get(CONF_WOOD_TANK_TOP_ENTITY) and _detecting(config)):', '            and _detecting(config)):', PY),
 "NULL_js": (C, '// One note per label the rows carry, each month badged by its own.', '// One note per label the rows carry,  each month badged by its own.', JS),
 "c1_receipt_from_sensor": (C, 'const wood = woodNoteKey(row);', 'const wood = woodNoteKey({ saving_wood_cost: st.attributes.saving_wood_cost });', JS),
 "c2_no_badge": (C, 'const unpriced = row.saving_wood_cost === "not_counted"', 'const unpriced = false', JS),
 "c3_page_note_estimated_only": (C, 'const woodNote = ["estimated", "not_counted"]', 'const woodNote = ["estimated"]', JS),
 "c4_notcounted_key_empty": (C, 'return cost === "not_counted" ? "savings.wood_note" : "";', 'return "";', JS),
 "c5_receipt_withheld_no_note": (C, '      : wood\n        ? `<div class="receipt-sub receipt-wood-note">', '      : false\n        ? `<div class="receipt-sub receipt-wood-note">', JS),
 "c6_receipt_saved_no_note": (C, '}))}</div>${wood\n', '}))}</div>${false\n', JS),
}
f, a, b, cmd = M[which]
p = WT / f; src = p.read_text()
assert src.count(a) == 1, (which, src.count(a))
p.write_text(src.replace(a, b))
try:
    r = subprocess.run(cmd, shell=True, cwd=WT, capture_output=True, text=True, timeout=200)
    tail = (r.stdout + r.stderr).strip().splitlines()[-1:] 
    fails = [l for l in (r.stdout+r.stderr).splitlines() if 'FAIL' in l][:3]
    print(f"{'KILLED' if r.returncode else 'SURVIVED'} {which} rc={r.returncode} :: {tail} :: {fails}")
finally:
    p.write_text(src)
