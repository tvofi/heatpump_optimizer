# Result: fix-4779 (mermaid 12.4.1 to 13.0.0) -- no change needed, no handoff

PR #4779 at e00b0b95e43902221b35c00018bf058c5c795b46 passes the scoped gate on current main with no change. No `handoff/r12-fix-4779` or `handoff/r12-fix-4779-pre` is pushed, because there is nothing to repair.

**The script that failed in the stand-in is not identified.** `ciproxy/4779-e00b0b95` RESULT.md keeps only the last 60 lines of its log, which do not name it, and its red did not reproduce on the identical tree. One green rerun does not say whether the cause was a flaky check or that box; the full log, `3a-run.log` on the stand-in's machine, would name the script if it still exists.

## Runs

Command: `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=<base> ./tests/run.sh`

| run | base | merged tree | result |
|---|---|---|---|
| stand-in | 733cc7fc | 6fa3b1ce4aa35c575bc1e3d2b2521731c18afb1f | rc=1, 1 script failed |
| rerun, the same tree | 733cc7fc | 6fa3b1ce4aa35c575bc1e3d2b2521731c18afb1f | rc=0 |
| current main | d92805c868dc0cd558f0b95c643a9781fc9f41a7 | PR head merged, no conflict | rc=0 |

Current main (d92805c8):

```
MODE: SCOPED -- 2 script(s) run, 42 scoped out.
[19:50:17] ok     python3 tests/env_drift.py --claims-only d92805c868dc0cd558f0b95c643a9781fc9f41a7 (1s)
[19:50:21] ok     python3 tests/closure.py selftest (4s)
[20:12:16] ok     python3 tests/entities.py (1315s)
[20:16:03] ok     python3 tests/doc_claims.py (227s)
[20:16:09] ok     python3 tests/layout.py (6s)
[20:19:46] ok     python3 tests/harness_headers.py (217s)
ALL 3259 ENTITY CHECKS PASSED
ALL 478 checks PASSED
ALL 112 HARNESS HEADER CHECKS PASSED
6 TEST SCRIPT(S) PASSED; 40 SCOPED OUT AND NOT RUN
rc=0
```

The stand-in's tree (6fa3b1ce):

```
[20:20:07] ok     python3 tests/env_drift.py --claims-only 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0 (0s)
[20:20:12] ok     python3 tests/closure.py selftest (5s)
[20:39:37] ok     python3 tests/entities.py (1165s)
[20:43:24] ok     python3 tests/doc_claims.py (227s)
[20:43:30] ok     python3 tests/layout.py (6s)
[20:46:44] ok     python3 tests/harness_headers.py (194s)
ALL 3256 ENTITY CHECKS PASSED
ALL 476 checks PASSED
ALL 112 HARNESS HEADER CHECKS PASSED
6 TEST SCRIPT(S) PASSED; 40 SCOPED OUT AND NOT RUN
rc=0
```

Disclosure: in the current-main run, two extra `tests/doc_claims.py` runs (the merged tree and plain main, both 478 checks passed) overlapped `tests/entities.py`, which takes the exclusive lease. It passed regardless. Nothing else of this seat's test work overlapped the rerun.

## What the gate does not cover

- The gate reads mermaid's version pin and lockfile, not the package. Checked by a one-off probe: `npm ci --ignore-scripts` over the PR's lockfile installs, and the two files `pages.yml` copies (`dist/mermaid.min.js`, `LICENSE`) are present.
- Rendering, by the same kind of probe in headless Chromium over every mermaid block in `README.md` and `docs/*.md`: 6 of 6 render under 12.4.1 and 6 of 6 under 13.0.0. A planted malformed block is refused by both. Visual layout was not compared, and the built site page was not loaded.
- `docs/img/readme/mermaid_figures.json` still records the README figures as drawn with 12.4.1. That is true of those PNGs, and no check compares it with the pin.

## Next step

Re-run the stand-in on #4779 at its current head, and keep the failing script's name if it is red again.
