# ciproxy-batch-tools-99585f95-entities-again: result

head=99585f95dd47b3f65b821d0522ac9534636bcf15
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee (pinned via update-ref refs/remotes/origin/main)
Environment: PYTHONPATH=tests/hastub, python 3.14.7, numpy present, homeassistant not installed.

Planned commands:
- PYTHONPATH=tests/hastub python3 tests/entities.py  rc=0  seconds=1569

entities.py rc=0 seconds=1569

Note on FAIL lines: the log holds 58 lines beginning "  FAIL". These are the self-test's negative controls (the checker is fed deliberately bad input, and an ok line asserts it rejects it). Sampled lines 2211-2239 confirm this; the other FAIL lines were not each read. The run's exit code is 0 and its last line is "ALL 3374 ENTITY CHECKS PASSED".

Log: logs/entities.log (host paths replaced).

VERDICT: PASS
