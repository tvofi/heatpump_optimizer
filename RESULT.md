VERDICT: INCOMPLETE (stopped)

head=21796090fdc89e2c534d6db96ad30c6e36fddef5
main=638ef80fdb1f990188cb8d0341f410251e81b5bf

Planned commands (each with its rc or NOT RUN):
- tests/features.py (whole, PYTHONPATH=tests/hastub): NOT RUN TO COMPLETION -- stopped by orchestrator STOP after the last wait at 15:32 UTC; no exit code was written (no features.rc).

Other expected scripts: not run in this box (the brief's batch was stopped before the next script started).

Stopped run, progress: about 6222 `ok` lines printed, 0 `FAIL` lines seen in the log so far. The Tracebacks and error lines in logs/features.log (solver blow-up, singular matrix, AttributeError on _BlockFloorCoord, missing HTTP session) are printed by tests that exercise error paths; they are not verified here as planted or as failures, and the run did not finish to show a rc. Those lines are not scored as results.

Not verified by this run: whether tests/features.py passes as a whole.

Note: the log is the complete log up to the stop, host paths replaced with <home>, <repo>, <tmp>.
