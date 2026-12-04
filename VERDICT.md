Fix review: merge ed4340d17e5ce9980c83cfdb872385bca78551d2

bus-nonce: 01d10915a093bf5248d437122d5536a3

## Summary

Round 1, full review at head ed4340d17e5ce9980c83cfdb872385bca78551d2 (base 795b2fe72aab). Instrument and prompt-text PR; no `custom_components/` line, so the kernels rule it introduces does not apply to its own review.

## Evidence

- RESULT: CI: `GREEN ed4340d17e5ce9980c83cfdb872385bca78551d2 pending: none red: none` (merge_train.py classify, rc 0; ev/classify.txt). The packet's `tests / nightly-status` failure is not in `merge_train.py owed-reds`, so it owes no answer.
- RESULT: merge-tree: `git merge-tree --write-tree origin/main <head>` rc 0, clean (ev/merge-tree.txt).
- RESULT: roles drift: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- RESULT: figures re-derived at head (ev/head-figures.txt): replay_draws `0 failed`; cloud_dispatch `201 checks, 0 failed`; toolchain `42 checks, 0 failed`; selftest_wiring `160 self-testing, 160 wired, 0 unwired`; selftest_scope static `133 gated step(s), 0 problem(s)`; `STRUCTURE RATCHET PASSED`; the rulesets read prints non_fast_forward and deletion from 28726572, update from 28726563. This seat's gh is 2.89.0, matching the body's null-control claim.
- RESULT: VERSION, manifest, RELEASE_NOTES.md and tests/golden are not touched by the three-dot diff; claim files are unchanged.
- RESULT: mutations of replay_draws.py, all killed by `--self-test`: gh_api never adds the flag (1 failed), always adds it (1 failed), gh() bypasses gh_api (1 failed), cache decorator removed (self-test crashes on cache_clear).
- RESULT: mutations of cloud_dispatch.py: KERNELS_LINE dropped from the reviewer prompt gives 1 failed; dropped from the fixer prompt gives 1 failed. A third wording sed did not apply, because the literal is split across source lines, so it is not a survivor.
- RESULT: wiring mutation: removing the governance.yml `replay_draws` step gives `UNWIRED tools/audit/seat/replay_draws.py` and selftest_scope `STALE ... extra ['replay_draws']`, so both the step and the recorded closure are pinned.
- RESULT: toolchain.py changes text only (docstring, PUSHERS in a refusal message), unpinned as the body says. `cloud-setup.sh --kernels` exists at head (cloud-setup.sh:51).
- RESULT: there is no finder's harness to run (the packet says `none named`), so step 2 does not apply; the closure-scope MODE is FULL, as the body states, and CI ran it green.

## Findings

none
