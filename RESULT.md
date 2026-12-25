head=2d960d090165f03f968d9f9980b2b1939ec28733
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
tree=9afb140c21a47f7fc49fa7d8ea9941c31ab35f8a
note: origin/main is 0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c, not the named main
install rc=0
typing_ruler --mypy rc=0 seconds=31
  ok   mypy exited 0 or 1 (clean, or errors found)
########## errors by module (reported, not ratcheted) ##########
  ok   errors did not grow
  ok   type_ignores did not grow
VERDICT: PASS
mypy census (tests/typing_ruler.py --mypy --emit): errors=0 by_code={} type_ignores=0 (recorded in tests/typing_budgets.json: errors 0, by_code {}, type_ignores 0; no growth)
note: origin/main at fetch was 0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c; the named main dc1c212439389e7d4ab7e29e49026b847fb2b64c is an ancestor of it, so the typing run is at the named head 2d960d09 and does not depend on main.
note: the first ruler run printed checks only, no census numbers; the --emit re-run printed the census above. Both logs are in ciproxy-batchc-2d960d09-typing-logs/.
