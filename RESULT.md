main=ed93672c04138000de371b57df5c5c09f228bab3
w1b=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
VERDICT: incomplete: run 1 had not reached the "same-host sweep CPU" line at the orchestrator's STOP; its per-scenario median is 1.123x, within the 1.414x factor

- Run 1 (w1b tree against main): stopped by this seat in its memory phase, so its remaining checks never ran; no FAIL line up to there.
- Run 2 (null control, main against main): NOT RUN, dropped on STOP. The 1.123x therefore has no null beside it.
- Harness: tests/stress.py and tests/stress_budgets.json of #4850 at 9d6a1e5c622b443bae9488e5c7e483a8c3714ecf, committed locally on top of w1b; GOLDEN_REF=main.
- Baseline commit: ed93672c04138000de371b57df5c5c09f228bab3, 54 scenarios captured in 181 s on this box.
- CPU: Intel(R) Xeon(R) Processor @ 2.10GHz, model 207, 4 cores. Python 3.14.7, numpy 2.5.5, OPENBLAS_CORETYPE=Haswell.
- Reference solve over the sweep: 30.1 / 46.7 / 70.3 ms (min/median/max of 61 samples); 67.0 ms at the start. The box's speed moved during the run.

Verbatim:

    whole-solve CPU: median 1.123x of the baseline beside this run over 54 of 54 covered scenarios, on work the counts vouch for; factor 1.414x
    kernel doubt band: re-solved 5 scenario(s) 3x on both trees in 63.1 s (a worktree of ed93672c04138000de371b57df5c5c09f228bab3); summer/1z/dhw/fuse-cap median 101 ms against 87 ms; winter/1z/space median 76 ms against 70 ms; winter/2z/dhw median 4418 ms against 3907 ms; winter/2z/space median 3165 ms against 2662 ms; winter_extreme/1z/space median 113 ms against 94 ms
