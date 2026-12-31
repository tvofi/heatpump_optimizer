Fix review: merge ea4b22cacc8d0753eacb332784c039e527048500
Fix review: merge 53a9d71a08f429a1fd3c71df8b45d633f2a17052

# review-r13-gate-1a

First line: `handoff-wip/r13-gate-1a`. Second: `handoff-wip/r13-gate-trial`. Base dfbf802919. This is round 1 for both. Nothing merges before v12.0.0, and `standing-merge.md` and the web seats' text need the owner's approval first. There is no pull request yet, so no check of GitHub's was read.

## 1. Merge paths without a green `gate` read

A search of the joined tree over `tools/`, `.github/` and `.claude/` for `gh pr merge`, the REST and GraphQL merges, `/merges`, auto-merge, argument lists built in pieces, pushes and ref writes to main, status writes and ruleset writes. No merge call was found beyond the builder's table. No workflow holds `checks: write` or `statuses: write`, and `ci.yml` has the only job named `gate`.

What is left without that read:

| path | what stands in front of main |
|---|---|
| `dependabot-automerge.yml:128` (`--auto`) | GitHub's ruleset alone. The builder says so, and the design review accepts it |
| the owner's button | the same |
| `tools/pr/push.sh:275` | **not in the builder's list.** It pushes the current branch and has no refusal of `main`, where `app_push.sh:466` has one. GitHub's ruleset alone stops it. Found by reading; not run |
| `stamp.py:3200`, `nightly.yml:608` | direct pushes under decision 0011. `stamp.py` reads the CI run of main first, and `--allow-red` passes it by |

`ruleset_cutover.py --disable` and `--rollback` take the `gate` rule out of GitHub. They are the owner's to run. While it is out, `land`, `merge_pr.sh`, the record pull requests and `selftest_absorb.py` still refuse; the first three rows above do not.

- Note: harness: `tools/pr/push.sh` should refuse `main` as `app_push.sh` does. The branch did not cause it.
  Carry: R13-GATE-writer-reviewer
- Note: paperwork: the commit subject says every merge call left reads a green `gate`; the dependabot call does not. The pull request's title and body should name the exception.
  Carry: R13-GATE-writer-reviewer

## 2. Between the read and the merge

`harness/gate_reads.py`, the four readers over made-up check listings:

| at the head | answer |
|---|---|
| none, unreadable, neutral, skipped, stale | refuses |
| green, then its re-run queued in the same run | refuses |
| a red in any run beside a green in another, whichever is newer | refuses |
| `gate` of another workflow file, red or green, beside a red of `ci.yml` | refuses |
| **green, and a later CI run whose own `gate` is not listed yet** | **merges** |
| **green from another app, none from GitHub Actions** | **merges** |
| green, and a queued re-run that has no start time | merges. Whether GitHub ever leaves that time out was not measured |

- A head that moves: every call is pinned to the commit that was read.
- A `gate` of another commit: the listing is asked for by commit.
- A hand-started run without a pull request number fails at a commit that heads an open one (`harness/dispatch_gate.py`). Started before the pull request is opened, it is green, and that is a case of the first bold row.

The two bold rows are not new. GitHub's rule reads the first the same way, and the design review names it for the approval. GitHub pins the app of `gate` (15368), so the second passes only while the rule is off.

- Note: harness: `gate_at` can close the first bold row by answering `wait` while a `ci.yml` run at the head is unfinished; the second by comparing the check's app. The same two reads are needed in `record_row.py` and `selftest_absorb.py`.
  Carry: R13-GATE-writer-reviewer

## 3. The removed lines

No protection was found lost. `_build_readiness_facts` and `head_ready.decide`, main against 1a, over 12000 random check states without a receipt: 0 differences, 2341 distinct answers. This is my own harness, and it replaces the calls to GitHub, `approval_owed` and `introduced` with stand-ins.

| removed test | what it guarded | who guards it now |
|---|---|---|
| all of `agy_cloud_admin_merge.py` | verdict, reviews, code owners and restoring the ruleset, in a program that switched the rule off | the program is gone. `merge_pr.sh` and `land` read the verdict; GitHub's rules hold the reviews |
| `parse_ci_receipt`, the receipt cases of `head_ready.py`, `ledger.py` and `bus.sh`, the signature and lookup cases of `merge_train.py` | that a receipt is not believed wrongly | nothing reads a receipt |
| `SELFTEST-CANCELLED` 2a, 2d, 2e | limits of the waiver | the waiver is gone |
| `SELFTEST-CANCELLED` 2b, its case without a receipt | a cancelled self-test job is refused | kept as a new `classify --stage` check, rc 2 |
| `SELFTEST-CANCELLED` 2c | cancelled `pr-contract` and `budget-raise-gate` block a merge | they are ordinary reds now; the 12000 cases include them |
| the `ciproxy` modes of `review_carry.py` | when a receipt carries to a new head | the modes are gone; the verdict mode's checks stay |
| `ci-runner` in `agy_cloud_dispatch.py` and its mutant | the arguments of that role | the role is refused as unknown |

My mutants, each on its own copy: `land` not asking, `gate_at` not judging, `merge_pr.sh` ignoring the answer, `record_row.py` not asking. All 4 turn a self-test red (8, 7, 6 and 6 failed checks). `selftest_absorb.py`'s two are in its own table and ran with its self-test.

## 4. Can the trial change an outcome?

Not by any fault that the code can reach today. `harness/shadow_attack.py` runs `gate.py`'s `main` on main and on the trial, with 19 parts broken in 4 situations, and with failing deciding reads and a server that never answers: 84 comparisons of exit code and deciding text. Unbroken, both trees agree in all four. The server that never answers ends at the bound.

13 comparisons differ, from four planted faults:

| planted | effect | reachable today |
|---|---|---|
| `SystemExit` inside the shadow | leaves with that code | no: nothing there raises it; found by reading |
| an error whose own text raises | exit 1 on a green gate | no such error class was found |
| a non-ASCII error text on an ASCII stdout | exit 1 on a green gate | not on a runner with UTF-8 output |
| an empty list of records | one blank line, exit code kept | no: the list is fixed |

- Note: harness: `told()` prints outside `shadow()`'s `try`, and the handler formats the error it caught. One `try` with `except BaseException` around the whole of `told()` closes all but the blank line. Worth doing before the trial runs.
  Carry: R13-GATE-one-door

Two mutants of mine turn `gate.py --self-test` red: the record rule switched on for the deciding answer (3 failed checks), and the shadow's handler removed.

A dispatched `record` run does add a `gate` check of its own to the head it runs on. That is a real check: red blocks, and green needs tests judged by another run at that head. It happens only when someone dispatches with `record`, so the trial's draft pull request must be closed, as the builder says.

## 5. The joined tree

The two heads merge without a conflict. Results on the joined tree:

| check | rc | last line |
|---|---|---|
| `tools/ci/prelude.py --self-test` | 0 | prelude self-test: 187 checks, 0 failed |
| `tools/audit/seat/record_row.py --self-test` | 0 | record_row self-test: all checks passed |
| `tools/audit/seat/head_ready.py --self-test` | 0 | head_ready self-test: 16 checks, 0 failed |
| `tools/ci/gate.py --self-test` | 0 | gate self-test: 293 checks, 0 failed |
| `tools/audit/seat/review_carry.py --self-test` | 0 | review_carry self-test: 35 checks, 0 failed |
| `tools/audit/seat/agy_cloud_dispatch.py --self-test` | 0 | agy_cloud_dispatch self-test: 36 checks, 0 failed |
| `tools/audit/seat/selftest_absorb.py --self-test` | 0 | selftest_absorb self-test: 134 checks, 0 failed |
| `tools/audit/seat/ledger.py --self-test` | 0 | ledger self-test: 134 checks, 0 failed |
| `tools/audit/seat/selftest_mutants.py --self-test` | 0 | selftest_mutants self-test: 100 checks, 0 failed |
| `tools/policy/budget_raise_gate.py --self-test` | 0 | budget_raise_gate self-test: 364 checks, 0 failed |
| `tools/audit/seat/owner_only.py --self-test` | 0 | owner_only self-test: ok (with mutants) |
| `tools/audit/seat/merge_train.py --self-test` | 0 | merge_train self-test: 1005 checks, 0 failed |
| `tools/audit/seat/merge_pr.sh --self-test` | 0 | merge_pr self-test: 68 checks, 0 failed |
| `tools/audit/seat/bus.sh --self-test` | 0 | bus self-test: 312 checks, 0 failed |
| `tools/policy/rules_sync.mjs --check` | 0 | RULES-SYNC ok: every generated rule is the generated form of its source |
| `tests/structure.py` | 0 | STRUCTURE RATCHET PASSED |
| `tools/policy/policy_lint.mjs` | 0 | FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop |
| `tools/policy/brief_lint.mjs` | 0 | REPIN ok: a moved pin warns with its line and is re-pinned; an ambiguous or lost anchor stays an error; a pin  |
| `tests/entities.py` | 0 | ALL 3498 ENTITY CHECKS PASSED |
| `tools/ci/sweep.py --self-test` | 0 | sweep self-test: 174 checks, 0 failed |

`tests/entities.py` first failed twice here on my own wrong environment (no stand-in for Home Assistant on the path); those runs say nothing about the branches. The full gate was left to CI.

## 6. Policy texts that changed, for the owner's approval

1. `dev/governance/roles/standing-merge.md`: the sentence allowing the admin merge until round 13 goes; all merges land through ruleset 23698884 with `train.sh` or `merge_pr.sh`.
2. `.claude/workflows/web-fragments.md`: before a merge, a web seat reads the checks last and needs `gate` with conclusion success; absent, pending or skipped is not enough.
3. `.claude/workflows/web-fix-wave.js`: the same text, copied.
4. `.claude/workflows/web-stamp.js`: the same text, copied.
5. `.claude/workflows/web-triage.js`: the same text, copied.

Code-owned but no policy text: `selftest-absorb.yml` gets `checks: read`, `governance.yml` loses the removed program's self-test, and on the trial `ci.yml` gets the input `record`.

- Note: paperwork: `dev/governance/roles/orchestrator.md:222` still tells the merge step without naming `gate`. The programs it uses read it.
  Carry: R13-GATE-writer-reviewer

## Not checked

- Whether `selftest-absorb.yml`'s token can read checks: it shows on the first live pass, and a failure refuses the merge.
- Whether GitHub gives a runner to `gate` alone on a second attempt: that is the trial's own question.
- Red history, and programs outside the tree that read `classify --json`.
