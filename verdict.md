Fix review: blocked 15ec786c02d50aa009bba0abbc47190bf30670c3 red-check: gate red only through pr-contract's Dependabot rule on main's nightly-status red, the diff itself sound

bus-nonce: e23a2fccfdaec8ea7785baa33d7a2c6c

## Block

`merge_train.py classify 15ec786c02d50aa009bba0abbc47190bf30670c3 --pr 4139` exits 1: `RED 15ec786c02d50aa009bba0abbc47190bf30670c3 pending: none red: gate` (ev/classify.txt). A head still red takes no merge verdict (C8). The chain, read from the job logs: `gate` (job 149152204569) prints `FAIL pr-contract / pr-contract: failure (this run)`; `pr-contract` (job 149149741442) is judged on the Dependabot contract and refuses only `check(s) are red at this Dependabot head (tests / nightly-status); no one writes ## Red checks for a bot, so a red keeps the pull request for a seat`; `tests / nightly-status` is red because main's last nightly failed (`NIGHTLY FAILED: mutation-ledger (1), mutation-ledger (2), mutation-ledger (3), mutation-ledger (4), mutation-nightly`). No code, test or harness defect was found in the diff. What clears the block: main's nightly lanes green again (the orchestrator's lane, defect-root-cause.md), then a re-run of this head's `pr-contract` and `gate`; the code review below then stands and a re-review needs only the live checks, since the diff will be unchanged.

## Evidence

Round: first round (no prior reviewed head). Review scope: full. Head reviewed: 15ec786c02d50aa009bba0abbc47190bf30670c3, base (merge base) f119b8260f172ada43f46066512adedd7e5537af; the PR is one Dependabot commit touching only tools/site/package.json and tools/site/package-lock.json (mermaid 12.3.0 -> 12.4.1, the docs-site runtime dependency installed by pages.yml).

- RESULT merge-tree: `git merge-tree --write-tree origin/main <head>` rc=0, clean (ev/merge-tree.txt).
- RESULT version: VERSION, custom_components/heatpump_optimizer/manifest.json and RELEASE_NOTES.md untouched (git diff --quiet rc=0).
- RESULT mutation (step 1): no production line changed; vacuous_probe.py prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous-probe.txt). No mutant is drawn; nothing to prove killed.
- RESULT harness (steps 2-3, 9): no finding and no finder's harness (dependency bump); reviewer-built check disclosed as the reviewer's: `npm ci --ignore-scripts` from the head lockfile installs 116 packages rc=0 with integrity verification, installs mermaid 12.4.1, `npm ls --all` rc=0; the lock's sha512 equals the registry's `dist.integrity` for mermaid@12.4.1 (ev/npm-ci.txt). The dist file pages.yml copies (dist/mermaid.min.js) and LICENSE exist.
- RESULT render (reviewer's instrument, ev/render_check.js): every ```mermaid block in tracked non-dev Markdown (9 blocks, README.md's three included) renders under 12.4.1's mermaid.min.js in Chromium; the null control (a malformed flowchart) fails to parse, so the check can fail (ev/mermaid-render.txt).
- RESULT claims (step 4): no golden or claim file touched; no solver path in the diff, so no drift possible.
- RESULT D12 (step 6): no custom_components/ or www/ path in the diff; no D12 axis reached.
- RESULT figures (step 8): the body quotes no figure beyond the two version strings, both confirmed in the diff and the registry.
- RESULT README figures: docs/img/readme/mermaid_figures.json records `"mermaid": "12.3.0"` as the version its PNGs were rendered with; tests/doc_claims.py checks block and PNG hashes, not that version, so the bump stales no check; the PNGs need no re-render until a README mermaid block changes (render_mermaid.mjs then records 12.4.1).
- RESULT reds (step 11): `pr-contract / pr-contract` (job 149149741442, owed set) concluded failure solely through the Dependabot contract: `check(s) are red at this Dependabot head (tests / nightly-status); no one writes ## Red checks for a bot` (ev/pr-contract-149149741442.txt). `tests / nightly-status` (outside the owed set) is red because main's last nightly failed: `NIGHTLY FAILED: mutation-ledger (1..4), mutation-nightly`; it grades main, not this diff, and its lane is the orchestrator's (defect-root-cause.md). The earlier `gate` failure (job 149147822723) printed `FAIL run(s) [47692890355] at this head are still being judged; their gate decides` and was re-queued.
