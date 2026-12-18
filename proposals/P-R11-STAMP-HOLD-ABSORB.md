# P-R11-STAMP-HOLD-ABSORB (round-end instrument triage)
2026-12-13 05:03Z: the v10.4.4 stamp's push was refused because main moved under it. The selftest-absorb bot automerged #4269 (86138154) while refs/heads/stamp-hold (fd771dca) was set. The hold stops the merge train but not selftest_absorb's own automerge. Cost: one stamp rerun (flush again: record PR, wait_gate), about 30-60 min.
Proposal: selftest_absorb.py (or its workflow) checks refs/heads/stamp-hold before enabling automerge and defers while the hold ref exists. Self-test: a fixture hold ref makes it skip.
Second instance 2026-12-13T05:32:21Z: hpo-ledger[bot] pushed 'ci: record nightly kills' (9473f085) directly to main during the stamp hold; the stamp rewrote its notes and re-ran. Both bots need the hold check.
