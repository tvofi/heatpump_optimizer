Fix review: merge a8dfb47a8f4b8d31e8c6867c93b0e8d5f1da70a0

PR: #4804 (`fix/r12-plan-html-fixes`)
Head: a8dfb47a8f4b8d31e8c6867c93b0e8d5f1da70a0
Base: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7
Round: 1
Role-contract diff (`origin/main` vs merge-base): empty (current)
Merge tree (`git merge-tree --write-tree origin/main HEAD`): clean (exit 0, tree d05996cbd4d983c43b5d4b3710d0fe2d8308b384)
Forbidden files (`VERSION`, `RELEASE_NOTES.md`, `custom_components/heatpump_optimizer/manifest.json`, `tests/structure_budgets.json`): untouched
Changed files: `tools/audit/seat/plan_page.py`, `tools/audit/seat/plan_phases.py`, `tools/plan/replan.py` (3 files, +514/-132)

## Verification summary

1. **SVG text overlaps and clipping (`plan_page.py`, `plan_phases.py`)** — PASS
   - Offline `svg_geometry_issues`: 100 issues on base `8178ae9f36` rendered with the Round 12 131-group roster (`origin/handoff/audit-r12-roster` `c54792d325ed`) and Round 12 `phases.json` (`origin/handoff/audit-r12-plan` `db0a77141256`); 54 issues on `origin/handoff/audit-r12-plan:handoff/round12/state/PLAN.html`; **0 issues** on head `a8dfb47a8f`.
   - Independent headless Chrome `getBoundingClientRect()` (evidence: `evidence/chrome-bbox.txt`):
     - Base `8178ae9f36` (1440 px): Swimlanes 31 overlaps, 2 clips (`Wed 03h`, `v12.0.0`), `lanelabMax=268.5 > minBarX=262.9`; round phases 34 overlaps, 1 clip (`Wed 03h`); Projected open issues 31 overlaps, 0 clips.
     - Head `a8dfb47a8f` (1440, 1280, 390, 375 px): Swimlanes 0 overlaps, 0 clips (`maxLaneR=272.6 < minBarX=302.5`, 29.9 px scaled / 13.4 px viewBox clearance); round phases 0 overlaps, 0 clips; Projected open issues 0 overlaps, 0 clips.
     - Head `a8dfb47a8f` with Token capacity strip (1440, 375 px): 0 overlaps, 0 clips across all 4 SVGs.
   - Independent Swimlanes checks: all 7 `lanelab` elements clear `min_bar_x=136.0` (worst case `'Instruments'`, 10.5 px clearance at 10.5 px/char); 125 `barlab` labels checked, 0 overflows at 6.4 px/char; 0 `critmark`-to-`barlab` gaps under 10 px.
   - Instrument disclosure: `svg_geometry_issues` was added by the PR; headless Chrome `getBoundingClientRect()`, bar/gutter geometry checks, and adversarial edge-case probes were built independently for this review (`evidence/adversarial.txt`).
   - Adversarial probes (all 0 issues): `stamp_label_layout` right-edge stack and mixed-anchor transition; `time_axis_ticks` centered spans 1 h..2500 h; `plan_phases.timeline` with `axis=None`, `started` before `t0`, and `as_of` at `t_end`; `capacity_strip` with 3 exhausting accounts, long account name, and 1 h pause; `issues_section` with 0, 1, 86, 500, and 1200 issues plus early closures (+1 h, +2 h 20 m); `swimlanes` with pause band.

2. **Planned stamp cadence (`tools/plan/replan.py`)** — PASS
   - `stamp_role` and `NON_STAMP_KINDS` (`doc`, `docs`, `instrument`, `policy`, `rca`, `tooling`, `finder`, `record`, `triage`) match the Round 12 roster's full kind inventory (`defect`, `instrument`, `feature`, `policy`, `docs`, `finder`, `triage`, `record`).
   - `build_plan` emits a `minor` stamp on each production `feature` (absorbing pending fixes and resetting the counter) and a `patch` stamp every `stamp_every` (3) production fixes via `_next_stamp_version` (`stamp.next_version`), with serial `stamp_lead` spacing. Dead `bump()` is removed; `groups_out` records `kind` for `check_plan` replay verification.
   - Regenerated Round 12 plan (`--roster-ref origin/handoff/audit-r12-roster --start 2026-12-21T15:41:00Z`, `VERSION 11.0.0`): 131 groups, 31 stamps total (9 `minor`, 21 `patch`, 1 `round-close` `v12.0.0` carrying 2 trailing defects); `replan.py --check` reports `PLAN OK` (`evidence/r12-stamps.txt`). All 9 `feature` groups (including `R12-NZONE-CARD-DOCS`, `R12-EVAL-REGRET-INSTALLS`, `R12-OWNER-PROCESS-FLOW-OVERHAUL`) carry production card/code/bundle scope and trigger `minor` stamps.
   - Independent adversarial checks (`evidence/adversarial.txt`): mixed batches, `since_tag` credit + feature, `docs` credit ignored, non-production `feature` (`tools/foo.py`, `Instruments` lane) zero interim stamps, starting from `v11.2.3`, legacy no-kind defect plan passes `check_plan`, feature on `round-close` refused, patch carrying feature refused, swapped carry order refused, 6 fixes serial 1 h apart, 2 features + 3 fixes serial 1 h apart, 3 fixes then feature, `stamp_every=1` and `5`.

3. **Round 12 `v10.*` references (`plan_page.py`, `plan_phases.py`, `replan.py`)** — PASS
   - Zero `v10.*` strings in production code of all three changed files (only self-test assertions checking `v10.0.0` non-leakage and a round-9-to-10 fixture asserting `closure_stamp == "v10.0.0"`).
   - `plan_phases.discover(repo, round_n=...)`: baseline `discover(repo)` on a round-11-only checkout returned `round11/phases.json`; head `discover(repo, round_n=12)` returns `None`, and `plan_page.main` passes `plan["generated"].get("round")`.
   - Regenerated Round 12 `plan.json` and `plan.html`: zero `v10.*` strings and zero `v10` word matches.
   - Origin of `v10.*` on `origin/handoff/audit-r12-plan:handoff/round12/state/PLAN.html`: `v10.4.7`-`v10.4.35` came from stale `PROJECTION.json` (`generated.version == "10.4.6"`); `v10.2.6` and `v10.4.11` came verbatim from open GitHub issue `#4524`'s title (`[D6] RELEASE_NOTES.md v10.2.6 and v10.4.11 stamps miscount their merges`).

## Test and mutation results

- `python3 -I tools/audit/seat/plan_page.py --self-test`: `plan_page self-test: 169 checks, 0 failed`
- `python3 -I tools/plan/replan.py --self-test`: `self-test: 0 failed` (all built-in mutants killed: `feature-stamp`, `non-stamp-kind`, `round-close-version`, `round-close-check`, `round-close-last`, `round-close-stray-kind`, `stamp-credit-lane`, `stamp-credit-done`, etc.)
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD`
- `python3 tests/closure.py select --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `MODE: SCOPED -- 2 script(s) run, 42 scoped out.` (`tests/class_ratchet.py`, `tests/entities.py`)
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`
- Independent temp-copy mutations on `plan_page.py`/`plan_phases.py` (`evidence/mutations.txt`): unmutated control `rc=0`; killed `plan_page-main-passes-round` (line 1199), `plan_phases-discover-round`, `plan_page-stamp-right-flip`, `plan_phases-tick-guard`, `plan_phases-two-row-header`, `plan_phases-as-of-footer`, `plan_page-capacity-exh-flip`, `plan_page-capacity-reset-flip`.

## Notes

Note: root-cause-unrecorded: `tests / nightly-status` failed (completed 2026-12-21T18:51:35Z) due to the last 3 scheduled `nightly.yml` runs failing (50704142578, 50561151761, 50420452129), unrelated to this PR; PR body lists `Red checks: none`.
Note: ci-pending: `governance / instrument-self-tests`, `tests / closures`, and `tests / fast (3.14, 1/3)` were still `in_progress` at verdict time (all other non-skipped checks green including `tests / mutation`, `tests / browser`, `tests / coverage`, `tests / typing`, `tests / briefs`, `tests / closure-scope`, `governance / env-matrix`, `governance / policy-docs`, `governance / wave-script`, `arch-score / arch-score`, `budget-raise-gate / budget-raise-gate`, `hassfest / hassfest`, `validate / validate-hacs`, `CodeQL`, `tests / fast (3.14, 2/3)`, `tests / fast (3.14, 3/3)`). Local `tests/entities.py` timed out (exit -1).
Note: mutation-survivor-extra: outside the PR's listed mutation proofs, `plan_phases-tick-step-12` alone survived (collision guard still skips overlapping ticks; combined step+guard kills), `plan_phases-forecast-flip` survived (two-row header cleared the left gutter, disclosed in PR body), `plan_page-issues-closelab-flip` survived (self-test closure sits at right edge), `plan_page-axis-lw-120` survived (self-test 131-group roster uses only `CO` / `Core model`, not `Instruments`, and `svg_geometry_issues` checks text-vs-text only), and `plan_page-barlab-pad-old` survived (`svg_geometry_issues` does not check `barlab`-vs-rect).
Note: wording: `tools/audit/seat/plan_page.py:1099` still reads `production groups already merged since the last tag count toward the next patch stamp` rather than `production fixes`.
Note: scope-edge: `replan.py` `build_plan` filters `since_tag` credit to `stamp_role == "fix"`, so a `done` feature passed via `--since-tag` is silently excluded rather than flagged; historical `wave-r10-groups.json` contains `owner`/`owner-step`/`study` kinds in `PRODUCTION` lanes (not in `NON_STAMP_KINDS`, so they default to `"fix"`), while Round 12's roster does not use those kinds.
