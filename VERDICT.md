Fix review: merge 15ec786c02d50aa009bba0abbc47190bf30670c3

bus-nonce: d20783f8e4215b6ae48a05712e685b71

## Summary
Re-review (round 2) of Dependabot #4139: mermaid 12.3.0 -> 12.4.1 in tools/site/package.json and package-lock.json only (2 files, 5+/5-, three-dot against merge base f119b8260f172ada43f46066512adedd7e5537af). No production, test, golden, claim, VERSION or budget path is touched. Head re-read via REST: still 15ec786c02d50aa009bba0abbc47190bf30670c3.

## Findings
- Note: root-cause-unrecorded: `gate` and `pr-contract / pr-contract` are red at this head. Neither was introduced by this diff. `gate` (job 149152204569) fails only on "FAIL pr-contract / pr-contract". pr-contract (job 149149741442) has one error: "check(s) are red at this Dependabot head (tests / nightly-status); no one writes `## Red checks` for a bot". `tests / nightly-status` is not in `merge_train.py owed-reds` and grades main. Per the standing owner ruling (restated 2026-11-29) a named known-unrelated red does not block. Carry: dismissed: known-unrelated red (nightly-status grades main, the orchestrator's lane per defect-root-cause.md), not a defect of this diff

## Evidence
- RESULT: lockfile installs: `npm ci --ignore-scripts` from the head's tools/site added 116 packages, integrity-checked; installed mermaid reports 12.4.1; dist/mermaid.min.js is present, which is the file pages.yml:156 copies.
- RESULT: the lock entry's `dependencies` for node_modules/mermaid equal the installed 12.4.1 package.json's dependencies (LOCK-DEPS-MATCH); `npm ls --all` prints no invalid or missing entries.
- RESULT: behaviour: every ```mermaid block in tracked *.md files (16 blocks in 9 files) was rendered in Chromium with mermaid.render, under 12.3.0 (merge base, npm ci) and under 12.4.1 (head): 16/16 render under each, 0 failures (ev/render.*.json). build_docs.mjs needs nothing from the package; only the Pages deploy copies the UMD file.
- RESULT: mutation proof (step 1): not applicable. The diff writes no production line. vacuous_probe (proto/vacuous-probe): "VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0".
- RESULT: steps 2, 3 and 6 (finder's harness, null control, D12 matrix): no finder harness is named and nothing under custom_components/ or www/ is touched, so no D12 axis is reached.
- RESULT: steps 4 and 5: no file under tests/golden, the claim files, VERSION or the manifest moves. pr-contract's own log says "no version edit".
- RESULT: step 13: `git merge-tree --write-tree origin/main 15ec786c02d50aa009bba0abbc47190bf30670c3` exits 0 (tree e998cc186e4aa34f1489da0252cde1d08b248363), no conflict.
- RESULT: CI: `merge_train.py classify 15ec786c02d50aa009bba0abbc47190bf30670c3 --pr 4139` prints "RED 15ec786c02d50aa009bba0abbc47190bf30670c3 pending: none red: gate" (exit 1). The only red is `gate`, and it reds only on pr-contract (see Findings). All other owed-reds contexts in the packet digest are success. The CI stand-in ciproxy/4139-15ec786c reads VERDICT: PASS (SCOPED, 2 scripts, selftests rc=0, structure rc=0, policy_lint and brief_lint rc=0).
- RESULT: review_packet render refused head-ready (GraphQL is not available from this seat), plus red-unanswered and required-red on gate and pr-contract. The live checks were re-read over REST instead (ev/pr-contract-refusal.txt).
