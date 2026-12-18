# P-R11: CI-priority step is skipped on every sweep ("priority unreadable")

Observed 2026-11-19: every CANCEL-SWEEP line ends `priority unreadable`. Reproduced:
`cancel_superseded.py sweep --dry-run --priority` prints
`priority rule unreadable: no dev/programme/rosters/wave-r<N>-groups.json at origin/main`.
`roster_lib.show_roster` is given the tools root and the default roster ref and finds no roster
file there, so `priority_pass` returns before it builds a plan. Effect: a queued critical-path or
hotfix run (#3806, 14 of 20 jobs queued behind 58 runs) gets no priority line, and the summary
gives no count of what it would pause.

Proposed: resolve the roster the way `ci_priority.tier` callers elsewhere do (round roster ref,
repo root rather than the tools dir), and add a self-test that fails when the rule cannot be read
at origin/main. Whether `priority_cancel` stays false is the owner's setting and is not part of this.
