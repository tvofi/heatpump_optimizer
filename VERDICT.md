Fix review: merge 0c3b05665a8ef01a81ee54b341d34f1487c6d96b

bus-nonce: e73016e181ff868c087f41147d3ae5bd

## Evidence

- Round 1 (first review, scope full). Head measured: 0c3b05665a8ef01a81ee54b341d34f1487c6d96b, the PR's live head read over REST.
- Diff (three-dot against merge base b07ba1e0a4): four new files, all evidence or record: the JUDGE-reintake-b1.json, register-reintake.md and routing.tsv files under dev/audit/rounds/round11/REINTAKE/, plus dev/programme/delivery/4312.md. Nothing under custom_components/, www/, tests/ or tools/. Nothing changes VERSION, the manifest version or the RELEASE_NOTES.md heading (step 5).
- Step 1, mutation proof: there is no production line to delete. The round-note vacuous probe prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- Steps 2, 3, 6, 9 and 16: n/a. The PR makes no fix claim, names no finder's harness and adds no actuator path. The D12 matrix does not apply because the diff touches neither custom_components/ nor www/.
- Step 8, re-derived figures: the body says 15 judged findings and 14 leads re-ruled. At the head, JUDGE-reintake-b1.json has 15 verdicts and 14 leads, and the register has 15 finding rows and 14 lead rows. Five PRs the body cites as built and merged read as merged over REST: #4174, #4163, #4169, #4166 and #4164.
- Step 4: no golden or claim file changes. Step 14: no budget, closures.json, INERT list, mutation ledger or archscore file moves. The new dev/audit/ files fall under closure.py's `dev/audit/` INERT prefix (tests/closure.py:365).
- Step 10: the packet's carry_audit at the head reads `CARRY-AUDIT: 16 finding item(s): 16 routed, 0 unrouted, 0 bad destination(s)`.
- Step 11: `merge_train.py classify 0c3b05665a8ef01a81ee54b341d34f1487c6d96b --pr 4312` prints `GREEN 0c3b05665a8ef01a81ee54b341d34f1487c6d96b pending: none red: none` (exit 0, ev/classify.txt). The packet digest shows `tests / nightly-status` failing. That check is not in the set `merge_train.py owed-reds` prints, so it is owed no answer and blocks nothing.
- Step 13: `git merge-tree --write-tree origin/main <head>` exits 0, so there is no conflict (ev/diff_and_merge.txt).
- Body paperwork: under `## Head`, the body carries a stray bare SHA line (e6acf94d8c..., the pre-merge commit) beneath the sentence naming the real head. It is not a block.
