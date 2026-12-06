# probe-reintake-r11-judge-b1: round 11 schema re-intake, judge batch 1

Main c6e70c0b9ca71d907797db0bc0810bc0f5a48e22, baseline 92d38ecb640bd462f2e19c0814d0f0b7df1ee692. Record: refs/heads/handoff/audit-r11-reintake-judge-b1 at dev/audit/rounds/round11/J/reintake1/JUDGE-reintake-b1.{json,md}; checkpoints on refs/heads/handoff-wip/finder-r11-RJ1 (seats/J-reintake1).

- D0-s1-01: verified, medium, P4, open-at-main, gap 1.04297 obj (winter_typical twozone-dhw-24h; 1.06599 winter_moderate); anchor perturbation -> 0.285
- D1-s1-02: verified, low, P11, open-at-main, 1 async_shutdown per unload via tests/harness.py vs 2 under HA order; 12 leaks / 3 alive after 3 NotReady vs 0/0; no surviving single-line production mutation shown (the verifier's one is killed by features.py:31570)
- D4-s1-02: weakened(low), low, P9, fixed-at-main (123db89390), baseline 4 of 72 renders spill (max 8.6 px) -> 0 at main
- D4-s1-04: weakened(low), low, P9, open-at-main, 45 of 1476 slot targets under the floor, 0 WCAG fails, min 41 px (finder 147 / 99 / 17.7 px)
- D5-s1-01: weakened(low), low, I5, open-at-main, setup.md 3 cells / configuration.md 1 cell disagree with topology_layout
- D5-s1-02: weakened(low), low, I5, partially-fixed-at-main (55b537cf5f), denial half 1 -> 0; open: 5 three-path phrases over a 5-row table
- D5-s1-03: verified, low, I5, open-at-main, 1 missing page ('Grid costs', 2 refs)
- D5-s1-04: verified, low, I5, open-at-main, 3 of 3 over-bound rules refused vs 'flagged, not refused'
- D13-s1-01: weakened(low), low, I4, open-at-main, 46 bus-only verdicts + 9 relay duplicates; rounds_mean 2.039 -> 2.197
- D13-s3-01: weakened(low), low, N-vocabulary-drift, open-at-main, exclusion delta 0.0 (job-keyed 0.011, 3 merges)
- D13-s3-02: unreproduced, medium, R11-SELFTEST-TABLE-ADDITIONS, partially-fixed-at-main (11212f8d48, 49cd6a5683), harness void: --exclude IST leaves 186 at 186 (no arm can move it); Carry: D13-s3
- D13-s3-03: verified, medium, N-partial-cost-surface (new), open-at-main, omitted_share 0.893 (9.3x per-merge under-read)
- D14-s2-04: verified, low, N-range-extract-drift (new), open-at-main, 1 bash syntax error per self-test eval of blk1a3
- D14-s3-02: verified, medium, N-reap-lock, open-at-main, 17.00 s reload3 first-job wall (--reap-on-unload 0.03 s); not merged into D1-s3-04 (neither perturbation moves the other)
- D14-s3-03: weakened(low), low, I1, partially-fixed-at-main (1c935b8d8a), production half merged into D9-s1-04 (each perturbation moves the other, 384 -> 0); open: P10 barrier misses the one-line regression (384 loop kernels, replay 5/5 and features 6460/6460 pass)

Leads: 105 reopened (D0-s2); 118, 182-188, 310 stay closed; 209 stays closed; 239 reopened (D11-s2); 260 stays closed; 266 stays closed.
New classes: N-range-extract-drift (nearest N-move-stale-path), N-partial-cost-surface (nearest N-partial-payload-parse).
Note: the first checkpoint carried the D13 GitHub API cache (about 137 MB) into one commit of the wip ref's history; later checkpoints removed it from the tip tree.
No security or privacy matter.

RETURNED 1ae846ba9ae6089e0072f9afc0bf7ead85990da6 refs/heads/handoff/audit-r11-reintake-judge-b1
