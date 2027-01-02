done
Not measured / not run:
- Live Antigravity % used (no tool access); owner screen reads requested at 20:00Z and 00:00Z to calibrate Pro:cheap burn (0.588%/0.294% per seat-h are guesses).
- Per-branch product file/line counts of G16/G18/G21/G22/G23/G24/G25/G27/G31 vs refs/heads/handoff-wip/r13-hold-ledger-joined2 (2f84075bd919) are not run here; batch split is provisional until join time.
- Measured Opus review duration distribution is unavailable; 0.75/1.5/2.5 seat-h verdict buckets are guesses.
Delivered:
- Two-page plan (usage-plan-0102.md, 128 lines) covering items 1-6: 29.00 h hour-by-hour table (30 slices, 99.75 Pro + 93.25 cheap seat-h, 100.0% at Sun 20:45Z), value priority order, build-ahead table (R13-NZONE-ACTUATION sans thermostat seam), post-reset split to Wed 00Z (lead-wake budget finding: 0.27 pts/h avg), Opus verdicts/h at 2.6 pts/h (13.75-14.69 seat-h/h -> 5.5-19.6 v/h depending on review size), risks/signals, and 3-option comparison recommending Option C.
- Key corrections captured: hpo-burst runs to Mon 09:00Z (not Sun); Mon 00Z-Wed 00Z Account A allows 13 pts / 48 h = 0.27 pts/h, requiring batched lead wakes.
- Verified with zero errors (all rc=0):
  - logs/calc_plan.log (rc=0)
  - logs/open_groups_audit.log (rc=0)
  - logs/verify_plan.log (rc=0, max_err=0.065%, final_calc=100.00%)
  - logs/hygiene_check.log (rc=0)
