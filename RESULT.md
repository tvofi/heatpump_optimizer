INCOMPLETE
R13-SEAM-SOLVE-RECORD, second reader, from the side of the home. Read at ba4e525720; the branch stood at 7638c5c400 when this was sent. Main is taken at the merge base 4989674191b5.
The work was cut off before its end. Each part says whether it was read or run. No blocking fault is proven.

FINDINGS, BY WEIGHT
1. #5119 has a sibling that was not touched. By reading.
   Who: a home with a buffer tank behind a throttling valve, whose pump has a learned approach or priced stops.
   What happens: _refused_heat (optimizer.py:1847) replays result.power_schedule, the power as shipped, to see how much heat a full tank refuses.
   _tighten_buffer_caps (line 4863) lowers the power ceilings from that figure, and _repair_throttled_buffer_caps ranks plans by it.
   What should happen: it replays the heat the house receives (_shipped_and_received), as the end state does since #5119 was cured. As it stands, a step
   can be capped for heat that does not arrive. On main: the same function, word for word.
   Size: not measured, the probe was never started.
2. #5222 is closed inside _solve_space only. By reading.
   An objective that keeps raising is caught there, but the failed record is then scored again with no guard: optimizer.py:1944 in _played_plan
   (homes with hot water) and line 5175 in _solve_space_only, after its own except (homes without). The solve ends in an exception, not in the plan marked
   failed that the finding asks for. The figure escaped in r13_solve_record_findings.py calls _solve_space alone and cannot see it. On main: the same evaluation stands after the except of the space-only path.
   I found no input from a home that makes the objective raise, and the note of the judge on the issue says the caller ends in the same handler either way.
   So this is a promise that does not hold, not a fault a person meets.
3. More places for the left-over of F1 that the builder has recorded. By reading, not measured. Who: a home with learned heat from people.
   _held_reference (optimizer.py:1131) takes no hour of the day. The start gap in the saving, and the start of the held pair of a what-if, therefore read
   the configured constant, while the walk of the plan and the steps of the reference read the learned hour.
Not findings, only names left behind: tools/audit/classes/p2_fact_twice.py:494 still asks for _exact_topk_sum, so that pair can no longer match. Three old
harnesses name removed functions: r12_simplify_p10_exact_bill.py, r10_duty_switch_price_section.py, r11_honest_starts_runs_mutants.json. _cg_rounds in
tests/plants.py reads _walked_breach, which is gone, but nothing calls it.

THE SEVEN FINDINGS AT THIS HEAD, by reading. No fix was broken to see whether its test fails without it. The roster gives the group no open carry.
#5198 and #5486: closed. _space_avail and _dhw_requirement are gone from the solver; _co_optimize returns the record of the incumbent or of the candidate.
#5222: closed in part, see 2.
#5259: closed in another way than it asked. Plans are ranked by the exact sum of the peaks, and descents take the smooth one.
#5119: closed on both paths. The end state comes from the walk that is published. One sibling is open, see 1.
#5348: closed by construction. The scalar objective is row 0 of the batch.
#5408: closed. The hot-water facts and the sensor-gap terms are frozen records.

EIGHT HOMES THROUGH ONE DAY, run on main and on this head. A new plan every two hours: first plan, restart, no sun forecast, a later plan, a change by a person
(22.5 C and the heat off for two hours), the end of the day. Each home lives its plan on its own model, in 30-minute steps with 12 hours ahead. A moved plan can
come from the comfort-money branch underneath, because main lies under both. I read home 1 myself; the other lines stand as the probe printed them, unread.
1 radiators alone, no start price: 0 of 6 plans moved; spent 26.81 to 26.81; K h under 19 C 0.00 to 0.00; tank K h under its floor 0.00 to 0.00; a rebuilt optimizer plans the same: yes; all finite: yes
2 radiators over floor heat, hot water, learned gains: 6 of 6 plans moved; spent 49.84 to 49.68; K h under 19 C 0.00 to 0.00; tank K h under its floor 2.30 to 2.30; a rebuilt optimizer plans the same: yes; all finite: yes
3 three groups, hot water, three billed hours: 6 of 6 plans moved; spent 39.24 to 39.16; K h under 19 C 0.00 to 0.00; tank K h under its floor 2.30 to 2.30; a rebuilt optimizer plans the same: yes; all finite: yes
4 tank behind a steered valve, hot water: 0 of 6 plans moved; spent 37.51 to 37.51; K h under 19 C 0.00 to 0.00; tank K h under its floor 2.30 to 2.30; a rebuilt optimizer plans the same: yes; all finite: yes
5 combi store with a wood coil, two zones: 0 of 6 plans moved; spent 29.84 to 29.84; K h under 19 C 0.00 to 0.00; tank K h under its floor 4.13 to 4.13; a rebuilt optimizer plans the same: yes; all finite: yes
6 learned approach, three billed hours, no start price: 6 of 6 plans moved; spent 37.85 to 36.35; K h under 19 C 1.12 to 0.81; tank K h under its floor 2.30 to 2.30; a rebuilt optimizer plans the same: yes; all finite: yes
7 steady-speed pump, priced switches, hot water: not finished on both trees
8 manual valve, learned approach and gains: not finished on both trees

FOLLOWED AND FOUND RIGHT, by reading
Zone names and zone rows agree for one zone, two floors and groups, so the strict zip in _cost_terms_batch cannot stop a plan.
_breach_width_k, which _with_continuation sets on the solver for its descents, is given back in a finally.
The safety release, the mode-block report and the breach causes read the requirement of the shipped result itself.
The thermostat reference gets the hour at all four callers. The group changes no stored data; store and migration belong to the branch underneath.

Left: read the figures under 1 and homes 2 to 8, printed after I was stopped; run an objective that raises through a whole solve; break each of the seven fixes once and see its test fail; a home with a missing room or tank sensor; the first day after v12.0.0 with its stored data; several billed hours with a start price, where _resolved_runs has no slope on a tie; _served_space without a start price, whose end is not compared with its served start; the callers of arbiter_cells in debugger.py.
