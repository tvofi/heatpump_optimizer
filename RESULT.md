Fix review: approve 897ad68493c99734f24491af63b52992f74ad281

The parts left to review are sound: the join is clean, G2 does what its commit says, the model test file is repaired, and both drift claims carry true numbers. No code change is needed before the merge.
**The merge will probably not turn main green: `tests/stress.py` is still expected to fail in main's push gate (finding 1).** Pull request checks do not show it.
Base: main 5f85c2f1743fcf3e5db7ce83e10010721040c5d1. "Before" is 2ac50c3b08, main before #5026. One 4-core Linux box, OPENBLAS_CORETYPE=Haswell. This review covers only what the G1 review (refs/heads/probe/pre-t-review-g1-9a5c29e5) left open.

## Findings, worst first

1. Note: tests/stress.py was red against main at a5b4956115 (7 of 140), and the three later commits that touch tests do not address it. I did not run it at this head.
   - The production code and tests/stress.py are the same at both commits. Six of the seven failures come from this diff: 18 of 54 scenarios are re-planned, so 36 are judged against a floor of 40. The seventh, `light_new/winter`, also reads over budget before #5026.
   - On a pull request run.sh skips stress.py (.github/workflows/tests.yml:461), so its checks can be green while the push to main goes red.
   - It is the third finding of the G1 review. My brief lists only the optimality claims and the drift claims as owed.
   - Needed before the merge: the failure text asks for the pull request body to say how many plans moved and why. A `coverage_floor_override` citing a ruling is the only route that turns the floor checks green. Which one applies is for the orchestrator or the owner.
   - See: refs/heads/ciproxy/ciproxy-g2g1-a5b49561-stress, RESULT.md.
   Carry: #5029

2. Note: the pull request body describes another head. #5029 still names 7444da3276, "no production files touched", "Claims: None" and 4 files. This head changes optimizer.py, claims two fixtures and touches 23 files. The pull request's own head is also still 7444da3276.
   Carry: #5029

3. Note: tests/golden/claimed_drift.txt:919 gives two causes for the drift; only one is real. Removing `_start_anchor` moves both fixtures by itself. Taking back the start doubling moves neither.
   - Main with only the anchor taken out: 0 leaves differ from this head. Before #5026 with only the anchor taken out: 0 leaves differ.
   - Main as it is against before #5026: 0 leaves differ.
   - See: harness/claims_arms.py, output in harness/claims.txt. The numbers and the claimed names are right, so the gate is not affected.
   Carry: #5026

4. Note: tests/features_model.py:14617, "a frost-hold departure mark ... refuses the emitter draw", does not test the refusal.
   - It expects a count of 0 after 3 hours. The count is 0 after 3 hours without any mark too.
   - After 6 hours the count is 2 with the mark and 2 without. So in this set-up the mark refuses nothing. I did not find out whether that is the set-up or the product.
   - Taking the frost entry out of `frost_hold.departures` leaves all 1166 checks of the file green. tests/features_surface.py:3382-3424 tests the freeze itself; I did not run the mutant there.
   - The text is word for word what stood before #5026, so this branch restores the gap and does not create it.
   - The check after it (14635) has the same weak half: a healthy buffer also leaves the count at 0. Its other half, the admission answer, does work: mutant M11 fails it.
   Carry: #5026

5. Note: custom_components/heatpump_optimizer/dhw_charges.py:455 still has `time.sleep(0)`, but the check that guarded it is gone. 5419a3f212 removed the line and its check together; the #5026 merge kept the line and dropped the check. This was so on main already. I found no other test that names the line.
   Carry: #5026

## The five questions

**1. The join: clean.**
- The merge-free line is main, 7444da3276 (G2), a5b4956115 (G1 on top), then four commits.
- G2's hunks are all there. G1's hunks are all there except one: both sides changed the same fake path in tests/guard_pins.py, G1 to `/opt/fake_tests`, G2 to `/fake_tests`. G2's text stands. Both pass the path check.
- Everything else between the two and this head is in the four commits: optimality.py, features_model.py, structure_budgets.json, claimed_drift.txt. Nothing is dropped, doubled or brought back.
- VERSION, the manifest, RELEASE_NOTES.md and card_claimed_drift.txt are untouched. It merges into main without conflict.

**2. G2's own part: true, but it holds no pump lockouts.**
- The brief names pump lockouts in OFF and external control. No commit on this branch mentions them, and the only production file changed is optimizer.py, by G1. If that work was meant to be here, it is missing.
- Paths and raw `git init`: main has 3 refused paths and 2 refused sites, this head 0 and 0.
- Closures: 77 entries added, none removed, in 21 scripts. The full derivation passed at a5b4956115 (refs/heads/ciproxy/ciproxy-g2g1-a5b49561-cl). ebbd361f3d then made features_model.py run further than before, so I recorded that script again at this head: the committed closure still covers it.

**3. tests/features_model.py: repaired.** The whole script passes, 1166 checks. The commit equals the published patch exactly.

| check | against before #5026 | mutant that fails it |
|---|---|---|
| hybrid source, 2 l tank | same text | M02 |
| hybrid source, single-zone step | same text | M03 |
| census of readers, two rows | same rows | M04, M05 |
| readers that follow the probe | same row; a duplicate row is gone | M05, M06 |
| direct slab curve | new check, see below | M08 |
| functions that read one slab | list longer, for functions that exist | M09 |
| frost-hold mark | same text | none: finding 4 |
| unavailable buffer tank | same text | M11 |
| floor return through the coordinator | same text | M12, M13, M14 |
| two-floor store saves the same bytes | from #5026, now calls `_learned.payload()` | M15, M16 |
| checks behind the two early exits | run again | M17 |

- The direct slab check does not state what it stated before. The old one said the curve ignores the radiators' share. The product changed that on purpose (01808f99c1). The new one asks that the house settles at 21 C, which is the stronger statement.
- 17 mutants, 16 fail at least one check; M10 is finding 4. Full list: harness/mutants.txt.

**4. Drift claims: numbers true.**
- `valve_storage_flat_prices`: 834 leaves, predicted cost 86.095 to 85.975, deferred 3.184 to 3.308, savings 18.421 to 18.418, starts 5 to 7.
- `valve_storage_small_tank`: 648 leaves, 51.391 to 51.298, 18.383 to 18.444, 58.408 to 58.440, starts 4 to 4.
- `baseline_cost` is unchanged on both. They move identically against 2ac50c3b08: main and 2ac50c3b08 agree on every leaf of the two.
- Against main nothing else is unclaimed; ten more fixtures move that are declared may-drift. Against 2ac50c3b08 one judged leaf of `valve_upper_direct_slab` moves without a claim. That is not the base of this branch, so no claim is owed.
- Dropping `config_flow` was right: the fixture is byte-identical to main.

**5. The other scripts: all pass**, see the table.

## Commands at this head

| command | rc |
|---|---|
| python3 tests/features_model.py | 0 (1166 checks) |
| python3 tests/optimality.py | 0 (116 checks) |
| python3 tests/structure.py | 0 |
| python3 tests/harness_headers.py | 0 (120 checks) |
| python3 tests/closure.py no-copies | 0 |
| python3 tests/env_drift.py --all 5f85c2f1743fcf3e5db7ce83e10010721040c5d1 | 0 |
| python3 tests/env_drift.py --all 2ac50c3b08bd79e181e8e53e4b1c2d8fc2cfd205 | 1 (the one leaf above) |
| python3 tests/env_drift.py --claims-only 5f85c2f1743fcf3e5db7ce83e10010721040c5d1 | 0 |
| python3 tests/closure.py record tests/features_model.py, then check --partial | 0, 0 |
| python3 -I tools/audit/seat/tmp_paths.py --check | 0 (main: 1) |
| python3 -I tests/throwaway_git.py --check | 0 (main: 1) |
| python3 tools/replay/install_replay.py --self-test | 0 (31 checks) |
| python3 tests/setup_outcomes.py --self-test | 0 (87 arms; a first try hit my 60 s limit) |
| git merge-tree --write-tree main head | 0 |

## Not covered

- stress.py, features.py, features_plan.py, coverage and the mutation table at this head; the G1 review and the cloud records of a5b4956115 have them. The cloud gate of this head was still INCOMPLETE when I read it.
- Other BLAS kernels.
- The red history of the branch (not read in this box).
- The harnesses here are this reviewer's own.
