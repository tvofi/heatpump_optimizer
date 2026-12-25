VERDICT: PART-PASS

head=95d258172f6954be06457e459bf3642b65434a26
main=638ef80fdb1f990188cb8d0341f410251e81b5bf

Part: node lanes of tests / closures, #4922 (ciproxy-clp-4922-95d25817-d). Scripts selected by the diff 638ef80f..95d25817: tests/card.mjs and tests/card_drift.mjs. The diff touches no other non-Python script; tests/md_tables.mjs and the other .mjs/.sh files are outside the selected set.

Expected scripts:
tests/card.mjs rc=0 seconds=215.5
tests/card_drift.mjs rc=0 seconds=6.1

Ordering: tests/plan_view.py was run once ahead of the recording (as tests/run.sh does) to write the plan payload these two scripts read. It exited rc=0; it is a Python producer recorded by another lane, not part of this lane's set. A first recording attempt without the payload failed both scripts with rc=1 (missing payload); it was discarded and the recording redone, and only the second run is published.

Recording: derive_closures.sh --scripts-from <lane list> --record-only, under strace, with OMP/OPENBLAS/MKL threads=1 and PYTHONPATH=tests/hastub. GOLDEN_REF left at its default (origin/main). tests/closures.json was not touched.

Records: ciproxy-rec/card.mjs.json, ciproxy-rec/card_drift.mjs.json; logs: ciproxy-rec/derive.log, ciproxy-rec/plan_view.log. Host paths replaced by <box>.
