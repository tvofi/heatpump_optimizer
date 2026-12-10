Fix review: blocked 72390eed4829a132586aa1f0c901f0d9cd72f9eb merge-conflict: tests/closure.py conflicts with origin/main (both sides append to INERT_EXCEPT)

bus-nonce: 5a521b425e23110fe3f534315aab401e

## Block

`git merge-tree --write-tree origin/main 72390eed4829a132586aa1f0c901f0d9cd72f9eb` (origin/main 3fe682eb283976047bcb9c9900f2a87886bb389a) exits 1 with `CONFLICT (content): Merge conflict in tests/closure.py`; GitHub reads the PR `dirty`. Not a claim file, so no MERGE-CLAIM marker applies (fix-review.md step 13). The head appends `dev/audit/harnesses/dhw_short_charge/contrib-2026-12-05-to-07.json` to `INERT_EXCEPT`; main (#4130, 252865378b) appends `tests/mutation_survivors.json`, `tools/audit/check_scopes.py`, `tools/audit/enumerate.py` at the same place. Both hunks are in ev/closure_conflict.diff; keeping both entry sets is the evident resolution. `tests/closures.json` merged through the ledger driver (`LEDGER-MERGE: resolved`).

The rest of the review found nothing to block at this head, so the next round can be the delta (the main merge's resolution, fix-review.md step 12).

## Evidence

- Round 1 for this reviewer seat. Head re-read before the verdict: ev/head_reread.txt (PR head still 72390eed4829a132586aa1f0c901f0d9cd72f9eb).
- Step 1 mutation proof: `mutant_run.py --probe --diff 513331e0b9...HEAD` with `tests/features_plan.py`, LINE_REVERT at duty_legs.py:115, duty_switch.py:552, :665, :802 and optimizer.py:167 (the body's :166 site at the current line). Every one printed PROOF killed, and every one was green on the head and on an inert edit (ev/mutant_probe.txt).
- Round-note vacuous probe (`--head 72390eed4829a132586aa1f0c901f0d9cd72f9eb --base 513331e0b9`): `PASS -- 6 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py` at the head: `ALL 221 FEATURE CHECKS (PLAN SEAM) PASSED`.
- Figures re-derived: the series printed approaches 14.5, 15.5, never, 1.5, 7.0, never. `learned` printed estimate 10.7503; `--drop-above 10` printed 0; `--add-censored 10.75` printed 14.5007 (ev/figures.txt). Hand check of the KM median: 4 events, survival 3/4 then exactly 1/2 at 7.0, so the midpoint is (7.0+14.5)/2 = 10.75; with one censored 10.75 added, survival 4/5, 3/5, 3/10 gives 14.5. Both match.
- Step 5: VERSION, manifest and RELEASE_NOTES untouched in the three-dot diff. Step 4: no claim file is in the diff.
- Step 14: structure_budgets.json moves `module_excess_loc` down by 5, matching the body's itemised +4/-8 and the `recorded_at` re-record. CI arch-score was success.
- Step 6 / D12: the body carries the matrix over the reached axes (combi presets, each optional sensor absent, polling/on-change, units, minimum off, void causes, frozen supply). Each reachable row names a check in tests/features_plan.py, which passed in full. Unreached axes are stated with the reason (no key read by the new code). No unenumerated reached row found.
- Step 16: no new refusal before an actuator write. The learner only raises the hot-water leg minimum, capped at LEG_MIN_MAX_MINUTES, and 0 configured keeps it off.
- CI at this head: `merge_train.py classify` read WAIT (`pending: gate red: none`) at review time; `gate` failed early with "run(s) at this head are still being judged". Not judged here: the block stands on the conflict alone.
- Not run: the `--kernels` sweep and the finder harness at the base SHA (no learner exists at the base, as the body states). The body cites its own kernel run, at an earlier head.
