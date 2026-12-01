Design review: approve e71dd640e2975ba6f9883d33c985bc029cc33959

Delta review (git diff ab9aa691a7 e71dd640e2), round 2 after revise 1efb5fb934. Read from a detached worktree at e71dd640e2. The finder's harness was re-run at the base the note names, 39c91a61a1.

Revise point 1 (harness): resolved. Carry 20 is now settled on `dev/audit/harnesses/r11_honest_dhw_runs.py combi`, and the note quotes its three lines. Re-run here at 39c91a61a1 on Darwin arm64 (numpy on Accelerate, `PYTHONPATH=tests/hastub:custom_components:tests`), the three lines match byte for byte: combined 0, 0 and 1, worst gaps -0.986, -1.014 and -1.010 K, dhw_kwh 30.42. A probe calling `_combi_solve(0.0, False)` with `low()`'s own rule counts only step 21: space 0.999998925565067 kW, hot water 0.0, shortfall 1.074e-6 kW, neighbours 2.312691, 1.625252, 0.999999, 4.999999, 5.0. At a slack of 1e-9 or 1e-6 the count is 1, and at 1e-5 it is 0, as the note states. The note names the floor (1.0 kW, the fixture's `min_electrical_power`) and the running rule (`MIN_RUNNING_DRAW_KW`), withdraws the round-1 spike's 0, and settles on the finder's 1, which is a space-only step at the floor within solver tolerance. Evidence-plan item 1 now prints `low()`'s count, with each counted step's index, hot-water draw and shortfall, beside the refused kWh, so the arm and the finder's count agree by construction. This box ran on Darwin only and did not re-run on Linux. The Linux control figures (112.09, 112.22 and 112.15 kWh) are carried as the note's own, and n3 already requires a `--kernels` re-run before any figure is quoted.

dr1: resolved. The citation is re-pinned to tests/features.py:99194, and that line at 39c91a61a1 holds "stages after the commit move it".
dr2: resolved. Carry 21 is now worded as the stop that the owner's 2026-11-30 ruling asks for on a second owner, routed `decision: owner`, with the 0-of-4 start figure and the four pinned checks.
dr3: carried as the note's n4 (credit Bankaifan and pull request 3529 in every commit message and body). Nothing more is owed at design stage.

The new n5 (`low()`'s 1e-9 slack sits below solver tolerance) is a sound carry for the fixer. No other part of the note changed.

Seat tokens: the harness reports none for this seat.
