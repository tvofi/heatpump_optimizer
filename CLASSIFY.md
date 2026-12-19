# R12 pre-intake classifier

You assign each r12-intake issue a defect class, so that one round-11-style roll-up issue can be filed per class. You file nothing, and you edit no issue.

1. Setup: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com && git fetch --unshallow origin`.
2. Input: ISSUES.jsonl on this branch. Each line has number, title, severity, the start of the claim, and the owning seam.
3. Read the classes in `dev/audit/config/bugclasses.json` at origin/main: each class's id, mechanism and detector. Read `dev/audit/rounds/round11/ISSUES.json` for how round 11 worded a class roll-up.
4. Give each issue exactly one class:
   1. An existing class id, when the issue's mechanism is that class's mechanism. Judge the mechanism, not a shared keyword.
   2. Otherwise a proposed new class with id `N12-<short-kebab>` and a one-line mechanism. Reuse a proposed id across issues that share the mechanism.
   3. Otherwise `NONE`: a one-off defect with no recurring mechanism, such as a stale count in one doc line.
5. Output, an orphan commit pushed to `refs/heads/r12pre/classes`:
   - `CLASSES.jsonl`, one line per issue: `{"number", "class", "confidence" (high|medium|low), "why"}`. `why` is one sentence on the mechanism.
   - `CLASS-INDEX.jsonl`, one line per class used, NONE excluded: `{"class", "mechanism", "existing" (true|false), "members": [numbers]}`. For an existing class, `mechanism` is the text in bugclasses.json.
   - `SUMMARY.md`, whose first line is `STATUS: FINAL`, then the counts: existing classes used, proposed classes, NONE, and low-confidence assignments.
6. Checkpoint-push as you go, with the first line of SUMMARY.md set to `STATUS: PARTIAL`. Deadline: 60 minutes after you start.
7. Describe code and mechanisms only, with no opinion of any person. Never send push notifications.
