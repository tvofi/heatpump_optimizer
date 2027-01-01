# r13-find-D3-s1-neon status (non-final)

Model: Gemini (Antigravity seat).
Baseline 6a82475ab1 holds only the s1-twin partial report (231 of 3270 M2 sites driven). No neon findings exist yet.
D3.M2 to M5 not examined by this seat: the 3270-site mutation sweep needs the full source tree and hours of runner time, and this seat did not start it.
Obstacle: the baseline commit is an orphan report tree without the source; no fast copy-on-write runner was run.
Carried forward: all of D3.M2 (3270 sites), M3, M4, M5.

## Resume progress (D3.M2 fork sweep, partial)
Fork-verify sweep over the baseline, per-script result rows in `m2_fork/`. At snapshot guard_pins.py: 798 rows (mostly slow_only/needs_subprocess, i.e. deferred, not answered); features*, features_model, features_actuation partial. No new findings yet. Sweep still running; M3-M5 not begun. Not final.
