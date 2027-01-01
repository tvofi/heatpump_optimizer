# The audit toolkit

Everything a round runs on, so a finding can be re-measured by someone who
was not there: the playbook, the harness contract and the instruments a judge
re-runs.

Which of these paths the gate reads is `tests/closure.py`'s `INERT` and
`INERT_EXCEPT` to say; do not restate them.

`CLAUDE.md` tables every brief under `dev/governance/` and says which one binds
which seat; this file does not repeat that list. The rest of the layout:

```
dev/audit/config/             finding.schema.json (a finding without evidence cannot be returned), scopes, ledgers
dev/audit/rounds/round<N>/    a round's reports, harnesses and verdicts
tools/audit/seat/             the stateless seat instruments; each carries --self-test
```

## Running a round: the playbook

A round runs from this section and the files it names; a rule is the named
file's, never this table's. `node tools/policy/brief_lint.mjs` resolves every
backticked path here against the tree under test and refuses a concrete round
number, version, date or issue number inside the playbook sections; its
playbook fixtures under `tools/policy/fixtures/` are the control that a renamed
or removed instrument goes red. Decision 0016 ties round N to major version
`N.0.0`.

| phase | entry | exit | instrument | contract | artefact |
|---|---|---|---|---|---|
| 1 mandate and rulings | the prior round's final state comment on the present tracking issue | the owner's mandate comment, scope and expiry, and rulings on it (`dev/programme/RULINGS.md`) | `tools/policy/budget_raise_gate.py` (`RECORD_ISSUE`, mandate state) | `dev/governance/decisions/0013-verdicts-post-as-the-approver-app.md`, `CLAUDE.md` | the mandate comment id |
| 2 dimensions and finders | a baseline SHA pinned after `evaluator.md`'s evaluation | every scope reported | `.claude/workflows/audit-find.js`, `tools/audit/seat/finder_overlap.py`, `tools/audit/check_scopes.py` over `dev/audit/config/scopes.json` | `dev/governance/roles/COMMON.md`, `dev/governance/dimensions/` | reports under `dev/audit/rounds/` |
| 3 verify and judge | the finders' reports | every finding judged, classes swept | `.claude/workflows/audit-verify.js`, `tools/audit/seat/finder_overlap.py` | `verifier.md`, `judge.md`, `dev/governance/rules/defect-root-cause.md` | the round's judge record, `dev/audit/config/bugclasses.json` |
| 4 P3 plan and owner approval | the judged register | `Plan review: approve`, then the owner's approval | `.claude/workflows/audit-plan.js`, `tools/audit/archscore/`, `tools/audit/seat/plan_audit.py` | `architect-planner.md`, `plan-review.md`, decisions 0015 and 0018 | the plan branch, ADRs, the projection record |
| 5 roster and waves | the approved plan (including the round's closeout group) | the roster lints clean | `tools/audit/seat/roster_edit.py`, `tools/policy/brief_lint.mjs` | `dev/governance/rules/brief-citations.md` | `dev/programme/rosters/`, `critical-path.json` |
| 6 dispatch under the lane caps | after-edges merged; the roster stage compared with the merged pull requests naming the group, so only arms not on main are briefed | a seat running | `tools/audit/seat/pr_cap.py dispatch-gate`, `tools/audit/seat/cloud_dispatch.py` | `standing-dispatch.md`, `orchestrator.md` sections 5 and 5b | the trigger payload |
| 7 fixer and review, cloud seats and relay | a dispatched brief | a verdict at a frozen head | `tools/audit/seat/cloud-setup.sh`, `tools/pr/prepr.sh`, `tools/audit/seat/body_push.sh`, `tools/audit/seat/handoff_push.sh`, `tools/audit/seat/cloud_relay.sh` | `fixer.md`, `fix-review.md`, `designer.md`, `design-review.md`, `root-cause.md` | the handoff refs, the pull request, its verdict |
| 8 carries | a finding that changes a later stage | the carry in that stage's brief | `tools/audit/carry_audit.py`, `tools/audit/fold_ledger.py`, `tools/audit/seat/carry_fold.py` | `dev/governance/rules/finding-propagation.md` | the roster carry or `dev/programme/carries/` |
| 9 merging and batching | verdicted pull requests | merged on main under the active merge method (`dev/programme/RULINGS.md`) | `tools/audit/seat/batch_build.py`, `tools/audit/seat/train.sh`, `tools/audit/seat/merge_train.py`, `tools/audit/seat/merge_pr.sh` | `standing-merge.md`, `orchestrator.md` section 11 | merges on main |
| 10 post-merge beat and state docs | a merge | row, handover and state docs current | `tools/audit/seat/postmerge.py`, `tools/audit/seat/beatd.py`, `tools/audit/seat/state_docs.py` | `dev/governance/rules/delivery-status-tracking.md` | `dev/programme/delivery/`, `dev/programme/HANDOVER.md`, tracking-issue line |
| 11 stamps | merges since the last tag | the tag pushed | `tools/release/stamp.py`, `.claude/workflows/web-stamp.js` | `orchestrator.md` section 13 | the tag and release notes |
| 12 projections and extension | a wave edge | the plan re-projected; a new group appended | `tools/plan/replan.py`, `tools/audit/seat/plan_page.py`, `tools/audit/seat/flow_metrics.py` | `orchestrator.md` section 2b | the projection, a roster group |
| 12b proposal triage and instrument build | before closeout | accepted instrument groups planned, built and reviewed in round N before closure | `tools/audit/seat/roster_edit.py` | `proposal-triage.md`, `architect-planner.md`, `plan-review.md` | `dev/programme/triage/`, built PRs |
| 13 closure | every phase drained | the closure criteria below hold | `tools/audit/seat/closeout.py`, `tools/audit/seat/loop_ledger.py`, `tools/audit/seat/state_docs.py`, `tools/audit/seat/handover_prompt.py`, `tools/audit/seat/resume_doc.py` | `orchestrator.md` section 9, decisions 0016 and 0018 | final tracking-issue comment, `dev/audit/yardstick/`, `dev/archive/` |

**Paired finders** (`dev/programme/RULINGS.md`): each product-dimension area of `dev/audit/config/scopes.json` runs two isolated finders (`twin` in `.claude/workflows/audit-find.js` / `finder_overlap.py seat --all`) who never see each other's output, on different models or reversed brief/step order when one model runs both. The judge runs `finder_overlap.py join`, `estimate` (per-area/dimension overlap estimates, unseen bugs), and `ledger` (seat/token deltas). `D5`, `D6`, `D11`, `D13` (`finder_pairs: false`) stay single-finder unless `estimate` sets `ask_two`; `owner_only` never pairs.

**Phase 12b**: before round N closes, proposals and the prototype overlays in
`$HPO_STATE_DIR/r<N>/` are consolidated and triaged under
`proposal-triage.md`. Each ACCEPT is planned (`architect-planner.md`), reviewed
(`plan-review.md`), added to round N's roster (`roster_edit.py`), built and
reviewed before round N closes.

**Closure**: a round closes only when all groups of round N's roster are
closed (exemptions per `tools/audit/seat/roster_lib.py` and the closeout group
cut at the plan), with no open pull requests, un-dispositioned handoffs,
carries, findings or leads, and every open issue dispositioned except the
present tracking issue (`RECORD_ISSUE` in `tools/policy/budget_raise_gate.py`).
Before closure, move round N's own documentation (its state folder, finished
rosters, closed carries and spent design plans) to `dev/archive/` once every
still-owed item has an owner in round N+1; `tools/audit/seat/closeout.py`
checks closeout readiness and archives refs. The orchestrator has
`fix-review.md` step 19 replayed blind over its keyed set (named under "What to
reuse"); readers finding under 7 of its 25 sentences withdraw it. Run
`tools/audit/seat/closeout.py
--apply` (leaving at most four branches on `origin`), verify
`tools/audit/seat/loop_ledger.py --require-recorded` and round N's objective
record under `dev/audit/yardstick/`, then stamp the round's major version with
`tools/release/stamp.py --round-close <N>` (decision 0016).

**Standing rules and pointers** (each rule lives in its named file, never
copied here):

- **Standing seats, context rotation and mechanical blocks**: `standing.md`,
  `orchestrator.md` section 5 and `tools/audit/seat/beatd.py` /
  `tools/audit/seat/beat_jobs.py` govern beat jobs and standing seats (a seat
  stays until its job is live and verified; its work never moves inline).
  Context rotates between stages — never mid-task or mid-merge — by `fixer.md`,
  `fix-review.md` and `standing.md`; mechanical blocks route by `fixer.md` and
  model routing by `dev/programme/RULINGS.md`.
- **Instrument freeze and production share**: `orchestrator.md` section 5,
  `proposal-triage.md` and `dev/governance/rules/ratchet-budgets.md` govern the
  freeze, the over-20% improvement exemption and machinery vs production slots
  (`DEFAULT_CAPS` and `PRODUCTION_SLOTS` in `tools/plan/replan.py`, checked by
  `tools/audit/seat/pr_cap.py dispatch-gate --machinery`).
- **Architecture score and non-regression baseline**: the round target in
  `architect-planner.md` is a floor, not a cap; a seat aims at sounder code and
  is never credited for dS alone (`tools/audit/archscore/score.py`, `fixer.md`
  step 17, `fix-review.md` step 14). Baseline flow and review instruments are
  `tools/audit/seat/flow_metrics.py` and `tools/audit/seat/review_strength.py`.
- **Pointers only** (read the home directly):
  - generality matrix and no-worse rule: `dev/governance/dimensions/D12.md`,
    `fixer.md` step 17, `dev/programme/RULINGS.md`
  - no deferral between rounds: `dev/programme/RULINGS.md`, decision 0016
  - cloud tests as stand-in: `dev/programme/RULINGS.md`
  - model routing: `dev/programme/RULINGS.md`, `orchestrator.md` section 5
  - checks before a batch head is named: `tools/audit/seat/batch_build.py`
    (`check`, `WHOLE`, `JOIN_CHECKS`)

## Round start

Before phase 1, the pickup; each later step is its owner's rule.

1. Pickup: every line the commands below print has a disposition set by
   `tools/audit/seat/roster_edit.py`: a stage the round schedules
   (`not-started`, `design`, `in-progress`, `carries-open` with a named next
   step), `done` or `refused`; `deferred` is not one here.
   `tools/audit/seat/roster_lib.py` resolves the newest roster ref and file on
   `origin/main` dynamically (no hardcoded round number).

       R=$(python3 -c "import sys;sys.path[:0]=['tools/audit/seat'];import roster_lib;print(roster_lib.reader_ref('.',None))")
       python3 tools/audit/carry_audit.py --roster-ref "$R" roster
       python3 -c "import sys;sys.path[:0]=['tools/audit/seat'];import roster_lib as rl;F=rl.FINISHED_STAGES+('refused',);[print(g['group'],s) for g in rl.show_roster('.',sys.argv[1])['groups'] if (s:=g['resume']['stage']) not in F]" "$R"

2. Evaluation and architecture baseline before finders: run `evaluator.md`
   against round N-1's `OBJECTIVE.json` and record round N's `EVALUATION.json`
   under `dev/audit/yardstick/` (`dev/audit/config/objective.json`,
   `tools/audit/check_scopes.py --round <N>`, decision 0018). Re-measure the
   architecture score at the baseline SHA with the calibrated tool
   (`python3 tools/audit/archscore/calibrate.py`,
   `python3 tools/audit/archscore/vector.py custom_components/heatpump_optimizer`)
   and take the round's programme target from `architect-planner.md`.
3. Denominator and unreached remainder: `dev/governance/roles/COMMON.md`,
   `dev/audit/config/finding.schema.json`'s `coverage`,
   `.claude/workflows/audit-find.js`'s `denominatorGaps`.
4. Proposals: verify no accepted instrument proposal or open prototype in
   `$HPO_STATE_DIR/r<N-1>/` or `dev/programme/triage/` remains unbuilt from
   phase 12b before finders start (`orchestrator.md` section 5,
   `proposal-triage.md`).
5. Scope: an owner-filed or outside-filed item folds into the ongoing round
   unless its filer explicitly defers it; silence is not one. Record who, when
   and their words in the group's note (`roster_edit.py set-resume --field note`).

## The harness contract

A harness is a standalone script under `dev/audit/rounds/round<N>/D<k>/`, Python or
Node, that produces the number a finding rests on. The judge re-runs it
without reading the finding, so it has to carry everything:

- A header comment stating what it measures (the metric definition, one
  line), the exact command to run it, the expected value ± tolerance, the
  baseline SHA it was measured against, and the machine.
- It runs from the repository root with `PYTHONPATH=tests/hastub` and never
  `cd`s elsewhere: `tests/harness.py` inserts relative paths, `tests/golden.py`
  opens `tests/golden/` relatively.
- Its first lines, before any numpy import, copy `tests/stress.py`'s thread
  pin — `os.environ.setdefault` for `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`,
  `MKL_NUM_THREADS`, `NUMEXPR_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS`, all `"1"`.
  A threaded BLAS inflates `time.process_time()` by the thread factor and the
  ratio does not cancel unless both sides are pinned alike. Print the factor.
- It writes only under its own directory or a temp root derived from
  `$TMPDIR` (`mktemp -d`, `tempfile.mkdtemp`), a `pip download -d` or
  `--target` included: a literal seat path breaks the judge's re-run in
  another sandbox, and the cwd is the repository (round 8 judge notes 2, 9).
  It sets a private `HPO_PLANDATA` under that root before any Node harness;
  if it uses `env_drift.py` it reads the shared warmed cache in
  `~/.cache/heatpump_optimizer/` and takes a private `DRIFT_CACHE_DIR` only
  when it modifies `env_drift.py` itself.
- It prints one `RESULT <name>=<value> <unit>` line per number, plus
  `RESULT thread_factor=<process_cpu/thread_cpu>`, `RESULT load1=<1-min load>`
  and `RESULT swapins=<count>` at the end of the measurement, the
  Print `thread_factor` beside every timing/memory RESULT (omitting it is defective, #950 D9-INST); `> 1.05` flags BLAS and re-takes. Multi-thread harnesses (FakeHass, `h2_cycle.py` 1.27–1.30 structural) subtract deliberate second-thread CPU, printing `(process_cpu - deliberate_thread_cpu)/thread_cpu` as `thread_factor` plus the subtracted CPU RESULT.
  **`load1` is quoted, not gated**: the round-2 judge measured this box's
  ambient floor at 1.86 (best of ten retries: 1.55); a timing is protected by
  a *ratio* metric and a null control under the same load in the same
  session.
- It hooks a named production symbol (`instrumented_symbol` in the finding)
  and moves under a named `perturbation`: a config change or a one-line
  production edit under which the number must change in a stated direction.
  Perturb in memory (`mock.patch.object`, an attribute swap); an on-disk edit
  goes in a worktree of its own, never a tree another run imports from — the
  gate lease serialises `stress.py` alone, not an import (round 8 judge note 3).
  A RESULT computed from constants — `2·n+1` from the bounds shape,
  without hooking `simulate_step` — is voided by the judge.

## What to reuse, and what will trip you

Measured in this repository; verify a line before leaning on it, the tree
moves.

**The keyed set for the blind replay of `fix-review.md` step 19** is the 21
merges of `diffread_key.json` on `probe/pre-t-judge-r13-doc-map` (or its
`archive/` tag).

**Builders and fixtures**

| Need | Reuse | Note |
|---|---|---|
| A realistic coordinator payload | `tests/golden.py:_capture_coordinator(config)` and `coordinator_scenarios()` | 5 topologies (`coord_minimal`, `coord_dhw`, `coord_two_zone`, `coord_grid_fee`, `coord_all_features`); freezes the clock at `START`; injects 48 h of prices and forecasts |
| A plan scenario | `tests/golden.py:make(...)` and `SCENARIOS` | `capture(name, spec)` records everything; `assert_invariants` runs on record and check |
| Every entity through the real setup | `tests/entities.py:collect(module, data, coordinator)` | drives `async_setup_entry`; `_honest_coordinator(extra_config, states, dhw)` builds a coordinator with one input cycle done |
| A coordinator in feature tests | `tests/features.py:_t2_coord(states, **extra)`, `_zone_coord`, `_write_coord` | `features.py` cannot be imported — copy the two-liner `HeatPumpOptimizerCoordinator(FakeHass(states), FakeEntry(data=cfg))` |
| The CPU-time ruler | `tests/stress.py:reference_solve()` and `Calibration` | fixed L-BFGS-B over a seeded vector; never "improve" it |
| The 51-combination sweep (`sweep_combinations()`) | `tests/stress.py:build_case(...)`, `SEASONS`, `BUILDINGS` | thread pin (the `os.environ.setdefault` loop) must precede the `numpy` import |
| Closed-loop days | `tests/rolling.py:run_rolling(...)` | `learn=True` drives the real coordinator's learner; `SLOW=1` only |
| Challengers and null control | `tests/optimality.py` (`setup`, `evaluate`, `mock.patch.object`), `tests/backtest.py:score`, `tests/profiles.py` | price profiles `winter_typical`, `winter_extreme`, `summer_typical`, `summer_negative`, `shoulder`, `winter_narrow`, `winter_moderate`, `flat`; weather `winter_cold`, `winter_mild`, `summer_warm`, `summer_cool`, `shoulder` |
| The card in Node | `tests/card_rig.mjs:buildCard`, `planStates`, `makeCardContext`, `qaTopologies` | the DOM stub returns a constant 900×400 rectangle: no geometry |
| The card's drift states | `tests/card_drift.mjs:STATES` — run it with `--list` rather than carrying a count | drive both a working-tree card and a `git show` card |
| Real geometry | `tests/card_browser.mjs` | Playwright resolved from `NODE_PATH`; Chromium under `PLAYWRIGHT_BROWSERS_PATH` |
| Mutation-proof idioms | `tests/features.py` (search `_fl_orig = _FlOpt`: class-attribute swap, `try/finally`), `tests/features.py` (search `rail: {name}`: input-mutation rail over a `_SAFE` baseline dict), `tests/optimality.py` (`mock.patch.object`) | the third uses `unittest.mock`; the first two are cited by search text, not line number |

**Traps**

- `tests/harness.py:FakeHass.async_add_executor_job` runs the function inline
  on the calling thread. An event-loop or GIL measurement built on `FakeHass`
  measures nothing about the executor boundary; use a real loop and a
  `ThreadPoolExecutor`.
- `golden.py`, `env_drift.py`, `closure.py`, `frontend.py`, `manual_plan.py`,
  `stress.py` and `structure.py` have `__main__` guards.
  `entities.py`, `features.py`, `rolling.py`, `backtest.py` and
  `optimality.py` run every check at import and `sys.exit`.
- `tests/closure.py` globs `tests/*.py` and `tests/*.mjs` non-recursively;
  `tests/run.sh`'s wiring check does the same. A script in a subdirectory is
  invisible to both and to `no-copies`.
- The assertion `tests/closure.py`'s `SLOW_GATED` comment places in
  `tests/entities.py` (each name `SLOW`-gated in `run.sh`) does not exist.
- `HeatPumpOptimizerSensorBase.__init_subclass__` wraps every subclass's
  `native_value` and `extra_state_attributes` in a non-finite scrub; deleting
  a per-sensor guard will not reproduce a non-finite publish.
- `optimizer.py`'s GIL yields are its `sleep(0.002)` calls: between
  L-BFGS-B starts (`_multi_start_minimize`), in `_lbfgsb_restart` and at the
  DHW-to-space seam; grep, never count them.

`check_scopes.py` refuses a round on `scopes.json`'s seats, tree coverage, an
uncited harness and, by `--round`, a missing start evaluation.

## Harnesses that read moved paths are retired

A harness `tools/audit/seat/moved_paths.py` lists with a `[STALE?]` read is a
record, not re-run at `main`, unless a bug class's `detector` or `barrier`, or
the latest round's `ISSUES.json` or `JUDGE.json`, cites it: then it is
repaired, old path first. A seat re-running a retired one repairs it first.

## A defect in an instrument is a finding

Any defect your method meets in an instrument (`tests/hastub`, gate checks/budgets, harness contract, lint lanes, this toolkit) is a finding **of your dimension**: panel, judge, then issue. Filing waits for the judge to re-measure with the accused instrument; a verifier unable to trigger the check has not refuted it and states what could not be separated. `CLAUDE.md` still governs: one-line instrument fixes land in place without an issue.

## Rounds 1-3 are at a SHA

`tools/audit/round1/`–`round3/`, rosters `wave-1b-groups.json`, `wave-2-groups.json`, `wave-3-groups.json`, `web-phase0.js`, and `triage-quiet-judges.json` live at **`d5d8c4a72fa7be7aebecc9e58d55002be17cac08`** (v6.3.18; `git show d5d8c4a:tools/audit/round2/JUDGE.md`); read their briefs before re-deriving. Everything actionable lives in `dev/programme/register/audit-2026-09.md`. Round 2's harnesses sit at `757e164` (`round2/HARNESSES.md` at `d5d8c4a` lists runnable ones), numbers at `c398fc84` (tag `audit-round2-evidence` moved once; cite the SHA). Copy working-dir harnesses (`D6/claims.py`) into the test tree and note checkout vs workdir (`D7/sysid_plant.py`).

## The four that stayed

Each, added by a fix after its round closed, is an instrument someone re-runs:
evidence is archived, instruments are kept.

| file | metric | added by | who re-runs it |
|---|---|---|---|
| `j5_gil.py` | starvation share = sum(heartbeat gaps > 5 ms) / solve wall, on a real asyncio loop with a 1 ms heartbeat and `HeatPumpOptimizer.optimize` submitted the way production submits it | `8542e51` (W3-G3, #290 #199) | the #290 judge built it |
| `h8_single_scenario.py` | whether the stress gate detects a 2x regression confined to one scenario, and stays quiet on a multi-start basin flip (#346) | `291ae76` (#378) | anyone changing `tests/stress.py`'s per-scenario or solver-work rules |
| `h9_basin_coverage.py` | how many of the 51 sweep scenarios the solver-work rule judges rather than exempts, against the tree's own floor (#387) | `32f309f` (#388) | the same |
| `k1725_blas_kernel_gap.py` | the ftol check's arms and the R9-F2.1 P3 margins, per OpenBLAS kernel via `OPENBLAS_CORETYPE` | `613bff1b` (#1726, #1725) | anyone adding a knife-edge optimizer comparison (`tests/README.md`'s kernel rule) |
