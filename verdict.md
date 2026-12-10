Fix review: merge 70d74875d22fd1da25b7465f2f8214cbe2ee8385

bus-nonce: 2f4eff7998215421ce4ce7f20dc90283
pending-ci: gate

## Notes

- Note: head-note: the body's `## Head` names f313a3baca67dad8e3411de529f010845e0bdaa6 / 659b70e577335729e00845ab6cc5d20d9af8fbbf, not 70d74875d22fd1da25b7465f2f8214cbe2ee8385; the two later commits are `ci: pin killed mutants` (6607a028, ledger only) and `ci: merge main` (70d74875, a clean merge of cb2072352a). review_packet refused `head-note` on this. Carry: dismissed: paperwork, the orchestrator's body update at merge.
- Note: stale-line-refs: after the main merge the body's coordinator.py line numbers are 10 low (6737/6745/6748/7429-7430 are 6747/6755/6758/7439-7440 at this head), so `vacuous_probe.py` prints 5 rule-C `LINE-REVERT UNMEASURED` lines. I ran all five at this head and each is killed by `tests/features_plan.py` for the reason the fix states (Evidence). Not vacuous. Carry: dismissed: line drift from the main merge, measured killed here.

## Findings

- Follow-up: the base issue texts `comfort_band_contradiction` (sv/de still splice English through `{problem}`) are no longer reached by any producer: `comfort_band.variant_key` returns a variant key whenever a finding exists, and `offending is None` clears. Dead catalogue text, harmless, kept for persisted issues from before the upgrade (ConfigNotices' memory starts empty, so the first cycle after upgrade re-creates the issue under the variant key). Carry: dismissed: unreachable text, no user sees it after the first cycle; removal is a cleanup, not a defect.

## Evidence

- Head measured: 70d74875d22fd1da25b7465f2f8214cbe2ee8385 (= PR head via REST). Merge base cb2072352a6ec1632474f33f0fc38860b1055dea. `git merge-tree --write-tree origin/main <head>` exit 0 (origin/main 2ebc53eb34).
- Roles current: `git diff $(merge-base)...origin/main -- dev/governance/roles/` empty.
- Step 1 mutation proof, re-run at this head, each a `git archive HEAD` copy with the line(s) restored to base text, `PYTHONPATH=tests/hastub python3 tests/features_plan.py` (head: `ALL 181 FEATURE CHECKS (PLAN SEAM) PASSED`):
  - RESULT coordinator.py:6747 (`str(payload)`): rc 1, FAIL "a timeout or a client error ... reaches the latch with its class" (fail/reauth rows become `'str' object has no attribute 'price_suffix'`).
  - RESULT coordinator.py:6755 (ClientError arm, bare f-string): rc 1, same check, client row `AttributeError`.
  - RESULT coordinator.py:6758 (generic arm): rc 1, same check, timeout/other rows `AttributeError`.
  - RESULT coordinator.py:7439-7440 (contradiction repair placeholders+key, as one hunk): rc 1, FAIL "a stored contradiction raises its variant's repair under the one issue id, digits and the count" (got `{'problem': ...}`).
  - RESULT solve_gate.py:197 reverted to `key == "tibber_fetch_failed"`: rc 1, FAIL "every price failure class reads as no prices to Optimize now" (no_homes/network -> solve_failed).
  - Logs: ev/mut_*.tail, ev/mutants.txt.
- Round-note `vacuous_probe.py` at the head: rule A 0, B 0, C 5 (25 line reverts); the 5 C lines are the five above, all killed (ev/vacuous_probe.out).
- Step 3 null control / barrier detects: head `tests/features_surface.py` over base production (cb2072352a `custom_components/`): rc 1, 3 of 640 FAILED: arm 1 `refused ['coordinator.py:11135 update_failed:{error}', 'coordinator.py:2246 solve_worker_fallback:{cause}']`, arm 2 the four sv/de `*_comfort_band_violation` templates, the `{error}`-slot rule on tibber_auth_failed/tibber_fetch_failed/update_failed. Matches the body's Null control (ev/barrier_at_base.tail).
- Catalogue check (own script, the builder's instrument, not the finder's): every `tibber_fetch_failed_<kind>` exception and `price_feed_stale_<kind>` issue exists in strings/en/sv/de for no_token, http_status, no_prices, no_homes, network, entity_empty, entity_no_series, with placeholders `{status}` exactly for http_status and none otherwise; raw keeps `{error}`. `_auth` variants absent, unreachable: AUTH failures only come with verdict `reauth`, which raises `tibber_auth_failed {status}` and passes `covering=False`, so no stale repair. Six comfort variants x two families: placeholder sets identical across all four files and equal to the `numbers` the producers build. store_version `{store,stored,reads}`, store_version_newer `{store}`, pump_write_ignored `{entity,observed,value}` consistent in all four files.
- Callers: `_not_held`, `_surface_version`, `_raise_price_failed`, `_tibber_fetch_failed` have no caller left passing the old str shape (grep at head).
- Step 4/5: claimed_drift.txt and card_claimed_drift.txt unchanged; VERSION, manifest, RELEASE_NOTES.md untouched (three-dot diff empty). No golden fixture in the diff.
- Step 14: structure_budgets.json moves only down (class_excess_loc 17002->16992, max_class_loc 7587->7577) plus recorded_at; no raise. Mutation-ledger diff: 9 new killed_by pins (bot), 3 re-anchored for rewritten lines; each re-anchor's mutant text is the rewritten line.
- Step 6 / D12: the body's matrix covers the reachable axes (price source Tibber/entity, auth, covered/uncovered, pump space setpoint present/absent, weekday/weekend/holiday comfort pairs, store, worker); other D12 axes read no code here. Enumeration rule for #3798 sites (`grep translation_placeholders|placeholders=` at base) dispositioned: the in-scope ones closed, `supply_hold {mode}` and `button {reason}` carried to R11-SEAM-REASON-TEXT-SPLICE.
- Step 10 carry: the supply_hold `ModeCapability.label` carry is in R11-SEAM-REASON-TEXT-SPLICE's brief on origin/handoff/audit-r11-roster at 46e293999c (`dev/programme/rosters/wave-r11-groups.json`, "From r11-d12-cause-language-policy, body item 707f90bc"), with its null control.
- Step 16: no new refusal on an actuator write; `_not_held` keeps its retry, only its placeholders change.
- Step 11 checks at head: non-success `tests / replay` and `tests / nightly-status` (failure), neither in `merge_train.py owed-reds`; no owed red. The body answers the earlier-head `tests / mutation` red (ci-autofix pin, now landed as 6607a028).
- CI: `merge_train.py classify 70d74875d22fd1da25b7465f2f8214cbe2ee8385 --pr 4222` polled 17:44-18:14 UTC, every run `WAIT 70d74875d22fd1da25b7465f2f8214cbe2ee8385 pending: gate red: none`; still in progress at return: tests / coverage, tests / mutation. Returned with `pending-ci` per the brief. Round 1 (no prior reviewed head).
