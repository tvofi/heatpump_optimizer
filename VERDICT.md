Fix review: merge 8f77129620a4247bd3b400f0367ce746860d8289

bus-nonce: 2a0a7d256a4f5ec89d8de05c97dfc84c

## Scope
Round 1, full review. Dependabot bump of four pinned CI actions: `.github/workflows/codeql.yml` (codeql-action upload-sarif, init, analyze 33d7b85 -> 915412f) and `.github/workflows/hassfest.yml` (home-assistant/actions hassfest 86d4564 -> 9e9565e). The PR changes no production, test, claim, budget, closure or version file.

## Evidence
- RESULT pins: upstream `git ls-remote` resolves `v4.39.3^{}` to 33d7b85da1a04171e211befe2c739303b9a4c066 (old pin) and `v4.39.5^{}` and `v4^{}` to 915412ff23e8b7659517e607487dbeae018f2934 (new pin), so the `# v4` comment holds. home-assistant/actions `master` is at 9e9565e68f5a70d874202871f4c4064d23814235. 86d4564 is an ancestor of it, and `git diff 86d4564 9e9565e -- hassfest` is empty: the hassfest action code does not change between the two pins (the upstream commits touch only release/lockfile tooling). ev/checks.txt
- RESULT merge: `git merge-tree --write-tree origin/main <head>` exits 0 with tree 31bc6caed578f1e7790174493ac3147381a1a080.
- RESULT CI: `merge_train.py classify 8f77129620a4247bd3b400f0367ce746860d8289 --pr 3963` prints `GREEN 8f77129620a4247bd3b400f0367ce746860d8289 pending: none red: none` (rc 0). The PR has one commit, so it has no earlier head with a red to answer.
- RESULT mutation (step 1): the diff adds no production line, so no mutant applies. The only behaviour the change affects is CI's CodeQL and hassfest legs, which ran green at this head (`codeql / Analyze (actions|javascript-typescript|python)`, `hassfest / hassfest`).
- RESULT steps 2-4, 6, 9: no finder's harness, null control, golden fixture or claim file is involved (the packet shows `Finder's harness: none named`). `env_drift` does not apply because neither claim file is touched.
- RESULT step 5: `VERSION`, the manifest version and the `RELEASE_NOTES.md` heading are untouched.
- RESULT step 14: the diff moves no budget, closure, INERT entry, ledger or score.
- RESULT step 16: the diff adds no actuator path.
- Review packet at this head: ev/review-packet.md, with refusals `none` and carry_audit at 0 items.
