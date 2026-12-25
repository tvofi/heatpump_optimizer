# job-d12-dis-guarded2-3a502952 — RESULT

VERDICT: FAIL 2 of 8 lives did not complete: head side on rows #c3 and #c5 raised `LookupError: nearest walk ... off` (0.8122 and 0.2444 off); the error log also records one `DHW anti-legionella cycle reached only 49.0 °C against a 60 °C target`. table.txt ends `8 lives of 8, 2 failed: NOT WHOLE` (not COMPLETE).

head=dfa0bb62b47f9c105d4878b305b12e4755f927f6
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
other=88b4b39842505cf7c2b084d1c38ee3a5de9623ee

Command (run from the checkout root, detached, one process per core):

    LIVES="head 8 on 48 c5;main 8 on 48 c5;head 8 on 48 c3;main 8 on 48 c3;head 8 on 48 893;main 8 on 48 893;head 28 on 60 149;main 28 on 60 149" bash d12_cycle/guarded.sh 3a502952b83f7215fb96ee33d5c8cb6eb4febf8e 88b4b39842505cf7c2b084d1c38ee3a5de9623ee 88b4b39842505cf7c2b084d1c38ee3a5de9623ee python3

rc: 1 (guarded.sh's final grep for `: COMPLETE` found none)
seconds: approximately 2100 wall clock from launch to completion marker (not measured exactly; the timer was not read before the shell guard blocked further commands)

Lives (from table.txt):

| side | row | result |
|---|---|---|
| head | #149 (due_in 28) | credited 24.0 h, top 60.0, water_short 0.38, kWh 64.0 |
| main | #149 (due_in 28) | credited 5.0 h, top 60.0, water_short 0.38, kWh 63.6 |
| head | #893 (due_in 8) | credited 1.0 h, top 60.0, water_short 0.01, kWh 94.4 |
| main | #893 (due_in 8) | credited 0.5 h, top 60.0, water_short 0.01, kWh 93.7 |
| head | #c3 (due_in 8) | ERROR LookupError: nearest walk is 0.8122 off |
| main | #c3 (due_in 8) | credited 6.0 h, top 61.1, water_short 0.72, kWh 182.0 |
| head | #c5 (due_in 8) | ERROR LookupError: nearest walk is 0.2444 off |
| main | #c5 (due_in 8) | credited 8.0 h, top 60.0, water_short 0.0, kWh 190.9 |

Reading: the two head-side failures are in the disinfection-relevant rows #c3 and #c5, and both main-side counterparts ran. The head lives did not produce a cycle result, so this run cannot say whether the head change keeps a 60 °C cycle in those houses. The err.txt 49.0 °C line is not attributed to a row in err.txt, so this run does not establish which life it came from. Not investigated further in this box.

Host paths: scanned all three output files for host path prefixes; zero matches.
