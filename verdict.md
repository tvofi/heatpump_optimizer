Fix review: merge 740d740f2e384ce33f8842d49032585b9dda1578

bus-nonce: 5dfb606dd5c92d52554d75b0e32555ed
pending-ci: gate, governance / instrument-self-tests, tests / closures, tests / coverage, tests / coverage-ratchet, tests / fast (3.14), tests / mutation, pr-contract / pr-contract

Round 2 (delta over the reviewed head 00402c88114db946375f1022f359b6ee18fcfa2c, whose verdict was `blocked 00402c88 class-open: axis d12 unenumerated (e.g. humidity forecast present with a learned defrost derate)`).

## Findings

- None this PR does not settle. The previous block (`humidity_none` survived) and the previous finding (`price_rounded_view` survived) are both resolved at this head: each is now killed by `tests/features_plan.py`. Carry: dismissed: resolved in this diff

## Evidence

- Head: `740d740f2e384ce33f8842d49032585b9dda1578` (github-actions "ci: merge main" over `7c488dde85`, which merges the fixer's `581f190a72`). The PR head read over REST at verdict time is still 740d740f. The body names 7c488dde as its head; 740d740f adds only an automatic main merge on top, and that merge touches none of the PR's production code (see below). `git merge-tree --write-tree origin/main <head>` rc 0, no conflict (`ev/merge_tree.txt`).
- Scope: delta. The fixer's own delta, `git diff 00402c88 7c488dde`, is `tests/features_plan.py` (+183/-1) and `tests/closures.json` (+1). No production line moves. The main merge 7c488dde..740d740f brings custom_components changes in services.py, services.yaml, strings.json, topology.py, translations and the card. The PR's production files are coordinator.py, heat_price.py, optimizer.py, payload.py and the card. The only shared file is the card, and there the two hunk sets cover disjoint functions: main's change placeLabel/edgeLabel/health*/setupSvgHtml/PLACE_LABELS, the PR's change SERIES_DEFS/PlanSource/seriesPath/Legend/editor, and main's hunks never mention heat_price or COP. So the scope does not widen.
- Role diff `git diff $(merge-base)...origin/main -- dev/governance/roles/`: empty. VERSION, manifest version and RELEASE_NOTES heading: untouched (three-dot diff empty).
- vacuous_probe (proto/vacuous-probe) at the head with the live body: `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0 (2 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- Reviewer mutants, `tools/audit/seat/mutant_run.py --spec ev/py_mutants.json --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_plan.py'` (copy-tree, timeout 536 s): `SURVIVED NULL`, then 4 of 4 KILLED (`ev/py_mut.log`):
  - `humidity_none` (optimizer.py `_build_result`: the space_cops humidity list becomes `[None] * h.n_steps`). This is the previous block's survivor.
  - `price_rounded_view` (coordinator.py `_build_plan_views`: `heat_prices(result.prices, ...)` becomes `heat_prices(prices, ...)`). This is the previous finding's survivor.
  - `space_cops_hum_none` (heat_price.py `space_cops` passes `humidity=None`).
  - `dhw_cops_hum_none` (heat_price.py `dhw_cops` passes `None` humidity to `_dhw_cop_profile`).
  The last two are the matrix rows' own perturbations, so the humidity rows move under their perturbation and are not void.
- D12 matrix (step 6). The new block enumerates by a rule rather than a list: every axis of `dev/audit/config/supported_installs.json` whose `present` config moves a `ThermalParameters.from_config` field, 2^k installs, crossed with COP source x derate x humidity. A census check asserts that every other axis, control level and invariant moves no field. The previous verdict's missing row, "humidity forecast with a learned defrost derate", is now a solve-level case. Its null-control check (the same forecast with `defrost_derate=None` equals the nameplate law) is present. The `map, defrost declared` exclusion in `_hpx_reads_derate` matches the law: a map that declares defrost takes no further derate. Reviewer-built mutants above are mine, not the finder's (no finder harness is named in the packet).
- `tests/closures.json` +1 line (`dev/audit/config/supported_installs.json` in features_plan.py's closure). This is earned: the added block reads that file (`_hpx_reg = json.loads(...)`).
- `tests/structure.py` at the head: STRUCTURE RATCHET PASSED (`ev/structure.txt`). Claim files: the fixer's delta moves no golden or claim file. The previous round's `env_drift.py --all` / `card_drift.mjs` result stands, since no production delta from the fixer lies between the two heads.
- CI (`ev/check_runs.txt`, `ev/classify_poll.log`). `merge_train.py classify 740d740f --pr 4201` read WAIT (`pending: gate red: none`) from 22:03 to 22:08 UTC. It then read rc 2 (unreadable) at 22:11 and again at 22:17: `REFUSE selftests: the head's governance / instrument-self-tests job 148695864973 concluded cancelled`. The head's PR run 48412614217 (attempt 2) ended `cancelled`, and its required jobs listed on the `pending-ci:` line above concluded cancelled, not failure. No owed red is read at this head: `tests / nightly-status` is the only failure, and it is outside `merge_train.py owed-reds`. CI must re-run at this head before the relay posts. This seat re-ran no CI.
- `review_packet.py` refused head-ready because its live-head read uses GraphQL, which this seat cannot reach (`ev/review-packet.md`).
