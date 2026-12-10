Fix review: merge f313a3baca67dad8e3411de529f010845e0bdaa6

bus-nonce: 46c687f385e3a40ab397d866c2647978
pending-ci: gate

Round 1 (first review of #4222; scope full). Reviewed at f313a3baca67dad8e3411de529f010845e0bdaa6, base 6ece58f66ebfe19fca2fc3d76ff3616821c59c79 (merge base with origin/main). The PR's live head read back by REST equals the reviewed head.

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main f313a3ba` rc 0, no conflict (ev/merge-tree.out).
- RESULT roles current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` prints nothing.
- RESULT step 5: VERSION, manifest.json, RELEASE_NOTES.md and tests/golden untouched in the three-dot diff; neither claim file in the diff.
- RESULT mutation proof (step 1 and the round note's vacuous probe): `vacuous_probe.py` at the head printed rule A 0, B 0, C 5 (ev/vp.out). The five C lines are coordinator.py:6742, 6750, 6753, 7434, 7435, the same reverts the body records as 6737/6745/6748/7429/7430 at its measured head a015390e; the main merge into f313a3ba shifted coordinator.py by 5 lines. I ran all five at this head with `mutant_run.py --spec m5.json --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_plan.py'`: KILLED x5, null edit SURVIVED (ev/m5.out, ev/m5.json). So no line is mutation-vacuous; the stale numbers are a paperwork note below.
- RESULT test baseline: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` at the head rc 0 (ev/features_plan_head.tail); `tests/features_surface.py` at the head: ALL 639 FEATURE CHECKS (surface) PASSED (ev/surface_head.log).
- RESULT null control (fix reverted, tests kept): the head's tests over base production (custom_components from 6ece58f6): `3 of 639 FEATURE CHECKS (surface) FAILED`: barrier arm 1 `refused ['coordinator.py:11130 update_failed:{error}', 'coordinator.py:2241 solve_worker_fallback:{cause}']`, arm 2 the four sv/de comfort_band_violation templates, and the `{error}`-slot rule (ev/surface_head-tests_base-prod.log). Matches the body's Null control (its line numbers predate the main merge).
- RESULT translations (my own instrument, ev/translation_keys.py, builder: this reviewer): every key the code now raises (tibber_fetch_failed_<7 classes> and raw, price_feed_stale_<7 classes> and raw, tibber_auth_failed, comfort_band_<6 variants>, comfort_band_contradiction_<6 variants>, store_version, store_version_newer, pump_write_ignored, update_failed) exists in strings.json, en, sv and de, and each template's placeholders equal exactly the set the code passes (no missing, no extra, no unused) (ev/translation_keys.out).
- RESULT structure: `python3 tests/structure.py` at the head: STRUCTURE RATCHET PASSED. `tests/env_drift.py --all` did not finish within 200 s here; no golden, claim file or solver file is in the diff, and the golden lanes are cited from CI.
- RESULT readers of renamed keys: the only reader of an exception's translation_key, solve_gate.async_optimize_now, moved to the prefix and is pinned (solve_gate.py:197 PROOF in the body); no other reader under custom_components/ or the card of tibber_fetch_failed, price_feed_stale, store_version, pump_write_ignored or the comfort keys (the card's `e.translation_key ===` compares entity registry entries).
- RESULT pull_prices: every failure return is a PriceFailure (lines 931 and 963 return the parse functions' result, whose failure returns are all PriceFailure at the head), so `_tibber_fetch_failed`'s `.price_suffix` cannot meet a bare str.
- RESULT D12 (round note, step 6): the reached axes are the price source (Tibber, entity) with auth, the pump write's control surface, and the weekend and holiday comfort pairs; the body's matrix enumerates each with a test and the unreached axes are not read by any changed path. No row missing.
- RESULT class (step 6): the body's enumeration rules (PriceFailure constructor sites; the `translation_placeholders`/`placeholders=` grep) and the mechanical barrier arm 1 over every package module agree; the residue (supply_hold `{mode}`) is carried. Forward-carry checked in the tree: origin/handoff/audit-r11-roster dev/programme/rosters/wave-r11-groups.json:17091 holds the supply_hold `{mode}` carry for R11-SEAM-REASON-TEXT-SPLICE with its null control.
- RESULT CI (step 11): `merge_train.py classify f313a3ba --pr 4222` printed `WAIT f313a3baca67dad8e3411de529f010845e0bdaa6 pending: gate red: none` (rc 3) on every poll from 09:39 to 10:09 UTC (ev/classify.log); every required check was queued, none completed (ev/check-runs.txt). Hence `pending-ci:` above. The body predicts `tests / mutation` red for unpinned sites and answers it under `## Red checks`.
- RESULT review_packet refused head-ready only because its classify sub-read used GraphQL (HTTP 403 from this session); classify run directly reads fine.

## Notes

- Note: body-figure: the body's Mutation proof and Null control line numbers for coordinator.py are from a015390e and are 5 lower than at f313a3ba after the main merge; re-measured here at the head, all killed. Carry: dismissed: paperwork; re-measured at the head in this verdict
- Note: dead-catalogue: the issue entry `comfort_band_contradiction` in strings.json and en/sv/de still holds the old `{problem}` splice, but no code path raises it any more (ConfigNotices.report receives a variant key whenever a finding exists, and clears otherwise), so no user sees it. Carry: dismissed: unreachable text, no runtime effect; removing it is cleanup, not a defect

## Findings

none
