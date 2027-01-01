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

`done_why` is the one rule, and it gives the reason. A group reads done only if every carry is answered and at least one is implemented:

- `[implemented: <sha>]`: the commit is on `origin/main` and touches one of the group's `files`.
- `[dismissed: <reason>]`: the reason answers it.
- `[moved: <GROUP>]`: one of that group's carries is a copy of the text: its own text, marks aside, equals it or ends in `: ` and the text (`Routed from <group> (...): <text>`). Words after the text, or a carry that only cites it, are not a copy, so the group reads open. A copy marked implemented settles it, whatever that group's stage; otherwise every copy must be dismissed (with its reason), or still pending while the group can receive a carry (`carry_receivable`). A chain of moves is judged at its last group; a move in a circle settles nothing. A group that finishes with the carry pending turns this one `carries-open` again.

Otherwise the group reads `carries-open`, and `replan` counts it open. `show_roster`, `load_roster_file` and `parse_roster` (for text a reader fetched itself) apply the rule, so read a roster through one of them. A copy under another name is judged by the round most of its group ids name. In a shallow clone, or one without `origin/main`, merged groups read open and one line on stderr says that done could not be checked.

The touch test proves that a commit is near the work, not that it is the work. A batch merge touches the files of every group in it, so name the group's own commit.

To repair a group that reads open:

- A mark that does not prove its group, because its sha is not on main (a squash or a batch re-cut) or is on main but touches none of the group's `files`: `roster_edit.py mark-carry <group> --match TEXT implemented <sha on main>`. The old mark stays before the new one.
- A moved carry pending at a group that finished: answer it at that group, `roster_edit.py mark-carry <that group> --match TEXT implemented <sha on main>` (or `dismissed <reason>`). To pass it on instead, `roster_edit.py append-carry <live group> "TEXT"`, then `roster_edit.py mark-carry <group> --match TEXT moved <live group>`; the old mark stays before the new one.
- No implemented carry: `roster_edit.py record-commit <group> <sha on main>`.
- No `files`: `roster_edit.py set-files`.
