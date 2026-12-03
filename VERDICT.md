Fix review: merge fd36affc745570082fae6fc7cb1caf0099d406c5

bus-nonce: f27ee8d611e81bb342bd4e4409930d9b

Round 1, full scope, at head fd36affc745570082fae6fc7cb1caf0099d406c5, which refs/pull/4029/head still reads. The head is the previous head 37b30d5df7 with main 7c9ffb6 merged in automatically. `git merge-tree --write-tree origin/main HEAD` exits 0 (LEDGER-MERGE resolved tests/closures.json), so the head merges cleanly with main.

## Evidence

- RESULT: CI is GREEN at the head. `merge_train.py classify fd36affc745570082fae6fc7cb1caf0099d406c5 --pr 4029` prints `GREEN fd36affc745570082fae6fc7cb1caf0099d406c5 pending: none red: none` and exits 0 (ev/classify.log). `tests / nightly-status` reads failure in the packet digest, but it is not in the `owed-reds` set (ev/owed-reds.txt), so it is neither answered nor a block.
- RESULT: self-tests at the head. merge_train 859 checks, 0 failed. orchestrator_tick 398 checks, 0 failed. gate 142 checks, 0 failed. merge_throughput rc 0. budget_share --self-test ok over 5 planted rows. refresh_covering_reruns --self-test ok. Logs: ev/selftest-*.log.
- RESULT: mutation proof (ev/mut.py, ev/mutants-1.log, ev/mutants-2.log). Every mutant the body names is killed, with the failing checks the body names:
  - A-raise: 1 of 859 failed.
  - A-measured: 2 of 859 failed.
  - A-selection: 1 of 859 failed.
  - B-filter: 1 of 398 failed.
  - D-serialfilter, D-gain and D-parity: each killed, with the named checks.
  - C-false: 2 of 142 failed.
  - C-gt: 1 of 142 failed, the same-second null.
  - Reviewer's own mutants, killed: B-busy (busy = run) and C-noevent (event_at = None).
  - Reviewer's own mutants that survived (A-conflict, A-sbfile, D-re) are listed under Findings.
- RESULT: figures re-derived at the head (ev/budget_share.log). `budget_share.py . v10.0.0 95e30c6d40...` prints 302 / 180 / 18 / 10, with the same ten PRs the body names. The control at 6aee1e5b92 prints 301 / 179 / 17 / 9, matching the body exactly. budget_share.py and refresh_covering_reruns.py are the fixer's own instruments, landed in this PR, not the finder's.
- RESULT: carry 2's build condition (covering=4) was not re-run in full, because that would mean 869 runs and 1247 logs through the API. I spot-checked each of the 4 covering re-runs the body lists against the Actions API (ev/covering-spotcheck.log). Each gate job started after its refreshing run's created_at, by between 59 and 141 minutes. That makes the count above zero verified. The full figures 869 / 1247 / 299 are not re-derived.
- RESULT: archscore `--diff 95e30c6d40` prints `dS +0.0000 NULL` (ev/archscore.log).
- RESULT: VERSION, the manifest and RELEASE_NOTES.md are untouched in the three-dot diff. The PR touches no claim file and no budget file, and dev/governance/roles/fix-review.md is unchanged on main since the merge base.
- RESULT: design conformance. Carry 3 reuses the train's one raise reading (`raise_hold`) and the gate's own selection (`structure_reaches` over `merge_tree`), and fails closed to the empty set on Stop. `file_class` exempts only `closure.unit_of(tests/structure_budgets.json)`, so a second budget file still routes serial, as the null arm shows. Carry 2 compares the latest gate attempt's started_at with this run's created_at. That is the design's part C, and the planted same-second null pins `>=`.
- Note: stale-body: the Figures line says `tests/closure.py select --diff 95e30c6d40` reads its reason as tools/ci/gate.py. At this head, after the main merge, it reads `tests/case_select.py changes the gate itself`. It is still MODE: FULL.

## Findings

- Surviving reviewer mutant A-conflict: removing `m[1] or` from `Train.structure_measured`'s merge check (a conflicting merge with the base) breaks no check. It is defence in depth: `build` already routes an entry that conflicts with the proof serial (`#N serial: conflict onto`), and that is pinned by an existing self-test. Carry: dismissed: defence-in-depth guard whose effect build's pinned conflict routing already covers
- Surviving reviewer mutant A-sbfile: removing the early `if STRUCTURE_BUDGETS not in files: return frozenset()` breaks no check. The mutant is equivalent: with the file untouched, an exemption for its unit changes no file's class, and the only effect is the skipped git reads. Carry: dismissed: equivalent mutant, an optimisation only
- Surviving reviewer mutant D-re: dropping the `^` anchor from TRAIN_SERIAL_RE breaks no check. On every line shape the self-test plants, the unanchored regex reads the same set. The anchor follows TRAIN_MERGED_RE's existing convention. Carry: dismissed: equivalent on every line shape merge_train.py writes
