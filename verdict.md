Fix review: merge 57b47d4277ddeb37a7773bfbcf390796727bb7fe

bus-nonce: 9c42e43b80e70d3190f24ca7b36c84b1
pending-ci: gate

Round: second. This is the delta over the reviewed head c20620060ce0824211cc92c8e70f0f1ab8b214ed (`review_carry.py`: FRESH-REVIEW, because `031df004` is not an automatic merge).

## Notes

- Note: stale-body: the body's opening mechanism bullet still says the nine keys are in "`strings.json`, en, sv and de". At this head they are in all six catalogues (da, fi and nb were added by `cae74654`), and `## Head` describes that correctly. Carry: dismissed: paperwork, the `## Head` section carries the fact

## Findings

- The previous verdict's carry to #3798 (`supply_hold.py`'s `{mode}` English label in sv and de) is unchanged by this delta. The body does not close #3798, so the carry still has its destination. Carry: #3798

## Evidence

- Head: re-read via REST at review time, 57b47d4277ddeb37a7773bfbcf390796727bb7fe, the same SHA measured (`ev/HEAD.txt`, `ev/pr_head.txt`). Merge base: 9fcab2c0e8. `dev/governance/roles/` has not changed on main since the merge base.
- Scope: the PR's own diff at the old head (three-dot from b3555733) was compared with the one at this head (three-dot from 9fcab2c0). They differ in four places:
  - The nine `system_identification_not_armed_<key>` messages were added to `da.json`, `fi.json` and `nb.json`, in place of the `{reason}` splice key.
  - The census in `tests/features_model.py` now reads every `translations/*.json` but en, with a precondition that sv and de are among them.
  - The re-based `structure_budgets.json` lowerings.
  - `closures.json` follows main.
  The production delta is catalogue JSON only, with no Python line. It puts no already-reviewed code at a non-obvious risk, so the review does not widen.
- Key parity: in all six catalogues, the nine keys equal `strings.json`'s nine, and the old `system_identification_not_armed` key is gone from all of them (`ev/key_parity.txt`).
- Census at the head: `ALL 170 FEATURE CHECKS (MODEL SEAM) PASSED` (`ev/features_model_head.txt`).
- Null control (body's claim, re-run): `031df004`'s da, fi and nb catalogues under the head's census print `1 of 170 FEATURE CHECKS (MODEL SEAM) FAILED` on the every-language rule (`ev/null_control_031df004.txt`). This matches the body.
- Reviewer's hand mutants on the delta, each on a `git archive HEAD` copy (`ev/delta_mutants.txt`):
  - D1: an English cause in fi. Census: 1 FAILED.
  - D2: an nb key removed. Census: 1 FAILED.
  - D4: a da message identical to en. Census: 1 FAILED.
  - D5: the language set hard-coded to da, fi and nb, so sv and de are dropped. Census: 1 FAILED, because the precondition holds.
  - D3: `{probe_days}` dropped from a da message. The census passes, but `tests/entities.py` fails `every translation names exactly the placeholders strings.json names [da:exceptions.system_identification_not_armed_converged_probe_recent.message]` (`ev/D3_entities.txt`, run by a sonnet worker under the frugal guard). D3 is killed.
  - The worker's control run of the unmutated head through entities.py timed out on network stamp reads (`ev/head_entities.txt`). The other FAIL lines in the D3 run therefore have no clean control here. The placeholder-parity line is the only one keyed to the mutated text.
- Vacuous probe (round note): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- Merge: `git merge-tree --write-tree origin/main <head>` exits 0 (`ev/merge_tree.txt`).
- `VERSION`, `manifest.json`, `RELEASE_NOTES.md` and both claim files: the three-dot diff is empty (`ev/version_claims.txt`).
- D12: the delta reaches no D12 axis. It is translation text and the census's language set, so no matrix row is owed.
- The previous verdict's findings: the #3798 carry is unchanged (above). The decimal-format follow-up was dismissed and stays dismissed. da, fi and nb also format `{fit_days}` and the other day counts with a decimal point, in the same class as that dismissal.
- Not re-derived: the re-based `structure_budgets.json` figures. Only the direction (lowerings only, no raise) was read from the diff. The heavy lanes are cited from CI.
- CI: `merge_train.py classify 57b47d42… --pr 4219` printed `WAIT 57b47d4277ddeb37a7773bfbcf390796727bb7fe pending: gate red: none` on every run from 07:59 to 08:28Z, about 30 minutes (`ev/classify_log.txt`). The verdict is returned `pending-ci: gate`. There was no red at any read.
