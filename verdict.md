Fix review: merge 7c1032e2a2b6fdb0414b8ac71187b18366af133c

bus-nonce: 54a5c01eae1c43798225e5208af904ab
pending-ci: gate

Round 2 of #4250: a delta review over the reviewed head 2ab0be808a60d89ad59d5c68b91e9296d198fcdf (fix-review.md step 12).

## Evidence

- Scope: `git diff 2ab0be80 7c1032e2` (`ev/delta.diff`) touches only `tests/entities.py` (`_tr` renamed to `_typing_ruler_mod`) and `tests/typing_ruler.py` (`_release` renamed to `_release_triple`), with 8 insertions and 7 deletions. The head is a merge of `ca529892` into `2ab0be80`; main is not merged in. There is no `custom_components/` delta, so the review is not widened, no D12 row is reached and `--kernels` is not needed.
- Prior verdict's one finding (a `_dist_key` survivor, dismissed as pre-existing): the delta does not touch it, and it stays dismissed.
- Contract current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` prints nothing. The PR head read through REST equals 7c1032e2a2b6fdb0414b8ac71187b18366af133c, and the author is hpo-author[bot].
- Merge: `git merge-tree --write-tree origin/main 7c1032e2` exits 0.
- Null control for the rename: `python3 tests/closure.py no-copies` at 2ab0be80 exits 1 and prints both `COPY-CLAIMED` lines (`_tr` against topology._tr, `_release` against fault_log._release). At the head it exits 0 with `closure: no test file defines a symbol production also defines`. This matches the body's `## Red checks` figures.
- Rename completeness: `git grep` for `_release(` and `_tr.` under tests/ and tools/ at the head finds only mutation-ledger records, which quote production `fault_log.py` lines.
- Behaviour unchanged: the reviewer-built driver `ev/reviewer_mini_stable_pin.py` (builder: the reviewer; it re-states the `tests/entities.py` typing-ruler check's assertions over `stable_pin_status`, the no-pin case and the CLI exits) prints `ok`, with CLI exits [1,0,0] at the head. `tests/typing_ruler.py` prints `ALL 12 typing-ruler source checks PASSED`.
- Mutants on the renamed call sites, each run alone and then restored: `latest = _release_triple(pin)` is killed (every status reads `ok`, CLI [0,0,0]). `re.fullmatch` changed to `re.match` in `_release_triple` is killed (`2026.12.0b1` reads `behind`). See `ev/results.txt`.
- vacuous_probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- Steps 4, 5 and 14: the delta touches no golden, claim file, budget, closures table, `VERSION`, manifest or notes heading.
- Step 11: `tests / closures` is in the owed-reds set. It went red at 2ab0be80 (run 48977281199) and is answered in the body's `## Red checks`, which names the cheaper detector (`closure.py no-copies`, about 1 s, already in prepr's closures step and not run before handoff). The reviewer checked that this trigger was answered, not the answer itself.
- CI: `merge_train.py classify 7c1032e2 --pr 4250` was polled about every 75 s from 16:13 to 16:44 UTC. Every result read `WAIT ... pending: gate red: none` (`ev/classify_log.txt`), hence the `pending-ci: gate` line above.
- `review_packet.py render` refused `head-ready` only because its classify read used GraphQL, which returns HTTP 403 in this session. Classify through REST read normally.
- Not re-derived: the body's `ALL 3074 ENTITY CHECKS PASSED`. CI owns the full entities run.
