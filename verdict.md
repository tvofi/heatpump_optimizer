Fix review: merge 6935c27c56848c2847e141cb51701b1b6e69d9bf

Round 1, full review. Merge base `ed93672c04138000de371b57df5c5c09f228bab3`, which was also main's tip. pending-ci: gate

## What was checked and holds

- **The brief is met** (card C2 option (a), ADR-R12-023): `CLAUDE.md` Identity and decision 0011 name exactly two commit classes that reach `main` without a pull request, stamp pushes over the deploy key and the `hpo-ledger` record pushes. The Scorecard reading is left as measured, and a direct push by any other identity is said to still count.
- **The two classes match the live ruleset.** Ruleset 23698884 lists two bypass actors, `DeployKey` and `Integration` 5094721, both `always`. The tracked fixture `ruleset_23698884.json` agrees.
- **The two classes match the history.** Of main's last 300 first-parent commits, the single-parent ones are 32 stamps, 20 `ci: record nightly kills` commits by `hpo-ledger[bot]`, and 9 whose subject ends in a pull request number. None falls outside.
- **The two classes match the code.** The one push to `main` found in the workflows is the nightly ledger push, whose subject is `mutation_table.DRAIN_SUBJECT`; `STAMP_SUBJECT_RE` is as quoted.
- **`stamp.py`**: comments and docstrings only. All four "only bypass" claims are corrected; the phrase remains only in `orchestrator.md`, about merge batches.
- **The other `CLAUDE.md` edits are compressions.** Author, approver, code-owner, held-run and stamp routing are all still stated, as are approval before merging, the owner's review by the code-owner rule, and which copy wins if section 8 disagrees.
- **Budgets**: `policy_lint.mjs --budgets` exits 0 and no cap is raised. `rules_sync.mjs --check` is ok. (ev/checks.txt)
- `VERSION`, the manifest version, the notes heading and both claim files are untouched. The tree merges cleanly with the heads of #4888, #4889 and #4890, which matters for #4889 since both edit `CLAUDE.md`.

## Notes

- Note: dropped-caution: "Every rewrite looks like a correction from the inside" and the word "deliberately", on the repeated section 8 rule, are gone from `CLAUDE.md`. Neither is an obligation: the test that follows the first is kept, and the second explained why the duplicate exists. Carry: dismissed: explanatory text, no rule lost
- Note: classifier-not-committed: the body's class-membership control, including the planted push by another identity, was run with a script the diff does not carry, so it is the author's reading. The history count above is mine and agrees with it. Carry: dismissed: the change is prose, and the count can be re-derived from git
- Note: approval-route: ADR-R12-024 lets this pull request be approved under a mandate once a review returns `merge`. The body names mandate 7761231887; whichever mandate is in force at the merge is the one to cite. Carry: dismissed: the merge seat confirms the mandate at merge

## Not run

- The finder's `scorecard_checks.py` and its perturbation: not re-run.
- `stamp.py --self-test` at this head: not run.
- `brief_lint.mjs`, the full `policy_lint.mjs`, `tests/entities.py`, `tests/doc_claims.py`, `tests/class_ratchet.py` and the full gate: not run. pending-ci: gate

RESULT direct_commits_outside_exemption=0
RESULT caps_raised=0
