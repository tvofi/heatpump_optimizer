R11-OWNER-BOOST-DURATION (owner item, tvofi 2026-11-30), built to the approved design `design/R11-OWNER-BOOST-DURATION` df6ea6e208 (design-verdict da6881fc86, ruled again at eb315cf479). It adds a duration the user picks for each boost. In the card, an off channel shows the pills `2 h 4 h 6 h 8 h`. A running channel shows a countdown, a depleting bar, `+1 h` and `Stop`. The new `heatpump_optimizer.set_boost` service carries the duration: it takes `entry_id`, `channel`, `duration` or `extend` (15..480 min) and `active`. The switches publish `started_at`, `finishes_at` and `duration` while on. A length other than two hours persists as `dhw/hours` and `space/hours`. The defaults keep today's behaviour: the switch's `turn_on` and a call that names neither length start two hours, and a two-hour boost stores the bytes it stored before. The learner's settling tail follows the owner's remedy A. `boost.settle_tail` continues `12 h + 6 h * ln(boosted / 2 h)` past the window, capped at its `BOOST_MAX` value (20.32 h). The unknown sum (`None`) is priced at that cap.

Design items, each built here: 1 `boost.press` is the one transaction for the switch and the service; 2 a refused call clears the card's starting state through `serviceFailureText`; 3 the strip shows a block or the global boost mode on its channel; 4 focus ring and P2 contrast in `tests/card_browser.mjs`; 5 `dhw/hours`/`space/hours` in store.py's `"boost"` table, with a restored block held to two hours before any cycle; 6 the strip does not use `_findPinnedEntity`; 7 `settle_tail(None)` and sums from `BOOST_MAX` up return the cap; 8 the features table is restated in place, and `boost_tail_mutants.py`'s projection mutant moves to `boost_duration_mutants.py` M7; 9 neither length means `duration: 120`, pinned by `tests/boost_duration.py`'s null control "a call naming neither length starts the switch's two hours"; 10 the stale "the entities carry no device" comment is gone, and `tests/card.mjs`'s fixture carries `device_id` for the fallback arm; 11 the tail walk is restated as below.

The tail walk's gate (item 11, as the orchestrator ruled under mandate 6893738184, option (a), on BLOCKED.md at 184b92c1bf). `dev/audit/harnesses/boost_press_tail_walk.py` exits 1 unless three things hold. The null control must see: |C(120x1, none)| > |C(120x1, full)|. Each production press arm that remedy A reaches must keep |C| <= |C(120x1, full)|. The perturbation must be seen: `none` on `240x1` (the tail under test removed on an arm remedy A reaches) has to FAIL that bound. The `basecap` rows print as information only and gate nothing. On every arm whose boosted sum passes two hours, the round-10 cap gives the full 12 h tail, so `press_<arm>_basecap` equals `press_<arm>_full` there. A gate on `basecap` would therefore only ask which of two `full` arms leaks more. That depends on the solve's floats, which differ across BLAS builds (CLAUDE.md rule 3). It read 0.0044 > 0.0029 on the design reviewer's machine and 0.0012 < 0.0052 on this one.

## Head

`5b534f8fd8198d278e435c259142c9b7e0f19e88`, measured against `origin/main` 42d4b33cf33334bf79fdf5f6e1486221d948430e at 2026-12-02T05:04Z. It is the round-2 commit 176188c356 (on e9977fa8ba, merge base 45adde4a60) with `origin/fix/r11-owner-boost-duration` 2b69929ed3 merged in: the merge-main bot's `ci: merge main` of 42d4b33cf3, which moved the pull request's head while this round was built. The last commit, 5b534f8fd8, adds `fault_hold.py` to `tests/boost_duration.py`'s closure (`## Red checks`, `tests / closures`). That merge touches none of the round's changed files (`git diff --stat 176188c356 fb541c3a96 -- custom_components/heatpump_optimizer/services.py custom_components/heatpump_optimizer/www/ custom_components/heatpump_optimizer/boost.py custom_components/heatpump_optimizer/switch.py tests/card.mjs tests/boost_duration.py tests/card_rig.mjs` prints nothing); after it `tests/boost_duration.py`, `tests/plan_view.py && tests/card.mjs` and `tests/structure.py` were re-run at this head (`## Figures`). Figures marked "round 2" were taken at 176188c356; figures not so marked were taken at e9977fa8ba (the fix reviewer re-took them there, verdict/3998 `## Evidence`). This round's own delta, which changes only `services._boost_minutes` and `BoostState`-free `BoostStrip.press` plus their tests, the mutant driver and one mutation pin, reaches none of the earlier figures: `boost_press_tail_walk.py` imports neither changed file (`grep -n 'services\|set_boost\|card' dev/audit/harnesses/boost_press_tail_walk.py` prints nothing).

## Round 2: the blocked verdict at e9977fa8ba

- Block, `BoostStrip.press` sent `set_boost` with no `entry_id` when `configEntryId` returned `null` (a rejecting `config/entity_registry/get`, or an entry with no `config_entry_id`), which the service reads as every loaded entry. Now `press` refuses the tap when the id is null: it makes no call, drops "starting" through `_refused`, and shows `boost.no_entry` ("This card cannot tell which heat pump it belongs to, so it sent no boost; reload the page and try again", with sv and de) on the row. Every call sends `entry_id: entryId` unconditionally, so the all-entries arm is unreachable from the card, as design df6ea6e208 section 3 requires. Alternatives considered: disabling the pills until the registry answers costs a registry round-trip per render and leaves a failed lookup with a dead control and no reason; resolving the entry from `hass.entities` is impossible (it carries the device, not the entry, as `openHaLink`'s comment records). The refusal reuses the existing refusal path (`_refused`, `errors`), no parallel one.
- Note, `_boost_minutes` let `vol.Coerce(float)`'s `nan` and `inf` reach `timedelta` as an uncaught `ValueError`/`OverflowError`. It now catches exactly what `timedelta` refuses (`ValueError`, `OverflowError`) and refuses it with the translated `boost_invalid_duration`, before any write. The catch was taken over a `math.isfinite` check because a finite value past `timedelta`'s range (`1e300`) raises `OverflowError` too, which an `isfinite` check misses; the check drives `1e300` for that reason.
- Class, by the rule `grep -n '"set_boost"' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`: one site, `BoostStrip.press`, closed in this diff. The other `configEntryId` readers (`openHaLink`, `downloadDiagnostics`, `healthDebugRefresh`; `grep -n 'await configEntryId' ...card.js`) make no unscoped service call on a null id: the first two link the integration page, the third returns.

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
- M14's site is now `if length is None or boost.length_refused(length):` (same mutant, `if False:`); it also reddens "a length no timedelta holds (nan, inf, -inf, 1e300) is refused, translated, before any write"
- M15 (new) the unholdable length read as no length, `if length is not None and boost.length_refused(length):`: "a length no timedelta holds (nan, inf, -inf, 1e300) is refused, translated, before any write", "a hot-water boost on an entry with no tank is refused for that entry"
- C2's site is now `const data = { channel, ...fields, entry_id: entryId };` (same mutant, `entry_id` dropped)
- C4 (new, the verdict's owed mutant) the round-1 spread restored and the guard removed: "boost: with a rejecting registry, a pill sends no set_boost, drops starting and says why", "boost: with a rejecting registry, +1 h and Stop send no set_boost", and the same two "with a registry entry with no config entry"
- C5 (new) the null-id guard dropped alone: the same four checks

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

- Round 2, `dev/audit/harnesses/boost_duration_mutants.py` re-run at this head: `MUTANTS: as expected`, exit 0, M0 0 checks red. Round 2 baseline: e9977fa8ba's `heatpump-optimizer-card.js` with this head's `tests/card.mjs` prints `4 CARD CHECK(S) FAILED`, exactly the four "boost: with ..." checks, rc 1; e9977fa8ba's `services.py` with this head's `tests/boost_duration.py` prints `1 of 49 BOOST DURATION CHECKS FAILED`: "a length no timedelta holds ... [ValueError: cannot convert float NaN to integer]". At this head both pass (`ALL CARD CHECKS PASSED`; `ALL 49 BOOST DURATION CHECKS PASSED`).
- The merge base 32a9297869, with this head's `tests/boost_duration.py` copied in, prints `18 of 20 BOOST DURATION CHECKS FAILED` and exits 1. The count is 20 because a section that raises counts as one red. The two checks that pass there are the default's null controls, "null control: a two-hour boost stores no length, the bytes it always stored" and "active: false cancels". They hold at the base and at the head, so the default duration leaves today's behaviour as it was.
- Tail walk, `none` on `240x1`: `PERTURBATION press_240x1_none: |C +0.0548| vs 0.0052: FAIL (seen)`. With the tail removed on a four-hour boost, the bound fails, so the bound can see a missing tail.
- Tail walk null control: `NULL CONTROL: none differs from full on 7 press arm(s); |C(120x1, none)| 0.0496 vs bound 0.0052: SEES`

## Raise justification

`tests/ci_budgets.json`: `script_runs_per_push` 60 -> 62 and `script_runs_full_case_pr` 72 -> 74 (commit 04d4f15c65; reason in its message and in the file's `reason`). The new `tests/boost_duration.py` is one more script. The closures instrument measures it once and the coverage fast stage once, which is the every-script-once count `tests/entities.py` derives. The raise is approved under the owner's scope-all mandate 6893738184.
Payments tried: (1) Folding the checks into `tests/block_duty.py` moves no budget. It departs from the approved design note (section 6 names a new script beside block_duty.py), and a fixer raises such a departure rather than makes it. (2) The freeze's actuation seam, where `boost.py` and `switch.py` sit, has no seam script that could take the checks. (3) `tests/features.py` is frozen (`dev/audit/harnesses/features_freeze.py`). `tools/audit/archscore/score.py --diff 32a9297869` (the merge base) reads no change either way.
Architecture score: dS +0.0000 NULL

## Figures

- Post-merge, at the `## Head` SHA: `PYTHONPATH=tests/hastub python3 tests/boost_duration.py`: `ALL 49 BOOST DURATION CHECKS PASSED`; `python3 tests/plan_view.py && node tests/card.mjs`: `ALL CARD CHECKS PASSED`; `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. The whole-branch scope (`closure.py select --diff 42d4b33cf3`) reads `MODE: FULL` (the branch changes `tests/run.sh`); CI runs the rest.
- Round 2, re-taken at `176188c356`: `python3 tests/closure.py select --diff e9977fa8ba --workdir "$D"` (this round's delta) prints `MODE: SCOPED -- 19 script(s) run, 18 scoped out`. Each `scope.run` script was run with `PYTHONPATH=tests/hastub` (`NODE_OPTIONS=--max-old-space-size=8192` for node: at node v26.13.1's default heap `node tests/card.mjs` aborts here with `FATAL ERROR: Ineffective mark-compacts near heap limit` after its last health check, a local workaround): every one exits 0 except `tests/entities.py` (`1 of 2849 ENTITY CHECKS FAILED`, the one named under `## Red checks`) and plain `tests/golden.py`, whose strict mode reports this machine's BLAS drift; `GOLDEN_MODE=drift GOLDEN_REF=45adde4a60 python3 tests/golden.py` exits 0: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against 45adde4a607abc554c283c807a5484b628fa19fe`. `node tests/card_drift.mjs 45adde4a60`: `card_drift: 6 state(s) moved and claimed, 44 identical` (the refusal row draws only after a failed lookup, which no drift state renders). `python3 tools/audit/archscore/score.py --diff 45adde4a60` and `--diff e9977fa8ba`: both `Architecture score: dS +0.0000 NULL`. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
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
- `PYTHONPATH=tests/hastub python3 tests/boost_duration.py` (re-taken at this head): `ALL 49 BOOST DURATION CHECKS PASSED`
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
- `custom_components/heatpump_optimizer/services.py:680 GUARD_OFF` (round 2, the rewritten `if length is None or boost.length_refused(length):`): killed by tests/boost_duration.py (driver mutant M14, `if False:`, `## Mutation proof`); pinned by `mutation_table.py --pin-killed` at this head, replacing the stale `_boost_minutes.GUARD_OFF.6494d588` pin of the old line

- `custom_components/heatpump_optimizer/boost.py:108 CMP_BOUND` (mutant_run survivor): equivalent, triaged in `tests/mutation_ledger/survivor_triage/boost.py/settle_tail.CMP_BOUND.f5107a57.json`
- `custom_components/heatpump_optimizer/boost.py:367 CMP_BOUND` (mutant_run survivor): equivalent, triaged in `tests/mutation_ledger/survivor_triage/boost.py/BoostState.extend.CMP_BOUND.fff63982.json`
- `custom_components/heatpump_optimizer/boost.py:353 CONST_SWAP` and `custom_components/heatpump_optimizer/boost.py:699 CONST_SWAP` (mutant_run survivors): equivalent, a written triage under `## Mutation proof`: both callers restore only an end after `now`, and `_expire_one` reads `settle` only for an end at or before `now`
- `custom_components/heatpump_optimizer/boost.py:599 CALL_DEL` (mutant_run survivor): a value check, `tests/entities.py`'s "the boost overlay drops hot-water power where the plant has no hot water (#1527)", red under the mutant at this head (`## Mutation proof`)

## Red checks

- `budget-raise-gate / budget-raise-gate`: red at every head since the raise (e9977fa8ba, 2b69929ed3 and earlier), the gate that reads the `tests/ci_budgets.json` raise under `## Raise justification`; it clears on the owner's approving review or under mandate 6893738184. No cheaper detector exists: it is the instrument for a deliberate raise.
- `tests / closures`: red at 2b69929ed3 (the merge-main bot's head), `UNDER-SCOPED: tests/boost_duration.py really reads 1 file(s) the committed closure does not list: custom_components/heatpump_optimizer/fault_hold.py`, a file main's #3872 added and the merged coordinator now imports. Repaired in this head by `./tests/derive_closures.sh --single tests/boost_duration.py` (one added closure entry, `fault_hold.py`). The cheaper detector exists and ran: `prepr.sh`'s `ci predict` step, which at fb541c3a96 printed "no closures ... red predicted (a data-file read is not seen)"; an import edge reached only through a merged main is outside what it traces, and `closures-autofix` is the standing repair (`ci-autofix.md`), at no extra standing cost.
- `tests / mutation`: red at earlier heads (8c4568c7a7, cb1c70c96c, da1d55bb48, 5e6544b14c, d3b64930bc) on unpinned or stale ledger records of lines this branch rewrites; `mutation-autofix` pinned them (c364214927 `ci: pin killed mutants`), and this round's one new site is pinned in this head (`## Unpinned sites`). `prepr.sh`'s `ci predict` at this head predicts no ledger red. No cheaper detector: `ci predict` is the local one and ran.
- `governance / instrument-self-tests`: red at 5e6544b14c (a merge of `origin/main` into the branch), `FAIL SCOPES null: the planned shape ... passes check_scopes`, the audit-seat grader's own null control over main's D5 seat re-cut (d3b64930bc, a main commit). It reads none of this branch's files; `prepr.sh`'s `ci predict` at this head predicts no instrument red. Cause outside this diff, owned by main's audit-seat lane.
- Local only, not a CI result: `tests/entities.py`'s "a measured script's late-writing descendant is waited for, not recorded as nodata" failed on this machine. It drives the coverage re-validation stage's wait for a late-writing descendant (`_coverage_revalidation(..., late=True)`, a 300 s wait bound) and reads none of this round's five changed files; the machine was running `golden.py` and the card suite beside it. CI's `tests` run of `tests/entities.py` at this head is the authority. Carry: dismissed: a local timing run, CI judges it

## Forward-carry

- `dev/audit/harnesses/boost_press_tail_walk.py` (its docstring's `PERTURBATION` and `BASECAP` verdicts, landed in this diff): the `basecap` perturbation in design-verdict eb315cf479 is blind by construction on every arm past two hours, because basecap equals full there. The harness gates on `none` on `240x1` instead and prints `basecap` as information. The fix reviewer runs this harness at this head, and the design reviewer of this pull request re-checks the ruling (orchestrator, mandate 6893738184, option (a)). Carry: dismissed: ruled and applied in this diff
- Correction to design-verdict eb315cf479, recorded against `dev/audit/harnesses/boost_press_tail_walk.py`'s BOUND: "Remedy A leaks less boost heat than the round-10 cap on every arm it reaches" does not reproduce on this machine. On `60x1` and `10x4`, production's |C| is larger than basecap's (`## Figures`), and both are inside the bound. The gate bounds |C| only and never claimed that ordering. Carry: dismissed: inside bound

## Friction

none
