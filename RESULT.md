# composed record at d678adf5

head=d678adf52766be84630b83d237a4728b8d0cb50c
main=959b258ff49d51b2a8e3d45f9c74910b8077b85f
tree=fac50b94833cf17551e6c363252cfb32e16de702
VERDICT: PASS

One file on top of abdbc16458: tools/audit/seat/r10_deeplink_mutants.py. tests/class_ratchet.py, tests/entities.py and 11 self-test steps read it and ran again; the rest is carried.

## Parts

part a: PASS (checks): class_ratchet rc=0 (ciproxy/4935-d678adf5-anchors1 9ce51da47f0e, ciproxy/4935-d678adf5-anchors2 5fddd4116bf9, ciproxy/4935-d678adf5-anchors3 3417c82579bc, this head); doc_claims, harness_headers, structure, closure selftest and no-copies carried from abdbc16458.
part b: PASS (entities): entities rc=0 (ciproxy/4935-d678adf5-anchors1 9ce51da47f0e, ciproxy/4935-d678adf5-anchors2 5fddd4116bf9, ciproxy/4935-d678adf5-anchors3 3417c82579bc, this head).
part c: PASS (feature suite and env_drift): rc=0 (carried from abdbc16458, GitHub job 160484125625, tests / fast (3.14, 3/4); carried from abdbc16458, GitHub job 160484125638, tests / fast (3.14, 2/4)).
part d: PASS (the other scripts in the diff's closure): rc=0 (carried from abdbc16458, GitHub job 160484125595, tests / fast (3.14, 1/4); GitHub job 160534242705, tests / fast (3.14, 2/4), this head; carried from abdbc16458, GitHub job 160484125625, tests / fast (3.14, 3/4); carried from abdbc16458, GitHub job 160484125629, tests / fast (3.14, 4/4)).
part e: PASS (instrument self-tests): instrument_self_tests rc=0 (carried from abdbc16458: 102 steps of GitHub job 160483654240 and the box steps of ciproxy/4935-abdbc164-selftests39 c664946533e5; run again on ciproxy/4935-d678adf5-anchors1 9ce51da47f0e, ciproxy/4935-d678adf5-anchors2 5fddd4116bf9, ciproxy/4935-d678adf5-anchors3 3417c82579bc, this head: beat-job-rows, beatd, hooks-setup, merge-train, mutant-driver-anchors, open-pr, outside-contract, owner-only-channel, pr-args, selftest-wiring, update-pr).
part f: PASS (closures): rc=0 (carried from abdbc16458, GitHub job 160484125637, tests / closures).
part g: PASS (browser): rc=0 (GitHub job 160534242648, tests / browser, this head).
part h: PASS (architecture score): arch_score and arch_score_head rc=0 (carried from abdbc16458, GitHub job 160484125602, tests / arch-instrument).
part i: PASS (instrument self-tests; parts e and i are one sweep): instrument_self_tests rc=0 (carried from abdbc16458: 102 steps of GitHub job 160483654240 and the box steps of ciproxy/4935-abdbc164-selftests39 c664946533e5; run again on ciproxy/4935-d678adf5-anchors1 9ce51da47f0e, ciproxy/4935-d678adf5-anchors2 5fddd4116bf9, ciproxy/4935-d678adf5-anchors3 3417c82579bc, this head: beat-job-rows, beatd, hooks-setup, merge-train, mutant-driver-anchors, open-pr, outside-contract, owner-only-channel, pr-args, selftest-wiring, update-pr).

## Required checks

- closures rc=0 (carried from abdbc16458, GitHub job 160484125637, tests / closures)
- mutation rc=0 (carried from abdbc16458, GitHub job 160483654299, tests / mutation)
- coverage rc=0 (carried from abdbc16458, GitHub job 160484125581, tests / coverage)
- coverage-ratchet rc=0 (carried from abdbc16458, GitHub job 160504079500, tests / coverage-ratchet)
- typing rc=0 (GitHub job 160534242649, tests / typing, this head)
- briefs rc=0 (GitHub job 160533793042, tests / briefs, this head)
- closure-scope rc=0 (GitHub job 160533793110, tests / closure-scope, this head)
- browser rc=0 (GitHub job 160534242648, tests / browser, this head)
- arch-instrument rc=0 (carried from abdbc16458, GitHub job 160484125602, tests / arch-instrument)
- env-matrix rc=0 (GitHub job 160533792960, governance / env-matrix, this head)
- wave-script rc=0 (GitHub job 160533793025, governance / wave-script, this head)
- policy-docs rc=0 (GitHub job 160533792993, governance / policy-docs, this head)
- hassfest rc=0 (GitHub job 160533792842, hassfest / hassfest, this head)
- budget-raise-gate rc=0 (GitHub job 160537090806, 160533935270, 160533792962, budget-raise-gate / budget-raise-gate, this head)

validate / validate-hacs is red at this head on a failed fetch of hacs.json; no line answers it here, a named row does.
- Analyze rc=0 (GitHub job 160533793036, codeql / Analyze (actions), this head)
- Analyze rc=0 (GitHub job 160533792898, codeql / Analyze (javascript-typescript), this head)
- Analyze rc=0 (GitHub job 160533792967, codeql / Analyze (python), this head)
