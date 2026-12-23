batch=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
tree=d9ae9d482f3de5bdfc2436f535e0840f592b0bfa
base=ed93672c04138000de371b57df5c5c09f228bab3
part=h
setup: git fetch batch/r12-w1b sha=BATCH ok; worktree tree=TREE ok; env_drift --install-merge-driver rc=0 (already-installed); PYTHONPATH=tests/hastub import numpy,homeassistant rc=0; cloud-setup.sh --check rc=0
run.sh-shard6 HPO_FAST_SHARD=6/6 ./tests/run.sh rc=0 seconds=671
  MODE: SCOPED -- 43 script(s) run, 1 scoped out.
  SHARD: 6/6 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
  Result: 16 TEST SCRIPT(S) PASSED; 1 SCOPED OUT AND NOT RUN (tests/ha_contract.py, no changed file in its measured closure)

VERDICT: PASS

No nonzero rc, so no FAIL lines or log tail to report. Expected XFAIL and log-only Traceback/Error lines inside passing scripts (features_surface.py disk-full save test, flat-price known-defect XFAILs) are intended test output.
Not run by this part: parts a-g and i, and the batch-level result publication (part h only).
Comms addendum (cb841675) not fetched or followed by this seat.
METER started=2026-12-23T17:15:15Z finished=2026-12-23T17:31:04Z wall_s=949 logs_bytes=536486 model=claude-haiku-5-5
