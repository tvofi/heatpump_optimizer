Fix review: blocked dc3e332703d48ce3134bc4ea87a7d1d2aba3eef7 mutation-vacuous: M17 main() drops add --only plumbing, M18 readmit_refusal except Stop narrowed

bus-nonce: 0fe3061acf9eafe892afda2b9cc5adb3

Round 4 of #3949. Earlier verdicts: 78d4d9d0 blocked test-gap (round 2), 78d4d9d0 blocked ci-red (inherited), c31f4708 blocked mutation-vacuous M6/M7. From the fourth round, a re-cut is owed (fix-review.md). Head measured: dc3e332703d48ce3134bc4ea87a7d1d2aba3eef7, the PR's live head and the body's `## Head`. Its diff from 3206cad1 is empty.

## Block

- mutation-vacuous: the two survivors the round-2 verdict (probe/rev-3949-0054fad9, at 78d4d9d0) blocked on are still unpinned. Nothing landed after that verdict added a check for either one. Round 3 (c31f4708) re-ran neither. Driver `ev/mut_driver_round2_items.py` ran the full `merge_train.py --self-test` per mutant, and the file was restored afterwards (`ev/wt_status_after.txt` is empty). Results are in `ev/mutants_round2_items.txt`:
  - M17: in `main()`, `train_add(..., front=a.front, only=a.only)` becomes `front=a.front)` (`tools/audit/seat/merge_train.py:12039`). It SURVIVED at `852 checks, 0 failed`. `train.sh --self-test` only proves that `--only` reaches merge_train.py's argv, and `only_add` calls `train_add(only=...)` directly. So with this mutant, `add --only` from the CLI is accepted and then ignored. That brings back the 11-28 incident the flag exists for (an add on an empty state dir starting an 8-PR train). Owed: a check that drives `main(["add", ..., "--only"])` with a stub launch and reads the started queue as the entry alone.
  - M18: in `Train.readmit_refusal`, `except Stop as s:` becomes `except KeyError`. It SURVIVED at `852 checks, 0 failed`. No check makes `live_classify` raise `Stop`. So nothing pins that a fail-closed classify read becomes `ADD REFUSED #N readmit: ...` rc 1, rather than an exception thrown out of `add` while it holds QUEUE_LOCK. Owed: a null where `live_classify` raises `Stop`, expecting rc 1, `readmit:`, nothing spooled and no `review_carry.py` call.

## Findings

none

## Evidence

- RESULT mutation (`ev/mut_driver.py`, full self-test per mutant, `ev/mutants.txt`): all 16 KILLED. They are the 14 the body names (M1–M12, including M6/M7, the carried-approval and mandate-approval HEAD_MOVED stops that round 3 blocked on, now each `852 checks, 1 failed`), plus four of my own: the same-verdict guard dropped, `--verdict-only` dropped, the `readmit_refusal` call removed from `train_add`, and the pre-flight PASS test made unconditional. The round-3 block is settled.
- RESULT self-tests at the head: `merge_train.py --self-test` gave `852 checks, 0 failed` (`ev/selftest_head.txt`), and `train.sh --self-test` gave ok (`ev/trainsh_selftest.txt`). Both match the body. I did not re-take the base figure of 841.
- RESULT gate scope: `tests/closure.py select` gave `MODE: SCOPED -- 2 script(s) run, 32 scoped out.` (`ev/closure-select.txt`). `tests/structure.py` gave STRUCTURE RATCHET PASSED (`ev/structure.txt`). I did not re-run the arch score.
- RESULT class: the body's enumeration rule over production lines (before `def _self_test`, line 5223) returns the six sites it dispositions (`ev/enumeration.txt`). A wider grep for `head moved` / `"TIMEOUT"` adds only `pre_approval_refusal`'s returned reason and log lines. Neither is a skip. Every `self.skip(...)` caller passes `s.cls`, so the classes reach QUEUE_SEEN. The drain (`queue_take`) admits only spooled entries, and only `add` spools them, after `readmit_refusal`. So no path re-admits without the live re-read.
- Merge with main: `git merge-tree --write-tree origin/main dc3e332703d48ce3134bc4ea87a7d1d2aba3eef7` exits 0. The roles diff merge-base...origin/main is empty.
- VERSION, the manifest, RELEASE_NOTES and all claim and golden files are untouched. The three-dot diff touches only `dev/programme/delivery/3949.md`, `tools/audit/seat/merge_train.py` and `tools/audit/seat/train.sh`. There is no custom_components/ change.
- Finder's harness: none exists (a proposal, not an audit finding). `_skip_readmit_self_test` is the fixer's instrument, disclosed as such.
- CI: `merge_train.py classify dc3e332703d48ce3134bc4ea87a7d1d2aba3eef7 --pr 3949` read WAIT from 05:49Z to 06:09Z (`pending: gate red: none`, `ev/classify.log`). The poll was stopped once the review blocked on code. No red was read, so no `## Red checks` answer is owed.
