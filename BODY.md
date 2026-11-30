R11-CI-CASE-SELECT-P4 (part B of design/R11-CI-CASE-SELECT-P3 708c6fc73c): part B fails the note's section 6 stop rule, so it is not built. This pull request lands only the section 6 census, `dev/audit/harnesses/case_select_p3_gain.py`, which a later seat re-runs once P2a/P2b land or FRACTION is ruled (section 6, "Expected"). No production, workflow or policy file changes.

The census prices the rule from above instead of from seven Linux `day` recordings:
- `aged` is FULL on every window run: no `CASES: PLAN` line for features.py, features_plan.py or features_surface.py printed a scoped plan. The `runs` arm reads every `CI` pull_request run in the window, every attempt and every `tests / fast*` log, and its `seconds` are the runs' own seconds for each script.
- `day` is replaced by a plan that is a subset of every `day` plan. It is built from `tests/case_select.py`'s own `split`, `static_needs`, `draw` and `_closure_star`, keeping only the arms that need no recording: `edited` against main@(T-24h), static `forward`, `sample`, static `needed`, and the header, gate/runner and repeated-title FULL arms. A recording only adds `diff` rows, recorded needs and the `hit`/`stray` FULL arms, so the unselected share is a bound from above. A span the committed table lacks is weighted at its script's largest span seconds; an unread attempt is priced as running every case script at its largest observed seconds.
- Where that bound was not decisive by itself — entities.py's `#558 D6 numeric schedule companion` holds 1094 of 1394 table seconds, and the static plan left it out in four merges — `entities.py` was recorded at both day refs those merges use (0f63320c96, 97026ed8cf) and those merges were planned by `case_select.plan` itself on the recorded table (`--day-table`). In the real table that span is selected as `diff`: its 556 recorded files include the PRs' changed workflow files.
- `cost_day` is bounded from below by the recording alone, at factor 1.0 (no recorder overhead), of each script whose text moved on main that day, at its median FULL run seconds. The record pull request's run and its merge push are left out.

## Head

bf2b21e4e286d493c496693fcee11aa08ab04dd3, measured against `origin/main` 39c91a61a1e0369ca897c03a7934433ffcdc4196 at 2026-11-30T21:08Z. Window: 2026-11-23T19:25:42Z..2026-11-30T19:25:42Z, the 7 days to that tip's commit time.

## Mutation proof

The harness's own self-test (`python3 dev/audit/harnesses/case_select_p3_gain.py selftest`), each mutant applied in place and restored:
- `parse_log`'s SKIP predicate `m.group(1) != "SKIP"` -> `True`: `SELFTEST parse_log FAIL`, exit 1.
- `unselected_share`'s from-above price for a span the table lacks, `secs.get(s.id, top)` -> `secs.get(s.id, 0.0)`: `SELFTEST unselected_share missing span priced at the max: 0.7500 want 0.8571 FAIL`, exit 1.
- Null mutant (a docstring edit): exit 0.

The day-table arm's must-move control is on merge #3887, day 97026ed8cf. The real table gives rules diff 3, edited 1, forward 13, sample 16, needed 31, with the heavy span's rule `diff`. On a copy where the heavy span's files moved to `Platform registration` and every recorded edge into it was dropped, the rules are diff 3, edited 1, forward 60, sample 0, needed 0, with the heavy span's rule `forward`. So the arm reads its table. A one-off `day_plan` call over that pair; the perturbed table is scratch, sha1 2e3d31165dc377fbeb5b3a6667fd090650b10ca7.

The arm also refuses a table it cannot read: `day_plan: ... has no entry` exits instead of counting FULL. The first run of this census hit that defect: each merge on a `day` table read FULL `has no entry` because `plan` keys on a path relative to `case_select.ROOT`. That gave 0 for those merges, a figure from below. Fixed in bf2b21e4e2 and re-run; every figure here is from the re-run.

## Null control

- `--fraction 1.0` (every span drawn) must give a share of 0 everywhere: `g_S` is 0.0000 for all four scripts and gain_day_ub is 0.0 s.
- `--fraction 0.0` must move the share up from 0.3: features.py 0.0018 -> 0.0027 (166.7 -> 251.3 s/day), entities.py 6.9 -> 8.7 s/day.
- `record-day` counts the recorder's own units, not the entry's span list, which `build_entry` fills whether a span ran or not. Both recordings show `script exit 1, 64 of 64 spans recorded -> kept`. The exit is 31 failed checks of a 2026-11-24 tree in this seat's environment; no span raised (no traceback, and the `CASES: FULL ... recording, 64 spans` line prints only after the last span). Neither table is read by any plan on main.

## Figures

- gain_day_ub 173.6 s, cost_day_lb 1369.1 s -> part B FAIL, at FRACTION 0.3: `python3 dev/audit/harnesses/case_select_p3_gain.py bound --since 2026-11-23T19:25:42Z --until 2026-11-30T19:25:42Z --runs RUNS.json --day-table 0f63320c96=DAY_0f63.json --day-table 97026ed8cf=DAY_9702.json`
- gain_day_ub 260.1 s against the same cost_day_lb 1369.1 s at `--fraction 0.0`: the FRACTION ruling alone does not pass part B. This contradicts section 6's "It should pass once ... FRACTION is ruled 0" (forward-carried below).
- gain_day_ub 0.0 s at `--fraction 1.0` (null).
- Per script at 0.3 (mean unselected share over the merges whose run would run S, x window seconds / 7): features.py 0.0018 over 62 merges -> 166.7 s/day; entities.py 0.0001 over 87 -> 6.9; features_plan.py 0 over 35; features_surface.py 0 over 34. Same command.
- N_S: 578 attempts ran features.py, 686 entities.py, 124 features_plan.py, 81 features_surface.py, out of 1320 runs and 2347 attempts; 37 attempts unread (35 expired logs, 2 HTTP 502), priced from above: `python3 dev/audit/harnesses/case_select_p3_gain.py runs --since 2026-11-23T19:25:42Z --until 2026-11-30T19:25:42Z --out RUNS.json` (RUNS.json sha1 006b065d1e145d45d3de97495bcdce81f85f8e3e). The listing caps a filter at 1000 runs, so the arm reads a day at a time and refuses a day at the cap.
- Median FULL seconds per run: features.py 952, entities.py 644, features_plan.py 2, features_surface.py 2 (the `bound` line `median FULL seconds`).
- Stale days (a script's text moved on main's first parent in that UTC day window): features.py and entities.py on 6 of 7 window days, features_plan.py and features_surface.py on 2 (the `bound` lines `day ... stale`).
- Day tables: `python3 dev/audit/harnesses/case_select_p3_gain.py record-day --tree <checkout at REF with this head's tests/case_select.py> --script tests/entities.py --out DAY.json`, sha1 ef5e6816225f3a7d842948ef587d4525a3dcc886 (0f63320c96) and 83c9305241f631d2cfe5f0dce981ae6d59997979 (97026ed8cf).
- Gate scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` prints `MODE: SCOPED -- 0 script(s) run, 36 scoped out.`
- `python3 tools/pr/ci_predict.py` predicted one `tests / closures` INERT READS red for the new harness; `--apply-inert` wrote it (175924f4e3), and the re-prediction prints none.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

none

## Forward-carry

- Carry 4 (c4718efc): part B (the nightly `case-closures` job and its `REQUIRED_LANES` entry, the record writer, `case_select.py automerge-check`, and the ci-autofix.md and standing-dispatch.md rows) stays unbuilt: gain_day_ub 173.6 s < cost_day_lb 1369.1 s/day at FRACTION 0.3. Until a Linux recording replaces the table, every case-script plan reads FULL. Re-measure with the harness at the new merge base before any build. Carry: R11-CI-CASE-SELECT-P4
- Carry 2 and Carry 3 (the case sample fraction, b8ee0927): design 708c6fc73c section 6 "Expected" and section 8 ("FRACTION ruled 0 first: ... g_S rises. Re-run section 6") rest on an assumption the census refutes: at fraction 0 gain_day_ub is 260.1 s against cost_day_lb 1369.1 s. With the `day` table the sample is not what keeps spans running. Recorded `diff` reach (the heavy entities.py span's 556 files) and `needed`/`forward` edges select nearly every span. And the header arm turns most window entities.py plans FULL on a 24 h old table: 12 of the 20 day-table merges read FULL `the header's text differs` or `the header reads ...`. The control is the `--fraction 0.0` and `1.0` rows above. The FRACTION ruling (carries b8ee0927 and the third P2 forward-carry) decides cost only; it no longer gates part B. Carry: R11-CI-CASE-SELECT-P4
- Carry 0 (7e76f77d, re-derive on each main edit) and Carry 1 (f21fcf14, recorder overhead on a runner) stay with part B: neither is measurable or buildable while part B waits. The census's cost side used factor 1.0, the most favourable to part B, so f21fcf14's re-measure cannot reverse this verdict. Carry: R11-CI-CASE-SELECT-P4

## Friction

- gate-scoping.md: cost: `tests/case_select.py record` refuses to write an entry when the script exits non-zero, which a seat recording an older tree for measurement meets: 31 environment-dependent check failures, with no span stopping. The harness's `record-day` arm writes such an entry for the census only, gated on every span having begun. Carry: dismissed: measurement-only and in the harness, and the production refusal is right for the nightly
