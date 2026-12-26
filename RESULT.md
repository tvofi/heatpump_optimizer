# composed record at 9cd84063

head=9cd84063b9e1374a75d9b33ff33722224c736f11
main=fa4cebecc866c65898c444af7b823637e8886d04
tree=d88d6d8ea2e005ff1e98c134b3f8778d26cefe1f
VERDICT: PASS

The gate is scoped as GitHub ran it on the pull request; tests/entities.py and tests/features.py run as case_select samples there.

## Parts

part a: PASS (checks): class_ratchet rc=0 (GitHub job 160402658199, tests / fast (3.14, 4/4), this head); doc_claims rc=0 (GitHub job 160402658199, tests / fast (3.14, 4/4), this head); harness_headers rc=0 (GitHub job 160402658190, tests / fast (3.14, 2/4), this head); structure rc=0 (GitHub job 160402658190, tests / fast (3.14, 2/4), this head); closure_selftest rc=0 (GitHub job 160402658199, tests / fast (3.14, 4/4), this head); closures_no_copies rc=0 (GitHub job 160402658165, tests / closures, this head); mutation rc=0 (GitHub job 160402102968, tests / mutation, this head).
part b: PASS (entities): entities rc=0 (GitHub job 160402658171, tests / fast (3.14, 1/4), this head).
part c: PASS (feature suite and env_drift): features rc=0 (GitHub job 160402658179, tests / fast (3.14, 3/4), this head); env_drift claims-only rc=0 (GitHub job 160402658179, tests / fast (3.14, 3/4), this head).
part d: PASS (the other scripts in the diff's closure): the four fast shards rc=0 (GitHub job 160402658171, tests / fast (3.14, 1/4), this head; GitHub job 160402658190, tests / fast (3.14, 2/4), this head; GitHub job 160402658179, tests / fast (3.14, 3/4), this head; GitHub job 160402658199, tests / fast (3.14, 4/4), this head).
part e: PASS (instrument self-tests): instrument_self_tests rc=0 (GitHub job 160402102961, governance / instrument-self-tests, this head).
part g: PASS (browser): browser rc=0 (GitHub job 160402658119, tests / browser, this head).
part h: PASS (architecture score): arch_score rc=0 (GitHub job 160402658142 at this head, the step ended ok in 3360 s before the job was cancelled); arch_score_head rc=0 (GitHub job 160356731757, tests / arch-instrument, success at 7c9b851d, since which only tests/closure.py and tests/closures.json differ).
part i: PASS (instrument self-tests; parts e and i are one sweep): instrument_self_tests rc=0 (GitHub job 160402102961, governance / instrument-self-tests, this head).

## Required check GitHub did not conclude at this head

GitHub job 160402658142 (tests / arch-instrument) reached its 60-minute limit with no failing line; the named-check text of the admin run answers it.

## Required checks green at this head

- closures rc=0 (GitHub job 160402658165, tests / closures, this head)
- coverage rc=0 (GitHub job 160402658198, tests / coverage, this head)
- coverage-ratchet rc=0 (GitHub job 160423209969, tests / coverage-ratchet, this head)
- typing rc=0 (GitHub job 160402658160, tests / typing, this head)
- briefs rc=0 (GitHub job 160402102982, tests / briefs, this head)
- closure-scope rc=0 (GitHub job 160402102969, tests / closure-scope, this head)
- env-matrix rc=0 (GitHub job 160402102980, governance / env-matrix, this head)
- wave-script rc=0 (GitHub job 160402102958, governance / wave-script, this head)
- policy-docs rc=0 (GitHub job 160402103092, governance / policy-docs, this head)

## Still running

nothing
