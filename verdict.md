Fix review: merge e8d95bd0091e1dfac12be607a0abae77deaabf56

bus-nonce: a94a61a92c585e5d2a1c9dedf1837d2e

## Findings

none

## Evidence

- Round 2. The scope is the delta over the reviewed head e2f6bd1978f1869953ae78391a920f1b591d28c4. The head e8d95bd0 matches the PR's live head (REST `pulls/4118`). It merges c960e486 into e2f6bd19. `git diff e2f6bd19 e8d95bd0` touches one file, `heatpump-optimizer-card.js`, with +4/-3, and changes only comment lines (`ev/delta.diff`).
- The previous block is resolved. `/** Everything the draft changes, as service call arguments. */` sits directly above `overrides()` again, and `hotWaterFields()` keeps only its own JSDoc (`ev/delta_region.txt`).
- The reworded field comment holds. `SERVICE_SCHEMA_APPLY_SCHEDULE` (services.py:265) accepts both `dhw_windows` and `dhw_min_temperature`, and `handle_apply_schedule` stores them through `async_update_entry(entry, options=options)` (services.py:1235). The comment now names both calls, as the previous verdict asked.
- No production behaviour changes, so nothing widens the review (fix-review.md step 12). `node --check` on the card passes. `tests/plan_view.py` followed by `node tests/card.mjs` gives `ALL CARD CHECKS PASSED`, with the four `D12 hot-water` rows present (`ev/card_head.log`).
- Vacuous probe at the head against the merge base: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- CI: `merge_train.py classify e8d95bd0... --pr 4118` prints `GREEN e8d95bd0091e1dfac12be607a0abae77deaabf56 pending: none red: none`, rc 0 (`ev/classify.txt`). The packet's `tests / nightly-status` failure is not in the `owed-reds` set (`tests / mutation`, `tests / typing`, `validate / validate-hacs`), so no `## Red checks` answer is owed. The packet's `head-ready` refusal came from GraphQL being unavailable in this session; classify read the checks over REST.
- `git merge-tree --write-tree origin/main e8d95bd0` exits 0 (`ev/merge_tree.txt`).
- The D12 matrix and mutation evidence carry from round 1 unchanged, because the delta touches no executable line.
