# r13-find-D3-s1-neon status (non-final)

Model: Gemini (Antigravity seat).
Baseline 6a82475ab1 holds only the s1-twin partial report (231 of 3270 M2 sites driven). No neon findings exist yet.
D3.M2 to M5 not examined by this seat: the 3270-site mutation sweep needs the full source tree and hours of runner time, and this seat did not start it.
Obstacle: the baseline commit is an orphan report tree without the source; no fast copy-on-write runner was run.
Carried forward: all of D3.M2 (3270 sites), M3, M4, M5.

## Resume progress (D3.M2 fork sweep, partial)
Fork-verify sweep over the baseline, per-script result rows in `m2_fork/`. At snapshot guard_pins.py: 798 rows (mostly slow_only/needs_subprocess, i.e. deferred, not answered); features*, features_model, features_actuation partial. No new findings yet. Sweep still running; M3-M5 not begun. Not final.

## Final accounting (resume)
Rows: 1118 across guard_pins, features, features_model, features_actuation, plan_view, manual_plan (killed 200, slow_only 841, needs_subprocess 65, timeout_only 8, survived 2, not_hit 2).
Survivor leads (unconfirmed, not findings):
- dhw_planner.py:1334 BOOLOP (driver tests/plan_view.py, site s1_1020): survived forward pass, not yet confirmed against other killed_by scripts
- optimizer.py:5419 GUARD_OFF (driver tests/plan_view.py, site s1_1933): survived forward pass, not yet confirmed against other killed_by scripts
Obstacles (named, not examined):
- D3.M2: features.py (1327 sites, 21393 units, about 34 decided per 20 min, est >12h) and the other slow scripts not completed at fast-runner speed on a shared 4-vCPU VM; 841 slow_only and 65 needs_subprocess rows need a subprocess runner.
- D3.M3: quiet-window GATE_SCOPE=full GOLDEN_MODE=drift gate not run.
- D3.M4: about 2150 sites unanswered.
- D3.M5: full kill-overlap matrix not taken.
Model: neon-high.
