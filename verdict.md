Fix review: blocked dd75ca236c959c790246643242417391292970fa stress-unmeasured: refs/heads/probe/r12-stress-main holds no reading for this head, so no HOST verdict exists for the open tests/stress.py red

bus-nonce: 30b20064776184004ba3aaa1335543af

Second review round of this PR: the delta over `28028f372e787f698fe291b7a56f96605712d674`, measured at `dd75ca236c959c790246643242417391292970fa`, merge base `733cc7fc7f`. The delta's code and tests hold, and both blocks of the first round are resolved. The one block left is a missing measurement, not a defect found in the diff.

## Block

1. **The stress condition of the dispatch is not met.** It asks for a HOST reading for this head from 12 paired runs, main against this head. `refs/heads/probe/r12-stress-main` is at `fcfc63be6d`, committed 2026-12-23T06:03:43Z, before this head existed. It measures `28028f372e` (70.97x) and not `dd75ca236c`. It is marked PARTIAL, one run per tree, and says itself that "Passes 2 and 3 are needed before a verdict counts". Its HOST line for `28028f372e` is therefore neither for this head nor stable.

   What settles it: the paired table at this head, or at a head this one carries to, reading HOST. No code change is asked for. The evidence so far points to the box: main reads 70.00x and 72.11x there, also over the 68.54x budget, and `tests/stress.py`'s recorded closure holds one file of this diff, `pump_mode.py`.

## Findings

- `tools/audit/seat/review_packet.py render` cannot reach `head-ready` in a cloud seat: it reads the live head over GraphQL, which answers HTTP 403 there, so it refuses with `classify unreadable (rc 2)` while `merge_train.py classify` run directly reads WAIT. Not this PR's code. Carry: dismissed: outside this diff and reported here to the orchestrator, an instrument read to move to REST

## Evidence

- First round, block 1 (`_write_persistent_target`'s drop-out exit read as landed): resolved. The first reviewer's probe, unmodified, `28028f372e` then this head: stored kind, drop-out, `[True]`, 0 boundary sends, then `[False, True]`, 1. Offset drop-out `[False, True]`, 1 at both; both raising calls and the stored null unchanged (`ev/probe.wtold.log`, `ev/probe.wt.log`).
- The further instance the fixer closed, a write the arm refuses, is sound. `publish` is the only caller of either arm, and reads and clears the flag in one statement. `async_arm` answers False for a readable, configured entity only while a restore of it is in flight or a re-arm's restore write failed, so the retry it now causes ends when that does.
- First round, block 2 (class rule missing): resolved. The body names four commands and disposes of what they return. Re-run here: `d12-cells` 242, `services\.async_call` 13, `register_consumer|register_release` 11, all as stated.
- `d1-excepts` returns 268 rows here where the body says 270. The merge of main accounts for the two: its `wood_fuel.py` drops three handlers and adds one. Paperwork, no seam of this class moves.
- Reviewer's mutants, each on a copy of the head: the offset kind's flag line deleted, 1 check fails; the stored kind's, 1; the stored kind's second reading dropped, 2; `stale=True` removed from the entity's registration, 2. A comment edit fails 0 in both scripts (`ev/mut_*.log`). These match the body.
- Null control, the head's `tests/features_model.py` over `28028f372e`'s production code: 2 checks fail, the two kinds' `publish` checks, as the body states.
- Scripts at the head: `features_model.py` 377 ok, `features_actuation.py` 223 ok, `features_cycle.py` 9 ok, no failure in any. The body's 347 for the first predates the merge of main, which adds checks to that file.
- `structure.py`, `features_freeze.py --check`, `env_drift.py --claims-only` and the class ratchet all exit 0. Architecture score dS -0.0063, as the body states.
- Merges: `205014c76d` and `dd75ca236c` are each byte-identical to git's own automatic merge of their parents, so no hand resolution hides in them. `git merge-tree --write-tree origin/main` exits 0 against `733cc7fc7f`.
- `VERSION`, the manifest, the release notes, `tests/golden`, `dev/governance`, `.github` and `tools` are untouched. Four structure metrics move, all down.
- CI at this head when last read: `classify` printed WAIT, pending `gate`, red none. `tests / mutation` has concluded red on 36 added unpinned sites, the number the body lists; its `mutation-pins` lanes were queued. `gate`'s own failure names only the run still being judged. `tests / closures`, `coverage`, `browser` and three `fast` shards had not concluded. I did not poll on, since a green run would not lift the block.
- Not run here: the stress sweep, `features_plan.py`, `features.py`, `entities.py`, `arch_score.py` and the finders' harnesses. The first round ran the harnesses at both ends; the production delta since is the two flag exits above, which the probe covers.
