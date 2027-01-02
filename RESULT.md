INCOMPLETE
R13-SEAM-SOLVE-RECORD, second reader, from the side of the home. Read and run at ba4e525720. The newest head 7638c5c400 changes one production line since, in tariff.peak_cost, with the same answer. Main is the merge base 4989674191b5. Each part says whether it was read or run. No blocking fault is proven.

FINDINGS, BY WEIGHT
A. A first plan that is worse by its own score than the one main makes from the same facts. Run. Who: home 6, a learned approach, three billed hours whatever
   their day, no start price: the kind F3 was cured for. Scored by this head: its own plan 73.72, the plan of main 70.08. Scored by main: its own plan 70.08, the plan of this head 73.72.
   Over the day as lived this head is cheaper and warmer all the same (see home 6). One home; the mean over many is for the first reviewer.
B. A plan can rest on a hair above what counts as running. Run, on both trees, so not new here. Who: a home with a learned approach and no start price (home 6).
   One half hour of its first plan is set 8.2e-08 kW above MIN_RUNNING_DRAW_KW (0.1 kW). runs.received counts it as the start of a run and books the
   learned entry draw for it. Rounded to a watt the same plan scores 94.34, not 73.72 (main 78.83, not 70.08). The score should not hang on a level no pump
   can follow. Not settled: whether anything between the plan and the pump rounds it.
C. #5222 is closed inside _solve_space only. Run. An objective that always raises leaves optimize() as an exception, with and without hot water: the failed record
   is scored again with no guard (optimizer.py:1944 in _played_plan, 5175 in _solve_space_only). Main does the same when both of its scoring paths raise; when
   only the batched one does, main still returns a failed plan and this head does not, as it has one path. The caller turns a failed plan into the same failure,
   so a person sees no difference: a note. The figure escaped in r13_solve_record_findings.py calls _solve_space alone and cannot see it.
D. Suspected, not settled: a sibling of #5119. _refused_heat (optimizer.py:1847, the same on main) replays the power as shipped, not the draw the pump takes, to
   see what a full tank refuses; _tighten_buffer_caps (4863) sets ceilings from it. With a learned approach the pump takes more at a start, so a refusal can be
   missed. Run on four homes with a buffer tank and a learned approach: nothing was refused either way, so no home that meets it is shown.
   This corrects what I sent at 01:39Z, which had the direction the wrong way round.
E. More places for the left-over of F1 the builder has recorded. Read, not measured. _held_reference (optimizer.py:1131) takes no hour of the day, so the start gap
   in the saving and the start of the held pair of a what-if read the configured heat from people, where the walk of the plan reads the learned hour.
Not findings: names of removed functions stand at the newest head in p2_fact_twice.py plants.py r10_duty_switch_price_section.py r11_honest_starts_runs_mutants.json r12_simplify_p10_exact_bill.py.

THE SEVEN FINDINGS, by reading. No fix was broken to see whether its test fails without it. The roster gives the group no open carry.
#5198 and #5486: closed. The two attributes are gone from the solver; _co_optimize returns the record of the incumbent or of the candidate.
#5222: closed in part, see C.
#5259: closed in another way than it asked. Plans are ranked by the exact sum of the peaks, and descents take the smooth one.
#5119: closed on both paths. The end state comes from the walk that is published. See D.
#5348: closed by construction. The scalar objective is row 0 of the batch.
#5408: closed. The hot-water facts and the sensor-gap terms are frozen records.

EIGHT HOMES THROUGH ONE DAY, run on main and on this head. Six plans each: first plan, restart, no sun forecast, a later plan, a change by a person (22.5 C and
the heat off for two hours), the end of the day. Each home lives its plan on its own model; 30-minute steps, 12 hours ahead. A moved plan can come from the
comfort-money branch underneath, because main lies under both.
1 radiators alone, no start price: 0 of 6 moved; spent 26.81 to 26.81; K h under 19 C 0.00 to 0.00; tank K h under its floor 0.00 to 0.00; same plan after a restart: yes; all finite: yes
2 radiators over floor heat, hot water, learned gains: 6 of 6 moved; spent 49.84 to 49.68; K h under 19 C 0.00 to 0.00; tank K h under its floor 2.30 to 2.30; same plan after a restart: yes; all finite: yes
3 three groups, hot water, three billed hours: 6 of 6 moved; spent 39.24 to 39.16; K h under 19 C 0.00 to 0.00; tank K h under its floor 2.30 to 2.30; same plan after a restart: yes; all finite: yes
4 tank behind a steered valve, hot water: 0 of 6 moved; spent 37.51 to 37.51; K h under 19 C 0.00 to 0.00; tank K h under its floor 2.30 to 2.30; same plan after a restart: yes; all finite: yes
5 combi store with a wood coil, two zones: 0 of 6 moved; spent 29.84 to 29.84; K h under 19 C 0.00 to 0.00; tank K h under its floor 4.13 to 4.13; same plan after a restart: yes; all finite: yes
6 learned approach, three billed hours, no start price: 6 of 6 moved; spent 37.85 to 36.35; K h under 19 C 1.12 to 0.81; tank K h under its floor 2.30 to 2.30; same plan after a restart: yes; all finite: yes
7 steady-speed pump, priced switches, hot water: 0 of 6 moved; spent 27.42 to 27.42; K h under 19 C 0.00 to 0.00; tank K h under its floor 2.30 to 2.30; same plan after a restart: yes; all finite: yes
8 manual valve, learned approach and gains: 6 of 6 moved; spent 20.89 to 20.18; K h under 19 C 0.00 to 0.00; tank K h under its floor 0.00 to 0.00; same plan after a restart: yes; all finite: yes

FOLLOWED AND FOUND RIGHT, by reading
Zone names and zone rows agree for one zone, two floors and groups, so the strict zip in _cost_terms_batch cannot stop a plan.
_breach_width_k, which _with_continuation sets on the solver for its descents, is given back in a finally.
The safety release, the mode-block report and the breach causes read the requirement of the shipped result itself.
The thermostat reference gets the hour at all four callers. The group changes no stored data.

Left: break each of the seven fixes once and see its test fail; a home with a missing room or tank sensor; the first day after v12.0.0 with its stored data; several billed hours with a start price, where _resolved_runs has no slope on a tie; a full tank with a learned approach, for D; who rounds a plan on its way to the pump, for B; the callers of arbiter_cells in debugger.py.
