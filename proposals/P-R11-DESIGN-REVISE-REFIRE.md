# P-R11-DESIGN-REVISE-REFIRE

Gap: the board flags `DESIGN-REVIEW OWED` when a design tip has no reviewer, but nothing flags a
`Design review: revise` verdict whose designer was never re-fired. Measured 2026-12-16: two designs sat
on revise with no designer (R11-OWNER-TWO-TANK-COUPLING-COP 2.5 h from 08:30Z, R11-REPLAY-COST-CLASS-RULE
55 min from 10:11Z), found only by an owner question at 11:02Z.

Proposal: a digest line `DESIGNER OWED: <group> revise <n> at <verdict sha>, no dispatch/designer-<topic>
newer than the verdict` emitted by the beat's design reader, disposable like every board line. Null control:
an approve verdict and a revise followed by a newer designer dispatch emit nothing.
Workaround meanwhile: each sweep compares design-verdict/* tips that read `revise` against dispatch/designer-* commit times.
- 2026-12-16 13:00Z: second instance (class-rule revise#2 11:40Z, unfired 80 min); found by a manual roster read, not by the board
