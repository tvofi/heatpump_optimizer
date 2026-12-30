STOPPED

# brc-pins2-2 -- shard 2/6 of the new-site pin run (stopped by the orchestrator)

VERDICT: INCOMPLETE (stopped). The orchestrator sent STOP after shard 4 reported the same red baseline; this run drove no site.

Tree: ff5653914737eb098b188cf9931dfa50e7ae45cc (detached). Base N = merge-base origin/main ff5653914737eb098b188cf9931dfa50e7ae45cc = a5b4956115a9a399e00bf0a157b2f22779569653.

Command:

    python3 tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --pin-killed --shard 2/6

rc: none. The process was ended by its PID after the STOP; the script did not exit on its own, so no exit code exists.

Counts:
- sites in shard 2/6: 26 of 160 (173 unpinned of 13363 candidate sites; 13 at the ratchet base)
- sites driven: 0
- killed: 0
- surviving: 0
- not run: 26 (none reached a mutant)

What the run established before it was stopped:
- It started; it did not refuse. Scope changed: 48 production files, 42 of 42 recorded closures as pin drivers.
- Null control custom_components/heatpump_optimizer/comfort_band.py:82 NULL_COMMENT survived every driver that was run for it (tests/env_drift.py rc=0, failed=0, 374 s).
- Baseline red, each reported by the script as INCONCLUSIVE:
  - tests/typing_ruler.py: rc=1, failed=1. Errors grew by 2 (recorded 0, measured 2); by_code[no-untyped-call] grew by 2; the pinned census under HPO_TYPING_PYTHON exited 1 (/opt/hpo/venv-ha/bin/python).
  - tests/guard_pins.py: rc=1, failed=1, IndexError: tuple index out of range.
  - tests/config_flow_steps.py: "an install from the full initial walk: no untouched page reloads" reloaded ['building']; the null control reloaded ['tuning', 'building'].
- Drivers deferred behind these baselines: arch_score_head, assistant, backtest, block_duty, boost_drift_replay, boost_duration, class_ratchet, config_flow_steps, cycle_lane, debug_collect, deployment_shape, doc_claims, edge, entities, features*, finite_boundary, guard_pins, harness_headers, manual_plan, optimality, plan_view, setup_check, solar_alignment, stress, structure, typing_ruler, validate, wood_advisor.

Not established here: whether the three red baselines are real defects in the tree or an environment fault on this box (the typing census runs under a venv at /opt/hpo/venv-ha that this box may not match). No judgement is made on that. The tool wrote no survivor or killed verdicts in this run.

Carry: none of the findings above is a survivor; the red baselines are for the owner's gate, not for this shard. Carry: dismissed: the run was stopped before any mutant was driven.

Full log: log.txt at the root of this ref.
