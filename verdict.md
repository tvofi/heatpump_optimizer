Fix review: merge a91a9fd0e25ac68715072be1495e76d569354e33

bus-nonce: 533e086054d3970f665c19212cd9189c
pending-ci: gate

First review round of this PR; full scope. The diff changes five blueprints, one docs example, two test scripts, their closure entry and the delivery row. No file under `custom_components/` moves.

## Findings

- Residual: with both `notify_on_manual_plan.yaml` and the docs example reverted together (M2), `tests/manual_plan.py` passes where jinja2 is absent, which is CI's fast lane (`ALL 161 manual plan checks PASSED`); with jinja2 it fails 1 of 162. The body discloses it. Carry: dismissed: the render check kills it wherever jinja2 is installed, reverting either file alone fails without jinja2, and tests/wood_advisor.py already has the same unrendered arm
- Residual: "once per override" does not hold when the plan sensor goes unavailable and returns, or Home Assistant restarts, while an override is active: the old state has no `manual_override`, so the same override notifies again. Carry: dismissed: the base blueprint does the same, the repeat text is identical, and persistent notifications are not kept over a restart, so the repeat restores the lost one
- Residual: an override replaced by one with the same explicit `expires_at` but other slots is silent. The body discloses it. Carry: dismissed: the message states only the expiry, so a second one would say nothing new

## Evidence

Harnesses are the finder's, from `r12pre/find/D17-k3` and `r12pre/find/D4-k2`; all five sha1 sums match the body. Base is the merge base `7aaeca63f4`, not the body's older `8178ae9f36`.

| harness | base | head |
|---|---|---|
| `bp_manualspam.py` | cold 8, mild 1 | cold 1, mild 1 |
| `bp_stalenull.py` | old 1, ahead 0 | old 1, ahead 1 |
| `bp_woodnote.py` | not counted 0, estimated 1, no wood 0 | stops on its own `guard text moved` assertion |
| `bp_woodnote_companion.py` (that assertion removed, rebuilt here) | 0, 1, 0 | 1, 1, 0 |
| `C/blueprints.py` | stops: `const.PLATFORMS` is gone from main | same |
| `blueprints_companion.py` (reads `PLATFORM_LIST` instead, built here) | unfiltered 4 | unfiltered 0 |
| `bp_refs.py` | checked 37, unresolved 0 | checked 33, unresolved 0 |

- Null controls hold at both ends: mild house 1 and 1, priced wood 1 and 1, no wood 0 and 0, 8 h old sensor 1 and 1.
- Mutants M1 to M4, `tests/manual_plan.py` with jinja2: 2, 1, 1 and 2 of 162 fail. Without jinja2: 1, 0, 1 and 1 of 161 fail. These equal the body's figures.
- Mutants M5 to M9, blueprint span of `tests/entities.py`: 2 of 1215 fail with jinja2 and 1 of 1213 without, each.
- Mutants M10 to M13 (one filter dropped each) and M14 (mine: wrong `domain` in the EV blueprint): 1 of 1213 fails, each. M15 (the census line put back to `const.PLATFORMS`) exits 1 with the `AttributeError` the body names.
- Unmutated span: `ALL 1215 ENTITY CHECKS PASSED` with jinja2, `ALL 1213` without. `ev/slice.py`, built here, runs the span with its needs. I did not run the whole of `tests/entities.py`; CI does.
- Merged tree with main `a1e6856484`: `git merge-tree` exits 0 with tree `f581b84497`. On it the span passes 1215, `tests/manual_plan.py` exits 0, and the finder readings equal the head's.
- Cheap checks at the head, all exit 0: `structure.py`, `env_drift.py --claims-only origin/main`, `wood_advisor.py` (39 passed), `md_tables.mjs`, `doc_claims.py`.
- `VERSION`, `RELEASE_NOTES.md`, the manifest and the golden and claim files are untouched. The two new closure entries are the two files the new test reads; the `tests/entities.py` closure already lists all five blueprints.
- Class enumeration re-run: attribute triggers, wood-saving guards, `round(` and `as_timestamp(` uses, and entity selectors. Every site is in the diff or dispositioned in the body. Read, not driven: `plan_stale` is true only with a non-null age (one source), `at` is always set by the schedule producer, `max_age_minutes` is non-null on both stale branches, and a frozen month's `total_sek` is always a float. I did not trace the producer of each `cheaper_windows` entry's `start` and `end`; that blueprint's templates are unchanged here.
- Configurations covered: wood with and without price and sensors, no wood, cold and mild house, future, old, zero and non-numeric age. `ev/attack-conditions.log` drives seven state transitions through the two conditions.
- The red the body answers (`tests / fast (3.14, 2/4)` at `b49ec7e46e`) has a cause and a detector recorded.
- Note: stale-figure: the body's `C/blueprints.py` figures were taken before main removed `const.PLATFORMS`; that harness no longer runs unmodified at this head. The companion reproduces them.
- The review packet's `head-ready` refusal is this environment's GraphQL block, not a signal about the PR.
- CI: `merge_train.py classify` printed `WAIT a91a9fd0e25ac68715072be1495e76d569354e33 pending: gate red: none` on every poll from 04:30Z to 05:00Z. Still queued and never started: the four `fast` shards, `browser`, `closures`, `coverage`, `typing` and `arch-instrument`. The completed runs, `mutation` and `arch-score` included, are green or skipped; `mutation` draws no mutant from a YAML and Markdown diff.
