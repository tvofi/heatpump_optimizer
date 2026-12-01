Fix review: blocked e886d634696997f89207b35ff96c2402fcc1878f ci-red: required checks `tests / closures` and `pr-contract / pr-contract` concluded red at this head (classify RED, red: gate); a red head takes no merge verdict (C8) and a red never carries

bus-nonce: 08cf61a1ef960520b864936adbb38fc1

## Block

- The dispatched head `e886d634696997f89207b35ff96c2402fcc1878f` is RED: `merge_train.py classify e886d634696997f89207b35ff96c2402fcc1878f --pr 3991` exits 1 with `RED e886d634696997f89207b35ff96c2402fcc1878f pending: none red: gate` (ev/classify.txt). The red jobs are `tests / closures` and `pr-contract / pr-contract`, both in the owed-reds set (ev/owed-reds.txt).
- `tests / closures` printed `INERT READS UNDER-APPROXIMATED` for `tests/harness_headers.py` over the seven new harness scripts under `dev/audit/rounds/round11/D3/w2v/wave-verify-late/harness/` (ev/closures-red.txt). The closures-autofix bot repaired it at `c4e4f7c59b1324141c9b5b4682a8d6d301120246` (`ci: re-record closures`, +7 lines to `tests/closures.json`, nothing else; ev/review_carry.txt prints CARRY).
- `pr-contract` refused the body: ``check `tests / closures` is red and `## Red checks` does not name it`` (ev/pr-contract-red.txt). The body's `## Red checks` reads `none`. Its red-history covers every commit since origin/main, so the e886 closures failure will still be demanded at `c4e4f7c59b`; the body must name `tests / closures` (UNDER-SCOPED / inert reads, answered by naming it per ci-autofix.md) before `pr-contract` can go green at any later head.
- Not a block on content: the code, tests and harness review below is clean. Once the body names the red and the head (`c4e4f7c59b` or later) is GREEN, this is a merge on re-dispatch at that head; its delta from this review is only the bot's `tests/closures.json` recording.

## Evidence

- RESULT head: reviewed `e886d634696997f89207b35ff96c2402fcc1878f` as dispatched; the PR head has since moved to `c4e4f7c59b1324141c9b5b4682a8d6d301120246` by one closures-autofix commit (ev/review_carry.txt: CARRY). All figures below were taken at e886 and survive at c4e4, whose only delta is `tests/closures.json`.
- RESULT merge: `git merge-tree --write-tree origin/main e886d634696997f89207b35ff96c2402fcc1878f` exits 0, no conflict (ev/merge-tree.txt).
- RESULT scope: three-dot diff from merge base `19a1d2835f` touches 86 files: 85 under `dev/audit/` plus `dev/programme/delivery/3991.md`. No production code, no `VERSION`, manifest or notes heading, no claim files, no budget file.
- RESULT copy fidelity: box commit `cc4defffb57c1cee793d33ad704a075ee30e2829` (author hpo-fixer, parentless) carries 85 `dev/audit/` files plus root `CHECK.txt`; every one of the 85 is blob-identical at the authored head `d137d74a4f`, none extra, and `CHECK.txt` is not copied, as the body states. `REPORT.json` and `partial.json` share blob `e9559a09f7`.
- RESULT figures: `partial.json` holds seat `D3-w2v`, baseline `92d38ecb64`, main `39c91a61a1`, 19 votes: 6 `verify`/medium and 13 `weaken`/low, over boxes D3-g46, D3-g46-h, D3-g47, D3-g47-h (vote-box mentions 7/2/11/5). `head_pin_null` contains `ALL 251 GUARD PIN CHECKS PASSED` and `ALL 123 FINITE BOUNDARY CHECKS PASSED`. `out/head/` holds one JSON per vote key (19, matching the vote keys exactly) plus `null.json`. Every figure in the body re-derived and matches.
- RESULT head commit: `e886d63469` adds only `dev/programme/delivery/3991.md`, the PR's own delivery row, as the body says.
- RESULT mutation: n/a, a record PR carries no production line to mutate; agreed.
- RESULT CI at e886: every other required check green (arch-score, budget-raise-gate, codeql x3, governance env-matrix/policy-docs/wave-script, hassfest, tests arch-instrument/briefs/browser/closure-scope/coverage/coverage-ratchet/fast 1/2 and 2/2/mutation/typing, validate-hacs). CI at c4e4 was still running when this verdict was written.
- Note: root-cause-unanswered: tests / closures: the body's `## Red checks` does not name the red; `prepr.sh` predicts an under-scoped closure before the handoff (ci-autofix.md), so the cheaper detector exists.
- RESULT packet: review_packet refused `moved-head` (head is c4e4f7c59b) and `red-unanswered` for `pr-contract / pr-contract` and `tests / closures`; the packet was still written and live checks were re-read.

## Findings

none

## Friction

none
