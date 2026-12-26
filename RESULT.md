# ciproxy-job-yardstick-own-settings-fa4cebec

VERDICT: PASS

Command: `OLD=1 ROWS=twenty.json bash d12_no_worse/run.sh fa4cebecc866c65898c444af7b823637e8886d04 0/1 python3 fa4cebecc866c65898c444af7b823637e8886d04`
Checkout: detached at 3bd03b61239bd79e795ba5886b5d907250a11997 (probe/job-yardstick-own-settings-fa4cebec), d12_no_worse from that ref.
Command rc: 2 (an answer, not a fault). Rows: 20 of 20 given.
Processor: Intel Xeon @ 2.10GHz, 4 cores, Python 3.14.7, numpy 2.5.5.
Time taken: 465 s.
Words: 17 equal, 2 WORSE, 1 equal over both days.
WORSE, as printed (not judged here):
- extra minimal, power tariff: WORSE over both days, +280.524 (noise 5.113); the head's own yardstick reads it better (-3.984 in the first-day number).
- extra two tank, power tariff: WORSE over both days, +97.508 (noise 3.721); the head's own yardstick reads it better (-30.694).
Also printed: 'STORE KEPT HOT FOR NOTHING: 2' and 'COMBI PLANS WITHOUT A STOP TEMPERATURE PER STEP: 36'. Recorded as printed.
Nothing repaired or re-recorded. Console text is in console.txt; the full output is in d12_no_worse/out-0.
