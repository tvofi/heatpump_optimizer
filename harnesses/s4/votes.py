"""Builds out/VOTES.json from rows.json plus the judgements below."""
import json, os, re
O = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(f"{O}/rows.json"))
fin = {f["id"]: f for f in json.load(open("base/dev/audit/rounds/round12/D5/s4/REPORT.json"))["findings"]}
P = "custom_components/heatpump_optimizer/"
MODS = {1:"mixing_valve.py",2:"narrative.py",3:"off_restore.py",4:"optimizer.py",5:"payload.py",6:"pump_signals.py",7:"quiet_windows.py",8:"room_history.py",9:"room_record.py",10:"scenario_offer.py",11:"services.py",12:"setup_slots.py",13:"store.py",14:"sysid.py",15:"thermal_model.py",16:"topology.py",17:"valve_store.py",18:"www/heatpump-optimizer-card.js"}
H = {1:["h_small.py"],2:["h_small.py"],3:["h_mid.py"],4:["h_opt.py"],5:["h_mid.py"],6:["h_mid.py"],7:["h_mid.py"],8:["h_small.py"],9:["h_small.py"],10:["h_small.py"],11:["h_svc.py"],12:["h_mid.py"],13:["h_svc.py"],14:["h_sys.py","h_sweep.py"],15:["h_tm.py"],16:["h_svc.py","h_editor.mjs"],17:["h_mid.py"],18:["h_card.mjs","h_cand.mjs","h_flow.mjs"],19:["h_c2c5.py","assemble.py"],20:["h_c2c5.py","assemble.py"]}
def bc(where, evidence, consequence, severity, main="yes"):
    return dict(where=where, evidence=evidence, consequence=consequence, severity=severity, at_main=main)
BC = {
 7: [bc("quiet_windows.py:251/336 next_gchv_window, _gchv_at", "h_mid.py: spec '10:00-11:00, 20:00-24:00' at Wed 21:00 returns (10,11); over all 24 hours the 20:00-24:00 window is returned 0 times; control '20:00-23:00' returns (20,23). '20:00-00:00' behaves the same. pump_arbiter's night-window sync and _silent_plan_spec both use this result",
        "A GCHV install with two or more windows, one ending at midnight, never has that evening window written to the pump nor capped in the plan: the pump runs at full noise in a window the user set. The non-fitting spec is marked 'not enforced' only in general", "medium")],
 9: [bc("room_record.py:115 async_flush", "h_small.py: only caller is async_unload_entry; no Home Assistant stop listener in room_record.py or __init__.py (structural; a real HA stop was not run)", "Every Home Assistant restart drops the unsaved closed rows (up to 11 periods: about 6 h at 30 min, 24 h at 120 min) of the 14-day room record", "low")],
 4: [bc("optimizer.py:4626 _power_to_displace_schedule", "h_opt.py: same power schedule, solar factor 1.0 vs 0.6: published displace at step 0 goes -1.7 -> -2.0 and step 8 -8.1 -> -9.7", "A sunny forecast 6-12 h ahead lowers the heat-curve command for immediate heating (first 8 h), not only slab pre-heating; installs that write the displace feel it as less heat now", "medium"),
     bc("optimizer.py:5281 _co_optimize", "h_opt.py: a candidate whose status is 'failed (boom)' and ranks better is returned with that status", "An adopted unoptimised candidate publishes a failed solve status although the first pass succeeded", "low"),
     bc("optimizer.py:2766 objective_value", "h_opt.py: a solve with the multi-start made to raise returns status 'failed (boom)' and a finite objective_value; the valve-hold branch guards on np.isfinite", "A failed solve is not excluded by that guard; no wrong plan was shown", "low")],
 11: [bc("services.py:133 SERVICE_SCHEMA_SIMULATE_PLAN", "h_svc.py: accepts wood_furnace_efficiency 500 and wood_price_sek_m3 -5 (options flow range 10-95 for efficiency)", "Only a what-if preview prices nonsense; nothing is stored", "low"),
      bc("services.py:382 set_thermal_parameters", "h_svc.py: service admits house_thermal_mass 0.01; ThermalParameters.clamp() floors a 0.01 mass to 0.1", "The accepted value is not the value the model uses, with no message", "low")],
 14: [bc("sysid.py:121 _sweep_level / CYCLE_HOURS", "h_sweep.py drives _sweep_level: levels commanded of 6 are 1-6 at 10 and 30 min update interval, [2,4,6] at 60 min, [4,6] at 120 min. armable() has no interval condition (read, not executed end to end through step())", "A power-response sweep on an install with a 60 or 120 min interval skips levels, including the lowest ones, so the power map it was run for stays unfilled", "low")],
 16: [bc("topology.py:795 / card LayoutEditor.evaluate", "h_editor.mjs: a drawing near slab_shunt is answered 'Closest: Separate slab shunt', a layout with selectable False", "The editor steers the user to a layout it cannot store", "low")],
 18: [bc("card:18245 processFlows", "h_card.mjs/h_flow.mjs: no hot water, meter 30 L/min (0.499 kg/s): heat-pump segment shows 0.084 kg/s labelled assumed at baseline; 0.499 measured at main", "Process view ignored the user's flow meter", "medium", "no (fixed at main)"),
      bc("card:12389 bandEnvelope", "h_card.mjs: hole in both band edges for two steps still yields one filled path", "The expected-error band is drawn across time with no data", "low"),
      bc("card:7598/7942 layout ports", "h_cand.mjs: port diameter 32 units of SETUP_W 720 = 16.0 px at a 360 px drawing, 24.9 px at 560 (target floor 24/44)", "Editor ports are under the touch and pointer minimum the comments say they get", "low"),
      bc("card:35 quietOverlapProblem", "h_cand.mjs returns 'off window 11:00-13:00 overlaps the silent window 10:00-12:00 on Monday' with no language input", "Non-English users see this refusal in English", "low"),
      bc("card:11924 now label", "h_card.mjs: label fills --hpo-ink, a token with no Home Assistant variable", "Now / measured labels do not follow a custom theme's text colour", "low"),
      bc("card:21759 tooltip clamp", "h_card.mjs evaluates the card's own expressions: width 320, box 200, pointer 180 gives box [0,200]", "Tooltip covers the crosshair on narrow charts", "low"),
      bc("card:15054 advisor empty state", "h_card.mjs (structural): a ranking that raises leaves the attribute out; the card string for absence says every optional sensor is configured", "A failed ranking tells the user nothing is left to add", "low"),
      bc("card:19753 picker failure path", "h_card.mjs (structural): host.render() runs on failure and restoreFocus only when the picker closed", "Keyboard focus is lost after a failed assign", "low")],
}
SEV = {4:("medium","one behaviour candidate (published displace); the text part is low"),7:("medium","a user-set quiet window is never enforced; the two other sentences are low text"),18:("low","medium for the flow-meter candidate at baseline only, fixed at main")}
CMD = "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/"
out = []
for n in range(1, 21):
    fid = f"D5-s4-{n:02d}"; rs = [r for r in rows if r[0] == fid]
    tot = len(rs); false = sum(r[6] == "false" for r in rs); main = sum(r[6] == "false" and r[7] == "y" for r in rs)
    notconf = [dict(where=f"{r[1]}:{r[2]}", quote=r[3], why=r[9] or r[5], verdict=r[6]) for r in rs if r[6] != "false"]
    kinds = {r[8] for r in rs if r[6] == "false"}
    f = fin[fid]; fnum = f["evidence"]["value"]
    if false == 0: vote = "refute"
    elif false < fnum: vote = "weaken"
    else: vote = "verify"
    if n <= 18:
        rerun = dict(command=CMD + f"battery.py --list (per-file line for {MODS[n]})", result=f"{fnum} units; check_failed 0, null_true 0; load1 4.45, thread_factor 1.058", perturbation_result=f"{fnum - 1} units (perturb.py, unexpected=0; load1 3.81, thread_factor 1.000)")
    elif n == 19:
        rerun = dict(command=CMD + "mechanical.py [--list c2] [--perturb]", result="c2=8; load1 2.88, thread_factor 1.000", perturbation_result="c2=8, NOT the claimed 7: the semicolon split capitalises 'tests/card.mjs' to 'Tests/card.mjs', which adds a dead name as DisinfectView.view is repaired; load1 4.06")
    else:
        rerun = dict(command=CMD + "mechanical.py [--list c5] [--perturb]", result="c5=347; load1 3.05, thread_factor 1.000", perturbation_result="c5=311; load1 4.06")
    still = False if main == 0 and false else True if main == false else f"partly ({main} of {false})"
    if false == 0: still = None
    beh = BC.get(n, [])
    e = dict(id=fid, seat="s4", vote=vote, severity=SEV.get(n, ("low", ""))[0], severity_note=SEV.get(n, ("low", "hygiene: wording only unless listed in behaviour_candidates"))[1],
        finder_number=fnum, my_number=false,
        metric_definition="sentences (one per unit) my own executed check of the baseline code contradicts and a maintainer would be misled by" if n <= 18 else "units naming a symbol or document a reader cannot find" if n == 19 else "comment units with one real sentence over 40 words (own splitter)",
        method="one call/ast/count/node check per unit on baseline and main trees, then a pedantry pass" if n <= 18 else "own ast and file search" if n == 19 else "own splitter over text_ledger units; artefacts read by hand",
        rerun=rerun,
        attacks=[dict(attack="pedantry / out of context", outcome=f"{sum(r[6]=='holds' for r in rs)} sentence(s) held, {sum(r[6]=='unclear' for r in rs)} unclear"),
                 dict(attack="contention", outcome="counts only, load-independent"),
                 dict(attack="harness-only path", outcome="own harnesses import the production modules or load the card with the repo's DOM stub; many card checks and some Python checks are structural (ast/regex)"),
                 dict(attack="severity earned", outcome="low for wording; raised only where an executed behaviour candidate shows it")],
        sentences_total=tot, sentences_false=false, sentences_not_confirmed=notconf, still_at_main=still,
        kind=("both" if "both" in kinds else "text"), owner_module=P + MODS[n] if n <= 18 else None,
        seam_rule_ok=False if n <= 18 else True,
        seam_rule_note="the battery replays the finder's own recorded rows; it cannot enumerate an unjudged unit" if n <= 18 else "enumerates all units; " + ("counts archived-document citations as dead" if n == 19 else "overcounts 6 joined-text artefacts"),
        duplicate_of=None, behaviour_candidates=beh, harness=H[n])
    if n == 1: e["severity_note"] = "refuted on pedantry, not on fact: the literal sentence is false (valved tank charges) but reads as the problem the module was written to fix"
    if n == 19: e["overlap"] = "payload.py:592 is also a row of D5-s4-05"; e["owner_module"] = P + "payload.py, store.py, www/heatpump-optimizer-card.js"
    nc = []
    if n == 14: nc.append("sysid.py:653 second half (preset tau_fast range) not executed")
    if n == 13: nc.append("store.py:1007 user consequence of an unbounded future instant not executed")
    if n <= 18: nc.append("blind search for false units the finder did not list: not done")
    if n == 9: nc.append("a real Home Assistant stop not run (stub and structure only)")
    e["not_checked"] = nc
    out.append(e)
json.dump(out, open(f"{O}/VOTES.json", "w"), indent=1)
for e in out: print(e["id"], e["vote"], e["severity"], e["finder_number"], e["my_number"], e["still_at_main"], e["kind"])
