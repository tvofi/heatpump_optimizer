R11-D12-peak-guard-lever (D12 survey pass 3, gap P3-G2, at `handoff-body/r11-d12-survey-p3` 66fcb7282b64). The live peak guard has exactly two levers: DHW suppression (`ThermalState.peak_guard_active`, read by the DHW planner) and the displace nudge through `async_publish_current_action`, which reaches only the two ECL110 topics and `CONF_HEAT_CURVE_DISPLACE_ENTITY`. Registration checked only that the guard was enabled and a meter existed, and the options flow offered the row unconditionally, so an install with no hot water and no heat-curve surface latched the guard and published `peak_guard_suppressing` True (coordinator data, `payload.py`, the comfort-at-risk event) while nothing was held back.

**The fix.** One predicate, `power_guard.has_lever(config)`: `dhw_enabled_from_config` (the rule the thermal model's `dhw_enabled` is built from) or any of `CURVE_SURFACE_KEYS` (the ECL110 `/set` and legacy command topics, the heat-curve entity: the keys `heat_curve.publish` writes through, the persistent kind included). It is read in three places, one per surface:

- `GuardState.lever`, set once at construction (`GuardState(lever=has_lever(self._ctx._config))`): a lever-less `GuardState.update` returns False before folding, so the flag never latches and no transition is spawned, whoever calls the handler.
- `GuardState.dormant_reason(meter)`: the setup's two refusals (no meter, no lever) in one warning shaped like the existing dormant one; a lever-less install registers no listener.
- `config_flow`'s two guard rows (`CONF_PEAK_GUARD_ENABLED`, `CONF_PEAK_GUARD_MARGIN_KW`) take `when=power_guard.has_lever`, the registry's existing reveal mechanism: not offered without a lever.

The option text (`strings.json`, `translations/en.json`, `de.json`, `sv.json`, `docs/configuration.md`) now names each lever with the condition it acts under and that the row is offered only where one exists; `docs/automations.md`'s `peak_guard_suppressing` field names what the guard holds back and that it is never true on an install with neither.

**Alternatives and why each lost.** (1) Gate registration alone: the survey's harness drives `_on_power_event` directly and still read 1 (measured with only the registration gate applied, an uncommitted step before c005355e29); the flag's truth then rests on a listener never being attached. (2) A `has_lever` branch in the coordinator's setup and handler: it worked, but `tools/audit/archscore/score.py --diff` read `coord_footprint` 2473 -> 2476 (inadmissible), and the decision is the guard's own (`power_guard`'s docstring: "the decision is a pure function"). (3) A new `lever` keyword on `GuardState.update`: breaks the in-tree harness `dev/audit/rounds/round11/D3/s1/probe_5e8d48ef.py`, whose spy fixes `update`'s signature; a field set at construction leaves the signature and every direct `GuardState()` user unchanged (`lever` defaults True). (4) Folding "no lever" into `floor_hold`: a different concept under the same name.

**The enumeration rule** (the brief's), at the head: `grep -n "peak_guard\.\(suppressing\|active\)\|peak_guard_active" custom_components/heatpump_optimizer/*.py` returns 8 lines. Every one reads `GuardState.suppressing` or carries it, so each is closed by the flag never latching without a lever:

| line | reader | disposition |
|---|---|---|
| `coordinator.py:6104` | `peak_guard_active=self._peak_guard.suppressing` into the solve's state (DHW planner) | closed here: the flag cannot latch without a lever |
| `coordinator.py:7472` | the displace nudge in `async_publish_current_action` | closed here: same |
| `coordinator.py:7866` | `peak_guard_suppressing` in the published data (`payload.py`, `notifier.py`'s comfort-at-risk event) | closed here: same; the harness reads this field |
| `coordinator.py:8587` | `ctx.publish(peak_guard_active=...)` on a transition | closed here: a lever-less `update` reports no change |
| `coordinator.py:8614` | `_async_peak_guard_transition`'s docstring | text, no reader |
| `coordinator.py:8618` | the transition's reason | closed here: no transition is spawned |
| `dhw_planner.py:1233` | `getattr(initial_state, "peak_guard_active", False)` | closed here: reads the state above |
| `thermal_model.py:2053` | the `peak_guard_active` field's declaration | definition, no reader |

**D12 combination matrix** (owner order 2026-12-04/05): DHW {absent, present} x curve surface {none, ECL110 set, ECL110 legacy, number offset, persistent} x meter {absent, present} = 20 rows, one check in a new span of `tests/features_actuation.py`, `R11-D12-peak-guard-lever` (`the guard registers only where a meter and a lever exist, over all 20 D12 rows`), each row through the real coordinator construction, `_async_setup_peak_guard` and `has_lever`: registered iff a meter and a lever exist, and `GuardState.lever` iff a lever exists. Further rows: the lever-less plant's two over-fuse events through the real `_on_power_event` latch nothing (no flag, no state flag, no evidence), the same events with the ECL110 lever engage (the null); a lever-less `GuardState` reports no change on three crossing projections where one with a lever engages on the second (the null); a bare `GuardState()` keeps a lever; the dormant reasons name the meter first, then the lever; `dhw_enabled: False` with a tank volume, and an empty topic, are no lever. The options page (`tests/config_flow_steps.py`, `the peak guard's rows render only where the guard has a lever`), rendered: none, DHW switched off -> no rows; DHW, ECL110 set, ECL110 legacy, curve entity -> both rows.

**Test-side edits beyond the new checks.** Plants that drive the engaged guard now carry the ECL110 `/set` topic as their lever: `tests/features.py`'s registration and fuse-engage plants, `_c2`, `_guard_after_two_events` and `_ls_guard_coord`, each on an existing line (`tests/features.py` is frozen: `dev/audit/harnesses/features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`, 106451 lines as at the base), and `tests/guard_pins.py`'s `_lrn_power`. `tests/config_flow_steps.py`'s `REGISTRY_SEED` carries the topic so the registry walk still renders the guard's rows. `dev/audit/rounds/round4/D6/claims.py`'s option pages render with the topic, so C30/C31 compare 98 and 105 rows as at the merge base (97 and 104 without it). The survey's harness is committed byte for byte (sha1 below) at `dev/audit/rounds/round11/D12-survey-p3/peak_guard_lever.py`, and `tests/closures.json`'s `harness_headers.py` recording (`derive_closures.sh --single`) lists it.

## Head

`ec0eec251c84a40026c1479c8afea1aaaf6ef9bb` is the head (`date -u` 2026-12-06T21:15Z): the PR head 58e57dddd0 (handoff `r11-d12-peak-guard-lever-4155-merge` e0dea711 with origin/main f119b8260f merged) and one commit, ec0eec251c, re-measuring the five `killed_by` ledger entries this diff adds. No production or test-script line changed since e893ee96; the figures below naming earlier heads describe production equal to this head's. At this head `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`, `tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 30 script(s) run, 10 scoped out.`, and `PYTHONPATH=tests/hastub python3 tests/features_actuation.py` prints `ALL 117 FEATURE CHECKS (ACTUATION SEAM) PASSED`. `PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` (scoped; code steps run) at this head: `PRE-PR: ec0eec251c84a40026c1479c8afea1aaaf6ef9bb ... rc=0 elapsed=2149s`, its one `check` line the `tests/golden/claimed_drift.txt` change this branch intends (the `config_flow` claim, Null control).

The earlier re-pin head 2d3916f02a (`handoff/r11-d12-peak-guard-lever-4155-red`) is not carried: by 58e57dddd0 the `mutation-autofix` commit 86a6eade27 (`ci: pin killed mutants`) had written the same five entries, two of them naming another driver (the setup's dormant-reason guard `9f7dded8` by `tests/features.py`, `has_lever`'s return `558e0e24` by `tests/structure.py`), so 2d3916f02a's five files collided add/add. ec0eec251c removes the five entries and re-runs `--pin-killed` on this head (Unpinned sites); three come back byte-identical and the two above now name `tests/features_actuation.py`, the script holding the checks that read the lever decision.

Earlier record (2d3916f02a):
`2d3916f02ab148a6dcb080e82121537cbea40983` was the head (`date -u` 2026-12-06T16:21Z): b2e107edaf (the merge-main bot's move over e893ee96) with origin/main 66f542ec14 merged (b4480b9500, no conflict; `tests/structure_budgets.json` resolved by its ledger driver to `module_excess_loc` 21666) and one commit, 2d3916f02a, adding the five `killed_by` ledger entries listed under Unpinned sites. No production or test-script line changed since e893ee96; the figures below naming earlier heads describe production equal to this head's. At this head `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`, and `tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 30 script(s) run, 10 scoped out.`

Earlier record (e893ee96):
e893ee962b6196decfc25ca55dfd1ef2909cb8d2 is the head, over the merge base 4ef23b9b357b (origin/main at 2026-12-06T13:36Z, `date -u` 2026-12-06T14:53Z). The survey harness, `tests/structure.py`, the architecture score and `tests/config_flow_steps.py` were re-run at production equal to the head's (unchanged since 0d3353e290).

The scoped gate, `HPO_GATE_LOCK_LABEL=... GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=4ef23b9b357b ./tests/run.sh`, ran at 27a12c4a7f: `MODE: SCOPED -- 30 script(s) run, 10 scoped out.`, `2 TEST SCRIPT(S) FAILED`, rc 1. Both were repaired and re-run alone at the later heads:

- `tests/env_drift.py --all`: the `config_flow` fixture moved unclaimed (the gate started before f19a4a3999); re-recorded and claimed, it passes at f19a4a3999 (`## Null control`).
- `tests/entities.py`: `tests/features.py keeps the freeze` refused 106534 lines over the 106452 cap (new checks appended to the frozen script). The checks moved to `tests/features_actuation.py` (4bc4ba1bfc); `PYTHONPATH=tests/hastub python3 tests/entities.py` then printed `ALL 2896 ENTITY CHECKS PASSED`, rc 0.

The other 28 scope scripts passed at 27a12c4a7f, `tests/features.py` among them (1422 s) in its then form. Since then `tests/features.py` lost the appended checks and kept six same-line plant edits; the two blocks holding them pass alone (`features_block.py` from `# T2 — peak & power (#7 #5 #3 #22)` to `# --- #3 the advisor actually runs`: `ALL 53 FEATURES BLOCK PASSED`; from `# --- R10-LIVESTATE` to `# --- #1955 fold (e)`: `ALL 18 FEATURES BLOCK PASSED`), and at the head `tests/features_actuation.py` prints `ALL 112 FEATURE CHECKS (ACTUATION SEAM) PASSED`, `tests/guard_pins.py` `ALL 444 GUARD PIN CHECKS PASSED`. `tools/pr/prepr.sh` ran scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`, the owner's ruling).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 4ef23b9b357b...HEAD --mutant '<m>' --cmd '<check>'`, `<check>` for every `coordinator.py` and `power_guard.py` mutant `env PYTHONPATH=tests/hastub python3 tests/features_actuation.py`, and for `config_flow.py` `env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`:

```
PROOF custom_components/heatpump_optimizer/coordinator.py:343 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:3893 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:3893 STMT_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:8505 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:8504 STMT_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:67 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:112 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:113 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:114 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:140 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:141 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:141 CONST_SWAP: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:51 STMT_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:102 STMT_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/power_guard.py:102 CONST_SWAP: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/config_flow.py:1921 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/config_flow.py:1922 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/config_flow.py:1659 STMT_DEL: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
```

`coordinator.py:8505 GUARD_OFF` and `power_guard.py:67 RETURN_DEL`, the two pins re-pointed at ec0eec251c, were re-proved at ec0eec251c with the same `mutant_run.py --probe` command (both `PROOF ... killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`); the main merge moved the setup lines by one, so the 8504/8503 of earlier heads read 8505/8504 here. `python3 vacuous_probe.py --head HEAD --base f119b8260f` (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)`. `coordinator.py:3893 LINE_REVERT` is the fix reverted (`GuardState()`, lever always True): the 20-row matrix, the lever-less handler check and the harness's `nolever` arm go red. `config_flow.py:1921`/`1922 LINE_REVERT` drop the `when=`: the options-page check goes red on the `none` and `dhw_switched_off` arms. `power_guard.py:140 GUARD_OFF` drops the lever check in `update`: the lever-less handler and pure-guard checks go red; `power_guard.py:141 CONST_SWAP` (`return True`) is killed by the pure-guard check `a lever-less guard reports no change and never engages on crossing projections`. `power_guard.py:102 CONST_SWAP` (`lever` defaulting False) is killed by `a GuardState built without the flag has a lever`. The `power_guard.py:102 CONST_SWAP` proof ran at the head; the other `features_actuation.py` proofs at 4bc4ba1bfc (the head adds one check); the `config_flow.py` proofs at 0d3353e290. `config_flow.py:1659 STMT_DEL` is rule C (it deletes the whole `_OPTION_FIELDS` statement), listed for completeness, not counted.

## Null control

- **Failing first.** The head's `tests/config_flow_steps.py` against the merge base's production (a worktree at 4ef23b9b357b with only that script copied in): `FAIL the peak guard's rows render only where the guard has a lever [wrong arms (arm: guard rows shown): {'none': [...both...], 'dhw_switched_off': [...both...]}]`, `1 of 766 checks FAILED`; the four lever arms pass at the base, so the check reads only the lever-less rows. The `features_actuation.py` span imports `has_lever`, absent at the base; the LINE_REVERT proofs above are its revert.
- **Lever arms unchanged.** The survey harness's `ecl`, `number` and `dhw` arms print the same transition calls and the same engaged-vs-quiet diff at the base and the head (`diff` of each arm's two lines with the timestamped evidence cut: `arm ecl: IDENTICAL base vs head`, likewise `number`, `dhw`); `--rooms` gives the same verdicts at both ends.
- **Goldens.** No solve fixture enables the peak guard, so none moves. One fixture moves, `config_flow`: its install has no lever, so its grid_connection render loses the two guard rows (2 leaves, `present on one side only`; 18 lines removed from `tests/golden/config_flow.json`, none added). It is float-free, re-recorded with `golden.py --record --only config_flow` and claimed in `tests/golden/claimed_drift.txt` (the line rewritten for this diff). `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all 4ef23b9b357b` at f19a4a3999: `CLAIMED config_flow: 2 leaves moved`, `NO UNCLAIMED DRIFT: 56 scenario(s) checked`, `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`, rc 0. That is the owner order's null for this change: no install that leaves the guard's keys unset changes behaviour, and the one options render that changes is the fix itself (the row is no longer offered without a lever).

## Figures

- `tests / replay` (outside the `merge_train.py owed-reds` set, so not answered under Red checks) failed at b2e107edaf on `owner-2026-10-30-away.json: cycle_cost [1 offender(s): cpu_ratio 599.5 over its budget 589.7]` (job 146132605356, `ref_ms` 23.76). It is not this diff's: the diff adds no work to the plan cycle (its production lines are the guard's setup, the options-page `when=` and `GuardState.update`'s early return, none on the solve path), and the lane read the same on other pull requests' heads the same day: #4097 `cpu_ratio` 601.2 (red, `ref_ms` 23.82, a diff touching neither `power_guard.py` nor the guard setup), #4136 569.5 (`ref_ms` 46.57), #4153 545.4 (`ref_ms` 30.66), each the `cycles over` line of that pull request's `tests / replay` job log (`gh api repos/tvofi/heatpump_optimizer/actions/jobs/<job>/logs`). The budget comment in `tests/replay.py` (`COST_BUDGETS`) records owner draws spanning 361.9-480.5, so the lane reads high on main's code on the 23.8 ms runner class.
- The survey's harness `peak_guard_lever.py`, from `handoff-body/r11-d12-survey-p3` 66fcb7282b64 BODY.md Appendix A, committed at `dev/audit/rounds/round11/D12-survey-p3/peak_guard_lever.py` (sha1 182b8ea666bb36a2c8e98e2a857d716fd0a4937a), `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/peak_guard_lever.py`: base 4ef23b9b357b `RESULT suppressing_published_with_no_effect=1 count` (`effect_nolever=0`, flag True; `effect_ecl=3`, `effect_number=1`, `effect_dhw=2`, each flag True; the dhw arm's first-2 h plan 3.698 -> 0.0 kWh); head `RESULT suppressing_published_with_no_effect=0 count` (`nolever`: registered False, flag False, effect 0; `ecl` 3, `number` 1, `dhw` 2 with flag True, as at the base). With `--rooms`: base 1, head 0, the arms as without.
- `python3 tests/structure.py` at the head: `class_excess_loc` 16992 -> 16988, `max_class_loc` 7627 -> 7623, `module_excess_loc` 21670 -> 21667, recorded in `tests/structure_budgets.json`; the rest unchanged.
- `python3 tools/audit/archscore/score.py --diff 4ef23b9b357b`: `Architecture score: dS +0.0000 NULL`.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`: `config_defaults_compared=98`, `config_ranges_compared=105` (as at the base).
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` at the head: `ALL 766 checks PASSED`.

## Unpinned sites

None of this diff's sites is left unpinned. With the five entries removed, `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_actuation.py,tests/config_flow_steps.py --jobs 3` at 58e57dddd0 printed `950 unpinned site(s) of 8984 candidate sites, 945 at the ratchet base f119b8260f172ada43f46066512adedd7e5537af; the ledger agrees with the deterministic inventory`, then `PIN KILLED: 5 pinned, 0 left unpinned`, rc 0, its null control (`coordinator.py:396 NULL_COMMENT`) surviving both drivers (baselines `tests/features_actuation.py` rc=0 failed=0, `tests/config_flow_steps.py` rc=0 failed=0), and wrote one `tests/mutation_ledger/killed_by/` entry per site (ec0eec251c):

- custom_components/heatpump_optimizer/coordinator.py:8505 GUARD_OFF: killed by tests/features_actuation.py; pinned in-tree, `coordinator.py/HeatPumpOptimizerCoordinator._async_setup_peak_guard.GUARD_OFF.9f7dded8.json` (was `tests/features.py`, rc=1 failed=1 now)
- custom_components/heatpump_optimizer/power_guard.py:67 RETURN_DEL: killed by tests/features_actuation.py; pinned in-tree, `power_guard.py/has_lever.RETURN_DEL.558e0e24.json` (was `tests/structure.py`)
- custom_components/heatpump_optimizer/power_guard.py:112 GUARD_OFF: killed by tests/features_actuation.py; pinned in-tree, `power_guard.py/GuardState.dormant_reason.GUARD_OFF.aac03ce8.json` (unchanged)
- custom_components/heatpump_optimizer/power_guard.py:114 RETURN_DEL: killed by tests/features_actuation.py; pinned in-tree, `power_guard.py/GuardState.dormant_reason.RETURN_DEL.e9ce6f22.json` (unchanged)
- custom_components/heatpump_optimizer/power_guard.py:140 GUARD_OFF: killed by tests/features_actuation.py; pinned in-tree, `power_guard.py/GuardState.update.GUARD_OFF.de1e4eb0.json` (unchanged)

The two re-pointed kills fail for the fix's reason, read by hand on this head: `power_guard.py:67` -> `pass` fails `the guard registers only where a meter and a lever exist, over all 20 D12 rows` and `with a lever two over-fuse events engage the guard and the state flag the solver reads` (`suppressing False`); `coordinator.py:8505` `if why:` -> `if False:` fails the 20-row check alone, its wrong rows reading `registered True, lever False` on the lever-less plants.

`config_flow.py:1922 CONST_SWAP` (the margin's min `0.0` -> `1.0`, a value unchanged from the base on a line this diff rewrote) survives `tests/config_flow_steps.py` and is killed by `tests/golden.py`: `mutant_run.py --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/golden.py --only config_flow'` printed `KILLED margin_min_swap` and `SURVIVED NULL` (spec sha1 b30cfaf75da8c602240b79336cdd62de10d9b2d3, `{"old": "_number(0.0, 3.0, 0.1, 'kW', slider=True), when=power_guard.has_lever)", "new": "_number(1.0, ...)"}`); the re-recorded `config_flow` fixture still captures the margin row in its seeded render. The stale pin `_async_setup_peak_guard GUARD_OFF 24dbc1db` (old line `if not entity:`) is deleted by hand, as `ci_predict.py` requires.

## Red checks

None owed at this head. At 58e57dddd0 every required check is unconcluded (its `CI code` / `CI edit` runs are queued, held for approval), so no red in the `merge_train.py owed-reds` set exists to answer; `tests / closures` is not red. At 86a6eade27, the last head CI concluded on, every check in that set was green, `tests / mutation` included.

- `tests / mutation`: red at b2e107edaf (job 146131653791), `MUTATION TABLE REFUSED -- 987 unpinned site(s) against 982 at the ratchet base 0718b3c6, 5 of them added by this diff`. Repaired by `mutation-autofix` (86a6eade27, green), and re-measured on this head with `--pin-killed` (ec0eec251c, Unpinned sites): the count is the base's 945. Pinned, not unmeasured: `--pin-killed` ran on this head. The cheaper detector is `prepr.sh`'s step 6d (`ci_predict.py`), already in every fixer's path; no countermeasure is built.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

