"""special.py: votes of D5-s10-01..05, from the numbers in out/. Writes special.json."""
import json,os
V=os.path.dirname(os.path.abspath(__file__)); DEV="developer tooling only: not loaded by Home Assistant, no household path"
S={
"D5-s10-02":dict(vote="weaken",severity="low",value=7,metric_definition="named pins of tests/guard_pins.py that stay true when the production module they name is an empty object, or are assigned a literal True without calling the target",
 method="v0245.py evaluates the pin expressions against an empty namespace; v02_vacuous_scan.py searches every tests/*.py for guards on names absent from the production text",
 attacks="The count holds: 7 of 7 pins stay true on an empty module, and the control pin (entry_config) raises there. Three further bare-True pins (lines 16565, 16582, 16587) do call production first and fail on an exception, so they are not vacuous. Production mutation missed: none can be named, since all six guarded names are gone from production; a pin for absent code hides no live defect. What a developer meets is 7 of 1198 green lines that say nothing, not a wrong house: low, not medium. Related: D5-s10-06 counts the comment unit 4384ae14e7 over the same wood_valve_position pin.",
 reproduced="7 pins, 0 after the perturbation; load1 1.13, thread_factor 1.000 (a count)",independent_value="7 of 7 pins true on an empty module; 6 absent production names",reachable=DEV,**{"class":"I1"},
 seam_rule_enumerates="no: it reads guard_pins.py only. tests/setup_check.py:1363 holds the same guard on wood_valve_position with the same `vs_ok = True` fallback"),
"D5-s10-03":dict(vote="verify",severity="medium",value=5,metric_definition="rosters in dev/programme/rosters/ that the no-argument brief_lint run neither names nor fails on",
 method="v03_plant.sh plants a roster that is not JSON beside the live ones in a clone and runs the linter as tests.yml:764 does; v03_roster_reach.mjs compares the two directories",
 attacks="Planted broken roster: the default run exits 0 and names it in 0 lines; linted by name it exits 1 with a shape error. So the CI job is green over an unreadable live roster, and .claude/workflows holds one old roster only. Against severity: the current round's roster (r13) has 0 such errors and the 4 found sit in r10 and r11, so nothing is wrong today; but the one automatic check of every brief a seat is dispatched from covers none of the 5, and nothing else in that job stops it. Medium stands for the process; no household effect.",
 reproduced="live_rosters 5, default_run_names 0, unlinted_errors 4; perturbed: named 5, unlinted 0; load1 2.93, thread_factor 1.0 (counts)",independent_value="5 of 5 rosters unreached; planted unreadable roster: default rc 0, named rc 1",reachable=DEV,**{"class":"I3"},
 seam_rule_enumerates="yes: it globs the roster directory and runs the production linter, so a new roster is counted"),
"D5-s10-04":dict(vote="verify",severity="low",value=2,metric_definition="case inputs named in a check that the compiled bytecode never loads outside the failure message",
 method="v0245.py counts load instructions for each case variable with dis; the finder walks the AST",
 attacks="space_flow_val is loaded 0 times in _r3_2z_parity (control ef: 1) and _lay once, for the failure list (control _two: 3). Production mutation missed: none can be named. space_flow is no production name, and valve_sample_owner and ValveCurveShift.observe take no layout, so no layout-dependent fault can exist there. The check names promise cases the code cannot tell apart: a naming fault, low.",
 reproduced="cases_never_run 2, cases_after 0; load1 1.13, thread_factor 1.000 (a count)",independent_value="2 cases",reachable=DEV,**{"class":"I1"},
 seam_rule_enumerates="no: drive.py names the two sites by hand (a function name and a line bound), so a third unread case would not be found"),
"D5-s10-05":dict(vote="verify",severity="low",value=6,metric_definition="sentences in the grant texts that the mergePrompt of the same file breaks by carrying both grants",
 method="v0245.py parses the grant constants and the placeholders of every mergePrompt under .claude/workflows",
 attacks="Each of the three scripts breaks two sentences: 'Never together with the merge grant' and 'Do not hold the read grant here'. web-fragments.md, the source of the copies, breaks the same two, so 8 with it. Could the sentences bind the phase and not the prompt? No: the prompt is what the merging agent holds. The merge conditions in the prompt still need the read tools, so the agent works and only the text is wrong: low. D5-s10-18 and -33 rightly leave these units out.",
 reproduced="6 units, 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)",independent_value="6 sentences in the 3 scripts, 8 with web-fragments.md",reachable=DEV,**{"class":"I5"},
 seam_rule_enumerates="no: it lists two recorded units in three scripts and leaves out web-fragments.md, the source they are copied from"),
}
p=V+"/special01.json"
if os.path.exists(p): S["D5-s10-01"]=json.load(open(p))
json.dump(S,open(V+"/special.json","w"),indent=1); print(sorted(S))
