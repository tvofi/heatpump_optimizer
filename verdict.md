Design review: approve 1c3e7482205e1d29275ba3510ca8de80f360eacd

Round 2, delta review of `git diff a61ccc3c..1c3e7482` (design.md only), judged at base 8a9c9a5e. No full re-review: the delta touches only the seam/driver choice, the hot-file list and the carry section.

Revise point 1 (architecture-unsound, tests/features.py frozen): resolved.
- design.md "Seam" and site-table rows 2855 GUARD_OFF, 2855 CMP_BOUND, 2822 CONST, 2910 CMP_BOUND and the optional 2851/2853 conversion now name `tests/features_surface.py`; `tests/features.py` is off the hot-file list. At base, dev/audit/harnesses/features_freeze.py `home()` sends a span to `MOD2SEAM.get(m, "surface")`; sensor.py and topology.py are in no SEAMS row, so a span reading sensor (const excluded) has home `surface` and condition 3 accepts it in tests/features_surface.py.
- tests/features_surface.py exists at base (2114 lines), is in `case_select.SCRIPTS` (tests/case_select.py:67), and tests/closures.json lists custom_components/heatpump_optimizer/sensor.py in its closure: no new script, no closure/INERT change, no ci_budgets raise. No tests/*budgets*.json caps its line count.
- The prior fixer note (423 RAISE_DEL, mixin subclass contract) is now received under "Carries received".

Notes for the fixer (carried, not revise points):
- design.md "Revise answer" bullet 1 says `features_freeze.py --seam custom_components/heatpump_optimizer/sensor.py` prints `tests/features_surface.py`; at base it prints nothing (exit 0), because `--seam FILE` takes a test script and prints each span's home. The conclusion stands by the module-table default; the body cites `python3 dev/audit/harnesses/features_freeze.py --seam tests/features_surface.py` after the pins land, each new span reading `surface`, and `--check` clean. Carry: R11-MUTPIN-sensor (item seam-cmd)

Round-note probe: vacuous_probe.py reads a code head; this is a design note with no code, so it runs at the fix review.
D12: test-only change, no production line moves; unchanged from round 1.
