VERDICT: PASS

head=0b8e18b7f78343829731034c3a0913feca3e3bd9
harness=816024124ac09cb6a2a93ca3fbb121dc7135d256
rc=0
seconds=1684 (solver stage, head solved: 16 houses, 1684 s)
cpu=Intel(R) Xeon(R) Processor @ 2.80GHz, 4 cores

Command: bash d12_cycle/cycle.sh 0b8e18b7f78343829731034c3a0913feca3e3bd9 0/6 python3 none
Output: d12_cycle/out-0/head.jsonl (16 rows), d12_cycle/out-0/command.log

Planned commands:
- cycle.sh 0b8e18b7... 0/6 python3 none: rc 0

Finding (per house, from head.jsonl): 15 of 16 houses complete the due disinfection cycle
(top >= goal 60 C, reached and held). One house does not:
- row 853 valve_upper_direct_slab/zones=True/wood=False/dhw=combi external_station/buffer=large/valve=True, limit 50, winter_mild
  goal 60.0, reached_at_h None, held_at_h None, top 52.29 at end, planned_top [51.17, 54.02], kwh 171.31

The VERDICT line reports the command's exit status as the brief defines it (rc 0). The cycle-completion
question is answered 15/16 on this head, not 16/16.
