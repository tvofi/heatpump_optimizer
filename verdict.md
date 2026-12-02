Fix review: merge 5f2474009c5437e6df31a231650f2b907e5aafa6

bus-nonce: rev4033-1796247188

## Evidence

- Scope: full first round of the three-dot diff from base b622014654 (2 files: `dev/governance/config/policy_budgets.json`, `tools/policy/policy_lint.mjs`). No production code under `custom_components/` is touched.
- Head moved: the PR head is now 758f0f0704a775dbd556d2a3ed145ef6097ba212. That commit adds only `dev/programme/delivery/4033.md`, and `review_carry.py 5f24740 758f0f0` prints `CARRY` (ev/carry.txt).
- Merge: `git merge-tree --write-tree origin/main <head>` against origin/main 186d32891f exits 0 at both 5f24740 and 758f0f0, with no conflict (ev/merge-tree.txt).
- Mutation proof (named line): deleting the `out.push` inside `if (gone.length)` makes the default run exit rc=1 with `FIXTURE VACUOUS`. Restored, it exits rc=0 with `FIXTURE ok`. This reproduces the body's claim. Two further targeted mutants are killed and two survive (ev/mutants.txt); the severity survivor is under Findings.
- Null control: the head's linter run against the base `policy_budgets.json` exits rc=1 with exactly two budgets ERRORs, one per dead path (`tools/audit/briefs/fixer.md (moved to dev/governance/roles/fixer.md)` and `.claude/workflows/wave-4-groups.json`), and none at the head's samples (ev/null-control.txt, ev/default-head.txt). This matches the body. The body's null-control figure comes from the default run, not `--budgets`: `--budgets` at the base file exits rc=0 and prints only the table.
- Path check at the head: `.claude/workflows/wave-4-groups.json` and `tools/audit/briefs/fixer.md` are absent; `dev/programme/rosters/wave-r11-groups.json` and `dev/governance/roles/fixer.md` are present.
- Figures re-taken with `node tools/policy/policy_lint.mjs --budgets` at the head (ev/budgets-head.txt): fixer ~6295 (cap 5852 + band 500), record ~7242 (cap 7405 + band 500), policy ~10021 (cap 9958 + band 500), rc=0. These match the body. figure_lint resolves 2 of 2 figures; carry_audit at the head finds 0 items.
- Raise: no cap value moves. The two `opens` edits read as raises only because the gate treats the sample as grow-only. The listed payments are sound: keeping the dead paths fails the new refusal, dropping record's sample under-charges it, and re-pointing policy's sample duplicates `dev/governance/roles/fixer.md`. I found no payment that improves the architecture and that the body missed. The mandate 6893738184 cover is as relayed in the body; the `budget-raise-gate` decides it, not this seat.
- Architecture score: I did not re-run it. The body's `dS +0.0000 NULL` resolves through figure_lint, and a diff touching only a lint script and a config file leaves no production surface for the score to move.
- CI at 5f2474009c5437e6df31a231650f2b907e5aafa6 is unreadable: `merge_train.py classify` exits rc=2 with `REFUSE selftests: the head's governance / instrument-self-tests job 143802379142 concluded cancelled, which reads no step` (ev/classify-5f24.txt). The head's runs were cancelled when the delivery-row commit superseded them. At 758f0f0 classify prints `WAIT ... pending: gate red: none`. None of the owed-reds contexts concluded red at 5f24740; they were cancelled, not failed. `budget-raise-gate` failed, but it is not in the owed set, so no `## Red checks` answer is owed.

## Findings

- Follow-up: the new `assertAcceptance` arm pins only that a finding naming the absent path exists, not its severity. Downgrading the new `out.push` to `severity: 'warning'` keeps `FIXTURE ok`, and the run on the base table then exits rc=0 with both dead paths printed as WARNING (ev/mutants.txt M5). Adding `&& f.severity === 'error'` to the arm's `some(...)` predicate would kill it. Carry: dismissed: a one-clause hardening of a non-production lint fixture; the refusal is correct at error today and the PR's named mutation proof holds, so it does not decide this merge
