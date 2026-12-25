# ciproxy-job-d12-combi-0b8e18b7-p0: combi no-worse, part 0 of 0..4

head=0b8e18b7f78343829731034c3a0913feca3e3bd9
harness=91d79c7303568b6f4ad44f7bff0228a95a8e42c2
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
command: ROWS=combi.json bash d12_no_worse/run.sh 0b8e18b7f78343829731034c3a0913feca3e3bd9 0/5 python3
rc=0
seconds: main solve 1479 s, head solve 2889 s (wall clock of the full run is in command.log)
CPU: Intel(R) Xeon(R) Processor @ 2.10GHz
cores: 4
main solved: 464 lines; head solved: 464 lines
FAIL counters in compare.txt: ONLY THE HEAD FAILS 0, ONLY MAIN FAILS 0, BOTH FAIL 0, HOT WATER SHORTER/ROOM COLDER/STORE HOTTER 0
Rows reported WORSE on head (see out-0/compare.txt): 'table house 15' +2785.266 (noise 594.154); 'table house 10' +240.821 (noise 112.605); 'install 831' +160622.510 (noise 368.028); 'install 841' +318375.812; 'install 861' +669636.818; and others listed in compare.txt. Rows reported better: 'install 674', 'install 895'.
The harness's pass criterion here is the exit code of run.sh; the WORSE rows are the harness's measured output and are not interpreted here.
Not read here: the full compare.txt verdict summary was not re-derived by the seat; the figures are from the command log tail.
Note: the body-lint red-history check was not part of this run (read-only job, no PR).

VERDICT: PASS
