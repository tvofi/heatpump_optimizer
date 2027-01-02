INCOMPLETE

Live review of R13-SYSID-ONE-FIT. Newest head read: 898ce99426d464ddac0341dff0c56ebaeb11b9d0. Base 10023b669a0a. The fixer has not frozen a head.

Findings are in FOUND.tsv. F1 and F3 are corrected at 898ce99426, checked by my own runs. F2 is open.

Main questions so far
- The removed fit: production never reached it. Every production arm declares a plant, and only an arm without one called `identify()`. Its noise, rank, drift and settle checks never ran in a home.
- The house's loss in wind and rain, told right: bias 0.0 % in every steady and changing sky tried; the base read +15 % on one zone and +11.7 % on two zones at 5 m/s, and +24 % at 8 m/s, all admitted. Calm nights are the same at both ends.
- Told wrong: F2.
- The one-zone size: F1 and F3, both corrected.

Harnesses on this branch: nights.py with f1_step.py, f1_nights.py, f2_told.py, f3_group.py, f3_same.py, c4_sky.py, c6_valve.py and c9_drift.py. HEAD_TREE and BASE_TREE name the two checkouts.
