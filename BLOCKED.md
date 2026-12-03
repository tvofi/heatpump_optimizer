Question: the five unstarted sites cannot start inside `tests / mutation`'s `--budget-minutes 120` at any head of this pull request, because `drive_pool` charges each site its whole serial sweep plus the EXCLUSIVE tail at admission. Re-running the lane, pinning the sites, or narrowing the diff does not change that charge. Does this group carry the `drive_pool` admission fix, or does it go to an instrument group (R11-INSTR-mutation-proof's owner, whose #4034 added the budget), with this pull request waiting on it?

Head measured: 887e574133e4d53f24e42fbf95b7eb3ef7fadc9f (PR #4014), origin/main 9efc23202f2172208c822244580df78b2944b06b, 2026-12-03T10:09Z.
`git merge-tree --write-tree origin/main 887e574133` exits 0 (no conflict), so nothing was merged.

## Measurement

`evidence/admit_sim.py` imports the tree's own `mutation_table` and calls `drive_pool`. It uses the five sites' real driver sets (`drivers_for` over `tests/closures.json` and `DEFAULT_SCRIPTS`), the lane's cost dict (`budget_seconds`: recorded seconds, EXCLUSIVE x3 for the deferred driver), `--jobs 3`, a fake clock with 232 s already spent (the env_drift baseline in job 144117671707), and a drive that kills on the first driver. The output at the head is in `evidence/admit_sim_head.txt`:

    per-site shared sweep 5804 s, reserved EXCLUSIVE tail 5283 s, budget 7200 s, spent 232 s
    lane: SKIP-BUDGET, SKIP-BUDGET, SKIP-BUDGET, SKIP-BUDGET, SKIP-BUDGET
    tail-free: killed by ... (all five)
    no-deadline: killed by ... (all five)

The `lane` arm reproduces CI's `5 not started for --budget-minutes` with no runner variance. Each site is charged 5804 + 5283 = 11087 s, which is more than the whole 7200 s budget even at clock 0. Of the 5283 s tail, `tests/stress.py` is 3 x 1579.2 s and `tests/harness_headers.py` is 3 x 181.7 s. The null control is the `tail-free` arm, the same call with EXCLUSIVE costs zeroed at admission: all five sites are admitted. So the up-front tail reservation is what refuses. The verdict's hand-run (verdict/4014, `evidence/unstarted_sites.txt`) shows a shared driver kills each site (tests/features_inputs.py or tests/guard_pins.py), so none of them would ever reach the tail.

Cause: `drive_pool` (tests/mutation_table.py) still reserves the EXCLUSIVE tail at admission. `drive_pin_pool` stopped doing that under R9-CI-1, because doing so "refused #2025's first anchor before a single run". The PR lane got its deadline from e24f6a255b (#4034, `--budget-minutes 120` in tests.yml). The defect is not specific to this diff. At origin/main, tests/stress.py's closure already contains optimizer.py, so any pull request whose only drawn sites are in optimizer.py carries the same 3 x 1579 s tail. This diff adds heat_energy.py to stress.py's measured closure, and that is a real import.

## Routes refused, and why

- Re-running the lane at this head (the verdict's suggested clear) refuses again: the charge exceeds the budget whatever the clock reads.
- A `killed_by` pin does not change admission. `order_pool_drivers` only moves the pinned killer to the front, and `need` in `drive_pool` still sums every queued driver. `sampled_pool`'s `costly_pin` passes over only sites pinned to drivers over 900 s, and neither killer is one.
- Narrowing the run means changing the lane: the tests.yml invocation, or `drive_pool` admission to match `drive_pin_pool`'s (shared work only, the tail admitted when a survivor reaches it, SKIP-BUDGET-TAIL otherwise). That is a gate-instrument change outside this seam group, and this pull request's merge commit would grade itself with it. So I have not made it without a ruling.
- Adding a cheaply-driven mutable line so the run reads "partial", or removing the heat_energy.py and optimizer.py lines the recount needs, would game the metric (fixer.md step 17). Refused.

## Draft `## Red checks` line

- `tests / mutation` (owed): `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 5 not started for --budget-minutes` (job 144117671707). This is not a survivor: every site is killed by a shared driver (verdict/4014 `evidence/unstarted_sites.txt`). The lane cannot admit any of them because `drive_pool` charges 11087 s per site (5804 s shared plus a reserved 5283 s EXCLUSIVE tail) against 7200 s (`evidence/admit_sim.py`; null control: the tail-free arm admits all five). Cheaper detector: `admit_sim.py`'s arithmetic, under a second locally. It belongs in the instrument's own admission self-test, not in this group. Carry: pending orchestrator ruling on the Question above.
