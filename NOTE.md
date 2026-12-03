# PR #4039 re-merge: fix/r11-instr-survivor-ledger with origin/main

- Branch head merged: `97fa90c9f2cb45a6bf46fdacd80a3f8db5ea4311` (review verdict: merge at that head)
- origin/main merged: `9efc23202f2172208c822244580df78b2944b06b` (fetched 2026-12-03T09:33Z)
- Old merge base: `7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c`
- Merge commit: `e69a97d03d12636c9d3d8b633a6d41507bccf462` on `refs/heads/handoff/r11-remerge-4039`. The PR branch was not pushed.

## Conflict

There was one conflicted file, `dev/governance/decisions/0011-app-authored-identity.md`. The other files git merged on its own: `tests/closure.py`, `tests/closures.json`, `tests/entities.py` and `tests/mutation_table.py`.

Main's side comes from `441ab49c94 policy: land the 2026-12-02 DX0 advisory-fork ruling`.

The conflicted hunk is the last line of the decision:

```
<<<<<<< HEAD
excludes), and the survivor record is read by `drain_pool` alone.
=======
excludes).

## Exemption: a security advisory's private fork (2026-12-02)
...  (9 lines: the advisory-fork exemption from the authorship rule and pr-contract's author check)
>>>>>>> origin/main
```

The branch also changes the **Write set** bullet (around line 106). That hunk did not conflict and merged unchanged.

## Resolution

The resolution keeps both sides. It ends the paragraph with the branch's line ("..., and the survivor record is read by `drain_pool` alone.") and puts main's new `## Exemption` section after it, word for word. No wording outside the two sides' own text was added or changed.

The two changes do not contradict each other:
- The branch widens the drain bot's **write set** to include `tests/mutation_survivors.json`.
- Main exempts **advisory-fork PRs** from the authorship rule and `pr-contract`'s author check.

They govern different things: the first is what the bot may write, the second is who may author a PR inside a private fork. Neither depends on the other.

Check that each side's change survived intact (the commands are in the session):
- `git diff 97fa90c9 e69a97d0 -- <0011>` shows exactly main's added section and nothing else.
- `git diff 9efc2320 e69a97d0 -- <0011>` shows exactly the branch's two hunks, Write set and the final clause, and nothing else.

## Gate (at e69a97d0, PYTHONPATH=tests/hastub)

- `tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints **`MODE: FULL`**. The reason line reads: `.github/workflows/nightly.yml changes the gate itself, so every closure is suspect`. This comes from the PR's own diff (`git diff --stat origin/main HEAD` lists the same 9 files as the branch's diff against its old base), not from the merge. Under fixer.md step 5, a FULL run is left to CI and not reproduced locally.
- The `run_always` scripts and the scripts covering the files git merged on its own, run locally:
  - `tests/structure.py`: rc=0, `STRUCTURE RATCHET PASSED`
  - `tests/env_drift.py --claims-only origin/main`: rc=0, `claims hygiene: origin/main ok`
  - `tests/closure.py selftest`: rc=0, `ALL 118 closure shrink pins PASSED`
  - `tests/layout.py`: rc=0, `layout self-test: ok`
  - `tests/harness_headers.py`: rc=0, `ALL 112 HARNESS HEADER CHECKS PASSED`
  - `tests/entities.py`: final line `ALL 2860 ENTITY CHECKS PASSED`. Its rc line was lost when the job moved to the background, so the rc was not captured. The `FAIL` lines in its log are its own perturbation probes (`sensor.not_ours`, `sensor.x`).
  - `tests/mutation_table.py`: rc=0, `MUTATION TABLE PASSED (empty scope)`
- `node tools/policy/rules_sync.mjs --check`: exit 0, `RULES-SYNC ok`

## Identity

The merge commit's author and committer are both tvofi `<70032254+tvofi@users.noreply.github.com>`. The environment exports `GIT_AUTHOR_NAME`/`GIT_COMMITTER_NAME=hpo-fixer`, which the first commit picked up, so it was amended before the push. `git log --format=%B -1` was grepped for `claude|co-authored|session` and matched nothing.
