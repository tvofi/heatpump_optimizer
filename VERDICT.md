Fix review: blocked 6060e22bd52fe08019d88d600dafe5c8fbdc1ad2 ci-red: gate is red at this head solely on pr-contract, whose Dependabot contract holds the PR for a seat because tests / nightly-status went red at this head (job 148674875509); the diff itself reviews clean

bus-nonce: b03ae24ae72f8ba3ad5cb297fbd81bfa

## Block

- `merge_train.py classify 6060e22bd52fe08019d88d600dafe5c8fbdc1ad2 --pr 4141` returned rc 1: `RED 6060e22bd52fe08019d88d600dafe5c8fbdc1ad2 pending: none red: gate` (ev/classify.log). The gate job (149156568251) ran WORKSET arch-score budget-raise-gate codeql governance hassfest pr-contract tests validate and failed only on `FAIL pr-contract / pr-contract: failure (this run)`. pr-contract (job 149152723163) printed `DEPENDABOT: judged on the dependency-bump contract` and `ERROR [pr-body] ... check(s) are red at this Dependabot head (tests / nightly-status); no one writes `## Red checks` for a bot, so a red keeps the pull request for a seat`. A head still red takes no merge verdict (C8). `tests / nightly-status` is not in the `merge_train.py owed-reds` set and grades main (defect-root-cause.md), so clearing it (re-running Nightly, or the Dependabot contract's seat path) is the orchestrator's. Once this head is green, the code review below supports `merge` with no further review owed.

## Findings

- The Dependabot contract counts a `tests / nightly-status` red at the head, although that lane is outside the owed-reds set and grades main, so a clean bump is held red. This is the contract's designed hold for a seat, not a defect in this diff. Carry: dismissed: the Dependabot contract's designed hold; the orchestrator clears nightly-status per defect-root-cause.md and web-fragments.md

## Evidence

- Round 1 (first review, full scope). Diff: `tests/pwlane/package.json` and `tests/pwlane/package-lock.json` only, a Dependabot playwright 1.65.1 -> 1.65.2 bump; no `custom_components/`, `www/` or production line, so steps 1 (mutation), 2-3 (finder's harness, null control) and 6 (D12 matrix) have no object: VACUOUS-PROBE PASS, 0 changed production files (ev/checks.txt).
- Lockfile integrity re-derived against registry.npmjs.org for playwright@1.65.2 and playwright-core@1.65.2: both sha512 strings equal the lockfile's (ev/checks.txt).
- `tests / browser` at this head ran `npm ci` from the bumped lockfile (job 149152723267: "added 2 packages") and the card checks printed ok; cited from CI, not re-run.
- Step 4/5: no claim file, golden, VERSION, manifest version or notes heading touched (pr-contract's own step: "no version edit").
- Step 13: `git merge-tree --write-tree origin/main 6060e22bd52fe08019d88d600dafe5c8fbdc1ad2` rc 0.
- Both paths are already classified (`tests/closure.py` INERT lists `tests/pwlane/package.json`; `tests/closures.json` holds the lockfile).
- CI otherwise at this head: every other required context concluded success or skipped in the review packet (ev/review-packet.md). Code-scanning alerts the body must answer: none.
- Round: 1.
