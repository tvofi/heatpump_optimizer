head=caff9e3db1200d116c13d0e46c4c9e575c172df8
main=0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c

Planned commands:
- entities: PYTHONPATH=tests/hastub python3 tests/entities.py (venv python) -- NOT RUN TO COMPLETION

entities rc=NOT-RECORDED seconds=NOT-RECORDED
The run was ended by an orchestrator STOP before it wrote its exit code. The log (entities.sanitized.log) ends mid-run, in the ruleset-reader checks, so the run did not finish.

FAIL lines seen before the stop: 58 (listed in FAIL_LINES.txt; each sits in entities.sanitized.log with its following lines). Not classified here: the run is incomplete.
FakeCoordinator AttributeError tracebacks (log lines ~1278-1385, "'FakeCoordinator' object has no attribute 'entry'") were not classified either.

STOP: the orchestrator's inbox said "The head moved. Publish what you have, then claim the next job from the queue." The brief says never claim after a STOP, so no next job was claimed.

VERDICT: INCOMPLETE (stopped)
