Fix review: merge fe2f3c2da39e1578a8bb6e792e69b945c0d0a357

bus-nonce: baee634d28e6ccccf39f14f335d7e6f6

Round 2 of #4103. Round 1 returned `blocked 14c1a0713f mutation-vacuous` (verdict/4103). This round is the delta from 14c1a0713f64da37cd68525c1dbd6a13e470028b to fe2f3c2da39e1578a8bb6e792e69b945c0d0a357 (fix-review.md step 12). Each of round 1's three survivors was re-run. The body's eight build mutants were also re-run, because one self-test run takes about a minute here.

## Delta

- `git diff 14c1a0713f fe2f3c2da3` changes only `tools/audit/seat/merge_train.py` self-test code: +13/-3 in `_moved_head_readmit_self_test` and `_introduced_self_test`. No production line moved, which matches the body's `## Head`. The 4103 tree is identical between fe2f3c2da3 and 516ab68c69, so the merge commit fe2f3c2da3 adds no content.
- The delta touches nothing under `custom_components/` or `www/`, so it reaches no D12 axis and no combination matrix is owed.

## Evidence

- RESULT: round 1's survivors are killed at the head. Driver: ev/mut-driver.sh (one exact-string replacement in a detached worktree at the head, then the full `merge_train.py --self-test`).
  - cimerge-headguard: `sha.group(1) == head` dropped from `ci_merge`. `923 checks, 1 failed`; FAIL `674dc389 null: a run of the head itself (sha= the head) falls back ...` (ev/mut-cimerge-headguard.txt).
  - seenmark-pophead: `rec.pop("head", None)` deleted. `923 checks, 1 failed`; FAIL `P690: a seen_mark carrying no head drops the record's earlier head ...` (ev/mut-seenmark-pophead.txt).
  - livehead-shacheck: `return h if is_sha(h or "") else None` changed to `return h`. `923 checks, 1 failed`; FAIL `P690: Train.live_head is None when the head read is not a sha ...` (ev/mut-livehead-shacheck.txt).
  - Each check fails on the mutated line for the reason the body gives. All three passed with these lines mutated at 14c1a0713f (round 1's ev).
- RESULT: the body's eight build mutants are all killed at the head, with the failing arms and counts the body states (ev/mut-{p671-call,p671-once,p655-skip,p690-moved,p562-att1,p562-park,674-cimerge,dd82-hook}.txt): 2, 2, 1, 3, 2, 1, 1 and 1 failed.
- RESULT: unmutated self-test at the head prints `merge_train self-test: 923 checks, 0 failed` (ev/mut-unmutated.txt), which matches the body. `train.sh self-test: ok` (ev/train-sh-selftest.txt).
- Gate scope: `tests/closure.py select --diff 37086c73d8` prints `MODE: SCOPED -- 2 script(s) run, 37 scoped out.` (ev/closure-select.txt), which matches the body.
- Harness control: `merge_collision_names.py pair 1f7c59ebc4 333aba9074` prints `tools/audit/seat/orchestrator_tick.py ['SEAT_WINDOW_MIN']`, the two other files `[]`, and `files changed on both sides: 3` (ev/harness-pair.txt), which matches the body. The `corpus 60` figure was re-derived in round 1 and its harness has not changed since. I did not run it again.
- CI: `merge_train.py classify fe2f3c2da39e1578a8bb6e792e69b945c0d0a357 --pr 4103` prints `GREEN fe2f3c2da39e1578a8bb6e792e69b945c0d0a357 pending: none red: none`, rc 0 (ev/classify.txt). There is no red, so no owed-red answer is due.
- Merge: `git merge-tree --write-tree origin/main fe2f3c2da3` exits 0. The claimnotes/ledger driver resolved `tests/closures.json` (ev/merge-tree.txt).
- VERSION, the manifest, RELEASE_NOTES.md, custom_components/ and tests/golden are untouched: the three-dot diff from the merge base 37086c73d8 is empty (ev/version-untouched.txt). No claim file moved.
- Role contract current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- The forward-carries were checked in round 1 (carry_audit in the packet: 4 routed, 0 unrouted). The body has not changed them since.
- Not re-run: the gate, the mutation table, and the doc_claims/entities/structure/archscore figures. These are CI's heavy runs and CI is green at this head (step 11).
