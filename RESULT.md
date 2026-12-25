head=32ae616ba0b6417f140332b352d3b14cf1afbd12
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
doc_claims rc=0 seconds=405
structure rc=0 seconds=185
harness_headers rc=0 seconds=210
env_drift rc=0 seconds=127
golden rc=0 seconds=341
card rc=1 seconds=0
card_drift rc=1 seconds=0
arch_score_head ABSENT-OR-NOT-RUN

## FAIL lines (3 lines after each), planted self-test lines not excluded
### doc_claims
    | 31:  ok   the build exits 0 with no FAIL line
    | 32-  ok   every README Documentation row is a built page
    | 33-  ok   docs/ecl110.md still resolves: a pointer to docs/heat-curve.md in the tree, a redirect to its page on the site
    | 34-  ok   no built page requests anything from a third party
    | --
    | 65:  ok   a minimal tree builds: its README and its one row, exit 0, no FAIL line (baseline)
    | 66-  ok   a dead anchor makes the build red
    | 67:  ok   a build that dies without a FAIL line is red, naming its exit
    | 68-  ok   two anchor-free documents with one page name are red, naming the collision (not only through a dead anchor)
    | 69-  ok   a tree with no tracked-file list is red
    | 70-  ok   a missing build script is red with no page built
### card
    | 1:FAIL: plan payload /tmp/plandata-456ec4289a59.json not found — run tests/plan_view.py first
### card_drift
    | 1:FAIL: plan payload /tmp/plandata-456ec4289a59.json not found -- run tests/plan_view.py first

VERDICT: INCOMPLETE
