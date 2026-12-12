R11-OUTSIDE-DHW-APPROACH-LEARNER: a hot-water approach learned per install raises the hot-water leg minimum.

Builds the approved design note at design/r11-outside-dhw-approach-learner 7953395ee25f4842bdf1a253135cb2e1155a95d7 (design review approve, design-verdict f6841a612717). The evidence is the outside contributor Bankaifan's 60 s series (#3529, comment 7556716141): the fixture and the harness blobs of #4205 (d2e52dbe22, 6fcc869012), byte-identical here, so they merge clean whichever lands first.

Owner item a3, quoted from the orchestrator's inbox note 4 (mandate 6893738184, scope `all`, read from the API: posted by `tvofi` on #3394, never edited, in force until 2026-12-15T12:00Z): "a3 (orchestrator under mandate 6893738184, 2026-12-10T01:09Z, after 5 min owner silence): build the learner as designed (design 7953395e, verdict f6841a61). No separate toggle: it rides the feature's existing enable path, so no new config field and no new translations. The owner may reverse this before merge." The diff adds no config field and no translation; configured `mode_leg_dhw_min_minutes` 0 turns the learner off, as it turns off the minimum it raises.

Carry 0 (moved from R11-OUTSIDE-RUNS-RESIDUE, item 0af54cf3: design note d3 of the hot-water short-charge group, a learned approach time per install) is built by this pull request, re-measured at the merge base 44bcd608 (`## Figures`, the series and `learned` lines). The note's own items are built here too: r1 and r4 (the comparison stamp: the stamp check), r2 (`feedback_loop` kept out of the episode void set: the void-set check), r3 (the effect figures), r5 (eviction lowers: the eviction check), r6 and r8 (the climb to the cap under the served minimum and under a frozen supply: the cap check), r7 (the record's new store key: `store.DOMAINS["duty_switch"]` declares its leaves, each whole, and both rich seeds of `tests/finite_boundary.py` write an approach; `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` printed `ALL 131 FINITE BOUNDARY CHECKS PASSED`, and with the seed but no declaration it refused exactly `dhw_approach/raised`, `dhw_approach/samples/0/0..2` and their `~` keys as undeclared), a1 (a pump-entered charge opens no episode: `note_mode_write` is called only on a landed write of the integration), a2 (the approach is to the tank sensor: the module docstring), a3 (ruled, quoted above). The note's "Moved from R11-OUTSIDE-RUNS-RESIDUE carry 3" (the 60 s series) is not built here: the orchestrator's dispatch note routes it to #4205.

Carry 3 of R11-OUTSIDE-DHW-RESTART-HEATING-CUT (items 37eed51e, fde74ff7; routed here by the orchestrator's comms note 1 once #4223 merged first) is built by this pull request: a duty observed under way opens no approach episode. The rule is `note_mode_write`'s `entering` requiring `seen is None`; the check "a hot-water write keeping a charge the pump started (the #3529 observed leg) opens no approach episode" fails without it (`## Mutation proof`). Carry: built here, items 37eed51e

What it does: `dhw_approach` (new, pure) holds the product-limit median of the last 10 kept legs and a persisted raised flag. `duty_switch` opens an episode at a hot-water entry whose supply reads below the tank, closes it passed at the first comparison stamped after entry, books it censored at a mode write leaving hot water, and drops it on the episode void set (`void_cause` without `feedback_loop`, plus a combi store). `duty_legs.entry_rule` takes the latched approach and only raises a hot-water minimum that is on. The arbiter (`duty_switch.leg_rule`) and the planner (`optimizer._leg_rule`, through `OptimizationConfig.dhw_approach_minutes`) read the one latch `_fields` writes.

Departures from the note, each named: (1) the tank value is the configured hot-water probe read through `InputReader.read` (`duty_switch.approach_inputs`), not `inp.state.dhw_temperature`. The comparison's stamp is that reading's, so value and stamp describe one report; on every install where an episode can open (no combi store) both are the potable tank probe. (2) The store key is written only once the approach holds anything, so the record of an install that never learns is byte-identical to today's (the existing round-trip pins read it). (3) The note's section 6 calls `duty_switch.py` over the module limit; at the base it is 706 lines against `MODULE_LOC_LIMIT` 2000, so only `optimizer.py` and `pump_arbiter.py` lines are priced. (4) The `learned` subcommand is a separate harness, `dev/audit/harnesses/dhw_approach_learned.py`, so `dhw_short_charge.py` stays byte-identical to #4205's. (5) The product-limit survival is exact (`fractions.Fraction`), where the note's oracle compares a float at 0.5 within 1e-12: a count ratio meets 0.5 exactly, so no tolerance constant is needed, and the oracle's values are reproduced. (6) `Approach.book_leg` returns nothing; its callers mark the record dirty. (7) A stored leg of 0 minutes is refused on load: no kept leg can be one, since an episode opens only with a minimum above 0. (8) `docs/architecture.md`'s module map lists `dhw_approach.py` (`dev/audit/rounds/round4/D6/claims.py` C33 reads the map against the package).

## Head

`aaf699ecd83e35346d986d08fb91f73a20b0eac1` is one ledger commit (below) on the merge commit b0d70186ca0e0defa87af02a2d20ad148ff52516, which merges origin/main `15612092bf12006db7b44b28a458e807f25312f0` (#4223, R11-OUTSIDE-DHW-RESTART-HEATING-CUT) into the reviewed head `4ab2ae8367250124ab8eb27e0c201a3c38a2b964`; origin/main's tip at 2026-12-12T16:05Z. `tests/structure_budgets.json` and `tests/closures.json` merged by the ledgermerge driver; `duty_switch.py` conflicted in `note_mode_write` and was resolved by hand keeping both sides: #4223's observed-keep leg exactly as merged (`seen`, the leg starting at the observed start, `opens=seen is None`), and this PR's approach episode, whose `entering` now also requires `seen is None`, so a hot-water write that only keeps a charge the pump started opens no approach episode, as it opens no switch episode. That keeps design item a1 (a pump-entered charge opens no episode) true on a tree where an integration write can follow a pump-entered charge. The resolution delta is `git diff 4ab2ae83 b0d70186 -- custom_components tests/features_plan.py` beyond main's own lines: the `entering` line, the docstring clause, and the check "a hot-water write keeping a charge the pump started (the #3529 observed leg) opens no approach episode".

The head's one commit past the merge deletes `tests/mutation_ledger/killed_by/duty_switch.py/note_mode_write.BOOLOP.94dc1c42.json`: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_plan.py` refused it as naming no site the inventory generates (its `old` was the pre-merge `entering` line), and once deleted printed `PIN KILLED: nothing to pin`, rc 0 (`492 unpinned site(s) of 9281 candidate sites, 492 at the ratchet base 15612092`): the inventory draws no BOOLOP on the three-operand line, so the line's proof is the hand mutant in `## Mutation proof`.

Checks at b0d70186, each with its exit code: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` printed `ALL 250 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0 (both #3529 checks of #4223 and every approach check of this PR among them); `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`, rc 0, no budget touched by the resolution; `tests/block_duty.py` rc 0, `tests/debug_collect.py` rc 0, `tests/finite_boundary.py` rc 0. `python3 tests/closure.py select --diff 4ab2ae83` printed `MODE: SCOPED -- 38 script(s) run, 3 scoped out` (main's #4223 files reach them); the rest are left to CI.

### Earlier head (before the merge of main)

`4ab2ae8367250124ab8eb27e0c201a3c38a2b964` merges the authored code head `275769391e006aa5ecd5bcc5a0fbbf2b3558b288`.

`275769391e006aa5ecd5bcc5a0fbbf2b3558b288` is this PR's head: b8e4c08382fee7526436661746ddb632c12c42d0 (the bot's "ci: merge main", parents 383de3182a and origin/main dc0facbae7) merged with b626d12708fe (the `tests/features_model.py` closure re-record), plus one commit renaming `tests/debug_collect.py`'s `_sample` helper to `_accuracy_row`. The merge's tree differs from b8e4c083's only in `features_model.py`'s recorded seconds (`git diff b8e4c083 HEAD^ -- tests/closures.json`): the da/fi/nb translation entries b626d127 adds were already in b8e4c083 through main. Merge base dc0facbae733e874449a7733d8f349964c8c68a0, which is origin/main's tip at 2026-12-12T12:08:38+01:00 (read at 2026-12-12T14:08Z); `git merge-tree --write-tree origin/main HEAD` reports no conflict.

Checks at this head, each with its exit code: `GATE_SCOPE=auto GATE_SCOPE_BASE=b8e4c08382fe GOLDEN_MODE=drift PYTHONPATH=tests/hastub ./tests/run.sh` printed `MODE: SCOPED -- 3 script(s) run, 38 scoped out` (`tests/debug_collect.py`, `tests/doc_claims.py`, `tests/entities.py`) and `7 TEST SCRIPT(S) PASSED; 36 SCOPED OUT AND NOT RUN`, rc 0; the same scoped against the merge base printed `MODE: FULL` (`tests/closure.py changes the gate itself`), a scope CI runs, not reproduced here; `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`, rc 0; `python3 tests/closure.py no-copies` printed `closure: no test file defines a symbol production also defines`, rc 0 (at b8e4c083 and at the merge commit it printed `COPY-CLAIMED: tests/debug_collect.py defines '_sample', which is production's dhw_approach._sample`, rc 1, the null control); `./tests/derive_closures.sh --single tests/features_model.py --record-only --out-dir <rec>` then `python3 tests/closure.py check --in-dir <rec> --partial` printed `closure: committed closures cover every file this run touched`, rc 0, and the same with b8e4c083's `tests/closures.json` printed the same line, so the recording no longer separates the two closures; `PYTHONPATH=tests/hastub python3 tests/debug_collect.py` printed `ALL 194 DEBUG COLLECT CHECKS PASSED`, rc 0; `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_plan.py` printed `PIN KILLED: nothing to pin`, rc 0; the round's `vacuous_probe.py --head HEAD` against the merge base printed `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0 (5 line revert(s), 0 hand-owed)`.

The mutation proof's `optimizer.py:166` site is `optimizer.py:172` since main's merges (the same `_published_levels` revert), re-run at b626d12708fe as `python3 tools/audit/seat/mutant_run.py --probe --diff e6591256e96d350973bd435bed1cd99465754a54...HEAD --mutant 'custom_components/heatpump_optimizer/optimizer.py:172 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_plan.py'` (rc 0); this head changes no production line since (`git diff b626d12708fe HEAD -- custom_components` lists only what main brought):

- `PROOF custom_components/heatpump_optimizer/optimizer.py:172 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`

## Mutation proof

The merge's one new predicate, `duty_switch.note_mode_write`'s `entering` line (`and seen is None`), is a merged line `mutant_run.py --list --diff 4ab2ae83...HEAD` does not draw as `LINE_REVERT`, so it was mutated by hand: with the clause deleted, `PYTHONPATH=tests/hastub python3 tests/features_plan.py` printed `1 of 250 FEATURE CHECKS (PLAN SEAM) FAILED`, rc 1, the one red `FAIL a hot-water write keeping a charge the pump started (the #3529 observed leg) opens no approach episode; ...  [{'kept at this pass': (True, True), 'kept at an earlier pass': (True, False)}]`; at the head the same check is `ok`. The check's null control is its own second row: the same write with the keep stamped at an earlier pass opens an episode at both ends.

Re-run at b0d70186 for the three `duty_switch.py` sites the merge moved (`:552`, `:665`, `:802` below are `:561`, `:682`, `:844` here, the same lines), as `python3 tools/audit/seat/mutant_run.py --probe --diff 15612092bf12006db7b44b28a458e807f25312f0...HEAD --mutant '<site> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_plan.py'` (rc 0):

- `PROOF custom_components/heatpump_optimizer/duty_switch.py:561 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/duty_switch.py:682 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/duty_switch.py:844 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`

Under every kernel CI draws at b0d70186: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_plan.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.

### At 23035656f6ba (before the merge)

Each line the diff draws as `LINE_REVERT`, restored to its base text, run as `python3 tools/audit/seat/mutant_run.py --probe --diff 44bcd608243a2333aecde2f6be61460c67f2bc58...HEAD --mutant '<site> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_plan.py'` at 23035656f6ba; the head's later commits add two lines to `tests/closures.json` and the store declaration with its boundary seed (`git diff --stat 23035656f6ba HEAD`: `tests/closures.json`, `store.py`, `tests/finite_boundary.py`), none of them a line the five sites read:

- `PROOF custom_components/heatpump_optimizer/duty_legs.py:115 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/duty_switch.py:552 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/duty_switch.py:665 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/duty_switch.py:802 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/optimizer.py:166 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`

`duty_legs.py:115` is the fix's own revert (the hot-water minimum no longer raised): the fixture check and the parity check fail on it. `duty_switch.py:665` and `:802` are the arbiter's and the planner's argument, each killed by the parity check. `duty_switch.py:552` is `detach`'s clear, killed by the detach check. `optimizer.py:166` restores the call to the inlined `_published_levels`, which no longer exists. Under every kernel CI draws: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_plan.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (at aa2aed563c14, before the survivor checks were added; SkylakeX at 182 checks, the other three at 183).

## Null control

An install with no learned approach (empty store, the goldens' state) serves every `LegRule` it serves today. The tests: `tests/features_plan.py` "planner and arbiter read one latched approach" (an empty record, a combi store and a minimum of 0 serve 10, 10 and 0); "the samples and the raised flag survive the store" (a record without the key reads empty and writes no key); "no episode opens with ..." (supply at or above the tank, an absent reading, combi, a void cause, minimum off, store not loaded, a re-send). Goldens: `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py` printed `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, and `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all` the same plus `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`; no claim file is touched.

## Figures

- Series at the head, unchanged from #4205's: `python3 -I dev/audit/harnesses/dhw_short_charge.py series dev/audit/harnesses/dhw_short_charge/contrib-2026-12-05-to-07.json` prints approaches 14.5, 15.5, never (1.5 min charge), 1.5, 7.0, never (3.0 min charge). Its null: supply below tank at all six entries.
- Learned at the head: `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/dhw_approach_learned.py learned` prints kept 14.50 15.50 1.50 7.00, short 2, estimate 10.7503 (the median's midpoint of 7.0 and 14.5 on the series' unrounded minutes). At the base no learner exists: the leg is the configured 10. Perturbations, each the null of one figure: `--drop-above 10` gives 0 (gate: two kept); `--drop 15.5` gives 6.9999; `--add-censored 10.75` gives 14.5007; `--append-censored 10.75` holds at or above 10.75 for 14 appends (10.7503, 14.5007 x6, 15, 10.75 x7) and with `--no-latch` reaches 0 at the 10th append; `--append-censored served` climbs to 15 and stays (cap `LEG_MIN_MAX_MINUTES`), 0 from the 10th with `--no-latch`.
- On the arbiter's path: `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/dhw_approach_learned.py learned --tick` drives every charge through `note_mode_write` and a `note_pass` each minute: kept 15.00 15.50 2.00 7.00, estimate 10.9998. Each approach is within one tick of the series: the comparison is stamped at the later of the supply's and the tank's report.
- Effect (carry r3), arithmetic on the series' passed approaches {14.5, 15.5, 1.5, 7.0}, minutes a leg of L serves with supply above the tank, max(0, L - approach) per charge: L 10 gives 0, 0, 8.5, 3.0 (11.5 in all); L 10.75 gives 0, 0, 9.25, 3.75 (13.0); L 11.0 (the tick estimate) gives 0, 0, 9.5, 4.0 (13.5). At every L in [10, 11], 2 of the 4 measured charges end before the pass: an approach equal to the leg minimum ends the leg as supply passes the tank. Solve time and plan cost were not measured: with an empty store every `LegRule` is today's, so a solve differs only on an install that has learned; `tests/stress.py` (1540 s recorded) is left to CI.
- Structure: `python3 tests/structure.py` passes every budget, re-recorded down in the diff (`--record`): `module_excess_loc` 21479 -> 21474: +1 `pump_arbiter.py` (`_switch_context`), +3 `optimizer.py` (one field, one comment line, one continuation of `_leg_rule`), paid by inlining the one-caller, one-expression `_published_levels` into `_realize_draw` (-8, `optimizer.py`).
- Comment ratchet: `python3 tests/comment_ratchet.py` long units 2271 at base and head.

## Architecture score

`python3 tools/audit/archscore/score.py --diff 44bcd608243a2333aecde2f6be61460c67f2bc58`: dS +0.0006 IMPROVES, `coord_footprint` 2478 -> 2477. Mechanism: `duty_switch.detach` (handed the coordinator) clears the open episodes through the record's own `_Record.drop_episodes`, which owns them. The null: with the clear inline as `rec.learner.episode = rec.approach_ep = None`, the same command printed dS -0.0006, `coord_footprint` 2478 -> 2479.

## D12 combination matrix

The note's section 4 matrix, each reachable row with its check in `tests/features_plan.py` (section "hot-water approach learned per install"):

| D12 cell | behaviour | check |
|---|---|---|
| reference: control, mode, supply, DHW probe, combi off | learns; raises after the gate | "the fixture's charges, driven on the 1-min tick ..." and the parity check |
| combi enabled, store not active (35 L buffer) | as reference | "each combi preset ..." (False column) |
| `combi_tank` internal_coil / tank_in_tank / external_station, store active | no episode; latch 0; minimum = configured | "each combi preset ..." (True column), "no episode opens ... a combi store", parity check "combi" |
| combi turned on mid-episode, or with samples stored | episode dropped; latch 0, samples kept | episode void set check ("combi turned on"); parity "combi" |
| DHW probe absent | no episode | "no episode opens ... no tank reading" |
| supply absent | no episode | "no episode opens ... no supply reading" |
| supply reporting every 5 min | closes at its first report above tank, 0 to 5 min after the 1-min close | "a supply reporting every 5 min ..." |
| polling readings stamped before entry | not a close | stamp check, "polling, stamped before entry" |
| supply on change (never seen polling) | stamped at the tick; closes at its report | stamp check, "on-change supply, held" |
| DHW probe on change, falling below a held supply | closes at the tick | stamp check, "on-change tank falls ..." |
| age ahead of the reading clock | unknowable, no close | stamp check |
| mode entity absent / read-only | no write lands, no episode | not reached by new code: `note_mode_write` is called only on a landed write |
| duty mode observe / off | `plan_control` false: episode dropped, none opened | void-set check "not plan control" |
| booster / backup heater lit, defrost, supply off, boost | episode dropped or none opened | void-set check; "no episode opens ... boost held" |
| power-feedback loop moved | episode kept, closes passed | void-set check "feedback loop moved" |
| compressor modulation any | not read by the episode or the rule | not reached |
| buffer probe present, combi off | the DHW probe is read, the buffer probe is not | reference (`approach_inputs` reads `CONF_DHW_TEMP_ENTITY` only) |
| units °C / °F / K, supply and DHW differing | converted to °C by `InputReader.read` | "the supply and the tank are read in °C ..." |
| layout, mixing valve, two-zone, emitters | not reached: no key read by the four host files' new code | not reached |
| climate summer_cool | a cooling write is not `MODE_DHW` | not reached |
| configured minimum 0 | no episode; dhw_min 0 | "no episode opens ... minimum off"; parity "minimum off" |
| raised flag set, no pass in the window | estimate = largest kept duration >= 10.75 | "once raised, legs cut at the learned minimum ..." and the gate control |
| frozen supply (carry r8) | censored at the served minimum each time; climbs to the cap, never past it | "legs censored at the minimum served each time climb to the cap ..." |
| actual-duty role (#4223) mapped, hot water written over a charge observed under way at this pass | no approach episode; the leg starts at the observed start | "a hot-water write keeping a charge the pump started ..." ("kept at this pass") |
| actual-duty role unmapped, or its keep stamped at another pass | as reference: an episode opens at the write | same check ("kept at an earlier pass"); every reference row above runs with `observed_keep` unset |

## Red checks

At b0d70186 no CI has run yet. At the previous head 4ab2ae8367250124ab8eb27e0c201a3c38a2b964 (`gh api repos/tvofi/heatpump_optimizer/commits/4ab2ae83.../check-runs`, read before this push): `gate`, in the owed set, red (job 150671964012) as the roll-up only, printing `FAIL run(s) [48985382267] at this head are still being judged; their gate decides` while `tests / closures`, `tests / coverage` and a `tests / fast (3.14)` shard were still in progress; no other completed check was red. A roll-up of runs not yet finished names no defect of the diff, so no cheaper detector is owed.

### At b8e4c08382fe (an earlier head)

Measured at b8e4c08382fe (CI run 48967154980), the reds on its check runs (`gh api repos/tvofi/heatpump_optimizer/commits/b8e4c083.../check-runs`, every conclusion other than success, skipped or neutral):

- `tests / closures`, in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints, red at b8e4c08382fe (job 150611512241) at its `python tests/closure.py no-copies` step: `COPY-CLAIMED: tests/debug_collect.py defines '_sample', which is production's dhw_approach._sample`; the closure check in the same job printed `closure: committed closures cover every file this run touched`. Cause: this PR's `dhw_approach._sample` shares a name with `tests/debug_collect.py`'s accuracy-row helper (on main since 15b0a2bfd3, #1940); every head since the module was added carries both. Repaired at this head by renaming the test helper `_accuracy_row` (production's `_sample` keeps the mutation-ledger anchors keyed on it). Cheaper detector: it exists, `tools/pr/prepr.sh`'s no-copies step (`copies_line`, under a second), which refuses this before a push on a code-lane run, but a run with `PREPR_SKIP_CODE` (the owner's scoped-prepr ruling for every seat) prints `skip code-keyed steps: PREPR_SKIP_CODE: diff mutants, no-copies` (`tools/pr/prepr.sh`, the code-keyed group around `COPIES_LINE`), so a seat following the ruling does not run it. State (d): the detector was sound and the ruling moved its precondition. No countermeasure built here: the step is under a second and could run outside the skipped group, a change to `prepr.sh` outside this PR's seam.
- `gate`, in the owed set, red at b8e4c08382fee (job 150643811917) as the roll-up only: it printed `FAIL tests / closures: failure (this run)` and nothing else.
- `tests / replay` (not owed), red at b8e4c08382fe (job 150611512282): `owner-2026-10-30-away.json` cycle_cost `cpu_ratio 597.8 over its budget 589.7` (graded on `ref_ms 23.89 (class None)`), the only one of 206 replay checks to fail. Not measured here; the earlier head's `synthetic-dhw-only.json` excursion was measured inside its null control's spread, and no budget is touched.
- The reds the brief lists from b8e4c083's earlier runs (`governance / instrument-self-tests`, `tests / closures-autofix`, `tests / fast (3.14)` shards, `tests / nightly-status`) are not on its current check runs (the API lists only the three above).

## Unpinned sites

`none`: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_plan.py` at 23035656f6ba printed `PIN KILLED: 33 pinned, 0 left unpinned`; earlier runs pinned the rest, and each survivor they found is killed by a check this diff adds (the exact-survival rows, the load bounds 1440 min, 10 samples and tallies 0 and 1e9, a booking reaching the store, a comparison stamped at entry, a void pass crossing the tank, a leave at the entry instant, a re-reported source read as polling) or removed with its site (the tolerance constant, `book_leg`'s return). Five pins whose lines the exact survival edited were deleted by hand for `mutation-autofix` to re-pin, as were the two on `DutySwitchLearner.from_record` and `leg_rule`.

## Forward-carry

- D12 gap outside scope, a combi store learns no approach: no combi hot-water leg is priced as a scored candidate (`optimizer.py` combi branch), so a learned combi minimum has no reader. Carry: dismissed: no combi hot-water leg is priced as a candidate, so a learned combi minimum has no reader
- D12 gap outside scope, a temperature unit outside `TEMPERATURE_UNIT_TO_C` is adopted raw by `InputReader.read`, here as in every supply/tank comparison. Carry: dismissed: a reader-wide behaviour the reader's docstring records, not reached only by this change

## Friction

- prepr.sh: unclear: `PREPR_SKIP_CODE`, which the owner's ruling sets on every seat's prepr, also skips the sub-second no-copies step, so this PR's `tests / closures` red reached CI. Carry: dismissed: the step's placement is prepr's, outside this group's seam; recorded for the round-end friction triage
- gate-scoping.md: cost: the new module's closures took 27 recordings here (one `--single`, 24 with `--scripts-from`, `guard_pins.py` in a merged tree, and `arch_score_head.py`, about 33 min on three lanes; a four-lane run was lost to a container restart). Carry: dismissed: a new production module imported by a widely read one is re-recorded once, as gate-scoping.md states
- fixer.md: unclear: `mutation_table.py --pin-killed` refuses to write when HEAD moves during its run, and a run of about an hour was lost to a commit made beside it. Carry: dismissed: the refusal is the tool's stated behaviour; recorded so a later seat holds HEAD still for the run

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`. The series is Bankaifan's (#3529), contributed to this repository and already cut into its fixture by #4205.


