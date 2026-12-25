# RESULT ciproxy-job-d12-layered2-e404079a

VERDICT: FAIL layered.sh rc=0 or table.txt not COMPLETE

head=e404079adf98ea003934175514dabc22ca56fb77
target=c60b694056ab13481c3d6ee75f4aba9860d337ed
main=659aa761a9
tree=1dad4e956d6fe41d7f399e19cc3aac70efd68593

- setup (unshallow, checkout c60b694056ab13481c3d6ee75f4aba9860d337ed, present e404079adf98ea003934175514dabc22ca56fb77): PASS
- layered.sh HOURS=36 HOUSES="12 13": FAIL rc=0

table.txt tail:
    | about 3 K | top   | v112  | even=279.17 bill=304.01 kwh_hot=219.26 kwh_heat=15.96 under=0.00 over=0.34 room=23.70 gap=3.45 room_min=22.72 lowtop=374.07 short_kwh=0.19 cut_kwh=33.30 starts=53.00 | null=0.86 | even by start 62.5 73.3 76.8 66.6
    | about 6 K | mean  | v112  | even=301.67 bill=324.66 kwh_hot=230.29 kwh_heat=10.09 under=0.00 over=0.30 room=23.67 gap=7.03 room_min=22.56 lowtop=169.94 short_kwh=0.00 cut_kwh=70.04 starts=65.00 | null=0.57 | even by start 66.9 80.3 81.2 73.3
    | about 6 K | split | v112  | even=251.45 bill=268.79 kwh_hot=134.47 kwh_heat=84.46 under=0.00 over=0.00 room=23.57 gap=4.53 room_min=22.66 lowtop=801.53 short_kwh=0.37 cut_kwh=2.83 starts=48.00 | null=1.38 | even by start 56.2 71.8 67.7 55.8
    | about 6 K | top   | v112  | even=283.09 bill=306.11 kwh_hot=217.97 kwh_heat=16.58 under=0.00 over=0.20 room=23.63 gap=6.95 room_min=22.55 lowtop=267.56 short_kwh=0.00 cut_kwh=32.55 starts=62.00 | null=0.77 | even by start 62.4 75.9 78.4 66.4
    | 30 lives of 30, 0 failed: COMPLETE

log tail (last 40 lines):
    | sum over the starts; room is a mean, room_min the lowest; null: the widest gap one start's money makes under moved prices
    | about 3 K | mean  | v112  | even=284.40 bill=309.56 kwh_hot=230.77 kwh_heat=8.16 under=0.00 over=0.31 room=23.73 gap=3.55 room_min=22.73 lowtop=291.88 short_kwh=0.18 cut_kwh=54.49 starts=60.00 | null=0.04 | even by start 62.1 76.0 76.8 69.5
    | about 3 K | split | v112  | even=261.08 bill=279.71 kwh_hot=141.01 kwh_heat=79.23 under=0.00 over=0.37 room=23.64 gap=2.33 room_min=22.74 lowtop=910.05 short_kwh=0.56 cut_kwh=1.11 starts=39.00 | null=2.12 | even by start 55.5 74.6 72.1 58.8
    | about 3 K | top   | v112  | even=279.17 bill=304.01 kwh_hot=219.26 kwh_heat=15.96 under=0.00 over=0.34 room=23.70 gap=3.45 room_min=22.72 lowtop=374.07 short_kwh=0.19 cut_kwh=33.30 starts=53.00 | null=0.86 | even by start 62.5 73.3 76.8 66.6
    | about 6 K | mean  | v112  | even=301.67 bill=324.66 kwh_hot=230.29 kwh_heat=10.09 under=0.00 over=0.30 room=23.67 gap=7.03 room_min=22.56 lowtop=169.94 short_kwh=0.00 cut_kwh=70.04 starts=65.00 | null=0.57 | even by start 66.9 80.3 81.2 73.3
    | about 6 K | split | v112  | even=251.45 bill=268.79 kwh_hot=134.47 kwh_heat=84.46 under=0.00 over=0.00 room=23.57 gap=4.53 room_min=22.66 lowtop=801.53 short_kwh=0.37 cut_kwh=2.83 starts=48.00 | null=1.38 | even by start 56.2 71.8 67.7 55.8
    | about 6 K | top   | v112  | even=283.09 bill=306.11 kwh_hot=217.97 kwh_heat=16.58 under=0.00 over=0.20 room=23.63 gap=6.95 room_min=22.55 lowtop=267.56 short_kwh=0.00 cut_kwh=32.55 starts=62.00 | null=0.77 | even by start 62.4 75.9 78.4 66.4
    | 30 lives of 30, 0 failed: COMPLETE
    | layered.sh rc=0
