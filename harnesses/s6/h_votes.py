"""Writes rows.tsv and votes.json from h_rows.py's base and main outputs. Run: python3 h_votes.py (from any directory)."""
import json
from pathlib import Path
O=Path(__file__).resolve().parent
base=json.loads((O/"rows_base.json").read_text("utf-8")); main=json.loads((O/"rows_main.json").read_text("utf-8"))
at={(r[0],r[5]) for r in main}
(O/"rows.tsv").write_text("finding\twhere\tverdict\tevidence\tat_main\tquote\n"+"".join(
    "\t".join([r[0],r[1],r[2],r[3],("yes" if (r[0],r[5]) in at else "no") if r[2]=="HOLDS" else "n/a",r[4].replace("\n"," ").replace("\t"," ")])+"\n" for r in base),"utf-8")
CMD="PYTHONPATH=tests/hastub:tests:custom_components python3 "
H="dev/audit/rounds/round12/D6/s6/"
def vote(i,vt,sev,fn,mn,metric,method,cmd,res,pert,attacks,kind,owner,behaviour=(),still="yes",detail="",extra=""):
    rr=[r for r in base if r[0]==i]
    return {"id":i,"seat":"s6","vote":vt,"severity":sev,"finder_number":fn,"my_number":mn,"metric_definition":metric,"method":method,
     "rerun":{"command":CMD+H+cmd,"result":res,"perturbation_result":pert},"attacks":[{"attack":a,"outcome":o} for a,o in attacks],
     "sentences_total":len(rr),"sentences_hold":sum(r[2]=="HOLDS" for r in rr),
     "sentences_not_hold":[{"where":r[1],"quote":r[4],"why":r[3]} for r in rr if r[2]=="NOT"],
     "sentences_not_checked":[{"where":r[1],"quote":r[4],"why":r[3]} for r in rr if r[2]=="NOT_CHECKED"],
     "still_at_main":still,"still_at_main_detail":detail or "finder harness and h_*.py give the same values on main d61fb33c; quoted sentences present",
     "kind":kind,"behaviour_rows":list(behaviour),"owner_module":owner,"note":extra}
C=("contention","count, immune")
V=[
vote("D6-s6-03","verify","medium","14 of 15 cells","9 of 9 notice ids left after a fresh instance ran 3 healthy cycles; control 0",
 "notice ids left in the registry after a fresh coordinator runs healthy cycles","h_reload.py (seeded notices, ha_setup_entry)",
 "exec_reload_notice.py price1 dhw1","notices_left=14 (load1 printed in logs)","--clear -> 0",
 [C,("null control","solve_failures, cleared unconditionally, is gone; finder live arm cleared"),("real HA","unload deletes no issue (no delete call on the unload path); non-persistent issues go on restart"),("severity","stale warning notice until restart: bounded, medium kept")],
 "behaviour","coordinator.py, legionella.py, supply_hold.py, pump_arbiter.py",["all 22 rows"]),
vote("D6-s6-04","weaken","low","10 of 10 cells","real solve: DHW 6.342->7.243 kWh, predicted cost 30.390->31.546, 13 steps",
 "change of a full optimize() when only the supply sensor is assigned, flow_curve_cop off","h_misc.py","supply_sensor_effect.py","cells_moved=10 of 10, -23.9..-10.7 %","--no-prior -> 0",
 [C,("real HA","reached through ThermalParameters.from_config and optimize(), not only marginal_cop"),("severity","the plan change is the intended charging model; only the help sentence is stale")],
 "text","translations (de.json); thermal_model.py is as intended"),
vote("D6-s6-05","verify","medium","17.1 kWh solar overstated; 6.0 kWh weather","real optimize(): 3.03 kWh told solar vs <=1.20 coverable; 20.5 kWh 'before colder weather' at constant -3",
 "kWh named in the sentence against what the solved plan supports","h_narr.py","narrative_claims.py","solar_overstated=17.10, weather_false=6.00","--exact -> 0",
 [C,("private-function drive","finder calls the classifier with a hand-made power array; reproduced through optimize()"),("null control","calm / no sun: neither sentence")],
 "behaviour","narrative.py, optimizer.py (classify_space_steps)",["all 12 rows"]),
vote("D6-s6-06","weaken","medium","6 documented steps refused","5 of 6 (the two-tank step is a necessary condition in the text)",
 "steps a sentence gives as sufficient that the real options flow leaves off or refuses","h_flow.py (options flow submits)","conditions.py","refused_total=6, null 0","--edit -> 5",
 [("real HA","dhw, zones and fee cases reproduced through the options flow"),("pedantry","'erst, wenn' states necessity, so two-tank rows are true"),C],
 "both","grid_fee.py (parse_rules); translations for the rest",["bfa9ebdd3a/31450a4121 fee rules"]),
vote("D6-s6-07","verify","medium","5 degC","5 degC at max55/60; 15 degC at max50/65; 0 at max70","stated target minus written value","h_misc.py",
 "exec_setpoint.py","max55 written 55, notice cleared","max70 -> 0",[C,("real HA","number entity max below the disinfection temperature is an ordinary device limit"),("severity","notice clears while the value is under the floor")],
 "both","setpoint_check.py, repairs.py",["both rows: notice clears"]),
vote("D6-s6-08","verify","low","27 min","29/22/13 min (off at 1/8/17); never within 72 with an idle plan; 5 vs 30 min rewrite",
 "minutes from manual off to next turn_on; minutes between mode rewrites","h_timing.py","exec_fault.py","plan_on_off_to_on=27","DEFAULT_OPTIMIZATION_INTERVAL=15 -> 12",
 [C,("grid artefact","three off times; delay follows the cycle phase"),("null control","no fault: same delay, so it is the cycle, not the fault hold")],"text","translations (de.json)"),
vote("D6-s6-09","verify","low","13 writes","13 per 60 min under off and observe; 3 without switch or idle; 0 without no_cooling_circuit",
 "select_option calls per 60 min","h_timing.py","exec_return.py","13","null_select_heating -> 0",[C,("real HA","needs the non-default no_cooling_circuit option")],"text","translations (de.json)"),
vote("D6-s6-10","weaken","low","6 names","5 of 6 cited names match no label (7 sentences)","cited names that neither equal a label nor identify one","h_misc.py",
 "german_names.py","cited_absent=6","--rename -> 0",[C,("fair reading","'schliesst Warmwasser ein' is the end of the intended toggle label"),("loose","'Typ Verschiebung' vs option 'Offset (...)' counted as holding, loosely; that sentence has no false ledger row")],
 "text","translations (de.json)"),
vote("D6-s6-11","weaken","low","7 templates","3 of 7 (da x2, fi x1)","templates whose floor noun departs from that language's own word for the limit","h_narr.py templates plus translation word counts",
 "floor_words.py","physical_floor=7, en/de 0","--fix -> 0",[C,("null control","English uses the same figurative 'floor' the finder accepts"),("fair reading","sv and nb UI already say komfortgolv/komfortgulv")],"text","narrative.py"),
vote("D6-s6-12","verify","low","0 entities","0 of 68 sensor/binary_sensor entities carry a sentinel","entities carrying the switch block","h_misc.py",
 "disinfection_switch_surface.py","0 of 84","--publish -> 1",[C,("real HA","entities built by the platforms' async_setup_entry")],"both","sensor.py (or the text)",["040b77bcb7: state visible nowhere"]),
vote("D6-s6-13","weaken","low","92 refuted de.json units (36 listed)","37 of 45 remaining de sentences hold","de sentences not in another finding that executed or source behaviour refutes",
 "h_de.py, h_comfort.py (methods marked 'source:' in rows.tsv are source reads)","run_ledger.py","refuted de.json=92, total 133, contradicted 0","--edit SOLAR_APERTURE_MIN=0.3334 -> de 90 (the two rows I call rounding)",
 [C,("pedantry","8 sentences read fairly"),("coverage","45 rows checked here against 36 listed in REPORT.md: 9 refuted rows are unlisted there")],
 "both","see behaviour_rows",
 ["71b6952d01 config_flow._apply_dso_catalog: saved edits overwritten (medium)","3c9b07e634 pump_schedule: cold listed room does not hold the pump on (medium)",
  "d1c133c39e coordinator: outage window adds nothing once a peak is recorded (low)","bf3a81d696 entry_config: settings reset drops fault text entities (low)",
  "d3c93f42e3 pump_arbiter: no low-limit clamp in the start hold (low, source only)"],
 extra="on main, ledger row de.json#c6d70b7807 (recorded true) now evaluates False: outside this finding, not examined"),
vote("D6-s6-14","verify","low","21 literals","20 of 21 confirmed, 1 not checked","literals false on an emitting path","h_py.py",
 "run_ledger.py","refuted outside narrative/de = 21","--edit DEFAULT_MAIN_FUSE_A=16 -> 20 (total 132)",
 [C,("class","the two entry_config reason strings are read by no code, so are not log/error/settings strings"),("severity","most are debug or warning log text")],
 "text","coordinator.py, config_flow.py, dhw_planner.py, entry_config.py, off_restore.py, optimizer.py",
 ["b634c4688d off_restore: unreadable circulation pump is switched on by restore (source only)","c399bf3d9b is the log only; the cap itself works"]),
]
(O/"votes.json").write_text(json.dumps(V,indent=1,ensure_ascii=False),"utf-8")
for x in V: print(x["id"],x["vote"],x["severity"],x["sentences_total"],x["sentences_hold"],len(x["sentences_not_hold"]),len(x["sentences_not_checked"]))
