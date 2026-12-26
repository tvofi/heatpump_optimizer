# RESULT: 4935-abdbc164-score

head=abdbc16458d5510bbc7f9ced2303a442cac5e439
base=959b258ff49d51b2a8e3d45f9c74910b8077b85f
One Mac under load, python3 -I, nice 18; not a cloud box. main-tool is the base's tools/audit/archscore and tests/structure.py, from a checkout of the base, under a 300 s alarm (rc 142 = the alarm).

self-test rc=0 wall=0s user 0.08 sys 0.08  load=9.68 21.25 49.53
head-tool rc=0 wall=144s user 125.18 sys 7.72  load=9.17 16.59 43.19
main-tool rc=142 wall=300s user 205.98 sys 12.07  load=33.48 36.54 44.55

Architecture score: dS +1.4222 IMPROVES
  coord_footprint 2542 -> 2499  +0.0246
  coordinator_multiassigned_attrs 96 -> 89  +0.1081
  coordinator_private_reach 3 -> 2  +0.4150
  card_clone_copies 87 -> 47  +0.8745
  card_rule_copies 39 -> 12  (gate only)
PASS: dS +1.4222 IMPROVES, no gate metric rose
