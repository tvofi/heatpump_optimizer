VERDICT: INCOMPLETE
head=cec965c537d72da62e00bca29a798b4ada07674e
rc=NOT RUN (run stopped by orchestrator STOP after head was replaced; af_cloud.sh killed mid-run, no exit code)
Planned commands and rc:
- af_cloud.sh cec965c5 <dir> <out>: killed mid-run, rc NOT RUN to completion
- eqc head vs base: DIFFERS (first difference line 241)
- eqf head vs base: DIFFERS (first difference line 121)
- chg small/m4, m4_rate --check: NOT RUN
- rstr, drop: NOT RUN
Lines:
eqc DIFFERS
eqf DIFFERS
chg: NOT RUN
m4_rate --check: NOT RUN
Mutant lines (as printed):
null: rc=0 0 FAIL The heat pump's operating mode entity has been unreadable for over 180 min; the mode it last reported (unknown) has stopped acting and the plan is back to assum
the dropped run is not told to the ledger: rc=1 1 FAIL   FAIL a dropped hot-water step stays the booked one in the ledger past the lease; null: one the pump serves is the baseline there, and the booked one in a house at the plan's temperature  [(None, Non
every lapsed step stays booked in the ledger: rc=1 2 FAIL   FAIL a dropped hot-water step stays the booked one in the ledger past the lease; null: one the pump serves is the baseline there, and the booked one in a house at the plan's temperature  [('dhw', 'd
the ledger judges the served duty: rc=1 2 FAIL   FAIL the ledger books the plan's own duty and hot water on a dropped run, as on a served one  [[('space', 2.0)] [('both', 2.0)]]
the lead mode serves the booked plan: rc=1 1 FAIL   FAIL the mode written ahead of a switch-on is the served duty's too  [['DHW (Hot Water)'] ['DHW (Hot Water)']]
the frequency target follows the booked split: rc=1 1 FAIL   FAIL the frequency write, the published recommendation and the watchdog read the power served: a dropped run asks nothing of the compressor and is no strike; null control: a served run counts whole 
an empty range is written: rc=1 1 FAIL   FAIL D16-s1-03: with no stated range, 96 on a step of 10 is written as 90 and 22 as 30; a range no step lies in writes nothing; null: a middle target is on its step, and a stated range still governs
an unread meter is a stop: rc=1 5 FAIL   FAIL one pass with the meter unread keeps the run, its target and what it learned: no start target, no stop gap; null control: a meter that reads 0 is a stop, with both  [unread [([30.7, 31.5, 30.9]
an unread meter with no run known starts one: rc=1 1 FAIL   FAIL a stopped pump gets the modulation floor's target (the return plus the lift) for 5 minutes, then the open-loop one, and never more than that; a meter not read yet proves no stop, so it gets the
an unread pass counts as seen: rc=0 0 FAIL The heat pump's operating mode entity has been unreadable for over 180 min; the mode it last reported (unknown) has stopped acting and the plan is back to assum
an unread pass moves the last target: rc=1 2 FAIL   FAIL one pass with the meter unread keeps the run, its target and what it learned: no start target, no stop gap; null control: a meter that reads 0 is a stop, with both  [unread [([30.7, 31.0, 30.6]
Paths: /root/ rewritten to <box>/ in stdout.log and out files.
Results reported as printed; not judged.
DONE
