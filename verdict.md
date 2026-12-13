Fix review: merge 91b11dcd2569174b9b6bddf04a380c842f8feff7

bus-nonce: 1fbb3ea05fcc6eae9a256aac7a3dfb16
pending-ci: gate

## Scope

Round 1, full review (no prior reviewed head). Three-dot diff from merge base 72445a43ec: five workflow files (actions/setup-node v7.1.0 to v7.2.0, github/codeql-action init/analyze/upload-sarif v4.39.5 to v4.39.6), the matching pin in the graders-head-copy literal in tests/entities.py, and the delivery row dev/programme/delivery/4278.md. No custom_components/ or www/ change, so no D12 axis is reached and no kernel run is owed.

## Evidence

- RESULT pins: every new SHA is the upstream tag it claims (git ls-remote): setup-node 8fccf151e3 = refs/tags/v7.2.0 (and v7), 949feb2413 = v7.1.0; codeql-action 819595899d = v4.39.6^{} (and v4^{}), 915412ff23 = v4.39.5^{}. ev/upstream-tags.txt.
- RESULT class: no tracked file outside recordings still names the old SHAs 949feb2413 or 915412ff23. The only hits are dev/audit/harnesses/lane_reads_delivery.recording.json (a historical trace that nothing compares against live workflows) and dev/audit/rounds/ records, which the body leaves as written. Every setup-node and codeql-action use now sits at one SHA.
- RESULT mutation (pin literal): reverting tests/entities.py:33279 to the v7.1.0 SHA, with the workflow at v7.2.0, gives "2 of 3084 ENTITY CHECKS FAILED": "every pinned grader given a token runs its own copy ..." and "and any edit to the arm's job ... disarms it (null control)", the mismatch at graders-head-copy.steps[5].uses. ev/mutant-entities.diff, ev/entities-mut-entities.txt.
- RESULT mutation (workflow): reverting tests.yml:1735 alone gives "3 of 3084 ENTITY CHECKS FAILED": the same two checks plus "every workflow pins each actions/* action at one canonical commit". ev/mutant-testsyml.diff, ev/entities-mut-testsyml.txt.
- RESULT head: PYTHONPATH=tests/hastub python3 tests/entities.py at 91b11dcd25 prints "ALL 3084 ENTITY CHECKS PASSED", the same figure as the body. ev/entities-summaries.txt.
- RESULT predicate, standalone (reviewer-built, ev/canon_check.py): _PT_JOB_CANON equals tests.yml jobs.graders-head-copy at the base and at the head; each mutant reports MISMATCH at step 5. ev/canon-predicate.txt.
- RESULT vacuous probe: "VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0".
- RESULT merge: git merge-tree --write-tree origin/main 91b11dcd25 exits 0.
- RESULT claims and versions: tests/golden/claimed_drift.txt and card_claimed_drift.txt are byte-identical to the base. VERSION, manifest.json and RELEASE_NOTES.md are untouched. No golden, budget, closure or ledger file moves.
- RESULT finder's harness: none named (dependency bump). The body's null control (one hex digit of the tests.yml setup-node SHA) was re-derived by two stronger perturbations, above.
- RESULT CI: concluded green at the last read: tests / fast 1-4, tests / browser, governance / instrument-self-tests (the packet's introduced-red advisory), env-matrix, policy-docs; still running: tests / coverage, tests / closures, tests / arch-instrument. the two gate check runs at this head (151096720643, 151099915403) are red with "FAIL run(s) [49118690264] at this head are still being judged; their gate decides". That is provisional, not a judged red. classify --pr 4278 printed WAIT ("pending: gate red: none") from 14:10 to the last poll. tests / mutation, tests / typing and validate / validate-hacs (the owed-reds set) are green. Body ## Red checks: none. The red on #4274 (tests / fast 1/4) belongs to the superseded Dependabot PR and is answered in the body.
- RESULT head check: the live PR head equals 91b11dcd2569174b9b6bddf04a380c842f8feff7, the head reviewed. ev/HEAD.txt.

## Findings

none
