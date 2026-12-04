Fix review: merge e776276a4a2f8ff2d085a3df7b1773470263ca14

bus-nonce: 40f0b8bc88804899fc170d73ec9719b7
pending-ci: gate

Round 2. This is a delta review over the reviewed head 1b3daa11c6c7381f7e04952f0febbd97f2c80d39. The delta is one authored commit, e6927964f1, plus the merge commit e776276a4a, whose tree is identical to e6927964f1. It touches `tools/audit/seat/merge_train.py` alone, so no production (`custom_components/`) code is in the delta and nothing widens the scope.

## Findings

None. The three survivors from the previous verdict are each resolved at this head (see Evidence).

## Evidence

- RESULT: resolvecall is killed. In `main()`, `a.state_dir = resolve_state_dir(a)` becomes `a.state_dir = a.state_dir or str(state_root() / "merge_train")`, and the self-test reads `888 checks, 2 failed` with rc 1. The failing checks are `carry 5 (b): main()'s add --auto given no --state-dir acts on the live train's dir, not the default` and its null. Output is in `ev/mut-resolvecall.log`.
- RESULT: waitsettle is killed. `if k == 1 and not waits:` becomes `if k == 1:`, and the self-test reads `888 checks, 1 failed` with rc 1. The failing check is `carry 5 (d): after a wait at attempt 1 the next step is sleep(30), never a second review_settle`. Output is in `ev/mut-waitsettle.log`.
- RESULT: finallyclear is resolved by deleting the dead clearing, which the previous verdict offered as an option. `live_train_dir` reads the lock file only when its `LOCK_SH | LOCK_NB` fails, that is, while another process holds `LOCK_EX`, and each new holder runs `truncate(0)` and then writes its own `<pid> <dir>`. There is one gap: between a new holder's `flock` and its `truncate`, a reader can see the previous holder's dir where it used to see an empty file and fall back to the default dir. Both readings are wrong for that same microsecond window, so the gap is no regression worth carrying.
- RESULT: the unmutated head prints `merge_train self-test: 888 checks, 0 failed` with rc 0 (`ev/selftest-head.txt`). This matches the body's 888, which is 885 plus the three new arms.
- RESULT: the mutants were driven by `ev/mut.py`, the reviewer's own single-replacement driver, run on a `git archive` copy of the head. Each anchor matched exactly once. Summary lines are in `ev/mutants.txt`.
- RESULT: the body figures were re-derived at this head (`ev/figures.txt`). `closure.py select --diff e648b60aae` reads `MODE: SCOPED -- 2 script(s) run, 36 scoped out.` `structure.py` reads `STRUCTURE RATCHET PASSED`. `archscore --diff e648b60aae` reads `dS +0.0000 NULL`. `machinery_ratchet` reads `ok target nonproduction_merges 453 <= 454 + band 5`. The body now names the true merge base, e648b60aae, which settles the previous verdict's body-stale note.
- RESULT: `git merge-tree --write-tree origin/main e776276a4a` exits 0, so the head merges cleanly. The roles diff from the merge base to origin/main is empty, so the contract is current. The delta does not touch `VERSION`, the manifest, the notes or any claim file.
- RESULT: the PR head read through REST `pulls/4073` is e776276a4a2f8ff2d085a3df7b1773470263ca14, which is the head reviewed here.
- CI: `merge_train.py classify e776276a4a --pr 4073` read WAIT (exit 3, `pending: gate red: none`) on every poll from 04:18Z to 04:48Z, and no red appeared, so no red check is owed an answer. The review is complete, so the verdict is returned with `pending-ci: gate` (`ev/classify-log.txt`, `ev/check-runs.txt`).
