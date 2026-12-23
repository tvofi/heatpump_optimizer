Fix review: merge 4be447b997eb4ed15da2a274957a7c49b31ef61d

bus-nonce: fcfd20362189957a592d99ce041cba6e
pending-ci: gate

Round 1, full scope. Reviewed from a detached worktree at the head; merge base 7aaeca63f4714c93fc586e68efb0b3bde8ec762a.

## Budget raise

Asked for by the orchestrator's inbox note 1. The fail threshold is `rss_attrib_mb` x 1.5. Clean reads and leaks were measured on this seat (`ev/leak_small.txt`): three clean probes per row, then an mmap ballast held through the solve, which `tracemalloc` does not see.

| row | cap | clean attributable, MiB | smallest planted leak red at old cap | at new cap | raise needed |
|---|---|---|---|---|---|
| `summer/1z/space` | 0.5 -> 1.0 | 0.0, 0.0, 0.0 | 2 MiB | 4 MiB (2 MiB read 1.5, on the threshold, green) | by P807(b)'s floor only |
| `summer/1z/space/valve` | 0.4 -> 1.0 | 0.0, 0.1, 0.0 | 1 MiB | 2 MiB | by the floor; P807 records CI reads of 0.0, 0.1 and 0.4 and one red main on this row |
| `summer_negative/1z/space` | 0.5 -> 1.0 | 0.0, 0.0, 0.0 | 2 MiB | 2 MiB | by P807(b)'s floor only |
| `winter_mild/2z/space` | 0.8 -> 1.0 | 1.2, 1.3, 1.1 | 1 MiB, but a clean tree is red in 2 of 3 probes (one at 1.3, one on the 1.2 threshold) | 1 MiB | yes on measurement: the old cap refuses an unchanged tree |

- Does 1.0 still detect a real leak: yes. Every row is red at a planted 4 MiB, and three of four at 2 MiB. Detection given up is about 1 to 2 MiB on the three summer rows. Python-side growth is still held by the unraised traced cap (1.215 to 3.3 MiB on these rows).
- Payments: the body lists one argument, that no code change removes the import-floor noise. I looked for one it missed. Lowering `MIN_RSS_ATTRIB_MB` to fit the rows contradicts P807's stated 1.0. Re-recording does not reach 1.0 on the three summer rows, whose honest reading is 0.0 to 0.1. Dropping the RSS field from those rows makes the memory pass report them unrecorded. None improves the code, so I found no payment owed.
- 1.0 is the floor P807(b) itself names, not a figure chosen to fit; no row outside the four moved. `score.py --diff`, `structure.py` and the other instruments are not moved by the diff.
- The mandate question is the owner's: the gate's log reads `REFUSED: no decisive review by tvofi`. That red alone does not decide this verdict.

## Findings

- With a same-host baseline the absolute sweep budget is no longer enforced: `sweep_budget_verdict` passes a 200x reference ratio when B/A is 1.0, where the base refused anything over 68.54x (`ev/attacks.txt`). A series of pushes each under 5% slower is therefore not refused by the whole-sweep check; the per-scenario ratio table and ceiling remain. The closing "detection against the RECORDED costs" print still quotes the sweep budget as if it applied. Carry: dismissed: P845's binding chooses the same-host comparison, and the per-scenario budgets still bound accumulated growth
- Raising a record to 1.0 also raises the stale-cheap arm: an attributable of 0.12 to 0.28 MiB with a watermark below the recorded 76.3 MiB now reads "cheaper by more than 3.5x" on `summer/1z/space/valve`, where the 0.4 record did not. It needs a host whose probe watermark is under 76.3 MiB; CI reads 132.9 and this seat 96, and both decline the arm. Carry: dismissed: unreachable on CI and on the cloud image, where every such reading is declined as the import floor
- The 1.05 factor is one unretried draw with little room: an unchanged tree read up to 1.0389x here and a planted 10% as low as 1.0520x (`ev/sweep_aa.txt`). A noisy host could redden main falsely. CI's reads so far sit well inside: this head 0.9954x. Carry: dismissed: P845's binding asks for the same-host read, both controls pass, no clean draw failed, and STRESS_SWEEP_BASE_FACTOR allows a re-tune if one does
- `--record-memory` and `--record-budgets` do not apply `MIN_RSS_ATTRIB_MB`, so a re-record can print a row under 1.0 that `load_budget_table` then refuses. The refusal names the row and the floor. Carry: dismissed: fails closed with a message naming the remedy, and the merge into the table is by hand
- The attributable-RSS arm is blind on CI below the inherited watermark: from a parent of about 127 MiB, planted 2 and 8 MiB leaks read 0.0 to 0.2 at both the old and the new caps, and 64 MiB is red at both (`ev/leak_fat.txt`). CI's own log declines 54 of 54 probes. Carry: dismissed: pre-existing and identical at both caps, so this change neither causes nor worsens it
- `traced_peak_mb` on `summer/1z/space/valve` reads 1.12 MiB clean here (1.1 on CI) against a 0.81 record, 8% under its 1.215 threshold. The body's 1% spread is run-to-run, not record-to-host. Carry: dismissed: pre-existing record, untouched here, and deterministic across the probes taken
- Five of my own extra mutants survive the PR's checks: two-dot instead of three-dot in `lane_stress` (CI passes the merge base, where both agree), the `isfinite(base_ms)` and `got_ms > 0` guards in `sweep_budget_verdict`, the `_blind` guard (redundant with the planted 10% check, which fails at a 1.10 factor), and the call site's verdict replaced by `True`. Carry: dismissed: test-side guards the body does not claim are pinned; every predicate its mutation table names is killed

## Evidence

- RESULT mutants: 24 run, 19 killed, 5 survived, control green (`ev/mutants.txt`, driver `ev/tools/`). The driver is mine; it lifts the PR's own check statements by AST. All seven mutants in the body's table are killed.
- RESULT null control and planted slowdown for P845, one box, serial sweeps of 54 scenarios (`ev/sweep_aa.txt`):
  - A/A: 0.9963x, 1.0351x and 1.0389x over the three pairs, all pass.
  - Planted 10% slower solve: 1.0890x, 1.0930x and 1.0520x against the three clean sweeps, all fail.
  - My own light commands ran beside these sweeps, and one `env_drift.py` run overlapped them, so the spread is an upper estimate.
- RESULT CI history: eight recent `CI` push runs on main read a whole-solve median of 0.985x to 0.999x against the baseline beside them (`ev/ci_history.txt`). That is a median, not the new check's sum. This head's CI run read 0.9954x by the new sum.
- RESULT P807(a) end to end: this pull request's own `fast (3.14, 1/4)` job ran `tests/stress.py` (703 s, ok) and passed both new checks. The planner selects `stress.py` for a budgets-only diff and for a `stress.py` diff, and not for a README diff (`ev/scope_e2e.txt`).
- Malformed baselines (NaN, infinite, zero, negative, bool, string) fall back to 68.54x; 1.050 passes and 1.051 fails (`ev/attacks.txt`).
- Figures re-derived at the head: four attributable rows under 1.0 at the base and none now; six traced rows from 0.81 to 0.87; smallest `rss_peak_mb` 76.3; `closure.py selftest` 137 pins; `structure.py`, `comment_ratchet.py`, `tmp_paths.py`, `ref_privacy.py`, `rules_sync.mjs`, `fragments_sync.mjs`, `codeowners_gap.py` and `brief_lint.mjs` all exit 0. `ref_privacy` counts 181 added lines against this merge base where the body has 180 against its own.
- Not re-derived here: `env_drift.py --all` hit my 100 s limit. The diff touches no production, golden or claim file, `VERSION` or notes, and CI's four `fast` shards ran it green in drift mode.
- My driver's P807(b) and P845 mutants and the sweep are reviewer-built, not a finder's; P807 and P845 name no finder harness.
- Class: P807's sites are the `lane_stress` skip and the memory record fields. All three memory fields are dispositioned: attributable floored, traced excluded with a reason, peak never under 76.3.
- Merge: `git merge-tree --write-tree origin/main 4be447b997eb4ed15da2a274957a7c49b31ef61d` exits 0.
- `review_packet.py render` refused `head-ready` and `required-red`, reading classify as unreadable on a GraphQL 403; run directly, classify is readable: `WAIT 4be447b997eb4ed15da2a274957a7c49b31ef61d pending: gate red: none`. Every other context that run owes has finished; `pr-contract` is green, and the only red is `budget-raise-gate`, whose answer is in the body and which waits on tvofi's review.
