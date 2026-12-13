Fix review: merge 2711397ffed89d6dc3d406a525fc0f7bafe71daf

bus-nonce: a472f41be4c09f3b547e907267115ba1
pending-ci: governance / instrument-self-tests, tests / arch-instrument, tests / closures, tests / coverage, tests / mutation

Round 4 of the reviewer seat on #4240. It is a resolution-delta review over the reviewed head e4523fb01ef11c4fa62e828865f0caa83367abb3, which held `Fix review: merge` (probe/rev-4240-05223ee8). Scope (fix-review.md step 12): `git diff e4523fb0 2711397f`, restricted to what is not main's. This round reviews only a main-merge resolution. It is not a re-cut of the fix, so the step-12 "from the fourth, a re-cut is owed" clause is read against the fixer's passes, not against this delta.

## Delta

- The head 2711397f has parents e4523fb0 and a9679598. a9679598 has parents e4523fb0 and origin/main f5c94d30, which is also the new merge base and origin/main's tip (ev/merge_tree.txt).
- `review_carry.py e4523fb0 2711397f` reads `FRESH-REVIEW`. Its reason: a9679598 resolves `tests/golden/claimed_drift.txt` to something other than the union of its parents or the driver's output (ev/review_carry.txt).
- The PR's own three-dot diff at the old head (on 9352f485) and at the new head (on f5c94d30) differ in exactly two files (ev/own_delta.diff):
  - `tests/golden/claimed_drift.txt`: the branch's R11-D0-SOLVER-BASINS-P2 block (away_setback, mild_windy_rain) is byte-identical. It now sits under main's v10.4.4 reason block, and the own diff also deletes main's `config_flow` claim line (Findings, first note).
  - `tests/structure_budgets.json`: the same two lowers as at e4523fb0, re-based onto main's new values: `class_excess_loc` 16825 -> 16803 (-22, was 16828 -> 16806) and `module_excess_loc` 21533 -> 21531 (-2, was 21561 -> 21559). `recorded_at` is unchanged.
- Every other path, `tests/closures.json` and `tests/stress_budgets.json` included, has a byte-identical own diff at both heads.
- No production line of this PR moved. `custom_components/` in the own diff is `optimizer.py` alone, as before. Main's production delta 9352f485..f5c94d30 (15 files: config_flow, settings_index, off_restore, pump_arbiter, `__init__`, diagnostics, translations) does not touch `optimizer.py`, and `optimizer.py` imports none of those modules. `env_drift --all` shows every fixture except the two claimed scenarios byte-identical to f5c94d30. So no production delta puts reviewed code at a non-obvious risk, and the scope is not widened.

## Prior findings

- Note merge-claim-refused (e4523fb0): resolved. a9679598 hand-resolves the claim file, `git merge-tree --write-tree origin/main 2711397f` exits 0, and origin/main is f5c94d30 (ev/merge_tree.txt).
- Note body-figure (payment 6 `guess035`, narrow_band +0.622200): it was paperwork, and nothing in this delta touches it. It stands, dismissed as before.
- The raise check below stands unchanged. `tests/stress_budgets.json` and the solver code have byte-identical own diffs, and `archscore --diff f5c94d30` at this head reads `Architecture score: dS +0.0000 NULL` (ev/archscore.txt).

## Raise check

Restated from the verdict at e4523fb0 (probe/rev-4240-05223ee8). The rows and payments are unchanged because the own diff of `tests/stress_budgets.json`, `tests/stress.py`, `tests/replay.py`, `tests/optimality.py` and `optimizer.py` is byte-identical at both heads. The drop scans and kernel runs cited are that verdict's evidence, not re-run in this round.

`archscore` reads `Architecture score: dS +0.0000 NULL` (`score.py --diff 9352f485a7` at e4523fb0; re-read at this head against f5c94d30 as `dS +0.0000 NULL`, ev/archscore.txt), which matches the body's Z6. Each raise prices solver CPU per start of `_dhw_space_starts`, not code shape. `_unique_starts` already drops byte-identical starts. No move, share or refactor changes the start count, so payment 8 (code moves) fails for every row below.

Single-zone rows. The sixth start is the thermostat 0.20x seed. Payment 5 (gate20) is red on four kernels, on `away-setback` (above). Payment 6 (gate one of main's five starts off on one zone instead) I re-ran on Haswell with the committed `r11_dhw_start_drop_scan.py` (prior verdict ev/start_drop_scan_1z_haswell.txt at e4523fb0). Each variant ships a worse plan:
- `guess`: golden precip_snow +0.008314.
- `bang`: capacity_tariff +0.071301.
- `half`: race cell flat-48h 166.536939 -> 166.844279, plus capacity_tariff_15min, dhw_cold_tank and shoulder.
- `guess035`: horizon_48h +0.071412 and narrow_band +0.622200.
- `off`: combi cell, direct_flow_carnot +0.151481, flat_prices +0.184535, fuse_guard +0.040719 and start_below_band.

Each matches the body's figure to the digit. I hunted one more payment: truncated-descent screening on one zone. It still pays a partial descent per start. Payment 1 measured that it misses the two-zone basins, and it adds a solver stage rather than improving the code, so it is not a payment.
- Raise flat/1z/dhw.ratio: no-payment-exists (payments 5, 6, 8 failed as above; dS 0)
- Raise heavy_old/shoulder.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise heavy_old/winter.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise light_new/shoulder.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise light_new/winter.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise shoulder/1z/dhw.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise summer/1z/dhw.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise summer/1z/dhw/fuse-cap.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise summer_negative/1z/dhw.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise typical_slab/shoulder.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise typical_slab/winter.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise winter/1z/dhw.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise winter_extreme/1z/dhw.ratio: no-payment-exists (payments 5, 6, 8; dS 0)
- Raise winter_mild/1z/dhw.ratio: no-payment-exists (payments 5, 6, 8; dS 0)

Two-zone rows. The sixth and seventh starts are the thermostat 0.35x and 0.20x seeds. Payment 7 (gate each of the seven starts off on two zones) I re-ran on Haswell (prior verdict ev/start_drop_scan_2z_haswell.txt at e4523fb0): every variant ships a worse plan or turns the race red. `guess`: golden wood_coil +0.019561. `bang`: cells flat 108.632169 -> 108.877598 and priced-stops 88.607258 -> 88.964486. `half`: `1 of 96 OPTIMALITY CHECKS FAILED` (the body's #921 stop-rule check). `guess035`: cell wood-coil-unsensed +0.055895 and golden everything_on +0.378979. `off`: cell wood-coil 102.858791 -> 103.291312. `ref035`: `2 of 96 ... FAILED`, winter_typical +0.758088. `ref020`: `1 of 96 ... FAILED`, winter_moderate 106.856303 -> 107.087218, and tariff_plus_two_zone +0.117447. Payments 1 (truncated screening) and 2 (iterated polish) are the body's P1/P2, not re-run here. The 2z drop scan already shows that no start of the seven is free, so no screening that keeps fewer full descents keeps the plans.
- Raise flat/2z/dhw.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise shoulder/2z/dhw.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise shoulder/cycle.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise shoulder/pv.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise shoulder/pv+cycle.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise shoulder/tariff.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise shoulder/tariff+cycle.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise shoulder/tariff+pv.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise shoulder/tariff+pv+cycle.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise summer/2z/dhw.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise summer/2z/dhw/pin-off.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise summer_negative/2z/dhw.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter/2z/dhw.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter/cycle.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter/pv.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter/pv+cycle.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter/tariff.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter/tariff+cycle.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter/tariff+pv.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter/tariff+pv+cycle.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter_extreme/2z/dhw.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)
- Raise winter_mild/2z/dhw.ratio: no-payment-exists (payments 1, 2, 7, 8; dS 0)

These are outside `stress_budgets.json` and are not budget-file raises, but each derives from the rows above:
- Raise tests/stress.py SOLVE_BUDGET_RATIO 244.07->352.15 and SWEEP_BUDGET_RATIO 52.44->68.54: no-payment-exists. Both re-scale with the dearest scenario (shoulder/tariff+pv+cycle, two-zone) and the whole sweep, so payment 7 governs. The factors are the body's S1-S3 and were not re-derived here.
- Raise tests/replay.py owner cpu_ratio 802.1454->1064.6876 and tests.yml replay timeout-minutes 79->104: no-payment-exists. The owner install is two-zone DHW, so payment 7 governs. CI's replay at this head reads owner `cpu_ratio 844.1903`, inside 1064.6876. The factor 1.3273 is this box's (body), and the budget was not re-derived here.

## Findings

- Note: claim-hand-resolution: a9679598 drops main's `config_flow` claim line (R11-OUTSIDE-SETTINGS-FIND, #4244), so this PR's three-dot diff deletes a claim line it did not write. The driver's own per-scenario rule keeps it: `config_flow` was added by main only, and the branch was silent on it. The driver refused here only because the two sides carried different `claims-for:` stamps (ev/driver_decision.txt: `merge_claim_file` returns None). Measured effect: none on any gate. Main's lines are inert until the stamp (claim-files.md). `env_drift.py --claims-only f5c94d30` prints `claims hygiene: ... ok`, and `env_drift.py --all f5c94d30` prints `ok config_flow is byte-identical`, `NO UNCLAIMED DRIFT` and `NO STALE FIXTURE` (ev/claims_only.txt, ev/env_drift_all.txt). The stamp's "claims" rule reads `--claims-only HEAD^1`, which an absent inert line cannot fail. So this is a claim-file line, not code, test or harness behaviour, and it does not block. Carry: dismissed: inert main line that stamp.py deletes at the next stamp; no gate reads it
- Note: body-stale: the `## Head` paragraph says "any resolution inside the code head is described below", but the body does not describe a9679598's hand resolution of `tests/golden/claimed_drift.txt` (the kept 10.4.4 header, the re-placed branch block, the dropped `config_flow` line). Only the commit subject states it. Carry: dismissed: paperwork; the commit message a9679598 records the resolution
- Note: body-figure: payment 6's `guess035` bullet names horizon_48h +0.071412 only, and the scan also moves narrow_band +0.622200 (restated from e4523fb0). Carry: dismissed: strengthens the stated failure, no change owed

## Evidence

- RESULT head: ev/HEAD.txt = 2711397ffed89d6dc3d406a525fc0f7bafe71daf, the PR's live head read through the REST pulls API (`mergeable_state: blocked`, awaiting review). The body's `## Head` names it. `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the role contract is current.
- RESULT merge: `git merge-tree --write-tree origin/main 2711397f` rc 0, origin/main f5c94d30 (ev/merge_tree.txt).
- RESULT version: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are absent from the three-dot diff against f5c94d30.
- RESULT claims vs drift: `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/env_drift.py --all f5c94d30` exits 0 with `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56 committed fixture(s)`. Its only moved fixtures are `CLAIMED away_setback: 425 leaves moved` and `CLAIMED mild_windy_rain: 421 leaves moved`, so every moved fixture is claimed and every claim moved (ev/env_drift_all.txt). `--claims-only f5c94d30` prints `claims hygiene ... ok` (ev/claims_only.txt). This seat's box ran it on its pinned Haswell kernel.
- RESULT claim objective figures (90.746806 -> 90.494591, 29.904430 -> 29.900871): carried, not re-derived. Both fixtures are byte-identical between e4523fb0 and this head, and between the old base 9352f485 and the new base f5c94d30 (ev/claim_fixtures_carry.txt). So the figures the prior round accepted describe this head against this base unchanged.
- RESULT structure: `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED` at the head (ev/structure.txt). The own-diff lowers (-22, -2) equal those at e4523fb0.
- RESULT archscore: `score.py --diff f5c94d30` prints `Architecture score: dS +0.0000 NULL` (ev/archscore.txt).
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` against f5c94d30 (ev/vacuous_probe.txt). The mutation proof and the four-kernel race runs are the prior verdict's; the solver diff is byte-identical, so none was re-run.
- RESULT D12: unchanged from e4523fb0 because the production own diff is identical. The matrix and null control are as recorded in that verdict.
- RESULT CI (ev/classify_poll.log, ev/classify_last.txt, ev/checks.txt): I polled `merge_train.py classify 2711397f --pr 4240` from 06:34 to 07:05 UTC. Every read was rc 3 `WAIT ... pending: gate red: none`, so the verdict carries `pending-ci:` with the five check runs still in progress at 07:05.
- The completed reds at 07:05, against the owed-reds set (ev/owed_reds.txt):
  - `budget-raise-gate`: the raise's owner approval, which follows this verdict, as at e4523fb0.
  - `gate` (job 150965900942): it exited early with `FAIL run(s) [49076453254] at this head are still being judged; their gate decides` (ev/gate_job_150965900942_tail.txt). That is a not-yet-concluded aggregate, not a verdict on the tree, and classify reads it as no gate red.
  - `tests / replay`: not in the owed-reds set, so it is neither answered nor a block, as at e4523fb0.
- The relay posts this verdict only once classify is GREEN or APPROVAL-OWED at this head.
