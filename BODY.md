R11-OWNER-BOOST-DURATION (owner item, tvofi 2026-11-30), built to the approved design `design/R11-OWNER-BOOST-DURATION` df6ea6e208 (design-verdict da6881fc86, ruled again at eb315cf479). It adds a duration the user picks for each boost. In the card, an off channel shows the pills `2 h 4 h 6 h 8 h`. A running channel shows a countdown, a depleting bar, `+1 h` and `Stop`. The new `heatpump_optimizer.set_boost` service carries the duration: it takes `entry_id`, `channel`, `duration` or `extend` (15..480 min) and `active`. The switches publish `started_at`, `finishes_at` and `duration` while on. A length other than two hours persists as `dhw/hours` and `space/hours`. The defaults keep today's behaviour: the switch's `turn_on` and a call that names neither length start two hours, and a two-hour boost stores the bytes it stored before. The learner's settling tail follows the owner's remedy A. `boost.settle_tail` continues `12 h + 6 h * ln(boosted / 2 h)` past the window, capped at its `BOOST_MAX` value (20.32 h). The unknown sum (`None`) is priced at that cap.

Design items, each built here: 1 `boost.press` is the one transaction for the switch and the service; 2 a refused call clears the card's starting state through `serviceFailureText`; 3 the strip shows a block or the global boost mode on its channel; 4 focus ring and P2 contrast in `tests/card_browser.mjs`; 5 `dhw/hours`/`space/hours` in store.py's `"boost"` table, with a restored block held to two hours before any cycle; 6 the strip does not use `_findPinnedEntity`; 7 `settle_tail(None)` and sums from `BOOST_MAX` up return the cap; 8 the features table is restated in place, and `boost_tail_mutants.py`'s projection mutant moves to `boost_duration_mutants.py` M7; 9 neither length means `duration: 120`, pinned by `tests/boost_duration.py`'s null control "a call naming neither length starts the switch's two hours"; 10 the stale "the entities carry no device" comment is gone, and `tests/card.mjs`'s fixture carries `device_id` for the fallback arm; 11 the tail walk is restated as below.

The tail walk's gate (item 11, as the orchestrator ruled under mandate 6893738184, option (a), on BLOCKED.md at 184b92c1bf). `dev/audit/harnesses/boost_press_tail_walk.py` exits 1 unless three things hold. The null control must see: |C(120x1, none)| > |C(120x1, full)|. Each production press arm that remedy A reaches must keep |C| <= |C(120x1, full)|. The perturbation must be seen: `none` on `240x1` (the tail under test removed on an arm remedy A reaches) has to FAIL that bound. The `basecap` rows print as information only and gate nothing. On every arm whose boosted sum passes two hours, the round-10 cap gives the full 12 h tail, so `press_<arm>_basecap` equals `press_<arm>_full` there. A gate on `basecap` would therefore only ask which of two `full` arms leaks more. That depends on the solve's floats, which differ across BLAS builds (CLAUDE.md rule 3). It read 0.0044 > 0.0029 on the design reviewer's machine and 0.0012 < 0.0052 on this one.

## Head

`8c4568c7a70d7a2c9d24651f927aa04b979c340b`, measured against `origin/main` 32a92978692f931f667b72da2dc6b2932ec2a75f at 2026-12-01T09:07Z. origin/main 32a92978692f931f667b72da2dc6b2932ec2a75f is merged at 8c4568c7a7. The merge is there because prepr's no-copies step refused `tests/ha_contract.py`'s `_release`, a base copy of `fault_log._release` that main renamed in #3989 (0a2e8ad7f8). Main's delta includes `coordinator.py`, so every figure below was re-taken at this head.

## Mutation proof

`PYTHONPATH=tests/hastub python3 dev/audit/harnesses/boost_duration_mutants.py` replaces one production line in place, runs `tests/boost_duration.py` or `tests/card.mjs`, and restores the file. It prints `MUTANTS: as expected` and exits 0. M0 (a comment edit) leaves 0 checks red. Every other mutant turns at least one check red:
- M1 `_out_of_bounds` -> `return False`: "the bounds: 15 and 480 minutes are a boost, 14 and 481 are not", "10 and 500 minutes are refused, translated, before any write"
- M2 the extension cap's comparison -> `if False:`: "an extension is capped at BOOST_MAX from the start"
- M3 the clock-step clamp on `_BOOST_WINDOW` instead of `length_of(channel)`: "a clock step back holds a four-hour boost to four hours from the stepped clock"
- M4 `interval_boosted`'s start on the window: "an overlay with no seen start reads its start as until - length"
- M5 the `hours != 2` guard dropped: "null control: a two-hour boost stores no length, the bytes it always stored", "a four-hour boost stores hours: 4"
- M6 the tail capped at the window: "remedy A's tail: 12 h at 2 h (unchanged), 14.43 h at 3 h, 16.16 h at 4 h, 20.32 h at 8 h, past it and for an unknown sum", "a live four-hour boost projects its freeze on its four hours"
- M7 the projection on the two-hour tail: "a live four-hour boost projects its freeze on its four hours"
- M8 the restored block not held: "a restored block is held to two hours before any cycle, under the eight-hour lead"
- M9 the restored length dropped: "a stored four-hour boost restores its length and its start"; M9b the restored boost not held: "a restored boost past its own length is held to it before any cycle; one within it is kept"
- M10 the extension restarts: "an extension adds to the end and keeps the start", "extend: 60 adds an hour and keeps the start"
- M11 the switch's window unpublished: "the boost switch publishes started_at, finishes_at and duration while on"
- M12 tankless not refused: "a hot-water boost on an entry with no tank is refused for that entry"
- M13 `entry_id` ignored: "an entry_id boosts that entry alone, for its duration"
- M14 range unchecked: "10 and 500 minutes are refused, translated, before any write"
- C1 the card's `device_id` fallback dropped: "boost: a renamed switch is found on the plan sensor's device, another entry's is not"
- C2 the card's call without `entry_id`: "boost: a pill sends set_boost with duration 240 and this card's entry_id", "boost: +1 h sends extend 60 and Stop sends active false, both scoped to the entry"
- C3 a refusal that keeps "starting": "boost: a refused call drops starting at once and shows its reason", "boost: the refusal leaves no pending timer"

- `tools/audit/seat/mutant_run.py --diff 32a9297869...HEAD --cmd "python3 tests/boost_duration.py" --max-mutants 500 --report-only` draws every mutant of the diff's added lines. Before the merge, at 1a653dab74, it also reported survivors that were later killed by checks added in 1848ba4720 and the commit after it; each was re-applied by hand and turned the named check red:
  - `boost.py` `BoostState.drop`'s pops, CALL_DEL: "drop forgets the channel's end, its length and its block"
  - `boost.py` `extend`'s cap `> 0` -> `> 1`: "an extension half a second past BOOST_MAX lands on the cap, not past it"
  - `boost.py` `set_channel`'s `refresh: bool = True` -> `False`: "set_channel called on its own asks for a refresh; a press's refresh=False does not"
  - `services.py` `_boost_minutes`'s `// 60` -> `// 61`: "the refusal names the field, the value and the bounds in minutes"
  - `services.py` `handle_set_boost`'s and `switch.py` `_press`'s `refresh=False` -> `True`: "neither press waits on a refresh: each hands its actuation to a background task"
- The survivors left at the head (the same run, at this head, lists exactly these five), each equivalent or pinned elsewhere:
  - `boost.py` `settle_tail` `>= BOOST_MAX` -> `>`: equivalent. At exactly `BOOST_MAX` the formula arm and `_SETTLE_CAP` are both `20:19:03.958200` (compared `==`). Triaged in `tests/mutation_ledger/survivor_triage/boost.py/settle_tail.CMP_BOUND.f5107a57.json`.
  - `boost.py` `extend`'s cap `> 0` -> `>= 0`: equivalent. The arms differ only when the end equals the cap, and the mutant assigns the value already held. Triaged in `.../BoostState.extend.CMP_BOUND.fff63982.json`.
  - `boost.py` `BoostState.restore_boost`'s and `restore`'s block `settle=False` -> `True` (CONST_SWAP): equivalent. Both callers restore only an end strictly after `now` (`dt_util.as_utc(parsed) > dt_util.as_utc(now)`, and the same for a block). `_expire_one` settles only in its `utc_elapsed_seconds(end, now) <= 0` arm, so `settle` is never read on that path.
  - `boost.py` `apply`'s `held.drop(CHANNEL_DHW)` (CALL_DEL): pinned by `tests/entities.py`'s #1527 check, "the boost overlay drops hot-water power where the plant has no hot water". With the call replaced by `pass`, `tests/entities.py` at this head reads `2 of 2826 ENTITY CHECKS FAILED`: "the boost overlay drops hot-water power where the plant has no hot water (#1527)  [dhw_power=4.0]", and "and main() passes the committed table at its own recorded count (the null control)". The second is the CI ratchet's `main()` over the mutated tree. At the unmutated head, `python3 tests/ci_ratchet.py --metrics-dir <dir>` over `script_runs_per_push` rows prints `ci-ratchet: every metric at or under its budget`, rc 0, so that red comes from the mutant, not from this head.

The tail walk's own perturbation is in `## Null control`.

## Null control

- The merge base 32a9297869, with this head's `tests/boost_duration.py` copied in, prints `18 of 20 BOOST DURATION CHECKS FAILED` and exits 1. The count is 20 because a section that raises counts as one red. The two checks that pass there are the default's null controls, "null control: a two-hour boost stores no length, the bytes it always stored" and "active: false cancels". They hold at the base and at the head, so the default duration leaves today's behaviour as it was.
- Tail walk, `none` on `240x1`: `PERTURBATION press_240x1_none: |C +0.0548| vs 0.0052: FAIL (seen)`. With the tail removed on a four-hour boost, the bound fails, so the bound can see a missing tail.
- Tail walk null control: `NULL CONTROL: none differs from full on 7 press arm(s); |C(120x1, none)| 0.0496 vs bound 0.0052: SEES`

## Raise justification

`tests/ci_budgets.json`: `script_runs_per_push` 60 -> 62 and `script_runs_full_case_pr` 72 -> 74 (commit 04d4f15c65; reason in its message and in the file's `reason`). The new `tests/boost_duration.py` is one more script. The closures instrument measures it once and the coverage fast stage once, which is the every-script-once count `tests/entities.py` derives. The raise is approved under the owner's scope-all mandate 6893738184.
Payments tried: (1) Folding the checks into `tests/block_duty.py` moves no budget. It departs from the approved design note (section 6 names a new script beside block_duty.py), and a fixer raises such a departure rather than makes it. (2) The freeze's actuation seam, where `boost.py` and `switch.py` sit, has no seam script that could take the checks. (3) `tests/features.py` is frozen (`dev/audit/harnesses/features_freeze.py`). `tools/audit/archscore/score.py --diff 32a9297869` (the merge base) reads no change either way.
Architecture score: dS +0.0000 NULL

## Figures

- `PYTHONPATH=tests/hastub:tests:custom_components python3 -u dev/audit/harnesses/boost_press_tail_walk.py` (default policies `production basecap full none`), exit 0, run at this head. Its output equals the pre-merge run at 1a653dab74 byte for byte (`diff` of the two outputs). Verdict lines, verbatim:
```
NULL CONTROL: none differs from full on 7 press arm(s); |C(120x1, none)| 0.0496 vs bound 0.0052: SEES
BOUND press_10x1_production: C +0.0049, equal to press_10x1_basecap: UNCHANGED
BOUND press_30x1_production: C +0.0079, equal to press_30x1_basecap: UNCHANGED
BOUND press_60x1_production: |C -0.0013| vs 0.0052: PASS
BOUND press_120x1_production: |C -0.0026| vs 0.0052: PASS
BOUND press_10x4_production: |C -0.0031| vs 0.0052: PASS
BOUND press_240x1_production: |C -0.0004| vs 0.0052: PASS
BOUND press_480x1_production: |C -0.0024| vs 0.0052: PASS
PERTURBATION press_240x1_none: |C +0.0548| vs 0.0052: FAIL (seen)
BASECAP press_240x1_basecap: C -0.0012, equal to press_240x1_full (informational, ungated)
```
- C per press arm on that run (basecap / full / none / production): 10x1 +0.0049 / -0.0026 / -0.0011 / +0.0049; 30x1 +0.0079 / -0.0021 / +0.0050 / +0.0079; 60x1 -0.0012 / -0.0012 / +0.0120 / -0.0013; 120x1 -0.0052 / -0.0052 / +0.0496 / -0.0026; 10x4 -0.0001 / -0.0001 / +0.0213 / -0.0031; 240x1 -0.0012 / -0.0012 / +0.0548 / -0.0004; 480x1 -0.0031 / -0.0031 / +0.0286 / -0.0024
- `PYTHONPATH=tests/hastub python3 tests/boost_duration.py`: `ALL 48 BOOST DURATION CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/block_duty.py`: `ALL 161 BLOCK DUTY CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/plan_view.py && node tests/card.mjs`: `ALL CARD CHECKS PASSED`
- `node tests/card_drift.mjs f2d001c5ba` (the branch's pre-merge base; main's delta touches no card file): `card_drift: 6 state(s) moved and claimed, 44 identical`. The six (`boost_off`, `boost_running`, `boost_expiring`, `boost_no_dhw`, `boost_running_sv`, `editor_schema`) are claimed in `tests/golden/card_claimed_drift.txt`. No existing state moves, so no `docs/img/*.svg` figure goes stale.
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/boost_duration_mutants.py`: `MUTANTS: as expected`, exit 0
- `PYTHONPATH=tests/hastub python3 tests/boost_drift_replay.py`: `ALL 46 BOOST DRIFT CHECKS PASSED`
- `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)` (32a9297869): `Architecture score: dS +0.0000 NULL`
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`
- Gate scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` prints `MODE: FULL`, because the diff changes `tests/run.sh` (the gate itself). The scripts above, which the diff reaches, were run here. CI runs the rest.

## Unpinned sites

Each site below is killed by `tests/boost_duration.py`. `mutant_run.py --diff` drew every one except the two BOOLOP sites and none survived; the two BOOLOP sites (`and` -> `or`) were applied by hand and turned it red. Disposition for each: pinned by `mutation-autofix` at the head.
- `custom_components/heatpump_optimizer/boost.py:108 GUARD_OFF`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/boost.py:244 RETURN_DEL`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/boost.py:249 RETURN_DEL`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/boost.py:318 BOOLOP`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/boost.py:318 GUARD_OFF`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/boost.py:339 RETURN_DEL`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/boost.py:362 GUARD_OFF`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/boost.py:367 GUARD_OFF`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/boost.py:505 CMP_BOUND`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/boost.py:505 RETURN_DEL`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/boost.py:639 GUARD_OFF`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/boost.py:707 BOOLOP`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/boost.py:707 GUARD_OFF`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/boost.py:709 RETURN_DEL`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/boost.py:800 CMP_BOUND*2`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/boost.py:800 RETURN_DEL`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/services.py:674 GUARD_OFF`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/services.py:677 GUARD_OFF`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/services.py:686 RETURN_DEL`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/services.py:696 GUARD_OFF`: pinned by `mutation-autofix`, killed by tests/boost_duration.py
- `custom_components/heatpump_optimizer/switch.py:200 GUARD_OFF`: pinned by `mutation-autofix`, killed by tests/boost_duration.py

- `custom_components/heatpump_optimizer/boost.py:108 CMP_BOUND` (mutant_run survivor): equivalent, triaged in `tests/mutation_ledger/survivor_triage/boost.py/settle_tail.CMP_BOUND.f5107a57.json`
- `custom_components/heatpump_optimizer/boost.py:367 CMP_BOUND` (mutant_run survivor): equivalent, triaged in `tests/mutation_ledger/survivor_triage/boost.py/BoostState.extend.CMP_BOUND.fff63982.json`
- `custom_components/heatpump_optimizer/boost.py:353 CONST_SWAP` and `custom_components/heatpump_optimizer/boost.py:699 CONST_SWAP` (mutant_run survivors): equivalent, a written triage under `## Mutation proof`: both callers restore only an end after `now`, and `_expire_one` reads `settle` only for an end at or before `now`
- `custom_components/heatpump_optimizer/boost.py:599 CALL_DEL` (mutant_run survivor): a value check, `tests/entities.py`'s "the boost overlay drops hot-water power where the plant has no hot water (#1527)", red under the mutant at this head (`## Mutation proof`)

## Red checks

- `budget-raise-gate`: the `tests/ci_budgets.json` raise under `## Raise justification`. It merges on the owner's approving review or under the scope-all mandate 6893738184. No cheaper detector exists: the gate is the instrument for a deliberate raise.
- `mutation`: the mutation ledger records on lines this diff rewrites (the `BoostState.expire`, `interval_boosted`, `settle_tail` and `TimedDutySwitch._press` records) are re-driven by the `mutation-autofix` lane at the head (`ci-autofix.md`). No cheaper detector exists: the lane is the instrument that re-derives them.

## Forward-carry

- `dev/audit/harnesses/boost_press_tail_walk.py` (its docstring's `PERTURBATION` and `BASECAP` verdicts, landed in this diff): the `basecap` perturbation in design-verdict eb315cf479 is blind by construction on every arm past two hours, because basecap equals full there. The harness gates on `none` on `240x1` instead and prints `basecap` as information. The fix reviewer runs this harness at this head, and the design reviewer of this pull request re-checks the ruling (orchestrator, mandate 6893738184, option (a)). Carry: dismissed: ruled and applied in this diff
- Correction to design-verdict eb315cf479, recorded against `dev/audit/harnesses/boost_press_tail_walk.py`'s BOUND: "Remedy A leaks less boost heat than the round-10 cap on every arm it reaches" does not reproduce on this machine. On `60x1` and `10x4`, production's |C| is larger than basecap's (`## Figures`), and both are inside the bound. The gate bounds |C| only and never claimed that ordering. Carry: dismissed: inside bound

## Friction

none
