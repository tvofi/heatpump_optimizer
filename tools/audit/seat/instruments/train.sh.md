# `train.sh`

- `train.sh` — one invocation shape for `merge_train.py batch`: the seat
  venv first on PATH — an absent venv refuses (naming `seat_venv.sh` to
  build it), it never falls back to ambient python, which on 3.11 refuses
  main's own nested-quote f-strings under `no-copies` — the child python
  unbuffered (`-u`, so a detached caller's log shows stops and SKIP/OVERLAP
  lines in real time), a pidfile refusing a second live train on the same
  state dir, log and exit code under the state dir (`train.log`, `rc`), and
  the recommended set (`RECOMMENDED` in `merge_train.py`: `--overlap`,
  `--approval-carry`, `--skip-bad`, `--free-holders`, `--bot-prs`,
  `--pre-flight`) on by default, each off with `--no-<flag>` (the old
  `--<flag>` spelling is a no-op), `--main-moved-tries N` passed through, the
  mandate from `--mandate`, else the state dir's one-line `mandate` file
  (`--no-mandate` turns it off), the effective set and mandate printed on the
  launch line, and the child run from the repository root when `--checkout` is
  absent (it once resolved to `tools/`). Foreground: the caller
  detaches and owns the schedule. When: every merge queue — the per-session
  scratch drivers this replaces duplicated the invocation, and one session's
  copy ran prepr under the wrong interpreter and refused a clean branch.
  Refusal: a live pidfile (take over only by removing it after checking the
  pid is dead), and a missing, invalid, excessive, expired or moved-head loop lease
  (`--lease FILE` or `--owner-session`, `--end-time` and `--sign-of-effect`,
  with optional `--pinned-head` and `--live-head`/`--head-ref`, or the matching
  `HPO_LOOP_*` variables, validated by `hooks/liveness.py --check-lease` before
  any pidfile or child launch; `head_ref` is read from `origin` via `ls-remote`;
  silence alone never refuses). While running, the train registers its lease in
  `$HPO_STATE_DIR/leases/train-<pid>.json` and monitors it via
  `hooks/liveness.py --watch-lease`, ending its whole process tree through the
  exit trap at expiry (with 1 renewal pass after machine sleep) or on a moved
  head before removing `train.pid` and the lease registration. `--self-test` fails
  closed if `pr_args.sh`'s `pr_bounded` does not take, and drives the refusals
  (including missing/partial/expired/mixed/unguarded leases and moved origin
  heads), live registration and termination on expiry and moved origin head,
  the valid-lease launch, the child argv shape offline, the child's cwd on a
  launch without `--checkout`, and a bare launch's argv carrying no flag.
  `train.sh add <pr> <verdict> --repo R --state-dir D [--verdict-comment ID]
  [--front] [flags]` loads one pull request into that state dir's live train (its next
  batch; `--front`, merge_train.py `add --front`'s, first in it) or, with none live, starts one with those flags over every ready
  pull request (`merge_train.py queue`'s, carry 14); a record pull request is
  `HELD-FOR-STAMP`, rc 0 (the stamp seat loads them in one batch: `merge_train.py sweep
  --stamp`, the stamp step of `.claude/workflows/web-stamp.js`). When: whenever a
  merge verdict is confirmed. Refusal: `ADD REFUSED #<pr> <rule>: <why>` from
  `Train.admit_add` (shape, open, base, carry, row, budget-raise, policy),
  and `one-train` beside a train.sh still closing; a pull request already
  queued is `ALREADY`, rc 0. One fcntl lock (`queue.lock`) orders every add
  against the train's drains and its close; never a second train.
