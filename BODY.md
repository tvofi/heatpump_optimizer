A Dependabot head answers the owed reds only, as every other pull request does.

**The line that owes it**, `dev/governance/rules/defect-root-cause.md`, "Enforcement" (tvofi, 2026-11-07):

> **Only a red on a required check is owed an answer** [...] A red outside the set, an alert apart, blocks nothing; `nightly-status` grades `main`

`234ff52c75` put that ruling into `policy_lint.mjs`'s full contract only. `checkPrBody` returns for a Dependabot author before it reaches the owed-reds filter, so clause 4 of `tools/policy/dependabot_contract.mjs` still refused every red.

**What it did to #4814**, at `3750a986`, run 50915388846 attempt 1: `tests / nightly-status` was red (main's Nightly, job 157175606928); `pr-contract` printed `check(s) are red at this Dependabot head (tests / nightly-status)` (job 157228186671); `gate` printed `FAIL pr-contract / pr-contract: failure` (job 157229689700). The reviews of #4779 and #4780 on 2026-12-20 blocked on the same chain.

**#4814 is not waiting on this now.** Attempt 2 of that run passed `nightly-status`, `pr-contract` and `gate` (job 158386122427), and run 50915387572's `gate` passed on attempt 2 as well. The red `gate` still listed there (job 157172020281) is a deferral: `run(s) [50915388846] at this head are still being judged`. Its five pins sit in `.github/workflows/`, which is code-owned, so what is left is tvofi's review. This change stops the next red Nightly from closing every Dependabot pull request again.

**The change.** `owedReds` in `policy_lint.mjs` holds the filter the full contract had inline, and both arms call it. A required red or a code-scanning alert still refuses a Dependabot head. An unreadable set keeps the older rule. No rule text changes, so no generated copy does. What it changes for a seat: a Dependabot pull request with only unowed reds can now reach a green `gate`, and auto-merge where it is armed.

## Head

`fe4230e0bae0be4bb01076c68bcf2e4c5bdc7a65`

## Mutation proof

Each mutant is one edit to the fixed `policy_lint.mjs`; `node tools/policy/policy_lint.mjs` runs the acceptance, exit 0 unmutated.

- The Dependabot arm passes the raw `red` (the fix removed): exit 1, `the Dependabot contract's red clause is not the owed set: a non-required red refused "tests / nightly-status, docs / links", not ""`, with the mix and unreadable-set rows also wrong.
- The arm passes `red: []`: exit 1, `the Dependabot contract's control(s) stayed silent: a red check`.
- The arm passes `[]` as the touched reporter inputs: exit 1, `an unreadable set, the reporter's input touched refused "", not "tests / nightly-status"`.

The rest at this head: `GATE_SCOPE=auto tests/run.sh` printed `MODE: SCOPED -- 1 script(s) run, 43 scoped out.` and `5 TEST SCRIPT(S) PASSED`; `policy_lint_mutants.mjs`, `field_coverage.mjs --self-test`, `brief_lint.mjs`, `tests/structure.py`, `rules_sync.mjs --check` and the scoped `prepr.sh` each exited 0. The other `instrument-self-tests` steps the diff selects were left to CI.

## Null control

- The new cases on `origin/main`'s code (`df870a820c`): exit 1, the first mutant's message.
- #4814's own body, commit list, paths and head, through `policy_lint.mjs --pr-body` with `--red 'tests / nightly-status'`: `origin/main` exits 1 with CI's message, this head exits 0. Adding `--red 'tests / typing'`, a required check, this head exits 1 and names `tests / typing` alone.

## Figures

none

## Red checks

none

## Forward-carry

- The owed set names `tests / fast (3.14)`, and `redOwed` does not match a shard's name (`tests / fast (3.14, 1/3)`), so `pr-contract` asks no answer for a red shard. The full contract already had this gap; the Dependabot arm now shares it. No merge gets through: `tools/ci/gate.py` judges every shard itself. Carry: dismissed: `gate` refuses the shard's red whatever `pr-contract` says

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
