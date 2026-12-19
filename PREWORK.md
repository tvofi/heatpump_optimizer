STATUS: READY

# Pre-work for #4594 (D9-k3-5): no gate memory channel sees retained growth per solve

Base: origin/main 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34.
Code head measured: 02f59352a47594c701577afb0e35940feea653a0 (every later commit only adds or edits this file).

## What changed

- `tests/stress.py`: a retention arm in the memory pass. It runs as the `--memory-retain <json>` subprocess mode, `_memory_retain_main`. It runs `RETAIN_WARMUP_SOLVES` (200) untraced solves and `RETAIN_TRACED_WARMUP` (180) traced solves of one scenario in one interpreter. It then takes the least-squares slope of tracemalloc's traced current over `RETAIN_WINDOW` (60) solves (`retained_slope_b_per_solve`). Last, it takes the slope of `RETAIN_PERTURB_WINDOW` (30) more solves while `HeatPumpOptimizer.optimize` retains `RETAIN_PERTURB_BYTES` (2048) per call. `retention_readings` launches it. The parent judges both slopes with `retention_over_budget` against `RETAIN_BUDGET_B_PER_SOLVE` = 10 MiB / 52,560 = 199.5 B/solve, which is B4 of `dev/governance/dimensions/criteria/D9-criteria.md`. The scenario is the cheapest recorded row by `ratio` (summer/1z/space today), the same rule as the interned-fill check. Four checks are added: the probe ran; the perturbation reads over B4; the optimize() call count equals 200+180+60+30; the clean slope is not over B4. The arm runs only in check mode. It is submitted to the memory pass's pool before the one-solve probes, so it overlaps them.
- `tests/cycle_lane.py`: the `_inline_run` docstring now says the replayed traced pass cannot see a solve's retained bytes, and that the stress retention arm meters them. The replay stays: the issue offered "stop replaying ... or meter the solve's retention separately", and this takes the second option. Without the replay the lane's coordinator channel reads 110886-112030 B/cycle (row `cycle_lane_*_noreplay` below), more than its 16384 floor. Dropping the replay would mean re-recording `tests/cycle_budgets.json`, which this seat may not edit.
- `dev/audit/harnesses/d9_retention_arm.py`: the companion harness (fixer.md step 3). The finding's harness reads the one-solve probe, which this fix leaves alone. INERT by the `dev/audit/harnesses/` prefix. It has no EXPECTED RESULT header, so `tests/harness_headers.py` does not run it.

Alternatives considered: (1) a lower `MEMORY_BUDGET_FACTOR` on the one-solve probe. It cannot work: the smallest leak the probe sees is 188,744-199,229 B/solve, about 950x B4, and a probe in a fresh process reads a peak, not retention. (2) Untraced warm-up only, no traced warm-up. The clean slope read 334-427 B/solve (3 draws, 400 untraced + 10 traced), over B4, so the gate would be red on a clean tree. The excess follows the start of tracing. Bounded caches turn their untraced entries over for traced ones; one snapshot diff named scipy constraint and line-search arrays, threadpoolctl symbol names and attribute-name f-strings. It decays with traced solves only.

## Harness: before and after

The finding's harness is `retain.py` from `r12pre/find/D9-k3` (`harnesses/mem/retain.py`, sha1 in Figures). It was run from a worktree root with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub`.

| reading | base 346ae68de9 | head e04d8b767f |
|---|---|---|
| probe_leak2k_verdicts | pass, pass, pass | pass, pass, pass |
| probe_pos1m_verdicts | traced, rss_attrib+traced, traced | traced, traced, traced |
| probe_traced_delta_leak2k_minus_null | 0.010 MiB | 0.003 MiB |
| probe_min_detectable_leak_per_solve | 199229 B | 188744 B |
| slope_null / slope_leak (solves 1-60 after 200+10) | 382.0 / 2437.4 | 404.5 / 2406.5 |
| slope_null_late / slope_leak_late (solves 181-240) | 1.5 / 2113.4 | 47.1 / 2155.0 |
| cycle_lane_leak_retained_b_per_cycle | 2427 (ok; traced pass 0 optimize calls) | n/a, flat by design |

Flat at both ends by design: the fix does not touch the one-solve probe.

Companion, `dev/audit/harnesses/d9_retention_arm.py`, run the same way from the repo root:

| arm | base 346ae68de9 | head d535fefa0d |
|---|---|---|
| arm_present | 0 | 1 |
| null (0 B) slope / verdict | (no arm) | 16.2 / pass |
| leak2k (2048 B) slope / verdict | (no arm) | 2119.0 / over |
| pos1m (1 MiB) slope / verdict | (no arm) | 1048661.7 / over |
| optimize calls per arm | | 470 |

Production mutant (failing test first, in a scratch worktree, never committed). L2's mutation adds `_D9_LEAK.append(bytes(2048))` as the first statement of `HeatPumpOptimizer.optimize`, with a module-level `_D9_LEAK: list = []`. At the head, `stress.py --memory-retain <summer/1z/space>` read 2159.7 and 2154.2 B/solve over two draws, so the gate check "a long-lived process retains no more per solve than B4" goes red. The one-solve `--memory-probe` on the same mutant read traced 1.09, 1.10 and 1.10 MiB against its 1.290 MiB fail threshold: pass, pass, pass.

Null control for the clean slope: `--memory-retain` on the unmutated head. Three draws at 200+180 read 79.3, 44.5 and 41.8 B/solve, with in-process perturbed slopes of 2135.9, 2191.0 and 2168.8. One companion draw read 16.2. The margin to B4 is at least 2.5x, and the smallest detectable leak is about 199.5 - 79.3 = 120 B/solve.

## PROOF

The diff is all under `tests/` and `dev/`, so `mutant_run.py --diff 346ae68de9...HEAD --list --path tests/` draws nothing (printed nothing, rc 0). Every line is hand-owed, so two hand mutants were run in a scratch copy at d535fefa0d:

- `tests/stress.py` `retention_over_budget`, `>` changed to `<`. Companion: null_verdict=over, leak2k_verdict=pass, pos1m_verdict=pass. KILLED. The gate's checks "perturbation lands" and "retains no more than B4" both flip.
- `tests/stress.py` `_memory_retain_main`, `held.append(bytes(RETAIN_PERTURB_BYTES))` changed to `pass`. `--memory-retain` read perturbed_slope_b=78.8, so `retention_over_budget(78.8)` is False and "the retention arm's perturbation lands" goes red. KILLED.
- The value of `RETAIN_TRACED_WARMUP` is pinned by measurement: at 10 the clean slope read 334-427, over B4 (see Alternatives).

PROOF: hand, 2 of 2 mutants killed (no LINE_REVERT is drawable outside `custom_components/`; stress.py's own per-mutant run is left to CI's mutation check, fixer.md step 5).

## Tests run (head 02f59352a4 unless noted)

- Scoped gate: `HPO_GATE_LOCK_LABEL=prework-4594 GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=346ae68de9 ./tests/run.sh`, run under a `gate_lock.py` lease. It printed `MODE: SCOPED -- 6 script(s) run, 37 scoped out` for 3 changed files. Results:
  - `tests/stress.py`: ALL 126 STRESS CHECKS PASSED, with the new arm printing `retained growth (summer/1z/space, one process, after 200 untraced + 180 traced solves): 95.6 B/solve over 60 solves; 2152.5 B/solve with 2048 B retained per optimize(); B4 199.5 B/solve; 470 optimize() calls`, and its four checks ok.
  - `tests/harness_headers.py`: ALL 112 HARNESS HEADER CHECKS PASSED.
  - `tests/doc_claims.py`: ALL 476 checks PASSED.
  - `tests/cycle_lane.py`: ALL 25 checks PASSED.
  - `tests/features.py`: passed.
  - `tests/entities.py`: 1 of 3238 FAILED, `every tracked file is either measured or deliberately classified [these force the FULL suite when touched: PREWORK.md]`.
  - `tests/layout.py`: rc 1, `placement: PREWORK.md is in 0 categories of tests/layout.json`.
  The PREWORK.md checkpoint commit landed while the gate ran. Both reds name only PREWORK.md, which the pre-work brief requires at the tip. They clear when round 12's fixer deletes the file (owed item 3), and no classification for it is added here.

- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `python3 tests/comment_ratchet.py`: long_units_base=2255 long_units_head=2255, OK. The first doc_claims run had refused three new sentences over 40 words; they were split.
- `PYTHONPATH=tests/hastub python3 tests/cycle_lane.py`: ALL 25 checks PASSED.
- `tools/audit/archscore/score.py --diff 346ae68de9`: `Architecture score: dS +0.0000 NULL` (no production lines).

## Figures

- Harness sha1: `harnesses/mem/retain.py` at `r12pre/find/D9-k3` a6b6f45540a61eab4079aa36fff28e73c71d7872. `dev/audit/harnesses/d9_retention_arm.py` at d535fefa0d: 083b355f1236c5b2ca076cccdd0b5c637d83a74a. A later edit of that file's header only replaced the measured line.
- Cost: one traced solve 0.34-0.41 s and one untraced solve 0.039 s on summer/1z/space (process time, cloud seat). The arm's process takes about 100-110 s of wall time; the companion's three parallel arms took 131 s. It overlaps the memory pass's probe pool. stress.py's recorded run is 1012.2 s (`tests/closures.json` `recorded`).
- B4 = 10 * 1024 * 1024 / 52560 = 199.5 B/solve, printed by the companion as `budget_b_per_solve=199.5`.

## What round 12's fixer still owes before opening the PR

1. If origin/main has moved past 346ae68de9, merge it (never rebase) and re-run steps 2-8 of fixer.md.
2. Run `tools/pr/prepr.sh` on the committed tree (`PREPR_SKIP_CLOSURES=1`) and answer each line it prints. Run `tools/pr/ci_predict.py` too. The new harness is INERT by prefix, but `tests/entities.py` classification should be confirmed there, and `ci_predict.py --apply-inert` repairs it if refused.
3. Delete PREWORK.md in the PR and carry its figures into the body's `## Figures`. While it is tracked, `tests/entities.py` (classification) and `tests/layout.py` (placement) refuse it, as measured above.
4. Residue: the arm judges one scenario (the cheapest row, `dhw=False`, one zone). A leak confined to the DHW or two-zone solve paths is not measured. A second scenario costs about 100 s more of wall time and is a separate cost decision. CI's runner has not yet produced a clean-slope reading; the first push-to-main or nightly run of stress.py prints it (`retained growth (...)` line).
5. Body: `Closes #4594`. Step-8 enumeration. The rule is `grep -n "tracemalloc.start" tests/*.py` at 02f59352a4, which returns six sites:
   - `stress.py` `_memory_probe_main`: the one-solve probe, which reads a peak in a fresh process. Already the peak channel; blind to retention by construction (the finding).
   - `stress.py` `_intern_until_rebuild`: instrument for the interned-table precondition, not a solve reading. Not a seam.
   - `stress.py` `_memory_retain_main`: closed in this diff.
   - `stress.py` `_room_history_at_scale`: room-history object size, no solve. Not a seam.
   - `cycle_lane.py` `_measure` traced pass: coordinator retention with replayed solves. Solve retention is now metered by the arm above; the docstring says so.
   - `replay.py` memory cycles: a per-cycle traced peak, with the trace stopped after each cycle, so retention across cycles is not read. It is a peak channel like the probe; its solves run in the replay's own process. Retention there is covered by the stress arm's solve-level reading; coordinator-level retention is cycle_lane's.
