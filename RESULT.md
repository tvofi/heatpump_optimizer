# composed record at f75693c1

head=f75693c164aff7ef4fc01c9db6169f8f286d1551
main=659aa761a9d82437857193287e2270798c9fe431
tree=e5c46ff0d06a585c83914ce8515e62464d332783
VERDICT: PASS

The pull request's gate is scoped: 10 scripts run in the fast shards and the architecture pair in its own job; the other scripts are outside the measured closure of the diff. tests/entities.py and tests/features.py run as the gate runs them on a pull request (case_select, sample).

## Parts

part a: PASS (checks): class_ratchet rc=0 (GitHub job 160328230807, tests / fast (3.14, 4/4), this head); doc_claims rc=0 (GitHub job 160328230807, tests / fast (3.14, 4/4), this head); harness_headers rc=0 (GitHub job 160328230810, tests / fast (3.14, 2/4), this head); structure rc=0 (GitHub job 160328230810, tests / fast (3.14, 2/4), this head); closure_selftest rc=0 (GitHub job 160328230807, tests / fast (3.14, 4/4), this head); closures_no_copies rc=0 (GitHub job 160328230799, tests / closures, this head); mutation rc=0 (GitHub job 160327749235, tests / mutation, this head).
part b: PASS (entities): entities rc=0 (GitHub job 160328230820, tests / fast (3.14, 1/4), this head).
part c: PASS (feature suite and env_drift): features rc=0 (GitHub job 160328230809, tests / fast (3.14, 3/4), this head); env_drift claims-only rc=0 (GitHub job 160328230809, tests / fast (3.14, 3/4), this head).
part d: PASS (the other scripts in the diff's closure): cycle_lane rc=0 (GitHub job 160328230810, tests / fast (3.14, 2/4), this head); layout rc=0 (GitHub job 160328230809, tests / fast (3.14, 3/4), this head).
part e: PASS (instrument self-tests): instrument_self_tests rc=0 (GitHub job 160327749107, governance / instrument-self-tests, this head).
part g: PASS (browser): browser rc=0 (GitHub job 160328230788, tests / browser, this head).
part h: PASS (architecture score): arch_score rc=0 (ciproxy/4921-f75693c1-rec f781f03070); arch_score_head rc=0 (ciproxy/4921-f75693c1-rec f781f03070).
part i: PASS (instrument self-tests; parts e and i are one sweep): instrument_self_tests rc=0 (GitHub job 160327749107, governance / instrument-self-tests, this head).

## Required checks GitHub did not conclude, shown by a box

- arch-instrument rc=0 (ciproxy/4921-f75693c1-rec f781f03070: the two scripts of that job at this head; job 160328230777 was cancelled at its 60-minute limit inside arch_score.py)

## Required checks green at this head

- closures rc=0 (GitHub job 160328230799, tests / closures, this head)
- coverage rc=0 (GitHub job 160328230790, tests / coverage, this head)
- coverage-ratchet rc=0 (GitHub job 160348213817, tests / coverage-ratchet, this head)
- typing rc=0 (GitHub job 160328230793, tests / typing, this head)
- briefs rc=0 (GitHub job 160327749309, tests / briefs, this head)
- closure-scope rc=0 (GitHub job 160327749441, tests / closure-scope, this head)
- env-matrix rc=0 (GitHub job 160327749140, governance / env-matrix, this head)
- wave-script rc=0 (GitHub job 160327749113, governance / wave-script, this head)
- policy-docs rc=0 (GitHub job 160327749220, governance / policy-docs, this head)

## Still running

nothing
