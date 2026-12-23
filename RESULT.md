head=992ff1e9958a625f045f6835ab503929c556854d
target=HEAD
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=a97340ec49f3b8d24b37ef92f48b17df449fef31
run.sh rc=0 MODE: SCOPED -- 7 script(s) run, 37 scoped out.
selftests rc=0 MODE: FULL, all 134 steps selftest_scope.py selected, plus launch and unread
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
closure-check rc=1
VERDICT: FAIL

## The failure

`tests/closure.py check` over all 45 recordings: UNDER-SCOPED. tests/entities.py really reads 4 files its entry in tests/closures.json does not list, all four added by this PR:

- tools/audit/classes/n_order_coupling.py
- tools/audit/classes/n_record_before_send.py
- tools/audit/classes/n_restore_race.py
- tools/audit/classes/n_unbudgeted_background.py

Two recordings of entities.py (a worktree and a plain clone, both at the merged tree, both with a settled git index) name the same 4 files. The other 44 scripts have no refusal, only over-scoped notes, which are safe. Every recording exited 0.

Repair: add these 4 paths to the tests/entities.py entry (`./tests/derive_closures.sh --single tests/entities.py` on Linux). This seat changed nothing.

## Who measured what

- Measured here, on the merged tree: run.sh, self-tests, structure, policy_lint, brief_lint, no-copies, closures recording and check.
- GitHub, at this head: tests / closures was cancelled at its 100 minute cap and gives no result. governance / instrument-self-tests, tests / fast (4 shards), tests / coverage, tests / typing, tests / browser, governance / policy-docs are green there; coverage, typing and browser were not run here as jobs. The `gate` failure in run 51204928508 says only that run 51204925530 was still being judged.
- app-approval: rc 0 inside the full self-test replay, and rc 0 again alone.
- owed-reds (print only) rc=0.

## Limits of the closures measurement

- The first recording of entities.py is discarded. It failed the check on 11042 INERT reads, and the check stops there, before the under-scoped comparison. That worktree was created seconds before recording. Neither settled recording has those reads (9 inert reads each), and no INERT refusal remains. The likely cause is git re-reading files whose index entries were racily clean: `git status` made 12851 opens in a fresh worktree and 1467 on the second call. The process that made the discarded reads was not traced.
- The verdict combines 44 recordings of the first run with the settled entities.py recording. The 44 were taken before the index was settled in that worktree; extra reads could only add refusals, and there are none.
- Python here is 3.14.7; the workflow records on 3.13. Three lanes, GOLDEN_REF=main sha above.

## closure-check log (plain clone; last 60 lines)

```
note: tests/arch_score.py lists 1 file(s) this run did not touch (safe: over-scoped)
note: tests/arch_score_head.py lists 1 file(s) this run did not touch (safe: over-scoped)
note: tests/backtest.py lists 7 file(s) this run did not touch (safe: over-scoped)
note: tests/block_duty.py lists 2 file(s) this run did not touch (safe: over-scoped)
note: tests/boost_drift_replay.py lists 4 file(s) this run did not touch (safe: over-scoped)
note: tests/card.mjs lists 2 file(s) this run did not touch (safe: over-scoped)
note: tests/card_drift.mjs lists 9 file(s) this run did not touch (safe: over-scoped)
note: tests/class_ratchet.py lists 110 file(s) this run did not touch (safe: over-scoped)
note: tests/debug_collect.py lists 4 file(s) this run did not touch (safe: over-scoped)
note: tests/deployment_shape.py lists 2 file(s) this run did not touch (safe: over-scoped)
note: tests/edge.py lists 6 file(s) this run did not touch (safe: over-scoped)
UNDER-SCOPED: tests/entities.py really reads 4 file(s) the committed closure does not list:
    tools/audit/classes/n_order_coupling.py
    tools/audit/classes/n_record_before_send.py
    tools/audit/classes/n_restore_race.py
    tools/audit/classes/n_unbudgeted_background.py
note: tests/entities.py lists 2 file(s) this run did not touch (safe: over-scoped)
note: tests/env_drift.py lists 1 file(s) this run did not touch (safe: over-scoped)
note: tests/features_model.py lists 1 file(s) this run did not touch (safe: over-scoped)
note: tests/features_surface.py lists 1 file(s) this run did not touch (safe: over-scoped)
note: tests/finite_boundary.py lists 2 file(s) this run did not touch (safe: over-scoped)
note: tests/golden.py lists 1 file(s) this run did not touch (safe: over-scoped)
note: tests/guard_pins.py lists 4 file(s) this run did not touch (safe: over-scoped)
note: tests/harness_headers.py lists 3 file(s) this run did not touch (safe: over-scoped)
note: tests/manual_plan.py lists 2 file(s) this run did not touch (safe: over-scoped)
note: tests/optimality.py lists 7 file(s) this run did not touch (safe: over-scoped)
note: tests/plan_view.py lists 4 file(s) this run did not touch (safe: over-scoped)
note: tests/solar_alignment.py lists 4 file(s) this run did not touch (safe: over-scoped)
note: tests/stress.py lists 4 file(s) this run did not touch (safe: over-scoped)
note: tests/validate.py lists 7 file(s) this run did not touch (safe: over-scoped)
note: tests/wood_advisor.py lists 4 file(s) this run did not touch (safe: over-scoped)

1 closure(s) are stale. Re-derive the named script:
    ./tests/derive_closures.sh --single <script>
and commit tests/closures.json. A full derive_closures.sh off
Linux replaces node-lane recordings; --single cannot shrink them.
```

## owed-reds

```
codeql / Analyze (actions)
codeql / Analyze (javascript-typescript)
codeql / Analyze (python)
gate
governance / env-matrix
governance / policy-docs
governance / wave-script
hassfest / hassfest
pr-contract / pr-contract
tests / arch-instrument
tests / briefs
tests / browser
tests / closure-scope
tests / closures
tests / coverage
tests / coverage-ratchet
tests / fast (3.14)
tests / mutation
tests / typing
validate / validate-hacs
```

TOKENS input_tokens=69 output_tokens=33283 cache_creation_input_tokens=160144 cache_read_input_tokens=3573538 turns=36
METER started=2026-12-23T01:40:36Z finished=2026-12-23T03:45:54Z wall_s=7518 logs_bytes=2841581 model=withheld
