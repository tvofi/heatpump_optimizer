Fix review: merge 27ee37eb69e4dee12e4206dc4b0c69b1fdec7426

bus-nonce: 3c03ab9d604351897cbe4cff097e48d9

## Round

First round (review scope: full).

## Notes

Note: body-stale: the body's `## Head` section carries a stray, unexplained 40-hex line (0a2e8ad7f848831bdcb09b706480777e78d84a20) beneath the head it states; the stated head 27ee37eb69 is the one measured.

## Evidence

- RESULT head: PR head read live is 27ee37eb69e4dee12e4206dc4b0c69b1fdec7426 (ev/pr.txt, ev/HEAD.txt); review packet rendered at that head with no refusals or advisories.
- RESULT diff: three-dot diff is a pure rename of the test helper `_release` to `_release_order` in tests/ha_contract.py (definition plus three call sites), plus the delivery row dev/programme/delivery/3989.md. No production code, no budget, closure, claim, golden or VERSION/manifest/notes file is touched.
- RESULT no leftover: `grep -n '\b_release\b' tests/ha_contract.py` at the head prints nothing, and no other file references ha_contract's `_release` (ev/head-checks.txt, ev/mutation.txt).
- RESULT mutation proof: restoring origin/main's tests/ha_contract.py at the head makes `python3 tests/closure.py no-copies` exit 1 with `COPY-CLAIMED: tests/ha_contract.py defines '_release', which is production's fault_log._release`; at the head it exits 0 (`closure: no test file defines a symbol production also defines`). Matches the body (ev/mutation.txt, ev/head-checks.txt).
- RESULT null control: at origin/main 19a1d2835f, `no-copies` exits 1 with the same COPY-CLAIMED line (ev/null-main.txt). Matches the body.
- RESULT harness: no finder's harness is named; the finding is main's red `tests / closures` job, whose check `closure.py no-copies` was run at both ends above.
- RESULT merge: `git merge-tree --write-tree origin/main 27ee37eb69e4dee12e4206dc4b0c69b1fdec7426` exits 0 (tree 3f330a359d), no conflict.
- RESULT figures: the body quotes no figures; figure_lint 0/0/0; carry_audit at the head reports 0 items.
- RESULT not re-run locally: tests/ha_contract.py itself cannot run in this container (no homeassistant module installed); its execution is cited from CI's tests / nightly-ha (2025.2.0) and tests / nightly-ha (stable), both success at this head.
- RESULT CI: `merge_train.py classify 27ee37eb69e4dee12e4206dc4b0c69b1fdec7426 --pr 3989` prints `GREEN 27ee37eb69e4dee12e4206dc4b0c69b1fdec7426 pending: none red: none` (ev/classify.txt). The packet's one failure, `tests / nightly-status`, is not in the owed-reds set (ev/owed-reds.txt) and is not required, so it owes no answer.
- RESULT roles: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty; the contract read is current.
