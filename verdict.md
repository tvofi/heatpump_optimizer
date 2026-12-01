Fix review: merge 27ecd8d1e73518ba72062569b859ebb45068cf15

bus-nonce: c72d0d7a995639606b9e8e468d58633a

Round: 1 (first review of #3978; review packet scope full, no --reviewed-head).

## Evidence

- RESULT head: measured 27ecd8d1e73518ba72062569b859ebb45068cf15, the PR's live head (`pulls/3978` .head.sha), merge base d507c2ac6a with origin/main (`ev/HEAD.txt`, `ev/pr_body.txt`).
- RESULT merge: `git merge-tree --write-tree origin/main <head>` exits 0; stderr `LEDGER-MERGE: resolved tests/closures.json` (`ev/merge_tree.stderr`).
- RESULT scope: three-dot diff touches no file under `custom_components/`, no `VERSION`, manifest or `RELEASE_NOTES.md`, no `tests/golden/` fixture or claim file; tests-only (guard_pins.py, 44 ledger rows, spec + run.sh, scopes.json s8->s10 move of `tests/g*`, closures.json inert_reads + one timing).
- RESULT mutation proof (step 1), the body's own driver at this head in a detached worktree: `bash dev/audit/rounds/round11/D3/pins-sysid/run.sh` -> `SURVIVED NULL`, then `KILLED` for all 62 entries, rc 0; worktree clean afterwards (`ev/run_sh_head.log`).
- RESULT finder's patches (step 2): every one of the 56 wave keys' spec entries changes exactly one line, and that line pair equals the `patch` field of its verdict in `dev/audit/rounds/round11/D3/wave-judge/JUDGE.json` at a826f55f8c: 56 OK, 0 mismatch (`ev/spec_vs_judge_patch.txt`, reviewer's own comparison script). The judge's probe scripts themselves were not re-run by this seat; the kill is measured with the judge's patch text through the pins, which is the claim this tests-only group makes.
- RESULT null control (step 3): `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at the head `ALL 322 GUARD PIN CHECKS PASSED`, 61 `R11-D3-PINS-sysid` check lines (`ev/guard_pins_head.log`); at merge base d507c2ac6a `ALL 261 GUARD PIN CHECKS PASSED`. Delta 61 = the body's 56 key checks + 5 sibling checks.
- RESULT reviewer's own mutants (step 6), off the spec, in a git-archive copy of the head (`ev/reviewer_mutants.log`): `FAST_MODE_SETTLE_TAUS = 3.0 -> 3.5` killed (4467ecd1 pin); `_slab_outcome` clip lower 0.0 -> -0.1 killed (80cb9a81); `identify` clip lower 0.0 -> -0.1 killed (6cfdb101, d2032309); NULL rc 0. `_slab_outcome` clip upper 2.0 -> 2.5 survives and is equivalent: `_slab_refusal` (sysid.py:899) returns before the clip for any gains above 2.0.
- RESULT class (step 6): the group's roster findings (R11-D3-PINS-sysid on handoff/audit-r11-roster) are 62 keys; spec names minus roster = the 6 sibling entries; roster minus spec = exactly the six `## Forward-carry` keys in `conditions_met`/`step`, which the group brief's after-edge (R11-SEAM-learners, #3933 open) defers. No unenumerated seam.
- RESULT ledger (step 14): 44 rows added; `mutation_table.py --normalize` on a git-archive copy of the head prints `NORMALIZED ... 7145 disposition(s), 0 retired key(s)` and leaves the tree byte-identical (0 changed paths). The rows are earned by kills the spec run reproduces; no budget file moves.
- RESULT test doubles: `np.linalg.solve`, `_held_state`, `_declared_night_halfwidth` and `_lm_solve` replacements are each restored in `finally`; `_sidC_forced` raises if `identify` never reaches the solve, and every part's wrapper reads an exception as a failed pin (fails closed).
- RESULT CI: `merge_train.py classify 27ecd8d1e73518ba72062569b859ebb45068cf15 --pr 3978` exit 0: `GREEN 27ecd8d1e73518ba72062569b859ebb45068cf15 pending: none red: none` (`ev/classify.log`, `ev/classify.out`); the earlier `gate` failure in the packet digest was a pending aggregate, re-evaluated green. No owed red at this head, so no `## Red checks` answer is owed. Head re-read after classify: unchanged.
- Stale figure: the body's `## Null control` quotes `ALL 216` at the head and `155` at the merge base, measured on an earlier base; at this head they read 322 and 261, the same delta of 61. Carry: dismissed: evidence, not a finding

## Notes

- Note: figure-stale: body guard_pins totals (216/155) predate the main merges; this head reads 322/261 with the same 61-check delta. Carry: dismissed: the counts the claim rests on (61 added, 62 killed) re-derive at this head
- Note: carry-route: the six deferred keys are routed `dismissed:` to the group's own roster findings rather than an own-group `Carry:`; the group brief's after-edge ("pins are derived after it lands") is the plan's sequencing, and the six stay listed in the group's `findings` with #3921 open. Carry: dismissed: the roster group R11-D3-PINS-sysid already holds the six with its after-edge on R11-SEAM-learners
