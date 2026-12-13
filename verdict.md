Fix review: merge ba3bdb83d9a54e3dfc1ac367a6bfe29fc89d0b5b

bus-nonce: 7ccb4e362b2fb3570a5a05ef6f48ee5a
pending-ci: gate

Round 3: a delta review over 9ab696b61328496cbb209f7e0d8e518fb92ad02f, whose verdict blocked on `tests-red`: the features freeze refused `tests/features.py` at 106243 lines, one above the merged manifest's 106242.

## Scope

The packet's `## Review scope` reads `delta`. The delta has three commits:
- `3efff1e266`: the fixer's merge of origin/main `98f4f5e892` (#4175). Git conflicted only in three test files: `tests/config_flow_steps.py`, `tests/golden/claimed_drift.txt` and `tests/golden/config_flow.json`. The ledger driver resolved `tests/structure_budgets.json`. The production files in #4175 (`config_flow.py`, `coordinator.py`, `strings.json`, the translations) merged as plain merges, with no hand resolution (`git show --remerge-diff 3efff1e266`).
- `a265e030f9`: a change to `tests/features.py` only.
- `ba3bdb83d9`: a no-ff merge whose tree equals `a265e030f9`'s tree (`ef4955cc4b`), so it adds no change.

This PR's own delta has no production (`custom_components/`) change, so the review does not widen.

## Block resolved (r2, tests-red)

- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/features_freeze.py --check` at the head prints `FEATURES FREEZE: HOLDS (0 refusal(s))`. `tests/features.py` has 106242 lines (`ev/features_freeze_head.txt`).
- `tests/features_frozen_budgets.json` is unchanged in the delta, so the manifest was not raised.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` prints `ALL 3084 ENTITY CHECKS PASSED`. That includes the freeze check and its null controls (`ev/entities_freeze_lines.txt`).
- `PYTHONPATH=tests/hastub python3 tests/features.py` prints `ALL 6489 FEATURE CHECKS PASSED` (`ev/features_head_tail.txt`).

## Findings

- Note: root-cause-unanswered: tests / fast (3.14): `tests / fast (3.14, 3/4)` (job 151115318357) went red at this head after the body was written, so the body does not answer it. It fails `tests/features_plan.py` with `1 of 305 FEATURE CHECKS (PLAN SEAM) FAILED`, on "T3: a self-pricing loop that does not converge withdraws the all-off arm; the descended arm ships" (`max |priced - published coil read| 1.1728 K over 96 steps`; `ev/ci_fast3_failures.txt`). The runner was an AMD EPYC 7763. Main's push run of the same shard at `98f4f5e892` was green on an EPYC 9V45. T3 is main's check: it came from #4183 by 1ec3eb4d25, and this PR does not change it. The check drives `optimizer.py`, which reads no `hybrid_source` key. This PR's `entry_config.py` adds only four fields that default to off. The failure did not reproduce: `cloud-setup.sh --kernels python3 tests/features_plan.py` reads `ran SkylakeX Haswell Sandybridge Nehalem; red on none` at the head (305 checks) and at main (303) (`ev/plan_head_kernels.txt`, `ev/plan_main_kernels.txt`). OPENBLAS_CORETYPE=Zen loads the Haswell kernel here. This red is in the owed set, and the relay refuses this verdict while it stands. A re-run at this head decides whether it is nondeterministic. Carry: dismissed: not reproduced at head or main under any of the four kernel classes; main's check, not reachable from this PR's diff; the relay's red refusal and a re-run at this head decide

## Evidence

- Head measured: `ba3bdb83d9a54e3dfc1ac367a6bfe29fc89d0b5b` (`ev/HEAD.txt`), the live head by REST `pulls/4273`.
- Merge base and origin/main are both `98f4f5e892`. `git merge-tree --write-tree origin/main <head>` exits 0 (`ev/merge_tree.txt`).
- `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched in the three-dot diff.
- Reclassification (`a265e030f9`): it moves rows only. It removes the `dict.fromkeys` entry and adds `hybrid_source_cost_entity` to the "a measurement InputReader reads" group and `hybrid_source_availability_entity` to the "a status flag read as on or off" group. The production code matches each new group: `hybrid_source.py:192-193` reads availability through `reader.read_bool` and cost through `reader.read`.
- Reviewer's mutants on the reclassification, each run as a full `tests/features.py` in a fresh worktree at the head (`ev/mutant_avail.diff`, `ev/mutant_cost.diff`; output in `ev/mutants_reclass.txt`). Both were KILLED, for the reason the check states:
  - Dropping `hybrid_source_availability_entity` from its group fails "every slot accepting a commandable domain is a driven writer or a named reading" with `unclassified ['hybrid_source_availability_entity']`. The census null control fails too.
  - Dropping `hybrid_source_cost_entity` fails the same check with `unclassified ['hybrid_source_cost_entity']`.
- Hand-resolved hunks of `3efff1e266`, checked against #4175:
  - `tests/config_flow_steps.py` `_PREDICATE_PAIRS` keeps both the "hybrid source" and the "COP sensor" rows. `tests/config_flow_steps.py` prints `ALL 887 checks PASSED` (`ev/cfsteps.txt`).
  - `tests/golden/config_flow.json` carries both sides. Keys `heat_pump_cop_entity` / `cop_learning_enabled` appear 9 / 7 times, as on main, and `hybrid_source_*` is present. `golden.py --only config_flow` prints `ALL 1 GOLDEN SCENARIOS UNCHANGED` (`ev/golden_cf.txt`).
  - `tests/golden/claimed_drift.txt` keeps this branch's `config_flow` line and drops #4175's, which is what the driver's `MERGE-CLAIM: refused` asks for. Its counts were re-derived from the fixture: the find_setting options are plain 216 -> 217 and seeded 245 -> 253, from main `98f4f5e892` to the head, matching the claim.
  - `env_drift.py --all` prints `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE` (`ev/env_drift_tail.txt`).
- Structure, re-derived at the head: main `98f4f5e892` records `class_excess_loc` 16778 and `module_excess_loc` 21581, and the head records 16788 (+10) and 21637 (+56), as the body states. `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED` (`ev/structure.txt`).
- Architecture score: `score.py --diff 98f4f5e892 HEAD` prints `Architecture score: dS -0.0052 WORSENS (inadmissible: coord_footprint 2486->2495)`. The dS and the +9 match the body. The body's absolute `2488->2497` was taken against an older base. The mandate approval is the orchestrator's, owed at this head.
- Carry: item 9cdf6c3d (R11-OUTSIDE-HYBRID-SOURCE-P3C) has the same item id as at r2, so its text is unchanged. It reads as resolved on `origin/handoff/audit-r11-roster` (packet `carry_audit`: 7 routed, 0 unrouted).
- `vacuous_probe.py` (proto/vacuous-probe) against base `98f4f5e892` prints `VACUOUS-PROBE: PASS -- 5 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- D12: the delta adds no production line. r1's matrix, which the r2 verdict confirmed, stands.
- CI (`ev/classify_poll.txt`, `ev/head_checks.txt`): `merge_train.py classify ba3bdb83d9 --pr 4273` read `WAIT ba3bdb83d9a54e3dfc1ac367a6bfe29fc89d0b5b pending: gate red: none` (rc 3) on every poll from 15:09 to 16:04 UTC. The verdict is returned with `pending-ci: gate`.
  - `tests / fast (3.14, 3/4)` is red; see `## Findings`.
  - `budget-raise-gate` is red, as the body's `## Red checks` predicts, until the raise is approved.
  - `gate` (job 151115373567) is the edit-event gate. It defers: `FAIL run(s) [49124909240] at this head are still being judged`.
  - `tests / replay` is red with `FAIL synthetic-dhw-only.json: cycle_cost [cpu_ratio 2.489 over its budget 2.084]` (`ev/ci_replay_failures.txt`). The same CPU-ratio check was red at r2. `tests / replay` is not in the `merge_train.py owed-reds` set, so it is neither answered nor a block.
