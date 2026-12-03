Fix review: blocked 1b3daa11c6c7381f7e04952f0febbd97f2c80d39 mutation-vacuous: resolvecall, waitsettle, finallyclear

bus-nonce: 1f15b28990f2e36b4f7d8f43fca20813

Round 1 (first review of this head; no --reviewed-head).

## Block

The survivors are from my driver (`ev/mut.py`, `ev/muts.sh`). Each is a single string replacement in a `git archive` copy of the head, followed by `python3 tools/audit/seat/merge_train.py --self-test`. Each run's summary line is in `ev/mutants.txt`, and the raw driver output is in `ev/mutants-raw-driver.txt`. The raw output labels every mutant KILLED because my driver's FAIL match also hit `ok` lines; the rc=0 / `0 failed` summary is the real reading.

- **resolvecall**: in `main()`, `a.state_dir = resolve_state_dir(a)` becomes `a.state_dir = a.state_dir or str(state_root() / "merge_train")`. Result: `885 checks, 0 failed`. This line is the only production wiring of carry 5 (b)'s join half: `sweep` and `add --auto` given no `--state-dir` read the live train's dir. That is PC-1113-16's own path (`tick_loop.sh:209`'s `merge_train.py sweep` passes no `--state-dir`). `_repo_train_self_test` calls `resolve_state_dir` directly. Its `main([...])` calls pass `--state-dir` explicitly, so no check runs through the call site. With the line reverted to the base's default, `sweep` started from tick_loop resolves to the default dir again, and nothing fails. The repository lock in `run`/`batch` still refuses the second train, so the harm becomes a refused train and an entry stranded in the default dir. The body's "now joins the live train" is still unpinned. Owed: a check that drives `main(["sweep", ...])` or `main(["add", ..., "--auto"])` with no `--state-dir` beside a held `repo_train`, and asserts the live dir is the one acted on.
- **waitsettle**: in `Train.land`, `if k == 1 and not waits:` becomes `if k == 1:`. Result: `885 checks, 0 failed`. After a carry 5 (d) wait at attempt 1, the mutant re-runs `review_settle` instead of `sleep(30)`. No check observes which of the two runs after a wait, so the `and not waits` clause the diff adds is unpinned.
- **finallyclear**: in `repo_train`'s `finally`, the `seek(0)/truncate(0)/flush()` that clears the lock file's `<pid> <state dir>` on release is deleted. Result: `885 checks, 0 failed`. I read it as likely equivalent: `live_train_dir` reads the content only when `LOCK_SH` fails, i.e. while a holder holds it, and every new holder truncates before writing. It is listed because the contract asks for every survivor the driver reports; the fixer may argue it as equivalent, or delete the dead clearing.

Killed (my mutants): `repolock` (LOCK_EX to LOCK_SH, 3 failed), `maintrain` (`main_train = False`, 1), `livedir` (live dir read to None, 1), `greenat` (`== "green"` to `!= "red"`, 5), `filterall` (drop `?filter=all`, 1), `mergedonly` (`if merged` to `if True`, 1), `waitaccount` (a wait spends an attempt, 3).

## Findings

- Follow-up: the head is not re-proved against main at the body's stated base. The body's figures name base a5ce51741d, but the head's merge base is e648b60aae. At the true base, `closure.py select --diff e648b60aae` reads `MODE: SCOPED -- 2 script(s) run, 36 scoped out`. `--diff a5ce51741d` now reads `MODE: FULL` because of main's own `nightly.yml` change. The body's figure stands at its own base and is stale only in naming it. Note: body-stale. Carry: dismissed: paperwork; the figure holds at the head's real merge base, re-derived in ev/figures.txt
- Follow-up: `bus.sh`'s train add passes an explicit `--state-dir "$HPO_BUS_TRAIN_STATE"` with `--auto`. When that dir differs from a live train's, the entry is queued there and its auto-started train is refused by `repo_train` (REFUSE in that dir's train.log). The entry joins the live train only through the tick_loop sweep backstop, and that sweep is itself the resolvecall path above. This matches design part A: only a no-`--state-dir` add joins. Carry: dismissed: by design part A; the second train is refused visibly and the sweep re-adds the entry once resolvecall is pinned
- Follow-up: the carry 5 (d) wait bound reuses `polls` (default 24) as a count of 30 s merge sleeps: about 12 minutes. wait_ci's 24 polls are about 5832 s. The comment calls it "wait_ci's cap", which holds for the count but not the duration. Carry: dismissed: a bounded wait that is longer than the base's 8 x 30 s and stops naming its reading; no defect

## Evidence

- RESULT: `merge_train.py --self-test` at head prints `885 checks, 0 failed` with rc 0 (`ev/selftest-head.txt`), matching the body. `train.sh --self-test` prints ok with rc 0 (`ev/trainsh-selftest.txt`).
- RESULT: the body's own six mutants were not re-run; my own ten overlap three of them (waitaccount, repolock, greenat), and all three are killed as the body says.
- RESULT: `git merge-tree --write-tree origin/main 1b3daa11c6` exits 0, so the head merges cleanly.
- RESULT: `VERSION`, the manifest, `RELEASE_NOTES.md` and `tests/golden` are untouched (the three-dot diff touches 3 files: `merge_train.py`, `train.sh` and `dev/programme/delivery/4073.md`). No claim file moved and no fixture drifted, so `env_drift` has nothing to compare.
- RESULT: `structure.py` reads STRUCTURE RATCHET PASSED. `archscore --diff a5ce51741d` reads `dS +0.0000 NULL`. `machinery_ratchet` reads `ok target nonproduction_merges 453 <= 454 + band 5` (`ev/figures.txt`).
- RESULT: the class enumerations re-run at head (both `git grep`s in the body) return the sites the body dispositions. `bus.sh:654-655` passes `--state-dir` explicitly, `tick_loop.sh:209` passes none, `merge_pr.sh:547` makes one attempt, and `sweep_bots` makes one merge. No undispositioned seam.
- RESULT: the roles diff from the merge base to origin/main is empty, so the contract is current.
- CI: `merge_train.py classify 1b3daa11c6 --pr 4073` read WAIT (exit 3, `pending: gate red: none`) on every poll from 23:2xZ to 23:42Z (`ev/classify-log.txt`). The block is on tests, so CI does not change it.
- The finder's harness: none is named; this is a machinery carry and the self-test is its harness.
