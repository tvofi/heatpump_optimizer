# P-R11: `tests / replay` runs within 15% of its own 30-minute limit

Measured 2026-11-19 on PR runs: passing replay jobs took 1157-1549 s; four jobs (two on #3737,
runs 44533374060 and 44533353860 on other PRs) were cancelled at the 1800 s `timeout-minutes: 30`
while runners were loaded. A cancelled replay reads as red to `gate`, and each retry costs 30
runner-minutes. Options: raise the limit to 45, or cut the replayed days so the job has margin.
The limit is a workflow file, so this waits for round-end triage; meanwhile seats rerun once.
