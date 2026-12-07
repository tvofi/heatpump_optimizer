Fix review: merge 6ef0eb9fb101541ada26d5e9e6973560b268d7e8

bus-nonce: 36cc4dac962a906b9326667a5946deb4

## Summary

Round 1, full scope. The diff admits actions/setup-node@8fccf151 (v7.2.0) beside v7.1.0 in codeowners_gap.py ALLOWED_USES, with one self-test null at the pin and one probe one character off it, plus a delivery row. It touches no custom_components/ or www/ path, so no D12 axis is reached. VERSION, the manifest and the notes heading are untouched (ev/diffstat.txt).

## Evidence

- RESULT head self-test: SELF-TEST: 59 probe(s), 20 null(s), 0 wrong, rc=0; --check reads uncovered_files=0 rc=0 (ev/mutation.txt).
- RESULT hand mutant admit deleted: FAIL NULL setup-node at its v7.2.0 pin: grader not pinned, 1 wrong, rc=1, which is the reason the fix states (ev/mutation.txt).
- RESULT hand mutant admit one character off (ce to cf): FAIL PROBE one character off, grader PINNED, plus FAIL NULL, 2 wrong (ev/mutation.txt). The probe stops the admit from turning into a prefix admit.
- RESULT null control: base merged with #4140 6c4cf5f0 reads uncovered_files=21, pinned_by_base_restore=147, rc=1. Head merged with 6c4cf5f0 reads uncovered_files=0, pinned_by_base_restore=168, rc=0, self-test 59/20/0. This matches the body's figures (ev/merge_checks.txt).
- RESULT #4140 has moved to 5afd3684 since the body was written. Head merged with 5afd3684 reads uncovered_files=0, rc=0, and all 12 setup-node uses are at 8fccf151 (ev/merge_4140_current.txt).
- RESULT git merge-tree --write-tree origin/main head: rc=0, no conflict (ev/merge_checks.txt).
- RESULT vacuous_probe: PASS, 0 changed production files, rule A 0, B 0, C 0 (ev/vacuous_probe.txt).
- RESULT CI: merge_train classify reads GREEN 6ef0eb9fb101541ada26d5e9e6973560b268d7e8 pending: none red: none, rc=0 (ev/classify.txt). tests / nightly-status failure is not in the owed-reds set, so it gets no answer and does not block.
- RESULT the role-file diff against origin/main is empty, so the contract read is current.
- The body's scoped-gate figures (entities 2896 and harness headers 112) were not re-run here. CI's gate is green at this head, and that run is cited in their place.
