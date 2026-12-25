head=d731a13c80846eefca38470371d63e41a70608d5
main=381da76e7e8f303993c2fafa6b79775b8ae1e422
topic=ciproxy-tb15-clos-d
scope=node lanes selected by closure.py select (mode FULL, 44 scripts): tests/card.mjs, tests/card_drift.mjs, tests/md_tables.mjs
producer added: tests/plan_view.py (card.mjs and card_drift.mjs read its payload; the scoped list without it fails, see attempt1)

tests/plan_view.py rc=0 seconds=26
tests/card.mjs rc=0 seconds=312
tests/card_drift.mjs rc=0 seconds=8
tests/md_tables.mjs rc=0 seconds=16

notes:
- The card.mjs.out and card_drift.mjs.out files are empty; the derive log records their exit as 0 and their .json records are non-empty and parse.
- attempt1 (superseded, logs in logs-attempt1/): recording the three node scripts alone gave card.mjs rc=1 and card_drift.mjs rc=1, reason "FAIL: plan payload ... not found -- run tests/plan_view.py first". Adding plan_view.py as the producer fixed both. Not published as a result.
- record-only: tests/closures.json was not touched.
- Timings are from derive.log timestamps (record start to done), not the recorder's own lane clocks.

VERDICT: PART-PASS node-lanes
