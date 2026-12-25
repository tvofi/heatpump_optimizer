"""python3 table.py <tree> <census.tsv> > table.tsv : one row per census item, joined to its group's record.
Cost: a def's own added lines; one branch per condition. Groups are assigned by scope and item, never by hand per row."""
import ast, csv, pathlib, sys, collections
tree = pathlib.Path(sys.argv[1]) / "custom_components/heatpump_optimizer"
rows = list(csv.DictReader(open(sys.argv[2]), delimiter="\t", quoting=csv.QUOTE_NONE))
NONE = "none measured"
# key: (verdict, serves, reason, 0018 term and effect, what happens without it, simplest general rule, evidence)
G = {
"S-COP": ("REMOVE","slab fits whose heat was not metered","physics","regret: none shown. Admitted fits over 10 % wrong 27 to 26 of 512 (30 min), 33 to 31 (5 min); error after adoption 9.21 to 9.46 % (worse)","18 more good nights adopt; wrong-COP fits of 10-20 % are admitted with and without it","the slab-pair terms and the profile interval already in the gate","sysid/summary.tsv no_T2"),
"S-OUT": ("REMOVE","fits on a mild night with a biased outdoor sensor","physics","regret: none. Over-10 % fits 26 and 26; a 1 K offset never gives a fit over 7 % wrong in any arm; error after adoption 9.35 to 9.46 % (worse)","2 more nights of 512 adopt","none needed","sysid/summary.tsv no_T3"),
"S-CAP": ("REMOVE","adopted fits on an unmetered pump whose weight would pass 0.5","physics","regret: none. It bound 2 of 512 rows; error after adoption 9.46 % both arms","nothing a user sees","the weight from the interval alone","sysid/summary.tsv no_T4"),
"S-SKIP": ("REMOVE","calls with the default scale or offset","none found","none: x*1.0 and x+0.0 are the same bits","nothing","leaves with S-COP and S-OUT","exact/h_more.txt"),
"S-DRIFT": ("KEEP","slab fits under a drifting room sensor","physics","regret (UA the plan runs on): admitted fits over 10 % wrong 47 to 26 of 512 (30 min), 43 to 31 (5 min); worst at -0.02 K/h 51 to 6 %. Cost: 65 good fits refused, mean error after adoption 8.74 to 9.46 %","a night with a drifting sensor can adopt a heat loss 51 % wrong","a fitted drift column with a ridge prior, as identify() has, would replace the second fit and its F test; not measured","sysid/summary.tsv no_T1"),
"S-HOLD": ("UNPROVEN","every slab plant's arm-time check","physics","generality: one solve of the plant's own balance in place of a two-rollout estimate that a slab plant's 5-minute step cannot move (#4699)","the declared night starts from a wrong hold power","already the general rule; _held_state is its thin reader","UNPROVEN list 3 in SUMMARY.md"),
"S-LAW": ("KEEP","every experiment","physics","regret: experiment heat follows the plan's own delivered-heat law (derate and band)","fitted heat differs from the heat the plan is priced on where a derate is set","already the general rule","source"),
"S-NOPUMP": ("MERGE","calls with no pump model: step()'s default HousePlant() and test builders; the coordinator's of_params always sets it","none found","none","nothing in production","make pump a required field; tests build through HousePlant.of_params","exact/h_more.txt (34 builders, none with pump, one in production: a default argument)"),
"S-INT": ("KEEP","installs with an update interval over 30 minutes, or 20","physics","operation: without it a sweep holds 3 of 5 levels at 60 min and 1 at 120; the fit aborts at 90 and has too few samples at 120","experiments fail or lose levels on long intervals","already one rule for all three kinds","draw/h2_late5.txt arm C"),
"S-LASTCMD": ("KEEP","the last command of an experiment on an interval over 30 minutes","actuator or data safety","operation: the last full-power command stands 30 min in place of 60 (probe step 2.0 h against 2.5) or 120 (3.5 h)","up to 1.5 h more at full power than the comfort bound was computed for","ask one question, was a command returned this cycle, and drop the 60-second window","draw/h2_late5.txt arm N"),
"S-LEVEL": ("KEEP","sweeps on an interval other than 30 minutes","physics","operation: 30 minutes a level at 10, 15, 20 and 30 min intervals","levels of uneven length; a wrong count published","already the general rule: time since the first command","draw/h2_late5.txt"),
"S-RUNTXT": ("KEEP","the published result of a probe or sweep","physics","none: text says what really ran","the result names the planned hours, not the run ones","-","source"),
"S-NIGHT": ("UNPROVEN","probe and sweep starts near the end of the cheap night hours","physics","regret: a full-power probe does not run into dear hours; the sweep's own rule widened to the probe","a probe step at the configured maximum in day-price hours","already merged into one rule for both kinds","UNPROVEN list 1 in SUMMARY.md"),
"S-CLOCK": ("MERGE","a stored time ahead of the clock","actuator or data safety","operation: a clock set back does not block experiments for up to the whole wait","an experiment waits until the clock catches up","one owner in drift.py: age of a stamp, or None when ahead (stored_age_seconds); sysid (2 sites) and draw_range.learned_max_kw ask it","source; three inline copies"),
"S-RESUME": ("KEEP","an experiment armed when Home Assistant restarts","Home Assistant's contract","operation: a press survives a restart as the kind that was pressed","the press is lost, or comes back as another kind","-","tests/features_model.py"),
"S-SEED": ("MERGE","one-zone and two-zone plants, seeding the fit","physics","none beyond the older code it replaced","-","HousePlant.of_params(plant).ua and .capacity: the same two numbers, exactly, in both layouts","exact/h_more.txt (0.18, 10 and 0.18, 11 on both sides)"),
"S-FOLLOW": ("UNPROVEN","an armed experiment while the plant is published anew","physics","regret: the fit is seeded from the plant in force (#4456)","a fit seeded from a configured constant after a restart, a heat loss too low","-","UNPROVEN list 4 in SUMMARY.md"),
"F-CODEC": ("KEEP","the debug bundle","measured budget","coverage (evidence for a replay), not regret: a 192-step row is 2701 bytes against 7728 as plain numbers","the bundle's size cut drops about 2.9 times as many rows","one run-length codec shared with debugger.py's trace codec; no helper exists today","exact/h_more.txt"),
"F-IN": ("KEEP","rows read back from storage","actuator or data safety","none on the plan: a bad stored row is dropped whole","a damaged debug store breaks the bundle","input guard","source"),
"F-TWICE": ("MERGE","rows this module itself has just built","none found","none on the plan","nothing: the reader refuses the same fault","encode once, then run the reader's _validate_and_decode on the row: one validator for both directions","source; list of ten repeated tests in SUMMARY"),
"F-TOL": ("MERGE","horizon_summary over rows already encoded or repaired","none found","none","nothing for repaired rows; an in-memory stamp outside 2000-2100 is the one case, and encode_row should refuse it","summarise decoded rows","source"),
"F-LOG": ("KEEP","the debug log and manifest","Home Assistant's contract","none on the plan","one log line and one summary less","-","source"),
"F-LISTEN": ("UNPROVEN","the debugger attached to a coordinator","none found","operation: none; keeps the coordinator from naming the debugger","the coordinator imports the debugger","-","UNPROVEN list 5 in SUMMARY.md"),
"B-JOINT": ("KEEP","installs with internal-gains learning on (off by default)","physics","regret (plant model): day 60 scale error 9.0 to 0.5 %, gains error 0.245 to 0.042 kW, null 0.4 % and 0.007 kW. One-day room error is not better on evening-peaked gains until the defect under Also seen is fixed","heat loss 9 % wrong, gains 0.25 kW wrong, for good","the older pair can retire once the joint fit answers from the first day; see B-PAIR","fabric/report.txt arms A, B"),
"B-LAG": ("KEEP","noisy room sensors","physics","regret (plant model): at 0.1 K white noise day-60 scale error 7.9 to 1.6 % (18 of 18 cells); no effect at 0.05 K and under, or on 0.1 K rounding","a heat loss 8 % low on a noisy sensor","-","fabric/report_noise.txt arms A, D"),
"B-PAIR": ("KEEP","the first 3 days (15-minute interval) to 12 days (60-minute)","physics","regret: day-7 room error 0.069 K against 0.284 K without the older pair","nothing is learned until the joint fit answers","the joint fit with a prior row for the configured plant would answer from day one and replace both; not measured","fabric/report.txt arms A, C"),
"B-GATE": ("KEEP","samples before enough evidence, or after a gap","physics","part of B-JOINT","a slope from no spread","input guard of the fit","fabric/report.txt"),
"B-GAP": ("MERGE","update intervals over 72 minutes","physics","operation: a 90- or 120-minute install can learn","its samples are all refused as gaps","one longest-cycle rule: max(floor, 1.25 x interval), asked by accuracy.pairs_interval (2 h), fabric (1.5 h), buffer cooling (3 h) and hot-water cooling (6 h)","source; four gates, four constants"),
"B-MOVED": ("KEEP","every loss sample","physics","none new: moved from coordinator.py with its values","-","already the general rule: one gate for both loss learners","git: coordinator.py at v11.0.0 lines 1719-1730"),
"B-CEIL": ("KEEP","every gains fold","physics","unowned: one ceiling for two folds","two formulas","already the general rule","source"),
"B-SWAP": ("KEEP","a store whose temperature sensor was changed","actuator or data safety","regret, generality: evidence of another sensor is dropped","a curve, loss or COP learned on the old sensor steers the new one","one table for every sensor and learner; already the general rule","commit 184f5c2283; not ablated"),
"Q-REASON": ("KEEP","steps held by a fuse, silent mode or a quiet window","user setting","operation: the published idle reason names the cap that binds","the card says fuse where silent mode holds the pump","already the general rule: one function for three callers","tests/features_plan.py"),
"Q-FLOOR": ("UNPROVEN","on/off pumps with a silent row","physics","regret, operation: a silent cap under the level the pump can run at no longer plans the whole window off","no heating in the silent window","-","UNPROVEN list 2 in SUMMARY.md"),
"Q-READER": ("KEEP","calls without an input reader","none found","unowned: one reader for live inputs","-","the reader-less default can go once every caller passes one","source"),
"Q-SNAP": ("KEEP","the what-if service","actuator or data safety","operation: one reading for the whole job","inputs change under a running simulation","-","commit 27846be06a"),
"Q-OVER": ("KEEP","saves of quiet or hot-water windows","user setting","operation, product_green: a contradiction is refused by every writer; one already stored does not block other saves","an off window over a hot-water window: missed hot water","already the general rule: one for the options page and the services","tests/entities.py"),
"L-PIECE": ("KEEP","intervals crossing a price step, a month end or a change of PV surplus","physics","coverage: cost is booked at the price each quarter had","an hour's cost booked at its first quarter's price; the last hour of a month in the wrong month","already the general rule","tests/features_plan.py"),
"L-PV": ("KEEP","installs with PV surplus","physics","coverage: covered kWh cost the export price, as the plan prices them","savings on solar hours overstated","already the general rule: pv.paid_price; optimizer.energy_cost still has its own copy (part A1)","source"),
"L-EXACT0": ("REMOVE","intervals with no covered share","none found","none: 7861 of 7861 values the same bits","nothing","energy * (1 - share)","exact/h_exact.txt"),
"L-EXACT1": ("REMOVE","equal prices, one part, or no surplus","none found","none: largest relative difference 1.2e-15","nothing; exact-equality tests need a tolerance","the hours-weighted mean for every case","exact/h_exact.txt"),
"L-NAN": ("KEEP","an interval with an unknown price or fee","actuator or data safety","coverage: an unpriced interval is not booked","NaN in a month's total, which never leaves","input guard; the two fee formulas are needed for it (the take-out moved the ledger's lines)","exact/h_exact.txt"),
"L-FUEL": ("MERGE","months booked before this version","physics","coverage: a month before the mark is shown as unpriced fuel","-","stop writing FUEL_BASIS_META and HYBRID_FUEL_BASIS_META: the new mark is on every month from here on, so the older two decide nothing on new data; read them for stored months only","source; ledger._fuel_columns"),
"L-SOLAR": ("KEEP","steps with a solar-surplus reason partly bought","physics","coverage: only the covered part is called solar","bought kWh counted as solar","-","source"),
"C-COP": None, "C-YIELD": None, "C-MIN": None, "C-BESIDE": None, "C-REFILL": None,
"D-CONTRA": ("MERGE","ceiling stores filled mostly by draws the house's load held down","physics","regret: tops learned over 10 % low 38.9 to 1.4 %, but then the configured maximum is booked: mean band error 11.9 %, against 9.3 % with the median alone","the solver plans with less power than the pump has","learn the second-largest sample (every sample is a lower bound): low 1.1 %, mean band error 1.7 %; replaces the median, this check and _overdrawn","draw/h1.txt, draw/h1q.txt, draw/h1q_spike.txt"),
"D-KEY": ("KEEP","a store with no window, or one keyed to another configured minimum","actuator or data safety","regret: a draw at the floor stays out of the ceiling store in the 4 states where the two answers differ","a floor draw is stored as the pump's top, from a change of settings to the next window","reset the floor when the configured range changes; the branch could then go; not measured","draw/h1.txt part b"),
"D-CLOCK": ("KEEP","a clock change inside a segment","physics","operation: elapsed time across a clock change","an hour too much or too little","already the general rule: drift.utc_elapsed_seconds","source"),
"A-SPAN": ("KEEP","the card's replay of a day","physics","coverage: promise and measurement cover the same hours","a day with gaps compares 24 promised hours with fewer measured ones","-","commit 069730d1ef"),
"A-IN": ("KEEP","stored samples without the new field, or unreadable","actuator or data safety","none","a crash at load","input guard and data migration","source"),
"A-GAP": ("MERGE","update intervals over 96 minutes","physics","operation: long-interval installs pair predictions","no accuracy record at 120 minutes","as B-GAP: one longest-cycle rule","source"),
"P-PAID": ("KEEP","installs with PV; zero cover elsewhere","physics","coverage, regret: one surplus price for plan and ledger","two prices for one kWh","already the general rule; the no-cover return also guards an unset export price","exact/h_exact.txt (same bits with a price set)"),
"P-SURPLUS": ("KEEP","PV installs; steps outside the plan","physics","coverage: an interval is priced at the surplus it was planned with","-","input guard","source"),
}
exec(open(pathlib.Path(__file__).with_name("charges_groups.py")).read()) if pathlib.Path(__file__).with_name("charges_groups.py").exists() else None
def key(f, sc, it, kind):
    s = f"{sc} {it}"
    if f == "sysid.py":
        if "COP_PRIOR" in s or it == "cop_scale": return "S-COP"
        if "OUTDOOR_BIAS" in s or it == "outdoor_offset": return "S-OUT"
        if kind == "cond" and "told" in sc: return "S-SKIP"
        if "UNMETERED" in s or "heat_metered" in s: return "S-CAP"
        if "_slab_drift" in s or it == "dts": return "S-DRIFT"
        if "_held_equilibrium" in s: return "S-HOLD"
        if kind == "cond" and sc.startswith("HousePlant"): return "S-NOPUMP"
        if "HousePlant" in s: return "S-LAW"
        if "interval_in_force" in s: return "S-LASTCMD"
        if "experiment_interval" in s: return "S-INT"
        if "_sweep_level" in s: return "S-LEVEL"
        if "_run_reason" in s: return "S-RUNTXT"
        if any(x in s for x in ("TOO_FEW", "_sweep_start", "_may_start", "_begin_bounded")): return "S-NIGHT"
        if "_probe_waits" in s or "_fit_waits" in s: return "S-CLOCK"
        if "seed_from_plant" in s and "follow_plant" not in s: return "S-SEED"
        if "follow_plant" in s: return "S-FOLLOW"
        return "S-RESUME"
    if f == "issued_forecasts.py":
        if any(x in s for x in ("listen", "_LISTENERS")): return "F-LISTEN"
        if "horizon_summary" in s and kind == "cond": return "F-TOL"
        if any(x in s for x in ("horizon_summary", "price_spread", "format_horizon_log", "SECTION_")): return "F-LOG"
        if kind == "cond" and sc in ("encode_row", "_encode_cols", "_encode_optional_cols", "_check_aware_dt", "encode_horizon", "_is_positive_real") and any(x in it for x in ("!= n", "n < 1", "missing", "not in cols", "weather_stale", "isinstance", "values")) and "snowfall" not in it: return "F-TWICE"
        if any(x in s for x in ("_check_aware_dt", "_is_positive_real")): return "F-TWICE"
        if any(x in s for x in ("decode", "repair", "optional_meta", "aware", "_is_", "validate", "_TOP", "_YEAR", "REDACTED", "TOKENS")): return "F-IN"
        return "F-CODEC"
    if f == "fabric_learning.py":
        if "HOUSE_LOSS" in s or "loss_residual" in s: return "B-MOVED"
        if "_internal_gains_ceiling" in s: return "B-CEIL"
        if "longest_sample" in it and kind == "def": return "B-GAP"
        if "restored_gains" in s: return "A-IN"
        if any(x in s for x in ("SENSOR_LEARNERS", "EVIDENCE", "learner_entities", "sensor_changed", "swapped")): return "B-SWAP"
        if "fold_house_heat_loss_step" in s: return "B-PAIR"
        if "last is None" in it or "__slots__" in it: return "B-LAG"
        return "B-GATE" if kind == "cond" or "MIN_" in s else "B-JOINT"
    if f == "quiet_windows.py":
        if "reader" in s: return "Q-READER"
        if "state_snapshot" in s: return "Q-SNAP"
        if any(x in s for x in ("overlap", "_hot_water_week")): return "Q-OVER"
        return "Q-FLOOR" if "level_floor" in s or "silent_cap" in s else "Q-REASON"
    if f == "ledger.py":
        if it == "share" and sc == "book_metered": return "L-EXACT0"
        if (sc == "_mean_of" and kind == "cond") or "len(parts) == 1" in it or "all((p.surplus" in it: return "L-EXACT1"
        if "FUEL_ACCOUNT" in s or it == "first": return "L-FUEL"
        if "explain_metered" in s: return "L-SOLAR"
        if any(x in s for x in ("SURPLUS", "COVERED", "surplus", "export_price", "drawn", "covered", "at[1]", "share and", "< 1e-06", "book_priced")): return "L-PV"
        if any(x in it for x in ("is None", "isfinite", "'grid_fee' in pending", "part.fee")): return "L-NAN"
        return "L-PIECE"
    if f == "dhw_charges.py":
        if "cop_column" in s.lower(): return "C-COP"
        if "k % 8" in it: return "C-YIELD"
        if "run_levels" in s: return "C-MIN"
        return "C-REFILL" if "refill" in s.lower() else "C-BESIDE"
    if f == "draw_range.py":
        if "utc_elapsed" in it: return "D-CLOCK"
        return "D-KEY" if "at_running" in s else "D-CONTRA"
    if f == "accuracy.py":
        if "PAIR" in s or "pairs_interval" in s: return "A-GAP"
        return "A-SPAN" if "measured" in s or it.endswith("interval_h") else "A-IN"
    return "P-PAID" if any(x in s for x in ("covered_share", "paid_price")) else "P-SURPLUS"
length = {}
for f in {r["file"] for r in rows}:
    for n in ast.walk(ast.parse((tree / f).read_text())):
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)): length[f, n.lineno] = n.end_lineno - n.lineno + 1
agg = collections.defaultdict(collections.Counter)
w = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
w.writerow("id file line kind scope item group verdict serves reason term_and_effect without_it cost_lines cost_branches simplest_general_rule evidence".split())
for r in rows:
    k = key(r["file"], r["scope"], r["item"], r["kind"]); g = G[k]
    if g is None: g = ("PENDING",) + ("",) * 6
    top = r["kind"] in ("def", "class") and "." not in r["scope"]
    ln = length.get((r["file"], int(r["line"])), 1) if r["kind"] in ("def", "class") else 1 if r["kind"] in ("const", "field", "param") else 0
    br = int(r["kind"] == "cond"); agg[k].update(lines=0 if r["kind"] in ("field",) else ln, branches=br, items=1); agg[k]["v"] = 0
    w.writerow([r["id"], r["file"], r["line"], r["kind"], r["scope"], r["item"], k, *g[:4], g[4], ln, br, g[5], g[6]])
v = collections.Counter(G[k][0] if G[k] else "PENDING" for k in agg for _ in range(agg[k]["items"]))
print("RESULT", sum(v.values()), dict(v), file=sys.stderr)
for k, a in sorted(agg.items()): print(k, G[k][0] if G[k] else "PENDING", f"items={a['items']} lines={a['lines']} branches={a['branches']}", file=sys.stderr)
for k in set(G) - set(agg): print("UNUSED", k, file=sys.stderr)
