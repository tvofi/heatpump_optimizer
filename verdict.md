Fix review: blocked 65aade9c109e0a306913861dad0a84328f82f746 mutation-survivors: tests/mutation_table.py pin-refusal and scope mutants survive; mutant_run.py pin_parents and changed_ge survive; probe certifies a NameError kill as PROOF

bus-nonce: rev4034-1796249226
pending-ci: gate

Round 1 (first review, full scope). Measured from a detached worktree at 65aade9c109e0a306913861dad0a84328f82f746, merge base 7c9ffb609d.

## Block

1. `tests/mutation_table.py` (the `--pin-killed` change): the refusal the body claims ("refuses to write pins when HEAD moved") is pinned only by source-text order, so the refusal itself can be removed with both new entities checks green. Reviewer harness `ev/mt_checks.py` reproduces the two added `tests/entities.py` checks verbatim (entities.py records 2481 s, so it was not run whole); `ev/mt_mutants.py` → `ev/mt_mutants.out`:
   - `if moved:` → `if False:` SURVIVED (pins written although HEAD moved).
   - `return 2` after `PIN KILLED REFUSED` → `pass` SURVIVED (prints the refusal, then writes the pins anyway).
   - `closure.select(...)["run"]` → `["skip"]` SURVIVED (pin drivers become the gate's skipped set: the inverse of the claim).
   - The two mutants the body names (`head_moved` → `return None`; the `allow` intersection → `pass`) are KILLED, as claimed.
   Owed: a behavioural check that drives the pin branch with a moved HEAD and asserts rc 2 and an unwritten budget file, and one that asserts the pin drivers equal the scoped selection's `run` set.
2. `tools/audit/seat/mutant_run.py`: reviewer spec `ev/spec_mutant_run.json` (15 mutants) against `mutant_run.py --self-test`, `ev/spec_mutant_run.out`: 13 KILLED, 2 SURVIVED, neither listed under `## Unpinned sites`:
   - `pin_parents`: `pin_only`'s `len(parents.split()) != 1 or` deleted SURVIVED. The body claims "single-parent"; a bot-authored merge commit with the pin subject would read PIN-ONLY and no check notices.
   - `changed_ge`: `changed_lines`'s `len(added) == len(removed)` → `>=` SURVIVED. The body claims LINE_REVERT is drawn only on 1:1 hunks; an n-to-(n+k) hunk then zips into revert mutants and no fixture has such a hunk.
3. Class open on HAND-OWED: the RCA shape is "a revert that dies of a name the head removed, a kill any test makes", but `gone_names` reads only `module.attr`. A bare local or parameter the head renamed is not seen. Demonstrated on this PR's own diff: `mutant_run.py:467 LINE_REVERT` restores `rc = ws.apply(..., argv, timeout)` inside `run_spec(spec, argv, ws, bound)`, where `timeout` is defined nowhere at the head (`ev/names_467.txt`). `--probe --mutant 'tools/audit/seat/mutant_run.py:467 LINE_REVERT' --cmd 'python3 -I tools/audit/seat/mutant_run.py --self-test'` prints `PROOF`, rc 0 (`ev/probe_467.out`): the instrument certifies a NameError kill as a proof, which is the vacuous shape the PR exists to refuse. Owed: either extend HAND-OWED to bare names unbound at the reverted line's scope in the head (and pin it), or disposition the seam in the body with a rule.

## Evidence

- RESULT: `python3 -I tools/audit/seat/mutant_run.py --self-test` at the head: `123 checks, 0 failed`, 0 skipped, 36 s (`ev/selftest.out`), matching the body.
- RESULT: reviewer mutants KILLED: rank_const, gone_off, ruleA_off, ruleB_inert_off, ruleB_head_off, bound_ignores_rec, pin_author, pin_paths, comment_skip_off, null_red_is_ok, handowed_not_counted, baseline_floor, probe_rng_guard (NULL SURVIVED first).
- RESULT: `mutant_run.py --diff 7c9ffb609d...HEAD --list` on the PR's own diff: 377 lines, 22 LINE_REVERT, first lines LINE_REVERT (`ev/list_own_diff.txt`); the changed-first order holds.
- Figures re-derived with the body's enumerator after the docstring's fetch (`ev/block_share.out`): long window 666 verdicts, 228 blocks, 60 mutation-class (26.3%), n=59, median 243.2 min, 1 none yet; body says 665 verdicts. Short window 120 verdicts, 34 blocks, 4 (11.8%), median 201.6 min; body says 119. Blocks and shares match; the verdict count differs by one (a verdict commit landed on the refs after the fixer's fetch with an in-window commit time). `--prefix refs/nothing/` prints the refusal, rc 2, as the null control claims.
- CI cancellations: runs 46378130860 and 46277552960 each show `tests / mutation` cancelled after 160.3 min (`ev/ci_cancelled.out`), as the body states. `--budget-minutes` exists in `tests/mutation_table.py`'s argparser at the head.
- `git merge-tree --write-tree origin/main 65aade9c109e0a306913861dad0a84328f82f746`: exit 0, no conflict.
- VERSION, manifest version and RELEASE_NOTES heading untouched (not in the three-dot diff). No golden or claim file in the diff.
- Roles current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` empty.
- Red checks: `tests / nightly-status` failure is not in `merge_train.py owed-reds`, so it is owed no answer.
- CI at the head: `merge_train.py classify` printed `WAIT ... pending: gate red: none` throughout this review (`ev/classify.log`); the block rests on code and tests, not CI.
- Reviewer-built instruments (disclosed as the reviewer's, not the finder's): `ev/mt_checks.py`, `ev/mt_mutants.py`, `ev/spec_mutant_run.json`.
