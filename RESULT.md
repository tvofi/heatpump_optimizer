head=0cfc99a3b7d347cdd146408c4c5e1731941bef52
target=0cfc99a3b7d347cdd146408c4c5e1731941bef52
main=f7f259e2b425f06fdd9fedc797211606238c8e2c
tree=8635172235cc455ad7dd607f2d1f67eef2c13db5
checkout=fec11c3b5d089537d6bf4e4c6760eda1aacc9eac (head merged with origin/main, clean merge, no conflicts)

Commands (GATE_SCOPE=auto, GATE_SCOPE_BASE=origin/main; log kept on the seat only):
rc=1  GATE_SCOPE=auto ./tests/run.sh   (MODE: SCOPED -- 39 script(s) run, 5 scoped out)
rc=0  python3 tests/structure.py
rc=0  node tools/policy/policy_lint.mjs
rc=0  node tools/policy/brief_lint.mjs
rc=0  python3 tests/closure.py no-copies
rc=0  python3 tests/mutation_table.py --base origin/main --max 0

FAIL lines:
  [22:54:44] FAILED python3 tests/golden.py (201s)

Not run: the comms addendum (seat_comms.sh) was not fetched or executed; the seat ran without an inbox.
VERDICT: FAIL
