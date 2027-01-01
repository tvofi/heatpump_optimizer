# `seat_name.sh`

- `seat_name.sh` — sourced by `pr_args.sh`, `delivery_row.sh`, `hpo_exec.sh`
  and the session-start hook: `seat_name <base>` sets `SEAT_WHO` to what
  `tools/ci/seats.py name` gives, the base and the session's hash. When: never
  by hand. Refusal: none. A `seats.py` that is absent, fails or is silent for
  a few seconds gives the plain base and one `seat name:` line on stderr;
  the caller's work goes on, and `seats.py` counts the commit `missing`.
