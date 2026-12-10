Fix review: merge 6060e22bd52fe08019d88d600dafe5c8fbdc1ad2

bus-nonce: 78e6bdae0e211a7c3a84f8c27ef32b2d

Round: second (re-review of the Dependabot bump at the same head).

## Findings

- Note: root-cause-unanswered: gate and pr-contract / pr-contract are red at this head only on the Dependabot contract rule (tools/policy/dependabot_contract.mjs), which refuses because tests / nightly-status concluded failure in the earlier run 47693379037 at this head; nightly-status grades main and is skipped in the latest run 48408999994; the diff touches only tests/pwlane, so the red is known-unrelated and, under the standing owner ruling restated 2026-11-29, is recorded here and blocks neither review nor merge. Carry: dismissed: known-unrelated red under the standing owner ruling, not a defect of this diff

## Evidence

- Diff (three-dot from the merge base): tests/pwlane/package.json and tests/pwlane/package-lock.json only; playwright and playwright-core 1.65.1 -> 1.65.2. No custom_components/, www/, VERSION, manifest or RELEASE_NOTES change; D12 matrix not reached.
- Integrity: registry.npmjs.org dist.integrity for playwright@1.65.2 and playwright-core@1.65.2 equals the lockfile's sha512 values byte for byte.
- Lock control: npm ci --ignore-scripts of the head's package.json + lock installs 1.65.2/1.65.2 (rc 0); the same lock with one base64 character of playwright-core's integrity altered fails EINTEGRITY (rc 1, ev/npm_ci_tampered_integrity.log). The lock is what CI's browser job installs from, and that control fails on a corrupted lock.
- Covering test: tests / browser (tests/card_browser.mjs on this playwright) concluded success in run 48408999994 at this head (ev/check_runs.tsv).
- Mutation: no production line changed; vacuous_probe.py prints VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0. tests / mutation success.
- Claims: no golden or claim file in the diff; nothing to compare.
- Merge: git merge-tree --write-tree origin/main 6060e22bd52fe08019d88d600dafe5c8fbdc1ad2 exits 0 (tree a7d4aebbe217768f3d39b35e46d03f3f037ea140).
- Head: PR #4141 head read by REST is 6060e22bd52fe08019d88d600dafe5c8fbdc1ad2, the head measured.
- CI: merge_train.py classify prints "RED 6060e22bd52fe08019d88d600dafe5c8fbdc1ad2 pending: none red: gate" (ev/classify.txt); gate's log names only "FAIL pr-contract / pr-contract"; pr-contract's log names only the Dependabot red-check rule over tests / nightly-status. Every other required context in merge_train.py owed-reds concluded success. CI stand-in ciproxy/4141-6060e22b reads VERDICT: PASS (ev/ciproxy_RESULT.md).
