Fix review: blocked df3794d76d14ac077c919dcd0bea96efa5834307 mutation-survivor: M6 and M7 at optimizer.py:2079 still survive tests/features_inputs.py, and the exchange-failure reset is still absent

bus-nonce: a610b1a7b6fdaef22883181cddaac4f5

This review re-fires the round-2 verdict on probe/rev-4014-rev4014- (tip 27399af232a6). That verdict was not relayed because its nonce was malformed. It reviewed head df3794d76d14ac077c919dcd0bea96efa5834307, which is still the PR's live head. `git diff df3794d76d df3794d76d` is therefore empty, so none of its findings can have been resolved, and its block stands under this nonce.

## Block

- Two mutants of the line that records the solve's fraction still survive tests/features_inputs.py. The line is `optimizer.py:2079`, in `_combi_flux_exchange`'s `build`.
  - M6, the call-site sign flip `combi_dhw_fraction(draw_rates, -space_net, h.dt)`: I re-ran it independently at this head on a `git archive` copy, with `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`. Result: `ALL 12 FEATURE CHECKS (inputs) PASSED`, rc=0 (ev/m6_rerun.txt).
  - M7, which keeps the first round's series instead of the settled one, survives per the prior round (ev/prior_round2_survivors.txt). The head is unchanged since then.
  - Owed: a check that ties the recorded fraction to `heat_energy.combi_dhw_fraction` over the settled flux, computed independently of `build`, or one that pins the harness day's 0.1240362561992311. Then M6 and M7 must be shown killed.
- `_co_optimize`'s `except Exception` (`optimizer.py:4168`, `# pragma: no cover - defensive`) still returns the pre-exchange plan without resetting `self._combi_dhw_fraction`. A raise after a `build` therefore publishes a fraction measured on a flux the plan does not carry.

## Findings

none

## Red checks

- `gate` is red at this head, and it is in the owed-reds set. Its only failing input is `budget-raise-gate / budget-raise-gate` (job 143936865445 logs `FAIL budget-raise-gate / budget-raise-gate: failure (run 46991025807)`). That check is the approval of the raise in tests/ci_budgets.json (script_runs_per_push 64 -> 66, script_runs_full_case_pr 76 -> 78), and the approval follows a verdict. This red is not a code defect and is not a ground for this block. `tests / nightly-status` is also red, but it is not in the owed set.

## Evidence

- RESULT head: the PR's live head is df3794d76d14ac077c919dcd0bea96efa5834307 (GitHub API, state open), identical to the prior round's ev/HEAD.txt. The re-fire diff is empty.
- RESULT mutation: M6 re-run at this head printed `ALL 12 FEATURE CHECKS (inputs) PASSED`, rc=0, so it survives (ev/m6_rerun.txt).
- RESULT merge: `git merge-tree --write-tree origin/main df3794d76d14ac077c919dcd0bea96efa5834307` exited 0, with no conflict.
- RESULT CI: `merge_train.py classify df3794d76d14ac077c919dcd0bea96efa5834307 --pr 4014` printed `RED df3794d76d14ac077c919dcd0bea96efa5834307 pending: none red: gate`. The gate's red reduces to budget-raise-gate (see Red checks).
- RESULT prior round: the full round-2 verdict, including its 7 killed mutants, harness, null-control, claims, version, class-sweep, ratchet and raise checks, is kept as ev/prior_verdict_round2.md. Those results are carried, not re-derived, because the head is unchanged.
