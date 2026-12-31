# `postmerge.py`

- `postmerge.py` — the bookkeeping after a merge, run by `merge_pr.sh` and
  by the train's landing: the record-issue line (`record_beat.py`), the roster stage
  (`roster_sync.py --apply`; a refusal prints `set-stage owed <group> <merge sha>`),
  and main's suite state (`merge_train.py classify --main`); plus `nonreq`
  marking each non-required red on the pull request's head `INHERITED`,
  `OWNED` or `OWED` against the merge commit's first parent (unreadable reads
  are `OWED`, never skipped green), and `batch-issues` on Track B / joined-batch merges (`## What it holds`), verifying on GitHub that every constituent group's declared issues closed (unclosed or unreadable -> `OWED batch-issues`); the state docs are
  the `plan-beat`'s alone (`beat_jobs.py`), never a second writer here.
  When: automatically after each merge; by hand with `--retry` once an OWED
  cause is gone, which closes the ledger event on a clean run. Refusals: a step
  that fails is printed `OWED <step>: <why>`, opens `postmerge-owed` for the pull
  request and its full merge sha, never undoes the merge, and makes the exit
  non-zero after every step ran. `--dry-run` prints the exact comment and commands.
  The train does not wait on it (R11-TRAIN-THROUGHPUT): `--defer` spools the merge under
  the queue state Q (`--queue-state`, default `$HPO_STATE_DIR`, the beat's S) and `drain`
  runs the spool under one lock: each record's steps once, then ONE `roster_sync.py
  --apply` for the pass under the roster writer lease (no lease or a refused sync leaves
  every record pending and queues no fallback), then the carry detector (`OWED carry
  #<pr> <GROUP> <text>` for a body's `Carry: <GROUP>` item its destination lacks and the
  sync did not refuse), each record to `done/` or `owed/`, and a re-list. Its last lines
  are the `postmerge-drain` board lines `beat_jobs.py` relays (BACKLOG past 10 min,
  OWED after three passes in a row with no sync, OWED per owed record whose ledger
  event is open). `merge_pr.sh` keeps the synchronous form.

## close-group

`postmerge.py close-group [--dry-run] <GROUP>...` closes the issues of a group that reads done (`roster_lib.done_why`, on any round's roster). It holds the rest with the reason, and keeps open an issue that an open group also lists. A pull request's closing keyword closes an issue on GitHub without asking this rule.
