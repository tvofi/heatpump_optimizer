Question: rule how the R11-D0-SOLVER-BASINS-P2 fix may land. The seven-start DHW seed set at head da351f7544cc6fce0a497e1f112076df6ff9999b closes D0-s1-01 and never ships a worse first space solve, but it needs both of the following, and neither is this seat's to decide:
(1) a raise of `tests/replay.py` COST_BUDGETS owner-2026-10-30-away cpu_ratio (589.6842), because the owner replay reads 573.5948 and 640.3057 (two runs) at main and 1022.8067 at the head on this box (wall 1321.6 s -> 1777.8 s), with no cheaper descent found (below); and
(2) a ruling on `tests/features.py`'s flat-fee null control (block `# --- #1 null control and directional shift at the solver`, check `a flat fee moves no energy INTO either half of the day`), which goes red on the Nehalem kernel at the head and stays green at base on all four kernels. This is carry 1's latent finding surfacing: the fee solve now reaches a LOWER objective (109.347722 against base 109.396637) with more night energy (18.723 -> 19.348 kWh), while the no-fee solve is unchanged (91.208254). Either the check is restated as a property the multi-start can guarantee, or the fix is refused. Editing a required check to make it pass is not mine to do.
The alternative to both is (B), recorded at #4197's stop: D0-s1-01 as an accepted residual at main's five-start set.

Seat: fixer-r11-d0-solver-basins-p2, group R11-D0-SOLVER-BASINS-P2. Base 44bcd608243a2333aecde2f6be61460c67f2bc58, Haswell pinned by cloud-setup.sh unless a kernel is named. The code is pushed to handoff/r11-d0-solver-basins-p2, and the evidence is in its body on handoff-body/r11-d0-solver-basins-p2.

Refusing commands, last lines:

    PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tools/audit/seat/features_block.py --prelude 'from golden import make as _mk_golden, START as _G_START' "# --- #1 null control and directional shift at the solver"
      FAIL a flat fee moves no energy INTO either half of the day — the null control  [day 42.97 -> 41.97 kWh, night 18.78 -> 19.35 kWh under a uniform fee]   (Nehalem; ok on SkylakeX, Haswell, Sandybridge)

    python3 tests/replay.py --fixture tests/replay/owner-2026-10-30-away.json
      FAIL owner-2026-10-30-away.json: cycle_cost  [2 offender(s): cpu_ratio 1023 over its budget 589.7 | loop_cpu_ratio 0.2708 over its budget 0.2154]

Payments tried under the orchestrator's NOTE (CMD 4, mandate 6893738184), each measured at this base:
- Truncated-descent screening and iterated polish (`dev/audit/harnesses/r11_d0_solver_basins.py screen|conv`): neither reaches the winning basin. winter_moderate reads +0.023 to +0.167 above the shipped plan at every K, and flat +0.061 to +0.361.
- A five-start DHW-only placement (thermostat 0.20x and 0.35x in place of the guess and the guess-energy 0.35x start): this regresses wood-coil-unsensed by +0.055895.
- A six-start set (the guess dropped, both thermostat seeds added): cpu_ratio 763.4075 against 640.3057, which fits under the budget on CI's draws. But its first space solve is WORSE than base on the priced-stops scan (-8 degC: 64.0454 against 63.9884; +2 degC: 29.6221 against 29.6212), and it fails the same Nehalem null control.
- Seven starts (base set plus both thermostat seeds): the first solve is equal or lower than base at all 11 scan days and on all 8 probe cells. This is what the head carries.

Architecture score at the head: dS +0.0000 NULL (`python3 tools/audit/archscore/score.py --diff 44bcd60824`).
