**This changes policy**: what a seat must do. It needs the owner's approving review before merge.

Three wording changes that make "one place decides each fact" a stated obligation. Approved by the owner on 31 December; wording taken from `proposed-wording.diff` on `handoff/r12-single-source`.

- `dev/governance/roles/fixer.md` step 17: one place decides each fact, rule, default, ranking or text; the rest read it, or a named check compares them on every run (replaces "no concept duplicated").
- `dev/governance/roles/architect-planner.md` step 1: a seam or a fact with two owners is a finding.
- `dev/governance/dimensions/D7.md` step 8: the census covers one fact with two deciders, different code included.

No other sentence changes. No generated rule derives from these files. No live text or test quotes a replaced sentence; the only quotes are archived round-11 evidence: `dev/audit/rounds/round11/D13/s2/window.json`, `dev/audit/rounds/round11/D7/s3/REPORT.reply.md`, `dev/audit/rounds/round11/D7/s3/m8_enum.py`.

## Head

`22d999276556354638078380f8edbd40afd321ca` (merge base `1af297f6c854e45624b49a455e2abf0f089fa3ee`).

## Mutation proof

n/a: policy wording only; no check pins these sentences and none is added.

## Null control

At the merge base `node tools/policy/policy_lint.mjs` also prints 0 errors across 58 policy files. Per-file lines/cap at base and head: fixer.md 311 to 313 of 315, architect-planner.md 89 to 89 of 89, D7.md 36 to 38 of 45.

## Figures

- 0 errors across 58 policy files: `node tools/policy/policy_lint.mjs`
- every per-file and aggregate cap held, none raised: `node tools/policy/policy_lint.mjs --budgets`
- generated rules current: `node tools/policy/rules_sync.mjs --check`
- 5 test scripts passed, 42 scoped out: `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=1af297f6c854e45624b49a455e2abf0f089fa3ee ./tests/run.sh`

## Red checks

none seen locally; CI has not run, since no pull request is open. The red history was not read here.

## Forward-carry

none

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: none.
