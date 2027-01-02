## Summary
Rebalanced server workload per G52 (`r13-job-g52-0102`):
1. Retired all 6 `pass2.py ... night` workers on `hpo-burst` cleanly via `super.py` (`workers=0` after stopping `promote6.sh` PID `136598`): workers `0..5` (PIDs `874074`, `831528`, `876044`, `876072`, `876110`, `876141`) retired between `16:48:58Z` and `16:53:00Z`.
2. Audited `agy` processes on `hpo-burst`: zero stopped/zombie/superseded `agy` processes (`g40` and `g13-run` `entities.py` finished cleanly to completion; only `g6-run` `features.py` remains active).
3. Verified `<30 min` runs (`g48`, `g50`, `rev-g3`, `g19-notices-mut`, `g19-mp-tail`) are active on `hpo-burst2`.
4. Split the `238` unrun `only.json` sites into `52` pieces of `<=10 min` (`timeout 540`, `nice -n 19`) on `hpo-burst3`: `p002` (`tests/features_dhw.py`, 8 sites) completed `rc=0` with `8` rows in `logs/p002.jsonl`; `p001` (`tests/finite_boundary.py`, `2` rows written so far) and `p003` (`tests/features_dhw.py`) are running with cutoff `17:50Z`.

## Commands and Logs
- `timeout --signal=TERM --kill-after=30 540 nice -n 19 python3 ckpt.py run tests/features_dhw.py pieces/p002.json pieces/p002.jsonl` -> `rc=0` (`logs/p002.log`, `logs/p002.rc`, `logs/p002.jsonl`)
- `timeout --signal=TERM --kill-after=30 540 nice -n 19 python3 ckpt.py run tests/finite_boundary.py pieces/p001.json pieces/p001.jsonl` -> running (`logs/p001.log`, `logs/p001.jsonl`)
- `logs/burst_retire.log`, `logs/burst2_status.log`, `logs/burst3_status.log`
