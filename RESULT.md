# ciproxy-d2-abl-armsc: D2 ablation `armsc`

- head (detached checkout): 7bb63f7bc12e3b1e6e3fde01ae935e1febff44ca
- probe fetched: probe/r12-d2-abl6 at 5b3849d4adf67e2b28244bf2f596b2a112cb62be
- command: `bash d2_late/run.sh abl python3 TIN 2 u2` (run detached, one command, nothing beside it)
- exit code: 0
- python: 3.14.7; numpy: 2.5.5
- PYTHONPATH=tests/hastub set for the run
- traceback: none (the log holds no Traceback, FAIL or Error line)
- output: d2_late/out/abl-u2.txt, d2_late/out/rows-base.jsonl, d2_late/out/rows-u2.jsonl, d2_late/out/nul-base.jsonl, d2_late/out/nul-u2.jsonl, d2_late/out/run.log
- partial push of the abl-*.txt and rows-*.jsonl was made at about the 25-minute mark (before the run ended)

VERDICT: PASS
