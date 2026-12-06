Fix review: merge 40d5aba76fb97d898a5b809607d38dcd0d44266b

bus-nonce: 72189e2fda55b3cbab244ee6819b79ac

Round 1 (first review; full scope). Test-only diff: `tests/entities.py` (+47), three `killed_by` ledger rows, one delivery line. No `custom_components/` or `www/` line changes.

## Evidence

- RESULT head: `gh api repos/tvofi/heatpump_optimizer/pulls/4128` head.sha = 40d5aba76fb97d898a5b809607d38dcd0d44266b, the SHA measured here.
- RESULT CI: `merge_train.py classify 40d5aba7… --pr 4128` -> `GREEN 40d5aba76fb97d898a5b809607d38dcd0d44266b pending: none red: none` (ev/classify.txt). The body's `## Red checks` reds (gate, tests / coverage, tests / coverage-ratchet from cancelled run 47585957690) are green at this head after the re-run.
- RESULT merge: `git merge-tree --write-tree origin/main 40d5aba7…` exit 0 (tree c46522f4e5). Merge base 3f27f27d60. `git diff <mb>...origin/main -- dev/governance/roles/` empty: the role contract is current.
- RESULT mutation proof (reviewer's own run, ev/mutation-runs.txt, driver ev/mut.sh; prefix driver = head `tests/entities.py` lines 1–7811 (through both new checks) + `sys.exit(R.close("P"))`, with `PYTHONPATH=tests/hastub`; each mutant applied by sed with a match count of 1, then restored):
  - head NULL: rc=0 `ALL 468 P PASSED`
  - head start_exclusive (`<=` -> `<` at binary_sensor.py:222): rc=1, sole failure "at a step boundary the step starting there covers now, not the one ending" [floor=None expected=19.57 is_on=False]
  - head end_inclusive (`<` -> `<=` at :222): rc=1, same sole check [floor=11.9 expected=19.57 is_on=False]
  - head margin_strict (`>=` -> `>` at :229): rc=1, sole failure "a shortfall exactly at the configured margin fires the breach" [shortfall=3.57 margin=3.57 is_on=False]
  - fix reverted (prefix lines 1–7764 = the file without the two new checks): NULL and all three mutants rc=0 `ALL 466 P PASSED`, so no pinned check passes on the reverted test and each kill is the new check's, failing for the reason the body states.
  - InputHealthBinarySensor.is_on RETURN_DEL (line -> `pass`) on the 1–7764 prefix: rc=1, `9 of 466 P FAILED` (existing checks; the body's drain figure of 10 is over the whole file, consistent).
- RESULT vacuous probe (round note): `vacuous_probe.py --head 40d5aba7… --base 3f27f27d60` -> `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- RESULT figures re-derived (ev/figures-unpinned.txt): unpinned binary_sensor.py rows over the seven operators, base 3f27f27d60 CMP_BOUND=3 RETURN_DEL=1 others 0; head all 0. `grep -c heatpump_optimizer/binary_sensor.py tests/mutation_survivors.json` 0 at both. Matches the body's 4 -> 0 and 4/4. The body measured at merge base 004f30d3f5; I measured at the current merge base 3f27f27d60 with the same result.
- RESULT scope: `closure.py select --diff 3f27f27d60` -> `MODE: SCOPED -- 3 script(s) run, 37 scoped out.`; `structure.py` -> `STRUCTURE RATCHET PASSED` (ev/cheap-checks.txt).
- RESULT claims: three-dot `git diff 3f27f27d60...HEAD -- tests/golden` empty; VERSION, manifest and RELEASE_NOTES.md untouched. `env_drift.py --all` in a head worktree prints RECORD PR CLAIMS "differ from the baseline": that is origin/main's own newer claimed_drift.txt line (two-dot only; the head is behind main), and merge-tree is clean, so the branch adds or deletes no claim.
- RESULT D12 (owner order): not reached. No production or card line changes; the null control is construction (goldens byte-identical, no code moved).
- RESULT ledger rows: the two hand-written CMP_BOUND `killed_by` rows' `old` strings match binary_sensor.py:222 and :229 at head verbatim, and their kill claims are the ones re-measured above. No budget, closures.json, INERT or golden file moved (step 14: no number moves that the change did not earn).
- RESULT test soundness: shortfall_c is `round(floor - room, 2)` (binary_sensor.py:201) and `is_on` reads that same rounded value, so `shortfall == _margin_c()` is the exact equality case and not a float coincidence; the boundary check computes its expected floor through the coordinator's `_mold_floor_series`, not a re-implemented formula.
- RESULT finder's harness: none named (a mutation-pin group: the mutation table is the instrument, re-run above).

## Notes

- Note: stale-body: the body's `## Head` names merge base 004f30d3f5 and its `## Red checks` lists three cancelled-run reds that are green at this head; the figures hold at the current merge base 3f27f27d60. Carry: dismissed: paperwork only, figures re-derived equal at the current base
