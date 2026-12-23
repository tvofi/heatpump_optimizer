Fixes the money and tariff pricing seams (group `R12-SEAM-money-tariff`), on wave 2b of round 12 and `origin/main` `47d1ccda4ec6353cfe235dab2b845db5c85165de`.

Closes #4653, Closes #4663, Closes #4659, Closes #4692, Closes #4665, Closes #4439, Closes #4725, Closes #4489, Closes #4502.

Over the pull request's head `b779d7ff06`, this head:

- Latches the refused-price-row warning on the scenario path (#4502), which repeated on both scenario reads of every update cycle. `scenario_savings._entity_price_check` and `_resolve_entity_price` hand `log_held` the config entry as owner and a latch key each, apart from the main feed's. The owner is a required keyword from `coordinator` through `scenario_offer` to `scenario_savings`, so a caller that forgets it raises.
- Adds `R12 N-log-flood barrier owners` to `tests/entities.py`, which refuses a latched log call with a missing, `None` or throwaway owner.
- Takes elapsed seconds in `grid_fee.FeeRule.coverage` and `_segment_covered_seconds` from `drift.utc_elapsed_seconds`, as main's `P2 owners: elapsed_seconds_owner` requires.
- Lists `price_model` in `HOLD_MODULES` of `tools/audit/product_reads.py`.
- Merges `batch/r12-w2b` `a19c1343a92f` (at `bcd41aa8cd51`), then `origin/main` `114a0cb4cb6b` (at `ffd2a7c30667`), then `origin/main` `47d1ccda4ec6` (this head). All are described below.

**Work of other pull requests in this diff.** The wave carried #4878 (whole, at its head `5bcf50b61e`) and #4888 (all but its newest commit, `d9816a94a5`), and neither is on main yet. Until they merge, the diff against main also shows their files: `tools/audit/classes/`, `tools/audit/fold_ledger.py`, `tools/audit/seat/`, `dev/audit/rca/`, `dev/audit/config/`, `dev/audit/harnesses/r12_order_trace.py`, `tests/harness_headers.py`, `.github/workflows/nightly.yml` and part of `tests/entities.py`. They are reviewed in those pull requests, and this one closes none of their issues. Merge both first: `tests/doc_claims.py` is red here on a comment that `d9816a94a5` splits (`## Red checks`).

## Re-cut

Replaces the round 6 text. A figure below is taken at the head named in `## Head`, or names its own tree.

## Head

`aa80da2595a92df42adef278f99628e3637af9d7`

A merge of `ffd2a7c306671a016b57d8532a91478aa7a7e4ed` with `origin/main` `47d1ccda4ec6353cfe235dab2b845db5c85165de`. It changes nothing under `custom_components/` against `ffd2a7c30667`, which itself changes nothing there against the reviewed head `bcd41aa8cd51c762ee9186345243b0b6ed4bdaed`.

## Merge resolutions

This head, no hand-resolved hunk. `tests/closures.json` changed on both sides and its merge driver took the union: 14 entries added here, 2 on main, none missing and none extra. `tests/features_frozen_budgets.json` and `tests/guard_pins.py` do not change on main since `114a0cb4cb6b`.

`ffd2a7c30667`, the merge with `origin/main` `114a0cb4cb6b`, one conflict, `dev/audit/config/class_ratchet.json`:

- Main's `_rule` text stays. Main now requires each class to declare the files its enumerator reads. The three classes #4878 adds had no such entry, which git did not report: `tests/class_ratchet.py` exited 1 on the bare text merge, naming all three. `N-registry-leak` and `P7` now declare `pkg_py_r` and `tools/audit/classes/pkg_types.py`, `N-unreleased-hold` declares `pkg_py_r`.
- `P1` is recorded down from 80 to 75, the reading on the merged tree. Every other count equals its record.

`bcd41aa8cd51`, the merge with wave 2b, resolved five files: the pending settlement in `coordinator.py`, `pull_prices` in `price_model.py`, `_egb3_resolve` in `tests/entities.py`, `tests/features_frozen_budgets.json` (measured again, 106186 lines) and `tests/features_surface.py`. Both sides' lines stay in each. Two wave tests merged cleanly but called signatures this pull request changed: the `prices_from_entity_state` stub in `tests/entities.py`, and nine calls in `tests/features_surface.py` that lacked `owner`. Both were adapted without changing an assertion.

## Review answers

To the verdict on `bcd41aa8cd51` at `probe/pre-4809-bcd41aa8`, which holds no blocking finding:

- Note `test-gap`, no driven script notices the owner lost between the coordinator and the log latch: the owner census in `tests/entities.py` refuses it statically. Carry: dismissed: forwarding unchanged here
- Note `inherited-red`, `governance / wave-script` predicted to refuse `merge-subject-pr 6f7372af7`: `ci_predict.py` against the current main predicts no governance red. Carry: dismissed: already on main
- Note `stale-body`: this body. Carry: dismissed: answered here

## Mutation proof

Taken at `2ac6510a6fa4`, each edit alone in a scratch export, driven by the `#4502` block of `tests/features_surface.py` and the owner census of `tests/entities.py`:

| edit | repeated-cycle checks | owner census |
|---|---|---|
| none | pass | pass |
| `_entity_price_check` passes no owner (the fix's revert) | 2 of 2 fail | refuses it |
| `_resolve_entity_price` passes no owner (the fix's revert) | 1 of 2 fails | refuses it |
| both scenario judgements under one key | 2 of 2 fail | pass |
| the published judgement under the main feed's key | 1 of 2 fails | pass |
| `coordinator._record_accuracy` passes `owner=None` | pass | refuses it |
| a comment-only edit | pass | pass |

Taken at `bcd41aa8cd51`, one mutant per side of each resolved conflict:

- `owner` dropped from `pull_prices`: `R12 N-log-flood barrier owners` fails.
- `currency` dropped from `pull_prices`: `_keep_plausible_rows rejects bool and pull_prices forwards currency (#4502)` fails.
- VAT read raw from the mapping, the wave's parse undone: `pull_prices agrees with EntryConfig on every price_vat and price_surcharge probe (#4710)` fails.
- The wave's `_live_reader(self)` replaced by an inline `entry_reader(...)`: only the line ratchet of `tests/structure.py` fails. It behaves the same, so no behaviour test pins that call.

## Null control

- A clean scenario price series: 0 records over 24 cycles before and after the fix, and at `origin/main` `ed93672c04` (taken at `2ac6510a6fa4`).
- `tests/features_surface.py` holds a main-feed latch on the same owner through a scenario spell: it is still held afterwards.
- The class ratchet answers both ways on this merge: exit 1 with the three `reads` entries absent, exit 0 with them.

## Figures

The scripts the merge reaches: `GATE_SCOPE=auto GATE_SCOPE_BASE=ffd2a7c306671a016b57d8532a91478aa7a7e4ed GOLDEN_MODE=drift tests/run.sh` reads `MODE: SCOPED -- 5 script(s) run, 39 scoped out.` That run was stopped by hand, so it has no overall exit code. `tests/features.py`, `tests/harness_headers.py` and `tests/closure.py selftest` finished in it, exit 0. The others ran directly at this head:

- `python3 tests/class_ratchet.py`: exit 0, 100s.
- `python3 tests/debug_collect.py`: exit 0, 1s.
- `python3 tests/doc_claims.py`: exit 1, 394s. One check, answered under `## Red checks`.
- `python3 tests/entities.py`: exit 0, 1244s.
- `python3 tests/features.py`: exit 0, 1193s.
- `python3 tests/harness_headers.py`: exit 0, 173s.
- `python3 tests/layout.py`: exit 0, 9s.

At this head, run directly with `PYTHONPATH=tests/hastub`:

- `python3 tests/guard_pins.py`: exit 0, 13s.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

Taken at `ffd2a7c30667`, whose production code is the same:

- `node tests/card_drift.mjs`: exit 0, 4s, after `tests/plan_view.py`, whose payload it reads.
- `python3 tests/config_flow_steps.py`: exit 0, 50s.
- `python3 tests/features_cycle.py`: exit 0, 1s.
- `python3 tests/features_inputs.py`: exit 0, 52s.
- `python3 tests/features_model.py`: exit 0, 67s.
- `python3 tests/features_surface.py`: exit 0, 59s.
- `python3 tests/finite_boundary.py`: exit 0, 101s.
- `python3 tests/plan_view.py`: exit 0, 0s.
- `python3 tests/typing_ruler.py`: exit 0, 28s.

At this head, instruments:

- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +1.9183 IMPROVES`.
- `python3 tools/pr/ci_predict.py --base origin/main`: `no closures, fast, governance or instrument red predicted against 47d1ccda4ec6 (a data-file read is not seen)`.
- `python3 tools/pr/ci_predict.py --class-reads`: `CLASS READS: 21 class(es), 0 unselected read(s), 0 stopped early`.
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 -I tools/audit/product_reads.py --self-test`: `SELF-TEST passed (634 arms)`.
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`. No golden claim: `VERSION`, the manifest, `RELEASE_NOTES.md` and `tests/golden` equal main's.
- `python3 tests/closure.py select --diff 47d1ccda4ec6353cfe235dab2b845db5c85165de`: `MODE: FULL`, because #4888's edit to `.github/workflows/nightly.yml` is in the diff. CI runs the full set.
- Structure budgets against main, all down: `class_excess_loc` 16326 to 16295, `max_class_loc` 7410 to 7385, `module_excess_loc` 21469 to 21450, `in_function_copies` 10 to 8.

Not run again at this head, exit 0 at `bcd41aa8cd51`, whose production code is the same: `tests/validate.py`, `tests/edge.py`, `tests/backtest.py`, `tests/arch_score_head.py`, `tests/boost_drift_replay.py`, `tests/optimality.py`, `tests/card.mjs`, `tests/features_plan.py`, `tests/features_actuation.py`, `tests/features_dhw.py`, `tests/block_duty.py`, `tests/boost_duration.py`, `tests/wood_advisor.py`, `tests/assistant.py`, `tests/cycle_lane.py`, `tests/manual_plan.py`, `tests/solar_alignment.py`, `tests/deployment_shape.py`, `tests/stress.py`, and `tests/env_drift.py --all` in drift mode.

Taken at `2ac6510a6fa4`:

- Records over 24 half-hour cycles, each reading the scenario through `pending_scenario_field` and `grid_view_bundle`, 24 hourly rows of which one is refused (a one-off probe, not in the tree; the same shape runs in `tests/features_surface.py`):

  | input | `origin/main` `ed93672c04` | without the fix `0d57b250282` | with it |
  |---|---|---|---|
  | one row at 5000 | 0 WARNING | 48 | 1 |
  | one row at 900, currency factor 10 | 0 | 48 | 1 |
  | one row at 5000, currency factor 0.001 | 0 | 48 | 1 |
  | no such row (null control) | 0 | 0 | 0 |

  That main logs nothing because it has no bound on a price row.
- The class, enumerated by `_r12_latch_owners` in `tests/entities.py`: 82 calls to `log_held`, `async_call_held` or a function relaying its own owner to them. Two had no owner before the fix; all 82 name one after it. The census runs again inside `tests/entities.py` at this head.

A persistent bad row that is still there after the entry reloads logs at DEBUG, not WARNING, because the entry keeps its latch. The main feed's warning already behaves so.

## Raise justification

No number rises. `budget_raise_gate.py` reads any edit of `spans` in `tests/features_frozen_budgets.json` as a raise, and `bcd41aa8cd51` removed one id from it: `R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on`. `features_freeze.py --record` dropped it because `tests/features.py` has no such span, here or on main; the check itself runs in `tests/features_surface.py`. 254 ids become 253, none is added, and `lines` falls from 106190 to 106186.

Payments tried: restoring the id as main lists it. Tried in a scratch worktree at `ffd2a7c30667`: `features_freeze.py --check` still reads `HOLDS`, and the edit of `spans` is gone. It is not in this head, a merge of main only. That restore is the alternative to the owner's approval.

Architecture score: dS +1.9183 IMPROVES

## Red checks

- `budget-raise-gate`: red until tvofi approves at this head, or until the span id is restored, see `## Raise justification`. Cheaper detector: `prepr.sh --body-check`, seconds, which named it here.
- `tests / fast` (`tests/doc_claims.py`), at this head: one check, `no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)`, refuses `tests/harness_headers.py` for `Frozen baseline files that predated this check are grandfathered per exact defect ...`. The comment is #4888's, from the commits the wave took, and #4888's head `d9816a94a5` already splits it, so the check clears when #4888 is merged and main is merged here. Cheaper detector: `tests/doc_claims.py` on a diff that adds comments, under five minutes.
- `tests / fast` (`tests/class_ratchet.py`), found here before any CI run: `N-registry-leak`, `N-unreleased-hold` and `P7` declared no `reads`. Fixed in the merge at `ffd2a7c30667`. Cheaper detector: that script, about 80 s, after any merge that touches `dev/audit/config/class_ratchet.json`.
- `governance / instrument-self-tests` (run `51354582282`, job `158670628362`, at `b779d7ff06`): `tools/audit/product_reads.py --self-test` failed `every module with a log_held site in d16-writes is in HOLD_MODULES: got ['price_model'], want []`. Cause: this PR gave `price_model` its first `log_held` site and did not list the module. Reproduced here before the edit, green after. Cheaper detector: that self-test, 4 s here; run it on any diff that adds a `log_held` import.
- `gate` (earlier heads: red because a check below was. At `b779d7ff06`, run `51354590433`, job `158680799709`): `run(s) [51354582282] at this head are still being judged; their gate decides`. It failed on the run above being unfinished, not on a check of its own. No cheaper detector exists: it reads another run's state.
- `tests / fast` (`tests/entities.py`), found here before any CI run: the merge without the `grid_fee.py` edit fails `P2 owners: elapsed_seconds_owner` (`SEAM ['grid_fee.py:211 in FeeRule.coverage', 'grid_fee.py:239 in _segment_covered_seconds']`) and the P2 null-control check with it. `grid_fee.py` now takes elapsed seconds from `drift.utc_elapsed_seconds`; both pass in the `tests/entities.py` run under `## Figures`. Cheaper detector: the P2 owners block of `tests/entities.py`, about a minute into that script, after any merge of main.

Reds on this PR's earlier heads, each green in the last CI run at `b779d7ff06` unless said otherwise:

- `tests / fast (3.14, 1/4)` (`tests/entities.py`, at `24dbb3def6`, `5d68aa9b07` and `8b2ac2127f`): `R10 N-log-flood barrier` on `_keep_plausible_rows`, `P2 owners: peak_tie_rule` on `_tie_blend`, and the P2 null control. The warning went through `log_held` and the tie band got its one owner. Cheaper detector: those checks sit in `tests/entities.py`; run it before the handoff.
- `tests / fast (3.14, 2/4)`: at `24dbb3def6` `tests/class_ratchet.py`, `P1: seams_flagged=52 above its recorded 51`; at `5d68aa9b07` `tests/guard_pins.py`, `R11-MUTPIN-coordinator ff55e496 the power fold's spacing bounds`; at `0b5224e682` `tests/entities.py`, `null control (laundering)`, the frozen `tests/features.py` having shrunk below its recorded `lines`. All three scripts exit 0 here. Cheaper detector: the first two scripts, under two minutes together, and `wc -l tests/features.py` against `tests/features_frozen_budgets.json`.
- `tests / fast (3.14, 3/4)` (`tests/features.py`, at `24dbb3def6`, `5d68aa9b07` and `8b2ac2127f`): the `#216` recovery and `#2233` empty-days checks ran on an unfrozen clock against the new `covers_now`. They now run under a frozen one. Cheaper detector: `tools/audit/seat/features_block.py` on those two blocks.
- `tests / fast (3.14, 4/4)` (`tests/card_drift.mjs`, at `24dbb3def6` only): `FAIL: 8178ae9f363a has no custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`. That commit does hold the file, so the runner's read of it failed; why is not known. No cheaper detector exists for a failed read on a runner; the script exits 0 here.
- `tests / mutation` (every head from `24dbb3def6` to `ffe2a716c7`) and `tests / mutation-autofix` (`8b2ac2127f`, `097cb2dfce`): added sites without a pin, 76 at the most, and survivors. All are pinned. Cheaper detector: `tests/mutation_table.py --pin-killed --scripts <the seam's fast script>` before the handoff, minutes.
- `governance / wave-script` (at `ffe2a716c7`): the job took graders from a base newer than the pin commit it ran on. That is the likely cause, not an observed one; `tools/policy/agreement.mjs` was ok on both trees alone. Cheaper detector: that command on the merged tree, seconds.
- `pr-contract / pr-contract` (at `ffe2a716c7`): the body named an older head. Cheaper detector: `prepr.sh --body-check`.
- `tests / replay` (at `8b2ac2127f`): `synthetic-dhw-only.json: cycle_cost` read 2.33x against 2.27x on one runner class, while another PR read 2.26x there. A later profile put this PR's functions at 0.14% of that cycle. No cheaper detector exists for runner variance at that budget.
- `tests / typing` (at `24dbb3def6`): one `no-any-return`. Cheaper detector: `tests/typing_ruler.py --mypy`, seconds.
- `tests / nightly-status` (`24dbb3def6` to `8b2ac2127f`): not required, and reads main's scheduled runs, not this diff. No PR-side detector exists.

## Forward-carry

`none`

## Friction

`none`

## Unpinned sites

None: `python3 tools/pr/ci_predict.py --base origin/main` lists no unpinned and no stale pin at this head.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
