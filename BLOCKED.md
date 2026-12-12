Question: The approved design's all-off arm (ef2bcb5cc7, kept by design 5c457b70) ships a combi plan whose own published walk falls 17.905 K under its own hot-water requirement. tests/features.py's `combi flux exchange: the joint plan's store meets the hot-water requirement the space side drains ...` is red at 45822d096a and at this head, and green at merge base e6591256. Which ruling applies?
(a) Withdraw the all-off arm when its published walk falls more than 0.05 K under its own requirement. The descended arm meets it on this fixture (-1.013 K), so the check returns green.
(b) Something else the orchestrator names.
Rewriting the check is not offered: it pins a hot-water feasibility guarantee that main keeps.

Seat: fixer-r11-nightly-slow-lane-4183-coldrank-p2, code head 97eede1251 (handoff-wip/r11-nightly-slow-lane-4183-coldrank-p2, parent of this commit).

Refusing command (run from worktrees at this head, at 45822d096a and at e6591256; the prelude is `features_block.py --emit-prelude` of the same span):
  PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py --prelude "exec(open('<prelude>').read())" 'R.section("R10-COMBI-TANK-STORE: the combi store, one node for space and hot water")' 'R.section("R10-COMBI-TANK: the combi store'"'"'s guards and clamps'
Last lines:
  head 97eede1251 and 45822d096a:
    FAIL combi flux exchange: the joint plan's store meets the hot-water requirement the space side drains, and its published DHW and buffer trajectories are one  [worst shortfall 17.904941534886696]
    1 of 21 FEATURES BLOCK FAILED
  merge base e6591256:
    ALL 21 FEATURES BLOCK PASSED

Mechanism, measured by a probe that wraps `_lowest_arm`'s `through` on that block's `_ct_solve` at this head. The shortfall is max(kept[1] - walk[4][1:]), the arm's requirement against its published DHW trajectory:
  off   objective 95.282   shortfall 17.905 K   (space 0.0 kWh, DHW 43.05 kWh)
  both  objective 105.689  shortfall -1.013 K
  SHIPPED off
The all-off arm scores lower while breaching hot water, so the achieved objective underprices that breach on a combi store. It is not a coil or loop defect: the combi house takes the coil-absent path.

On the combi-off-ship ruling's own house (harness `combi`, 0 degC), every arm breaches, main's shipped plan included:
  this head: off 16.93 (25.944 K), both 22.77 (14.988 K)
  main:      both 22.77 (14.988 K), both 17.82 (18.874 K)
So that house cannot separate the arms on hot water, and the ruling's figures did not read this.

Everything else at this head is green and measured:
  - section T1-T7 on four kernels, red on none
  - ten spec mutants killed, NULL survived
  - digests byte-identical to 45822d096a and e6591256
  - env_drift --all: no unclaimed drift
  - withdrawals 0 of 32 on the owner replay
  - entities, doc_claims, features_plan and features_model green
  - this seat repaired two R10-DUTY-SWITCH-PLANNER-PRICE checks that replayed `solves[0]`, which is now the all-off arm's call
The handoff body carries the figures.
