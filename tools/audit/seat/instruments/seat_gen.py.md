# `seat_gen.py`

- `seat_gen.py` — the generation token and the session lock. `bump <seat>`
  writes `$HPO_STATE_DIR/<seat>.gen` (`<n> <epoch>`, n monotonic, under a
  flock) and prints n for the replacement seat's prompt. `check <seat> <gen>`
  and `check-env` (`$HPO_SEAT_GEN`, `<seat>=<gen>`; unset passes) exit 1 with
  `SUPERSEDED` when a higher generation is held. The wired writers
  (`roster_queue.py run_queue`, `bus.sh dispatch`, `merge_train.py train_add`)
  call it before their first write, so a superseded seat's lingering job writes
  nothing. `lock [--pid N]` records the session binary's pid (`--pid N`, non-empty
  `HPO_SESSION_PID`, or the first ancestor running `claude`, `antigravity`, or
  `language_server`, never `$PPID`) and its start time in
  `$HPO_STATE_DIR/session.lock`, failing closed (exit 2) on dead or invalid
  caller PIDs and refusing (exit 1, naming both pids) when another live session
  holds it; a gone pid, one naming another command, or a reused pid with a
  mismatched start time is stale and taken over. The resume steps
  (`handover_prompt.py`) and sweep step (0) run it before the first dispatch.
  `--self-test` prints `seat_gen self-test: N checks, 0 failed` and runs the
  named mutants.
