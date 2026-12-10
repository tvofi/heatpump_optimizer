Fix review: merge 614a9e1a5a4a109c758e7807de8ff5dfa47c09e8

bus-nonce: 22d7382fae9b81e8a217dd39f987f618
pending-ci: tests / typing, validate / validate-hacs

## Findings

- The landed row's `enumeration` field, `grep -n "_replay_step\|room_temperature" custom_components/heatpump_optimizer/coordinator.py`, does not enumerate the class its brief names (what-if refusal text reaching the card). Run at this head it returns `_replay_step` and `room_temperature` lines (coordinator.py:1021, 4545, 5169, ...). It returns neither `whatif.Refused` site (coordinator.py:10973, 11057) nor any services.py site. It is the only group of 157 with an `enumeration`, and `cloud_dispatch.py` renders it into the fixer's brief as "the group's class-enumeration command". The fix PR's reviewer must not treat that rule's output as the class (fix-review.md step 6). It must enumerate the refusal sites itself (`grep -n "whatif.Refused" custom_components/heatpump_optimizer/*.py` plus the services.py sites #3798 lists). This PR copies the row verbatim, which is its stated job, so the mismatch does not block it. Carry: #3798

## Evidence

- Round 1, full scope. Reviewed head 614a9e1a5a4a109c758e7807de8ff5dfa47c09e8 (ev/HEAD.txt), one commit on 187d6b2cd1. The three-dot diff is `dev/programme/rosters/wave-r11-groups.json` only, +51/-0 (ev/diffstat.txt).
- Verbatim claim re-derived: the head's `R11-D4-WHATIF-REFUSED-TEXT` object == the same object at 6ed7c069e5c47229db9fcb6d991155dcd32fc4df (the current tip of `handoff/audit-r11-roster`), compared as parsed JSON. Every other group and every top-level key equals the base. `json.dumps(indent=1)` of the parsed head file reproduces the file byte for byte.
- `Closes` precondition re-derived: at base no group lists 3798 under `fixes` (only `R11-SEAM-card` and `R11-SEAM-product-text` under `issues`); at head `R11-D4-WHATIF-REFUSED-TEXT` does.
- Figure: `node tools/policy/brief_lint.mjs` at the head worktree exits 0 (ev/brief_lint.txt). Packet figure_lint: 1 resolved, 0 refused. carry_audit at head: 0 items.
- Step 1 / mutation: no production, test or check line changed. `vacuous_probe.py` prints PASS, rules A/B/C 0 (ev/vacuous_probe.txt).
- Steps 2-3, 6 (D12 matrix), 16: n/a. There is no finder harness, quantified claim, `custom_components/` delta or actuator path.
- Step 4: no golden or claim file touched. Step 5: VERSION, manifest.json and RELEASE_NOTES.md are untouched.
- Step 13: `git merge-tree --write-tree origin/main <head>` rc 0, clean (ev/merge-tree.txt).
- Step 11: the body's `## Red checks: none`. Owed-reds set: `tests / mutation`, `tests / typing`, `validate / validate-hacs`. CI state at the head: classify printed `WAIT ... pending: gate red: none` on every poll from 23:19 to 23:46 UTC (ev/classify.log); the queued owed contexts are `tests / typing` and `validate / validate-hacs`; `tests / mutation` succeeded (ev/check-runs.txt). `tests / nightly-status` is red, but it is outside the owed-reds set, so it owes no answer and does not block. The relay posts this verdict only once CI is green at this head.
- The review packet refused `head-ready` because classify could not read the live head over GraphQL (HTTP 403). The live head was read over REST as 614a9e1a5a…, which equals the reviewed head.
