Question: the orchestrator's grant (mandate 6893738184, ruling 2026-12-13) for R11-D12-TWOZONE-LEARNER-P2's budget raise is void by its own condition (a): archscore reads dS -0.0023 WORSENS. Should this group (1) pay coord_footprint +4 back by moving the lower-zone opening out of coordinator.py, which needs a new code pass and a fresh raise ruling, (2) take a ruling that accepts the coord_footprint rise, or (3) be routed elsewhere? Nothing went to handoff/r11-d12-twozone-learner-p2-r2 and no body was pushed.

Seat fixer-r11-d12-twozone-learner-p2-r2. Code 15b2439986, merged with origin/main 448d4ad113 (no conflict) as 4358466476; raise commit f63e958bb7 on top (class_excess_loc 16781, module_excess_loc 21620, seam_cut_total 416, nothing else moved). This ref's parent is f63e958bb7.

Refusing command: `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD) HEAD` at f63e958bb7 (merge base 448d4ad113), last lines:
    Architecture score: dS -0.0023 WORSENS (inadmissible: coord_footprint 2486->2490)
      coord_footprint 2486 -> 2490  -0.0023
Control at the code's own base: `python3 tools/audit/archscore/score.py --diff 2757ee47d5 15b2439986` prints the same two lines, so the merge of main did not cause it.
coord_footprint is "logic statements in the coordinator plus every function handed it" (tools/audit/archscore/vector.py). The code commit adds statements to coordinator.py's `_closed_carrying_lower_zone` (the at-rest opening guard and replace, the LOWER_ZONE_CARRIED add) and `_propagated_slab` (the opening lower zone). Not measured: whether moving that logic into fabric_learning.py (the owner of LOWER_ZONE_CARRIED and `carried_lower_zone`) as a function that takes no coordinator would pay it; that is a code change outside this seat's brief ("nothing wider").

Measured at f63e958bb7 (all green, for whoever resumes):
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED (with the raise). Before the raise: FAIL class_excess_loc 16781 > 16759, module_excess_loc 21620 > 21597, seam_cut_total 416 > 415, so the measured values equal the grant's.
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: ALL 190 FEATURE CHECKS (MODEL SEAM) PASSED.
- Finder's harness dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py (sha1 d655732a024e199dd1ecebfa1b1fa5c13dbb1349) --power 1.43, arm indoor_no_lower house_scale: base 448d4ad113 0.8904 (--cycles 24) / 0.9815 (--cycles 96); head 1.0000 / 1.0000. Null control, arm indoor: 1.0000 / 1.0000 at both.
- Companion dev/audit/harnesses/twozone_lower_carry.py (sha1 42eb8b5c03166d03c78ba91ff947757badbeb2bf) --cycles 192 --no-oracle-slab --power-entity, cell no_lower: base house_scale 0.9005 slab 26.397 (true 27.347); head 1.0002 slab 27.414. Null control, cell lower: 1.0000 slab 27.347 at both. The head's no_lower min_scale is 0.7910 against the base's 0.8266: the slab first-seed transient the previous seat's BLOCKED.md routes, not built here.
- `mutant_run.py --probe --diff 448d4ad113...HEAD --mutant '<m>' --cmd 'python3 tests/features_model.py'` (PYTHONPATH=tests/hastub):
    PROOF custom_components/heatpump_optimizer/coordinator.py:5790 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/coordinator.py:1119 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
  The thermal_model.py:4162 CONST_SWAP probe was stopped at this stop.

Routing (unchanged from the previous seat, not built): the slab first-seed transient (slab_keep.async_first_seed, #4239's seam, class #3760) and Carry 1 (#3760: sweep/probe scripts not reachable) go to findings routing.
