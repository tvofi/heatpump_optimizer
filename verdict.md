Fix review: merge a271572f84951fb7ac9b26fe3f6d67ac4916bd8f

bus-nonce: 427cee6c0e6b13aeeffa120cfea3daa9
pending-ci: gate

## Scope

This is round 1, a full review of head a271572f84951fb7ac9b26fe3f6d67ac4916bd8f in a detached worktree. The merge base is 69c36b44489d7f647ab64725fc361f0b33a6f4a2. Since that merge base, `git diff` over dev/governance/roles/ against origin/main is empty, so the contract is current.

## Evidence

- RESULT mutation (item 1): I reverted the production file to 2bccf085c1 and kept the head tests. tests/features_actuation.py then read 1 of 101 failed, on the check "an armed sweep's hold is the cycle's own ..." (probe ('armed', 'an open window'), fit 'an open window'). At the head it reads ALL 101 PASSED. ev/item1-mutants.txt, ev/head-features_actuation.txt
- RESULT mutation (item 1): I ran four hand mutants of `_may_start` and every one was killed:
  - `else experiment.held`: 2 failed.
  - `sweep_gated = ok`: 1 failed. The 03:00 probe arm kills it.
  - BOOLOP `and`->`or`: 2 failed.
  - Base revert: 1 failed.
  These match the body's counts. ev/item1-mutants.txt
- RESULT mutation (item 3): `bash dev/audit/rounds/round11/D3/pins-recut-sysid/run.sh` at the head printed SURVIVED NULL, then KILLED for 6e67f128730b3ecd, 20e001c48fb19330, 0baef4e86433b225, b3c0e51c511b2618, 9dd0547496b091b0 and 8840eb67a646cd97. There were no survivors. ev/mutant_run.txt
- RESULT pins: tests/guard_pins.py printed ALL 402 GUARD PIN CHECKS PASSED, with six `R11-RECUT-sysid` checks. ev/head-guard_pins.txt
- RESULT ledger: `mutation_table.py --list` read `pinned` at sysid.py 1501 CMP_BOUND/RETURN_DEL, 1910 CMP_BOUND (both bounds), 2098 GUARD_OFF, 2123 CLAMP_DROP, 2127 CLAMP_DROP and 2130 RETURN_DEL. The new site is at line 1598, not the 1599 the packet suggests: 1598 BOOLOP `pinned`. ev/ledger-list.txt
- Removing the start-time `self.held = None` is sound. Line 2100 reaches PHASE_SETTLING only when `_may_start` returns ok, and that requires `experiment.held is None` for every kind. The only stand_down caller (coordinator.py:10808) returns before step is called, so a cycle's own hold is not cleared within that cycle. The `held` writers are sysid.py:1599, 1828 (arm) and 1890 (stand_down).
- Class enumeration: the set of kinds is KIND_FIT, KIND_PROBE and KIND_SWEEP (sysid.py:102, 103, 115). The one predicate covers all three, and the check drives all three. I found no unenumerated seam.
- Structure: class_excess_loc and module_excess_loc each moved -1. The cause is the deleted redundant clear plus the collapsed `_may_start` branch, a real line removal. `tests/structure.py` at the head prints STRUCTURE RATCHET PASSED. ev/structure.txt
- Architecture: `score.py --diff 2bccf085c1` printed `Architecture score: dS +0.0000 NULL`. ev/archscore.txt
- Gate scope: `closure.py select --diff <merge-base>` printed `MODE: SCOPED -- 27 script(s) run, 11 scoped out.`. ev/closure-select.txt
- Item 2 figure, re-derived at the head rather than the base: m2_sysid_plant.py printed cells=57, biased_admitted=3 and biased_admitted_first_order=0. With `--perturb` it printed biased_admitted=0, so the harness moves under its own perturbation. The diff does not touch the plant-fit path. I did not re-run at 2bccf085c1 itself. ev/m2-head.txt, ev/m2-head-perturb.txt
- I could not re-derive the item 3 relocation enumerator (`d3_fnstate.py` at e8aefbb452), because that file is out-of-tree. Each spec entry's `old` text matches the head, and mutant_run applied all six.
- VERSION, manifest.json, RELEASE_NOTES.md and both claim files are untouched by the three-dot diff.
- `git merge-tree --write-tree origin/main a271572f` returned rc=0, so the head merges cleanly. ev/merge-tree.txt
- The body's Head section names a271572f84951fb7ac9b26fe3f6d67ac4916bd8f, the head I measured.
- RESULT claims: `env_drift.py --all` printed NO UNCLAIMED DRIFT for 56 scenarios checked against origin/main, and NO STALE FIXTURE for 56 committed fixtures. It exited rc=0, and the diff writes no claim. ev/env_drift.txt
- CI at the head: classify read `WAIT a271572f84951fb7ac9b26fe3f6d67ac4916bd8f pending: gate red: none` from 14:34 to 15:04 UTC. ev/classify.txt, ev/check-runs.txt
- Owed-reds at the head: `gate` and `tests / mutation`. `tests / nightly-status` is red too, but it is not in the owed set (ev/owed-reds.txt), so it is unowed.

## Red checks

- `tests / mutation` (job 144325282384) printed `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 1 not started for --budget-minutes`. The one changed-scope mutant, sysid.py:1598 BOOLOP, was `NOT RUN ... it would have overrun --budget-minutes`. The tests/env_drift.py driver's baseline alone took 441 s. Log: ev/mutation-job.log (tail lines 14859-14915). I drove that mutant myself (`and`->`or`), and it was killed by tests/features_actuation.py with 2 of 101 failed. ev/item1-mutants.txt

## Findings

- Note: root-cause-unanswered: tests / mutation. The PR body's `## Red checks` reads "none", but the head's mutation lane is red on a budget refusal, and the body names no cheaper detector. `ci_predict.py --apply-inert` predicted no red. The mutant itself is killed: the ledger row `_may_start.BOOLOP.42bafd80` was written via `--anchor`, and I reproduced the kill. This is paperwork under C5, not a block; the relay refuses this verdict while the head is red. Carry: dismissed: a C5 note resolved at merge; the lane's budget refusal measured no mutant, and the mutant's kill is reproduced in ev/item1-mutants.txt
