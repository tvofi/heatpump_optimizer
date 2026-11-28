Fix review: blocked 8f186f9034f162b5c86c8e81c06f108a6f51ec09 introduced-red: governance / instrument-self-tests step 'Show the self-test scope refusing each mutant of its trace rules' fails at the head; two mutants of tools/ci/selftest_scope_mutants.sh no longer apply to the rewritten base_drift

bus-nonce: 32b4f75505908ced52cd8e84b2fec892

Round 1 (first review, full scope). Merge base b0a4ae22dee63f1cd7a93e14f299e21f4df8e5ba; `git diff <mb>...origin/main -- dev/governance/roles/` empty, the contract is current.

## Block

- At this head, `python3 tools/audit/seat/merge_train.py classify 8f186f9034f162b5c86c8e81c06f108a6f51ec09 --pr 3953` reads `RED 8f186f9034f162b5c86c8e81c06f108a6f51ec09 pending: gate red: none introduced: 1` / `INTRODUCED Show the self-test scope refusing each mutant of its trace rules` (ev/classify.txt).
- The failing step is `sh tools/ci/selftest_scope_mutants.sh --self-test` in `governance / instrument-self-tests`, job 141115977089, `##[error]Process completed with exit code 1.` (ev/ci_selftest_scope_mutants_job141115977089.log). It prints:
  - `MUTANT NOT APPLIED: base_drift traces the head again`
  - `MUTANT NOT APPLIED: base_drift grades the base against the head's table`
- Cause: `tools/ci/selftest_scope_mutants.sh` lines 120-121 anchor on `measured, _, _ = trace_steps(root, was, hit, mb)` and `drift(parse_table(git("show", f"{mb}:{TABLE}")), measured, was, hit)`. This diff rewrote both out of `base_drift`: each string occurs once at the merge base b0a4ae22de and zero times at the head (ev/notapplied.txt). The PR does not touch `selftest_scope_mutants.sh`.
- What it costs: the two properties those mutants pinned, the base trace running at the merge base (`rev=mb`) and the base graded against the base's own table, now have no mutant killing their removal. Their code moved into `base_trace` (`trace_steps(root, was, hit, mb)` inside the worker lambda, and `parse_table(git("show", f"{mb}:{TABLE}"))` inside `wait`).
- Owed: re-anchor both mutants on `base_trace`'s new lines, then show each one applied and killed. This is a test and instrument defect, a block under fix-review.md step 11 and defect-root-cause.md (an `instrument-self-tests` step red that the diff's scope selects).
- Cheaper detector: `sh tools/ci/selftest_scope_mutants.sh --self-test` runs locally in about 90 s (CI's 21:23:20 to 21:24:51). The body's mutation proof ran only `selftest_scope.py --self-test`, which does not read the mutant table.

## Evidence

- RESULT self-test: `python3 -I tools/ci/selftest_scope.py --self-test` at the head: `176 checks, 0 failed` (ev/selftest_head.log). The rendezvous check ran on this host, with two `rendezvous.met.*` marks; its null control read `[]`.
- RESULT mutation proof, re-run at the head, each mutant alone, restored after each (ev/mutants.txt):
  - M1, `compact_probes` back to the list concatenation: 2 failed (the compact_probes write-once check and the write_table check). Matches the body.
  - M2, `write_table`'s per-kind `sorted(set(...))` removed: 1 failed (write_table). Matches.
  - M3, `worker.start(); worker.join()`: 1 failed (rendezvous). Matches.
  - M4, `base_trace` started after the head's `trace_steps`: 1 failed (rendezvous). Matches.
  - M7 (mine), `base_trace` tracing every gated step at the base: 1 failed.
  - M5 (mine) dropped `or not refuse` from `base_drift`'s guard, and M6 (mine) dropped the refused-step filter from `base_drift`'s `hit`. Both survive, and both are equivalent: with an empty `refuse` the `hit` filter yields nothing, and `drift(...)[0] & set(refuse)` already keeps only lines naming a step the head refused. Not findings.
- RESULT harness, the PR's own `dev/audit/harnesses/selftest_table_once.py` (the fixer's instrument; the brief named no finder's harness), at both ends (ev/harness.log):
  - Table 33b1e089: module a59a1b0d reads `doubled=319`, module at the head `doubled=0`.
  - Table a59a1b0d: 323 against 0.
  - Table b0a4ae22de, today's main and not in the body: 323 against 0.
  - All of the body's figures re-derive exactly.
  - Perturbation: the head's code with only M1 applied (scratch commit, not pushed) reads `doubled=323`, so the harness moves under its own perturbation.
  - The head's code with only M2 applied reads `doubled=0`. The harness reads only the compact_probes path; M2 is pinned by the self-test alone (M2 above).
- RESULT null control: `write_table` at the head regenerates the committed `tools/ci/selftest_closures.json` byte-identical (ev/harness.log).
- RESULT class (step 6): the class is "the table lists a read twice". Its seam is the table's writer. Every write goes through `write_table` (`tools/ci/selftest_scope.py` lines 893, 1115 and 1193, plus the harness); `tools/audit/seat/selftest_absorb.py` writes only a test stub. One writer, closed by this diff.
- RESULT concurrency: `trace_steps` takes its own `mkdtemp`, scratch clone, `RUNNER_TEMP` and env copy per call. `prepr.sh`'s shared resource is `gate_lock.py`'s pid-keyed slot pool, which is built for concurrent holders. The body's measured concurrent run (both traces `OK 1507.7s prepr`, wall 1748.6s) is a 53-minute strace run on a probe tree. I did not re-take it, and it is not re-derived here.
- RESULT step 5: `VERSION`, the manifest, `RELEASE_NOTES.md` and `tests/golden` are untouched three-dot; there are no claim-file edits.
- RESULT step 13: `git merge-tree --write-tree origin/main 8f186f9034f162b5c86c8e81c06f108a6f51ec09` exit 0, clean.
- RESULT step 7: the body names head 8f186f9034f162b5c86c8e81c06f108a6f51ec09 (a delivery-row commit over code head a81d1afe52 and the main merge 3dbc19bbb3); that is the head measured here.
- RESULT step 14: the only moved instrument is the harness's `tests/closures.json` INERT-list entry, which a new tracked harness file requires. No budget, golden or ledger moved. The body's `dS +0.0000` and `STRUCTURE RATCHET PASSED` were not re-run; CI's arch-score reads success.
- RESULT step 16: no actuator path is touched (no `custom_components/` delta).
- RESULT reds: `tests / nightly-status` is red and not in `merge_train.py owed-reds` (ev/owed.txt), so it is unowed. classify's `gate red: none`; the one INTRODUCED red is the Block above.

## Findings

- Residual: `base_trace` runs the merge-base trace in a `daemon=True` thread. If the main thread leaves `precheck` before `pending()` joins it (an exception or interrupt in the head's `trace_steps` or `drift`), the interpreter stops the thread without running `trace_steps`'s `finally`. That leaks the base's `selftest-record-*` scratch clone and its traces (the docstring's "gigabytes" on a full record), and the base trace's child processes outlive `precheck`. Before this diff the base trace ran serially in the main thread, whose `finally` ran. Reproduced in miniature: a daemon thread's `finally: rmtree` does not run when the main thread exits (ev/daemon_leak_repro.txt). A normal return always joins, so verdicts are unaffected. This is a local-only tool path, not `custom_components/`, so it is not blocked on its own. Control: kill `precheck` mid-trace, then check for a surviving `/tmp/selftest-record-*`. Carry: R11-SELFTEST-SCOPE-P3
- Residual: both traces now print their `OK/FAIL <secs> <step>` lines, and a failing step's 1500-character tail, to one stdout with no tree label. A base-side `FAIL` cannot be told from a head-side one in `prepr.sh`'s log; before this diff the base trace followed a `tracing ... at the merge base` header. Cosmetic: the rc and the note lines are unchanged. Carry: dismissed: cosmetic log interleaving, no verdict or note changes
