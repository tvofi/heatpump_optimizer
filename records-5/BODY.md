Records of round 13, under `dev/programme/` only: the handover, the owner's rulings that bind the round, and the triage of the round 12 proposals the round-end triage had not read. No code, test, harness or policy file is touched.

The triage file's verdicts are ACCEPT 4, DEFER 68, LOG 21 and REJECT 18, 111 in all, as the review added them from the entries' source lists.

The review's notes 1 to 5 are answered by the head commit. Note 5 is a lead that is not ruled on. Carry: dismissed: nothing is built from it

## Head

5857cebf8141252942b2d8038ba7706cd2dc5e31

The review's `merge` verdict is at 7b9efb1e1efaad17b5d13b6e8643762a050389b1. The head is one commit on it that corrects the three records on that review's notes; no review verdict names the head.

## Mutation proof

n/a: the diff changes prose records and no behaviour.

## Null control

n/a: no quantity is claimed to change.

## Figures

- policy lint, 0 errors, at the head: `node tools/policy/policy_lint.mjs`
- policy budgets, rc 0, at the head: `node tools/policy/policy_lint.mjs --budgets`
- brief lint, rc 0, at the head: `node tools/policy/brief_lint.mjs`
- entities, 3498 checks pass, the review's run at 7b9efb1e, not repeated at the head: `python3 tests/entities.py`

The figures the triage entries take from the orchestrator's local register are not verified, since its files are not on origin. The owner's quoted words have no second copy to compare with. The scoped gate and CI were not run.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
