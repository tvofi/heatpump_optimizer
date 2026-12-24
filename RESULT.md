VERDICT: PASS

# ciproxy-batchb-139858e6-entities: RESULT

- head: 139858e66b6d99e83b0952e17694190f6b140898 (detached, no merge)
- main: dc1c212439389e7d4ab7e29e49026b847fb2b64c (head does not contain it as an ancestor; the brief says no merge)
- tree: see the commit's tree
- environment: PYTHONPATH=tests/hastub, homeassistant not installed, full history fetched (`git fetch --unshallow --tags origin`)

## Commands (planned: 1, run: 1)

- `python3 tests/entities.py` -> rc=0 (ran whole)

## Outcome

The script ended with `ALL 3332 ENTITY CHECKS PASSED` and rc=0.

The brief expected one red row, the stale mutation row for switch.py is_on (75b2d3a4). That row did not appear as a red line in this run, and the script did not exit non-zero. Reported as observed; not judged here.

The log holds 58 lines beginning with `FAIL`, inside probe sections of the run (for example a3:roster, a3:no_constructor_defaults, a4:bridged, a5:pages_ok, a8:register_once, a9:no_growth, hb:changed_save, hb:positive_control). They are published in full in entities.log, as the brief asks. The full text of each is there, and the summary line is the last one.

Paths in the log were made repository-relative (the box prefix was removed). No other line was changed.
