Fix review: merge 828f8f76dd1b6c8c884a3d78e31385a67ac60080

bus-nonce: 5281d348e0bbfbbedfbe94de20f880f4

## Findings

- Follow-up: `tools/audit/seat/review_packet.py` `unread_state()` joins `git()`'s unstripped stdout to `hpo-unread.json`, so the unread tally lands in an untracked directory named `.git<newline>` in the checkout, not in the git directory. Seen here after `render` on main 6502411cdb: `git status` showed `".git\n/"` holding `{}`. Control: after a render, `git status --short` prints nothing. It is not in this PR's diff. Carry: dismissed: a real defect outside this diff with no live owner; R11-CARRY-MACHINERY-CHECK lists the file but is deferred, so the orchestrator is asked to route it to a round-12 group

## Evidence

- RESULT CI: `merge_train.py classify 828f8f76dd1b6c8c884a3d78e31385a67ac60080 --pr 4780` prints `GREEN ... pending: none red: none` (rc 0). The previous round's only block, a red gate through pr-contract on nightly-status, is cleared: gate and nightly-status are success, and pr-contract succeeded in job 158337037445 (its newest run, 158403568106, was skipped) (ev/classify.txt, ev/check-runs.tsv).
- RESULT scope: the packet reads `full`, because Dependabot rebased and the reviewed head is not an ancestor. The whole three-dot diff was reviewed: tests/pwlane/package.json and package-lock.json, playwright and playwright-core 1.65.2 to 1.66.1. The previous round had reviewed 1.66.0.
- RESULT integrity: both lockfile sha512 values equal the npm registry's dist.integrity for 1.66.1 (ev/registry-integrity.txt).
- RESULT perturbation (step 1): the diff has no production line, and CI's mutation job drew no mutant (`no production file in scope; nothing to mutate`). In its place the lock was perturbed under `npm ci`: unmodified rc 0, an altered playwright hash EINTEGRITY, the 1.65.2 playwright-core hash EINTEGRITY, package.json left at 1.65.2 EUSAGE (ev/lock-perturbation.txt).
- RESULT browser lane at this head: `tests / browser` job 158310994930 installed Chrome for Testing 161.0.8219.4 (v1260), the version the body quotes, and printed `ALL BROWSER CHECKS PASSED`, 122 ok lines. The base's job 157161422785 also has 122.
- RESULT merged tree: main has changed tests/card_browser.mjs since this head's base, so that script was run here on the merge of main 6502411cdb and this head, with playwright 1.66.1 and with 1.65.2. Both gave 125 ok lines and the same one failing check, `R12 process view browser: zero overlapping SVG text labels across matrix`, on the same cells; the logs differ only in the driver version and one duration. The failure does not come from the bump (ev/merged-tree-lane-1.66.1.txt, ev/merged-tree-lane-1.65.2.txt).
- RESULT limit of that run: cdn.playwright.dev is refused by this session's network policy, so both arms drove the preinstalled Chromium revision 1243 through a reviewer-built launch shim, neither lock's own build. CI passes that lane on main's side with the 1.65.2 build (job 158441957185 at 3b9ca3e490), so the local failure is read as this machine's browser or fonts, which was not proven. Main's current script on Chromium 161 (v1260) has not been run anywhere; the train's re-proof on current main covers it.
- RESULT steps 2, 3, 6, 9, 10: no finder's harness, null control, class or carry is named. This is a Dependabot bump, a one-seam change. No other live file pins the playwright version (tests/entities.py holds two 1.49.0 strings, both test fixtures); the CI cache key hashes the lockfile, so the new browser was fetched, not reused.
- RESULT steps 4, 5, 14: VERSION, the manifest, RELEASE_NOTES.md, custom_components, tests/golden, the budgets and tests/closures.json are untouched (ev/HEAD.txt).
- RESULT body figures: the version pair and the Chromium version match the diff and the lane log. The Firefox and WebKit versions were not re-derived; the lane installs neither.
- RESULT step 13: `git merge-tree --write-tree origin/main 828f8f76dd1b6c8c884a3d78e31385a67ac60080` exits 0, no conflict (ev/merge-tree.txt).
- RESULT review_packet refused `head-ready` only because GraphQL is unavailable here; live checks were re-read over REST.
- Round: second.
