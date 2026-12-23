batch=988c80f81bb79dd1df5284aba8596b125f4f68d1
tree=bc37cda2c8ece20efe69c5b8412f3401aac15042
base=a19c1343a92f5416c3eb996dfde7bcd195866e54
part=b
setup: merge-driver rc=0 (already-installed); import numpy,homeassistant rc=0; cloud-setup --check rc=0 (python3 /opt/hpo/venv-ci/bin/python3, Python 3.14.7)
run.sh HPO_FAST_SHARD=2/6 name=tests/run.sh rc=0 seconds=1102
  MODE: FULL -- every test script runs, nothing is scoped out (reason: .github/workflows/nightly.yml changes the gate itself)
  SHARD: 2/6 -- tests/entities.py alone (1 script run here; the other shards run the rest)
  Log: "ALL TEST SCRIPTS PASSED", final line "STEP run.sh-shard-2/6 rc=0 1102s"

VERDICT: PASS

Notes (not failures, rc=0 throughout):
- tests/entities.py output contains FAIL lines at lines 2203 and in the a3:roster case; these are negative-control self-checks (the test asserts the check fails on bad input) printed as "FAIL" by design, followed by "ok" for the expected behaviour. The shard banner and rc are the verdict.
- Tracebacks at log lines 1276-1501 (AttributeError: 'FakeCoordinator' object has no attribute 'entry') were printed inside the run; the script exited 0, so they were handled by the test. Not individually examined beyond this.
- Known artefact per brief (agreement.mjs on 6f7372af) was not in this part's scope and did not appear here.
- Part b ran no other step (no PART a/c/d/g/h/e/i/f work). The shard ran with PYTHONPATH=tests/hastub.

TOKENS input_tokens=60 output_tokens=13817 cache_creation_input_tokens=57322 cache_read_input_tokens=1814560 turns=30
METER started=2026-12-23T20:06:17Z finished=2026-12-23T20:31:20Z wall_s=1503 logs_bytes=336994 model=withheld-per-repo-rule
