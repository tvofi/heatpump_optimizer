Fix review: merge a2272f6e080eeba72ec2a57cc1a4088b943b99ac

bus-nonce: 8b1d46231d1fc2a0128a1c7a6f260087

Round 2 of this review: a delta round over the reviewed head 6afe7c97e4f808a7a50b7463b8b1e4163e252ef1, with the hand resolution at 262c2bbb03 reviewed as the fire note asks. The tree at a2272f6e is the same as at 262c2bbb03 (`git diff --stat 262c2bbb a2272f6e` is empty).

## Previous findings

- Block 1, `class-open: axis d12 unenumerated`: resolved. The body now has a `## D12 combination matrix` covering every row round 1 named. The combi store with `buffer_exo_kw` travelling beside the source, scalar and batch, at one and two sub-steps, is checked. So are free heat of 3 kW with the source, a separate tank charging 0 and 1 kW, and a wood probe on a single-zone valve. Cooling, control surface and the optional sensors are stated as not reached, with the reason for each. I re-drove two of the body's D12 mutants at this head, and each fails the `hybrid source, D12 rows ...` check alone (`1 of 76`). The first is `thermal_model.py:417` `elif self.wood_tank_configured:`. The second is `thermal_model.py:4496` `exo_i = 0.0` (ev/hand_mutants.txt).
- Block 2, `mutation-vacuous`: resolved. `vacuous_probe.py --repo . --head HEAD --base f6ac703681 --body <live body>` at this head prints `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0 (24 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- The round-1 finding on stale hand-mutant counts: resolved. The body's counts are re-taken. I re-drove `* spread_ratio` dropped at `valve_store.py:386` and got `5 of 76 FEATURE CHECKS (MODEL SEAM) FAILED`, as the body says.

## Evidence

- RESULT resolution: only one merge in 6afe7c97..a2272f6e differs from git's automatic merge tree: 262c2bbb03. For every other merge, `git diff <merge-tree of its parents> <merge>` is empty. The diff from 262c2bbb03 to the automatic tree f03ddb64 (`git merge-tree --write-tree 03ae7b79 f6ac703681`) is 3 files, +11/−309 (ev/resolution_vs_auto.diff).
  - `thermal_model.py`, −299: this is main's conflicted copy of the valve-store block (`_valve_ua` through `valve_charge_demand`, and the batch two-zone branch) that this PR moved into `valve_store.py`. The resolution drops it.
  - `valve_store.py`: two loss lines switch from `TANK_ROOM_AMBIENT_TEMP` to `p.tank_room_temp`, and the now-unused aliased import is removed.
  - `tests/features_model.py`: the conflict markers go, both sides' sections are kept, and the tank-room census drivers are re-pointed at `valve_store`. A driver is added for `_valve_two_zone_batch`.
- RESULT #4113 preserved: I compared #4113's own edit lines in `thermal_model.py` (`git diff 3f27f27d60 f6ac703681`) with the lines this merge brings into the PR's `thermal_model.py` (`git diff 03ae7b79 262c2bbb`). The only differences are two lines that now sit in `valve_store.py`: `single_valve_rates` `T_buf - p.tank_room_temp` and `valve_charge_demand` `loss = ... (tank - p.tank_room_temp)`. There is also one re-indented `T_wood - p.tank_room_temp`, which is in `_valve_two_zone_batch` because the PR moved the batch branch there (ev/4113_lines_vs_merge_thermal.txt). Every other #4113 line is present in `thermal_model.py`. At this head, `git grep TANK_ROOM_AMBIENT_TEMP custom_components` finds only the constant's definition and the two dataclass defaults, the state #4113's own first check pins.
- RESULT #4113's checks at the head: all 25 of the `every tank loses standing heat to the room it stands in (R11-D12-tank-ambient)` section print `ok`. That includes the AST census (`the census drives exactly the readers the AST enumerates`) and its physics check (ev/4113_section_head.txt). Because the census enumerates readers by AST, it would refuse a moved reader left unpointed. It passes with the readers now in `valve_store`.
- RESULT resolution mutants, each `PYTHONPATH=tests/hastub python3 tests/features_model.py` with the file restored afterwards (ev/hand_mutants.txt):
  - `valve_store.py:120` `T_buf - 20.0`: `3 of 76 FAILED` (`a colder room ends every modelled buffer colder ...`, census coverage, census physics).
  - `valve_store.py:281` `tank - 20.0`: `2 of 76 FAILED`.
  - Both together: `3 of 76 FAILED`.
  #4113's checks therefore guard the moved copies.
- RESULT no behaviour of either side dropped: I ran `features_model.py` at each parent, 03ae7b79 (`ALL 51 ... PASSED`) and f6ac703681 (`ALL 66 ... PASSED`), and at the head. The sorted union of the parents' check names has 76 entries and equals the head's set exactly (`comm -3` is empty; ev/checks_*.txt, ev/union.txt).
- RESULT kernels: `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_model.py` printed `ALL 76 FEATURE CHECKS (MODEL SEAM) PASSED` four times, then `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels_features_model.txt). A first attempt without the hastub path failed on `ModuleNotFoundError: homeassistant` under every kernel. That was a harness setup error, not a result; the run above supersedes it.
- RESULT drift: in a clean worktree at the head, `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all origin/main` printed `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`, rc 0 (ev/env_drift_all_clean.txt). An earlier run shared a worktree with my hand mutants and timed out. I discarded it.
- RESULT untouched: `git diff --stat f6ac703681...a2272f6e -- VERSION RELEASE_NOTES.md custom_components/heatpump_optimizer/manifest.json tests/golden/` prints nothing. The delta's `VERSION` and notes lines are main's v10.2.1 stamp, which arrived through the merge.
- RESULT merge: `git merge-tree --write-tree origin/main a2272f6e` at origin/main 8a9c9a5e54 exits 0 (ev/merge_tree.txt).
- RESULT ci: `merge_train.py classify a2272f6e --pr 4106` printed `GREEN a2272f6e080eeba72ec2a57cc1a4088b943b99ac pending: none red: none` at the start and again before this verdict (ev/classify.txt). There are no owed reds (`owed-reds`: `tests / mutation`, `tests / typing`, `validate / validate-hacs`, all green), so no `## Red checks` answer is due.
- RESULT head: the live PR head read over REST is `a2272f6e080eeba72ec2a57cc1a4088b943b99ac`, the head I measured (ev/HEAD.txt).
- Scope: the production part of the delta, beyond main's own merged changes, is the resolution's two `valve_store.py` loss lines and the removed import. The 309 removed lines are copies this PR had already moved. Nothing outside the resolution is widened.
- `review_packet.py` refused `head-ready` because its classify read used GraphQL (HTTP 403). It still wrote the packet (ev/review-packet.md). I re-read the live checks with `merge_train.py classify`, which reads GREEN.
- Not re-run: the gate, the mutation table and `tests/features.py`. I cite CI's runs, which are green at this head.

## Findings

- D12 crossing introduced by this merge: #4113's tank-room option now reaches the source law, because `q_buf_loss` (`valve_store.py:117-119`, read against `p.tank_room_temp`) feeds `_tank_bounded_draw` inside the lifted branch of `single_valve_rates`. The census drives every reader only with the source off, so no check covers a room other than 20 °C with the source on. The body declares this row not added and carries it. Tank-room temperature is not one of the owner order's enumerated axes, so this does not block. Part 3's matrix, where a caller first passes a source, should add a source-on row in an 8 °C room, re-measured at its own base. Carry: R11-OUTSIDE-HYBRID-SOURCE
