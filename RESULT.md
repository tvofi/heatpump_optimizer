INCOMPLETE: burst3 test-gap pieces p001..p052 continue running in <=10m slices (cutoff 17:50Z, off burst2/burst3 by 18:30Z).
Not done:
- Remaining 228 of 238 unrun burst only.json sites in <=10m pieces on hpo-burst3 (2 rows done in p001, 8 rows rc=0 in p002, p003 running).
- Hourly shared/balance.md tracking and post-18:00Z / hpo-workers (CT121) shift.
Done (steps 1-3):
- Stopped hpo-burst pass2.py night workers cleanly at checkpoint/retire: killed promote6.sh (PID 136598) and set workers=0; super.py (PID 806628) retired workers 0..5 (PIDs 874074, 831528, 876044, 876072, 876110, 876141) cleanly (logs/burst_retire.log).
- Checked agy jobs on hpo-burst: g40 (18513) finished rc=1 (6/3535), g13-run (4055784) finished rc=1 (8/3533), g6-run entities (4055780) finished rc=1 (10/3527), g6-run features (4055781) active; no stopped/zombie/superseded agy runs left.
- Confirmed <30m scripts for g48, g50, rev-g3, g19-notices-mut, g19-mp-tail already running on hpo-burst2 (logs/burst2_status.log).
- Started <=10m test-gap pieces (timeout 540s, nice -n 19) on hpo-burst3 from 238 unrun only.json sites: p002 (tests/features_dhw.py, 8/8 rows) rc=0 in 76s (logs/p002.log, logs/p002.jsonl, logs/p002.rc); p001 (tests/finite_boundary.py, 2/9 rows) and p003 running (logs/p001.log, logs/p003.log).
- Load & free memory after actions: hpo-burst 26.74/36.63/44.28 (17G free, 38G avail); hpo-burst2 16.88/16.89/14.24 (4G free, 18G avail); hpo-burst3 3.37/2.83/3.02 (4G free, 17G avail).
