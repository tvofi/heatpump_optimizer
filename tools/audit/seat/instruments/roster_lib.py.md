# `roster_lib.py`

- `roster_lib.py` — shared roster parsing and wave logic (depth, critical
  path, open groups, the branch-to-group lookup), and the one owner of WHICH
  roster: `roster_path` picks the newest `dev/programme/rosters/wave-r<N>-groups.json`
  (at a ref or on the checkout) unless `--roster-path` names one; and of
  WHICH REF: `default_roster_ref` answers the round's roster branch
  `origin/handoff/audit-r<N>-roster` when the clone has it, else
  `origin/main`, with a note whenever that answer may be stale. Import it.
  It has two CLI
  forms, `--self-test` and `brief-lines <roster-ref> <branch>`, which
  `tools/pr/prepr.sh` calls. When: any tool that reads the roster — one
  schema reader, not several. Refusal: no roster where one was asked for
  raises `RosterNotFound`, never a fallback to another round's.
  `brief-lines <roster-ref> <branch>` prints the live consumers and the `enumeration` command
  a fixer's brief and `prepr.sh` show (`consumers_of`, `brief_lines`).

## Derived "done" (rosters from round 13)

A group reads done only if it has a carry and every carry is marked `[implemented: <sha>]` with a commit on `origin/main` that touches one of the group's `files`. Otherwise `show_roster` and `load_roster_file` return `carries-open`. A moved, dismissed or unmarked carry, a sha a batch merge re-cut, and a group with no carry all read open: none names a commit on main. For a re-cut sha, drop the carry, append it again and mark it with the sha on main. A batch merge on main's first-parent line keeps the branch's own commits on main. `done_why` gives the reason.
