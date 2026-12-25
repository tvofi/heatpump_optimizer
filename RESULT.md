head=0af05860c3cec486f3ed5ff1dda805487dddeb44
main=0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c
before=58c359c2c7e6d084a8fdeeeca18c93850b226031
command=bash cycle_probe/cycle.sh 0b8e18b7f78343829731034c3a0913feca3e3bd9 python3
rc=0

Output of cycle.sh (table and per-run lines; the row marked later than main is house combi 70, 2 zones, -8 C: main completes at 4.25 h, head at 4.5 h):

house | completed (hold of 20 minutes at 59.5 C) after h: main, head | 59 C first read after h | longest hold, minutes | hottest | plans made
combi 50, 1 zone, -8 C | None, 15.5 | None, 14.5 | 0, 30 | 58.1, 60.0 | 48, 31 | ok
combi 50, 1 zone, +6 C | None, 2.25 | 1.5, 1.75 | 0, 45 | 60.0, 60.0 | 48, 5 | ok
combi 50, 2 zones, -8 C | None, 14.25 | 5.0, 13.25 | 0, 45 | 60.0, 60.0 | 48, 29 | ok
combi 50, 2 zones, +6 C | None, 2.0 | 2.0, 1.5 | 0, 30 | 59.03, 60.0 | 48, 4 | ok
combi 55, 1 zone, -8 C | None, 14.5 | None, 13.5 | 0, 30 | 58.1, 60.0 | 48, 29 | ok
combi 55, 1 zone, +6 C | None, 2.0 | None, 1.5 | 0, 30 | 58.97, 60.0 | 48, 4 | ok
combi 55, 2 zones, -8 C | None, 13.5 | 5.0, 12.5 | 0, 30 | 60.0, 60.0 | 48, 27 | ok
combi 55, 2 zones, +6 C | None, 2.0 | 1.5, 1.5 | 0, 30 | 59.08, 60.0 | 48, 4 | ok
combi 60, 1 zone, -8 C | None, 6.0 | None, 5.5 | 0, 30 | 58.1, 60.0 | 48, 12 | ok
combi 60, 1 zone, +6 C | None, 1.5 | None, 1.0 | 0, 30 | 58.97, 60.0 | 48, 3 | ok
combi 60, 2 zones, -8 C | None, 4.5 | None, 3.0 | 0, 30 | 58.12, 60.0 | 48, 9 | ok
combi 60, 2 zones, +6 C | None, 2.25 | 1.5, 0.75 | 0, 45 | 59.16, 60.0 | 48, 5 | ok
combi 70, 1 zone, -8 C | 14.75, 13.5 | 13.75, 6.5 | 45, 30 | 60.18, 59.88 | 30, 27 | ok
combi 70, 1 zone, +6 C | 2.75, 1.5 | 1.5, 1.0 | 45, 30 | 61.57, 62.62 | 6, 3 | ok
combi 70, 2 zones, -8 C | 4.25, 4.5 | 3.5, 3.75 | 45, 30 | 62.6, 61.54 | 9, 9 | later than main
combi 70, 2 zones, +6 C | 3.25, 1.75 | 1.25, 1.25 | 45, 30 | 64.32, 61.79 | 7, 4 | ok
separate 50, 1 zone, -8 C | 1.0, 1.0 | 0.5, 0.5 | 30, 30 | 60.0, 60.0 | 2, 2 | ok
separate 50, 1 zone, +6 C | 0.75, 0.75 | 0.25, 0.25 | 30, 30 | 60.0, 60.0 | 2, 2 | ok
separate 50, 2 zones, -8 C | 1.0, 1.0 | 0.5, 0.5 | 30, 30 | 60.0, 60.0 | 2, 2 | ok
separate 50, 2 zones, +6 C | 0.75, 0.75 | 0.25, 0.25 | 30, 30 | 60.0, 60.0 | 2, 2 | ok
separate 55, 1 zone, -8 C | 1.0, 1.0 | 0.5, 0.5 | 30, 30 | 60.0, 60.0 | 2, 2 | ok
separate 55, 1 zone, +6 C | 0.75, 0.75 | 0.25, 0.25 | 30, 30 | 60.0, 60.0 | 2, 2 | ok
separate 55, 2 zones, -8 C | 1.0, 1.0 | 0.5, 0.5 | 30, 30 | 60.0, 60.0 | 2, 2 | ok
separate 55, 2 zones, +6 C | 0.75, 0.75 | 0.25, 0.25 | 30, 30 | 60.0, 60.0 | 2, 2 | ok
CYCLE TABLE END houses 24 complete rows 24 not ok 1
rc=0
rc=0

VERDICT: PASS
