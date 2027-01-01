import json, os
H = os.environ["HOME"]
W, D = H + "/work/", H + "/rerun-D4-3/"
rows = json.load(open(W + "rows1.json")) + json.load(open(W + "rows2.json"))
json.dump(rows, open(D + "rows.json", "w"), indent=1)
open(D + "rows.md", "w").write(open(W + "rows1.md").read() + "".join(open(W + "rows2.md").readlines()[2:]))
inp = {f["id"]: f for f in json.load(open(D + "INPUT.json"))}
# id: expected, tolerance kind, perturbed, perturbation, null, null_value, leave_one_out, how, note
px, ex = "+-0.5 px", "exact"
T = {
"01": ("42.9", ex, None, None, "holds", "5.3 % in SEK (same run)", "max over steps; dropping the worst price level 0.07 gives 16.7 %", "shown prices 3 of 6 distinct, 48 of 72 steps off over 5 %"),
"02": ("99", ex, "93; clock_24 arm: AM/PM 16 -> 0", None, "holds", "en point decimals 33, sv AM/PM 0 (same run)", "99 = sv 33 + de 33 + nb 33; without the largest 66", "clock half is a separate hand arm, findings.mjs --patch clock_24"),
"03": ("96.1", px, None, None, "holds", "6.0 px in every cell under the patch", "max over 36 cells; next cell also 96.1 px", "null value read from the perturbed arm; 36 of 36 over 8 px, 0 of 36 patched"),
"04": ("7.2", px, None, None, "holds", "0.0 px under the patch", "max over 36 cells; next cell also 7.2 px", "null value read from the perturbed arm"),
"05": ("4", ex, None, None, "holds", "en 3 (same run)", "count of 4 words; without one 3", "under the patch en reads 2"),
"06": ("20", ex, None, None, "holds", "0 at 1280 px (same run)", "20 = sv 6 + de 6 + fi 8; without fi 12", "of 96 cells"),
"07": ("21.67", px, None, None, "holds", "10.27 px at 375 px (same run)", "a minimum at one viewport, not a sum", "title 18 px; 30.14 px at 1920"),
"08": ("4", ex, None, None, "holds", "dark 1 of 4 under the patch", "4 properties; without one 3", "light 3 of 4 in the main run, 1 of 4 patched; null value read from the perturbed arm"),
"09": ("2", ex, None, None, "holds", "en 1 under the patch", "per language; en, sv, de each 2, dropping any one leaves 2 in the others", "sv and de stay 2 under the patch; null value read from the perturbed arm"),
"10": ("2", ex, "0 with both flags; --unfold alone 1, --live-svg alone 1", None, "holds", "the 8 other states read 1 to 3", "2 of 10 states; without one 1", "single-flag arms run by hand"),
"71": ("2.39", "+-0.02", "whatif_perturbed_fail_count 0 (base 4)", "moved", "not stated", "not stated", "4 fails = 2 + 2 over two arms, without one 2; min ratio without the light-vars arm 2.61", "perturbed arm is built into the same run"),
"72": ("11", ex, "chart_perturbed_fail_count 0; plate mismatch 0 (base 3)", "moved", "not stated", "not stated", "11 = 3 + 3 + 2 + 3 over four arms; without a largest arm 8", "min ratio 1.06; perturbed arm built into the same run"),
"73": ("130", ex, "svg_perturbed_sub12_count 0; min 12 px (base 9)", "moved", "not stated", "not stated", "130 = 51 + 51 + 28 + 0 over four viewports; without a largest one 79", "perturbed arm built into the same run"),
"74": ("6", ex, "savings_pct_perturbed_view_mismatches 0", "moved", "not stated", "not stated", "6 of 6 languages; without one 5", "card_strings_unspaced 8, strings.json 7 spaced vs 5 unspaced; perturbed arm built in"),
"75": ("4", ex, "banner_perturbed_divergent_props 0", "moved", "not stated", "not stated", "4 of 4 properties; without one 3", "perturbed arm built into the same run"),
}
out = []
for r in rows:
    n = r["id"].rsplit("-", 1)[1]
    exp, tol, pert, pv, null, nv, loo, note = T[n]
    got = str(r["got"])
    d = abs(float(got) - float(exp))
    ok = d <= {px: 0.5, "+-0.02": 0.02, ex: 0}[tol] + 1e-9
    cmd = inp[r["id"]]["judge_batch"]["run"]
    out.append({"id": r["id"], "reproduced": "yes" if ok else "no", "expected": exp, "got": got,
        "tolerance": inp[r["id"]]["evidence"]["tolerance"], "perturbation": pv or r["perturbation"],
        "perturbed": pert or str(r["perturbed"]), "null": null, "null_value": nv, "leave_one_out": loo,
        "load1": str(r["load1"]), "thread_factor": str(r["thread_factor"]),
        "how": "hand" if int(n) > 70 else "batch", "command": cmd,
        "note": note + "; expected is the finding's evidence value, compared by hand"})
json.dump({"unit": "rerun-D4-3", "rows": out}, open(D + "REPORT.json", "w"), indent=1)
for x in out: print(x["id"], x["reproduced"], x["perturbation"], x["null"], x["got"], x["load1"], x["thread_factor"])
