Part 2 of R11-CARRY-FIXER-CONTRACT (plan revision 7): carries 124 (designer.md, item cf9d2161), 153 (fixer.md, item 6157844a) and 157 (`tools/audit/seat/mutant_run.py`, item 5505fa43). Part 1 merged as pull request 4004 (merge fe561d0597) and is not re-dispatched.

The brief's carries, 0-based: Carry 0, Carry 1, Carry 2, Carry 3 and Carry 4 are implemented by part 1 (fe561d0597, each marked so in the brief) and are not rebuilt here; Carry 5 is roster carry 124, Carry 6 is roster carry 153 and Carry 7 is roster carry 157, answered below.

**Policy.** `dev/governance/roles/fixer.md` and `dev/governance/roles/designer.md` are policy: this merges on the owner's approving review or under a mandate in force scoped to it.

**Carry 157, the defect.** `run_cmd` sets `PYTHONDONTWRITEBYTECODE=1`, which a command run as `python3 -I` ignores, so each import of a mutated file is cached in `__pycache__`; a `.pyc` is validated on its source's size and whole-second mtime, so an equal-size mutant (or a restore) written inside that second ran the previous run's code. `Workspace.apply` now deletes the target's `.pyc` after writing the mutant and after restoring it, and the signal handler deletes every target's `.pyc` before the in-place guard restores, the three places a mutated file's bytes change. The alternative of adding `-B` to the command was not taken: it binds every caller to a flag, and the overlay the plan put in fixer briefs is exactly that per-caller patch; a `.pyc` dropped by the driver holds for any interpreter and flag set. The overlay (a `python3 -I` mutation command adds `-B`) is no longer needed once this merges.

**Carry 124.** designer.md step 5 now has a function the note reuses or calls anew traced to its tail (every state it reads) and the class checks over its seam (`bugclasses.json`) run on that call. Paid inside the cap: the owner-reported example list (motivation only) and step 7's sentence on "Notes for the fixer", whose rule `design-review.md` states in full (its "Notes for the fixer are findings" paragraph), cut to a pointer.

**Carry 153.** fixer.md step 17 now says a test or acceptance ordering two solves' scores holds by construction only on a convex solve, and is measured before building elsewhere. Paid by step 1's sentence on the manifest key, which `prepr.sh`'s stamp-paths step enforces (its comment at `stamp_paths`) and `CLAUDE.md` rule 4 states.

## Head

0bc8ad6a82d382f9b61d1b71457f169b6577ea01, merge base 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc (origin/main at 2026-12-02).

## Mutation proof

Each `_drop_bytecode` call deleted in turn, `python3 -I tools/audit/seat/mutant_run.py --self-test`:

- the call after writing the mutant: `FAIL spec: under python3 -I each equal-size mutant, and each file it restores, runs its own code, not the last run's cached bytecode` (85 checks, 1 failed);
- the call after restoring: the same check FAILs (85 checks, 1 failed): its `lib_equiv` mutant runs `twin.py` restored and read `a_off`'s bytecode;
- the loop in the signal handler: `FAIL SIGTERM mid-mutant (--in-place): the restored file runs as itself, not as the mutant's cached bytecode` (85 checks, 1 failed).

The diff's own mutants: `prepr.sh` with `MUTANT_CMD="python3 -I tools/audit/seat/mutant_run.py --self-test"` over the mutants `mutant_run.py --diff 95e30c6d40...HEAD --list` prints (under the 40 cap; no added production line holds a comparison). Every mutant of an added production line is KILLED; the seven SURVIVED are self-test lines, answered under `## Unpinned sites`. The one of them a check could pin (STMT_DEL of the in-place signal case's `drive` call, which passed on the previous case's `rc`) is now killed: that check also asserts the mutant's flag, and a spec mutant replacing the call with `pass` under `--cmd "python3 -I tools/audit/seat/mutant_run.py --self-test" --copy-tree` prints `KILLED drive_del`.

## Null control

The head's self-test with every drop call removed (the merge base's behaviour): 85 checks, 2 failed, the two checks above. The finder's harness at the merge base 95e30c6d40, a two-entry spec over `tools/audit/seat/finder_overlap.py` (`TWIN_FROM = 71\n` to `72`; `sys.path.insert(0, ...)` to `insert(1, ...)`) under `--cmd "python3 -I tools/audit/seat/finder_overlap.py --self-test --no-mutants" --copy-tree`: together `KILLED twin ids`, `KILLED path pos`; each alone `KILLED twin ids`, `SURVIVED path pos`. At the head together `KILLED twin ids`, `SURVIVED path pos`, matching the runs alone.

The two contract carries, quoted at the merge base: `git show 95e30c6d40:dev/governance/roles/designer.md | grep -c -i -E 'tail|reuse'` prints 0 (no step asks the designer to trace a reused function), and `git show 95e30c6d40:dev/governance/roles/fixer.md | grep -c -i convex` prints 0; neither carry is dismissed.

## Figures

- `python3 -I tools/audit/seat/mutant_run.py --self-test`: 85 checks, 0 failed at the head.
- `node tools/policy/policy_lint.mjs --budgets`: fixer.md 313 of 315 lines, 5215 of 5216 words; designer.md 59 of 60 lines, 871 of 878 words; no cap raised.
- `python3 tests/closure.py select --diff 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc`: `MODE: SCOPED`, one script, `tests/entities.py`, run green locally.

## Unpinned sites

All in `_self_test`, at a89f6e0026 line numbers; none is production code.

- `mutant_run.py:898` and `:931` STMT_DEL: the deleted statement is the `check(...)` call itself; a self-test cannot pin the removal of its own assertion, and the mutation proof above shows each check failing on the defect.
- `mutant_run.py:930` CONST_SWAP `capture_output=False`: equivalent; only the return code is read.
- `mutant_run.py:933` CONST_SWAP `ignore_errors=False`, `:934` CALL_DEL and CONST_SWAP of `flag.unlink`: cleanup of a directory and a flag that exist at that point; equivalent.
- `mutant_run.py:928` STMT_DEL: killed at the head (above).

## Approval

Awaiting the owner's approving review: `dev/governance/roles/fixer.md` and `dev/governance/roles/designer.md` are policy (merges on that review or under a mandate in force scoped to it).

## Red checks

`governance / policy-docs` is predicted red: `prepr.sh`'s machinery-ratchet step refuses `FAIL target nonproduction_merges 454 <= 430 + band 5`, and `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head origin/main` refuses the same line with this diff absent (rc 1), so the cause is main's merge mix past anchor b3831ff64eca, not this diff (re-measured at origin/main 5b5d86ff38: `453 <= 430 + band 5`, rc 1); pull request 4012's re-anchor clears it, and its owner is the orchestrator (pay by landing production work, an earned exemption, or the owner's raise; `ratchet-budgets.md`). Cheaper detector: this `prepr.sh` step already runs it locally in about 23 s, before any CI.

## Forward-carry

none

## Friction

none
