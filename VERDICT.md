Fix review: merge 2e485eb0beb53e5c41194a1a00322229271b94c4

bus-nonce: 71042c007948a615d00ac371b85fdd1f

## Scope

First round, full review (no earlier reviewed head). At this head the PR changes no production code. It adds the census harness `dev/audit/harnesses/r11_dhw_seeds_sweep.py`, gives that harness its `tests/closures.json` entry, and adds the delivery row `dev/programme/delivery/4174.md`. D0-s1-01 stays open and is carried to R11-D0-SOLVER-BASINS.

## Evidence

- Head re-read over REST just before this verdict: `2e485eb0beb53e5c41194a1a00322229271b94c4` (ev/head_reread.txt). The merge base is `c9ec8f16b572d8ba983ef8753a3cfea38d0cf562`, the base the body names.
- The three-dot diff covers 3 files and 145 insertions. `git diff --quiet <mb> <head> -- custom_components www tests/features.py tests/optimality.py tests/stress.py tests/stress_budgets.json tests/structure_budgets.json tests/golden VERSION RELEASE_NOTES.md` printed IDENTICAL. VERSION, the manifest and the notes are untouched (step 5).
- Role drift check: `git diff <mb>...origin/main -- dev/governance/roles/` is empty, so the role contract used here is current.
- Mutation proof (step 1): no production line was added, so there is no mutant to draw. vacuous_probe printed `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- D12 matrix: not reached, because nothing under `custom_components/` or `www/` changed.
- Merge with main: `git merge-tree --write-tree origin/main <head>` exited 0. stderr printed `LEDGER-MERGE: resolved tests/closures.json` and there was no conflict (ev/merge_tree.txt).
- CI: `merge_train.py classify <head> --pr 4174` printed `GREEN 2e485eb0beb53e5c41194a1a00322229271b94c4 pending: none red: none` with rc=0 (ev/classify1.txt). The packet's red, `tests / nightly-status`, grades main and is not in the `owed-reds` set (ev/owed_reds.txt), so it is neither answered nor a block.
- I re-took the body's figures at this head (ev/figures.txt):
  - closure select printed `MODE: SCOPED -- 2 script(s) run, 38 scoped out.`
  - doc_claims printed `ALL 461 checks PASSED`.
  - entities printed `ALL 2926 ENTITY CHECKS PASSED`, so the new harness is classified.
  - structure printed `STRUCTURE RATCHET PASSED`.
  - harness_headers printed `ALL 112 HARNESS HEADER CHECKS PASSED`.
  - All of these match the body.
- Null control figure: `cloud-setup.sh --kernels ... features_block.py ... "# --- #1 null control ..."` printed `ok   a flat fee moves no energy INTO either half of the day — the null control` on SkylakeX, Haswell, Sandybridge and Nehalem. Each kernel then stopped with `NameError: name '_Coord'`, exactly as the body discloses (ev/nullcontrol_kernels.txt).
- Claims (step 4): `env_drift.py --all` exits 1 with `RECORD PR CLAIMS: three-dot touches neither card nor solver fixtures, so both claim lists must be empty.` The same line and rc=1 appear at the merge base (ev/env_drift_base.txt against ev/env_drift_head.txt). The claim files are byte-identical to the merge base, and main's `card_claimed_drift.txt` carries entries, so these are inherited claims from main and not this PR's. CI's claims lane is green.
- Harness check (step 9): the harness is committed and is the fixer's instrument, not the finder's.
  - `cells` mode counted 64 DHW cells, matching the docstring (ev/cellcount.txt).
  - One finder cell ran: `ROW optimizer.py/winter_typical/twozone-dhw-24h ncand0=5 f0=88.534453 gap0=1.042970 obj=88.534453 cpu=2.3` (ev/harness_cell.txt).
  - `fixtures away_setback` printed `OBJ away_setback 90.746806`.
  - `cmp` of a run against itself (null) gave `obj_same=1, obj_down=0, obj_up=0` (ev/harness_cmp_null.txt).
  - The script writes nothing.
- `tests/optimality.py` at this head printed `ALL 85 OPTIMALITY CHECKS PASSED` (ev/optimality.txt).
- Figures I did not re-derive (step 8):
  - The carry's finder-cell gaps (+0.758088 and +0.230915) and `2 of 93 OPTIMALITY CHECKS FAILED` come from a D0-s1-01 section at 6d04ae288f, which is not in this head.
  - The harness's gap0 uses a different definition: against race.py's recorded best. It reads +1.042970 on the twozone-dhw-24h cell.
  - The docstring's "equal at main 0718b3c629 to every printed digit" was not re-run.
  - The flat-fee objectives (91.208254, 109.396637, 109.328011) come from the B seed set and are not in this tree.
  - All of these are carry figures. None of them is a claim this head makes about its own diff.
- Metric movement (step 14): the only instrument that moves is `tests/closures.json`, by one entry for the new tracked file. entities.py requires that entry, so the movement is earned by the file. No budget, golden, claim or ledger moves.
- Forward-carry (step 10): the body carries D0-s1-01 to R11-D0-SOLVER-BASINS and states its precondition: a sixth start costs about 2x per replay solve, so it needs a cheaper descent or a ruled raise first. carry_audit routes all 4 body items.
- RESULT verdict=merge production_lines=0 vacuous_rules=0 merge_tree_rc=0 classify=GREEN

## Findings

- Out of scope: `tools/audit/seat/features_block.py` cannot run the whole `# --- #1 null control and directional shift at the solver` block of `tests/features.py`. Under the body's prelude it stops at `NameError: name '_Coord'` on all four kernels. The figure it prints (the null control) comes before the error, and CI's `tests / fast` runs the full block green. Carry: dismissed: instrument limitation disclosed in the PR body; the measured line precedes the error and the full block is covered by tests / fast

## Notes

- Note: inherited-claims: `env_drift.py --all` reads RECORD PR CLAIMS at both the merge base and this head, because the claim lists come from main. This PR does not touch either claim file.
