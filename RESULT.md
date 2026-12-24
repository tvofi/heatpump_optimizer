head=a0e5768cdafcf1f793df141b6272c2a674bc7297
rc=0
eqc SAME 219 lines
eqf SAME 66 lines
m4_rate --check rc=1
mutants (one line per mutant, from mutants.txt):
null: rc=0 0 FAIL The heat pump's operating mode entity has been unreadable for over 180 min; the mode it last reported (unknown) has stopped acting and the pla
the dropped run is not told to the ledger: rc=1 1 FAIL   FAIL a dropped hot-water step stays the booked one in the ledger past the lease; null: one the pump ser
every lapsed step stays booked in the ledger: rc=1 2 FAIL   FAIL a dropped hot-water step stays the booked one in the ledger past the lease; null: one the pump 
the ledger judges the served duty: rc=1 2 FAIL   FAIL the ledger books the plan's own duty and hot water on a dropped run, as on a served one  [[('space', 2.0)]
the lead mode serves the booked plan: rc=1 1 FAIL   FAIL the mode written ahead of a switch-on is the served duty's too  [['DHW (Hot Water)'] ['DHW (Hot Water)'
the frequency target follows the booked split: rc=1 1 FAIL   FAIL the frequency write, the published recommendation and the watchdog read the power served: a dr
an empty range is written: rc=1 1 FAIL   FAIL D16-s1-03: with no stated range, 96 on a step of 10 is written as 90 and 22 as 30; a range no step lies in writes 
an unread meter is a stop: rc=1 4 FAIL   FAIL one pass with the meter unread keeps the run, its target and what it learned: no start target, no stop gap; null c
an unread meter with no run known starts one: rc=1 4 FAIL   FAIL a stopped pump gets the modulation floor's target (the return plus the lift) for 5 minutes, the
an unread pass counts as seen: rc=1 2 FAIL   FAIL a meter unread for more than 3 minutes leaves no run known: the open-loop target, which stops no pump, and no 
an unread pass moves the last target: rc=1 2 FAIL   FAIL one pass with the meter unread keeps the run, its target and what it learned: no start target, no stop 
a run of any age is still the run: rc=1 2 FAIL   FAIL a meter unread for more than 3 minutes leaves no run known: the open-loop target, which stops no pump, and
a return meter of five minutes is fast enough: rc=1 6 FAIL   FAIL the loop runs on a meter that usually reports within 2 minutes on a return target and 5 on a f
a flow meter of six minutes is fast enough: rc=1 4 FAIL   FAIL the loop runs on a meter that usually reports within 2 minutes on a return target and 5 on a flow
a flow meter gets the return limit: rc=1 3 FAIL   FAIL the loop runs on a meter that usually reports within 2 minutes on a return target and 5 on a flow one, an
a meter unread between its reports may take three minutes: rc=1 4 FAIL   FAIL the loop runs on a meter that usually reports within 2 minutes on a return target 
one long gap makes a meter slow: rc=1 1 FAIL   FAIL one outage of 40 minutes makes no meter slow, whether the entity kept its value or went unread; nor does a s
a meter at the limit flips: rc=1 1 FAIL   FAIL a meter at the limit does not turn the loop on and off: 2.2 minutes keeps a running loop on and a stopped one off
a slow meter never counts as fast again: rc=1 3 FAIL   FAIL a meter at the limit does not turn the loop on and off: 2.2 minutes keeps a running loop on and a st
a value unchanged for an hour is an old reading on a report-on-change source: rc=0 0 FAIL The heat pump's operating mode entity has been unreadable for over 180
a meter often unread keeps the loop: rc=1 2 FAIL   FAIL a meter unread between its reports as a rule gets the open-loop target and the diagnostics say why, with
the diagnostics do not name a meter often unread: rc=1 1 FAIL   FAIL a meter unread between its reports as a rule gets the open-loop target and the diagnostics 
a slow meter keeps the loop: rc=1 6 FAIL   FAIL a meter that keeps its value for more than 2 minutes on a return target, or 5 on a flow one, gets the sampled ru
an unavailable meter gets the sampled rule: rc=1 1 FAIL   FAIL a meter unread between its reports as a rule gets the open-loop target and the diagnostics say wh
the sampled rule reads the controlled temperature: rc=1 1 FAIL   FAIL where the meter keeps its value past 2 minutes on a return target, or 5 on a flow one, eve
a run outlives a change of pace: rc=1 2 FAIL   FAIL so does one on a flow target, one minute to ten and back  [[(0, 'FeedbackRun', 0, 30.7), (30, 'SampledRun', 
the sampled rule moves twice as fast: rc=1 2 FAIL   FAIL a slow meter starts the pump no more often than recorded for main or a one-minute meter, per cell, and 
the sampled rule has no deadband: rc=1 1 FAIL   FAIL where the meter keeps its value past 2 minutes on a return target, or 5 on a flow one, every run draws and 
a sampled run has no start hold: rc=1 2 FAIL   FAIL a slow meter starts the pump no more often than recorded for main or a one-minute meter, per cell, and one t
the sampled rule averages nothing: rc=1 1 FAIL   FAIL where the meter keeps its value past 2 minutes on a return target, or 5 on a flow one, every run draws and
a sampled run ends at its first stop: rc=1 1 FAIL   FAIL where the meter keeps its value past 2 minutes on a return target, or 5 on a flow one, every run draws 
a sampled run forgets the gap it stopped at: rc=1 1 FAIL   FAIL where the meter keeps its value past 2 minutes on a return target, or 5 on a flow one, every run
the sampled rule is held under today's target: rc=0 0 FAIL The heat pump's operating mode entity has been unreadable for over 180 min; the mode it last reported
the sampled rule reads the loop's trim and rise: rc=1 1 FAIL   FAIL on a small pump a slow meter costs no start more than a one-minute one  [{('flow', ('hold', 
the sampled rule reads the loop's stop gap: rc=1 1 FAIL   FAIL where the meter keeps its value past 2 minutes on a return target, or 5 on a flow one, every run 
MDONE
DONE
