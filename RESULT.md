batch=e62f56bbf76f39a2da9adcb5ec0b825167a74618
tree=6d1cc3827fc714ae2237d0558557af6e090e1751
base=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
part=b
run.sh HPO_FAST_SHARD=2/6 rc=0 seconds=1376
  MODE: FULL -- every test script runs, nothing is scoped out.
  SHARD 2/6: 1 TEST SCRIPT(S) PASSED HERE (tests/entities.py); ALL TEST SCRIPTS PASSED
  STEP run.sh-shard2 rc=0 1376s
  Import check (PYTHONPATH=tests/hastub python3 -c 'import numpy, homeassistant') rc=0
  env_drift.py --install-merge-driver rc=0 (already-installed)

VERDICT: PASS

Notes:
- Ran with GATE_SCOPE=auto, GATE_SCOPE_BASE=BASE, GOLDEN_MODE=drift, GOLDEN_REF=BASE, HPO_FAST_PLAN as specified, HPO_CI_EVENT/RUN_PART/SLOW unset, RUNNER_TEMP set to a fresh directory.
- Log lines printed as FAIL inside tests/entities.py's own check rows (a3:roster, a3:orjson, a3:finite) and Tracebacks with AttributeError in FakeCoordinator are emitted by the script's own negative-path checks (each sits beside an "ok" row for the fidelity case). The script's exit status is 0 and it reports ALL TEST SCRIPTS PASSED. I did not separately re-run those checks.
- Scoped-mode interpretation was not used: this shard ran in FULL mode as the log's MODE line states.
- Byte size of run log: 336280.

METER started=2026-12-23T17:45:51Z finished=2026-12-23T18:14:38Z wall_s=1727 logs_bytes=336280 model=claude-haiku-5-5
