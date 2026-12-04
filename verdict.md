Fix review: merge e862c3df5723c24e0f146cd6eeab43c8d72f4c22

bus-nonce: 29fd6c35ab693b009db5f613a5a27773

Round 1 (first review, full scope). Docs-only diff: one external link added to README.md and docs/configuration.md, C111 of the round-4 D6 register regenerated, delivery row. No `custom_components/` change.

## Evidence

- RESULT: governance current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` empty.
- RESULT: merges with main: `git merge-tree --write-tree origin/main e862c3df5723c24e0f146cd6eeab43c8d72f4c22` exit 0, tree 045577222b04b65653fa52c0abe8c622a587baab.
- RESULT: VERSION, manifest version and RELEASE_NOTES.md untouched in the three-dot diff.
- RESULT: register regeneration at the head leaves `git status --porcelain dev/audit/rounds/round4/D6` empty; C111 reads 22 links (ev/claims-at-head.txt).
- RESULT: mutation: deleting the added link line from both README.md and docs/configuration.md and regenerating moves claims.json and claims.md back to `(21 links)`; the 21 -> 22 move is earned by the link alone (`EXTERNAL` is a set of URLs, so the same URL in two files counts once). Restored afterwards.
- RESULT: `PYTHONPATH=tests/hastub python3 tests/harness_headers.py` prints `ALL 112 HARNESS HEADER CHECKS PASSED` at the head.
- RESULT: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 6 script(s) run, 32 scoped out.`, matching the body.
- RESULT: CI: `merge_train.py classify e862c3df5723c24e0f146cd6eeab43c8d72f4c22 --pr 4092` prints `GREEN e862c3df5723c24e0f146cd6eeab43c8d72f4c22 pending: none red: none` (rc 0).
- RESULT: red checks: `tests / nightly-status` is red but not in the `merge_train.py owed-reds` set; the earlier `tests / fast (3.14, 2/3)` red is answered in the body's Red checks section.
- Not verified: whether https://github.com/tvofi/esphome-heating-monitor answers 200; this seat's proxy returned 403 for it, and C111 is unverifiable offline by design (`--links`).
- Steps 2, 3, 4, 6, 9, 14, 16: not applicable; no finding harness, no fixture or claim file, no production code, no actuator write, no budget moved.
