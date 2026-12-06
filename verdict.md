Fix review: merge 167943523a64f5692a98f6adbc197fd00fb4866f

bus-nonce: a93068591758b4c6527c62a0ae47edb6

## Scope

This is a delta round under fix-review.md step 12, over the reviewed head 9f9a499011 (blocked: `class-open: axis d12 unenumerated`, plus 19 unmeasured vacuous-probe line reverts). `review_carry.py` prints `FRESH-REVIEW`. The branch's own commits since 9f9a499011 are `20169a510e`, `178107532f`, `91143fff31`, `0caa18a121`, `91a3ae88b0` and `4f6cf26c6d`. The merges `5e3c8c5f9d`, `a55c9ae383`, `32f5b2b637` and `167943523a` carry main.

The production delta is three lines in `20169a510e`, all of the on/off repair:
- `runs.py` `Approach.entry_kwh(level, p_max)` clips each bin's excess under `p_max - level`.
- `optimizer.py` `_run_plans` passes `opt.model.params.max_electrical_power`.
- `draw_range.py` `solve_band` passes `cfg_max`.

The other commits change tests and mutation-ledger pins only. No production delta puts already-reviewed code at a non-obvious risk, so the review is not widened. The clip matches the bound `runs._received_row` already applies (`min(add, max(p_max - hot - shipped, 0))`). A modulating install whose entry stays under `p_max` books the same figure as before.

## Evidence

- RESULT head=167943523a64f5692a98f6adbc197fd00fb4866f, the live PR head per `gh api pulls/3907` (`ev/HEAD.txt`).
- RESULT previous block, D12: resolved. The body's `## Combination matrix` covers these rows:
  - DHW absent, present, and a combi store.
  - A buffer tank, two zones behind a mixing valve, and a wood tank (secondary heat).
  - An on/off pump (min == max) and a modulating pump.
  - A priced stop, unbranched, and each descent arm with `branch_descents=True`.
  - The unengaged duty-cycle reading.
  - A power meter mapped and omitted.

  Each row is a named check in `tests/features_plan.py` (lines ~2799-2890), with a null arm (no approach publishes the shipped plan). The body states why emitters and cooling are not reached. Goldens are byte-identical per the body's drift run, and the claim files are untouched.
- RESULT the delta's three production edits are each reverted alone at this head, and each run gives `FAIL the run generator books the entry energy runs.received adds: none on an on/off pump ...` and `1 of 152 FEATURE CHECKS (PLAN SEAM) FAILED`, rc 1. The reverts:
  - the `entry_kwh` clip reverted to `np.maximum(self.entry - level, 0.0)` (`ev/mutant_delta_a.txt`)
  - the `_run_plans` `p_max` dropped (`ev/mutant_delta_b.txt`)
  - the `solve_band` `cfg_max` dropped (`ev/mutant_delta_c.txt`)

  The unmutated head: `ALL 152 FEATURE CHECKS (PLAN SEAM) PASSED`.
- RESULT the combi row's killing claim. `arm_through`'s `heat = _shipped_and_received(self, space, dhw, self._space_avail)[2]` was reverted to main's `space if self._space_avail is None else duty_legs.delivered_space(...)`. Result: `3 of 152 FEATURE CHECKS (PLAN SEAM) FAILED`, namely `(hot-water solve)`, `(combi hot-water store)` and `(each descent arm under a priced stop, branch_descents=True)`, as the body states (`ev/mutant_arm_received.txt`).
- RESULT round-note vacuous probe at this head (base f6ac703681): `VACUOUS-PROBE: FAIL -- ... rule A 0, B 0, C 9 (19 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`). All nine are the body's already-measured reverts, renumbered one line up by main's merge in `167943523a`; the base text is the same:
  - `coordinator.py`: 4997, 5273, 9757, 9760, 9969
  - `optimizer.py`: 569, 5528, 5594, 5734

  I re-ran all nine at this head with `tools/audit/seat/mutant_run.py --spec` (three shards, each `SURVIVED NULL` first). All nine are KILLED (`ev/vacuous_reruns.txt`, spec `ev/reverts.json`), so none is unmeasured. The other 10 lines match the body's table.
- RESULT under every kernel CI draws: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_plan.py` gives `ALL 152 FEATURE CHECKS (PLAN SEAM) PASSED` under SkylakeX, Haswell, Sandybridge and Nehalem; `cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels.txt`).
- RESULT classify: `GREEN 167943523a64f5692a98f6adbc197fd00fb4866f pending: none red: none`, rc 0 (`ev/classify.txt`). All 55 check runs at this head are success or skipped (`ev/check_runs.txt`), so no `## Red checks` answer is owed.
- RESULT `git merge-tree --write-tree origin/main(8a9c9a5e54) 167943523a`: rc 0, no conflict (`ev/merge_tree.txt`).
- RESULT `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched in the three-dot diff (`ev/version_untouched.txt`, empty).
- RESULT review packet: `head-ready` unreadable (GraphQL 403 in this session). I read the checks through `merge_train.py classify` and the REST check-runs API instead.

## Notes

- Note: stale-figure: the body's `## Head` and `## Mutation proof` cite the nine coordinator/optimizer reverts at their pre-merge line numbers (4998, 5274, 9758, 9761, 9970; 570, 5529, 5595, 5735). At this head they sit one line up, so the probe reads them as unmeasured; I measured them myself (Evidence). The body text is paperwork. Carry: dismissed: line renumbering by an automatic main merge, re-measured KILLED at this head by the reviewer
