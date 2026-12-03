Fix review: merge f244a1c64b495de4c66a441a3cb5b70725883809

bus-nonce: 703991a70676e41211d9e8af02cfcc63
pending-ci: gate

RESULT: merge f244a1c64b495de4c66a441a3cb5b70725883809 (round 1, full scope)

## Evidence

- Head: PR #4058's head reads f244a1c64b495de4c66a441a3cb5b70725883809 (`ev/pr-body.txt`), the SHA measured here; `ev/HEAD.txt`. Role contracts: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- Merge: `git merge-tree --write-tree origin/main <head>` exits 0 with tree 5cfcf08e1d. No conflict.
- LICENSE grant and terms unchanged: `git diff origin/main <head> -- LICENSE NOTICE` is empty (`ev/license-diff.txt`). The blobs at the head are LICENSE 7433f0f5 and NOTICE 90a86208. The diff touches only the two workflows, `tests/entities.py` and the delivery row.
- VERSION, the manifest version and RELEASE_NOTES.md are untouched (empty diff from the merge base).
- Mutation proof (step 1), re-run by me. The head's own `_rel_zip_defects` and `_pg_render_defects` were extracted from `tests/entities.py` by AST and run over mutated workflow text (`ev/mutants.txt`). The head's workflows are clean. The body's three mutants are reproduced (M1 check predicate `if False`, M2 zip line deleted, M3 pages cp deleted), and all three are red with the body's messages. My six extra mutants are all red: M4 the check tuple holds LICENSE only; M5 the build zips LICENSE only; M6 NOTICE is written from LICENSE's content; M7 the pages cp gets `|| true`; M8 the pages LICENSE goes to the wrong directory; M9 the licence files land under `legal/` instead of the root. No survivor.
- Null control (step 3), re-run by me: the same functions over origin/main's `release.yml` and `pages.yml` return every defect the body names (`ev/null-control-main.txt`).
- Full `PYTHONPATH=tests/hastub python3 tests/entities.py` at the head: rc=0 in 15m48s (`ev/entities-head.txt`). The three relevant lines are `ok`: the release ZIP check, the Pages-licence check and its null control.
- Figures re-derived:
  - `tests/closure.py select --diff <merge-base>` prints `MODE: SCOPED -- 3 script(s) run, 35 scoped out` (`ev/scope.txt`).
  - `doc_claims.py`, `harness_headers.py` and `structure.py` each exit rc=0 (`ev/cheap-checks.txt`).
  - `npm pack mermaid@12.3.0 --dry-run --json` lists `LICENSE` and `dist/mermaid.min.js` (`ev/npm-pack.txt`); `tools/site/package-lock.json` pins mermaid at 12.3.0.
- Finder's harness: none is named, because the finding is a packaging omission and the in-tree checks above are the builder's. They run the real workflow steps in a scratch repository, and the controls above show they move.
- Class (step 6): the body names two seams, the release ZIP (HACS `zip_release`) and the Pages mermaid bundle, and settles both. No other seam is claimed.
- Carry audit: the PR body's carry_audit at the head reads 0 items.
- Red checks: at render the packet showed `gate` as failure, with `tests / coverage` in progress, and `tests / nightly-status` as failure. `nightly-status` is not in the `merge_train.py owed-reds` set, so it is owed no answer. `classify` read `WAIT f244a1c64b495de4c66a441a3cb5b70725883809 pending: gate red: none` on every poll from about 19:16 to 19:47 UTC (`ev/classify*.txt`). At 19:39 UTC, `tests / coverage` (a required context) was still in progress, about an hour after it started at 18:40:24Z. `gate` concluded failure at 18:42:24Z while coverage was pending. The merge verdict is conditional on `gate` going green on this head.
