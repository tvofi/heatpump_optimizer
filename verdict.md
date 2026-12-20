Fix review: blocked 87939e226e1cd5036d8a5bf2ca9e9b53355ede70 ci-red: required gate red via pr-contract, which refuses a Dependabot head while tests / nightly-status (main's nightly) is red; the diff itself reviewed sound

bus-nonce: 2c75428612a15680fb84b744f1e71eaa

## Block

- `merge_train.py classify 87939e226e1cd5036d8a5bf2ca9e9b53355ede70 --pr 4779` prints `RED 87939e226e1cd5036d8a5bf2ca9e9b53355ede70 pending: none red: gate` (exit 1), re-read live just before this verdict. A red head takes no `merge` verdict (C8).
- Chain: `gate` fails on `FAIL pr-contract / pr-contract: failure`; `pr-contract` (in the `owed-reds` set) refuses with `check(s) are red at this Dependabot head (tests / nightly-status); no one writes ## Red checks for a bot, so a red keeps the pull request for a seat`. `tests / nightly-status` is red on `NIGHTLY FAILED: mutation-ledger-push, nightly-ha (floor), nightly-ha (stable) failed last night.`: that grades main, not this diff, and is outside the `owed-reds` set; the diff touches only `tools/site/package.json` and `tools/site/package-lock.json`, so none of nightly-status's reporter inputs.
- The block is CI state only: no code, test or harness defect was found. It lifts once main's nightly is green and `pr-contract` re-runs at this head (or the orchestrator's seat answers the red in the body); this verdict then needs a fresh dispatch at the same head, since a red never carries.

## Evidence

- RESULT: diff = Dependabot bump of `mermaid` 12.4.1 -> 13.0.0 in `tools/site/` (2 files, lockfile 38 packages). `VERSION`, manifest, `RELEASE_NOTES.md`, `custom_components/`, golden and claim files untouched. Commit authored by `dependabot[bot]`, judged on the dependency-bump contract.
- RESULT: `git merge-tree --write-tree origin/main 87939e226e1cd5036d8a5bf2ca9e9b53355ede70` exit 0, no conflict (`ev/merge-tree.txt`).
- RESULT: `npm ci --ignore-scripts` over the head's lockfile installs `mermaid` 13.0.0 with both paths `.github/workflows/pages.yml` copies: `dist/mermaid.min.js` (2,661,855 bytes, was 5,757,583 at 12.4.1) and `LICENSE`.
- RESULT: reproduced the Pages "Stage" and "Render" steps at the head (`build_docs.mjs` RESULT: PASS; mermaid pages readme, how-it-works, configuration, architecture) with only `mermaid.min.js` copied, served over HTTP and rendered in Chromium, light and dark: 6/6 `pre.mermaid` blocks render an SVG at 13.0.0 and at 12.4.1 (control), global `mermaid.initialize`/`mermaid.run` present, 0 page/console errors, 0 404s (v13's lazily loaded diagram types need no chunk beside the UMD file). Theme-toggle redraw (`__mermaidRedraw`) keeps 2/2 SVGs on readme at 13.0.0. Null control: the same page with the bundle removed renders 0 SVGs with 2 page errors, so the harness moves under its perturbation (`ev/render.txt`). Instrument built by this reviewer, not a finder's (no finder harness: a dependency bump).
- RESULT: mutation proof not applicable: the diff writes no production code line, so no mutant is drawn; the browser render with the bundle removed is the perturbation for the one behaviour the bump can change.
- RESULT: every other required check is green at this head (`tests / browser`, `tests / fast` x3, `codeql` x3, `hassfest`, `validate-hacs`, `governance / *`, `arch-score`, `budget-raise-gate`); red: `gate`, `pr-contract / pr-contract`, `tests / nightly-status` (job-log tails in `ev/`).
- Round: first.
