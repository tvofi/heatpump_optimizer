p1 of the #4140 split: the grader admit lands on `main` before the setup-node bump. `dev/audit/rounds/round6/D11/fix/codeowners_gap.py`'s `ALLOWED_USES` admits a step before a pinned grader only at exact revisions; it names `actions/setup-node@949feb24` (v7.1.0) and not `@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce` (v7.2.0), which #4140 bumps every setup-node step to, so at #4140's merge every pinned grader behind that step stops counting as pinned. This admits v7.2.0 beside v7.1.0, as 99835eadcf did for the last bump, with a self-test null at v7.2.0 and a probe one character off it. One file, no workflow change.

`dev/audit/` is code-owned: this merges only on the owner's approving review. p2 follows after this merges and is not part of this pull request: on #4140's head, the `tests/entities.py` `_PT_JOB_CANON` literal for the setup-node step moves from `949feb24 # v7.1.0` to `8fccf151 # v7.2.0`, as 9632876164 did for the last bump.

Alternatives: replacing the v7.1.0 entry instead of adding beside it would turn `main` red now, because every workflow on `main` still pins v7.1.0 (`grep -c 949feb2413d6458794dcd2491c4babbbce0c15c1 .github/workflows/*.yml` sums 12 lines on `main`); admitting `actions/setup-node@*` by prefix would let any revision, including an unreviewed one, precede a pinned grader, which is the property the exact-revision key exists to hold (fixer.md step 14). The v7.1.0 entry is retired once #4140 merges and no workflow names it.

## Head

c14b49a1c2a2c66a3af1fb96cb68d15d0a60d812, cut from `origin/main` 0718b3c629e8df7da8167fb20d604ccd7ca593e5. #4140's head measured: 6c4cf5f0414ca4e4d1619d33e1a1bdd532f228f0.

## Mutation proof

`mutant_run.py --list --diff` draws no mutant from the diff (every added line is a string literal in a set or a self-test tuple), so the added admit is mutated by hand through a spec, `--in-place` (in the default `git archive` copy the self-test exits 1 on the unedited tree, `UNMEASURED`, so the copy measures nothing):

    python3 tools/audit/seat/mutant_run.py --in-place --probe --diff 0718b3c629...HEAD --spec mutants.json --cmd 'python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --self-test'
    PROOF admit-v720-deleted: killed by dev/audit/rounds/round6/D11/fix/codeowners_gap.py, which the diff changed; green on the head and on an inert edit
    PROOF admit-v720-one-off: killed by dev/audit/rounds/round6/D11/fix/codeowners_gap.py, which the diff changed; green on the head and on an inert edit

`admit-v720-deleted` removes the `"actions/setup-node@8fccf151…"` entry; `admit-v720-one-off` changes its last character (`ce` -> `cf`). Both are killed by the self-test's new `setup-node at its v7.2.0 pin` null failing with `grader not pinned`, the reason the fix states. The driver also prints an advisory `rule C` line for each (the mutant edits no line the diff added): the `old` text of both spec mutants is the added line itself (`git diff 0718b3c629...HEAD` shows it as `+    "actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce",`), so the advisory misreads a whole-line `old`; no neighbour is pinned in its place.

Failing test first: with the null and probe added and the admit absent, `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --self-test` printed `FAIL NULL  setup-node at its v7.2.0 pin: grader not pinned` and `SELF-TEST: 59 probe(s), 20 null(s), 1 wrong`, rc=1; with the admit, `0 wrong`, rc=0.

## Null control

On the unmodified tree (`origin/main` 0718b3c629): `--check` rc=0 with `RESULT uncovered_files=0 count`, `--self-test` `58 probe(s), 19 null(s), 0 wrong`. On the local merge of that `main` with #4140's head (`git merge-tree --write-tree origin/main 6c4cf5f0`, committed as 42682488f5 and checked out in a worktree): `--check` rc=1, `RESULT uncovered_files=21 count`, `RESULT pinned_by_base_restore=147 count` (168 on `main`). That is the red this fixes, read at the base; the head's reading below is 0. The new probe (`setup-node one character off its v7.2.0 pin`) is the admit's own null: a revision one character off the admitted one still reads unpinned, so the entry admits exactly one revision.

## Figures

- Grader on the head: `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check` rc=0, `RESULT uncovered_files=0 count`; `--self-test` `SELF-TEST: 59 probe(s), 20 null(s), 0 wrong`, rc=0 (base `58 probe(s), 19 null(s), 0 wrong`: +1 probe, +1 null, the two this diff adds).
- Grader on the head merged with #4140: `git merge-tree --write-tree HEAD 6c4cf5f0` (no conflict), committed and checked out in a worktree; `--check` rc=0, `RESULT uncovered_files=0 count`; `--self-test` `59 probe(s), 20 null(s), 0 wrong`. At the base the same merge read `uncovered_files=21` rc=1 (Null control), so this p1 is sufficient for that red of #4140.
- setup-node revision in #4140's workflows: `grep -c 8fccf151 .github/workflows/*.yml` at that merge reads governance.yml 5, pages.yml 1, pr-contract.yml 1, tests.yml 5; `grep -c 949feb24` reads 0 in each.
- Scope: `python3 tests/closure.py select --diff 0718b3c629` prints `MODE: SCOPED -- 2 script(s) run, 38 scoped out`, running `tests/entities.py` and `tests/harness_headers.py`: `ALL 2896 ENTITY CHECKS PASSED` rc=0, `ALL 112 HARNESS HEADER CHECKS PASSED` rc=0.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
