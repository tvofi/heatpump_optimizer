# Round 12 Pre-Triage Draft (`R12-OWNER-PROPOSAL-TRIAGE`)

Status: **draft inventory and cost/benefit analysis** prepared on a read-only probe ref (`refs/heads/probe/r12-proposal-triage-prep`) for `R12-OWNER-PROPOSAL-TRIAGE` under `dev/governance/roles/proposal-triage.md` (owner ruling 2026-12-26: every round-12 proposal triaged before round end; bar unchanged at >20% improvement to add, >=10% to keep an existing planned machinery group or non-production lane/seat). Final rulings and the `dev/programme/triage/` batch commit belong to `R12-OWNER-PROPOSAL-TRIAGE` (opus seat). No production code, roster file, or PR is modified here.

## 1. Snapshot and Bars

- `origin/main`: `5058e9d1086f91df5e33afec140ce3120f1197e2` (2026-12-27)
- `origin/handoff/audit-r12-roster`: `089bf39df79d2ceefa78b3fdbb0bc675e1ddbabe` (231 groups; `done`: 121, `refused`: 37, `not-started`: 26, `in-progress`: 24, `handoff`: 14, `in-review`: 3, `design`: 3, `review`: 2, `carries-open`: 1; `R12-OWNER-PROPOSAL-TRIAGE` and `R12-OWNER-PROPOSAL-BUILD` are both `not-started`)
- Note on `proposals/` paths: **zero** dedicated round-12 `proposals/` directory or `P-R12-*` proposal register exists on `origin/main` or `origin/handoff/audit-r12-roster`. See section 7 for every source enumerated and its null control.

### State of the bars at `5058e9d108`

- **Kill criterion** (`dev/governance/rules/defect-root-cause.md`; `python3 tools/audit/seat/loop_ledger.py`):
  - `week 2026-W47`: `loop unread (3 of 3 owing groups unrecorded)`, `hotfix share 3 of 15 merged (20%)`
  - `week 2026-W52`: `loop unread (1 of 1 owing groups unrecorded)`, `hotfix share 12 of 302 merged (4%)`
  - Neither arm (`k >= 0.8` or `hotfix share > 15%`) holds for two consecutive measured weeks (W52 hotfix share is 4%, and `loop` is `unread`). Verdicts are **not** forced to `LOG`.
- **Machinery caps** (`dev/governance/config/machinery_budgets.json`, `dev/governance/config/machinery_target_budgets.json`):
  - Recorded caps: `window_merges: 580`, `nonproduction_merges: 454` (+band `5`), `churn_per_kilo_product_lines: 34898` (+band `3636`).
  - Declining target: `anchor: 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc`, `every_merges: 290`, `step: 48`.
  - **Unmeasured live count:** `python3 tools/audit/machinery_ratchet.py --measure` did not complete within the sandbox command timeout (~100 s) and was stopped; re-measure before finalizing `R12-OWNER-PROPOSAL-BUILD` group count so every non-production merge is priced against headroom.
- **Policy budgets** (`node tools/policy/policy_lint.mjs --budgets`):
  - `always-loaded`: ~3581 tokens, cap 3349 +band 500 = 3849
  - `corpus`: ~71420 tokens, cap 71488 +band 500 = 71988
  - `role fixer`: ~6239 tokens, cap 5852 +band 500 = 6352
  - `role record`: ~7208 tokens, cap 7405 +band 500 = 7905
  - `role policy`: ~9935 tokens, cap 9958 +band 500 = 10458
  - Relevant per-file row: `dev/governance/roles/fix-review.md` `134/140` lines, `2773/2775` tokens (deleting a clause saves tokens; adding prose has only 2 tokens headroom).
- **Card L5 change counts since `v11.0.0` (`8178ae9f36`)** (`git rev-list --count --first-parent 8178ae9f36..origin/main -- <file>`):

| Changes | File | L5 rule |
|---:|---|---|
| 6 | `tools/audit/seat/bus.sh` | >=4: retire, simplify, redesign or leave (no patch) |
| 4 | `tools/audit/seat/beat_jobs.py` | >=4: retire, simplify, redesign or leave |
| 4 | `tests/nightly_ha.py` | >=4: retire, simplify, redesign or leave |
| 4 | `tools/audit/seat/ref_privacy.py` | >=4: retire, simplify, redesign or leave |
| 4 | `tools/audit/seat/review_packet.py` | >=4: retire, simplify, redesign or leave |
| 4 | `tests/structure.py` | >=4: retire, simplify, redesign or leave |
| 3 | `tools/pr/prepr.sh` | 3 (next change is 4th; simplify/consolidate) |
| 3 | `tools/audit/seat/cloud_dispatch.py` | 3 (next change is 4th) |
| 3 | `tools/audit/seat/merge_train.py` | 3 (next change is 4th) |
| 2 | `tools/pr/ci_predict.py` | <4 |
| 2 | `tools/audit/seat/content_guard.py` | <4 |
| 2 | `tools/audit/regret_oracle.py` | <4 |
| 2 | `tests/mutation_table.py` | <4 |
| 2 | `tools/audit/classes/p11_write_record.py` | <4 |
| 1 | `tools/audit/seat/cloud-setup.sh` | <4 |
| 1 | `tests/harness_headers.py` | <4 |
| 1 | `tools/audit/seat/prune_refs.py` | <4 |
| 1 | `tools/audit/seat/selftest_absorb.py` | <4 |
| 0 | `tools/audit/seat/failure_logs.sh` | <4 |
| 0 | `tools/ci/selftest_step.sh` | <4 |

## 2. Summary Triage Table

Verdicts pair the `proposal-triage.md` verb (`ACCEPT`, `REJECT`, `DEFER`, `LOG`) with `ACCEPT` vs `REFUSE` for quick review.

| ID | Proposal | Sources (deduped) | Measured uses & cost | >20% bar assessment | Proposed verdict | Route / destination |
|---|---|---|---|---|---|---|
| P-R12-01 | Name `closures-autofix` instead of `--single` when recorded script time exceeds lease | `R12-FRICTION-gate-scoping.md` §5 (#4792) | 3 entries / 2 PRs (`#4336`: 33 min, `#4784`: 30 min = 6.3 min/cycle over 10 cycles); `tests/entities.py` recorded at `4064.8 s` (was `1882.2 s`) vs `1800 s` lease | **Passes**: 100% of theme B wasted runs (~0 s standing cost); RCA CM also skips P2 bar | **ACCEPT** | `R12-PROP-OVERSIZED-CLOSURE-HINT` (S) |
| P-R12-02 | Retire duplicate second review on table-only `handoff/selftest-absorb` PRs (fallback: report download error in `selftest_absorb.py:226`) | `R12-FRICTION-absorb-verify.md` §5 | 7 blocks / 6 PRs (`#4048`, `#4065`, `#4214`, `#4234` x2, `#4800`, `#4869`), 0 faults found; upper bound 2638 min (~44 h) + 7 review turns | **Passes**: 100% reduction in wasted review turns/blocks; negative standing cost (removes work) | **ACCEPT** (policy approval on `fix-review.md:133`) | `R12-PROP-RETIRE-ABSORB-REVIEW` (S) |
| P-R12-03 | Retire chain-merging landing path | `P813` carry 24; `r12-friction-status.md:83-104` | `train`: 200 merges, 112.9 min median, 0 wrong; `chain`: 238 merges, 59.7 min median, 2 wrong (`#4159`, `#4222`, blocked head merged) | **Pre-registered safety rule**: "a wrong merge retires the chains" triggered | **ACCEPT** (verify post-2026-12-16 path first) | `R12-PROP-RETIRE-CHAINS` (check, else S) |
| P-R12-04 | Table-driven normaliser check for `N-missing-unit-scale` in `tests/features_inputs.py` | `sweep-N-missing-unit-scale.md`; `R11-N-missing-unit-scale.md` | `N-missing-unit-scale` is `open`, `barrier: None`, P8 family 7 instances (`trigger.per_round=true`); price RCA passed 65.0x (`1.6 s` vs `106 s/release`); 0 hits in `features_inputs.py` | **Required class barrier** (exempt under P2) and 65.0x cost-test pass (<1 s gate time) | **ACCEPT** | `R12-PROP-UNIT-SCALE-BARRIER` (S) |
| P-R12-05 | Unify canonical seat git `user.name` (`hpo-fixer` vs `tvofi`) | `R12-FRICTION-seat-identity.md` (#4606); R11 `P848` brief template | 11 R11 entries (7 `seat-identity` + 4 `fixer-identity`), ~1 min/PR prose; 0 s runtime cost | **Fails 20% bar alone** (~1 min/PR vs ~51 min review turn) + requires owner naming ruling | **REFUSE / DEFER** | Pending owner choice (`hpo-fixer` vs `tvofi`) |
| P-R12-06 | Ignore `hb:` heartbeat dump lines in `tests/nightly_ha.py` `log:no_integration_traceback` | `R12-CLASS-CLOSE-GOV` carry#21 | 1 instance (`ciproxy/batchd-9a52198a-nightly-ha 738166a6`: `RuntimeError Unhandled frame owner 58`) | **Fails / unmeasured**: 1 instance, non-required lane, `nightly_ha.py` L5=4 (no patch) | **REFUSE / DEFER** | Wait for 2nd instance or `nightly_ha.py` simplify |
| P-R12-07 | Run `closure.py:inert_closure_violations()` pre-handoff | PR `#4876` body | 1 instance (`85 min` = `5100 s` red); runtime `0.015 s` (`recorded_table`) / `0.127 s` (raw JSON) at `5058e9d108` (`0.4 s` in `#4876`); ~29 s/PR mean across 175 R12 PRs | Passes `defect-root-cause.md` narrowly (`0.13 s < 29 s`), **fails >20% programme bar** (~29 s/PR) | **REFUSE / LOG** | Revisit on 2nd instance (prefer `ci_predict.py`, L5=2) |
| P-R12-08 | `failure_logs.sh`: (a) GraphQL -> REST at `:118`; (b) paginate `check-runs` at `:125` | `P824`; `R12-FRICTION-defect-root-cause.md` (#4793, `#4344`) | (a) 1 measured R12 cloud exit-2 (`#4344`, time unmeasured); (b) 0 hidden-red instances (53 runs observed in `P824`); L5=0 | **Unmeasured / <<20%**: blocks no production merge; (b) 0 instances | **REFUSE / LOG (a), DEFER (b)** | Opportunistic 1-line REST fix or wait for 2nd hit |
| P-R12-09 | `update_pr.sh` `author wrong` check on `merge.ff=false` | `P811` (`r11-roundend.md:315-329`) | 2 refusals (2026-12-09) + 1 shift note (2026-12-13); post-2026-12-09 count unmeasured | **Unmeasured** (`proposal-triage.md`: never ACCEPT unmeasured) | **REFUSE / DEFER** | Re-open when `merge.ff=false` count >= 1/week |
| P-R12-10 | Keep or retire Darwin self-test lane | `P812` (`r11-roundend.md:331-348`) | 12 Darwin-only reds green on Linux CI; unique-defect catch count still unmeasured | **Fails keep test while unmeasured** (card P2: >=10% gain required) | **REFUSE / DEFER** | Zero unique catches retires the lane |
| P-R12-11 | `prune_refs.py` live-ref filter | `P830` (`r11-roundend.md:737-751`) | Dry-run list still missing; lines 64-70 already keep `claude/*`, undone `design/*`, `<6 h`, `<24 h` `dispatch/*` | **Unmeasured**; dry-run precondition unmet | **REFUSE / DEFER** | Re-check in `R12-CLOSEOUT-CLEANUP` dry-run |
| P-R12-12 | Widened D12 cell ledger, caller line, writer-reader clause | `P842` (`r11-roundend.md:990-1017`) | **0 `axis` blocks** in R12 (`R12-FRICTION-CLASS-OPEN.md` §1) vs 32 in R11; `class-open` fell 16.3 -> 2.7/100; shadows unrun | **Benefit absent** after `lang_subsets.py` + D12 matrix landed | **REFUSE / REJECT** | Reopen only if axis blocks recur |
| P-R12-13 | `tools/ci/selftest_step.sh` tally grep + hook tally | `sweep-I1.md:115-126` | 52 RC-only ST + 6 CHECK sites in R11; 0 measured silent-`exit 0` escapes in R12; `I1` already `barriered` | **Unmeasured recurrence**; overlaps `R12-GOV-selftest-refusals` | **REFUSE / DEFER** | Promote only if `selftest-refusals` finds empty ST |
| P-R12-14 | Promote `dangling_refs.py` to `tests/` for code comments | `sweep-I5.md:75-82` | 176 unguarded sites in R11; script absent from `origin/main`; `I5` already `barriered` for user docs; D5 comment issues are `sev:low` | **Blocks no production merge**; high exception-list maintenance cost | **REFUSE / REJECT** | Existing D5 text groups own comment drift |
| P-R12-15 | Narrow usage-docstring / `dev/governance/**` stale-path check | `sweep-N-move-stale-path.md:57-65` | 0 beyond-finding instances; 577 N/A sites; `N-move-stale-path` already `barriered` | **Blocks no production merge**; 0 new escapes vs false-positive risk | **REFUSE / REJECT** | Text group fixes `#4539` |
| P-R12-16 | Cache-key omission scanner (field read-set vs key tuple) | `R12-FRICTION-CLASS-OPEN.md` §4 (`#4872`) | 1 instance (`#4872`) | **Unmeasured / single instance**; blocks no recurring class yet | **REFUSE / LOG** | Wait for 2nd key-omission instance |
| P-R12-17 | Carried R11 `LOG` items (`P818`, `P819`, `P820`, `P825`, `P828`, `P829`, `P832`, `P848`) | `r11-roundend.md:401-432,504-735,768-779,1121-1145` | `P825`: `1,657,861` B / `23,749` files (~10% of 16 MiB trigger); others: 0 new production-blocking instances | **Blocks no production merge** | **REFUSE / LOG** | Re-read next round-end triage |

**Totals (17 deduplicated items):** 4 `ACCEPT` (`P-R12-01` to `P-R12-04`), 13 `REFUSE` (`REJECT`: 3, `DEFER`: 6, `LOG`: 3, mixed `LOG/DEFER`: 1).

## 3. Detailed Proposed Rulings

### P-R12-01: Name `closures-autofix` when a script's recorded time exceeds the gate lease

Verdict: **ACCEPT**, as new round-12 group `R12-PROP-OVERSIZED-CLOSURE-HINT` (size S; `gates_finders: false`).
Source: `dev/audit/rca/R12-FRICTION-gate-scoping.md` §5 (`#4792`).
Instances:
- `dev/audit/rca/R12-FRICTION-gate-scoping.md` (§1, §2, §4): `#4336` ran `derive_closures.sh --single tests/entities.py` for 33 min (stopped at 30-min task limit) and `#4784` ran it for 30 min (lost gate lease), totaling 63 min over 10 release cycles (`6.3 min/cycle`).
- Verified at `origin/main` `5058e9d108`: `tests/closures_recorded/tests/entities.py.json` reads `{"rc": 0, "seconds": 4064.8}` (the other top 4 recorded scripts sit under `1800 s`: `features.py` `1436.8 s`, `stress.py` `910.8 s`, `features_plan.py` `769.7 s`, `doc_claims.py` `444.9 s`).
- Both `tools/pr/ci_predict.py:1770-1789` (`repairs()`) and `tools/pr/prepr.sh:853` still print `./tests/derive_closures.sh --single <script>` unconditionally.
Cost: ~0 s standing cost (one float comparison on the `seconds` dict `repairs()` already loads); adds no refusal. `ci_predict.py` has 2 changes since `v11.0.0`, `prepr.sh` has 3 (put the threshold helper in `ci_predict.py` so `prepr.sh` only delegates or formats one line). Neither file appears in any `*_budgets.json`.
Binding: for any script whose recorded `seconds` exceeds the lease threshold (1800 s), print `closures-autofix` instead of `--single <script>`; keep `--single` for scripts at or below 1800 s. Controls: `tests/entities.py` (`4064.8 s`) names `closures-autofix` only; `tests/features_plan.py` (`769.7 s`) still names `--single`.

### P-R12-02: Retire the duplicate second review on table-only `handoff/selftest-absorb` PRs

Verdict: **ACCEPT**, as new round-12 group `R12-PROP-RETIRE-ABSORB-REVIEW` (size S; touches policy `dev/governance/roles/fix-review.md:133`, so requires `@tvofi` or mandate approval).
Source: `dev/audit/rca/R12-FRICTION-absorb-verify.md` §5.
Instances:
- 7 `absorb-verify` blocks across 6 PRs (`#4048`, `#4065`, `#4214`, `#4234` twice, `#4800`, `#4869`): 4 from cloud proxy HTTP 403 on artifact download, 3 from hand merges of `main` onto the standing ref. **0 of 7** found a fault in `tools/ci/selftest_closures.json`; all 6 merged.
- Upper-bound wasted block-to-merge time: 85 + 75 + 2178 + 22 + 278 = **2638 min (~44 h)** across 6 PRs, plus 7 full reviewer turns.
- Verified at `origin/main` `5058e9d108`: `.github/workflows/selftest-absorb.yml` already runs `selftest_absorb.py` (`land`) with artifact access and App approval (`#4048` approved 3 s before merge; `#4869` approved 3 h before reviewer dispatch). `dev/governance/roles/fix-review.md:133` still requires the second review. `tools/audit/seat/selftest_absorb.py:226` still ignores `gh run download`'s exit code and reports `no selftest-closures artifact`.
Cost: negative standing cost (removes 1 reviewer dispatch per absorb PR and deletes a clause from `fix-review.md`, freeing tokens under `134/140` lines, `2773/2775` tokens). `bus.sh` has 6 changes since `v11.0.0`, so card L5 requires **retire/simplify** (which deleting the duplicate review is). `selftest_absorb.py` has 1 change; neither file is in `*_budgets.json`.
Binding: `bus.sh` dispatches no reviewer to a `handoff/selftest-absorb` head whose diff touches only `tools/ci/selftest_closures.json` (any other path still gets a full review), and `dev/governance/roles/fix-review.md:133` is updated to match. **Fallback** (only if `@tvofi` declines retiring the second review): fix `tools/audit/seat/selftest_absorb.py:226` alone to inspect `gh run download`'s return code/stderr and report refused HTTP 403 downloads explicitly instead of `no selftest-closures artifact`. Control: a `handoff/selftest-absorb` head touching any second path still dispatches full review.

### P-R12-03: Retire the chain-merging landing path

Verdict: **ACCEPT**, pending verification of the active post-2026-12-16 landing path (`R12-PROP-RETIRE-CHAINS`).
Source: `dev/programme/triage/r11-roundend.md` `P813` carry 24; `dev/programme/triage/r12-friction-status.md:83-104`.
Instances:
- Benchmark (`2026-11-16..2026-12-16`, `merge_throughput.py flow` at `771c3df737`): `train` = 200 merges, `112.9 min` median wait, **0 wrong merges**; `chain` = 238 merges, `59.7 min` median wait, **2 wrong merges** (`#4159`, `#4222`: newest verdict was a block).
- Pre-registered decision rule (`r12-friction-status.md:96-98`): a wrong merge retires the chains (`retire the chains`; null arm and planted 30% gain answer the same).
- Caveat: no train ran after 2026-12-16, so post-12-16 single merges must be audited to confirm whether `merge_pr.sh` / `agy_cloud_admin_merge.py` avoids the blocked-verdict bypass that hit `#4159` and `#4222`.
Cost: small verification check first; if a chain mode remains callable in `tools/audit/seat/merge_train.py` (L5=3) or `train.sh`, removing/refusing it is one S edit (negative risk cost; note single-merge wait vs train batching is an operational tradeoff for the orchestrator to note).
Binding: no landing path merges a PR whose newest verdict is a block; confirm in code and self-test before closing `P813` carry 24.

### P-R12-04: Table-driven normaliser barrier for `N-missing-unit-scale`

Verdict: **ACCEPT**, as new round-12 group `R12-PROP-UNIT-SCALE-BARRIER` (size S; required class barrier).
Source: `dev/audit/rounds/round11/sweep-N-missing-unit-scale.md:57-65`; `dev/audit/rca/R11-N-missing-unit-scale.md`; `dev/audit/config/bugclasses.json` (`N-missing-unit-scale`).
Instances:
- `dev/audit/config/bugclasses.json` at `5058e9d108`: `N-missing-unit-scale` has `status: "open"`, `barrier: None`, `total: 1`, `trigger: {per_round: true, cross_round: true, barriered_any: false}` (grouped with nearest class `P8`: 7 instances together per `R11-N-missing-unit-scale.md`).
- `custom_components/heatpump_optimizer/inputs.py:939-940` now divides `PRICE_MINOR_UNITS` by `100.0`. `tests/features.py:64149` checks `_P8_FACTORS` for `normalize_price_per_kwh` only (8 entries); `tests/features_inputs.py` has **0** hits for `normalize_price_per_kwh`, `normalize_power_kw`, `normalize_flow_kg_s`, `normalize_temperature_c`, `normalize_energy_kwh`, or `PRICE_MINOR_UNITS`.
- `R11-N-missing-unit-scale.md` cost test: `1.6 s/release` standing cost vs `106 s/release` expected defect cost (**passes by 65.0x**).
Cost: <1 s gate time; ~30 lines in `tests/features_inputs.py` (do **not** add to frozen `tests/features.py`) plus `barrier` update in `dev/audit/config/bugclasses.json`. Capped file: `tests/features_inputs.py` -> `tests/ci_budgets.json`.
Binding: table-driven checks execute `normalize_price_per_kwh` (every `PRICE_MINOR_UNITS` and `PRICE_ENERGY_TO_KWH` unit), `normalize_power_kw`, `normalize_flow_kg_s`, `normalize_temperature_c`, and `normalize_energy_kwh` against their declared tables; mutation control dropping `/ 100.0` or one table factor fails the check.

### P-R12-05: Unify canonical seat git `user.name` (`hpo-fixer` vs `tvofi`)

Verdict: **REFUSE / DEFER** (pending owner ruling; fails >20% bar on its own).
Source: `dev/audit/rca/R12-FRICTION-seat-identity.md` (`#4606`); `dev/programme/triage/r11-roundend.md` `P848` brief-template line.
Instances:
- Verified split at `origin/main` `5058e9d108`: `hpo-fixer` in `tools/audit/seat/cloud_dispatch.py:126` (L5=3), `cloud-setup.sh:76` (L5=1), `agy_cloud_dispatch.py:42`; `tvofi` in `tools/audit/seat/delivery_row.sh:37`, `hpo_exec.sh:105`, `ref_privacy.py:537` (L5=4). Both pair with `70032254+tvofi@users.noreply.github.com`, which `ref_privacy.py` accepts.
- 11 R11 logged entries (7 `seat-identity` + 4 `fixer-identity`, ~1 min/PR prose).
Cost: 0 s runtime standing cost; requires one owner ruling (`CLAUDE.md`: seat-contract change is `pending owner confirmation`).
Binding: do not build until `@tvofi` names one canonical `user.name`; even once chosen, saving ~1 min/PR prose is ~0.2% of cycle time, not >20%.

### P-R12-06: Exclude `hb:` dump lines in `tests/nightly_ha.py` `log:no_integration_traceback`

Verdict: **REFUSE / DEFER**.
Source: `R12-CLASS-CLOSE-GOV` carry#21 (`origin/handoff/audit-r12-roster` `089bf39df7`).
Instances: 1 cited instance (`ciproxy/batchd-9a52198a-nightly-ha 738166a6`: sampler `RuntimeError Unhandled frame owner 58`). Verified at `tests/nightly_ha.py:3863-3875`: excludes only `BLOCKING_REPORT` and `_a4_update_failed_traceback`.
Cost: `tests/nightly_ha.py` has 4 changes since `v11.0.0` (card L5 forbids patching); risk of masking a real integration traceback logged inside an `hb:` line. Non-required lane (`nightly-status`).
Binding: what changes it: a 2nd false `log:no_integration_traceback` hit from `hb:` lines, or inclusion in a `nightly_ha.py` simplification (with planted-traceback controls both inside and outside `hb:`). Separately, the sampler `RuntimeError` itself is a harness defect worth fixing at its source.

### P-R12-07: Run `tests/closure.py:inert_closure_violations()` pre-handoff

Verdict: **REFUSE / LOG**.
Source: PR `#4876` body (2026-12-24).
Instances: 1 measured instance (`85 min` = `5100 s` red on `#4876`). Measured at `origin/main` `5058e9d108`: `violations=0`, elapsed `0.015 s` (`recorded_table`) / `0.127 s` (raw `tests/closures.json`); `#4876` measured `0.4 s` and noted break-even is 1 red in ~12,750 runs (`0.4 * 12750 = 5100 s`). Over ~175 merged R12 PRs, 1 occurrence is `29 s/PR` mean saving.
Cost: `0.13 s/run` (passes `defect-root-cause.md` cost test against `29 s/PR` expected defect cost, **fails** `proposal-triage.md` programme-level >20% improvement bar). Note `prepr.sh` is at L5=3; if ever built, place inside `tools/pr/ci_predict.py` (L5=2).
Binding: `LOG`; revisit on a 2nd `inert_closure_violations` CI escape.

### P-R12-08: `tools/audit/seat/failure_logs.sh` GraphQL->REST and `check-runs` pagination

Verdict: **REFUSE / LOG (a), DEFER (b)**.
Source: `P824` (`r11-roundend.md:626-646`); `R12-FRICTION-defect-root-cause.md` (`#4793`, `#4344`).
Instances:
- (a) `tools/audit/seat/failure_logs.sh:118` still calls `gh pr view` (GraphQL), which exited 2 on `#4344` in a cloud proxy (1 measured R12 instance; wasted time not measured — body recorded only one sentence).
- (b) `tools/audit/seat/failure_logs.sh:125` still fetches `check-runs?per_page=100` (single page; 0 measured hidden reds, `P824` read 53 runs).
Cost: L5=0 (clean file); ~0 s standing cost. Neither blocks a production merge with measured >20% gain.
Binding: (a) opportunistic 1-line REST swap on next `failure_logs.sh` touch or after a 2nd blocked cloud call; (b) `DEFER` until a PR head exceeds 100 check runs.

### P-R12-09: `update_pr.sh` `author wrong` check on `merge.ff=false` (`P811`)

Verdict: **REFUSE / DEFER**.
Source: `r11-roundend.md:315-329` (`P811`).
Instances: 2 refusals (2026-12-09) and 1 shift note (2026-12-13); post-2026-12-09 overlay hit count remains unmeasured. `P806` (`#4825`) merged without changing this check.
Cost: unmeasured.
Binding: `P811`'s rule stands (count >= 1/week re-opens it).

### P-R12-10: Darwin self-test lane keep/retire (`P812`)

Verdict: **REFUSE / DEFER**.
Source: `r11-roundend.md:331-348` (`P812`).
Instances: 12 Darwin-only reds green on Linux CI; count of defects caught by Darwin that Linux CI missed remains unmeasured.
Cost: non-production lane fails card P2's 10% keep bar while unmeasured.
Binding: orchestrator reports the Linux-vs-Darwin unique-catch count; zero retires the lane and its four pending Darwin patches.

### P-R12-11: `tools/audit/seat/prune_refs.py` live-ref filter (`P830`)

Verdict: **REFUSE / DEFER**.
Source: `r11-roundend.md:737-751` (`P830`).
Instances: dry-run ref list still absent; `prune_refs.py:64-70` already keeps live `claude/*`, undone `design/*`/`design-verdict/*`, `<6 h` tips, `<24 h` `dispatch/*`, and unreadable ages. L5=1.
Cost: unmeasured.
Binding: evaluate inside `R12-CLOSEOUT-CLEANUP`'s mandatory dry-run before applying the owner's max-4-branches prune; any live `handoff*/` or `dispatch/` ref flagged for deletion skips the machinery bar per `P830`.

### P-R12-12: Widened D12 cell ledger, caller line, writer-reader clause (`P842`)

Verdict: **REFUSE / REJECT**.
Source: `r11-roundend.md:990-1017` (`P842`).
Instances: `dev/audit/rca/R12-FRICTION-CLASS-OPEN.md` §1 measured **0 `axis` blocks** in R12 (down from 32 in R11) and `class-open` fell from `16.3` to `2.7` per 100 `merge` verdicts after `lang_subsets.py` (`#4825`) and the D12 matrix landed. None of the three shadow conditions reported.
Cost: unmeasured build + false-positive cost for a symptom that read 0 in R12.
Binding: `REJECT`; reopen only if `axis` blocks return above threshold.

### P-R12-13: `tools/ci/selftest_step.sh` non-zero tally grep + hook tally (`sweep-I1.md`)

Verdict: **REFUSE / DEFER**.
Source: `dev/audit/rounds/round11/sweep-I1.md` (`## Proposed barrier`).
Instances: 52 RC-only ST and 6 CHECK sites in R11 sweep. Verified at `5058e9d108`: `tools/ci/selftest_step.sh` (L5=0) still has no `passed`/`RESULT` tally check. However, `I1` is already `barriered` in `bugclasses.json` (162 total), 0 empty-`exit 0` escapes were measured in R12, and `R12-GOV-selftest-refusals` (`in-progress`) already builds a shared mutant driver over neutered self-test refusals (`#4616`, `#4621`-`#4629`, `#4631`).
Cost: ~0 s grep, but risk of format-brittleness across varied self-test outputs with no measured R12 escape.
Binding: `DEFER` until `R12-GOV-selftest-refusals` completes; promote only if an empty/tallyless self-test escapes.

### P-R12-14: Promote `dangling_refs.py` to `tests/` for code comments (`sweep-I5.md`)

Verdict: **REFUSE / REJECT**.
Source: `dev/audit/rounds/round11/sweep-I5.md` (`## Barrier proposal`).
Instances: 176 unguarded sites in R11; `dangling_refs.py` is absent from `origin/main`. `I5` is already `barriered` for docs (`tests/doc_claims.py`, 140 total). R12 D5 comment-drift issues (`#4382`-`#4397`) are all `sev:low` and block no production merge.
Cost: <2 s scan + ongoing exception maintenance (dozens of fixture/runtime/history names listed in `sweep-I5.md`).
Binding: `REJECT` (low severity, non-blocking, high maintenance).

### P-R12-15: Narrow usage-docstring / `dev/governance/**` stale-path check (`sweep-N-move-stale-path.md`)

Verdict: **REFUSE / REJECT**.
Source: `dev/audit/rounds/round11/sweep-N-move-stale-path.md` (`## Barrier`).
Instances: 0 beyond-finding instances; 577 N/A sites in R11 sweep; `N-move-stale-path` is already `barriered` in `bugclasses.json` (`tests/entities.py`, 56 total). `#4539` (D6, `sev:low`) lists stale policy globs/citations.
Cost: <1 s + false-positive risk on prose/history strings.
Binding: `REJECT`; fix `#4539` inside its text group.

### P-R12-16: Cache-key omission scanner (`R12-FRICTION-CLASS-OPEN.md`)

Verdict: **REFUSE / LOG**.
Source: `dev/audit/rca/R12-FRICTION-CLASS-OPEN.md` §4 (`#3313`).
Instances: 1 instance (`#4872`: cache key omitted horizon, thermal parameters, solve config).
Cost: unmeasured.
Binding: `LOG`; design only if a 2nd key-omission instance appears.

### P-R12-17: Re-read of carried R11 `LOG` items

Verdict: **REFUSE / LOG** (no new production-blocking instance).
Source: `dev/programme/triage/r11-roundend.md` `P815` binding (`line 432`).
- `P818` (`PC-1113-06` workflow scripts, roster mark): no owner decision on workflow scripts; `roster_lib.py` redesign unscheduled.
- `P819` (`record-autofix` automerge vs 2026-11-15 hold-delivery-rows ruling; `record_beat`): ruling conflict, not a proposal build; escalate only if recurring.
- `P820` (`round_metrics.py` `escapes_hand.tsv`, `check_scopes.py` pickup refusal): phase 12b audit-round input, blocks no production merge.
- `P825` (`ENOBUFS` listing growth): measured at `5058e9d108`: `git ls-files | wc -c` = `1,657,861` bytes (`23,749` files), up from `1,496,935` bytes (`21,672` files) at `3f85f410e7` — still ~10% of the `16 MiB` reopen trigger.
- `P828` (live checks on test fork): orchestrator act with App key, not a build group.
- `P829` (mutation instrument fidelity carries): `tests/mutation_table.py` L5=2; survivor routing landed via `#4848` and `R12-LEDGERED-SURVIVORS` is in `review`.
- `P832` (`mint_loop` short reviewed-head): out-of-tree orchestrator loop.
- `P848` (remaining items: `upd/run.sh`, bus load flake, artifact 403, stacked-parts note, Darwin re-emits, closed `R11-CARRY-MERGE-TRAIN-P3`): no tracked actionable change; `hpo-fixer` template mismatch folded into `P-R12-05`.

## 4. Deduplicated, Already-Built, and Already-Refused Items

### R11 ACCEPTs already built on `origin/main` (`5058e9d108`)

- `P805` -> `R12-INSTR-REF-PRIVACY-ATTRIB`: **merged `#4834`** (2026-12-23, roster `done`).
- `P806`, `P839`, `P840`, `P841` -> `R12-INSTR-PREPR-SIMPLIFY`: **merged `#4825`** (2026-12-22, roster `done`); `P840` landed in **`#4884`** (2026-12-23); `P841` `tools/pr/lang_subsets.py` is on `main`; `P839` verified built at `tools/pr/prepr.sh:495` (`probe/check-r12-unbuilt-ids-5b44b10d`).
- `P807`, `P845` -> `R12-CI-STRESS-SCOPE`: **merged `#4850`** (2026-12-23, roster `done`).
- `P808`, `P826` -> `R12-RATCHET-LOCAL-ROWS`: **merged `#4849`** (2026-12-24, roster `done`).
- `P809`, `P846` -> `R12-INSTR-OWED-LINES`: **merged `#4829`** (2026-12-22, roster `done`; `designer_owed`, case-insensitive `verdict.md`, `pr_unowned`, and `carry_base_recheck` verified in `tools/audit/seat/beat_jobs.py`).
- `P810`, `P833`-`P838`, `P847` -> `R12-DESIGN-REVIEW-READINESS`: **merged `#4822` & `#4824`** (2026-12-22, roster `done`). **Open shadows:** `P835` early-red watcher shadow failed **11 of 14** returns as wrong (`r12-friction-status.md:43`, `#3656` stays open — do not enable posting without fixing cancelled-run & current-state logic); `P837` 1-week live `carry-shadow.jsonl` started 2026-12-25 (`#3961` stays open).
- `P843`, `P844`: out-of-tree ciproxy template changes, accepted in R11 final delta pass.

### R12 Friction-Key Issues (`P827`, `dev/programme/triage/r12-friction-status.md`)

- Built / ready to close: `#3314` (`1.8/100`), `#3637` (`0/100`), `#3922` (`0/100`), `#3706` (record-close on `#4884`).
- Stay open (tracked under `R12-CLASS-CLOSE-GOV`): `#3313` (`class-open`, `2.7/100`), `#3369` (`other (untaught)`, `6/6` pre-countermeasure, weekly window open), `#3656` (`ci-red`, shadow failed), `#3961` (`head-moved`, live shadow running since 2026-12-25).

### Recorded RCA Refusals (not re-opened)

- `R12-FRICTION-gate-scoping.md` Theme A (5 scoped-prepr disclosure entries — no defect) & Theme C (3 single causes).
- `R12-FRICTION-prepr-closures.md` (expected behavior under 2026-11-15 scoped-prepr ruling).
- `R12-FRICTION-frugal-routing.md` (external session guard outside repo).
- `R12-FRICTION-defect-root-cause.md` hand-written brief entries (process state (b); rule and `OWED_REDS_LINE` already right).
- `R12-FRICTION-features-freeze.md` `features_freeze.tree_refusals()` in `prepr.sh` (33.6 s CPU / 67 s wall -> 16 min/cycle vs 60 min over 54 cycles — fails cost test).
- `R12-FRICTION-carry-audit.md` (pattern repaired by `5e7288a6c1`; untaught keys blocked by `#3766`).

### Deduplicated Owner Orders

- `P-R12-INSTALL-REPLAY` and `P-R12-RELEASE-PAIR` (`R12-CLASS-CLOSE-GOV` carry#40) were promoted by carry#41 to live groups `R12-OWNER-INSTALL-REPLAY` and `R12-OWNER-RELEASE-SPEED` (both `in-progress`), **not** proposals.

## 5. Non-Proposal Items on Their Own Routes (Decision 0015)

Excluded from the proposal >20% bar because they are existing defects, required class barriers, policy updates, or direct owner orders already homed on live groups:

- **`R12-CLASS-CLOSE-GOV`** (carries `#0`-`#47`, `not-started`): `review_packet.py:374-376` (`unread_state()`, cited as `:369` in the carry; confirmed calling `git()` which returns unstripped `r.stdout` at line 162), `regret_oracle.py` (`carry#12,23-25`), `p11_write_record.py` (`carry#16`), `tests/harness_headers.py` (`carry#17`), `content_guard.py` (`carry#18`), `dev/audit/harnesses/r10_heat_meter.py` (`carry#29`), `dev/audit/harnesses/r12_refusal_reach.py` (`carry#32`), `tests/structure.py` local-import dead-code (`carry#47`), plus open bug/issue carries (`#3758`, `#4560`, `#4632`, `#4633`, `#4639`, `#4645`, D7 scorer halves `#4672`/`#4677`/`#4683`/`#4685`, policy wording carries `#26,#27,#30,#33,#39,#40,#41,#44`).
- **`R12-GOV-selftest-refusals`** (`in-progress`): `#4616`, `#4621`-`#4629`, `#4631` (shared mutant driver).
- **Owner-ordered groups**: `R12-OWNER-INSTALL-REPLAY`, `R12-OWNER-RELEASE-SPEED`, `R12-OWNER-BUG-CAUSE`, `R12-OWNER-FINDER-PAIRS`, `R12-OWNER-SETUP-TESTS`, `R12-OWNER-ROUND-PLAYBOOK` (carry#1 updates phase 12b wording).
- **Product issue**: `#4927` (only open issue mentioning "proposal" — a product design option in `options`, outside `proposal-triage.md`).

## 6. Candidate Instrument Group List for `R12-OWNER-PROPOSAL-BUILD`

All groups have `gates_finders: false` and default `fixer: sonnet`, `reviewer: opus` (non-overlapping file sets):

| Candidate group | Covers | Size | Files | Budgets / approval notes |
|---|---|---:|---|---|
| `R12-PROP-OVERSIZED-CLOSURE-HINT` | `P-R12-01` | S | `tools/pr/ci_predict.py`, `tools/pr/prepr.sh` (helper in `ci_predict.py`) | No `*_budgets.json` hit; no CODEOWNERS policy gate; note `prepr.sh` L5=3 |
| `R12-PROP-RETIRE-ABSORB-REVIEW` | `P-R12-02` | S | `tools/audit/seat/bus.sh`, `dev/governance/roles/fix-review.md` (fallback only: `tools/audit/seat/selftest_absorb.py`) | Policy file (`fix-review.md:133`): requires `@tvofi` or mandate approval; deletion saves tokens (`2773/2775`); `bus.sh` L5=6 (retire/simplify) |
| `R12-PROP-UNIT-SCALE-BARRIER` | `P-R12-04` | S | `tests/features_inputs.py`, `dev/audit/config/bugclasses.json` | Capped file: `tests/ci_budgets.json`; avoids frozen `tests/features.py` |
| `R12-PROP-RETIRE-CHAINS` (verify first) | `P-R12-03` | S (if code edit needed) | `tools/audit/seat/merge_train.py` / `train.sh` or `agy_cloud_admin_merge.py` | Confirm post-2026-12-16 landing path first; no edit if chain mode is already retired |

### Open questions for `R12-OWNER-PROPOSAL-TRIAGE` / `@tvofi`

1. **`P-R12-02`**: Confirm retiring the second review on table-only `handoff/selftest-absorb` PRs (`fix-review.md:133`), or choose the fallback (`selftest_absorb.py:226` HTTP-403 error message only).
2. **`P-R12-03`**: Confirm whether any active landing path after 2026-12-16 can still merge a head whose newest verdict is a block (`#4159`/`#4222` shape).
3. **`P-R12-05`**: Pick canonical seat git `user.name` (`hpo-fixer` or `tvofi`) if a cleanup pass is wanted despite being below the 20% bar.
4. **`P-R12-09` / `P-R12-10` / `machinery_ratchet.py`**: Supply the unmeasured counts (`merge.ff=false` hits since 2026-12-09; Darwin-only catches missed by Linux CI) and live `machinery_ratchet.py --measure` headroom before opening the `R12-OWNER-PROPOSAL-BUILD` PRs.

## 7. Sources Enumerated (Null Controls)

- `git ls-tree -r --name-only origin/main | grep -iE 'proposal'` -> 6 hits (`dev/governance/roles/proposal-triage.md` + 5 `assistant_flow.py` mutation-ledger files; 0 `proposals/` directories).
- `git grep -n "P-R12" origin/main` -> 0 hits.
- `git ls-tree -r --name-only origin/main dev/audit/rounds/round12/` -> 32 files (`bug-causes.json`, `evaluation/`, `finder-cut/`, `process-flow-p3/`, `product-reads/`, `sweep_coverage.json`); `git grep -n -iE 'proposal|triage|P-R12' origin/main -- dev/audit/rounds/round12/` -> only `r10_triage_*.py`, `proposal-triage.md`, `codeql-triage-poll.sh`, `web-triage.js`, and `r11-roundend.md` inside `finder-cut/` listings.
- `git ls-tree --name-only origin/main dev/programme/triage/ | grep -v s6-batch` -> 7 files (`r10-round-end.md`, `r11-fold-in.md`, `r11-roundend.md`, `r12-friction-status.md`, `s4-batch1.md`, `s5-batch1.md`, `s5-batch2.md`). Same list on `origin/handoff/audit-r12-roster`.
- `git ls-files` -> `23,749` files, `1,657,861` bytes.
- `dev/audit/rca/R12-*.md`: all 14 files scanned (10 friction RCAs + 4 product/guard RCAs).
- `dev/audit/rounds/round11/sweep-*.md`: 4 files mentioning round-end proposal triage (`sweep-I1.md`, `sweep-I5.md`, `sweep-N-missing-unit-scale.md`, `sweep-N-move-stale-path.md`).
- `origin/handoff/audit-r12-roster:dev/programme/rosters/wave-r12-groups.json` (231 groups): all carries scanned for `proposal`, `triage`, `round-end`, `12b`, `defer`, `P-R12`, `P-R11`, `P8xx`, `countermeasure`, `instrument`.
- Open GitHub issues (`gh issue list --state open --limit 200`): 160 open issues; title + body scan for proposal/triage/P-R12 matched only `#4927` (product issue).
- Merged PRs since 2026-12-19 (`gh pr list --state merged --search 'merged:>=2026-12-19'`): 175 total; `"P-R12"` -> 0 hits; `"proposal"` -> 11 hits; recent 100 closed PRs body scan surfaced `#4876` (`inert_closure_violations`).
- Issue `#3394` comments pages 12-14 (226 comments, 2026-12-22..2026-12-27): 0 matches for `proposal|P-R12|TRIAGE|phase 12b|round-end`.
- Remote refs scanned (`git ls-remote --heads origin`): `probe/check-r12-unbuilt-ids-5b44b10d` (`f0500a6931`) and `plan/r12` (`DECISION-CARDS.md`, `PLAN.md`) read; `probe/batch-d-triage-{3,4}` are mutation-ledger triage rows only.
