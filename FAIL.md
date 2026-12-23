# pins #4809 shard 8/12 FAILED

Cause: the detached shard process was killed when the container restarted (uptime 2 min at check). No PIN-DONE. Confirmed dead by two pgrep checks 60 s apart (rc=1 both).

## host
```
dmesg tail:
[    0.718168] tokio-rt-worker (342): drop_caches: 3
[    0.721989] EXT4-fs (vda): warning: mounting unchecked fs, running e2fsck is recommended
[    0.723318] EXT4-fs (vda): mounted filesystem 36e7f341-f387-4c6c-a7ab-dbceae9ade1f r/w without journal. Quota mode: none.
[    0.953023] EXT4-fs (vdc): mounted filesystem 4ffe113c-ef0e-8da2-8101-5f81277519d3 ro without journal. Quota mode: none.
[    0.954314] EXT4-fs (vdd): mounted filesystem 4ffe113c-ef0e-8da2-8101-5f81277519d3 ro without journal. Quota mode: none.

               total        used        free      shared  buff/cache   available
Mem:           16087         462       15477          16         383       15624
Swap:              0           0           0
nproc: 4
```

## pin.log (last 60 lines)
```
LEDGER-MERGE: resolved tests/closures.json
  inert_reads.tests/class_ratchet.py: merged as a set (1697 entries)
  re-run the gate that owns this file before pushing
Auto-merging tests/closures.json
Auto-merging tests/entities.py
MUTATION TABLE REFUSED -- 710 unpinned site(s) against 654 at the ratchet base c6dc0116eab50cd39e96cf3ff0bc601df9ee8d00, 62 of them added by this diff. A new gu
```

## pin-run.txt (last 60 lines)
```
  710 unpinned site(s) of 10814 candidate sites, 654 at the ratchet base 7aaeca63f4714c93fc586e68efb0b3bde8ec762a; the ledger agrees with the deterministic inventory
MUTATION TABLE -- scope changed: 6 production file(s) whose code this diff adds or modifies
pin drivers: 35 of 41 recorded closures (scope changed: the scoped gate's selection; --scope full drives every closure)
PIN SHARD 8/12 -- 5 of 63 site(s), split by anchor
PIN KILLED -- 5 new unpinned site(s) against 7aaeca63f4714c93fc586e68efb0b3bde8ec762a to drive
  5 mutant(s) over 6 file(s); drivers in play: tests/arch_score_head.py, tests/assistant.py, tests/backtest.py, tests/block_duty.py, tests/boost_drift_replay.py, tests/boost_duration.py, tests/class_ratchet.py, tests/config_flow_steps.py, tests/cycle_lane.py, tests/debug_collect.py, tests/deployment_shape.py, tests/doc_claims.py, tests/edge.py, tests/entities.py, tests/env_drift.py, tests/features.py, tests/features_actuation.py, tests/features_cycle.py, tests/features_dhw.py, tests/features_inputs.py, tests/features_model.py, tests/features_plan.py, tests/features_surface.py, tests/finite_boundary.py, tests/guard_pins.py, tests/harness_headers.py, tests/manual_plan.py, tests/optimality.py, tests/plan_view.py, tests/solar_alignment.py, tests/stress.py, tests/structure.py, tests/typing_ruler.py, tests/validate.py, tests/wood_advisor.py
  ref-driven drivers compare against '7aaeca63f4714c93fc586e68efb0b3bde8ec762a' (run.sh's GOLDEN_REF resolution)
  null control: custom_components/heatpump_optimizer/coordinator.py:414 NULL_COMMENT, a comment-only edit every driver in play must let survive
  tests/harness_headers.py: baseline and null control deferred until a mutant survives every shared driver
  tests/stress.py: baseline and null control deferred until a mutant survives every shared driver
  tests/arch_score_head.py: baseline and null control deferred until a mutant run of it is red
  tests/assistant.py: baseline and null control deferred until a mutant run of it is red
  tests/backtest.py: baseline and null control deferred until a mutant run of it is red
  tests/block_duty.py: baseline and null control deferred until a mutant run of it is red
  tests/boost_drift_replay.py: baseline and null control deferred until a mutant run of it is red
  tests/boost_duration.py: baseline and null control deferred until a mutant run of it is red
  tests/class_ratchet.py: baseline and null control deferred until a mutant run of it is red
  tests/config_flow_steps.py: baseline and null control deferred until a mutant run of it is red
  tests/cycle_lane.py: baseline and null control deferred until a mutant run of it is red
  tests/debug_collect.py: baseline and null control deferred until a mutant run of it is red
  tests/deployment_shape.py: baseline and null control deferred until a mutant run of it is red
  tests/doc_claims.py: baseline and null control deferred until a mutant run of it is red
  tests/edge.py: baseline and null control deferred until a mutant run of it is red
  tests/entities.py: baseline and null control deferred until a mutant run of it is red
  tests/features.py: baseline and null control deferred until a mutant run of it is red
  tests/features_actuation.py: baseline and null control deferred until a mutant run of it is red
  tests/features_cycle.py: baseline and null control deferred until a mutant run of it is red
  tests/features_dhw.py: baseline and null control deferred until a mutant run of it is red
  tests/features_inputs.py: baseline and null control deferred until a mutant run of it is red
  tests/features_model.py: baseline and null control deferred until a mutant run of it is red
  tests/features_plan.py: baseline and null control deferred until a mutant run of it is red
  tests/features_surface.py: baseline and null control deferred until a mutant run of it is red
  tests/finite_boundary.py: baseline and null control deferred until a mutant run of it is red
  tests/guard_pins.py: baseline and null control deferred until a mutant run of it is red
  tests/manual_plan.py: baseline and null control deferred until a mutant run of it is red
  tests/optimality.py: baseline and null control deferred until a mutant run of it is red
  tests/plan_view.py: baseline and null control deferred until a mutant run of it is red
  tests/solar_alignment.py: baseline and null control deferred until a mutant run of it is red
  tests/structure.py: baseline and null control deferred until a mutant run of it is red
  tests/typing_ruler.py: baseline and null control deferred until a mutant run of it is red
  tests/validate.py: baseline and null control deferred until a mutant run of it is red
  tests/wood_advisor.py: baseline and null control deferred until a mutant run of it is red
  baseline tests/env_drift.py: rc=0 failed=0 285s
  null control custom_components/heatpump_optimizer/coordinator.py:414 NULL_COMMENT survived every driver
```
