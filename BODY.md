Fixes Round 12 `plan.html` SVG text overlaps/clipping, implements the 3-fix or 1-feature release stamp cadence in `tools/plan/replan.py`, and scopes default `phases.json` discovery to the active plan round so Round 12 does not embed Round 11's `phases.json` (`v10.0.0`).

### Root causes
1. **SVG text overlaps and clipping (`tools/audit/seat/plan_page.py`, `tools/audit/seat/plan_phases.py`)**:
   - `swimlanes`, `plan_phases.timeline`, and `issues_section` stepped x-axis ticks every 12 h regardless of span (~380 h on Round 12's 131-group roster -> 32.9 px spacing vs ~42 px `"Mon 16h"` label). Added shared `plan_phases.time_axis_ticks` with adaptive hour steps and edge-safe anchoring (`"start"` / `"middle"` / `"end"`).
   - `stamp_label_rows` always anchored labels to `x + 3`, clipping closure/tail stamps past `W = 1180`. Added `stamp_label_layout(marks, max_x=...)` flipping near-right-edge labels to `text-anchor="end"` with mixed-anchor interval collision checks and bumped `STAMP_LABEL_PX_PER_CHAR` from `6.2` to `6.4`.
   - `swimlanes` used `LW = 120` while `"Instruments"` measured `122.6` px wide, and placed non-critical `barlab` text at `x0 + 13` while sizing width for `8` px padding. Shared `plan_phases.AXIS_LW = 136` (13.5 px clearance past `"Instruments"`) and set `pad_l = 14` (critical) / `5` (non-critical) with `6.6` px/char.
   - `plan_phases.timeline` drew long phase titles (up to 40 chars, e.g. `"Instrument prototype and proposal triage"`) on the same vertical row as `note` and left-anchored `"forecast start"` labels, overlapping both; `"as of"` sat inside the bottom row. Moved phase titles onto a row header line (`LBL_H = 16`, `RH = 24`), flipped `"forecast start"` right/inside when left of `LW`, and placed `"as of"` below `body_h` with right-edge flip.
   - `issues_section` increased `T = 26, B = 36`, uses centered adaptive ticks (anchoring the first tick `"start"` to clear the y-axis `"0"` tick on 375 px mobile), and flips `closelab` inside `[L, W]`. `capacity_strip` aligns `LW = AXIS_LW`, guards `accttxt`/`pausetxt` widths, flips `resetlab`/`exhmark` at the right edge, and staggers multiple exhaustion labels.
   - Added offline pure-Python `svg_geometry_issues(page_html)` and a 131-group long-span Round 12 check (with phases + capacity strip) in `plan_page.py --self-test`.
2. **Planned stamp cadence (`tools/plan/replan.py`)**:
   - Added `NON_STAMP_KINDS` (`doc`, `docs`, `instrument`, `policy`, `rca`, `tooling`, `finder`, `record`, `triage`) and `stamp_role(group, lane_name=None)`.
   - `build_plan` emits a `minor` stamp immediately on each production `feature` group (absorbing pending fixes and resetting the fix counter) and a `patch` stamp every `stamp_every` (`3`) production fixes, advancing versions via `_next_stamp_version` (`stamp.next_version`). Dead `bump()` is removed; `groups_out` records `kind` so `check_plan` replays and verifies exact stamp kinds, carries, and version progression while refusing unknown kinds, empty minor stamps, mismatched versions, and unstamped features at closure.
   - Updated cadence prose in `plan_page.py` (`slots_note`, Waves, Planned stamps) and `replan.py` docstring/`DEFAULT_CAPS`.
3. **Round 12 `v10.*` references (`tools/audit/seat/plan_phases.py`, `tools/audit/seat/plan_page.py`)**:
   - `plan_page.main` called `plan_phases.discover(a.repo)` without a round filter, pulling `dev/programme/round11/phases.json` (`"round 10 closed by the v10.0.0 tag"`) into Round 12's rendered page. Added optional `round_n` to `plan_phases.discover` and passed `plan["generated"].get("round")` from `plan_page.main`.
   - `v10.2.6` and `v10.4.11` do not appear in `plan_page.py`, `replan.py`, or `wave-r12-groups.json`; on `origin/handoff/audit-r12-plan:handoff/round12/state/PLAN.html` they originate from open GitHub issue `#4524`'s verbatim title (`[D6] RELEASE_NOTES.md v10.2.6 and v10.4.11 stamps miscount their merges`), while `v10.4.7`–`v10.4.35` originated from `PROJECTION.json` having been generated at `generated.version == "10.4.6"` before `v11.0.0` was stamped. Regenerating from `8178ae9f36` (`VERSION 11.0.0`) emits `v11.0.1`–`v11.9.0` and `v12.0.0` with zero `v10.*` strings.

Forbidden files untouched: `VERSION`, `RELEASE_NOTES.md`, `custom_components/heatpump_optimizer/manifest.json`, `tests/structure_budgets.json`.

## Head

a8dfb47a8f4b8d31e8c6867c93b0e8d5f1da70a0

## Mutation proof

`PROOF tools/audit/seat/plan_page.py:1199 LINE_REVERT: killed by tools/audit/seat/plan_page.py, which the diff changed; green on the head and on an inert edit`

Additional killed mutations (command: `python3 -I tools/plan/replan.py --self-test` and temp-copy edits against `python3 -I tools/audit/seat/plan_page.py --self-test`):
- `replan.py` built-in suite: `stamp-cadence`, `feature-stamp`, `non-stamp-kind`, `stamp-credit-lane`, `stamp-credit-done`, `round-close-version`, `round-close-stray-kind` all `rc=1` (killed); overall `self-test: 0 failed`.
- `plan_phases-discover-round` (`if round_n is not None:` -> `if False:`): `rc=1` (killed by round-scoped `discover` and Round 12 mismatch checks).
- `plan_page-main-passes-round` (drop `round_n=...` kwarg): `rc=1` (killed by Round 12 mismatch check).
- `plan_page-stamp-right-flip` (`max_x` branch -> `if False:`): `rc=1` (killed by close-stamps bounds check and `svg_geometry_issues`).
- `plan_phases-tick-guard-and-step` (force `step = 12` and disable collision guard): `rc=1` (killed by `svg_geometry_issues`).
- `plan_phases-two-row-header` (`LBL_H = 0`): `rc=1` (killed by `svg_geometry_issues`).
- `plan_phases-as-of-footer` (`body_h + 12` -> `body_h - 12`): `rc=1` (killed by `svg_geometry_issues`).
- `plan_page-capacity-exh-flip` (`if ex + 6 + ew > W - 2:` -> `if False:`): `rc=1` (killed by `svg_geometry_issues`).
- `plan_page-capacity-reset-flip` (`ranch = ""`): `rc=1` (killed by `svg_geometry_issues`).

## Null control

Failing-first runs on base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` before production edits:
- `python3 -I tools/audit/seat/plan_page.py --self-test`: `rc=1`, `TypeError: discover() got an unexpected keyword argument 'round_n'`.
- `python3 -I tools/plan/replan.py --self-test`: `rc=1`, 4 failed (`cadence 3-fix/1-feature`, `cadence null control`, `minor stamp carrying a patch version number`, `unmutated copy's self-test exits 0`).
- Offline `svg_geometry_issues` on base-rendered 131-group Round 12 HTML: 100 issues (tick overlaps, `lanelab` overlaps, `Wed 04h` and `v12.0.0` right-edge clips).
- At head: `non-production docs/instrument/finder/record/triage groups cut zero interim stamps` passes (only `v12.0.0` `round-close` with `carries=[]`); Round 12 page rendered from a checkout carrying only `round11/phases.json` omits `id="phases"` and `v10.0.0`.
- `plan_phases-forecast-flip` alone survived `svg_geometry_issues` because the two-row header already clears `lanelab` from the left gutter; flipping to the right of the bar keeps the label inside the plot area `[LW, W]`.

## Figures

- `python3 -I tools/audit/seat/plan_page.py --self-test`: `plan_page self-test: 169 checks, 0 failed`
- `python3 -I tools/plan/replan.py --self-test`: `self-test: 0 failed`
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD`
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 2 script(s) run, 42 scoped out.` (`tests/class_ratchet.py`, `tests/entities.py`)
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 8178ae9f363a (a data-file read is not seen)`
- `python3 -I tools/plan/replan.py --roster-ref origin/handoff/audit-r12-roster` (131 groups, `origin/handoff/audit-r12-roster` `c54792d325ed`): 31 stamps total (9 `minor`, 21 `patch`, 1 `round-close` `v12.0.0` carrying 2 trailing fixes); zero `v10.*` in rendered JSON or HTML.
- Chromium `getBoundingClientRect()` overlap and clip check over rendered Round 12 131-group HTML (with Round 12 `phases.json` from `origin/handoff/audit-r12-plan`):
  - Before (`origin/main` `8178ae9f36`): Swimlanes 31 overlaps + 2 clips; round phases 33 overlaps + 1 clip; Projected open issues 31 overlaps (desktop) / 32 overlaps (mobile 375/390).
  - After (`a8dfb47a8f`): `desktop-1440`, `desktop-1280`, `mobile-390`, `mobile-375` — Swimlanes `0` overlaps / `0` clips; round phases `0` overlaps / `0` clips; Projected open issues `0` overlaps / `0` clips.
  - Swimlanes `lanelab` max right edge `122.5` px vs `minBarX` `136` px (`13.5` px clearance).

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
