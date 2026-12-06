Dependabot bump of actions/setup-node from v7.1.0 (949feb24) to v7.2.0 (8fccf151) in governance.yml, pages.yml, pr-contract.yml and tests.yml. Fixer stop: the reds survive a merge with main and are this diff's. RESUME.md on this body ref holds the question and the evidence (the BLOCKED.md the step ref carried).

## Head

6c4cf5f0414ca4e4d1619d33e1a1bdd532f228f0, unchanged; no commit added. Measured against origin/main 0718b3c629e8df7da8167fb20d604ccd7ca593e5, 2026-12-06 UTC.

## Mutation proof

n/a: no code changed in this seat. The one-line grader admit was applied in a scratch worktree only (see Null control).

## Null control

`python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check` at the local merge 9d6b2cbc (origin/main + 6c4cf5f0): rc=1, uncovered_files=21. With actions/setup-node@8fccf151 added to ALLOWED_USES: rc=0, uncovered_files=0. At origin/main and at c6e70c0b: rc=0, uncovered_files=0.

## Figures

none

## Red checks

- governance / policy-docs: this diff's. ALLOWED_USES in codeowners_gap.py lacks setup-node@8fccf151, so 21 graders drop out of the pinned set. The grader is restored from the base in CI, so the admit must land on main first (BOOTSTRAP). No cheaper detector exists: a Dependabot head is not prepr'd. Carry: dismissed: bot-authored head, the gate is the first detector
- tests / fast (3.14, 2/4): this diff's. The tests/entities.py `_PT_JOB_CANON` literal still names setup-node@949feb24; it moves with the bump, as 9632876164 did last time. Carry: dismissed: repair awaits the owner's answer in RESUME.md
- pr-contract: red only because the head carries the two reds above. Carry: dismissed: follows the two reds above

## Forward-carry

none

## Friction

- failure_logs: cost: `failure_logs.sh 4140` exits 2 in a cloud seat because `gh pr view` is GraphQL and refused; read from REST check-runs and job logs instead. Carry: dismissed: environment-only, REST fallback works
- brief: contradiction: the brief allows a fix "in the workflow lines only", but both surviving reds are repaired outside them (the grader allowlist and the tests/entities.py literal). Carry: dismissed: raised as the Question in RESUME.md

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
