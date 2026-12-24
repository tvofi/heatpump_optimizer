Fix review: merge 37ae88a3abb304c3f3e25c144e370250000911cf

pending-ci: gate

Carried from 2731b30fa2cfa257534b17c7ff5612a196b32486: the commits since then pay two structure budgets in five files. entity.py loses the property _live_mode, and climate.py and switch.py read the coordinator's mode directly. I ran both entities with the live mode and the published mode set against each other: they follow the live one, as before. In config_flow.py a form helper is shortened with the same fields. tests/structure_budgets.json moves down only: inherited_excess_loc 891 to 811, module_excess_loc 21169 to 21160. tests/structure.py passes at 37ae88a3 in the cloud (811 of a cap of 825, 21160 of 21160). The rest of this text was written for 2731b30fa2cfa257534b17c7ff5612a196b32486 and still holds.

What is judged. Batch B's joined head. Its members keep their own verdicts at the heads that were joined; config-validation's stands at 0c5a4ee2, and the two later commits, one test fixture's price series and one structure record, were read here. Read here as new: the joins, the solver repair (8c52bad3), the small test commits c243a2f8, 273576b6 and bb543f49, the merge of main at c40a9ce5, 2731b30f and the payment.

The solver repair.
- Cause, measured: seven descents run on a price without the start cost and only the lowest was handed to the stage that counts starts. #4659's peak sum changed which one came first, and batch B lost up to 1.07 kr to main in cells with a cycling cost. Started only from main's plan it stayed there; with that plan added it still shipped the dearer one (ev/ANSWER.md).
- After the repair, 22 cells against main 4230235a (ev/REPAIRED.md): cheaper in 21 at main's peak sum, dearer in 1 by 0.009 kr, mean -0.50; cheaper in 22 of 22 at batch B's, mean -0.60. No cell is dearer than batch B before it. Evaluations over all cells are 10.1 % below main's; winter/tariff+cycle alone is 26.8 % above on this machine, which the coordinator accepted.
- Null control: the 8 cells without a cycling cost give batch B's price and evaluations unchanged. An install that cannot duty-cycle prices a start without a cycling cost, so it is reached: three cells, all cheaper than main, one 0.20 kr dearer than batch B before the repair.
- The cells were run on 87e5981c. Ten of them were repeated on c40a9ce5, and plans, prices, evaluations and starts are the same bit for bit. No product line differs between c40a9ce5 and this head.
- Fourteen faults planted in the repair: thirteen fail a check of the repair by name (ev/faults.txt). One passes the repair's own checks: only the lowest end's projection stays a candidate, the other ends' are left out. Their run plans are still scored, so the loss is one candidate per end and never a wrong price.

Found and repaired. The multi-start returns one more field, and test stand-ins without it broke where a start costs. tests/features_plan.py stopped with an error. In tests/features.py the control solve of two checks failed inside and shipped a raw guess, 9230 where it had been 53.75, and both checks stayed green (ev/control-arm.txt). At this head the stand-ins carry the field, the solve must not report a failure, and the control's price is bounded. Two more stand-ins the author found are read and right: one took a table of ends for a plan, and one counted calls that now run once per end.

The merge of main. tests/structure.py keeps every function of both sides, none doubled. A package older than the counting rules takes a missing seam from the branch's map; a unit neither map names still fails; where both name it, the older map holds. Read; run in the cloud, not by me.

Not run by me: tests/features.py, tests/features_plan.py, tests/guard_pins.py as whole scripts, tests/entities.py, tests/stress.py and the gate. tests/features.py has not run on this head at all; a red there reopens this verdict. The mutation ledger commit that follows is not judged here: 191 sites are being measured. For the earlier round I read 12 sampled pins and none differed.

Notes.
- climate.py 2879b97b and switch.py 63132a61 need a new key and a measurement after the payment, and entity.py 4ababd2a goes. Five more ledger rows are owed: a named check for config_flow.py async_step_reauth_confirm 0591842e, for settings_index.py refused_fields 559948e7 and for config_flow.py async_show_form a19377ba; the reason of repairs.py 18acf7e6 must name the unused import; boost.py 78bb1ce3 moves to killed_by. Carry: R12-LEDGERED-SURVIVORS
- A named check that every end's projection is a candidate, not the lowest one's alone (optimizer.py _best_runs). Carry: R12-LEDGERED-SURVIVORS
- Processor time for winter/tariff+cycle on a loaded machine: main 6.80 and 6.72 s, repaired 10.37 and 11.04 s, for 26.8 % more evaluations. Carry: dismissed: told to the coordinator, who rules on speed
- r11_honest_starts_runs_mutants.json holds 17 entries whose old text the code no longer has, 2 of them by this repair; no test reads them against the code. Carry: R12-LEDGERED-SURVIVORS
- The body names the installs that cannot duty-cycle, and says the 20.5 C cell is repaired. Carry: dismissed: body text, sent to the author with the figures
