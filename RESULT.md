head=a077656d12704a9ab9fdadc1281d587965e509ce
target=main 88b4b39842505cf7c2b084d1c38ee3a5de9623ee
job=ciproxy-cardbatch-a077656d-entities (card batch #4920, entities)
setup: python 3.14.7; venv-ci from tests/requirements-ci.txt (--require-hashes, rc=0); PYTHONPATH=tests/hastub; homeassistant not installed

Planned commands (1 of 1 run):
  tests/entities.py (whole) -- rc=0

entities rc=0 seconds=1422

Result: "ALL 3356 ENTITY CHECKS PASSED", rc=0.

Notes on the log (logs/entities.log, host paths replaced with <repo>/<home>/<tmp>):
- Lines beginning "FAIL" inside the log are the negative controls' own detail. Each is followed by an "ok" line confirming the control failed as it should (e.g. "ok   a10:no_credential fails a payload that still carries the token"). The rc is 0.
- About 16 tracebacks (around log lines 1278-1493) are handled exceptions from FakeCoordinator in the boost/store tests ("Could not persist boost state"). They are expected test noise, not failures.
- Sampler lines "hb:positive_control ... sampler did not run: TimeoutExpired" come from py-spy timing out in the heartbeat positive control; the check itself passed.

VERDICT: PASS
