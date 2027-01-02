status: partial (vector.py baseline cancelled after 120s; translations/*.json and unmerged branches not inspected)
base: 2f84075bd919e20df1bef111db879414b2e34b6d (handoff-wip/r13-hold-ledger-joined2)
roster: origin/handoff/audit-r13-roster (846b108c502c)
target: refs/heads/probe/agy-one-fact-one-owner
files: ONE_FACT_STUDY.md, DUPLICATES.tsv, RESULT.md, logs/receipt.txt
counts: 50 rows (7 active_drift, 29 uncompared_copy, 4 absent_on_base, 4 already_checked, 6 excluded_distinct_fact)
top_drift: dhw_heating_active >0.1 vs 0.05 (optimizer.py:6202); DAYS_PER_MONTH 30 vs 30.4 (price_tiles.py:89, card.js:15044)
top_drift_2: HOLD_MODULES extra pump_mode (G29, product_reads.py:61); OPTION_KEYS missing CONF_COMBI_STORE (product_reads.py:53)
top_drift_3: PLATFORM_LIST vs P6_CONSUMER_MODULES/USER_PLATFORMS; 13 services.yaml step diffs; issue-closing regexes
g29: derive HOLD_MODULES from census.d16(repo_root); treat round4 D6 claims.json/md C35 as historical evidence
absent_on_base: setting_ranges.py, wishes.py, input_rank.py/GAIN_ORDER, card PLAN_STALE_* constants
verify_cmd: python3 verify_study.py
verify_rc: 0 (224 citations checked, 0 citation errors, 0 hygiene errors)
verify_log: logs/receipt.txt
vector_cmd: PYTHONPATH=tests/hastub python3 tools/audit/archscore/vector.py .
vector_rc: cancelled (no output after 120s; no vector numbers guessed)
