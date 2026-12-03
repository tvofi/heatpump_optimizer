Fix review: merge 401d23b6ddee6cdf4ae0a8e562a29354455e4351

bus-nonce: 12e8f94a6e4eedcef967d0218877fb9b

## Scope

This is a delta round over the reviewed head a271572f84951fb7ac9b26fe3f6d67ac4916bd8f, whose verdict was merge. The delta `git diff a271572f..401d23b6` is the single commit 401d23b6dd "ci: re-record closures", authored by github-actions[bot] (closures-autofix). It touches only tests/closures.json, with 4 insertions and 3 deletions. It touches no production code, so the scope does not widen (fix-review.md step 12). Since the merge base 69c36b4448, `git diff` over dev/governance/roles/ against origin/main changes only fixer.md. fix-review.md is unchanged, and I read the role pack from origin/main 3a4380aad6.

## Evidence

- Delta: closures-autofix added `dev/audit/rounds/round11/D3/pins-recut-sysid/run.sh` to `tests/harness_headers.py`'s `inert_reads`, and re-timed three scripts (`seconds` only): block_duty, finite_boundary and manual_plan. That run.sh is this PR's own new pin harness, the `INERT READS UNDER-APPROXIMATED` repair that ci-autofix.md assigns to the bot. `tests / closures` is green at this head (jobs 144519691981 and 144357947873). ev/delta.diff, ev/delta-log.txt
- Previous finding resolved: the prior Note `root-cause-unanswered: tests / mutation` is now answered. The body's `## Red checks` names the mutation budget refusal, the closures under-approximation, the gate, pr-contract and nightly-status, each with a detector disposition.
- RESULT anchor re-verification at 401d23b6: `mutation_table.py --anchor "sysid.py:_may_start BOOLOP 42bafd80" --scripts tests/features_actuation.py` printed `PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced` and `killed by tests/features_actuation.py: ...sysid.py:1598 BOOLOP`. The null control `sysid.py:68 NULL_COMMENT` survived, and the run exited rc=0. This matches the body. ev/anchor-reverify.txt
- The body's ratchet figure is re-read from the lane's log: `1066 unpinned site(s) of 8742 candidate sites, 1072 at the ratchet base 69c36b4448`. ev/mutation-job.tail.log
- Every job id the body cites resolves via the API to 401d23b6 with the conclusion the body states:
  - 144357183166 mutation: failure.
  - 144400225617 gate: failure.
  - 144399122111 pr-contract: failure.
  - 144357947873 closures: success.
- `git merge-tree --write-tree origin/main 401d23b6` returned rc=0, so the head merges cleanly. ev/merge-tree.txt
- The body's `## Head` names 401d23b6ddee6cdf4ae0a8e562a29354455e4351, the head I reviewed. ev/HEAD.txt
- The prior round's measurements of the code carry unchanged, because the delta writes no production, test-script or ledger line:
  - the mutation proof;
  - the six D3 pins;
  - guard_pins (402 passed);
  - structure;
  - archscore (dS +0.0000);
  - env_drift;
  - the m2 refusal figure.
- CI at the head: classify read `WAIT ... pending: gate red: none` at 19:07:08 UTC, then `RED 401d23b6ddee6cdf4ae0a8e562a29354455e4351 pending: none red: gate` (rc=1) at 19:08:26 UTC. ev/classify.txt, ev/check-runs.txt
- Owed reds: the only owed red is `gate`. Its failing input is `FAIL tests / mutation: failure (run 47135484752)` (ev/gate-job.tail.log), the `--budget-minutes` admission refusal answered in the body. pr-contract is green at its latest runs. `tests / nightly-status` is red but is not in the owed set (ev/owed-reds.txt).

## Red checks

- `gate` (job 144519719626) reads red only through `tests / mutation` (job 144519690123, run 47135484752). That job printed `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 1 not started for --budget-minutes`, with `NOT RUN ...sysid.py:1598 BOOLOP`. No mutant was measured surviving. I reproduced the one site's kill out of lane (ev/anchor-reverify.txt), and its killed_by row is on the branch. The body answers it: no local detector predicts a CI wall-clock admission. This is not a code, test or harness defect, so it does not block (C5). The relay refuses a merge verdict while the head reads RED (C8).

## Findings

- Note: ci-red: classify reads RED at this head through `gate` <- `tests / mutation`, a budget admission refusal that measured no mutant. The merge verdict stands on the code, and its posting waits on the lane going green at this head. Carry: dismissed: a C5 note on a budget-admission red, answered in the body's Red checks and reproduced in ev/anchor-reverify.txt
