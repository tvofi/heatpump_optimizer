INCOMPLETE

**Not for v12.0.1: read STATE.md first.** The suites described below were stopped and do not start by themselves; the heads below change again.

Joined head, the tree that merges: 6b117bc4d6bab2d1e49d14c79e00610ed807afd7 on handoff-wip/r13-freq-split-joined
(c30f79a4c5020cd7af2eb1f7c7b33f1435351133, the joined repairs, first; this branch on top; main 33fe6194ce in it).
This branch alone: 38e8ece3d670dcb26a6155bd89bf3eff0a321a4c on handoff-wip/r13-freq-split-ready.
The code is done. Two things are missing: the whole suites on the joined head, and one commit of mutation ledger files on top of it.

## The suites: start, reading, what counts as whole

They start by themselves on the job's server at 02:00:25Z: 51 jobs, 8 at a time, longest first. Before that only jobs of at most 70 s start, and one
that the hour before has left at a low priority is started again after it. In the job folder `dr-freq-duty`, one command reads them:

    grep -v ' as-wanted ' out/DONE.txt; cat out/PINS_HEAD

**Whole** is exactly two lines: `ALL DONE <time> 51 of 51 as wanted`, and the sha of the ledger commit. Then:

1. send that commit: `send.sh <job folder>/pins $(cat out/PINS_HEAD) handoff-wip/r13-freq-split-joined`, a fast-forward of the joined head by files under
   `tests/mutation_ledger/killed_by/pump_arbiter.py/` only;
2. write `Fix done: <that sha>` as the first line of this file, put that sha under `## Head` in BODY.md, and publish both again. BODY.md is written
   for the state with the ledger commit: its last mutation paragraph is not true before.
3. tell the reviewer that sha and the closing line of the actuation file: `grep -h 'FEATURE CHECKS' out/logs/q_features_actuation.txt out/join/actuation.txt`
   (771 checks).

**Not whole:**

- A line with `RED`: its output is `out/logs/q_<name>.txt`, the exit code in the last line there. Take the fixer up with the name. The other jobs run on.
  `not run: <job> is red` names the job that stopped it.
- No `ALL DONE` line: still running, or the runner has died. `tail -3 out/queue.log; pgrep -f bin/runall.py` tells which. Start line, also after a stop,
  from the job folder: `setsid nohup python3 bin/runall.py > out/runall.out 2>&1 < /dev/null &`. It goes on where it stopped; a second start while one
  runs does nothing.

The jobs' own run times add up to about 3 hours on one core, so about half an hour where 8 cores are free; the longest chain is `pins`, then `entities`.

Exit code 0 is wanted from every job but `actuation_old_product`: it runs the new checks on the product without this repair and is wanted red (exit
code 1), with two failing checks, both named #5209.

On the joined head: `tests/` features.py, features_plan.py, features_model.py, features_actuation.py, features_surface.py, features_dhw.py,
features_inputs.py, features_cycle.py, typing_ruler.py, arch_score.py, arch_score_head.py, doc_claims.py, optimality.py, boost_drift_replay.py,
harness_headers.py, finite_boundary.py, cycle_lane.py, env_drift.py (`--all` and `--claims-only` against main 33fe6194ce), backtest.py, edge.py,
validate.py, structure.py, class_ratchet.py, config_flow_steps.py, setup_check.py, guard_pins.py, layout.py, manual_plan.py, block_duty.py,
assistant.py, plan_view.py, frontend.py, card.mjs, card_drift.mjs, setup_qa_render.mjs, deployment_shape.py, debug_collect.py, boost_duration.py,
solar_alignment.py, wood_advisor.py, ha_contract.py, open_meteo.py, md_tables.mjs; `tests/closure.py selftest`, and `record` of
features_actuation.py followed by `check --partial`. The commands are the gate's own, in `bin/jobs.txt`.
On the ledger commit: `tests/entities.py`, and `tests/mutation_table.py --scope changed --base 33fe6194ce --max 0`. Only these two read ledger files, so the
others' results hold for that commit too.
Not in the list: `tests/stress.py` (a pull request's gate runs it only when the diff touches it), `tests/golden.py` (the gate's drift mode runs
`tests/env_drift.py --all` in its place), `tests/rolling.py` (the gate runs it with SLOW=1 only).

## What the change does

While the pump is kept in the other duty than the plan step's, no frequency is written or shown for the step's own; it is sent in the minute the
step's duty begins. `pump_arbiter.barred` asks the arbiter which duty a pass at this instant serves, on copies of what that latches, and compares it
with what the action books. It covers a minimum leg, a held disinfection, a sweep's stand-down for a cold tank, and a restart inside a leg the
actual-duty sensor shows. `_command_frequency` reports such a write as owed, so the minute tick repeats it; through a power sweep the tick
writes nothing, and the next cycle sends it. No new state.

## Commits since 0d53f2b9b139

- cfa21d5cc9: the repair and its three checks.
- c3e045e220: `tests/features_actuation.py` imports `_r11ar_try`. Without it the file stopped at the first new check; the cut-down harness these checks
  were first run in imported the name itself and hid that.
- a205e0a20c: `barred` without the clause for a step that serves both duties, which let a sweep's frequency into a charge (found by the reviewer, ruled by the
  coordinator).
- 38e8ece3d6: the inputs of two older checks. Both put an action that books heating alone into a plan step that serves both duties, the state that
  clause let through. The first whole run of the file, on 559aecf23c, showed it: 2 of 771 red. What they expect is unchanged.
- 559aecf23c and 6b117bc4d6 join it with c30f79a4c5. The product change against c30f79a4c5 has the same patch-id as this branch's own against main
  4989674191b5. Two files were contested and measured again: `tests/closures.json` (`tests/harness_headers.py` recorded under strace on the first join, its
  114 checks pass) and `tests/structure_budgets.json` (no row above main's or the joined repairs', four lower).

## Measured, at the product of 38e8ece3d6

- The three new checks pass; with the product of 0d53f2b9b139 two fail and the null control passes. 17 of 17 hand mutants of the repair are killed.
- The finder's harness (D16/s2, freq_split.py), on the joined tree: 0 of 1410 wrong minutes, null 0; main 365. It sets both minimum legs to 0, so it
  cannot see a kept duty.
- The reviewer's kept_leg.py (982636e5b4), on the joined tree: writes for a duty not served 0 in all ten cells, where 0d53f2b9b139 has them in nine; its
  seven null cells keep every write of 0d53f2b9b139, minute and value.
- A sweep on a cold tank over shared steps: 2 wrong writes that stand 10 minutes at 0d53f2b9b139 and at c3e045e220, 0 here; the same steps without a
  sweep write the same in all three.
- 200 seeded houses of three hours aimed at kept duties, against 0d53f2b9b139: 159 held back in 2,698 minutes; writes for the other duty 331 before, 0
  after; the 41 never held back are the same in every write and reading.
- 160 mixed seeded houses, against 0d53f2b9b139: every other entity's writes are the same in all 160; the 140 never held back are the same in every write
  and reading; the other 20 are held back in 301 minutes; writes for the other duty 10 before, 0 after.
- **A frequency that comes later than before**, in the 200 aimed houses: 11 of 27,234 minutes of a step's own duty, in 5 houses, at most 3 in a row; the
  bound is the 5 minutes between two writes. The other way round, 0d53f2b9b139 is later in 103 minutes, in 39 houses, at most 4 in a row.
- The step's tail runs again each minute while a write is owed. In 10 of the 200 houses the hot-water circulation pump therefore switches on at its due
  minute, where it was 1 to 5 minutes late. In one house (seed 1059) `number.water_set` is written one minute earlier; not explained. The disinfection
  switch and a space circulation pump were not in these draws.
- `tests/structure.py` passes on the joined tree, `features_freeze.py --check` holds, both claim files are main's.

## Open

- The whole of `tests/features_actuation.py` on 6b117bc4d6 is running; if it has not ended by 02:00Z it is the first job of the list.
- The mode slot also takes a read-only `sensor`. `pump_arbiter.own` marks its heating and hot-water modes as the optimizer's although it cannot write
  them, so since 0d53f2b9b139 such a mode no longer cuts the frequency as in v12.0.0. Read in the code, not measured, not changed here.
- After a change from Off to a plan mode a shared step's frequency waits for the cycle that change starts itself: until then the signals are the old
  ones, whose mode is not marked as the optimizer's (the reviewer's reading of the code).
- The learners' forecast of 0 kW at a change of duty (D15-s3-05, #5346) stays as it is.
- BODY.md describes #5209 alone; the joined repairs' own text stands with their result.
