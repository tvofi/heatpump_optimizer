import json, os
H = os.environ["HOME"]
d = json.load(open(H + "/FINDINGS.json"))
L = d if isinstance(d, list) else d["findings"]
R = "dev/audit/rounds/round13/D4/"
env = "NODE_PATH=$HOME/pwlane/node_modules PLAYWRIGHT_BROWSERS_PATH=$HOME/.cache/pw-browsers "
def c(name, args): return env + f'sh "$HOME/rerun-D4-3/runlog.sh" {name} node {R}{args}'
pm = {"01": ("tooltip_eur_worst_error", "tooltip_price"), "02": ("dot_decimals_in_comma_locales", "tile_comma"),
      "03": ("legend_gap_max", "legend_swatch"), "04": ("bar_start_spread_max", "receipt_bars"),
      "05": ("lowercased_nouns_de", "receipt_case"), "06": ("amount_split_375", "receipt_nowrap"),
      "07": ("replay_axis_px_1280", "replay_cap"), "08": ("away_field_props_differ_dark", "away_field"),
      "09": ("percent_styles_en", "pct_style")}
tw = {"71": ("whatif_min_ratio", "m3_theme_contrast.mjs"), "72": ("chart_fail_count", "m3_theme_contrast.mjs"),
      "73": ("svg_sub12_count", "m3_svg_and_consistency.mjs"), "74": ("savings_pct_view_mismatches", "m3_svg_and_consistency.mjs"),
      "75": ("banner_divergent_props", "m3_svg_and_consistency.mjs")}
for f in L:
    n = f["id"].rsplit("-", 1)[1]
    tol = f["evidence"]["tolerance"]
    if n in pm:
        m, p = pm[n]
        jb = {"run": c(f"run{n}", "s3/findings.mjs"), "perturb": c(f"pert{n}", f"s3/findings.mjs --patch {p}")}
    elif n == "10":
        m = "vacuous_states"
        jb = {"run": c("run10", "s3/drift_reach.mjs"), "perturb": c("pert10", "s3/drift_reach.mjs --unfold --live-svg")}
    else:
        m, s = tw[n]
        jb = {"run": c(f"run{n}", f"s3-twin/{s}")}
    jb.update(metric=m, tolerance=tol)
    f["judge_batch"] = jb
json.dump(L, open(H + "/rerun-D4-3/INPUT.json", "w"), indent=1)
json.dump(L[:10], open(H + "/work/shard1.json", "w"))
json.dump(L[10:], open(H + "/work/shard2.json", "w"))
print(len(L))
