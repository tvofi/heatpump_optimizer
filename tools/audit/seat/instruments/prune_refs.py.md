# `prune_refs.py`

- `prune_refs.py` — reconciles the remote branch refs down to main plus a few
  development branches at programme closure, archive-as-tags first. When: the
  R9-CLOSURE-BRANCHES step 4 (prune by rule), and any future round's closure.
  Four rules -- keep `main` and any ref whose pull request is OPEN; delete a
  ref already merged into main, and an unmerged `handoff/*` ref whose pull
  request merged (a same-named PR, or the branch of a roster group the roster
  records `done`); enumerate the residue (no PR, or a closed-unmerged one) for
  an individual disposition, archived-and-deleted by default. Refusals: a plan
  that would act on `main`, and any `verdict/*` deletion while `--verdicts-drained`
  is unset (the bus watcher reads those refs). Every tag is created before any
  deletion, and `--archive-scope none` deletes nothing, so no tip is ever
  dropped unarchived; `--dry-run` (the default) prints the plan and writes
  nothing. `--self-test` drives the classifier, the planner, the precedence and
  the ordering offline, then the push arm and `--topic` against a throwaway bare remote.

  Writes by `--via push` (default): archive tags as `<sha>:refs/tags/archive/<name>`
  refspecs in chunks of 100, a read-back of the remote's tags, then
  `git push --delete` in the same chunks, aborting at the first refusal and
  refusing before any delete when a ref lacks its tag at its own sha; zero API
  calls (`--via api` is the old one-write-per-ref arm, 2N for N refs). Keeps,
  beyond the four rules: `claude/*`; `design/` and `design-verdict/` refs of a
  group `--roster-file` records not done; a tip younger than 6 h, a `dispatch/*`
  tip younger than 24 h, and a tip whose age cannot be read. `--topic T` limits
  the plan to one topic's refs (`handoff/T`, `handoff-body/T`, `-rN`,
  `dispatch/*T*`) and refuses it whole when a `handoff/` tip has a `+` line in
  `git cherry` against main or any of its refs has an open pull request.
  A tag the remote holds at another sha (a lease refusal moved the ref after
  its tag went up) is not retargeted: the new tip is archived as
  `archive/<name>.<sha12>` and the delete check accepts either spelling.

  `--lossless` (round 11 closeout) deletes a ref only on proof: its tip is in
  main, or a pull request from it merged or closed and
  `git merge-tree --write-tree main <tip>` returns main's own tree. Every
  other ref is kept as `keep-unproven-unmerged`; it requires `--roster-file`.
  A ref an open pull request names (head, base, a body token) or a live
  roster group names (`branch_of`, a token of its record) is kept as
  `keep-named-by-open-pr-or-group` by every planner: `plan` takes `named` and
  `lossless` with no default, so the default and `--lossless` arms,
  `closeout.py`'s ref step (always lossless) and `--topic` (refused whole when
  a topic ref is named) each state both. `--prepr-receipts` deletes only
  `refs/prepr-receipts/*`, never a branch. The text output ends with one line per
  family: its refs, its deletions and each keep rule's count. The closeout
  dry run is `prune_refs.py --lossless --dry-run --roster-file <roster>
  --prs-file <prs.json>`, its PR file carrying `state`, `headRefName`,
  `baseRefName` and `body`.
