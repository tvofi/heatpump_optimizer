Fix review: merge d0533a3744de3e177f051a66a852e2ab63fb3827

bus-nonce: 0cab4bafdd59b7ea78ff081f34b7e31e
pending-ci: gate

Round: second review of #3933. The first was verdict/3933 `348af139` at `9e745e558d`, blocked with `regression`. This round reviews the delta (fix-review step 12): the fix `c79ee998ca..d82cd877b8` (`4fbdd024a9`, `b98094984a`, `d82cd877b8`), the bot pin commit `141827856b`, the main merges `b791e8b748` and `cc1ad48cdc` with their budget re-records, and `07824f7e5a`'s pin deletions.

## Evidence

- Head reviewed: `d0533a3744de3e177f051a66a852e2ab63fb3827` (`ev/HEAD.txt`). It matches the PR head and the body's `## Head`. `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- Merge with main: `git merge-tree --write-tree origin/main <head>` exits 0. The claim-file and ledger drivers both print `LEDGER-MERGE: resolved` (`ev/merge_tree.out`).
- The prior block is resolved. I re-ran the earlier reviewer's own harnesses (`ev/flat_starve.py`, `ev/abort_starve.py`, copied from verdict/3933) at the previous head and at this head:
  - `flat`, previous head: `armed` on all ten cycles.
  - `flat`, this head: `aborted` with "a flat price has no cheap hour to probe in; the next press arms the fit".
  - Light house, previous head: `ceiling_probe aborted` on every night.
  - Light house, this head: night 0 the probe aborts, night 1 `kind=fit phase=relax`, night 2 `fit done`.
  - Null arm (spread price, heavy house): the probe runs at both heads ("ceiling probe ran 2.0 h at 4.00 kW").
  - Outputs: `ev/*_prev_9e745e55.out` and `ev/*_head_d0533a37.out`.
- My own harness, `ev/many_nights.py`, is the reviewer's, not the finder's. It presses every night for 70 nights. Fit arms per configuration:

  | configuration | previous head | this head |
  |---|---|---|
  | flat price, heavy house | 0 | 3 |
  | light house, no step fits | 0 | 3 |
  | null: spread price, heavy house | 3 | 3 |

  So the fit is back on its own 30-day clock in both configurations, at the null's rate. Output: `ev/many_nights.out`.
- Mutation proof (step 1): I applied the body's five mutants to `sysid.py` one at a time, ran the part B block through `features_block.py` with the prelude from `--emit-prelude` at this head, then restored the file (`ev/mutants.py`, `ev/mutants.out`, `ev/ev_mut_*.log`).
  - Unmutated: rc=0.
  - `armable`'s `not probe_missed` dropped: rc=1, 3 of 74 failed.
  - `_begin_bounded`'s mark deleted: rc=1, 1 of 74 failed.
  - `_may_start`'s yield made `False and ...`: rc=1, 1 of 74 failed.
  - `arm`'s clear made unconditional: rc=1, 1 of 74 failed.
  - `_fit_waits(...) is None` made `... or True`: rc=1, 2 of 74 failed. The body names one failing check; the second is the sweep-hold check. The mutant is killed either way.
  - Every failing check is one the body names. No survivors.
- Class (step 6): the body names no enumeration rule. My own rule was every refusal or abort that applies only to the probe and fires before `probe_run` is set; those are the paths where the probe's clock never moves. I read `conditions_met`, `_hour_price_refusal(needs_spread=self.kind == KIND_PROBE)`, `_begin_bounded` and every `abort(` in `sysid.py`.
  - The rule returns exactly two seams: the flat-price refusal and the no-step abort. The fix covers both.
  - The other refusals (no price, outdoor band, stand-down) bind the fit as well.
  - Aborts after `probe_run` is set move the probe's clock, which lets the fit arm.
- Main-merge resolution, `pump_arbiter.py` (`b791e8b748`): read with `--cc`. A frost hold serves `_hold_floor_c` and skips the feedback loop, as main does; otherwise `_space_target` takes both `sweep_floor_c` and `settle`. `frost_hold.gate` sets `frost_holding` only on an OFF write and clears it on an ON write, so it overlaps a sweep's commanded run only transiently, and `_pass_record` books that pass as `idle`. I found no non-obvious risk, so the review does not widen.
- Budgets (step 14), at this head:
  - `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, with `module_excess_loc 21992 <= 21992`, `class_excess_loc 17171`, `max_class_loc 7740`.
  - The fix's `sysid.py` numstat is +34 -11 = +23, which equals the body's `module_excess_loc` +23 for the fix. The three-dot total is 21606 -> 21992 = +386, as the body states.
  - `features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`. The manifest is 105810 -> 107068 (+1258) plus one span.
  - I found no missed payment in the fix's delta: the shared `_fit_waits` extraction is the only shared rule. Both raises sit under mandate 6893738184 with a `## Raise justification`.
- Claims (step 4): `env_drift.py --all 258b090997` prints `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE`, rc=0 (`ev/env_drift_all.out`). Both claim files are untouched three-dot.
- Step 5: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched three-dot against `258b090997`.
- Step 16: the new abort in `_may_start` fires on an armed probe that has not started, before any override is written. Its release is the next press, which arms the fit. The part B check drives that from the abort state.
- CI: `merge_train.py classify d0533a37 --pr 3933` was polled every ~75 s from 09:41Z. It printed `WAIT d0533a3744de3e177f051a66a852e2ab63fb3827 pending: gate red: none` on every run through 10:11:57Z, so the verdict carries `pending-ci: gate` (`ev/classify_poll.log`).
- carry_audit at the head (packet): `3 finding item(s): 3 routed, 0 unrouted, 0 bad destination(s)`.

## Red checks

The owed-reds set is `ev/owed_reds.txt`. At render, three owed contexts read failure at this head: `budget-raise-gate`, `tests / mutation` and `gate`.
- `budget-raise-gate` is answered in the body as the raise awaiting its approval.
- `tests / mutation` is answered as the 96 `## Unpinned sites` in mutation-autofix's lane. That is the `ci-autofix.md` route, and I checked only that it was answered.
- `gate` is answered as a consequence of the other two.

`tests / nightly-status` is not in the owed set.

## Findings

- Note: figure: `## Mutation proof` says the `_fit_waits ... is None -> True` mutant fails `null: the same flat night arms a probe that never starts`. At this head it fails that check and one more, the sweep-hold check (2 of 74). The mutant is killed either way. Carry: dismissed: a figure in this PR's body, settled by this verdict's evidence
- Note: behaviour: on an unconverged install whose probe can never learn the top, every press between fits arms a probe that aborts (`ev/many_nights.out`, spread-light row). The fit still runs at its own 30-day cadence, the same as the null, so nothing is starved. The cost is an aborted-probe reason in the result between fits. Carry: dismissed: the body states it as the design ("a fit's arm clears it, so the press after the fit tries the probe first again"), and the 70-night run shows the fit rate equal to the null's
