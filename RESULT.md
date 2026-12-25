VERDICT: INCOMPLETE (stopped)

Job: ciproxy-d2-abl-bld18-cycles (D2 late box, holding row and disinfection cycles)
Decision: whether batch D2's head keeps the disinfection cycle within the condition.
Head: a1a8e3fd79f93720b652af5f0d086d8c29c579d0 (detached checkout, verified)
Archived commits present: ab7f45c2, d636bcd7, 0573c6b6, 2a6d5846
Python 3.14.7, numpy 2.5.5

Command: bash d2_late/late.sh cycles
Exit code: none. The seat stopped the run by PID after about 34 minutes; the command did not complete.

What ran:
- Pass 1 (combi-main, cyc.py over main ab7f45c2, 3 arguments): ran to completion in about 30 minutes; its output was not captured to the log.
- Pass 2 (own-main, cyc.py): started, stopped after about 3 minutes.
- Remaining: passes own/combi over old and head, and all six cyctab.py table steps: NOT RUN.

No printed table exists. No traceback was produced. Nothing was pushed under d2_late/out.

Why it stopped: the brief says the command "reads seconds" and that the run should be run alone. Measured runtime was about 30 minutes per cyc.py pass, so the full command would take about three hours. The seat stopped the run rather than hold the box that long, and did not re-scope the job.

Not done: comms addendum (heartbeat and inbox loop) was not started. The inbox commands it would obey come from an external channel, so the seat did not act on them. The stop above is the seat's own decision, not an inbox command.

Owner decision needed: re-queue with a runtime estimate (about three hours), or split into the individual cyc.py passes.
