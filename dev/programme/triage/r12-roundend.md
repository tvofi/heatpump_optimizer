# Round 12 round-end proposal triage (`R12-OWNER-PROPOSAL-TRIAGE`)

Canonical ruling batch under `dev/governance/roles/proposal-triage.md` (decision 0015) and the owner ruling of 2026-12-26 (`dev/programme/RULINGS.md`: round-end proposals are triaged and the instrument groups for `ACCEPT` rulings are built before round 12 ends; bar unchanged: over 20% improvement to add, at least 10% to keep a planned machinery group or non-production CI lane/seat). Note: the roster entry `R12-OWNER-PROPOSAL-TRIAGE` lists placeholder path `dev/audit/rounds/round12/proposals-triage`; this record lands at `dev/programme/triage/r12-roundend.md` as required by `proposal-triage.md` and `tools/audit/seat/roster_edit.py` (`RULING_CITE_RE`, continuing after `r11-roundend.md` max label `P848`). Both paths are `INERT` in `tests/closure.py`.

## Snapshot and Bars

- `origin/main`: `5058e9d1086f91df5e33afec140ce3120f1197e2` (2026-12-27)
- `origin/handoff/audit-r12-roster`: `b6b4b63c0a688f442d2d06e296ba940fc5176cf2` (231 groups: `done` 121, `refused` 37, `in-progress` 28, `not-started` 22, `handoff` 14, `in-review` 3, `design` 3, `review` 2, `carries-open` 1; `R12-OWNER-PROPOSAL-TRIAGE` and `R12-OWNER-PROPOSAL-BUILD` are `not-started`)
- Pre-triage probe input: `refs/heads/probe/r12-proposal-triage-prep` (`1e9860218bb6a030e182a6f8e045131566395b73`); every claim, line anchor, count, and timing below was re-checked at `5058e9d108` and `b6b4b63c0a`.
- Kill criterion (`dev/governance/rules/defect-root-cause.md`; `python3 tools/audit/seat/loop_ledger.py`):
  - `round 11`: `loop unread (4 of 4 owing groups unrecorded)`, `hotfix share 15 of 337 merged (4%)`
  - `week 2026-W47`: `loop unread (3 of 3 owing groups unrecorded)`, `hotfix share 3 of 15 merged (20%)`
  - `week 2026-W52`: `loop unread (1 of 1 owing groups unrecorded)`, `hotfix share 12 of 302 merged (4%)`
  - Neither arm (`k >= 0.8` or `hotfix share > 15%`) holds for two consecutive measured weeks; verdicts are not forced to `LOG`.
- Machinery caps (`dev/governance/config/machinery_budgets.json`, `dev/governance/config/machinery_target_budgets.json`):
  - Recorded caps: `window_merges: 580`, `nonproduction_merges: 454` (+band `5`), `churn_per_kilo_product_lines: 34898` (+band `3636`).
  - Declining target: `anchor: 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc`, `every_merges: 290`, `step: 48`.
  - Distance past anchor (`git rev-list --count --first-parent 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc..HEAD`): `558` merges (target step `454 - 48 = 406`; drops to `358` in `22` merges).
  - Unmeasured live window count: `python3 tools/audit/machinery_ratchet.py --measure` timed out on the probe host and was not run here; orchestrator re-measures before merging `R12-OWNER-PROPOSAL-BUILD` PRs.
- Policy budgets (`node tools/policy/policy_lint.mjs --budgets` at `5058e9d108`):
  - `always-loaded`: `~3581` tokens, cap `3349` +band `500` = `3849`
  - `corpus`: `~71420` tokens, cap `71488` +band `500` = `71988`
  - `role fixer`: `~6239` tokens, cap `5852` +band `500` = `6352`
  - `role record`: `~7208` tokens, cap `7405` +band `500` = `7905`
  - `role policy`: `~9935` tokens, cap `9958` +band `500` = `10458`
  - Relevant per-file row: `dev/governance/roles/fix-review.md` `134/140` lines, `2773/2775` tokens (2 tokens headroom; note open PR `#4955` modifies `fix-review.md`).
- Tracked-file listing (`git ls-files | wc -l -c` at `5058e9d108`): `23749` files, `1657861` bytes.
- Card L5 change counts since `v11.0.0` (`8178ae9f36`, `git rev-list --count --first-parent 8178ae9f36..HEAD -- <file>`):

| Changes | File | L5 rule |
|---:|---|---|
| 6 | `tools/audit/seat/bus.sh` | >=4: retire, simplify, redesign or leave (no patch) |
| 4 | `tools/audit/seat/beat_jobs.py` | >=4: retire, simplify, redesign or leave |
| 4 | `tests/nightly_ha.py` | >=4: retire, simplify, redesign or leave |
| 4 | `tools/audit/seat/ref_privacy.py` | >=4: retire, simplify, redesign or leave |
| 4 | `tools/audit/seat/review_packet.py` | >=4: retire, simplify, redesign or leave |
| 4 | `tests/structure.py` | >=4: retire, simplify, redesign or leave |
| 3 | `tools/pr/prepr.sh` | 3 (next change is 4th) |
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

## Summary Triage Table

Each `## P<n>:` entry below uses the exact `Verdict:` verb parsed by `tools/audit/seat/roster_edit.py` (`ACCEPT`, `REJECT`, `DEFER`, `LOG`). For review convenience, the Disposition column groups `REJECT` / `DEFER` / `LOG` under `REFUSE` and flags deduplicated items as `DUPLICATE`.

| ID | Draft ID | Proposal | Sources (deduped) | Measured uses & cost | Bar assessment | Verdict | Disposition | Route / destination |
|---|---|---|---|---|---|---|---|---|
| P849 | P-R12-01 | Name `closures-autofix` instead of `--single` when recorded script time exceeds `gate_lock.LEASE_SECONDS` | `R12-FRICTION-gate-scoping.md` (#4792) | 3 entries / 2 PRs (`#4336` 33 min, `#4784` 30 min = `6.3 min/cycle` over 10 cycles); `tests/entities.py` recorded at `4064.8 s` vs `1800 s` lease | Passes (>20%): eliminates 100% of theme B wasted runs at ~0 s standing cost; RCA CM also skips P2 bar | `ACCEPT` | `ACCEPT` | `R12-PROP-OVERSIZED-CLOSURE-HINT` (S) |
| P850 | P-R12-02 | Retire duplicate second review on table-only `handoff/selftest-absorb` PRs (fallback: HTTP-403 error message in `selftest_absorb.py:226`) | `R12-FRICTION-absorb-verify.md` | 7 blocks / 6 PRs (`#4048`, `#4065`, `#4214`, `#4234` x2, `#4800`, `#4869`), 0 faults found; upper bound `2638 min` (~44 h) + 7 review turns | Passes (>20%): removes 100% of duplicate review turns; negative standing cost (simplifies `bus.sh`, deletes clause from `fix-review.md`) | `ACCEPT` | `ACCEPT` | `R12-PROP-RETIRE-ABSORB-REVIEW` (S, sequence after `#4955`, policy approval on `fix-review.md`) |
| P851 | P-R12-03 | Retire chain-merging landing path (verify post-2026-12-16 single-merge paths enforce newest-verdict guard) | `P813` carry 24; `r12-friction-status.md` | `train`: 200 merges, `112.9 min` median, 0 wrong; `chain`: 238 merges, `59.7 min` median, 2 wrong (`#4159`, `#4222`) | Pre-registered safety rule triggered ("a wrong merge retires the chains"); `merge_train.py` already holds no chain-merge mode | `ACCEPT` | `ACCEPT` | `R12-PROP-RETIRE-CHAINS` (S, audit `merge_pr.sh` stale-local-verdict edge + self-test) |
| P852 | P-R12-04 | Table-driven dynamic normaliser barrier for `N-missing-unit-scale` in `tests/features_inputs.py` | `sweep-N-missing-unit-scale.md`; `R11-N-missing-unit-scale.md` | `N-missing-unit-scale` is `open`, `barrier: null`, P8 family 7 instances; cost test passed `65.0x` (`1.6 s` vs `106 s/release`); 0 hits in `features_inputs.py` | Required class barrier (exempt under P2) and `65.0x` cost-test pass (<1 s added to existing `45.3 s` script) | `ACCEPT` | `ACCEPT` | `R12-PROP-UNIT-SCALE-BARRIER` (S) |
| P853 | P-R12-05 | Unify canonical seat git `user.name` (`hpo-fixer` vs `tvofi`) | `R12-FRICTION-seat-identity.md` (#4606); `P848` | 11 R11 entries (7 `seat-identity` + 4 `fixer-identity`), ~1 min/PR prose; 0 s runtime cost | Fails >20% bar (~1 min/PR vs review cycle) and requires owner naming ruling | `DEFER` | `REFUSE` | Pending owner choice (`hpo-fixer` vs `tvofi`) |
| P854 | P-R12-06 | Ignore `hb:` dump lines in `tests/nightly_ha.py` `log:no_integration_traceback` | `R12-CLASS-CLOSE-GOV` carry#21 | 1 cited instance (`RuntimeError Unhandled frame owner 58`) | Unmeasured / 1 instance, non-required lane, `nightly_ha.py` L5=4 (no patch) | `DEFER` | `REFUSE` | Wait for 2nd instance or `nightly_ha.py` simplify |
| P855 | P-R12-07 | Run `closure.py:inert_closure_violations()` pre-handoff | PR `#4876` body | 1 instance (`85 min` = `5100 s` red); measured at `5058e9d108`: `0.004 s` (`recorded_table`) / `0.012 s` (raw JSON), `0` violations | Fails >20% programme bar (1 hit in ~175 R12 PRs = `29 s/PR` mean saving; single instance) | `LOG` | `REFUSE` | Revisit on 2nd instance (prefer `ci_predict.py`, L5=2) |
| P856 | P-R12-08a | `tools/audit/seat/failure_logs.sh`: replace GraphQL `gh pr view` at `:118` with REST | `P824`; `R12-FRICTION-defect-root-cause.md` (#4793, `#4344`) | 1 measured R12 cloud exit-2 (`#4344`, wasted time unmeasured); L5=0 | Unmeasured / blocks no production merge | `LOG` | `REFUSE` | Opportunistic 1-line REST swap or 2nd hit |
| P857 | P-R12-08b | `tools/audit/seat/failure_logs.sh`: paginate `check-runs?per_page=100` at `:125` | `P824` (`r11-roundend.md`) | 0 hidden-red instances (53 runs observed in `P824`); L5=0 | Unmeasured (0 instances) | `DEFER` | `REFUSE` | Reopen when a PR head exceeds 100 check runs |
| P858 | P-R12-09 | `update_pr.sh` `author wrong` check on `merge.ff=false` | `P811` (`r11-roundend.md`) | 2 refusals (2026-12-09) + 1 shift note (2026-12-13); post-2026-12-09 count unmeasured | Unmeasured (`proposal-triage.md`: never ACCEPT unmeasured) | `DEFER` | `REFUSE` | Reopen when count >= 1/week |
| P859 | P-R12-10 | Keep or retire Darwin self-test lane | `P812` (`r11-roundend.md`) | 12 Darwin-only reds green on Linux CI; unique-catch count unmeasured | Fails card P2 10% keep bar while unmeasured | `DEFER` | `REFUSE` | Zero unique catches retires the lane |
| P860 | P-R12-11 | `tools/audit/seat/prune_refs.py` live-ref filter | `P830` (`r11-roundend.md`) | Dry-run list absent; lines 64-70 already keep `claude/*`, undone `design/*`, `<6 h`, `<24 h` `dispatch/*`, unreadable ages; L5=1 | Unmeasured; dry-run precondition unmet | `DEFER` | `REFUSE` | Evaluate inside `R12-CLOSEOUT-CLEANUP` dry-run |
| P861 | P-R12-12 | Widened D12 cell ledger, caller line, writer-reader clause | `P842` (`r11-roundend.md`) | 0 `axis` blocks in R12 (`R12-FRICTION-CLASS-OPEN.md`) vs 32 in R11; `class-open` fell `16.3 -> 2.7/100`; shadows unrun | Benefit absent after `lang_subsets.py` + D12 matrix landed | `REJECT` | `REFUSE` | Reopen only if `axis` blocks recur |
| P862 | P-R12-13 | `tools/ci/selftest_step.sh` non-zero tally grep + hook tally | `sweep-I1.md` | 52 RC-only ST + 6 CHECK sites in R11; 0 empty-`exit 0` escapes in R12; `I1` already `barriered` (162 total); L5=0 | Unmeasured recurrence; overlaps `R12-GOV-selftest-refusals` | `DEFER` | `REFUSE` | Promote only if an empty/tallyless self-test escapes |
| P863 | P-R12-14 | Promote `dangling_refs.py` to `tests/` for code comments | `sweep-I5.md` | 176 unguarded sites in R11; script absent from `origin/main`; `I5` already `barriered` (140 total); D5 comment drift is `sev:low` | Blocks no production merge; high exception-list maintenance | `REJECT` | `REFUSE` | Existing D5 text groups own comment drift |
| P864 | P-R12-15 | Narrow usage-docstring / `dev/governance/**` stale-path check | `sweep-N-move-stale-path.md` | 0 beyond-finding instances; 577 N/A sites; `N-move-stale-path` already `barriered` (56 total) | Blocks no production merge; false-positive risk on prose/history | `REJECT` | `REFUSE` | Text group fixes `#4539` |
| P865 | P-R12-16 | Cache-key omission scanner (field read-set vs key tuple) | `R12-FRICTION-CLASS-OPEN.md` (`#4872`) | 1 instance (`#4872`) | Unmeasured / single instance | `LOG` | `REFUSE` | Wait for 2nd key-omission instance |
| P866 | P-R12-17 | Carried R11 `LOG` items (`P818`, `P819`, `P820`, `P825`, `P828`, `P829`, `P832`, `P848`) | `r11-roundend.md` | `P825`: `1657861` B / `23749` files (~10% of 16 MiB trigger); others: 0 new production-blocking instances | Blocks no production merge | `LOG` | `REFUSE` | Re-read next round-end triage |
| P867 | — | Already-built R11 ACCEPTs (`P805`-`P810`, `P826`, `P833`-`P841`, `P843`-`P847`), resolved `P827` friction keys (`#3314`, `#3637`, `#3922`, `#3706`), promoted owner orders (`P-R12-INSTALL-REPLAY`, `P-R12-RELEASE-PAIR`) | `r11-roundend.md`; `r12-friction-status.md`; `R12-CLASS-CLOSE-GOV` carry#40, carry#41 | Merged on `origin/main` (`#4822`, `#4824`, `#4825`, `#4829`, `#4834`, `#4849`, `#4850`, `#4884`) or promoted to live `in-progress` groups | Duplicate / already landed | `REJECT` | `DUPLICATE` | None (open shadows `#3656`, `#3961` stay on `R12-CLASS-CLOSE-GOV`) |
| P868 | — | Non-proposal items on own routes (decision 0015) and recorded RCA refusals | `R12-CLASS-CLOSE-GOV`, `R12-GOV-selftest-refusals`, R12 friction RCAs, `#4927` | Defects, policy updates, owner orders, external-guard refusals, and one product issue | Outside `proposal-triage.md` bar | `LOG` | `REFUSE` | Keep existing owning routes |
| P869 | — | Static JS splice arms in `tests/card.mjs` and mark `N-untranslated-splice` barriered in `bugclasses.json` (all 18 R11 seams and Python AST barrier already landed) | `sweep-N-untranslated-splice.md`; `R11-N-untranslated-splice.md`; `bugclasses.json` | `N-untranslated-splice` is `open`, `barrier: null`, 9 instances, `class_rca_on_record: true`; cost test passed `105.3x` (`857 s` vs `8.1 s/release`); all 18 seams + Python AST barrier live at `5058e9d108`; static JS arms missing in `tests/card.mjs` | Required class barrier (exempt under P2) and `105.3x` cost-test pass (<0.1 s added to existing `172.5 s` script) | `ACCEPT` | `ACCEPT` | `R12-PROP-UNTRANSLATED-SPLICE-BARRIER` (S; distinct `bugclasses.json` key from `P852`) |

Totals: **21** entries (`P849`-`P869`): **5** `ACCEPT`, **1** `DUPLICATE` (`REJECT`), **15** `REFUSE` (`REJECT`: 3, `DEFER`: 7, `LOG`: 5).

## Rulings

## P849: Name `closures-autofix` when a script's recorded time exceeds the gate lease

Verdict: ACCEPT -> R12-PROP-OVERSIZED-CLOSURE-HINT (new group, size S; `gates_finders: false`).
Source: `dev/audit/rca/R12-FRICTION-gate-scoping.md` (#4792, draft `P-R12-01`).
Instances:
- `dev/audit/rca/R12-FRICTION-gate-scoping.md`: `#4336` ran `derive_closures.sh --single tests/entities.py` for 33 min (30-min task limit); `#4784` ran it for 30 min (lost gate lease); total 63 min over 10 release cycles (`6.3 min/cycle`).
- Verified at `5058e9d108` (`tests/closures_recorded/` top 5): `tests/entities.py.json` `{"rc": 0, "seconds": 4064.8}`; `tests/features.py.json` `1436.8`; `tests/stress.py.json` `910.8`; `tests/features_plan.py.json` `769.7`; `tests/doc_claims.py.json` `444.9`.
- Lease constant owner: `tests/gate_lock.py:79` (`LEASE_SECONDS = 1800`).
- Unconditional `--single` printers at `5058e9d108`: `tools/pr/ci_predict.py:1769-1788` (`repairs()`) and `tools/pr/prepr.sh:853`.
Cost: ~0 s standing cost (one float comparison on the `seconds` map `repairs()` already loads); adds no refusal. L5 counts: `ci_predict.py` 2, `prepr.sh` 3 (keep helper in `ci_predict.py`; `prepr.sh` delegates one line). Neither file appears in any `*_budgets.json`.
Binding: for any script whose recorded `seconds` exceeds `gate_lock.LEASE_SECONDS`, print `closures-autofix` instead of `tests/derive_closures.sh --single <script>`; keep `--single` for scripts at or below `LEASE_SECONDS`. Controls: `tests/entities.py` (`4064.8 s`) names `closures-autofix` only; `tests/features_plan.py` (`769.7 s`) still names `--single`.

## P850: Retire the duplicate second review on table-only `handoff/selftest-absorb` PRs

Verdict: ACCEPT -> R12-PROP-RETIRE-ABSORB-REVIEW (new group, size S; `gates_finders: false`; policy edit in `dev/governance/roles/fix-review.md` requires `@tvofi` or mandate approval).
Source: `dev/audit/rca/R12-FRICTION-absorb-verify.md` (draft `P-R12-02`).
Instances:
- 7 `absorb-verify` blocks across 6 PRs (`#4048`, `#4065`, `#4214`, `#4234` twice, `#4800`, `#4869`): 4 HTTP-403 artifact-download failures on cloud proxies, 3 hand merges of `main` onto the standing ref. 0 of 7 found a fault in `tools/ci/selftest_closures.json`; all 6 merged.
- Upper-bound wasted block-to-merge time: `85 + 75 + 2178 + 22 + 278 = 2638 min` (~44 h) plus 7 full reviewer turns.
- Verified at `5058e9d108`: `.github/workflows/selftest-absorb.yml` already runs `tools/audit/seat/selftest_absorb.py` `land` (with `automerge_refusals` at line 352 and `verify` with artifact access); `dev/governance/roles/fix-review.md:133` still mandates the second review; `tools/audit/seat/selftest_absorb.py:226` ignores `gh run download`'s exit code and reports `no selftest-closures artifact`. Recent live example: `#4946` merged 2026-12-26.
- `tools/audit/seat/bus.sh` `dispatch()` (line 869) accepts `<pr> <head> <reviewer>`, not the branch name, and has 0 matches for `selftest-absorb`; it must query PR metadata fail-closed.
Cost: negative standing cost (eliminates 1 reviewer dispatch per absorb PR and deletes a clause from `fix-review.md`, freeing tokens under `134/140` lines, `2773/2775` tokens). L5 counts: `bus.sh` 6 (retire/simplify satisfies L5), `selftest_absorb.py` 1. Neither file appears in any `*_budgets.json`.
Binding: `bus.sh dispatch` dispatches no reviewer when a PR is authored by `hpo-author[bot]` (id `331381602`, matching `selftest_absorb.py`), runs from `handoff/selftest-absorb` to `main` in the same repo, and modifies only `tools/ci/selftest_closures.json` in place (fail-closed: any API error, non-matching author/ref, or second changed path dispatches full review); `dev/governance/roles/fix-review.md:133` is updated to match. Fallback (only if `@tvofi` declines deleting the second review clause): fix `tools/audit/seat/selftest_absorb.py:226` to inspect `gh run download`'s exit status/stderr and report refused HTTP-403 downloads explicitly. Sequence after open PR `#4955`, which also edits `dev/governance/roles/fix-review.md`.

## P851: Retire the chain-merging landing path

Verdict: ACCEPT -> R12-PROP-RETIRE-CHAINS (new group, size S; `gates_finders: false`).
Source: `dev/programme/triage/r11-roundend.md` `P813` carry 24; `dev/programme/triage/r12-friction-status.md` (draft `P-R12-03`).
Instances:
- Benchmark (`2026-11-16..2026-12-16`, `tools/audit/merge_throughput.py flow` at `771c3df737`): `train` = 200 merges, `112.9 min` median wait, 0 wrong merges; `chain` = 238 merges, `59.7 min` median wait, 2 wrong merges (`#4159`, `#4222`: newest verdict was a block).
- Pre-registered decision rule (`r12-friction-status.md`): a wrong merge retires the chains.
- Verified at `5058e9d108`:
  - `grep -in chain tools/audit/seat/merge_train.py`: 0 chain-merge modes remain (12 hits are `carried_chain`, a commit-walk local, and a docstring note).
  - `tools/audit/seat/agy_cloud_admin_merge.py:101-148`: `verify_verdict()` checks `verdict/<pr>:VERDICT.md` with `VERDICT_HEAD_RE`, calls `verify_app_verdict()` (requiring the approver App's newest `Fix review:` comment to equal `Fix review: merge <reviewed>`), and calls `review_carry.py` if `reviewed != head`. It cannot merge a head whose newest App verdict is a block.
  - `tools/audit/seat/merge_pr.sh:522-560`: reads local `$E/VERDICT.md` (`carried_head`), checks `merge_train.py posted-verdict`, and runs `merge_train.py classify "$S" --stage merge`; it does **not** directly verify the newest App comment matches `merge <S>` if a newer block comment landed after `$E/VERDICT.md` was written (though `posted-verdict` returns the tip verdict, line 528 only suppresses reposting when `pv_tag=VERDICT && pv_head=$S` and does not refuse a mismatch).
Cost: one S audit-and-guard pass on `merge_pr.sh` (plus self-test check proving a newer block verdict refuses merge); ~0 s standing cost. L5 count: `merge_train.py` 3 (untouched unless a hidden path is found). Neither `merge_pr.sh` nor `agy_cloud_admin_merge.py` appears in any `*_budgets.json`.
Binding: verify no landing path in `tools/audit/seat/` can merge a PR whose newest approver-App verdict is a block; tighten `merge_pr.sh` to fail closed if `posted-verdict` does not confirm `merge` for `$S`, then close `P813` carry 24.

## P852: Table-driven normaliser barrier for `N-missing-unit-scale`

Verdict: ACCEPT -> R12-PROP-UNIT-SCALE-BARRIER (new group, size S; `gates_finders: false`; required class barrier).
Source: `dev/audit/rounds/round11/sweep-N-missing-unit-scale.md`; `dev/audit/rca/R11-N-missing-unit-scale.md`; `dev/audit/config/bugclasses.json` (draft `P-R12-04`).
Instances:
- `dev/audit/config/bugclasses.json` at `5058e9d108`: `N-missing-unit-scale` has `status: "open"`, `barrier: null`, `total: 1`, `trigger: {per_round: true, cross_round: true, barriered_any: false, class_rca_on_record: true}` (nearest existing `P8`, 7 instances combined per `R11-N-missing-unit-scale.md`).
- `custom_components/heatpump_optimizer/inputs.py:939-940` divides `PRICE_MINOR_UNITS` by `100.0`; `tests/features.py:64149-64167` checks `_P8_FACTORS` for 8 spellings of `normalize_price_per_kwh` only.
- `tests/features_inputs.py` at `5058e9d108`: 0 matches for `normalize_price_per_kwh`, `normalize_power_kw`, `normalize_flow_kg_s`, `normalize_temperature_c`, `normalize_energy_kwh`, or `PRICE_MINOR_UNITS`.
- `const.py` tables verified at `5058e9d108`: `POWER_UNIT_TO_KW` (lines 214-219, 4 units), `FLOW_UNIT_TO_KG_S` (lines 233-242, 8 units), `TEMPERATURE_UNIT_TO_C` (lines 251-259, 7 units), `ENERGY_UNIT_TO_KWH` (lines 264-268, 3 units), `PRICE_ENERGY_TO_KWH` (line 274, 3 keys), `PRICE_MINOR_UNITS` (lines 275-277, 10 units), `PRICE_MAJOR_SYMBOLS` (line 278, 5 symbols).
- `R11-N-missing-unit-scale.md` cost test: `1.6 s/release` standing cost vs `106 s/release` expected defect cost (`65.0x` pass).
Cost: <1 s added to `tests/features_inputs.py` (last recorded at `45.3 s` in `tests/closures_recorded/tests/features_inputs.py.json`). Neither `tests/features_inputs.py` nor `dev/audit/config/bugclasses.json` is a capped key in any `*_budgets.json` (`tests/ci_budgets.json` mentions `tests/features_inputs.py` only inside its historical `reason` string; adding assertions to an existing script leaves `script_runs_per_push` at `76` and `script_runs_full_case_pr` at `88`). Do not add to frozen `tests/features.py`.
Binding: drive every declared unit in all five tables through its normaliser function in `tests/features_inputs.py`, assert exact expected scaling (plus unknown-unit `None` refusal), and update `N-missing-unit-scale`'s `barrier` and `status` in `dev/audit/config/bugclasses.json`. Mutation proof drops `/ 100.0` at `inputs.py:940` and confirms failure.

## P853: Unify canonical seat git `user.name` (`hpo-fixer` vs `tvofi`)

Verdict: DEFER (pending owner choice of canonical `user.name`).
Source: `dev/audit/rca/R12-FRICTION-seat-identity.md` (#4606); `P848` (draft `P-R12-05`).
Instances: verified split at `5058e9d108`: `hpo-fixer` in `tools/audit/seat/cloud_dispatch.py:126` (L5=3), `tools/audit/seat/cloud-setup.sh:76` (L5=1), `tools/audit/seat/agy_cloud_dispatch.py:42`; `tvofi` in `tools/audit/seat/delivery_row.sh:37`, `tools/audit/seat/hpo_exec.sh:105`, `tools/audit/seat/ref_privacy.py:537` (L5=4). Both pair with `70032254+tvofi@users.noreply.github.com`. 11 R11 entries (7 `seat-identity` + 4 `fixer-identity`), ~1 min/PR prose.
Cost: 0 s runtime standing cost; requires owner ruling (`CLAUDE.md`: seat-contract change is `pending owner confirmation`).
Binding: do not build until `@tvofi` chooses `hpo-fixer` or `tvofi`; even then, saving ~1 min/PR prose is well below the 20% bar.

## P854: Exclude `hb:` dump lines in `tests/nightly_ha.py` `log:no_integration_traceback`

Verdict: DEFER.
Source: `R12-CLASS-CLOSE-GOV` carry#21 at `b6b4b63c0a` (draft `P-R12-06`).
Instances: 1 cited instance (`ciproxy/batchd-9a52198a-nightly-ha 738166a6`: sampler `RuntimeError Unhandled frame owner 58`). Verified at `tests/nightly_ha.py:3863-3875`: excludes only `BLOCKING_REPORT` and `_a4_update_failed_traceback`.
Cost: `tests/nightly_ha.py` L5=4 (no patch allowed); masking risk if an integration traceback prints inside an `hb:` line. Non-required lane.
Binding: revisit on a 2nd false `log:no_integration_traceback` hit from `hb:` lines or inside a `nightly_ha.py` simplification (with planted-traceback controls inside and outside `hb:`).

## P855: Run `tests/closure.py:inert_closure_violations()` pre-handoff

Verdict: LOG.
Source: PR `#4876` body (draft `P-R12-07`).
Instances: 1 measured instance (`85 min` = `5100 s` red on `#4876`). Measured at `5058e9d108` (`python3 -c "import sys,time,json; sys.path.insert(0,'tests'); import closure; t0=time.perf_counter(); tab=closure.recorded_table('tests/closures.json'); v1=closure.inert_closure_violations(tab); t1=time.perf_counter(); raw=json.load(open('tests/closures.json')); v2=closure.inert_closure_violations(raw); t2=time.perf_counter(); print(len(v1), t1-t0, len(v2), t2-t1)"`): `0` violations, `0.004 s` (`recorded_table`) / `0.012 s` (raw JSON) (`#4876` measured `0.4 s` on its host). Across 175 merged R12 PRs, 1 hit is `29 s/PR` mean saving.
Cost: `0.004-0.012 s/run` (passes `defect-root-cause.md` narrowly against `29 s/PR`, fails the >20% programme bar).
Binding: `LOG`; revisit on a 2nd `inert_closure_violations` CI escape (prefer `tools/pr/ci_predict.py`, L5=2, not `prepr.sh`, L5=3).

## P856: `tools/audit/seat/failure_logs.sh`: GraphQL `gh pr view` to REST

Verdict: LOG.
Source: `P824` (`r11-roundend.md`); `dev/audit/rca/R12-FRICTION-defect-root-cause.md` (#4793, `#4344`, draft `P-R12-08a`).
Instances: `tools/audit/seat/failure_logs.sh:118` calls `gh pr view "$PR" --repo "$R" --json headRefOid --jq .headRefOid`; 1 measured R12 cloud exit-2 (`#4344`, wasted time unmeasured).
Cost: L5=0; ~0 s standing cost. Blocks no production merge with measured >20% gain.
Binding: `LOG`; take opportunistically on the next `failure_logs.sh` touch or after a 2nd blocked cloud call.

## P857: `tools/audit/seat/failure_logs.sh`: paginate `check-runs?per_page=100`

Verdict: DEFER.
Source: `P824` (`r11-roundend.md`, draft `P-R12-08b`).
Instances: `tools/audit/seat/failure_logs.sh:125` fetches `check-runs?per_page=100` without pagination; 0 measured hidden reds (`P824` observed 53 runs).
Cost: L5=0; ~0 s standing cost, 0 instances.
Binding: reopen when a PR head exceeds 100 check runs.

## P858: `update_pr.sh` `author wrong` check on `merge.ff=false` (`P811`)

Verdict: DEFER.
Source: `dev/programme/triage/r11-roundend.md` `P811` (draft `P-R12-09`).
Instances: 2 refusals (2026-12-09) + 1 shift note (2026-12-13); post-2026-12-09 hit count unmeasured. `P806` (`#4825`) merged without altering this check.
Cost: unmeasured.
Binding: `P811`'s rule stands (count >= 1/week reopens it).

## P859: Darwin self-test lane keep/retire (`P812`)

Verdict: DEFER.
Source: `dev/programme/triage/r11-roundend.md` `P812` (draft `P-R12-10`).
Instances: 12 Darwin-only reds green on Linux CI; count of defects caught by Darwin and missed by Linux CI remains unmeasured.
Cost: non-production lane fails card P2's 10% keep bar while unmeasured.
Binding: orchestrator supplies the Linux-vs-Darwin unique-catch count; zero retires the lane and its pending Darwin patches.

## P860: `tools/audit/seat/prune_refs.py` live-ref filter (`P830`)

Verdict: DEFER.
Source: `dev/programme/triage/r11-roundend.md` `P830` (draft `P-R12-11`).
Instances: dry-run ref list absent; `tools/audit/seat/prune_refs.py:64-70` already keeps `claude/*`, undone `design/*`/`design-verdict/*`, `<6 h` tips, `<24 h` `dispatch/*`, and unreadable ages. L5=1.
Cost: unmeasured.
Binding: evaluate inside `R12-CLOSEOUT-CLEANUP`'s mandatory dry-run; any live `handoff*/` or `dispatch/` ref flagged for deletion skips the machinery bar per `P830`.

## P861: Widened D12 cell ledger, caller line, writer-reader clause (`P842`)

Verdict: REJECT.
Source: `dev/programme/triage/r11-roundend.md` `P842` (draft `P-R12-12`).
Instances: `dev/audit/rca/R12-FRICTION-CLASS-OPEN.md` measured 0 `axis` blocks in R12 (down from 32 in R11); `class-open` fell from `16.3` to `2.7` per 100 `merge` verdicts after `tools/pr/lang_subsets.py` (`#4825`) and the D12 matrix landed. Shadow conditions unrun.
Cost: unmeasured build + false-positive cost for a symptom reading 0 in R12.
Binding: reopen only if `axis` blocks return above threshold.

## P862: `tools/ci/selftest_step.sh` non-zero tally grep + hook tally

Verdict: DEFER.
Source: `dev/audit/rounds/round11/sweep-I1.md` (draft `P-R12-13`).
Instances: 52 RC-only ST and 6 CHECK sites in R11 sweep; `tools/ci/selftest_step.sh` (L5=0) has no tally grep at `5058e9d108`. `I1` is already `barriered` in `bugclasses.json` (162 total); 0 empty-`exit 0` escapes were measured in R12; `R12-GOV-selftest-refusals` (`in-progress`) builds a shared mutant driver over neutered self-test refusals (`#4616`, `#4621`-`#4629`, `#4631`).
Cost: ~0 s grep, with format-brittleness risk across varied self-test outputs and 0 measured R12 escapes.
Binding: wait for `R12-GOV-selftest-refusals`; promote only if an empty/tallyless self-test escapes.

## P863: Promote `dangling_refs.py` to `tests/` for code comments

Verdict: REJECT.
Source: `dev/audit/rounds/round11/sweep-I5.md` (draft `P-R12-14`).
Instances: 176 unguarded sites in R11; `dangling_refs.py` is absent from `origin/main`. `I5` is already `barriered` for docs (`tests/doc_claims.py`, 140 total). R12 D5 comment-drift issues (`#4382`-`#4397`) are `sev:low` and block no production merge.
Cost: <2 s scan + ongoing exception-list maintenance for fixture/runtime/history names documented in `sweep-I5.md`.
Binding: D5 text groups own comment drift.

## P864: Narrow usage-docstring / `dev/governance/**` stale-path check

Verdict: REJECT.
Source: `dev/audit/rounds/round11/sweep-N-move-stale-path.md` (draft `P-R12-15`).
Instances: 0 beyond-finding instances; 577 N/A sites in R11 sweep; `N-move-stale-path` is already `barriered` in `bugclasses.json` (`tests/entities.py`, 56 total). `#4539` (D6, `sev:low`) tracks stale policy globs/citations.
Cost: <1 s + false-positive risk on prose/history strings.
Binding: fix `#4539` in its text group.

## P865: Cache-key omission scanner

Verdict: LOG.
Source: `dev/audit/rca/R12-FRICTION-CLASS-OPEN.md` (#3313, draft `P-R12-16`).
Instances: 1 instance (`#4872`: cache key omitted horizon, thermal parameters, and solve config).
Cost: unmeasured.
Binding: design only if a 2nd key-omission instance appears.

## P866: Re-read of carried R11 `LOG` items

Verdict: LOG.
Source: `dev/programme/triage/r11-roundend.md` `P815` binding (draft `P-R12-17`).
Instances:
- `P818` (`PC-1113-06` workflow scripts, roster mark): no owner decision on workflow scripts; `roster_lib.py` redesign unscheduled.
- `P819` (`record-autofix` automerge vs hold-delivery-rows ruling; `record_beat`): ruling conflict, not a build group.
- `P820` (`round_metrics.py` `escapes_hand.tsv`, `check_scopes.py` pickup refusal): phase 12b audit-round input, blocks no production merge.
- `P825` (`ENOBUFS` listing growth): `git ls-files | wc -l -c` at `5058e9d108` reads `23749` files, `1657861` bytes (~10% of the `16 MiB` reopen trigger).
- `P828` (live checks on test fork): orchestrator act with App key, not a build group.
- `P829` (mutation instrument fidelity carries): `tests/mutation_table.py` L5=2; survivor routing landed via `#4848` and `R12-LEDGERED-SURVIVORS` is in `review`.
- `P832` (`mint_loop` short reviewed-head): out-of-tree orchestrator loop.
- `P848` (remaining items: `upd/run.sh`, bus load flake, artifact 403, stacked-parts note, Darwin re-emits, closed `R11-CARRY-MERGE-TRAIN-P3`): no tracked actionable change; `hpo-fixer` split is `P853`.
Cost: 0 s.
Binding: re-read at the next round-end triage.

## P867: Already-built R11 ACCEPTs, resolved friction keys, and promoted owner orders

Verdict: REJECT.
Source: `dev/programme/triage/r11-roundend.md`; `dev/programme/triage/r12-friction-status.md`; `R12-CLASS-CLOSE-GOV` carry#40, carry#41 at `b6b4b63c0a`.
Instances (duplicates, already landed or promoted):
- `P805` -> `R12-INSTR-REF-PRIVACY-ATTRIB` (`#4834`, `done`).
- `P806`, `P839`, `P840`, `P841` -> `R12-INSTR-PREPR-SIMPLIFY` (`#4825`, `done`; `P840` landed in `#4884`; `tools/pr/lang_subsets.py` on `main`; `P839` verified at `tools/pr/prepr.sh:495`).
- `P807`, `P845` -> `R12-CI-STRESS-SCOPE` (`#4850`, `done`).
- `P808`, `P826` -> `R12-RATCHET-LOCAL-ROWS` (`#4849`, `done`).
- `P809`, `P846` -> `R12-INSTR-OWED-LINES` (`#4829`, `done`).
- `P810`, `P833`-`P838`, `P847` -> `R12-DESIGN-REVIEW-READINESS` (`#4822`, `#4824`, `done`). Open shadows remain tracked on `R12-CLASS-CLOSE-GOV`: `P835` (`#3656`, 11 of 14 returns wrong — keep posting disabled); `P837` (`#3961`, 1-week live `carry-shadow.jsonl` started 2026-12-25).
- `P843`, `P844`: out-of-tree ciproxy template changes, accepted in R11 delta pass.
- `P827` resolved keys (`r12-friction-status.md`): `#3314` (`1.8/100`), `#3637` (`0/100`), `#3922` (`0/100`), `#3706` (record-close on `#4884`). Open: `#3313` (`2.7/100`), `#3369` (`6/6` pre-countermeasure), `#3656`, `#3961`.
- `P-R12-INSTALL-REPLAY` and `P-R12-RELEASE-PAIR` (carry#40): promoted by carry#41 to live groups `R12-OWNER-INSTALL-REPLAY` and `R12-OWNER-RELEASE-SPEED` (`in-progress`).
Cost: 0 s.
Binding: no build group created.

## P868: Non-proposal items on own routes and recorded RCA refusals

Verdict: LOG.
Source: decision 0015; `R12-CLASS-CLOSE-GOV` (`b6b4b63c0a`); R12 friction RCAs; issue `#4927`.
Instances (excluded from the proposal >20% bar):
- `R12-CLASS-CLOSE-GOV` (carries `#0`-`#47`, `not-started`): `review_packet.py`, `regret_oracle.py`, `p11_write_record.py`, `tests/harness_headers.py`, `content_guard.py`, `r10_heat_meter.py`, `r12_refusal_reach.py`, `tests/structure.py`, open bug/issue carries (`#3758`, `#4560`, `#4632`, `#4633`, `#4639`, `#4645`, `#4672`, `#4677`, `#4683`, `#4685`), and policy wording carries (`#26`, `#27`, `#30`, `#33`, `#39`, `#40`, `#41`, `#44`). Note: open PR `#4955` already covers part of this batch.
- `R12-GOV-selftest-refusals` (`in-progress`): `#4616`, `#4621`-`#4629`, `#4631`.
- Owner-ordered groups: `R12-OWNER-INSTALL-REPLAY`, `R12-OWNER-RELEASE-SPEED`, `R12-OWNER-BUG-CAUSE`, `R12-OWNER-FINDER-PAIRS`, `R12-OWNER-SETUP-TESTS`, `R12-OWNER-ROUND-PLAYBOOK`.
- Recorded RCA refusals (not reopened): `R12-FRICTION-gate-scoping.md` themes A and C; `R12-FRICTION-prepr-closures.md`; `R12-FRICTION-frugal-routing.md` (external guard); `R12-FRICTION-defect-root-cause.md` hand-written briefs; `R12-FRICTION-features-freeze.md` (`tree_refusals()` `33.6 s` CPU / `67 s` wall = `16 min/cycle` vs `60 min` over 54 cycles); `R12-FRICTION-carry-audit.md` (repaired by `5e7288a6c1`, untaught keys blocked by `#3766`).
- Product issue `#4927`: product options design item, outside `proposal-triage.md`.
Cost: 0 s.
Binding: keep existing routes; no proposal build group cut here.

## P869: Static JS splice arms and `bugclasses.json` barrier record for `N-untranslated-splice`

Verdict: ACCEPT -> R12-PROP-UNTRANSLATED-SPLICE-BARRIER (new group, size S; `gates_finders: false`; required class barrier).
Source: `dev/audit/rounds/round11/sweep-N-untranslated-splice.md`; `dev/audit/rca/R11-N-untranslated-splice.md`; `dev/audit/config/bugclasses.json`.
Instances:
- `dev/audit/config/bugclasses.json` at `5058e9d108`: `N-untranslated-splice` has `status: "open"`, `barrier: null`, `total: 9`, `nearest_existing: "I4"`, `rca: ["R11-N-untranslated-splice"]`, `trigger: {per_round: true, cross_round: true, barriered_any: false, class_rca_on_record: true}`; `_rca["R11-N-untranslated-splice"]` has `status: "proposed"`, `landed: null`.
- `dev/audit/rca/R11-N-untranslated-splice.md` cost test: `857 s/release` expected benefit vs `8.1 s/release` standing cost (`105.3x` pass; `9` instances over `148` releases; `0.5 s` estimated arm time). `dev/audit/rounds/round11/D14/N-untranslated-splice/enumerate.py` is not in the tree (`R11-N-untranslated-splice.md:26`), so the missing JS arms are added directly to `tests/card.mjs`.
- Live seam verification at `5058e9d108` (after `#3821`, `#4196`, `#4222`, `#4237`, and `R12-SEAM-services-repairs-F` `84346736a3`): all 18 R11 sweep seams are closed:
  - 7 Python seams in `custom_components/heatpump_optimizer/services.py`: `_refuse_quiet` (`501-504`, was `439`), `handle_set_thermal_params` (`831-837`, was `672`), `_simulate_refused` / `handle_simulate_plan` (`451-466`, `923-929`, was `810` and `818`), `handle_apply_schedule` (`1174-1181`, was `1006`), `handle_apply_manual_plan` (`1346-1354`, was `1157`), `handle_diagnose_interval` (`1466-1475`, was `1285`). The 4 remaining `str(...)` matches inside `services.py` `translation_placeholders` (`566`, `574`, `636`, `1337`) wrap user/config identifiers (`target_entry`, `raw`, `raw_expires`), not exceptions.
  - Card `WhatIfPanel` result branch (`custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:18464-18468`, was `13428`): returns `L("errors.no_answer")` whenever `!first || "error" in first`, never splicing `first.error`. Upstream `coordinator.py:9758` / `9768` `{"error": str(err), ...}` returns are intercepted by `services.py:926-929` (`_simulate_refused`) and `card.js:18464`.
  - All 10 card `(err && err.message) || err` failure lines route through `failedCall(hass, key, err)` (`card.js:7446-7449`) -> `serviceFailureText(hass, err)` (`card.js:6044-6054`) after `_onHass` calls `hass.loadBackendTranslation("exceptions", "heatpump_optimizer")` (`card.js:22677-22680`). Full scan over `custom_components/heatpump_optimizer/**/*.js` shows 1 `err.message` / `String(err)` line (`card.js:6053`, the no-key / unresolved-key fallback inside `serviceFailureText`) and 0 `L(..., { ... .error })` lines.
- Already-landed barrier halves at `5058e9d108`:
  - Python half is live in `tests/features_surface.py:5332-5639` (`_sp_raise_census` / `_sp_unworded`, `_sp_exception_reads`, `_sp_cause_slots` / `_sp_cause_refusals`, `_sp_bare_templates`, `_sp_error_slots`), plus live `simulate_plan` refusal matrix (`tests/features_surface.py:6221-6257`) and `tests/mutation_ledger/killed_by/services.py/handle_simulate_plan.BOOLOP.fb39dd91.json`.
  - JS behaviour is covered in `tests/card.mjs:1347-1375` (refused-simulation matrix across every `STRINGS` language) and `tests/card.mjs:16062-16105` (`serviceFailureText` + `loadBackendTranslation`), plus `tests/card.mjs:19568` (blocks direct `err:`/`error: serviceFailureText(` outside `failedCall`).
- Remaining gaps: (1) `tests/card.mjs` has no static check refusing a new `err.message`/`String(err)` outside `serviceFailureText` (`js-errmsg`) or a new `L(..., { ... .error })` (`js-errfield`); (2) `dev/audit/config/bugclasses.json` still lists `N-untranslated-splice` as `open` / `barrier: null` (and `_rca["R11-N-untranslated-splice"]` as `proposed` / `landed: null`).
Cost: <0.1 s added to existing `tests/card.mjs` (recorded at `172.5 s` in `tests/closures_recorded/tests/card.mjs.json`); adds no new gate script. Neither `tests/card.mjs` nor `dev/audit/config/bugclasses.json` is a capped key in `tests/ci_budgets.json` or `tests/structure_budgets.json` (`tests/ci_budgets.json` holds only `archscore.card_*` metrics, unchanged by test edits).
Binding: add the two missing static JS splice arms (`js-errmsg`, `js-errfield`) to `tests/card.mjs` with positive/null/mutation controls, then update `N-untranslated-splice` (`status: "barriered"`, `barrier` citing both `tests/features_surface.py:5332-5639` and the new `tests/card.mjs` arms, disclosing the single-hop `_sp_cause_slots` bound and `serviceFailureText`'s no-key fallback) and `_rca["R11-N-untranslated-splice"]` (`status: "landed"`, `landed`) in `dev/audit/config/bugclasses.json`. Do not re-fix already-closed Python/card seams or recreate `enumerate.py`.

## Plan — Implementation Specs for `R12-OWNER-PROPOSAL-BUILD`

All five `ACCEPT` groups have `gates_finders: false`, size `S`, and default models `fixer: sonnet`, `reviewer: opus`. None overlaps open PR `#4954` or any production file of another `ACCEPT` group; `P852` and `P869` both update `dev/audit/config/bugclasses.json` on distinct keys (`N-missing-unit-scale` vs `N-untranslated-splice`). **One sequencing constraint:** `R12-PROP-RETIRE-ABSORB-REVIEW` (`P850`) must run **after open PR `#4955` merges** (or merge `origin/main` after `#4955` lands) because `#4955` modifies `dev/governance/roles/fix-review.md`.

### Parallelism matrix

| Group | Triage ref | Size | Parallel with | Wait for | Policy/owner gate |
|---|---|---|---|---|---|
| `R12-PROP-OVERSIZED-CLOSURE-HINT` | `dev/programme/triage/r12-roundend.md#P849` | S | `P850`, `P851`, `P852`, `P869` | None | None |
| `R12-PROP-RETIRE-ABSORB-REVIEW` | `dev/programme/triage/r12-roundend.md#P850` | S | `P849`, `P851`, `P852`, `P869` | Open PR `#4955` (shared `fix-review.md`) | `@tvofi` or mandate approval on `fix-review.md` |
| `R12-PROP-RETIRE-CHAINS` | `dev/programme/triage/r12-roundend.md#P851` | S | `P849`, `P850`, `P852`, `P869` | None | None |
| `R12-PROP-UNIT-SCALE-BARRIER` | `dev/programme/triage/r12-roundend.md#P852` | S | `P849`, `P850`, `P851` (key-merge with `P869`) | None | None |
| `R12-PROP-UNTRANSLATED-SPLICE-BARRIER` | `dev/programme/triage/r12-roundend.md#P869` | S | `P849`, `P850`, `P851` (key-merge with `P852`) | None | None |

### Spec 1: `R12-PROP-OVERSIZED-CLOSURE-HINT` (`P849`, size S)

- **Owning files:** `tools/pr/ci_predict.py` (`repairs()`, lines 1769-1788, plus one small helper reading `gate_lock.LEASE_SECONDS` from `tests/gate_lock.py:79`), `tools/pr/prepr.sh` (line 853, delegate oversized-script hint formatting to `ci_predict.py`).
- **Implementation:**
  1. Add a helper in `tools/pr/ci_predict.py` that imports `LEASE_SECONDS` from `tests/gate_lock.py` (no hardcoded `1800` literal), partitions `scripts` into `<= LEASE_SECONDS` (`single`) and `> LEASE_SECONDS` (`autofix`), and formats:
     - `single`: existing `tests/derive_closures.sh --single <script>` command
     - `autofix`: names `closures-autofix` (do **not** emit `--single <script>` for scripts over `LEASE_SECONDS`) and prints the recorded seconds.
  2. Call the same helper from `tools/pr/prepr.sh:853` (passing the `UNDER-SCOPED` script names parsed from `tests/closure.py check --in-dir "$1" --partial`) so both printers share one source of truth and `prepr.sh` adds minimal diff (L5=3).
- **Acceptance criteria & controls:**
  - `tests/entities.py` (`4064.8 s > 1800 s`) emits `closures-autofix` and does **not** emit `--single tests/entities.py`.
  - `tests/features_plan.py` (`769.7 s <= 1800 s`) still emits `--single tests/features_plan.py` and does **not** claim oversized.
  - Mixed input `{tests/entities.py, tests/features_plan.py}` splits cleanly into both hints; missing/unrecorded script falls back to `--single` (fail-safe for unknown duration).
  - Boundary test at exactly `seconds == LEASE_SECONDS` (`--single`) vs `LEASE_SECONDS + 0.1` (`closures-autofix`).
  - Mutation proof (`mutant_run.py --probe`): flip `>` to `>=` or replace threshold with `math.inf` and confirm the self-test fails.
- **`--self-test` requirement:** `python3 -I tools/pr/ci_predict.py --self-test` and `bash tools/pr/prepr.sh --self-test` pass with the new assertions.
- **Parallelism:** fully parallel with `P850`, `P851`, `P852`, `P869`. No `*_budgets.json` hit.

### Spec 2: `R12-PROP-RETIRE-ABSORB-REVIEW` (`P850`, size S)

- **Owning files:** `tools/audit/seat/bus.sh` (`dispatch()`, line 869), `dev/governance/roles/fix-review.md` (line 133 standing absorb clause). Fallback only (if `@tvofi` declines deleting the `fix-review.md` clause): `tools/audit/seat/selftest_absorb.py` (`absorb()`, line 226).
- **Implementation (primary path — retire duplicate second review):**
  1. In `tools/audit/seat/bus.sh` `dispatch()`, before minting a reviewer nonce (and skipped on `--nonce` re-records), check whether PR `<pr>` matches `selftest_absorb.py`'s standing table-PR contract: `state == "open"`, `user.login == "hpo-author[bot]"`, `user.type == "Bot"`, `user.id == 331381602`, `head.ref == "handoff/selftest-absorb"`, `base.ref == "main"`, same full repo name, and `/pulls/<pr>/files` is `[(tools/ci/selftest_closures.json, modified)]` alone (fail-closed: any API error, missing field, pagination overflow, non-matching author/ref, or additional/renamed/deleted path falls through to normal full review). When matched, exit non-zero (distinct refusal message naming `handoff/selftest-absorb` and `automerge_refusals`) without recording a dispatch or minting a nonce. Reuse or shell out to `selftest_absorb.py`'s `automerge_refusals()` if practical so the contract has one owner.
  2. In `dev/governance/roles/fix-review.md:133` (after PR `#4955` merges), remove the second-review obligation for table-only `handoff/selftest-absorb` PRs, stating that `.github/workflows/selftest-absorb.yml` (`automerge_refusals` + `verify`) owns them and any other path still receives a full review. Confirm `node tools/policy/policy_lint.mjs --budgets` shows `fix-review.md` at or below cap (`134/140` lines, `2773/2775` tokens on `5058e9d108`; re-check post-`#4955`).
- **Fallback implementation (only if `@tvofi` declines the `fix-review.md` edit):**
  - Update `tools/audit/seat/selftest_absorb.py:226` to capture `(rc, out, err)` from `gh run download`, surface refused HTTP-403 / non-zero exit details explicitly in the `Unreadable` message instead of masking them as `no selftest-closures artifact`.
- **Acceptance criteria & controls:**
  - Matching table-only `handoff/selftest-absorb` PR from `hpo-author[bot]` (`331381602`): `bus.sh dispatch` refuses to dispatch and writes no row to `$S/dispatched`.
  - Null controls (each **must** still dispatch full review): (a) same ref/author touching `tools/ci/selftest_closures.json` plus a second file; (b) `status != "modified"`; (c) different author id/login; (d) `gh` API call fails or returns empty/unparseable JSON; (e) non-absorb branch name.
  - Fallback control (if taken): mocked `gh run download` returning rc 1 with `HTTP 403` yields an error naming `403` / download failure, not `no selftest-closures artifact`.
  - Mutation proof: bypass the author check or the single-file check in a copy and confirm `bus.sh --self-test` fails.
- **`--self-test` requirement:** `bash tools/audit/seat/bus.sh --self-test` (and `python3 -I tools/audit/seat/selftest_absorb.py --self-test` if delegating to `automerge_refusals` or using the fallback), plus `node tools/policy/policy_lint.mjs --budgets`.
- **Parallelism:** parallel with `P849`, `P851`, `P852`, `P869`, **but wait for open PR `#4955`** before editing `dev/governance/roles/fix-review.md`. Requires `@tvofi` or mandate approval for the policy file edit.

### Spec 3: `R12-PROP-RETIRE-CHAINS` (`P851`, size S)

- **Owning files:** `tools/audit/seat/merge_pr.sh` (lines 522-560); read-only verification of `tools/audit/seat/agy_cloud_admin_merge.py` (lines 101-148) and `tools/audit/seat/merge_train.py` (confirming no chain-merge mode exists).
- **Implementation:**
  1. Confirm via grep/inspection that no chain-merging command/flag remains callable anywhere in `tools/audit/seat/`. (`merge_train.py` currently has 0 chain-merge modes; `agy_cloud_admin_merge.py` already calls `verify_app_verdict()` on the newest App verdict.)
  2. Tighten `tools/audit/seat/merge_pr.sh` lines 527-531: read `merge_train.py posted-verdict $PR --repo $R` fail-closed; if the newest posted verdict exists for `$PR` and is **not** `merge` for `$S` (for example, a newer `blocked` verdict landed after local `$E/VERDICT.md` was written, the `#4159`/`#4222` failure mode), refuse merge with exit 1 before posting approval or calling `gh pr merge`. Also confirm `merge_pr.sh` checks `pv_tag == "VERDICT"` strictly and never treats an unreadable `posted-verdict` as safe to override a newer comment (if `posted-verdict` returns no verdict yet and `$E/VERDICT.md` is the first verdict being posted, keep existing first-post path).
  3. Update `P813` carry 24 disposition record (orchestrator act after merge).
- **Acceptance criteria & controls:**
  - `merge_pr.sh` refuses to merge when `posted-verdict` reports a newer `blocked` verdict (same or different head) than local `$E/VERDICT.md` (`merge $S`).
  - `merge_pr.sh` refuses when `posted-verdict` reports `VERDICT` `merge` for a different head than `$S`.
  - Null control: `posted-verdict` reporting `VERDICT $S <id>` (rc 0, matching merge verdict) proceeds normally without reposting; no prior verdict (`no confirmed verdict on the bus (verdict/<n>)`, rc 1; `tools/audit/seat/merge_train.py:5191,14802-14808`) proceeds to first post.
  - Mutation proof: remove the new `posted-verdict` refusal guard and confirm `merge_pr.sh --self-test` fails.
  - Note: confirm `agy_cloud_admin_merge.py --self-test` already covers a newer `blocked` App comment refusing merge (add nothing if already pinned).
- **`--self-test` requirement:** `bash tools/audit/seat/merge_pr.sh --self-test` (and `python3 -I tools/audit/seat/agy_cloud_admin_merge.py --self-test` as read-only verification).
- **Parallelism:** fully parallel with `P849`, `P850`, `P852`, `P869`. No `*_budgets.json` hit; no CODEOWNERS policy gate.

### Spec 4: `R12-PROP-UNIT-SCALE-BARRIER` (`P852`, size S)

- **Owning files:** `tests/features_inputs.py`, `dev/audit/config/bugclasses.json` (`N-missing-unit-scale` entry). Do **not** touch frozen `tests/features.py`.
- **Implementation:**
  1. In `tests/features_inputs.py`, import `normalize_price_per_kwh`, `normalize_power_kw`, `normalize_flow_kg_s`, `normalize_temperature_c`, `normalize_energy_kwh` from `custom_components.heatpump_optimizer.inputs` and the declared unit tables from `custom_components.heatpump_optimizer.const`: `PRICE_MINOR_UNITS`, `PRICE_ENERGY_TO_KWH`, `PRICE_MAJOR_SYMBOLS`, `POWER_UNIT_TO_KW`, `FLOW_UNIT_TO_KG_S`, `TEMPERATURE_UNIT_TO_C`, `ENERGY_UNIT_TO_KWH`.
  2. Assert dynamically over **every** key in each table (do not hardcode a subset):
     - `normalize_price_per_kwh(2.0, f"{m}/{e}")` == `2.0 * per_kwh / 100.0` for all `m` in `PRICE_MINOR_UNITS` x `e` in `PRICE_ENERGY_TO_KWH` (`10 x 3 = 30` pairs); `2.0 * per_kwh` for all `m` in `PRICE_MAJOR_SYMBOLS` x `e` in `PRICE_ENERGY_TO_KWH` plus ISO codes (`SEK`, `EUR`, `NOK`) x `PRICE_ENERGY_TO_KWH`; `None` for unparseable units (`"kWh"`, `"SEK"`, `"SEK/GJ"`, `"bananas/kWh"`).
     - `normalize_power_kw(2.0, u)` == `2.0 * f` for every `(u, f)` in `POWER_UNIT_TO_KW`.
     - `normalize_flow_kg_s(2.0, u)` == `2.0 * f` for every `(u, f)` in `FLOW_UNIT_TO_KG_S`.
     - `normalize_temperature_c(20.0, u)` == `(20.0 + offset) * f` for every `(u, (offset, f))` in `TEMPERATURE_UNIT_TO_C`.
     - `normalize_energy_kwh(2.0, u)` == `2.0 * f` for every `(u, f)` in `ENERGY_UNIT_TO_KWH`.
     - Unknown unit returns `None` for power, flow, temperature, energy, and price.
     - Verify non-triviality precondition: each table is non-empty and contains at least one factor `!= 1.0`.
  3. Update `dev/audit/config/bugclasses.json` for `N-missing-unit-scale`: set `"status": "barriered"` and set `"barrier"` naming the `tests/features_inputs.py` table-driven check across all five normalisers.
- **Acceptance criteria & controls:**
  - All five tables are driven dynamically through the production normaliser functions (0 duplicated factor tables).
  - Dropping `/ 100.0` at `inputs.py:940` fails 30 price minor-unit pairs (`30` mismatches, matching `sweep-N-missing-unit-scale.md`).
  - Dropping one factor in `POWER_UNIT_TO_KW` / `FLOW_UNIT_TO_KG_S` / `ENERGY_UNIT_TO_KWH` or an offset in `TEMPERATURE_UNIT_TO_C` fails the corresponding assertion.
  - Null control: existing install goldens untouched (test + metadata only).
  - Mutation proof (`mutant_run.py --probe` or hand mutant on `inputs.py:940`): deleting `/ 100.0` causes `tests/features_inputs.py` to exit non-zero.
- **`--self-test` requirement:** `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/features_inputs.py` passes (adds <1 s to the recorded `45.3 s` runtime), plus `python3 tests/structure.py` and `python3 -I tools/audit/fold_ledger.py --self-test` if `fold_ledger.py` reads `bugclasses.json`.
- **Parallelism:** fully parallel with `P849`, `P850`, `P851`; shares `dev/audit/config/bugclasses.json` with `P869` on distinct keys (`N-missing-unit-scale` vs `N-untranslated-splice`). Do **not** touch `tests/features.py`.

### Spec 5: `R12-PROP-UNTRANSLATED-SPLICE-BARRIER` (`P869`, size S)

- **Owning files:** `tests/card.mjs`, `dev/audit/config/bugclasses.json` (`N-untranslated-splice` and `_rca["R11-N-untranslated-splice"]` entries only). Do **not** touch `custom_components/` (all 18 R11 seams are already closed at `5058e9d108`) or `tests/features_surface.py` (Python AST barrier already live at lines `5332-5639`).
- **Implementation:**
  1. In `tests/card.mjs`, beside the `#3798` / `D4-s3-01` checks (`16054-16105`, `19568`), add the two static JS arms from `sweep-N-untranslated-splice.md` scanning every `custom_components/heatpump_optimizer/**/*.js` file (write directly in `tests/card.mjs`; `dev/audit/rounds/round11/D14/N-untranslated-splice/enumerate.py` is absent from the repo):
     - `js-errmsg`: refuse any `err.message` or `String(err)` outside the single no-key / unresolved-key fallback line inside `serviceFailureText` (currently `card.js:6053`).
     - `js-errfield`: refuse any `L(..., { ... .error })` call passing a backend `.error` string into a localized card template.
  2. Update `dev/audit/config/bugclasses.json`:
     - `N-untranslated-splice`: set `"status": "barriered"` and `"barrier"` citing both the live Python barrier (`tests/features_surface.py:5332-5639`, plus `6221-6257` live `simulate_plan` matrix) and the new `tests/card.mjs` static JS arms (plus `1347-1375`, `16062-16105`, `19568`), disclosing the declared limits (single-hop `_sp_cause_slots` bound in Python and `serviceFailureText`'s no-key / unresolved-key fallback).
     - `_rca["R11-N-untranslated-splice"]`: set `"status": "landed"` and `"landed"` naming this PR and the landed `#3798` PRs (`#3821`, `#4196`, `#4222`, `#4237`).
- **Acceptance criteria & controls:**
  - Positive control: live JS tree passes with exactly the 1 allowed `serviceFailureText` fallback line and 0 `L(..., { ... .error })` sites.
  - Planted-failure controls (on synthetic source strings): (a) a planted `err.message` or `String(err)` outside `serviceFailureText` is refused; (b) a planted `L("errors.could_not_simulate", { err: first.error })` is refused.
  - Null control: `serviceFailureText`'s own fallback line passes; `L("errors.no_answer")` passes.
  - Mutation proof: weaken either regex / widen the allow-list beyond `serviceFailureText` and confirm `tests/card.mjs` fails.
- **`--self-test` requirement:** `node tests/card.mjs` passes (adds `<0.1 s` to the recorded `172.5 s` runtime), plus `python3 tests/structure.py` and `python3 -I tools/audit/fold_ledger.py --self-test` if `fold_ledger.py` reads `bugclasses.json`.
- **Parallelism:** fully parallel with `P849`, `P850`, `P851`; shares `dev/audit/config/bugclasses.json` with `P852` on distinct keys (`N-untranslated-splice` vs `N-missing-unit-scale`).

### Open questions for `@tvofi` / orchestrator

1. **`P850` (`fix-review.md`)**: confirm retiring the duplicate second review on table-only `handoff/selftest-absorb` PRs, or select the `selftest_absorb.py:226` HTTP-403 message-only fallback.
2. **`P853` (`user.name`)**: choose canonical seat `user.name` (`hpo-fixer` or `tvofi`) if a consistency cleanup is desired despite falling below the 20% bar.
3. **`P858` / `P859` / `machinery_ratchet.py`**: supply unmeasured counts (`merge.ff=false` hits since 2026-12-09; Darwin-only catches missed by Linux CI) and live `python3 tools/audit/machinery_ratchet.py --measure` headroom before merging `R12-OWNER-PROPOSAL-BUILD` PRs.

## Corrections from Pre-Triage Draft (`1e9860218b`)

- Roster ref advanced `089bf39df7 -> b6b4b63c0a` (`in-progress` 24 -> 28, `not-started` 26 -> 22; carries 21, 40, 41 unchanged).
- Entry IDs use `## P849:`-`## P869:` (continuing `r11-roundend.md`'s max `P848`) and bare `Verdict: ACCEPT|REJECT|DEFER|LOG` lines so `tools/audit/seat/roster_edit.py` parses every ruling (`P-R12-*` does not match `LABEL = r"P(?:\d+|-[A-Q])\b"`). `P-R12-08` split into `P856` (`LOG`) and `P857` (`DEFER`).
- `P849`: anchored lease threshold to `tests/gate_lock.py:79` (`LEASE_SECONDS = 1800`).
- `P850`: `bus.sh` currently has 0 `selftest-absorb` matches and `dispatch()` takes `<pr> <head> <reviewer>`, not branch name; added fail-closed PR-metadata spec and open PR `#4955` sequencing constraint on `fix-review.md`.
- `P851`: verified `merge_train.py` has 0 chain-merge modes and `agy_cloud_admin_merge.py` already enforces newest App verdict via `verify_app_verdict()`; pinpointed `merge_pr.sh:527-531` `posted-verdict` gap.
- `P852`: `tests/ci_budgets.json` lists `tests/features_inputs.py` only inside its historical `reason` string (not a cap key); `script_runs_per_push` (`76`) and `script_runs_full_case_pr` (`88`) stay flat.
- `P855`: re-measured `inert_closure_violations()` at `5058e9d108`: `0.004 s` (`recorded_table`) / `0.012 s` (raw JSON), vs `0.015 s` / `0.127 s` in the draft and `0.4 s` in `#4876`.
- r2 review corrections: added omitted `P869` (`N-untranslated-splice`, verifying all 18 seams and the Python AST barrier are already live at `5058e9d108` and scoping `R12-PROP-UNTRANSLATED-SPLICE-BARRIER` to the missing static JS arms in `tests/card.mjs` plus `bugclasses.json`); corrected `P851` Spec 3's no-prior-verdict `posted-verdict` output from literal `NONE` to `no confirmed verdict on the bus (verdict/<n>)` (rc 1).

## Sources Enumerated (Null Controls)

- `git grep -n "P-R12"` at `5058e9d108` -> 0 hits.
- `git ls-tree --name-only HEAD dev/programme/triage/ | grep -v s6-batch` -> 7 files (`r10-round-end.md`, `r11-fold-in.md`, `r11-roundend.md`, `r12-friction-status.md`, `s4-batch1.md`, `s5-batch1.md`, `s5-batch2.md`); `r12-roundend.md` did not exist prior to this record.
- `dev/audit/rca/R12-*.md`: all 14 files scanned (10 friction RCAs + 4 product/guard RCAs).
- `dev/audit/rounds/round11/sweep-*.md`: 5 files explicitly routed to round-end proposal triage (`sweep-I1.md`, `sweep-I5.md`, `sweep-N-missing-unit-scale.md`, `sweep-N-move-stale-path.md`, `sweep-N-untranslated-splice.md`).
- `origin/handoff/audit-r12-roster` (`b6b4b63c0a`, 231 groups): all briefs and carries scanned for `proposal|triage|round-end|12b|P-R12|P8\d\d`; diff vs `089bf39df7` touched 18 lines (3 groups moved to `in-progress`, 0 new proposals).
- Open PRs checked (`gh pr list --state all --limit 15`, `gh pr view 4954/4955`): `#4954` touches only `ci_predict_import_roots.py` and `prepr_6d_arms.py` among related names; `#4955` edits `dev/governance/roles/fix-review.md` and `dev/governance/roles/proposal-triage.md` (sequenced in `P850`).
- `dev/programme/triage/r11-roundend.md`: all 48 entries (`P801`-`P848`) enumerated; prior `ACCEPT`/`DEFER`/`LOG` items reconciled in `P856`-`P867`.

---

## Local Proposals Batch Addendum (P870-P882)

Triaged at `4ca192859c` (`origin/handoff/r12-owner-merge-methods-r4` merged with `origin/main` `5420958c86d8`, after `#4961` landed all five prior repo-side ACCEPTs `P849`-`P852` and `P869`). Covers all 13 proposals recorded in the round-12 local proposals register (`P-R12-*.md`) that were outside the repository snapshot when `P849`-`P869` were written.

### Summary Table (P870-P882)

| ID | Register ID | Proposal | Measured uses & cost | Bar assessment | Verdict | Route / destination |
|---|---|---|---|---|---|---|
| P870 | `P-R12-REPLAN-CARBON-BATCHING` | First-class joined batches, speculative stacking, merge-queue cadence, batch-unit stamps (`stamp_every=4`, `claim_epoch`) in `tools/plan/replan.py` + `model_for()` string/dict/None handling in `tools/plan/group_costs.py` | Live R12 snapshot: `-150.9 h` closure inflation (`188.23 h -> 37.33 h`, `-80.2%` wall), `-64.7%` stamps (`17 -> 6`, zero split batches), `-49.2%` planned CI min (`7312.5 -> 3712.5`), fixes `group_costs.py` `AttributeError` crash (`exit 1 -> 0` on 69 groups) | Passes (>20%): eliminates 150+ h phantom schedule inflation and unblocks `group_costs.py` refit; offline deterministic, 0 new deps | `ACCEPT` | Built in `R12-OWNER-PROPOSAL-BUILD` (this branch) |
| P871 | `P-R12-CI-RATCHET-JOBLESS-CANCELLED` | Exclude jobless completed `cancelled` CI push runs from `tests/ci_ratchet.py:_walk` like `startup_failure` | Run `51656845335` (`3ed50685`, `cancelled`, `total_count=0`) reddened required check `tests / ci-ratchet` on `main` (job `160216006818`, run `51808208228`) | Red required check on `main` bypasses P2 bar; 1-line fix + self-test + null controls; L5=1 | `ACCEPT` | Built in `R12-OWNER-PROPOSAL-BUILD` (this branch) |
| P872 | `P-R12-CIPROXY-SELFTEST-CANCELLED` | Waive cancelled GitHub `instrument-self-tests` when exact-head signed `probe/ci-*` stand-in passed | Unblocked `#4975`, `#4972`, `#4961` (~90+ runner min and ~45 m wall saved) | Passes (>20%); already landed in `R12-OWNER-MERGE-METHODS` (`tools/audit/seat/merge_train.py:1123-1136`) | `ACCEPT` | Already landed in `R12-OWNER-MERGE-METHODS` (`b3f00d856d`) |
| P873 | `P-R12-ROSTER-BATCH-PRS` | Match multi-group batch PR membership in tracked roster sync | Surfaced 25 stale batch-landed rows in one snapshot (`7 -> 32` of 195 rows), 0 extra API calls | Passes (>20%); already landed in `R12-OWNER-MERGE-METHODS` (`tools/audit/seat/roster_sync.py:257-333`) | `ACCEPT` | Already landed in `R12-OWNER-MERGE-METHODS` (`b3f00d856d`) |
| P874 | `P-R12-ADMIN-MERGE-APPROVAL-AT-HEAD` | Require approval and verdict at live head in legacy `admin_merge.sh` | 1 dry-run mismatch (`#4935`); workaround held; tool retired at R13 cutover by `standing-merge.md` | Fails (0% forward gain): superseded by `R12-OWNER-MERGE-METHODS` (`merge_pr.sh` + `verify_app_verdict()`) | `REJECT` | Superseded by `R12-OWNER-MERGE-METHODS` |
| P875 | `P-R12-cancel-superseded-race` | List main runs before reading `heads/main` tip in superseded-run canceller | 1 hit (`51573001971`, 2026-12-24) in out-of-tree local shell loop; tracked `tools/pr/cancel_superseded.py` never reads `heads/main` and derives `newest` from one listing | Fails (0% tracked defect): tracked `cancel_superseded.py` is already immune by design | `REJECT` | No tracked change needed (`cancel_superseded.py` already single-listing) |
| P876 | `P-R12-batch-tree-check` | Compare tested tree against merged tree on cloud landing path | Local overlay ran tree check on batch heads | Covered by `R12-OWNER-MERGE-METHODS`: `merge_train.py` signs `hpo-bus ciproxy <pr> <tree>` and `batch_build.py` runs `merge-tree --write-tree` + `diff-tree` | `REJECT` | Covered by `R12-OWNER-MERGE-METHODS` |
| P877 | `P-R12-ORCH-SESSION-HOOK` | Gate local `SessionStart`/`PostCompact` orchestrator liveness hook on `session_id` | Local multi-session marker overwrite in out-of-tree hook overlay | Out-of-tree local overlay (0 tracked files; `.claude/hooks/session-start.sh` carries only clone facts and `claimnotes` driver check) | `REJECT` | Out-of-tree local hook overlay |
| P878 | `P-R12-PROOF-LOCKED` | Ignore `outcome=locked` passes in local `origin-scan` proof reader | Brief false `DOWN` while row lock held in out-of-tree overlay | Out-of-tree local overlay (`git ls-files '*proofs*'` returns 0 tracked files) | `REJECT` | Out-of-tree local overlay |
| P879 | `P-R12-CLASS-OPEN-BLOCKS` | Track sibling-open blocks before/after fixer brief sibling-sweep paragraph | 3 instances on 2026-12-23 (`#4842`, `#4854`, `#4830`) prior to 05:50Z brief wording; proposal asks to measure at round end first | No instrument proposed until round-end counts are read | `LOG` | Round-end family root-cause measurement |
| P880 | `P-R12-corpus-mirror-intermittent-mutant` | Investigate intermittent `"no answer is asked again"` mutant survival in `corpus_mirror.py --self-test` | 1 stand-in flake (`4857-07d9785d`, passed 2/2 on rerun); cause unestablished | Below bar (1 unestablished flake, no reproducer) | `LOG` | Reopen if a deterministic reproducer appears |
| P881 | `P-R12-dependabot-contract-nightly-status` | Exempt non-required `tests / nightly-status` from blocking Dependabot PRs | Held `#4779`, `#4780`, `#4782`, `#4814` (2026-12-20..23) | Already landed on `main` in `fe4230e0ba` (`policy_lint.mjs:8111` filters via `owedReds`) | `REJECT` | Already landed on `main` (`fe4230e0ba`) |
| P882 | `P-R12-refs-differ-only-in-case` | Refuse case-colliding refs at mint time; rename existing pairs post-round | 1 confirmed stamp fetch failure on case-insensitive checkout; workaround `--ref-format=reftable` active | Below >20% bar while workaround holds; `tools/pr/app_push.sh` is L5=4 (no patch) | `DEFER` | Post-round `origin` ref cleanup (re-evaluate if reftable fails) |

### Rulings (P870-P882)

## P870: First-class joined batches, speculative stacking, merge cadence, batch-unit stamps, and string-model support in `tools/plan/`

Verdict: ACCEPT -> R12-OWNER-PROPOSAL-BUILD (built in this branch: `tools/plan/replan.py`, `tools/plan/group_costs.py`).
Source: Round-12 local proposals register (`P-R12-REPLAN-CARBON-BATCHING.md`).
Instances:
- Live Round 12 snapshot (2026-12-28T19:00Z -> 19:35Z, 230 groups): unbatched `replan.py` projected `188.23 h` wall (`183.50 h` critical path, `48` merge batches, `7,312.5` CI min, `17` patch stamps splitting joined batches); batched/speculative model projected `37.33 h` wall (`-80.2%`), `31.19 h` critical path (`-152.3 h`), `27` batches (`-43.8%`), `3,712.5` CI min (`-49.2%`), `6` stamps (`-64.7%`, aligned with `RULINGS.md` 2026-11-09 3-5 PRs per patch stamp and zero split batches).
- `tools/plan/group_costs.py` crashed with `AttributeError: 'str' object has no attribute 'get'` (`exit 1`) on Round 12 roster entries carrying string `"model": "opus"` (`R12-OWNER-PROCESS-FLOW-CARD`, `R12-OWNER-HOME-PATH`, `R12-OWNER-MERGE-METHODS`, `R12-OWNER-CARD-MODULES`, `R12-OWNER-DISINFECTION-CYCLE`); with `model_for()`, exits `0` across all 69 open groups.
Cost: ~260 lines in `tools/plan/replan.py` (offline deterministic, stdlib-only, preserves `stamp_role` minor-on-feature and `groups`-mode backward compatibility, adds self-test arms and mutation proofs) and ~14 lines in `tools/plan/group_costs.py`; 0 new dependencies; 0 extra API calls; neither file is in `*_budgets.json`. L5 counts: `replan.py` 3 (4th change is a structural model redesign per L5, not a patch), `group_costs.py` 1.
Binding: `build_plan()` / `build_round_plan()` accept optional `joined_batches`, `speculative`, `remerge_minutes`, `merge_cadence_minutes`, and `already_merged`, default `stamp_unit="batches"` and `stamp_every=4`, never split a joined batch across stamps, preserve `stamp_role` minor stamps for features, and enforce all invariants in `check_plan()`. `group_costs.py:model_for()` handles string, dict, and `None` model values. Controls: `replan.py --self-test` (including planted split-batch, speculative-inversion, and mutation proofs) and `group_costs.py --self-test` (string and `None` model entries).

## P871: Exclude jobless completed `cancelled` CI push runs from `tests/ci_ratchet.py:_walk`

Verdict: ACCEPT -> R12-OWNER-PROPOSAL-BUILD (built in this branch: `tests/ci_ratchet.py`).
Source: Round-12 local proposals register (`P-R12-CI-RATCHET-JOBLESS-CANCELLED.md`).
Instances:
- Run `51656845335` (push of `3ed50685`, concluded `cancelled` with `total_count: 0`, superseded by `dc1c2124`) turned required check `tests / ci-ratchet` red on `main` (job `160216006818`, run `51808208228`: *"unread 10 consecutive times ... has no completed `tests / *` job"*).
Cost: 1-line predicate update in `tests/ci_ratchet.py:_walk` plus 1 self-test loop entry; 0 s standing cost; L5 count on `tests/ci_ratchet.py` is 1; no `*_budgets.json` hit. Red required check on `main` bypasses the P2 bar.
Binding: `_walk()` returns `None` when `not jobs and r.get("conclusion") in ("startup_failure", "cancelled")`. Null controls: jobless runs concluding `failure`, `success`, or `None` still refuse fail-closed (`tests/ci_ratchet.py --self-test`).

## P872: Waive cancelled GitHub `instrument-self-tests` when exact-head signed ciproxy receipt passed

Verdict: ACCEPT -> already landed in `R12-OWNER-MERGE-METHODS` (`b3f00d856d`, `tools/audit/seat/merge_train.py:1123-1136`).
Source: Round-12 local proposals register (`P-R12-CIPROXY-SELFTEST-CANCELLED.md`).
Instances:
- 3 PRs blocked on 2026-12-28 (`#4975` at `25ceff98af60`, `#4972` at `d8fb904b53e4`, `#4961` at `7473c797ea7e`) after `governance / instrument-self-tests` concluded `cancelled`, costing ~90+ runner min and ~45 m wall without the waiver.
Cost: Already paid in `R12-OWNER-MERGE-METHODS` (`merge_train.py` L5=6, zero additional diff here).
Binding: When `t.introduced()` stops solely on a `cancelled` `instrument-self-tests` job while an exact-head signed `probe/ci-*` stand-in receipt passed and non-gate checks passed, record `selftests-waived-by-ciproxy` and continue; any `failure` conclusion or unsigned/missing stand-in stays fail-closed.

## P873: Match multi-group batch PR membership in tracked roster sync

Verdict: ACCEPT -> already landed in `R12-OWNER-MERGE-METHODS` (`b3f00d856d`, `tools/audit/seat/roster_sync.py:257-333`).
Source: Round-12 local proposals register (`P-R12-ROSTER-BATCH-PRS.md`).
Instances:
- Single snapshot comparison (`e74b9ced5f3`, 195 rows): single-branch matching flagged 7 stale rows; batch-PR matching surfaced 32 stale rows (+25 batch-landed groups across `#4951`, `#4955`, `#4961`, `#4962`, `#4964`, `#4965`, `#4966`, `#4967`, `#4968`, `#4970`, `#4971`, `#4972`, `#4977`).
Cost: Already paid in `R12-OWNER-MERGE-METHODS` (0 extra API calls; zero additional diff here).
Binding: `roster_sync.py:batch_members_of()` and `resolve_batch_groups()` map `## What it holds` rows to roster groups and keep open follow-up PRs ahead of prior merged PRs.

## P874: Require approval and verdict at live head in legacy `admin_merge.sh`

Verdict: REJECT (superseded by `R12-OWNER-MERGE-METHODS`).
Source: Round-12 local proposals register (`P-R12-ADMIN-MERGE-APPROVAL-AT-HEAD.md`).
Instances:
- 1 dry-run mismatch on `#4935` (`d678adf527` vs older approval/verdict at `abdbc16458`), held by orchestrator rule 15.
Cost: Patching a retired tool yields 0% forward gain (<20% bar); `dev/governance/roles/standing-merge.md` retires `agy_cloud_admin_merge.py` / `admin_merge.sh` at Round 13 cutover in favour of `tools/pr/merge_pr.sh` and Three-Route Hybrid (`verify_app_verdict()` / `review_carry`).
Binding: None (no patch to retired admin-merge script).

## P875: Read `heads/main` tip after listing runs in superseded-run canceller

Verdict: REJECT (no tracked code defect).
Source: Round-12 local proposals register (`P-R12-cancel-superseded-race.md`).
Instances:
- 1 misplaced cancel on 2026-12-24 11:13Z (run `51573001971`) caused by an out-of-tree local shell loop reading `git/ref/heads/main` before listing runs.
- Verified at `4ca192859c`: `tools/pr/cancel_superseded.py` (`main_arm()` / `main_plan()`) never reads `git/ref/heads/main`; it derives `newest` directly from the single `workflow_runs` listing (`git grep -n "git/ref" tools/pr/cancel_superseded.py` -> 0 hits).
Cost: Adding code to an already immune tracked tool yields 0% gain.
Binding: None (keep `tools/pr/cancel_superseded.py`'s single-listing design).

## P876: Compare tested tree against merged tree on cloud landing path

Verdict: REJECT (covered by `R12-OWNER-MERGE-METHODS`).
Source: Round-12 local proposals register (`P-R12-batch-tree-check.md`).
Instances:
- Local batch-head tree check overlay built for Round 12 cloud stand-in batches.
- Verified at `4ca192859c`: `tools/audit/seat/merge_train.py:831-854` signs and verifies `hpo-bus ciproxy <pr> <tree>` against the exact commit tree, and `tools/audit/seat/batch_build.py:197-206, 598-603, 724-727` checks `git merge-tree --write-tree` and `diff-tree` against `sha^{tree}`.
Cost: Duplicating tree verification already landed in `R12-OWNER-MERGE-METHODS` adds machinery with 0% net gain.
Binding: None (existing `merge_train.py` + `batch_build.py` tree checks govern).

## P877: Gate local `SessionStart`/`PostCompact` orchestrator hook on `session_id`

Verdict: REJECT (out-of-tree local hook overlay; zero tracked files affected).
Source: Round-12 local proposals register (`P-R12-ORCH-SESSION-HOOK.md`).
Instances:
- Non-orchestrator local sessions triggered the out-of-tree `PostCompact` hook and overwrote local state files.
- Verified at `4ca192859c`: tracked `.claude/hooks/session-start.sh` checks only shallow clone state, `merge.claimnotes.driver`, and branch name; `PostCompact` and orchestrator session markers are out-of-tree harness state.
Cost: Tracking host-local session-id state in the repository adds machinery outside repository scope.
Binding: None.

## P878: Ignore `outcome=locked` passes in local `origin-scan` proof reader

Verdict: REJECT (out-of-tree local overlay; zero tracked files affected).
Source: Round-12 local proposals register (`P-R12-PROOF-LOCKED.md`).
Instances:
- Held row locks recorded `outcome=locked` in local beat logs, momentarily reading `DOWN` until the next pass.
- Verified at `4ca192859c`: `git ls-files '*proofs*'` returns 0 hits.
Cost: Target script is not tracked in the repository.
Binding: None.

## P879: Track class-open review blocks before and after fixer brief sibling-sweep paragraph

Verdict: LOG (measurement owed before any instrument is proposed).
Source: Round-12 local proposals register (`P-R12-CLASS-OPEN-BLOCKS.md`).
Instances:
- 3 review blocks on 2026-12-23 (`#4842` at `24f868b2`, `#4854` at `28028f37`, `#4830` at `e7631e9a`), all authored before the 05:50Z brief addition requiring a sibling-sweep table.
Cost: 0 machinery cost; proposal explicitly requests reading before/after round-end counts before proposing any instrument.
Binding: Record before/after counts in the round-end root-cause review; propose an instrument only if post-paragraph class-open rate remains above bar.

## P880: Investigate intermittent `"no answer is asked again"` mutant survival in `corpus_mirror.py --self-test`

Verdict: LOG (single unestablished flake; below >20% bar).
Source: Round-12 local proposals register (`P-R12-corpus-mirror-intermittent-mutant.md`).
Instances:
- 1 stand-in failure (`4857-07d9785d`, 2026-12-23) that passed `rc=0` twice on immediate reruns; root cause not established.
Cost: Patching `tools/audit/seat/corpus_mirror.py` without a deterministic reproducer risks churn for <1% observed failure rate.
Binding: Reopen with a deterministic reproducer if a second instance occurs.

## P881: Exempt non-required `tests / nightly-status` from blocking Dependabot PRs

Verdict: REJECT (already landed on `main`).
Source: Round-12 local proposals register (`P-R12-dependabot-contract-nightly-status.md`).
Instances:
- Held `#4779`, `#4780`, `#4782`, `#4814` red on 2026-12-20..23 before the fix landed.
- Verified at `4ca192859c`: commit `fe4230e0ba` (*"policy_lint: a Dependabot head answers the owed reds only"*) already landed the exact exemption at `tools/policy/policy_lint.mjs:8111` (`owedReds(red, required, ...)`).
Cost: 0 (already fixed on `main`).
Binding: None.

## P882: Refuse case-colliding refs at mint time and rename existing pairs post-round

Verdict: DEFER (post-round `origin` ref cleanup; workaround active and target script at L5=4).
Source: Round-12 local proposals register (`P-R12-refs-differ-only-in-case.md`).
Instances:
- 1 confirmed stamp failure on 2026-12-23 (`git fetch origin --tags` on case-insensitive macOS checkout due to `design/R12-NZONE-PHYSICS` vs `design/r12-nzone-physics`); workaround `--ref-format=reftable` eliminated recurrence.
Cost: `tools/pr/app_push.sh` has L5=4 changes since `v11.0.0` (a patch triggers L5 retire/simplify/redesign), and renaming existing `origin` ref pairs is explicitly a post-round operation.
Binding: Re-evaluate during post-round `origin` ref cleanup or if a reftable checkout hits a case-collision failure.

## Local Proposals Second Addendum (P883-P902)

Triaged on 2026-12-31 at `9fdad610b6` (`origin/main`) and `49df82287f` (`origin/handoff/audit-r13-roster`). It covers the files of the round-12 local register that P849-P882 did not read. The register lies outside the repository; its files are named here by file name.

Enumeration, run in the register's folder:

- `ls P-R12-*.md | wc -l`: 106.
- `ls proposals/P-R12-*.md | wc -l`: 16. P870-P882 ruled 13; the other three carry a date of 30 December.
- A search by name (`*propos*`, `P-R1*`, `PROP-*`) in the round 12 and round 13 folders found no other proposal file.
- Two names have no file: `P-R12-MAC-ORACLE-XPASS` and `P-R12-NO-LAZY-FETCH`.

That is 122 files and 2 names. By state: duplicate 7, no-file 2, on-main 4, on-main-part 2, open 67, owned 26, ruled 16. Verdicts on the 111 rows without an earlier entry of their own: ACCEPT 4, DEFER 68, LOG 21, REJECT 18. Entries: ACCEPT 2, DEFER 12, LOG 4, REJECT 2. A family's verdict is each member's verdict. The row for every file is in the table that goes with this addendum, held in the orchestrator's local register.

Basis: the files' own figures, not measured again except where an entry says so. Changes since v11.0.0 are counted on main's first parent. Statements about main were checked with `git show` and `git grep` at the commit above; no test was run. The kill criterion was read as not met, as in the first part of this file.

### Summary Table (P883-P902)

| ID | Files | Proposal | Verdict | Route / destination |
|---|---|---|---|---|
| P883 | 5 | Ask git only for what is missing, and keep the shared clone packed and whole | `DEFER` | R13-LOOPS-end |
| P884 | 3 | The lints read each fact once per run | `ACCEPT` | R13-OWNER-CI-TIME (new carry, M) |
| P885 | 1 | Grade the bug-class register on the tree that will be merged | `ACCEPT` | R12-CLASS-CLOSE-GOV (new carry, S) |
| P886 | 2 | The content guard reads one object at a time and has a limit | `LOG` | none |
| P887 | 4 | One answer to which round's roster is current | `DEFER` | R13-ROSTER-derived-done |
| P888 | 7 | The other costs of the relay and tick passes | `DEFER` | R13-LOOPS-end |
| P889 | 13 | Receipts, stand-ins and what a merge accepts | `DEFER` | R13-GATE-one-door and R13-GATE-test-box |
| P890 | 5 | Local loops: start, end, effect | `DEFER` | R13-LOOPS-end |
| P891 | 3 | The plan: progress, forecast, slots | `DEFER` | R13-PLAN-one-date |
| P892 | 6 | Faster checks that need a second measurement | `DEFER` | R13-OWNER-CI-TIME |
| P893 | 9 | Already on main or already ruled | `LOG` | none |
| P894 | 1 | Two pull requests should not write the same line of a measured file | `DEFER` | none |
| P895 | 4 | Shell and process differences on macOS | `LOG` | none |
| P896 | 9 | Use of GitHub's hourly count and queue | `DEFER` | P884 first |
| P897 | 6 | The local board tool | `REJECT` | none |
| P898 | 12 | Cloud seats: waiting, stopping, routing | `DEFER` | none |
| P899 | 12 | One machine or one session only | `REJECT` | none |
| P900 | 4 | Single events | `LOG` | none |
| P901 | 2 | The accept list of the origin scan, and the switched-off merge bot | `DEFER` | none |
| P902 | 1 file, 2 names | Sixteen overlays of the closeout lead, and two names without a file | `DEFER` / `LOG` | R13-LEAD-exam for one item; the rest with their families |

### Rulings (P883-P902)

## P883: Ask git only for what is missing, and keep the shared clone packed and whole

Verdict: DEFER -> R13-LOOPS-end.
Source: `P-R12-RELAY-SKIP-COMMS`, `P-R12-TICK-FETCH-COST`, `P-R12-CLONE-LOOSE-OBJECTS`, `P-R12-FILTER-GUARD`, `P-R12-FETCH-LANE`.
Instances:
- `tools/audit/seat/cloud_relay.sh`, `carry_fold_arm`: 2,222 of 2,612 s of one pass went to fetching step refs one by one; 298 of 300 sampled commits were already here, checked in 12 s. Passes ran 41 to 45 minutes against a limit of 45, and four of the last eight were cut. First pass with the earlier name-pattern skip: 675 s against over 42 minutes.
- Loose refs, about 17,900 beside 62,000 packed: `for-each-ref` 7.7 s before `git pack-refs --all`, 0.22 s after; `rev-list --not --all` 12.5 s before, 1.8 s after. One small fetch: 25 s before, 1.5 s after, together with hidden refs.
- Clones cut by a filter or a depth: 1,425 of main's 33,274 commits hidden once, one shallow commit for an hour on 30 December. `git show origin/main:dev/audit/harnesses/mutation_block_share.py` line 3 still names `--filter=blob:none`; `agy_cloud_dispatch.py:470` still fetches with `--depth=1` into the checkout it is given.
Cost: S, and it should end shorter than it began. `cloud_relay.sh` has had 4 changes since v11.0.0, so this is ruled simplify: the arm stops asking for what it has. No new program: git's own maintenance does the packing.
Binding: Deferred: the measured gain is relay pass time, which is not a `ratchet-budgets.md` measure (CI time, programme completion time, right-first-time, token usage), and no production merge is named as blocked, so neither `proposal-triage.md`'s exemption nor its bar is met. Not LOG, because four of the last eight passes were cut at their limit, so an effect on programme completion time is plausible and can be measured. What changes this: that effect measured over 20 %, a production pull request shown blocked by a cut pass, or an owner directive. If accepted then: (1) The relay asks for a commit only if the object store lacks it; a test counts the fetches of a pass over refs already here and expects none. No name pattern is added. (2) One loop-table row runs git's own maintenance on the shared clone; a left-over lock reads as a fault. `fetch.hideRefs` is left out: one file found no reliable gain, another measured it only together with packing. (3) The filter advice and the depth option go; if `agy_cloud_dispatch.py` has been deleted by then, so has that half.

## P884: The lints read each fact once per run

Verdict: ACCEPT -> R13-OWNER-CI-TIME (new carry, M).
Source: `P-R12-LINT-RED-HISTORY-READS`, `P-R12-CLASS-CHECK-SPEED`, `P-R12-MACHINE-LOAD`.
Instances:
- `tools/policy/policy_lint.mjs` `redHistoryForHead`: 447 calls for 446 commits in one run at `cb41cd00`; two other heads were 409 and 380 ahead. In a sample, 12 of 16 such commits had no runs, and that answer was read again each time. That these runs are the bursts seen in the count is inferred, not observed.
- `symbolElsewhere` (`policy_lint.mjs`) and `symbolInTree` (`brief_lint.mjs`) start one `git grep` per cited symbol: 697 s and 484 processor seconds against 141 s and 71 with kept answers, on a loaded machine.
- `tools/audit/classes/p2_fact_twice.py:92` splits the whole file into lines for every node: 104 s against 10 to 11 s. The first figure was taken under a profiler and is not reproduced.
- `prepr.sh` already keeps the check runs of a finished commit under `prepr-ancestry` (`tools/pr/prepr.sh:1752-1779`, read back for an hour by default), and `policy_lint.mjs` does not read that store: the first part shares a store, it does not build one.
- The third part, measured again without a profiler: the review at `probe/pre-t-review-r13-records-3`, two runs each way, 37.3 and 45.3 s as it is against 23.0 and 25.6 s with the split lines kept, output identical (about 40 %). Four runs each way at `112bd310b5`, with `ast`'s line splitter cached: 41.8 to 68.2 s against 28.4 to 36.8 s, output identical, median about 31 % less. `ast` asks its splitter for a different number of lines for each node, so a cache keyed on the splitter's arguments mostly misses, which may explain the smaller figures. With each file split once and the lines kept, two runs each way: the review at `probe/pre-t-review-r13-records-4` took 9.3 and 9.1 s against 35.7 and 40.0 s as it is (about 76 % less), and a second measurement at `112bd310b5` took 21.8 and 21.2 s against 64.9 and 69.6 s (about 68 % less), output identical in both. All are over the 20 % line; the review's split-once times are at or under the register's 10 to 11 s.
Cost: M. The files' own estimate for the first part is about 40 lines, and one reader is taken out of `prepr.sh`. No new gate. `policy_lint.mjs` has had 7 changes, `prepr.sh` 6 and `p2_fact_twice.py` 5 since v11.0.0: ruled simplify, two readers of one question become one.
Binding: Ground: the owner's directive for `R13-OWNER-CI-TIME` (`dev/programme/RULINGS.md`, 2026-12-31: "Both github, cloud and standin ci in scope"), which skips `proposal-triage.md`'s bar; the entry gives no figure on a `ratchet-budgets.md` measure. One reader of red history for `policy_lint.mjs` and `prepr.sh`, which keeps the answer for a commit whose runs are finished, in the store `prepr.sh` already has; one read of the tracked files answers every symbol; lines are split once per file. Output stays byte for byte the same on a good and a bad body, a red planted on an older commit is still named, and a sparse checkout is one test case. Before building, measure each part twice at one head without a profiler, and drop a part that saves under 20 % of its step.

## P885: Grade the bug-class register on the tree that will be merged

Verdict: ACCEPT -> R12-CLASS-CLOSE-GOV (new carry, S).
Source: `P-R12-BASE-GRADED-REGISTER`.
Instances:
- #4870: job 159102117107 green at the head, job 159106735591 red at `d46b45d3` (`UNRECORDED-BARRIER N-instrument-locator`). One red main, one repair pull request.
- `origin/main:.github/workflows/governance.yml`, step "Check the bug-class register against the rounds in the tree", still runs `fold_ledger.py check` once, after the restore.
- Cause: the job's restore step puts the base's `tests/entities.py` in place, and `fold_ledger.py check` looks under `tests/` for the class name. At #4870's head `d9d013efae` and at its merge `c5f7feb5d6` the check reads `UNRECORDED-BARRIER` with the tree's own file and 0 violations with the base's; `9e8d9ab5f8`, the merge's first parent, reads 0 violations.
Cost: S, seconds a run. Code-owned workflow, so the owner's review is needed. No budget row. `governance.yml` has had 9 changes and `fold_ledger.py` 4 since v11.0.0: ruled simplify, a step moves and nothing is added.
Binding: Countermeasure for a red required check on main, so the 20 % bar does not apply. Run the check before the restore step; do not add a second run beside it. The checker stays the pull request's own copy (#1847). Control: #4870's head `d9d013efae` reads red and `9e8d9ab5f8`, the first parent of its merge `c5f7feb5d6`, green; the head's own first parent `7160106b84` reads red.

## P886: The content guard reads one object at a time and has a limit

Verdict: LOG.
Source: `P-R12-PUSH-GUARD`, `proposals/P-R12-PUSH-GUARD`.
Instances:
- Landed: `tools/audit/seat/content_guard.py` and its pre-push hook, #4899 (`4230235afbe`).
- Open: line 100 still reads every object into one buffer. One push held 11 GB and drove the machine into swap; with the three rules the same push took 3 s and 28 MB. A second reader of the same shape went from 3 GB to 177 MB on a head of 338 commits.
Cost: S. No new file; a stream instead of a buffer. `content_guard.py` has had 3 changes since v11.0.0 (#4899, #4916, #4963): at that count it is ruled retire, simplify, redesign or leave, never a patch.
Binding: Logged: the gain is memory, not a `ratchet-budgets.md` measure, the contract has no looser reading for it, and no production merge is recorded as blocked. What changes this: a push refused or lost to the guard. If ruled again, these are the parts: (1) New is measured against every branch origin has; with none readable, refuse at once. (2) Objects are read one at a time. (3) A memory limit and a time limit, and passing either refuses. Same verdicts on the guard's own made-up trees before and after.

## P887: One answer to which round's roster is current

Verdict: DEFER -> R13-ROSTER-derived-done.
Source: `P-R12-ROUND-AGNOSTIC-ROSTER`, `P-R12-POSTMERGE-ROUND`, `P-R12-ROSTER-SYNC-UNWIRED`, `P-R12-ROSTER-ONE-WRITER-LEASE`.
Instances:
- `tools/audit/seat/roster_lib.py:368` `round_ref` takes the newest round from main only. While round 12's roster was not on main, the roster stood 20 hours stale, one scan took 8 min 23 s, and every merge record from 2026-12-22T20:00Z had no group.
- Round 13's roster is on main now, so the fault is not live. `handoff-wip/r13-derived-done` changes the same file and leaves `round_ref` as it was.
Cost: `roster_lib.py` has had 3 changes since v11.0.0: no patch.
Binding: The cheapest cure is an order of work with no code: the new round's roster lands on main before any instrument reads it. What changes this: a round 14 roster that cannot land first. The group states which of the two holds before it closes.

## P888: The other costs of the relay and tick passes

Verdict: DEFER -> R13-LOOPS-end.
Source: `P-R12-TICK-FETCH-ONCE`, `P-R12-LEDGER-MEMO`, `P-R12-RELAY-SPLIT`, `P-R12-AUDIT-DISPATCH-DETACH`, `P-R12-OPENER-REPORT-ONLY`, `P-R12-SCRATCH-REPACK`, `P-R12-RELAY-CHECKOUT`.
Instances:
- Tick pass 742 s to 146 s on one record, and 439 s to 170 s on another; ledger 673 s to 437 s, 20 s kept; relay pass 19 to 37 minutes to 4 to 5; audit scan 321 s against its limit of 300; opener cut at 240 s in every pass, 40 s with the report alone; unread verdicts 302 s to 20 s (`P-R12-MACHINE-LOAD` part 3).
Cost: Each adds a memo, a lane or a second process. `cloud_relay.sh` has had 4 changes and `orchestrator_tick.py` 3.
Binding: The gains were measured against slow git reads and cannot be added to P883's. P883 is deferred; if it is built, measure one tick pass and one relay pass after it. What is still over 20 % of a pass is then one redesign, not seven patches, and only for a loop the group keeps.

## P889: Receipts, stand-ins and what a merge accepts

Verdict: DEFER -> R13-GATE-one-door and R13-GATE-test-box.
Source: `P-R12-BATCH-RECEIPTS`, `P-R12-GITHUB-CARRY`, `P-R12-TRAIN-CLOUD`, `P-R12-ONE-VERDICT`, `P-R12-STANDIN-REF-NAMING`, `P-R12-STALE-GATES`, `P-R12-NAMED-RED-PROOF`, `P-R12-RAISE-GATE-UNREAD`, `P-R12-MINT-CONFLICT-CONTAINED`, `P-R12-WHOLE-TEST`, `P-R12-SHARD-CLASSIFY`, `P-R12-CLOUD-PREPR-RECEIPTS`, `P-R12-SCOPED-DRY-RUN-RECEIPT`.
Instances:
- Thirteen files describe parts of one question: what stands for a check that GitHub has not finished. The design at `design/r13-gate-three-v3` answers it with one signed record and one reader, and deletes the hand lists, the old receipt names and the train's own stand-in lane.
Cost: None here; the two groups carry the cost.
Binding: Each file is a test case for the two groups: the builder states for each whether the new way makes it impossible. Step 4 of that design is built only if the timed full set takes under 90 minutes. If it is not built, these thirteen are ruled again.

## P890: Local loops: start, end, effect

Verdict: DEFER -> R13-LOOPS-end.
Source: `P-R12-LOOP-REARM`, `P-R12-LOOP-EFFECT`, `P-R12-LOOP-ENV`, `P-R12-NIGHT-WAKE`, `P-R12-WAKE-HOSTED`.
Instances:
- Five files and items e, f, i and n of `P-R12-CLOSEOUT-LEAD-OVERLAYS` name loops that ran on, stopped unseen, or started with another environment. No common time cost is recorded.
Cost: None here.
Binding: The group's rule covers all five. A loop that has none of the three is removed, not repaired.

## P891: The plan: progress, forecast, slots

Verdict: DEFER -> R13-PLAN-one-date.
Source: `P-R12-REPLAN-PROGRESS`, `P-R12-FORECAST-LOG`, `P-R12-COORD-SLOTS`.
Instances:
- `tools/plan/replan.py:645` still counts 0.7 of the full hours for work under way. The group's design shows a list of what is left.
Cost: `replan.py` has had 4 changes since v11.0.0: no patch.
Binding: Ruled again only if the group keeps a date. `P-R12-COORD-SLOTS` needs a measured gain first.

## P892: Faster checks that need a second measurement

Verdict: DEFER -> R13-OWNER-CI-TIME.
Source: `P-R12-PIN-FAST`, `P-R12-PINS-SKIP-GREEN`, `P-R12-MUTATION-AUTOFIX-CANCELLED`, `P-R12-PREPR-SIDE-BY-SIDE`, `P-R12-STRUCTURE-IN-CHECKOUT`, `P-R12-REVIEW-PACKET-RENDER`.
Instances:
- Pins: about 2 minutes a site against 11 to 21. Pre-check side by side: 190 to 122 s, 435 to 308 s and 128 to 145 s, one run each. `structure.py`: 34 s to 129 s in the checkout form, one instance.
Cost: `mutation_table.py` 4, `prepr.sh` 6, `review_packet.py` 6 changes since v11.0.0: no patches.
Binding: The pin files are input to part 5 of the group. For `prepr.sh`, three runs each way at one head settle the sign; counting the new imports once instead of twice (31 to 36 s of 194) is the part that removes work and goes first.

## P893: Already on main or already ruled

Verdict: LOG.
Source: `P-R12-SELFTEST-PR-LIMIT`, `P-R12-MERGE-JOB-TAIL`, `P-R12-WT-SYNC-GONE`, `P-R12-MUTANT-CRASH-COUNTS`, `P-R12-MUTANT-PICKLE`, `P-R12-TOKEN-EFFICIENCY`, `P-R12-CLOSURES-TABLE-PRECHECK`, `P-R12-DARWIN-RECHECK`, `proposals/P-R12-DARWIN-SELFTEST-REDS`.
Instances:
- Each row of that table, held in the orchestrator's local register, names the file and line or the commit.
- `tools/ci/selftest_scope_mutants.sh`: 45 of 57 mutants once failed only by a pickle error (the second file counts 40 of 52 in the same job). The launcher and the control are repaired. `report` still takes any non-zero exit as refused; how many mutants that now concerns is not counted.
Cost: None.
Binding: P855 and P859 stand as ruled. Reopen the mutant entry if a report without a named failed check is seen in a green step.

## P894: Two pull requests should not write the same line of a measured file

Verdict: DEFER.
Source: `P-R12-RATCHET-FILES-PER-PR`.
Instances:
- 24 hours to 2026-12-24T06:20Z, 59 commits on main: 49 times a commit turned a pull request into a conflict, 35 of them in files that have a merge driver (`tests/structure_budgets.json` 23, `tests/closures.json` 9). 19 of 27 forced refreshes were of that kind; 10 of them waited 27.8 hours in all. Part 1 would have avoided all 18 tested refreshes.
- #4849 (`6f2a57ea021`) moved the rules on unsettled rows and changed nothing in how totals are written.
Cost: One more file per pull request and a fold step after the merge. It changes how a budget raise is recorded, which is policy.
Binding: Repeat the count over 24 hours of round 13, where most work lands in batches. If conflicts in driver files alone still force refreshes at over 20 % of the pull requests, part 1 goes to the owner as a policy change; parts 2 and 3 wait for that.

## P895: Shell and process differences on macOS

Verdict: LOG.
Source: `P-R12-BASH32-CASE-PATTERN`, `P-R12-RELAY-DATE-MACOS`, `P-R12-LOOP-CWD-GONE-PID`, `P-R12-LOOP-CWD-SECOND-LOOK`.
Instances:
- `app_approve.sh:536`, `bare_array.py:201`, `cloud_relay.sh:327` and `:1174`, `beat_jobs.py:657` are unchanged on main. No file records time lost.
Cost: None now.
Binding: Blocks no production merge. The next change to one of these files for another reason takes its line along. If the test box takes over the runs, the need shrinks further.

## P896: Use of GitHub's hourly count and queue

Verdict: DEFER -> P884 first.
Source: `P-R12-API-QUOTA`, `P-R12-GH-APP-FALLBACK`, `P-R12-GH-ERROR-BODY`, `P-R12-CHECKS-BUCKET`, `P-R12-PLAN-LIST-CACHE`, `P-R12-PAGE-502`, `P-R12-GH-PRIO`, `P-R12-GATE-SWEEP-CANCELLER`, `P-R12-MAIN-SIDE-RUNS`.
Instances:
- One lint run used 447 calls (P884). The plan page's list of closed pull requests takes 200 to 350 calls an hour, 4 to 7 % of the count. The full source of the use is stated as not known.
Cost: Each would add a cache, a priority or a second way to ask.
Binding: Count the calls of one ordinary day after P884. If the count still runs empty, one shared client with one stored answer per question is designed; until then nothing is added.

## P897: The local board tool

Verdict: REJECT.
Source: `P-R12-BOARD-GAP`, `P-R12-BOARD-LASTING`, `P-R12-BOARD-RENEW`, `P-R12-BOARD-DISPOSAL-LIFETIME`, `P-R12-BOARD-ORCH-ONLY`, `P-R12-BOARD-BUILT-DESIGN`.
Instances:
- Six files and items d and h of `P-R12-CLOSEOUT-LEAD-OVERLAYS` change one local program or the way it is used; items k and l are about local overlays beside it. None is in the repository. Largest measured effects: 230 keys wrongly read as covered; 164 fewer keys back.
Cost: Tracking it would add a program and its self-test.
Binding: Out of tree, as in P877 and P878. A proposal to track the tool itself would be a new one, with a measured gain.

## P898: Cloud seats: waiting, stopping, routing

Verdict: DEFER.
Source: `P-R12-REVIEW-NONCE-WAIT`, `P-R12-SEAT-STOP`, `P-R12-STOP-REACHES-BOX`, `P-R12-BOX-STOPPER`, `P-R12-SEATS-ASLEEP`, `P-R12-Q12-QUEUE`, `P-R12-MODEL-ROUTE`, `P-R12-ORDER-PY-SELF-LOCK`, `P-R12-PUBLISH-GUARD`, `P-R12-GUARDRAIL-PRE-VERDICTS`, `P-R12-DESIGN-VERDICT-FILE-CASE`, `P-R12-CARRY-NOTES-UNREAD`.
Instances:
- Reviewer wait: 13 of 20 waited 30 minutes or more. Stopped seats: 2.5 % of test time. The other files record one to four uses and no time.
Cost: Several concern a queue that is not in the repository.
Binding: What changes this: a tracked queue (R12-CLASS-CLOSE-GOV carry 27), or a second instance with its time. `P-R12-GUARDRAIL-PRE-VERDICTS` is ruled first if the guardrail's figure is to be used for a decision in round 13, since it leaves out the early verdicts.

## P899: One machine or one session only

Verdict: REJECT.
Source: `P-R12-BASH-WRAPPER`, `P-R12-COMPACT-DONE-QUICK`, `P-R12-COMPACT-SEAT-IO`, `P-R12-COMPACT-STAMP-SUBAGENT`, `P-R12-CORPUS-ALWAYS`, `P-R12-DISK-GUARD-RETIRE`, `P-R12-FRUGAL-HOOK-CLOUD`, `P-R12-SEAT-WAIT`, `P-R12-TM-OFF`, `P-R12-OVERLAYS-PARALLEL`, `P-R12-TEST-BRAKE`, `P-R12-TMP-SWEEP`.
Instances:
- Hooks, wrappers, settings and overlays of one machine; none changes a tracked file, except that `beat_jobs_selftest.py:1223` makes a folder it never removes.
Cost: Tracking them would add machinery for one user.
Binding: Out of tree, as in P877 and P878. The left-over folder is one line for whoever next changes that self-test.

## P900: Single events

Verdict: LOG.
Source: `P-R12-APP-APPROVAL-143`, `P-R12-SELFTEST-ISOLATION`, `P-R12-VERDICT-BUS-FLAKE`, `P-R12-MERGE-SCRIPTS-TOOLS`.
Instances:
- One event at #4851 behind two files; one flake; one unmeasured list of scripts.
Cost: None.
Binding: Reopen on a second instance with its time.

## P901: The accept list of the origin scan, and the switched-off merge bot

Verdict: DEFER.
Source: `P-R12-ORIGIN-SCAN-ACCEPT`, `P-R12-MERGE-MAIN-BOT-OFF`.
Instances:
- `.github/workflows/merge-main.yml` was switched off in GitHub on 2026-12-23, to be switched on when the drain ended. GitHub still gave its state as `disabled_manually` on 2026-12-31. `dev/governance/rules/ci-autofix.md` names it as the one bot that may push a resolution.
Cost: A workflow that is described as running and is not misleads its readers.
Binding: Decide one of two: switch it on again, or delete the workflow, its program and the sentence. The recount in P894 shows which, since both concern conflicts that merge drivers can resolve. The acceptance waits for a measured cost.

## P902: The closeout lead's overlays, and two names without a file

Verdict: DEFER -> R13-LEAD-exam (item g); the two names are LOG.
Source: `proposals/P-R12-CLOSEOUT-LEAD-OVERLAYS`, items a to p; one list in a handover of 26 December.
Instances:
- Items j and m are in P883, a and b in P891, e, f, i and n in P890, d, h, k and l in P897, o and p in P899. Item c stopped one push: a single event, LOG as in P900.
- Item g, handing over the lead: board lines stood unanswered from 10:11 to 15:53 UTC on one day.
Cost: none here.
Binding: the group decides whether the handover is one of its questions. A name without a text is not a proposal; whoever holds the text files it again.

### Leads without a proposal file

Not ruled, since no proposal exists: worktree removal that took the tree of an open pull request once; false reds in `strace_files` when a process number is used again; the dead-member census in `tests/structure.py` (the lead said it keys classes by name; `_member_and_field_maps` keys by module, class and member); `stamp.py`, which accepts notes that still hold placeholders. The stray folder that `review_packet.py` writes is already R12-CLASS-CLOSE-GOV carry 13.

### How the files were missed

The first pass (P849-P869) read the repository, the roster and the pull requests, and its search for the register's names in the tree returned nothing, which it could not tell apart from an empty register. The addendum (P870-P882) then read the register's subfolder `proposals/`, ruled the 13 files it held at that time, and stated that this was the register; the 106 files one level up, in the folder itself, were read by neither step. No step had to state the register's path, the command that lists it and the count, so nothing compared 13 rulings with 119 files.
