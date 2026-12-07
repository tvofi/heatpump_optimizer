Fix review: blocked 4905ff6a6e60f36c79b7034c4427e5696926ac3e mutation-vacuous: vacuous_probe FAIL rule C 19 at this head, the body's line-revert results name the pre-merge line numbers

bus-nonce: 130927ea8fc63196004592834e8b9cb5

Round 3 of this review is a delta round over the reviewed head a2272f6e080eeba72ec2a57cc1a4088b943b99ac. The delta is four merges from origin/main. Only one of them differs from git's automatic merge tree.

## Block

- The round note R11-RCA-MUTATION-VACUOUS makes every unanswered rule A/B/C line a mutation-vacuous block. At this head, `python3 vacuous_probe.py --repo . --head HEAD --base $(git merge-base origin/main HEAD) --body <live body>` (proto/vacuous-probe) prints `VACUOUS-PROBE: FAIL -- 4 changed production file(s); rule A 0, B 0, C 19 (24 line revert(s), 0 hand-owed)` (ev/vacuous_probe_full.txt).
- The cause is the main merges. They added one line above the PR's sites in `thermal_model.py`, so each of the 19 thermal_model.py line reverts moved down by one line: 2146→2147, 2290→2291, 2303→2304, 3377→3378, 3724→3725, 3726→3727, 3834→3835, 3914→3915, 4013→4014, 4025→4026, 4042→4043, 4062→4063, 4179→4180, 4206→4207, 4449→4450, 4513→4514, 4608→4609, 4610→4611, 4696→4697. The body still records the old numbers, for example `thermal_model.py:4179 LINE_REVERT`.
- The code and tests are sound: I re-drove all 19 at this head, and every one is killed (ev/redrive_19.txt, listed below). The fix needs only a body edit, with no push, so the head does not move. Replace the line-revert entries with the numbers and results from ev/redrive_19.txt, and the probe line with the PASS it then prints. Those results are:
  - `custom_components/heatpump_optimizer/thermal_model.py:2147 LINE_REVERT`: killed by tests/features_model.py rc=1 (NameError: name '_buffer_capacity' is not defined. Did you mean: 'buffer_capacity'?)
  - `custom_components/heatpump_optimizer/thermal_model.py:2291 LINE_REVERT`: killed by tests/features_model.py rc=1 (NameError: name '_buffer_capacity' is not defined. Did you mean: 'buffer_capacity'?)
  - `custom_components/heatpump_optimizer/thermal_model.py:2304 LINE_REVERT`: killed by tests/features_model.py rc=1 (NameError: name '_valve_flow_set' is not defined. Did you mean: 'valve_flow_set'?)
  - `custom_components/heatpump_optimizer/thermal_model.py:3378 LINE_REVERT`: killed by tests/features.py rc=1 (NameError: name '_valve_flow_set' is not defined. Did you mean: 'valve_flow_set'?)
  - `custom_components/heatpump_optimizer/thermal_model.py:3725 LINE_REVERT`: killed by tests/features_model.py rc=1 (NameError: name '_single_valve_rates' is not defined. Did you mean: 'single_valve_rates'?)
  - `custom_components/heatpump_optimizer/thermal_model.py:3727 LINE_REVERT`: killed by tests/features_model.py rc=1 (2 of 79 FEATURE CHECKS (MODEL SEAM) FAILED)
  - `custom_components/heatpump_optimizer/thermal_model.py:3835 LINE_REVERT`: killed by tests/features_model.py rc=1 (NameError: name '_buffer_capacity' is not defined. Did you mean: 'buffer_capacity'?)
  - `custom_components/heatpump_optimizer/thermal_model.py:3915 LINE_REVERT`: killed by tests/features_model.py rc=1 (2 of 79 FEATURE CHECKS (MODEL SEAM) FAILED)
  - `custom_components/heatpump_optimizer/thermal_model.py:4014 LINE_REVERT`: killed by tests/features_model.py rc=1 (2 of 79 FEATURE CHECKS (MODEL SEAM) FAILED)
  - `custom_components/heatpump_optimizer/thermal_model.py:4026 LINE_REVERT`: killed by tests/features_model.py rc=1 (2 of 79 FEATURE CHECKS (MODEL SEAM) FAILED)
  - `custom_components/heatpump_optimizer/thermal_model.py:4043 LINE_REVERT`: killed by tests/features_model.py rc=1 (2 of 79 FEATURE CHECKS (MODEL SEAM) FAILED)
  - `custom_components/heatpump_optimizer/thermal_model.py:4063 LINE_REVERT`: killed by tests/features_model.py rc=1 (2 of 79 FEATURE CHECKS (MODEL SEAM) FAILED)
  - `custom_components/heatpump_optimizer/thermal_model.py:4180 LINE_REVERT`: killed by tests/features_model.py rc=1 (NameError: name '_buffer_capacity' is not defined. Did you mean: 'buffer_capacity'?)
  - `custom_components/heatpump_optimizer/thermal_model.py:4207 LINE_REVERT`: killed by tests/features_model.py rc=1 (NameError: name '_buffer_capacity' is not defined. Did you mean: 'buffer_capacity'?)
  - `custom_components/heatpump_optimizer/thermal_model.py:4450 LINE_REVERT`: killed by tests/features_model.py rc=1 (NameError: name '_buffer_capacity' is not defined. Did you mean: 'buffer_capacity'?)
  - `custom_components/heatpump_optimizer/thermal_model.py:4514 LINE_REVERT`: killed by tests/features_model.py rc=1 (NameError: name '_valve_flow_set' is not defined. Did you mean: 'valve_flow_set'?)
  - `custom_components/heatpump_optimizer/thermal_model.py:4609 LINE_REVERT`: killed by tests/features_model.py rc=1 (NameError: name '_single_valve_rates' is not defined. Did you mean: 'single_valve_rates'?)
  - `custom_components/heatpump_optimizer/thermal_model.py:4611 LINE_REVERT`: killed by tests/features_model.py rc=1 (2 of 79 FEATURE CHECKS (MODEL SEAM) FAILED)
  - `custom_components/heatpump_optimizer/thermal_model.py:4697 LINE_REVERT`: killed by tests/features_model.py rc=1 (ValueError: too many values to unpack (expected 7, got 8))

## Findings

- The previous verdict's D12 crossing is still open, and this delta does not settle it. #4113's tank-room option reaches the source law through `q_buf_loss` (`valve_store.py`), which feeds `_tank_bounded_draw` in `single_valve_rates`'s lifted branch. No check covers an 8 °C room with the source on. Part 3's matrix should add that row, re-measured at its own base. Carry: R11-OUTSIDE-HYBRID-SOURCE

## Evidence

- RESULT previous findings: round 2 had no block, and its one finding (the D12 crossing above) is carried on unchanged. The previous blocks (round 1's D12 matrix and vacuous probe) were resolved at a2272f6e. The probe regression at this head comes only from the renumbering above.
- RESULT resolution: the delta has four merges: 6bc900bf (bot), b90eca4b (hand), a6311e59 and 4905ff6a6e60f36c79b7034c4427e5696926ac3e. For each, `git diff $(git merge-tree --write-tree ^1 ^2) <merge>` is empty except for b90eca4b. That merge resolved two conflicts against the auto tree 78343ed3 (ev/resolution_vs_auto.diff):
  - `optimizer.py` ~5737: it keeps this PR's 8-tuple unpack (the extra `_` for the source track) and main's argument `_shipped_and_received(self, optimal_power, None, None)[2]` (#3907, R11-OUTSIDE-START-APPROACH). Both sides are kept. `_space_traj` returns `simulate_trajectory`'s 8-tuple, and every other unpack site at this head (`optimizer.py:5275`, `:5515`) also reads 8.
  - `tests/features_model.py`: the conflict markers are removed and both sides' sections are kept.
- Scope: the production part of the delta, beyond main's own merged changes, is that one resolved `optimizer.py` line. It is main's line with the PR's arity, and it adds no D12 axis, so the matrix is not widened. Nothing else is widened.
- RESULT tests at the head: `PYTHONPATH=tests/hastub python3 tests/features_model.py` → `ALL 79 FEATURE CHECKS (MODEL SEAM) PASSED` (ev/features_model_head.txt), which matches the body's line.
- RESULT kernels: `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_model.py` → `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels_features_model.txt).
- RESULT merge: `git merge-tree --write-tree origin/main 4905ff6a6e60f36c79b7034c4427e5696926ac3e` at origin/main 578ebe43c3 exits 0 (ev/merge_tree.txt). REST reports mergeable_state `clean`.
- RESULT ci: `merge_train.py classify 4905ff6a6e60f36c79b7034c4427e5696926ac3e --pr 4106` printed `GREEN 4905ff6a6e60f36c79b7034c4427e5696926ac3e pending: none red: none` at the start and again before this verdict (ev/classify.txt). The owed reds (ev/owed_reds.txt) are all green, so no `## Red checks` answer is due.
- RESULT head: the live PR head read over REST is `4905ff6a6e60f36c79b7034c4427e5696926ac3e` (ev/live_head.txt, ev/HEAD.txt).
- `review_packet.py` refused `head-ready` because its classify read uses GraphQL (HTTP 403 from this session). It still wrote the packet (ev/review-packet.md). I re-read the live checks with `merge_train.py classify`.
- Not re-run: the gate, the mutation table and a full `tests/features.py` beyond the one re-driven mutant at 3378. I cite CI's runs, which are green at this head.
