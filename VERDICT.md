Fix review: blocked 0e1a0f0e0967bfe1f6166f9068181a4d5a0ea8a1 unguarded-failure: drain_batches lets a blast_batch git failure escape queue_take after the spool is unlinked, dropping added PRs and crashing the train

bus-nonce: d078a541f73c6495d7c0a2a079614884

Round 1 (first review, scope full). Measured at head 0e1a0f0e0967bfe1f6166f9068181a4d5a0ea8a1, the head the body names; merge base cd983524fb.

## Block

- Unguarded failure in the batch walk (code). `Train.drain_batches` calls `blast_batch(w["onto"], ...)` outside any handler. The pairs on the accumulated tip (main+A1, then A2, and so on) are new to the oracle: the world read never memoised them, so they run fresh `git merge-tree`/`commit-tree` calls, and `BlastOracle.onto` raises RuntimeError on any rc outside 0/1 or a commit-tree failure. Only `_blast_live` catches a failure, and only during the world read. `queue_take` calls `drain_batches` after it has unlinked `QUEUE_SPOOL` and marked the fresh entries `pending` in `_seen`. `Train.run` (the `while True` loop around `queue_take`) has no handler, so the exception ends the train: the spooled PRs are in no batch and the spool is gone. Reproduced by `ev/onto_raise.py` (output in `ev/onto_raise.out`) with a world whose tip pair raises: `RAISED out of queue_take ... spool left: False batches: [[{'pr': 99}]]`, with #1 and #2 `pending` in `_seen` and nothing logged. At the base this path cannot raise, because `drain_order` was pure. This breaks the body's own invariant ("Any failed read is `BLAST unread`: arrival order and one batch, as before"). The `unread` self-test case covers only the world read. The fix owed: catch the walk's failure, log `BLAST unread`, return `[order]`, and add a self-test case that drives a raising tip pair through `queue_take`.
- Claimed rules with no killing test (tests). Targeted mutants (`ev/mutants.py`) were each loaded as a module and run through the PR's own `_blast_cases`. Mutants that survive every case:
  - `blast_key` with its ready/near term dropped (the body's "counting first those holding a merge verdict at or carrying to their live head");
  - `blast_key` with its soft term dropped;
  - `blast_key` with its dependents sign flipped;
  - `_near` always returning "near";
  - `blast_world` keeping a candidate that already conflicts with main (the body: "never ranked");
  - `blast_world` without the `record_pr` filter (the body: "a record pull request is never ranked");
  - `blast_world` giving non-candidate keys `()` instead of `(inf,)`;
  - `blast_sets` without `clean[b]`.

  Every fixture PR is "ready", merges clean with main and has 0 dependents, so the key's first and last terms, the soft term and both exclusions are never exercised. The one survivor I count as equivalent is `drain_batches`'s `len(order) > 1` guard changed to `> 0`, because a one-entry walk is one batch. The killed mutants were the constant `blast_key` and the left-out entries kept in the first batch. Each surviving rule the body states is owed a case that fails when the rule is removed.

## Evidence

- Mutation proof (step 1): the four in-test mutants (`blast-fence` fence and drop, `blast-hard`, `blast-tip`) each turn their case red in the self-test at the head (`ev/selftest.log`: `merge_train self-test: 944 checks, 0 failed`, about 84 s). The `mutant_run.py` LINE_REVERT probe at 5656 was not re-run: the in-test mutants and the `take` case already cover that line.
- Vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous-probe.txt`). The diff writes no `custom_components/` line, so the CI `tests / mutation` lane drew no mutant for it. The mutant evidence is mine (`ev/mutants.out`). Carry: dismissed: evidence, not a finding
- Figures re-derived: `blast-replay --since 2026-12-12T00:00:00Z --until 2026-12-12T20:18:03Z --watch 4154,4179,4224,4222` at the head reproduces 18 main moves and the per-PR counts exactly. Totals are 6 re-merges / 6 lost verdicts under the old order and 4/4 under the blast order (`ev/blast-replay.txt`). The calibration count (3/6/3/4 absorbs) was not re-derived.
- Finder's harness: none named; this is a programme-machinery item with no finding harness. The replay is the builder's instrument, disclosed as such in the body.
- Claim files, VERSION, manifest and notes heading: untouched. The three-dot diff covers only `dev/programme/delivery/4261.md`, `tools/audit/seat/instruments/merge_train.py.md` and `tools/audit/seat/merge_train.py` (`ev/diff-files.txt`), so `env_drift.py --all` has no moved fixture to compare.
- D12 matrix: not reached; no `custom_components/` or `www/` path.
- Merge with main: `git merge-tree --write-tree origin/main <head>` rc 0 (`ev/merge-tree.txt`).
- CI: the `gate` red (check run 150820993020) prints `FAIL run(s) [49031238061] at this head are still being judged; their gate decides`, a transient of the light run. The last classify line was `WAIT 0e1a0f0e0967bfe1f6166f9068181a4d5a0ea8a1 pending: gate red: none` (`ev/classify.log`). The body's `## Red checks: none` matches the final state only once that run concludes. This blocked verdict does not depend on CI.
- Forward-carry: the body names none, and no carry is owed for this machinery change.
- Non-blocking efficiency observation: `blast_world` runs a merge-tree for every open PR (`clean`), and `queue_take` runs the whole world read even when `fresh` is empty or holds one entry. Neither is a correctness defect. Carry: dismissed: instrument latency only, folded into the block's rework
