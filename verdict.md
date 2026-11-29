Fix review: blocked 12c87ed6ff66a5a4d594553320756d553c04a1e2 mutation-vacuous: FULL path swallows the exit status, scoped path swallows the exit status, CLI ignores HPO_CASE_SEED, CLI --sample runs whole

bus-nonce: a90c95c979dea1b0aed06704d9fbf304

This is round 3 of #3956: verdicts e3365bbbe4 (8a72d142a4) and 84fccb2f55 (362356a680) came before it. I reviewed head 12c87ed6ff66a5a4d594553320756d553c04a1e2. The review covers its delta from 8a72d142a4 (8ab9044f0e plus a merge commit), because `review_carry.py 8a72d142a4 12c87ed6ff` prints FRESH-REVIEW. Base 1059c04a8b. From the fourth round, a re-cut is owed.

## Block

**1. Mutation proof: `sampled()` can drop the script's exit status, and nothing fails.** The delta claims to drive `sampled()` end to end. Its new `_sampled_rows` assert `r.returncode == 0`, but only over a fixture that passes. No row runs a failing script through `sampled()`. I ran my own driver (`ev/rev_mutants.py`, output in `ev/rev_mutants.txt`) against `tests/case_select.py --self-test` at this head. Survivors:

- `FULL path swallows the exit status`: `return run(script, None, note=p["reason"])` becomes `run(...); return 0`. Self-test PASSED (56).
- `scoped path swallows the exit status`: `return run(script, set(p["rules"]), note=note)` becomes `run(...); return 0`. Self-test PASSED (56).
- `CLI ignores HPO_CASE_SEED`: `seed = opt("--seed", os.environ.get(SEED_ENV))` becomes `opt("--seed", None)`. Self-test PASSED.
- `CLI --sample runs whole`: `return sampled(argv[1], seed, base, files)` becomes `return run(argv[1], None)`. Self-test PASSED.

Effect of the first two: on every pull request, run.sh sends tests/features.py and tests/entities.py through `case_select.py run --sample`. If either script has a failing check, the job would exit 0 and CI would go green over a red. `ev/exit_status_demo.txt` shows it through the real CLI. A script that exits 1 gives rc=1 at the head and rc=0 under the FULL-path mutant, and the self-test stays green under that mutant. Neither entities.py's `_csel_keys`/`_csel_routes` pins nor any other check in the tree reads this status: `git grep -- --sample` finds no other caller in tests/.

The two CLI survivors fail safe: every span still runs, so only the saving is lost. I judge them not blocking on their own, and list them because my driver reports them. Carry: dismissed: settled within this PR by the CLI row named under What would settle it

What would settle it: a `_sampled_rows` case over a fixture with one failing span, run on both the FULL path (no seed) and the scoped path (that span in the plan), asserting a non-zero returncode. Also a row that runs the CLI `run <script> --sample` with `HPO_CASE_SEED` set and no `--seed`, and asserts a `CASES: SCOPED` line.

**2. The head is red on a required check this delta caused.** `tests / fast (3.14)` shard 3/4 (job 141279078171) fails on `tests/doc_claims.py`'s comment ratchet: `REFUSE tests/entities.py: long units 406 -> 407; new: "Driven on run.sh's own functions under a pull request and a scoped ..."`. That sentence is in the new `_csel_keys` docstring. I reproduced it locally: `python3 tests/comment_ratchet.py` at the head prints `comment_ratchet: FAIL`, rc=1 (`ev/comment_ratchet.txt`, `ev/fast3-doc_claims-red.txt`). A head that is red takes no merge verdict (C8).

## Red checks

- `tests / fast (3.14)` (owed-reds set, `ev/owed-reds.txt`) is red at 12c87ed6ff. It is the same class as the 362356a680 red the body answers. The body does not answer this one: root-cause-detectable. `python3 tests/comment_ratchet.py` is the cheaper detector and runs in seconds. It existed and it was not run on the delta before the handoff, which is the second time on this PR.
- `tests / nightly-status` reads failure, but it is not in owed-reds, so it is neither answered nor a block. `gate` reads failure in the check list, while `merge_train.py classify` printed `WAIT 12c87ed6ff66a5a4d594553320756d553c04a1e2 pending: gate red: none` on every run from 09:01 to 09:07 UTC (`ev/classify.txt`). I stopped waiting once the block was established, because the block does not turn on CI.

## Evidence

- RESULT setup: `cloud-setup.sh --check` OK. `role_pack.py render fix-review` rc 0. `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty, so the contract is current. The review packet's Refusals were none.
- RESULT prior findings: verdict e3365bbbe4's six survivors (unit_of dropped, sampled FULL runs nothing, sampled scoped runs no span, no-spans arm, argc test, scope_script skip) are all killed at this head. `ci3885_sampling.py mutants` printed `MUTANTS: 19 of 19 killed` (`ev/mutants.txt`). `routes` printed `ROUTES at the tree: PASS (2)` and `ROUTE MUTANTS: 3 of 3 killed` (`ev/routes.txt`). Both match the body. This is the fixer's harness, committed in this PR, and I disclose it as the builder's, not a finder's.
- RESULT self-test: `python3 tests/case_select.py --self-test` printed `CASE-SELECT SELF-TEST: PASSED (56 checks)` (`ev/selftest.txt`), matching the body.
- RESULT reviewer mutants killed: `scoped path runs every span`, `scoped path drops one span` and `sampled ignores fraction` are each killed by the new `sampled:` rows (`ev/rev_mutants.txt`). So the rows check the span set in both directions, but not the exit status.
- RESULT merge: `git merge-tree --write-tree origin/main 12c87ed6ff` exited 0 (`ev/merge-tree.txt`). Its stderr has `LEDGER-MERGE: resolved tests/closures.json`, so there is no conflict.
- RESULT version: VERSION, the manifest and RELEASE_NOTES.md are untouched in the three-dot diff. No claim file or golden fixture moves.
- Finder's harness: none is named, because this is an owner-ruled CI item (#3885 item 2).
- Figures not re-derived: the census line (`census 30 --ref origin/main`), and the 612.6 / 588.2 / 619.6 s wall times. The delta moves no line `plan` executes, and the block does not turn on them. `ALL 2803 ENTITY CHECKS PASSED` was not re-run in full. CI's shard 1/4, which runs entities.py, is green.
- Forward-carry: the body's three items route to `dev/programme/carries/carry-3885.json` (#3885), unchanged since round 2. carry_audit at the head: 3 routed, 0 unrouted.
- Policy: the body flags the tests.yml `HPO_CASE_SEED` line as a gate-file and policy change that the owner must approve before merging. That approval is not this seat's to give.

## Findings

none beyond the Block, which this PR settles.

## Friction

none
