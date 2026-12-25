head=89353a42082ee0e147c8254abe4f62db3a9b188d
main=771c3df73733c612609bb6238f1ded5aebdfcc47
VERDICT: PASS

Job: ciproxy-cardbatch-89353a42-mutation. Ran tests/mutation_table.py exactly as tests.yml's "Drive the table over what this diff tested" step runs it:
  python3 tests/mutation_table.py --scope changed --base origin/main --max 10 --jobs 3 --budget-minutes 120
with PYTHONPATH=tests/hastub, homeassistant never installed, origin/main pinned to 771c3df. Nothing else was run.

Commands (rc, seconds):
  mutation_table.py rc=0 seconds=~5300 (detached run; wall clock)

Unpinned sites (the ratchet's exact count, from the table's first line):
  before (ratchet base 771c3df, main): 515 unpinned of 11576 candidate sites
  after  (head 89353a42):              474 unpinned of 11576 candidate sites
  The ledger agrees with the deterministic inventory at both ends.

Mutants: 10 over 60 production files; 0 survivors of 10 evaluated (0.0%, cap 20.0%). Killed by: guard_pins, features_model, features_surface (x4 incl. narrative/valve_store/scenario_savings), open_meteo, features, features_cycle, plus the table's own refusal checks.

FAIL lines: none.

Notes (not failures):
  - 7 drawn sites hold a survivor_triage mark in tests/entities.py, which is not one of their drivers; the table flags this and does not count them killed.
  - 10 mutant(s) rewrite a line a ledger row pins; those rows are hidden from those mutants' trees (invalidated_rows).
  - Null control (comment-only edit at dhw_charges.py:32) survived every driver in play, as required.
  - Most drivers were LAZY AND NEVER RUN or DEFERRED AND NEVER RUN: no mutant turned their run red, so their baselines were not read here. The table states this; it is not a pass for them.
  - The run took about 90 minutes of wall clock, over the brief's 40-minute bound; the table's own --budget-minutes 120 schedule was used as CI does.
  - Full log: mutation-table.log beside this file (host paths replaced with placeholders).
