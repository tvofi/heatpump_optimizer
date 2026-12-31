Fix done: 7b9efb1e1efaad17b5d13b6e8643762a050389b1

- Branch `handoff-wip/r13-records-4`: `44167c0840` with main merged at `112bd310b5`, one records commit on top. Own diff: the three records under `dev/programme/`.
- Checks: `policy_lint.mjs`, `--budgets`, `brief_lint.mjs` exit 0 on the final text; `tests/entities.py` 3498 checks passed (the run began before one last edit adding a ref name to the P884 entry); `policy_lint.mjs --pr-body` 0 errors with `--author 'hpo-author[bot]'`. The red history was not read here (boxlint).
- Verdicts after the corrections, files: ACCEPT 4, DEFER 68, LOG 21, REJECT 18; entries 2, 12, 4, 2.
- P884's third part, measured again with a different caching than the review's: median about 31 % less against the review's about 40 %; the entry states both.
- #5044 merged after the merged main; HANDOVER says so and `updated-for:` stays at `112bd310b5`. The third Home Assistant change is now #5048.
- To confirm: the reading "on noting agent starts in advance" for the third development-framework answer comes from the job text; the first answer has no quoted words and is marked as recorded.
