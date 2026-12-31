Step 1a of the single way into main (R13-GATE).

The program that switched the ruleset off around its merge is removed, together with the receipt lane that fed it: the receipt parser and its facts, the waivers in the merge train, the carry modes, the `ci-runner` role, and their tests, pages and rows. Without a receipt, readiness answers as before.

`merge_pr.sh`, `Train.land`, `record_row.py --require-green` (used by `sweep_bots` and the nightly record merge) and `selftest_absorb.py` read `gate` by name at the head right before they merge. Anything but a concluded success makes no merge call, also while the ruleset does not require it. The merge text for web seats asks the same. The token of `selftest-absorb.yml` gets `checks: read` for that read.

Exception: the Dependabot auto-merge (`dependabot-automerge.yml`, `--auto`) does not read `gate` itself; GitHub's ruleset alone stands in front of it, as it does for the owner's merge button.

`dev/audit/harnesses/r12_4596_admin_merge_verdict.py` loads the removed program, so it runs only against a tree that still has it.

## Approval

Pending: tvofi's approving review. Policy and code-owned files, for tvofi's approval:
- policy text: `dev/governance/roles/standing-merge.md` (the sentence allowing the admin merge goes; merges land through the ruleset with `train.sh` or `merge_pr.sh`), `.claude/workflows/web-fragments.md`, and the same merge text copied into `.claude/workflows/web-fix-wave.js`, `web-stamp.js` and `web-triage.js`;
- code-owned, not policy text: `.github/workflows/governance.yml` (the removed program's self-test step goes), `.github/workflows/selftest-absorb.yml`, `tools/ci/selftest_closures.json`, `tools/policy/budget_raise_gate.py`.

## Head

`fc7377ddbd1ddfdd77b3ed3e5530d6f65240db50`: the reviewed head `ea4b22cacc8d0753eacb332784c039e527048500` with main at `d04c3bef186f3f4df0bc8d4eead12773a32b869c` merged in. No conflicts; the `+`/`-` lines of the branch's own diff are the same before and after.

Run at this head, all passing unless said:
- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh`: ran as `MODE: FULL` (the diff changes `tools/ci/selftest_closures.json`), `ALL TEST SCRIPTS PASSED`. `tests/typing_ruler.py` checked no mutant here (`HPO_TYPING_PYTHON` unset).
- `node tools/policy/policy_lint.mjs --budgets`, `python3 tests/structure.py`, `node tools/policy/brief_lint.mjs`.
- `--self-test` of `record_row.py`, `head_ready.py`, `review_carry.py`, `agy_cloud_dispatch.py`, `selftest_absorb.py`, `ledger.py`, `selftest_mutants.py`, `owner_only.py`, `merge_train.py`, `budget_raise_gate.py`, `tools/ci/gate.py`, `prelude.py`, `sweep.py`, `merge_pr.sh` and `bus.sh`.
- `bus.sh --self-test` failed one check on its first run (`null control: a dead holder's lock is taken over and released`) and passed on the re-run, at this head; it also passed at main.

## Mutation proof

Each applied to a copy of this head:
- in `tools/audit/seat/merge_train.py`, the line marked `# mut:landgate` answering green without reading; `merge_train.py --self-test` goes red on `land: gate absent / red / cancelled / skipped / pending / unreadable at the head is no merge call` and `a pending gate is waited for`.
- in `tools/audit/seat/merge_pr.sh`, the line marked `# mut:gate_merge` removed; `merge_pr.sh --self-test` goes red on `gate absent / failure / cancelled / skipped / pending / unread at the head refuses GATE REFUSE and calls no merge` and on its null control.

## Null control

At main, `merge_train.py`, `merge_pr.sh` and `record_row.py` hold no `gate_at` read: `git show origin/main:tools/audit/seat/merge_pr.sh`. The new self-test checks stay green on the unbroken head, including `gate success at the head merges`.

## Figures

none

## Red checks

none

## Forward-carry

Notes of the review of `ea4b22cacc8d0753eacb332784c039e527048500`:
- `tools/pr/push.sh` does not refuse `main` as `app_push.sh` does (not caused by this branch). Carry: dismissed: outside this step, the review names group R13-GATE-writer-reviewer, which no roster holds yet
- The commit subject says every remaining merge call reads a green `gate`; the Dependabot call does not. Named in the title and above. Carry: dismissed: the exception is named in this title and body
- `gate_at` could answer `wait` while a `ci.yml` run at the head is unfinished and compare the check's app; `record_row.py` and `selftest_absorb.py` need the same reads. Carry: dismissed: not new in this step, the review names group R13-GATE-writer-reviewer, which no roster holds yet
- In the trial branch, `told()` prints outside the `try` of `shadow()`. Carry: dismissed: concerns the trial branch and not this diff, the review names group R13-GATE-one-door, which no roster holds yet
- `dev/governance/roles/orchestrator.md` tells the merge step without naming `gate`. Carry: dismissed: the programs it uses read gate, the review names group R13-GATE-writer-reviewer, which no roster holds yet

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
