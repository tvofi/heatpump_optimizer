Fix review: blocked b8917fd207595ae572317ad88b41b7a043749a87 red-unanswered: pr-contract and gate are red at this head because `## Red checks` names neither `budget-raise-gate / budget-raise-gate` nor `governance / policy-docs`

bus-nonce: 77be33090ac7d7641c3766cd56993136

Re-fire of the earlier reviewer's verdict (probe/rev-4033-rev4033-, tip f5fbcc439151, nonce rev4033-1796254638). That verdict reviewed head b8917fd207595ae572317ad88b41b7a043749a87, which is also this head. `git diff b8917fd2 b8917fd2` is empty, so its code findings, mutation results, figures and raise-justification checks carry unchanged. Only the CI state and the owed-reds set have moved since it was written.

## Block

- `pr-contract / pr-contract` is red at this head. Job 143896973022 was re-run at 2026-12-03T00:28Z, after the last body edit at 2026-12-02T23:03:45Z. Its output: `ERROR [pr-body]: check \`budget-raise-gate / budget-raise-gate\` is red and \`## Red checks\` does not name it` and the same error for `governance / policy-docs`, giving `PR-BODY: 2 error(s)`. The body's `## Red checks` names the short form `budget-raise-gate` and does not mention `governance / policy-docs` at all. That check was red on an earlier commit in this branch's range (`red-history`).
- `merge_train.py owed-reds` now lists `budget-raise-gate / budget-raise-gate`, `pr-contract / pr-contract`, `governance / policy-docs` and `gate`. The earlier verdict dismissed the packet's `red-unanswered` because budget-raise-gate was not owed then. That premise no longer holds.
- `merge_train.py classify` prints `RED b8917fd207595ae572317ad88b41b7a043749a87 pending: none red: gate` (rc=1, not 4). Gate job 143909015051 fails on `budget-raise-gate / budget-raise-gate: failure (this run)` and also lists `pr-contract / pr-contract: failure`. The budget-raise-gate red on its own is the approval that follows this verdict (`REFUSED: no decisive review by tvofi`, RESULT budget_raises=2). The pr-contract red is a body defect the fixer owns.
- Remedy: edit the PR body's `## Red checks` to name `budget-raise-gate / budget-raise-gate` and `governance / policy-docs` by their full context names, each with its cause and answer (the cheaper detector and its standing cost, or the finding that none exists). Then re-run pr-contract. The code needs no change.

## Findings

- The earlier verdict's equivalent mutant M3 (the `gone` filter in `assertAcceptance` reduced to `!fs.existsSync(...)`, which survives because `locate(o) !== o` is never exercised alone) is unchanged at this head. It is still equivalent for every valid `opens` entry. Carry: dismissed: equivalent mutant on file paths; the only distinguishing input (a moved directory named as a role sample) is not a valid `opens` entry

## Evidence

- RESULT head: `refs/pull/4033/head` = b8917fd207595ae572317ad88b41b7a043749a87, which is the head the earlier verdict reviewed. The diff since that review is empty. ev/HEAD.txt, ev/diff_since_reviewed.txt.
- RESULT merge: `git merge-tree --write-tree origin/main b8917fd2...` against origin/main 1951a954a9f0 gives rc=0, tree 782322bf353e. No conflict. ev/merge_tree.txt.
- RESULT CI: classify gives RED, with gate the only red context. ev/classify.txt. Gate log tails: ev/gate_*.log.tail. budget-raise-gate log tail: ev/job_143909016305.log.tail. pr-contract log tail: ev/job_143896973022.log.tail. ev/contract_checks.tsv lists every pr-contract and budget-raise-gate run.
- RESULT owed reds: ev/owed_reds.txt. The PR body as read is in ev/pr_body.md.
- Carried from the earlier verdict at this same head and not re-run, since the code is unchanged: M1 and M2 killed, the null control, the class enumeration (2 absent samples, both repaired), role figures unchanged, payment (2) record ~5907, `Architecture score: dS +0.0000 NULL`, and mandate 6893738184 (scope all) in force.
