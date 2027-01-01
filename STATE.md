# State of fix-r13-replay-home

Work in progress: refs/heads/handoff-wip/r13-replay-home-wip, base 4989674191b5.

Done: one loop double and delivery of recorded rows in tests/replay.py; its checks on units, currency, frozen values, spawned work and booked cost; tools/replay/home_download.py as the one reader; ingest, debug replay and install replay on it; the download keeps settings written in a grammar, last reports and select options and names what it withholds; store scrub, cycle count, cut-off self-tests, diagnosis guard.
Next: dbg_bundle_gen dates, release_speed, card_drift, regret_oracle, r10_scores_envelope, the register's refused rows, contract of the new recorder stub, texts, gate, closures, pins, archscore.
Ruled out: get_significant_states for last reports (it leaves the column out at every release read); a direct SQL query (private tables); raising any budget.
