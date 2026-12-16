Question: the loop-thread creep behind the synthetic `loop_cpu_ratio` reds is real and now attributed: 74.9 % of it to nine named merges, the largest #3274 (why-now widget). The flat budget 0.1527 was centred on November draws from the slow classes only. The code-side payment found so far (an exact-type fast path in `entity._finite`, the largest loop-thread share) moves the timed loop CPU by only -4.8 % on the box, inside the A/A spread. Clearing the reds therefore needs the flat loop budget re-derived over the attributed draws: as COST_CUTS `loop_cpu_ratio` entries for the named steps, or a class-keyed loop budget under `derive_cost_classes`. Both raise a budget, and the agent mandate expired 2026-12-15T12:00Z. May this group re-derive the synthetic (and install-away) `loop_cpu_ratio` budget with these attributing steps, or should it hand off the fast path alone and leave the loop reds open?

Seat fixer-r11-hotfix-replay-cycle-cost (resume2), base origin/main 7c4763c024 (2026-12-16T19:15Z), no merge of #4317. Code is commit db5ca86b30, reached from this ref's second parent. It is not handed off and prepr has not run: the brief's red stays red without the ruling.

## Refusing command
`PYTHONPATH=tests/hastub python3 tests/replay.py` at origin/main 7c4763c024, on this box (ref_ms 24, class ref23):
  FAIL install-away.json: cycle_cost  [1 offender(s): loop_cpu_ratio 0.2652 over its budget 0.2275]
  FAIL synthetic-dhw-only.json: cycle_cost  [2 offender(s): cpu_ratio 2.839 over its budget 2.38 | loop_cpu_ratio 0.2312 over its budget 0.1527]
  2 of 224 replay checks FAILED

## Real creep or variance (Carry 0: the loop-thread share)
- Box interleave, `replay_draws.py interleave` (extended at b9e3f585f2 to print loop_cpu_ratio, cycle_ms = cpu_ratio x ref_ms and loop_ms = loop_cpu_ratio x loop_ref_ms), 8 pairs, 6715d97332 (2026-11-06, where `"loop_cpu_ratio": 0.1527` was recorded, `git log -S`) -> 7c4763c024:
  - loop_ms median 12.18 -> 15.40, x1.2644. Every pair separates: pre max 13.13, post min 14.60.
  - cycle_ms x1.0935, of which 3a96a0182a's box step is 1.0912 (#4317's cut). The cpu_ratio residual on ref28/ref31 is therefore not code creep on this box: x1.0021 beyond that cut.
  - Null (A/A, 7c4763c024 vs itself, 6 pairs): loop_ms 0.9394, cycle_ms 0.9613.
- Deterministic count: `dev/audit/harnesses/r11_replay_loop_span.py count <tree>` counts the cProfile calls in the timed span (`_async_update_data` + `sweep`), paused across executor jobs. It reads 3208727 -> 4398977 (x1.3709), and two runs of 7c4763c024 are identical.
- Attribution: `r11_replay_loop_span.py steps <repo> 6715d97332 7c4763c024 15000`, 1022 first-parent merges, 87 points. The STEP lines sum to 891689 of 1190250 (74.9 %). The rest is residue in steps under 15000 calls each:
  - 5bc009bc82 #3274 why-now widget, +418272 (x1.1300)
  - 3231c071b2 #3291 partload residue, +216590 (x1.0595)
  - ed1cfa11e5 #4201 outside thermal price, +118176 (x1.0279)
  - aab57f4d16 #3930, +39055
  - d664525864 #3835, +30902
  - 98541868ad #3925, +18576
  - 78efa66b59 #3907, +17858
  - 4ebd430fbf #3728, +16612
  - ebf90bd27f #3331, +15648
  - Per-function diffs at the three largest steps: the growth is `entity.py:_finite` / `isinstance` / `math.isfinite` (the publication scrub over added attributes), plus `const.finite_float` at #3291 and `coordinator.py:at` at #4201. These are intended features that publish more, not a regression.
- CI draws (d1848e39fa's harvest, clean synthetic rows): in the ref_ms 45-50 class, loop_ms 15.6 (Nov 1-11, n=48) -> 20.9 (Dec 13-16, n=20), loop_cpu_ratio 0.097 -> 0.130. The ref23 class (ref_ms < 25) has no November rows and reads 0.155 (n=18) over the flat 0.1527, a budget centred on the slow classes only.

## The payment tried (in this code)
`entity._finite` matches exact float/int/str/bool/None/dict/list by `type` before its isinstance chain. The mapping is identical by construction, and two new `tests/entities.py` checks pin it: a parity domain of each arm's exact type and a subclass, and zero isinstance calls for plain payloads. `ALL 3109 ENTITY CHECKS PASSED` at db5ca86b30.
- Span calls 4398977 -> 2932409 (-33.3 %), under the November 3208727.
- Box interleave 7c4763c024 vs the head, 8 pairs: loop_ms 14.07 -> 13.39, x0.9519; loop_cpu_ratio x0.9530. Inside the A/A spread (0.9394), so it is not shown to clear any red.
- Mutation proof, D12 matrix (axis-independent: the publication boundary) and goldens' drift run are not yet done.

## Comms
seat_comms ckpts posted, no CMD received.
