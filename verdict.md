Design review: approve f47e3a54ccb5fc057f1b608120266bb782dccf23

Design: refs/heads/design/r11-churn-guard at f47e3a54ccb5fc057f1b608120266bb782dccf23, round 2, judged against base 3f27f27d600a4427b574d282377658979ecb700f (detached worktree; nothing rerun, no code). The note names base 004f30d3; `git diff --stat 004f30d3..3f27f27d` over tools/audit/seat, tools/ci, tools/pr/gate_priority.py, governance.yml and tests/closure.py prints nothing, so every anchor below reads the same at both.

## Round-1 revise point (1): resolved

- Precondition (c), no open `train-stop`: the sweep's read (merge_train.py:5591-5602, `ledger.fold(...)` filtered to `train-stop`, the `sys.modules` alias) moves into one merge_train.py function that sweep and guard both call. The rule stays the train's; nothing is copied. The sweep pins (merge_train.py:8377-8386) are kept unedited, plus one check of the function. `ledger.Unreadable` becomes `front-owed ledger-unreadable`. Sound.
- Precondition (d), a live train: `live_train_dir` (merge_train.py:1652) gives the state dir, and the same dir is passed as `--state-dir`. If no train is live the guard adds nothing, starts nothing and writes `front-owed no-live-train`, so it only reorders and never starts a train.
- `--only` (merge_train.py:2032; train.sh:25-26, :97-98) narrows the remaining race (the train exits between (d) and the add's flock) to one PR with a merge verdict at its live head. bus.sh's `add --auto` already makes that same act. The note names this race and accepts it, the way the sweep accepts its own.
- Entry point settled: `train.sh add ... --front --only`. train.sh forwards both to `merge_train.py add` (train.sh:486-487). No train flag is passed, so a started train runs RECOMMENDED (merge_train.py:5573) and reads the state dir's mandate (train.sh header).
- Section 7 has both cases as self-test checks and mutation targets: stop open -> no add; no live train -> no add and no train. `--only` in the argv is also a target.

## Round-1 notes n1-n7: folded in, checked

- n1: `ep=<k>` makes every events line unique against `beat_jobs.event`'s whole-history dedupe (beat_jobs.py:339-348). The level file is the owed set.
- n2: `owed-reds` rc 2 makes the whole pass UNREADABLE, with a self-test case.
- n3: the owed_unactioned cases stay inline. INERT_EXCEPT is at tests/closure.py:652.
- n4: the ungrouped-critical difference is pinned (ci_priority.py:116-119).
- n5: the force-push limit goes on the page.
- n6: anchors re-checked at the base: gate_priority.py:134-136, beat_jobs.py:383 and :669-671, merge_train.py:1652, :2032, :2052-2057, :5573, :5591-5598, tests/closure.py:883. All hold.
- n7: probe at the fixer's handoff.

## Step 5, sibling designs

81 `design/*` refs. In roster handoff/audit-r11-roster at 2e16f98b, the only live (not `done`/`absorbed`) group other than this one that lists the newly added hot file `merge_train.py` is R11-TOOLCHAIN-FRESHNESS (`in-progress`, no design ref). Its seam is the main mirror and freshness refusal, not the sweep's stop read or `train_add`, so no seam is claimed twice. The hot-file overlap is merge order, which belongs to the orchestrator; see below.

## Decisions routed (open at approve; no fixer is dispatched before the ruling is quoted here)

- decision: orchestrator, still open from round 1. R11-CHURN-GUARD's roster `files` (handoff/audit-r11-roster 2e16f98b: beat_jobs.py, beatd.jobs.json, INSTRUMENTS.md, cloud_relay.sh, tests/closure.py) should gain `owed_unactioned.py`, `merge_train.py`, `.github/workflows/governance.yml` and `tools/ci/selftest_closures.json`, and lose `cloud_relay.sh` and `tests/closure.py` (design.md section 8). `hot_files` gains `merge_train.py` and `governance.yml`. Order it against R11-TOOLCHAIN-FRESHNESS, which also edits `merge_train.py`.

## Notes for the fixer

- A failed add is not owed today. Section 3 records `(n, head40)` as attempted and never re-runs it. But `train.sh add` can refuse with rc 2 before the add runs: `checkout_fresh` (train.sh:482) refuses a checkout whose tools/ are behind origin/main, and that is an environmental cause. In that case the CP PR is never fronted, and only a CHURN-ACT event shows it, with no owed line. Fix wanted: an add rc other than 0 (or ADD REFUSED) puts a tail `front-owed add-rc<k>` on the level line. Mark the pair attempted only on rc 0. Add both to the self-test. Carry: R11-CHURN-GUARD (item n8)
- The guard runs `train.sh add` from the beat's checkout (`--checkout`). Pass that checkout explicitly so `checkout_fresh` measures the tree the guard itself runs from. Carry: R11-CHURN-GUARD (item n9)
- The import of `merge_train` from churn_guard.py must not trigger merge_train's import-time side effects in the beat process. Check this in the hermetic self-test, where the function is injected, and also with one real import under `python3 -I`. Carry: R11-CHURN-GUARD (item n10)
- Round note vacuous_probe: there is no code at this SHA. It runs at the fixer's handoff (n7). Carry: R11-CHURN-GUARD (item n11)

D12: no `custom_components/**` or `www/**` path is reached, so no matrix is owed. No Carry: lines are outside scope.
Cost (step 6): about 12 edited or new files plus one fixture directory still fits L.

Seat token count: not reported by the harness.
