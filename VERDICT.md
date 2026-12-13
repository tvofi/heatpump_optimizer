Fix review: blocked 8ba549d547e23cf2f9fb2f69db964e1b94dc1f05 mutation-vacuous: key-ready-term near-at-head near-not-merge hard-no-clean cands-no-record cands-no-mainclean deps-sign soft-drop onto-fail-clean

bus-nonce: 39514c41a5297ee49fc621b11c9448d5

Round 1 (first review of #4261; no earlier verdict at any head).

## Block

The four mutants the body names (`blast-fence` x2, `blast-hard`, `blast-tip`) and the fix revert are killed. Eight further rules the body states as behaviour have no check that fails when they are removed. I ran the tracked driver at the head: `mutant_run.py --spec ev/mutants.json --cmd 'python3 tools/audit/seat/merge_train.py --self-test'` (output in `ev/mutant_run.txt`). It killed 1 of 10 spec mutants (`batches-revert`). These survived; every one is a line `tools/audit/seat/merge_train.py` adds:

- `key-ready-term`: the first element of `blast_key` (hard blast over "ready"/"near" PRs) replaced by `0`. The body says the key "counts hard blast over ready and near-ready PRs, then hard blast over all open PRs". No fixture has a hard-blasted PR whose state is not "ready", so that first element always equals `len(hard)`.
- `near-at-head`: in `Train._near`, a newest `merge` verdict at the live head returns "open" instead of "near".
- `near-not-merge`: in `Train._near`, the `v[0] != "merge"` test is dropped, so a `blocked` verdict reads as "near". The `_blast_cases` ls-remote stub answers no `verdict/*` ref, so `_near` always leaves through `not vtip`. Neither the parse_verdict path nor the `review_carry.classify` path the body names runs in any check.
- `hard-no-clean`: `clean[b] and` is removed from the HARD predicate in `blast_sets`. The body defines HARD as PRs that "merge clean onto main but conflict on main+A". No fixture head conflicts with main.
- `cands-no-record`: `not record_pr(...)` is removed from `blast_world`'s candidate filter. The body says "A record PR is never ranked"; no fixture has a record PR.
- `cands-no-mainclean`: `oracle.onto(main, heads[n])[0] is not None` is removed from that filter. The body says a PR "that already conflicts with main" is never ranked.
- `deps-sign`: the sign of the dependents term in `blast_key` is flipped. The body itself says the fixture sets dependents equal, so "roster dependents unblocked (more first)" is unpinned.
- `soft-drop`: the soft term in `blast_key` is replaced by `0`. The body says the key orders by "then soft overlap". In the order fixture the hard counts already decide every pair.
- `onto-fail-clean`: the `code not in (0, 1)` guard in `BlastOracle.onto` is dropped. The docstring says it "never reads a failure as clean". This one is probably near-equivalent, because git's error output seldom starts with a 40-hex line. It is listed because the driver reported it.

To repair: add fixtures that kill each of these, or delete the rule. For example: a hard-blasted PR in each of the states ready, near and open; a `verdict/<n>` ref answered by the stub, both `merge` at the head and `blocked`; a head that conflicts with main; a record-PR head; unequal dependents; equal hard blast with unequal soft overlap.

## Findings

- A priority, front or hotfix entry that already conflicts with main is first in `drain_order`. But `drain_batches` walks the order from main, so `blast_batch` leaves that entry out (`onto(main, head)` is None) and moves it into the second batch, behind every lower tier. This contradicts "Inside each of those tiers, never across them" on the instrument page. I found it by reading the code, not by a run. The train cannot land such an entry without a repair in either order, so the cost may be nil. The re-cut should either keep a left-out entry ahead of lower tiers or say on the instrument page that it does not. Carry: dismissed: returned to the fixer with this block; the re-cut of this PR settles it.

## Evidence

- Head reviewed: `8ba549d547e23cf2f9fb2f69db964e1b94dc1f05` (`ev/HEAD.txt`), the PR's live head by REST `pulls/4261`, authored by `hpo-author[bot]`. Merge base `884ac91c80b41cb9b7d40d73830bf97e43f94684`. `fix-review.md` is unchanged between the merge base and origin/main.
- Merge check: `git merge-tree --write-tree origin/main <head>` exits 0, so the head merges clean.
- `python3 tools/audit/seat/merge_train.py --self-test` at the head: `945 checks, 0 failed`, 83.7 s (`ev/selftest-head.txt`). This matches the body's 945. Its four built-in mutants report red.
- Vacuous probe (`proto/vacuous-probe`): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`. The probe reads only production files, and this diff changes none, so it did not cover the instrument code blocked above.
- `round_metrics.py --self-test`: `ok (with mutants)`. `topic_grammar.py --self-test`: `ok`.
- `agreement_py.py --restore`: `28 closure file(s), 28 covered ..., 0 missing`. `--run`: `AGREEMENT ok`. Both match the body's item A and item B figures at the head.
- `tests/closure.py select --diff 884ac91c80`: `MODE: SCOPED -- 3 script(s) run, 38 scoped out`, which matches the body. `env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`. Neither claim file is touched.
- `VERSION`, the manifest version and the `RELEASE_NOTES.md` heading are untouched.
- `blast-replay --since 2026-12-12T00:00:00Z --until 2026-12-12T20:18:03Z --watch 4154,4179,4224,4222`, re-run at the head against current origin: 18 main moves. Per PR, old then new: #4154 1/1 then 1/1, #4179 1/1 then 1/1, #4224 2/2 then 1/1, #4222 2/2 then 1/1. That is 6 and 6 under the old order, 4 and 4 under the blast order, which re-derives the body's figures exactly (`ev/blast-replay.txt`). I did not re-derive the calibration count (16 absorbs).
- D12 matrix: the diff touches neither `custom_components/` nor `www/`, so no D12 axis is reached.
- CI at the head: the last `merge_train.py classify` line is `WAIT 8ba549d547e23cf2f9fb2f69db964e1b94dc1f05 pending: gate red: none` (`ev/classify.txt`, `ev/classify-poll.log`). The check-runs listing shows `gate` and `governance / env-matrix` completed `failure`, and others still running (`ev/check-runs.txt`). The block above stands on code and tests alone, whatever CI concludes. Re-read owed reds at the next head.
- The review packet's `head-ready` refusal came from a GraphQL read this session cannot make. I read live state over REST instead.
