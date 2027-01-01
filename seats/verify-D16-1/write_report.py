"""Writes REPORT.json and REPORT.md from the votes below. Run: python3 write_report.py"""
import json, os
H="Re-ran the finder's harness as its header says (finder_runs/), load1 1.9-2.3, thread_factor 1.0; counts, not timings. Own harness: "
V=[]
def v(id,vote,sev,val,metric,own,att,rep,ind,reach,cls,seam): V.append(dict(id="D16-s1-"+id,vote=vote,severity=sev,value=val,metric_definition=metric,method=H+own,attacks=att,reproduced=rep,independent_value=ind,reachable=reach,**{"class":cls},seam_rule_enumerates=seam))
v("01","verify","medium","24 of 34 K of a day's tank heat is taken on plan-idle steps (0 with a switch reading on)",
 "Tank temperature rise (K per day) that a thermostat pump (starts 5 K under the set-point) adds on steps a real solve books at 0/0 kW.",
 "v_idle.py, three real solves over 24 h, two selects, tank model with two 12 K draws.",
 "What the house does wrong: the tank is charged at the pump's own moment, not the plan's cheap one; it costs money, not comfort, on each tank demand in an idle step. What stops it today: a configured power switch, or a select left in Heating. Null control (switch on) 0; the one-line production edit `supply_on(inp) is not False` moves it to 0. Leave-one-out over solves: 24, 24, and 6 (five-mode select) or 24 (Modbus select), so no single cell carries it. The size depends on my tank model; the sign does not. The configuration page says an idle step keeps the configured set-point, so the document moves with a fix. Same fault as the tank half of D16-s1-74.",
 "90 min of 90 (Heat + DHW select), 60 of 90 (five-mode select); perturbed 0; both null controls 0","24 K of 34 K on idle steps in 5 of 6 cells, 6 K in the sixth; 0 with the switch on; 0 perturbed",
 "Yes: the power switch is optional, no check asks for it under Control, and supply_on answers None without it; no stub-only path.","N-mode-coupled-write","Yes: it lists pump_arbiter.py:1159, the one idle gate, among nine lines.")
v("02","verify","medium","3 of 3 hand-back paths leave the house refused on a select with no combined mode (0 of 9 on the other three option sets)",
 "Hand-back paths (plan ended, plan stale, optimizer off) after which the select's option does not serve the house.",
 "v_mode_boost.py, four option sets times three hand-back paths, the off path through the real _release_row.",
 "What the house does wrong: after a hot-water step it gets no heat until a later plan step books heating, and after the optimizer is turned off it gets none until a person changes the mode: my off case adds that _release_row returns True (handed back) while the select still reads DHW (Hot Water). What stops it: a fresh plan with a heating step (measured: Heating is written at that step). How often: only on a select with both single duties and no combined option; how common that is was not measured by either of us, which is why it is not high. Null control: 0 on the other option sets.",
 "180 of 180 min (ended), 180 of 180 (stale), 85 of 85 (cold lease); perturbed 0; null 0; disinfection held in Heating 1","3 of 3 paths barred; 0 of 9 control cells",
 "Yes: any select or input_select whose options resolve to Heating and DHW only is accepted; the options flow has no check and raises no repair on the missing combined option.","N-unreleased-hold","Yes: it lists pump_arbiter.py:1295, the one fallback; the other hits are definitions.")
v("03","weaken","low","0 K raised by a boost at entity maxima 71, 75 and 100 (10 to 20 K at 65, 25 K at 70, over a partial step)",
 "Written water set-point with a space boost minus the same step's without one, K.",
 "v_mode_boost.py, seven maxima times three booked powers.",
 "The number holds, but the behaviour is stated and reasoned: const.py at FLOW_HEAT_C_MAX, the function's docstring and the configuration page all say an entity above 70 C (a generic number helper) keeps the planned level. What the house does wrong: pressing Boost changes nothing on such an entity; the planned heating goes on, so no room gets colder than planned and a partial boost is only missing. That is a limitation of a comfort request, hence low. The open point is the finder's: falling back to the configured heating ceiling would keep the safety reason and still boost. Same fault as D16-s1-73.",
 "45 C at maxima 71, 75, 80 against 70 at maximum 70; perturbed 75","0 K at 71, 75, 100 and unstated, in all 9+3 cells; +20 K at 65 and +25 K at 70 over 2.5 kW",
 "Yes: Home Assistant's number default maximum is 100, and a pump that states 75 is above the limit too.","P2","Yes: the one seam is _boost_ceiling_c and its reader _map_inputs, both listed.")
v("04","verify","low","282 of 1022 cells",
 "Printed cells whose state token_holds answers True for no recordable pass state.",
 "v_tools.py, my own enumeration per (state, kind).",
 "My first enumeration gave 355 because it left out a pass with no plan step, which is what `baseline` needs; with that included it is 282 = 73 x 3 (boost-partial, disinfection, upgrade) + 63 holds in unavailable. The tool prints `state not recorded` for such a row, so it does not count falsely; it under-counts coverage. A developer meets a ceiling of 740, no household meets it. No null control was given; mine is the other ten states, 0 cells.",
 "282 of 1022; perturbed 0; 4 write sites seen only outside a pass","282 (boost-partial 73, disinfection 73, upgrade 73, unavailable holds 63)",
 "Developer tooling only; not reachable in a household.","N-structure-blind","Yes: the rule prints the whole universe, and the state token on each line names the affected cells.")
v("05","verify","low","2 of 11 hold modules carry no recorder (inputs, log_latch): 42 of 1022 cells",
 "HOLD_MODULES whose log_held is not the recorder's inside a run started by product_reads.launch.",
 "v_tools.py, a probe script run under the real launcher that reads each module's log_held.",
 "Independent of the finder's ledger: the probe reads the patched symbol itself. Nine modules True, two False, which are the two that harness.py imports before the hook. The record then says the site was never reached, so coverage reads low. Null control store.py recorded.",
 "0 recorded of 2630 made; null 1602; perturbed 2630; 42 blind cells","inputs False, log_latch False, the nine others True",
 "Developer tooling only.","N-silent-zero","Yes: it lists the module table, the early harness import (line 173) and the hook (line 299).")
v("06","verify","medium","150 min of heating with the loop pump off after one lost command, until the target next changes",
 "Minutes the entity differs from the standing command after one loss at the device, over 24 h with a target that changes every 3 h.",
 "v_lost.py, circulation.command and mixing_valve.ValveTarget.command called directly on 30-minute cycles.",
 "What the house does wrong: the heat pump runs while the heating loop's pump stands still, or the valve stays at the device's own value, for the rest of that heating block; on a cold day with one long block that is the day. How often: only when the device loses the value (restart, power cut) or a person changes it. What stops it: the next change of target, or a restart of the integration, whose record is in memory. So the finder's 180 of 180 is a window length, not a rate; mine is bounded at 150 by the next change. Null 0; dropping the record when the entity reads otherwise leaves 30, one cycle. A change by hand is left standing today and the documents do not promise either, so the fix needs that choice.",
 "180 of 180 valve, 180 of 180 space pump, hot-water pump 180 (75 in the null); with --fix 0, 0, 75","150 of 1440 min for both pump and valve; null 0; fixed 30",
 "Yes: a smart relay or ESPHome switch that restarts to off shows the new state in Home Assistant and nothing reads it.","N-unreleased-hold","Yes: it lists the three dedup skips (circulation, mixing valve, frequency).")
v("07","verify","low","1 false ledger note per cycle while the switch is unavailable; 0 with the guard",
 "duty_ledger.note_write calls for the supply made while the switch reads unavailable.",
 "v_lost.py, 90 minutes of cycles and one-minute ticks with the switch gone for 5 minutes.",
 "The entity-service layer of Home Assistant skips an unavailable entity without an error, so the note is false. It is a diagnostic record: nothing in the house changes with the guard alone (25 min to the wanted state with and without). Same fault as D16-s1-71, which carries the delay.",
 "4 sent, 4 noted over 4 cycles; --skip 0 and 0","1 note per cycle; 0 guarded",
 "Yes: any switch of an integration that drops out.","P2","No: it lists the writers that do check; the two that do not (switch_supply, write_mode) are found only by comparing with the writer list.")
v("71","weaken","low","25 min from the switch's return to the wanted state (30-minute cycle), the same with the proposed guard alone",
 "Minutes from the switch's return until it reads the planned state, one-minute ticks between 30-minute cycles.",
 "v_lost.py, both directions, guard absent and present.",
 "True in all parts, but medium is not earned: the switch must be unavailable at the very minute of the write, the delay is at most one cycle, and the next cycle writes again. The guard it proposes does not shorten that (25 against 25), because held.supply has already moved to the new step; the retry half of the proposed fix is the part that matters. write_mode has one caller, supply_hold.return_heating, which needs a live cooling reading, so its half is not reachable with an unavailable select. Same fault as D16-s1-07.",
 "1 call, 1 ledger write, 0 retries after return; write_mode returns True; perturbed 0","25 min, guard absent or present, on and off alike; 1 false note",
 "Supply half yes; write_mode half no (its only caller refuses a mode that does not read cooling).","P2","Yes: the writer list names both unguarded senders (pump_arbiter.py:1899, pump_mode.py:384).")
v("72","refute","low","0 silent cases: 27 of 27 uncredited combinations raise the off-step notice",
 "Combinations of offered temperature (55..70), entity step (0.5, 1, 2, 5) and maximum (60..75) where the written value cannot be credited though a reachable step value exists, and of those the ones with no notice.",
 "v_write.py, 256 combinations through cycle_write and OffStepNotice.check.",
 "The 60 C reproduces, but it is the stated rule, not a wrong write. The configuration page gives this very example (on a 5 C step a 62 C cycle writes 60 C), the cycle never writes above the temperature the person chose, and the repair dhw_legionella_off_step tells them that nothing is credited and which two values to choose. The proposed rounding up writes 65 C to a person who chose 62. All 27 cases are on a 5 C step; 0.5, 1 and 2 give none, and the default 60 C is on every step. What is left is a daily uncredited cycle until the person answers the notice.",
 "60 C sent, credited 0; step 2 control 62 credited 1; perturbed 65 credited 1","27 of 256 uncredited, 27 with the notice, 0 silent",
 "Yes, on a set-point entity with a 5 C step and a temperature off that step.","none fits; nearest N-step-grid","No: it lists every writer in the disinfection state; the seam is thermal_model.dhw_step_target_c alone.")
v("73","weaken","low","0 K raised by a boost at maxima 71, 75, 100 and with no maximum stated",
 "Written water set-point with a space boost minus the same step's without one, K.",
 "v_mode_boost.py, the same run as D16-s1-03.",
 "Same fault and same reasons as D16-s1-03: a stated limitation, a boost without effect, no loss of planned heat. The half with no maximum is not met on a number entity, which always states one in Home Assistant (100 by default), so the above-70 half is the whole of it. The perturbation changes the entity, not the code; the finder of D16-s1-03 moved the code's limit and the number followed.",
 "40 C at maximum 75 (ceiling 50), 42 C at ceiling 55 and with no maximum; 50 C at maximum 65","0 K at 71, 75, 100 and unstated; +20 K at 65",
 "Above 70: yes. No maximum: only an entity outside the number domain that omits it.","P2","Partly: it lists every writer in the boost state, and the seam (_boost_ceiling_c) is not named.")
v("74","weaken","medium","Tank with no switch: 24 of 34 K a day on idle steps. Unknown mode: 0 min. Indoor set-point: 0 of 162 idle steps ask for heat at the planned room temperature",
 "Tank rise on plan-idle steps (K per day); and idle steps of real solves whose planned set-point is above the planned room temperature.",
 "v_idle.py and v_loop2.py, three real solves.",
 "One of three halves stands, and it is D16-s1-01. Unknown mode: with the select starting at unknown and a switch on, 0 min asked over 24 h, because the next heating or hot-water step writes the mode. Indoor set-point: the harness pairs a 20 C room with a 21 C set-point by hand; real solves put the set-point at or under the planned room on every idle step (largest margin -0.13 K), and with the room 0.5 K under plan 6 of 56 winter steps ask, 1 K under 7 of 56, summer 0 of 79, where heating a room that fell behind is what a thermostat is for. Severity medium is for the tank half only.",
 "50 C without a switch, 50 C with mode unknown, 21 C indoor; perturbed 30 C and 10 C","24 K tank half; 0 min unknown half; 0 of 162 idle steps indoor half",
 "Tank half yes; unknown mode only for the minutes after a start; indoor half only when the room is under the plan.","N-mode-coupled-write","Partly: it lists every writer in the idle state; the seam is _idle_row.")
v("75","weaken","low","0 of 58950 random ranges that hold a step value are left; 1050 of 1050 that hold none are",
 "Values on_entity_grid returns outside the entity's own minimum and maximum, split by whether the range holds a multiple of its step.",
 "v_write.py, 60000 random entities, and the night hours 0..23 over six (minimum, step) pairs.",
 "It needs an entity that accepts no value on its own step (a range narrower than the step), and then Home Assistant refuses the call, so nothing wrong reaches a pump: the docstring states the choice (crossed ends send the maximum). The night half needs a start hour register with minimum 0.5: 1 of 24 hours at (0.5, 0.5), 0 at every whole minimum. No register range is stated in the tree, and an hour register with a half-hour minimum is not a known one. It is a true edge with no house behind it: the lowest of the low.",
 "0.1 below the minimum (number), 0.1 F (climate), 0.5 (night); perturbed 0 and 0","0 of 58950 and 1050 of 1050; night 1 of 144",
 "Not with any entity named in the tree; only with a range narrower than its step.","P1","Yes: both writers and the night register line are listed.")
v("76","verify","low","108 of 456 persistent writes pass the band, by 0.5 K at most; the F offset by 0.22 K at most",
 "Distance of the sent value from the baseline minus the configured band, K.",
 "v_write.py, 19 baselines, 4 bands, 6 displacements; offsets in K and F over 4 bands.",
 "Bounded by half the entity's step: 0 over the band when the baseline is on the step, and 0 at a 0.1 step. It needs a stored curve value off the entity's own step, or an F offset. The record keeps the unrounded value (3.5 recorded, 4 sent), which still reads as held inside half a step, so no second write follows. The house runs half a degree warmer or colder on the curve: low. The sentence in persistent_target that rounding never leaves the band is false for an off-step baseline.",
 "0.4 K over (sent 3, recorded 2.6); aligned 0; F offset 0.2222 K; K offset 0","108 of 456, worst 0.5 K; F bands 1..4 K: +0.111, +0.222, -0.222, -0.111; aligned 0",
 "Yes, where a controller shows a value finer than its number entity's step, or the offset is in F.","nearest N-step-grid (no physical law is miscoded)","Partly: it finds the one send line (heat_curve.py:493), not the two rules that compute the target.")
v("77","verify","low","1 of the day's writes counted with 0 calls made; 1 with 1 call in the null",
 "The stored day's count after the entity goes unavailable while the write-ahead record is being saved.",
 "v_write.py, the loss injected in off_restore.async_save_state.",
 "The window is one store save, milliseconds in a 30-minute cycle, and it costs one of the day's writes and one dwell. The line that keeps the count carries a comment saying so on purpose, for a raised call; the pre-call check raises the same way, and the gone-while-arming case just above does spend nothing, so the two rules differ. Nothing wrong is written to the curve.",
 "0 calls, count 1, written 2.0; rolled back 0","0 calls, count 1, written 2.0; null 1 call, count 1",
 "Yes, but only if the entity drops out during one store save.","N-record-before-send","Yes: it lists the save-ahead and the pre-call refusal.")
v("78","verify","low","1 of 73 listed lines is no actuator, and 1 runtime writer is reported as unlisted",
 "Lines of enumerate.py d16-writes that a real edit of the tool (constant resolved, ai_task excluded) removes; unlisted-writer lines product_reads prints.",
 "v_tools.py: a temp copy of the tool edited and re-run, and product_reads on the twin's ledger (--ledger).",
 "The finder's perturbation filters the printed lines in the harness and never re-runs the enumerator; my real edit does, and it removes exactly the one line (73 to 72, 14 cells). The second half holds as a mismatch of location, not a missed writer: the enumerator lists the handed-on reference (coordinator.py:2488) on purpose, its comment says so, and product_reads records the call line (disinfection.py:297). The read still exits 0.",
 "1 non-actuator line; 1 reference line; 0 lines for disinfection.py:297; perturbed 0","73 to 72 lines; `unlisted writer ... disinfection.py:297 1`, exit 0",
 "Developer tooling only.","N-instrument-locator","Yes for the false line; the missing line can only be seen in product_reads.")
v("79","weaken","low","0 of 33 hot-water-only steps change with the proposed guard: the loop pump runs on all 33 for another reason",
 "Hot-water-only steps of real solves on which the loop pump runs only because of the heat_pump_on clause.",
 "v_loop2.py through the real coordinator on two solves; v_loop.py on ten solves, at 8 to 10 C outdoors and warm rooms.",
 "The effect is real and wider than claimed, the cause is not the one named. The harness plan carries no displace schedule, so displace is 0. Every real solve has one (optimizer._power_to_displace_schedule runs on every install, with a curve output or not), and it is near its minimum (-19 to -20) when no space heat is booked, so the other half of the same line, abs(displace) > 0.01, already starts the pump: on 33 of 33 hot-water-only steps and on 135 of 135 idle steps too. With displace forced to 0 the finder's clause decides all 33 and the idle steps fall to 1 of 135, so both clauses must go for the documented pause to happen. What the house loses is the loop pump's own watts; no room is heated by it and no pipe is at risk, which the function's docstring states as the chosen side: low. The judge may want the wider effect (the pause never happens) as the finding.",
 "1 turn-on; guarded 0; idle null 0","0 of 33 steps decided by the clause as solved (0 of all hot-water-only steps in ten solves); 33 of 33 with displace zeroed",
 "The pump runs on hot-water-only steps in every real solve I ran; the named clause is never what decides it there.","P2","Yes: the one line it finds holds both clauses.")
D=os.path.dirname(os.path.abspath(__file__)); assert len(V)==16 and all(str(x) for r in V for x in r.values())
json.dump({"unit":"verify-D16-1","votes":V},open(D+"/REPORT.json","w"),indent=1,ensure_ascii=False)
from collections import Counter
n=Counter(r["vote"] for r in V)
with open(D+"/REPORT.md","w") as f:
    f.write("# verify-D16-1\n\nVotes: "+", ".join(f"{k} {c}" for k,c in n.items())+".\nFinder harnesses: `run_finder.sh`, output in `finder_runs/`. Own harnesses: `v_*.py` over `vlib.py`, output in `own_runs/`; run from the finder's worktree with `PYTHONPATH=tests/hastub`. All numbers are counts; own runs at load1 0.1 to 1, thread_factor 1.0.\n")
    for r in V:
        f.write(f"\n## {r['id']}: {r['vote']} ({r['severity']})\n\n- Number: {r['value']}\n- Metric: {r['metric_definition']}\n- Reproduced: {r['reproduced']}\n- Independent: {r['independent_value']}\n- Method: {r['method']}\n- Attacks: {r['attacks']}\n- Reachable: {r['reachable']}\n- Class: {r['class']}\n- Seam rule enumerates: {r['seam_rule_enumerates']}\n")
print(n)
