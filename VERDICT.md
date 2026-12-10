Fix review: merge 3fe8c9ea7622c5c0e99f890700633fed3d370e2f

bus-nonce: 550dfed7dbdbecb2f9995c283f7f2ac3
pending-ci: gate

## Findings

- Note: figure-unverified: the body's `ALL 617 FEATURE CHECKS (surface) PASSED` (measured at `13ead2cb`) was not re-derived. At the head `3fe8c9ea` the surface suite prints `ALL 640 FEATURE CHECKS (surface) PASSED` (ev/head_surface.txt). Main's merges after `13ead2cb` (`0c10be54`, `e2c6cdc1`) are the likely source of the difference, but I did not measure it. Carry: dismissed: a body figure measured at an earlier head, no tree change owed
- Note: round-four: this is the fourth review round for #4192. fix-review.md says a re-cut is owed from the fourth round. This round returns `merge` with every earlier finding resolved, so no open defect is left for a re-cut to address; the orchestrator decides. Carry: dismissed: merge verdict, no open block to re-cut

## Evidence

- RESULT round: this is round 4 for this PR (a delta round over reviewed head `15636000`). `review_carry.py 15636000 3fe8c9ea` prints `FRESH-REVIEW`, so I reviewed the delta.
- RESULT delta: the branch's own commits since `15636000`:
  - `8c1d5df9`: tests only, `tests/features_surface.py`. It answers the previous block.
  - `10b4e438`: card STRINGS for fi, nb and da, `savings.wood_not_counted`, `savings.wood_estimated` and `savings.wood_note`.
  - `fe565991`: the fi, nb and da translations and card strings for the house-circuit flow meter and the heat-price series.
  - Merges `13ead2cb`, `0c10be54`, `f362b919`, `e2c6cdc1` and `3fe8c9ea`. For each one, the tree equals `git merge-tree --write-tree` of its parents with the repository's merge drivers installed. No merge has a hand resolution (ev/merge_resolutions.txt).
- RESULT previous block resolved: mutation-vacuous at `15636000` (the layout catalog entries in `topology._FI`, `_NB` and `_DA`).
  - I re-ran the previous verdict's own driver, `mut_layout.py`, at the head (ev/mutant_layout.txt).
  - All 15 entries removed: `2 of 640 FEATURE CHECKS (surface) FAILED`. The two failing checks are "each emitter-named layout is named by the answers (192 rows)" and "every language's label, description and requirement is translated".
  - Each language's 5 entries removed alone (FI, NB, DA): each prints `2 of 640 ... FAILED`, naming that language's rows.
  - Unmutated head: `ALL 640 FEATURE CHECKS (surface) PASSED`, with the agreeing-rows null control "agreeing or absent answers keep the catalog byte-identical" ok (ev/head_surface.txt).
- RESULT delta mutants: every mutant below is killed (ev/mutants_delta.txt, ev/mutants_json.txt, ev/mutants_json2.txt). The unmutated head prints `ALL CARD CHECKS PASSED` (ev/head_card.txt).
  - Card line deletions: fi `savings.wood_estimated`, da `savings.wood_not_counted`, fi `savings.wood_note`, fi `series.heat_note`, da `health.input_house_flow_meter_entity` and nb `series.heat_unit`.
    - Each one fails `node tests/card.mjs` on "every card language is key-for-key with en" and its null control.
    - `series.heat_note` also fails "heat price: every language the card carries names both series, the note and the unit".
    - `house_flow_meter_entity` also fails "UX-HEALTH A: the card's da input labels are the options flow's".
  - fi.json `options.error.house_flow_meter_needs_probes` deleted:
    - It survives `tests/config_flow_steps.py` (`ALL 809 checks PASSED`) and `tests/features_surface.py`.
    - It is killed by `tests/entities.py` "fi.json has exactly strings.json's keys [options.error.house_flow_meter_needs_probes]". entities.py is in the file's measured closure (`closure.py select --files`).
    - The a3 FAIL lines in that output are also printed on the unmutated head under this seat's stub environment (ev/head_entities.txt), so they are not attributed to the mutant.
  - The body's own fe565991 mutants (fi.json `house_flow_meter_direct_slab` through D6 claims.py; da `series.heat_unit` through card.mjs) were not re-run; my nb `series.heat_unit` mutant covers the same check.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT merge-tree: `git merge-tree --write-tree origin/main 3fe8c9ea` exits 0 at origin/main `3fe682eb28`. `LEDGER-MERGE: resolved tests/closures.json` comes from the driver (ev/merge_tree.txt).
- RESULT untouched: the three-dot diff from merge base `5b73022563` shows no change to `VERSION`, `manifest.json`, the `RELEASE_NOTES.md` heading, `tests/golden/` or either claim file (ev/untouched.txt). No golden fixture moves, so there is no claim to check.
- RESULT D12: the delta adds translated text for existing axes only: the house-circuit flow meter (optional sensor present/absent), the heat-price series and the wood-cost lines. It adds no new axis or branch. The body's D12 matrix rows (full, no buffer, no DHW, no wood, no mixing valve, one zone, no outdoor probe, minimal, lower radiators, lower underfloor) are unchanged and test-bound to the features_surface checks, which pass at the head.
- RESULT widening: none. The production delta is string tables only (`translations/{fi,nb,da}.json` and the card's STRINGS). It changes no code path of the reviewed functionality.
- RESULT owed reds: `merge_train.py owed-reds` prints the set (ev/owed_reds.txt). The body's `## Red checks` answers the reds at `f362b919` (fast shards, closures UNDER-SCOPED, gate, pr-contract), which `fe565991` repairs. `UNDER-SCOPED` is named, as `ci-autofix.md` requires.
- RESULT CI: `merge_train.py classify 3fe8c9ea --pr 4192` printed `WAIT 3fe8c9ea7622c5c0e99f890700633fed3d370e2f pending: gate red: none` on every run from 20:58 to 21:25 UTC (ev/classify_log.txt).
  - Check runs still pending at 21:27 UTC: `tests / closures`, `tests / coverage`, `tests / fast (3.14, 3/4)`, `tests / fast (3.14, 4/4)` and `tests / replay`.
  - `tests / nightly-status` and an aggregate `gate` run had concluded failure (ev/pending_contexts.txt). nightly-status is outside the owed set. classify reads no introduced red.
  - Returned with `pending-ci:` as the brief directs: the relay refuses the verdict over a red and on a head move.
- RESULT head: the PR head read through the REST API at return is `3fe8c9ea7622c5c0e99f890700633fed3d370e2f`, the head measured.
- Not re-derived: entities.py `ALL 3068 ENTITY CHECKS PASSED` (my local run hit its 220 s timeout), harness_headers 112, the golden `55 of 56` line, and the body's per-entry "15 of 15 red" (I ran the per-language sets and the full set, not each entry alone).
