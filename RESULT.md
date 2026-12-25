# ciproxy-d2-abl-bld14golden: D2 build box bld14golden

Decision: whether batch D2's head holds the goldens and the cycle budgets.

VERDICT: PASS

- repo: tvofi/heatpump_optimizer
- head: e48bc98ab600b6470e86c35ee23919665549c082 (detached checkout)
- golden baseline commit argument: 16f9ba1e56280179b2bfe78a1c4fe714b81ffe4c
- command: `bash d2_late/golden.sh 16f9ba1e56280179b2bfe78a1c4fe714b81ffe4c python3` (run from the repository root, detached, log in golden.log)
- python: 3.14.7
- numpy: 2.5.5

## Steps and exit codes (from out/golden.txt)

| step | rc |
|---|---|
| features_cycle here | 0 |
| features_cycle other | 0 |
| env_drift | 0 |

The command completed, so the box's verdict is PASS. No traceback was produced.

## Results

- Cycle runs (out/cycle-here.txt, out/cycle-other.txt): the feature-module cycle checks pass. The two `*-fail.txt` files hold only the log lines `Error fetching weather forecast: Service call requested response data but did not match any entities. Plans continue on the last forecast, marked stale.` They are logged warnings inside a run that exited 0, not failed checks.
- Drift (out/drift.txt): `NO UNCLAIMED DRIFT: 57 scenario(s) checked`, and `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`. The drift run reports 56 fixtures whose values differ from the committed files in value alone (35919 leaves). This is reported only, never failed. Float-bearing fixtures can only be re-recorded in the canonical environment, so these differences are not a failure of this box. Three fixtures are may-drift entries that did not move here: capacity_tariff_15min, confidence_margins, shoulder, and precip_snow, each listed with its claim reference in out/drift.txt.
- The env_drift.py step returned 0; the non-zero exit the brief mentions as expected did not occur.

Files: out/ (golden.txt, drift.txt, cycle-here.txt, cycle-other.txt, cycle-here-fail.txt, cycle-other-fail.txt) and golden.log. Host paths are replaced with `<home>`, `<repo>` and `<tmp>`.
