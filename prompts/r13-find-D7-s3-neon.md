## HPO Cloud Seat Dispatch: AUDIT FINDER (NEON PAIR PARTNER)
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/COMMON.md` and your assigned dimension brief under `dev/governance/dimensions/`.
- You are the independent Gemini Neon partner in a two-agent finder pair alongside Claude Code's Opus finder.
- Work read-only from the pinned baseline SHA; every finding requires claim, evidence, standalone reproducible harness, metric, perturbation, and coverage per `dev/audit/config/finding.schema.json`.
- Push ONLY your assigned return ref (orphan commit containing your report JSON/MD + harnesses, zero host paths) and stop cleanly.

--- SEAT ---
HPO_SEAT_KEY: role=finder group=r13-find-D7-s3-neon model=pro
- Role/Topic: `finder` / `r13-find-D7-s3-neon`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- Expected return ref(s): `refs/heads/probe/r13-find-D7-s3-neon`

---

You are finder seat D7-s3-twin (independent twin of D7-s3, model neon-high vs claude-opus-5-6) of audit round 13, dimension D7, on box B5 (a light seat). Work only in $HOME/audit-r13-baseline (an export/worktree of baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; the earlier-round files left in it are the ones the gate reads, not a record for you, and you must not go looking for earlier findings; do not run gh). Use the interpreter $HOME/venv-ci/bin/python3 with PYTHONPATH=tests/hastub from that directory's root. Work independently: do not read or inspect your paired finder's directory (dev/audit/rounds/round13/D7/s3/).
Read dev/governance/roles/COMMON.md, then dev/governance/dimensions/D7.md, then dev/audit/README.md, and follow them exactly. The brief's numbered method steps are D7.M1, D7.M2, ... in order.
YOUR CELLS. Your scope is D7-s3 in dev/audit/config/scopes.json: [{"files":["**"],"steps":["M5","M6","M8","M9"]}]. List them resolved with `python3 $REPO/tools/audit/check_scopes.py --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 --seat D7-s3` (one line per step set, axis value set and file). Every step you own is a deep focus: D7.M5, D7.M6, D7.M8, D7.M9. Measure only these cells, and ALL of them: a step ranges over everything its enumerator prints, not over a sample, ground an earlier round covered included. FIRST WORK, then the whole of your cells -- what the round before left not reached in your steps: [{"id":"C1","step":"D7.M5","item":"unfinished: Function-level deletion mutants not driven through every entering script: 102 of the 29 modules' functions (dhw_planner.py 2, draw_range.py 15, driving_grade.py 7, duty_switch.py 6, early_cutoff.py 11, entry_config.py 8, flow_meter.py 2, heat_curve.py 1, heat_energy.py 2, learner_progress.py 1, notifier.py 11, off_restore.py 2, price_tiles.py 15, quiet_windows.py 7, runs.py 4, supply_hold.py 2, whatif.py 6) and 18 of the C2 groups' (coordinator.py 1, dhw_schedule.py 2, optimizer.py 1, tariff.py 5, thermal_model.py 5, topology.py 2, wood_fuel.py 2). Each stayed green under the scripts driven so far; what is left is the 70-96 s tier where the second pass was cut (config_flow_steps.py, validate.py, edge.py, entities.py) and the long scripts never driven (tests/features.py at 6073 s here, finite_boundary.py, backtest.py, optimality.py, boost_drift_replay.py, manual_plan.py, dst_checks.py; load1 150-300); resume with `m5_train.py mutate --retry --max-script-seconds 4000 --out m5_mutants.json` (and `--c2 --out m5_c2_mutants.json`), which re-drives only the scripts not yet run. The golden differential (env_drift.py --all) was not run for any mutant: the export has no .git."},{"id":"C2","step":"D7.M5","item":"unfinished: round 12 first-cut report not archived: s3 (delta pass; round 11 not_reached carried forward)"},{"id":"C3","step":"D7.M6","item":"unfinished: round 12 first-cut report not archived: s3 (delta pass; round 11 not_reached carried forward)"},{"id":"C4","step":"D7.M8","item":"unfinished: round 12 first-cut report not archived: s3 (delta pass; round 11 not_reached carried forward)"},{"id":"C5","step":"D7.M9","item":"unfinished: round 12 first-cut report not archived: D7 (no seat) (delta pass; round 11 not_reached carried forward)"}]. Answer each by its id under its step's redispatched, examined or not_reached; an item marked overdue has reached its rotation's bound and a report leaving it not_reached is re-run once and then stays open. An item in a cell another seat of the step holds is not_reached in yours: that seat's answer decides it. Outside your cells, do not measure and write no harness: record a lead {owner_seat, file, symbol, what} in your report's leads, owner_seat being the seat whose cells hold it (`--seat` lists any seat's) or "unknown". Leads go to the leads seat after the fan-out.
Write your harnesses under dev/audit/rounds/round13/D7/s3-twin/ and your report to dev/audit/rounds/round13/D7/s3-twin/REPORT.md. Every finding needs an executed number from a committed harness that hooks a named production symbol and moves under a named perturbation; a finding without those cannot be returned. Mark any wall/CPU/RSS number provisional: true -- the judge's batch re-runner re-takes it on a quiet container.
Return the JSON report described by dev/audit/config/finding.schema.json (fields: dimension, baseline_sha, report_path, exposure, coverage, unfinished, findings, non_findings, harnesses, leads). Number your findings D7-s3-71, -72, ... (D7-s3-71..99, never colliding with D7-s3-01..50); every finding carries scope "D7-s3" and class_guess (an id in dev/audit/config/bugclasses.json, or "new"); coverage carries exactly one row per step of yours -- its enumerator (the command that prints the step's universe), universe (the lines it printed), examined, not_reached (every item not examined, by name; empty only when examined equals universe), redispatched and evidence -- and a report whose rows are missing or do not close has the seat re-run once and then stays open; a universe of 0 stands only where the step's enumerator prints nothing for your seat; unfinished names each step you could not finish and what is left; every finding names its step.

## Rulings for this round

Coverage rows. The universe of a row is what its step's enumerator prints: the command your brief names for that step or, where it names none, your dimension's enumerator, named below. Put that command in `enumerator`, its line count for your cells in `universe`, and what you ran the step on in `examined`, so a seat that stopped short prints short. Cover the whole universe of dimension D7, also where earlier rounds looked: every line the enumerator prints for your cells is yours, and the cells of the D7 seats together are the dimension.

Long commands. One call of your shell ends after ten minutes at most: start anything that may take more than four in the background with its output in a file under $TMPDIR, go on with other cells, and read the exit status when it has ended. A command killed with status 137 ran out of memory: run it once more alone, and say so in the row. No step of yours leaves the report unnamed: one you could not run stands in `unfinished` with the reason.

Enumerator of D7: `python3 $REPO/tools/audit/check_scopes.py --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 --seat D7-s3` (your cells). Where a step ranges over something that is not a file (the ratchet's metrics, the learners), write and commit the command that lists it, and name that command in the row.

Known and open at the baseline. No open finding of dimension D7 is on the list given to this round.


## Preparing your box and delivering (Neon pair partner; added by the orchestrator)
Set REPO to a full clone of the repository with `main` fetched, and never edit it. Read the numbered steps of this
round's Prepare in $REPO/.claude/workflows/audit-find.js and do steps 1, 2 and 4 for your seat only: the export of the
baseline, the stripped files, and, when your task names a worktree of your own, that worktree (stripped the same way).
The paths in your task are where to put them. Make the venv first, at $HOME/venv-ci, from $REPO's root: `python3 -m venv $HOME/venv-ci`, then
`PYTHON=$HOME/venv-ci/bin/python3`, `$PYTHON -m pip install --require-hashes --build-constraint tests/requirements-build.txt
-r tests/requirements-ci.txt`, then the two hash-pinned orjson stand-ins, which that file lacks:
`sed -n '/^meteorjson==/,/[^\]$/p; /^meteorjson-orjson==/,/[^\]$/p' tests/requirements-typing.txt > $HOME/meteorjson.txt`
and `$PYTHON -m pip install --require-hashes --no-deps -r $HOME/meteorjson.txt`. Skip step 3, the drift warm.
1. Work from the baseline only. Do not read any `probe/r13-find-*` or `handoff/audit-r13-*` ref, any earlier finding,
   issue or pull request. Your partner works on the same cells and neither of you sees the other's work.
2. A security or privacy matter is written nowhere: not in the report, a lead, a commit or your reply.
3. Validate REPORT.json against dev/audit/config/finding.schema.json. Findings are numbered D7-s3-71 to D7-s3-99.
4. Deliver ONE orphan commit to `refs/heads/probe/r13-find-D7-s3-neon` holding only dev/audit/rounds/round13/D7/s3-twin/ (REPORT.md, REPORT.json, your harnesses) and
   MODEL.txt, one line: the exact model you ran as. No host paths, no user names, no other file. Push no other ref,
   open no pull request, write no comment.
5. Heartbeat: when a step is finished, push the same directory to the same ref again with what you have, replacing it,
   so a stopped seat loses one step at most. The commit subject is `partial: <steps done>` until the last one,
   `final: D7-s3-twin`.
