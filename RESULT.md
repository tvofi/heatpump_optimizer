VERDICT: ANSWERED (form5 rc 0; late rc 2 and joinb rc 2 are answers per the probe README, not faults)

# ciproxy-d2-twotank-main

Measurement: four special days of two-tank houses, main against batch D2's two candidates (form5, late, joinb) and batch D without D2.
Probe ref: refs/heads/probe/job-d2-twotank-main at 4a31ca7b3f59077d98dab4803e0ae6ef89d28a4a (verified before run).
Checkout: main commit bb113e71a625d0147772f1ef50977e09192b802e (full history, unshallowed), with d12_no_worse laid over from the probe ref.
Interpreter: Python 3.14.7, venv built from tests/requirements-ci.txt (pip rc 0).
Processor: Intel Xeon @ 2.10 GHz, 4 vCPU, 15 GB RAM.
Time taken: 1784 s (about 29 min 44 s), run started 11:05 UTC on 2026-12-26 (driver wall clock).

## Command and rc

1. python3.14 -m venv, pip install -r tests/requirements-ci.txt: rc 0
2. ROWS=fourtwo.json NEXT=all bash d12_no_worse/many.sh bb113e71a625d0147772f1ef50977e09192b802e "form5 270a5ff064f180664d48b41365ca7895a426ceb7;late e011c77b1e9962d9863e5f5213a09b49559f4af8;joinb 24cfe160e6850aa6213e76ff8e1c03743f873e92": rc 0 at top level
   - form5: rc 0
   - late: rc 2
   - joinb: rc 2

Per-head exit codes are as the console shows: `=== late rc 2`, `=== joinb rc 2`. Exit 2 is an answer, not a fault, per the probe README.

## Published outputs

- out-form5/ (whole)
- out-late/ (whole)
- out-joinb/ (whole)
- logs/console.txt (whole console text of the run)
- logs/pip.txt (pip output)

Judge nothing, repair nothing. Home paths scanned: none in the published text or the compressed plan files.

## Console text

See logs/console.txt.
