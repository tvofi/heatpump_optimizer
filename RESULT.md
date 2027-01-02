Fix review: request-changes 430714481c99de2eef2e303b38a328775a0bb54e
Fix review: request-changes 9405a4779625f7da7a8100054624f0259c69d13e

# review-r13-ci-time-1-2 (base 496db1b2b4; both heads merge cleanly into main 8cc5845e0b; nothing ran on GitHub)

**Part 1 blocks on one point. Part 2's own diff has no fault; its head is refused only because it contains part 1.**
**Does every check still run?** Yes: 75 jobs and 551 steps at base, part 1 and part 2, with the same conditions and needs. Part 1 edits 7 steps, part 2 the comment in one (`harness/jobs.py`). The point below is a check that runs and sees nothing.

## Blocking, part 1: a failed fetch of an old file reads as "no such file"
- **`pr-contract`:** a planted cap raise the body does not name gives rc 1 in a full checkout and with the host answering, and **rc 0 "the diff raises no cap"** with the host silent (`harness/oldread_silent.sh`; `_show`, `tools/policy/budget_raise_gate.py:770`). The separate `budget-raise-gate` keeps its full checkout, so this raise would still be stopped there.
- **`closure-scope`:** `git diff | git hash-object` has no `pipefail`, so a failed fetch gives the hash of an empty diff as the key of the last green proof. `lane_skip.py` never compares the diff stored in the proof: given one saved for another diff on the same base, it answers SKIP for `fast`. That needs a failed fetch at two heads of one branch on one base: rare, but it skips tests and stays green.
- **Autofix commits:** `policy_lint.mjs:7438` takes a failed `--numstat` as "adds no lines" (git's failure run, the lint's answer read).
- **The approved design (22f390a43c, point 4 and the 1b row) asked for this guard:** a last step that reddens the job when git failed to fetch any old file (`tools/ci/oldread.py`), and `_show` raising. Neither is in the branch, and no reason is given.
- **Repair:** add both, and `pipefail` in that step; or take the filter out and merge the coverage half alone.
  Carry: R13-OWNER-CI-TIME

## Tried, and held
- **Coverage:** `features_inputs`, three runs each, Python 3.13, coverage 7.18.0: the same 23217 lines in all six, none lost or gained; 102-113 s before, 60-77 s now. `entities` was not compared. A missing, empty or `{}` coverage file is rc 1. The artifact hand-over is not in the diff; a file from another head was not tried.
- **Lanes, whole roster (46 scripts, 2 shards, recording stubbed):** each script ran once. Killed lane, refused script, dropped unit, no lane count: rc 1, no receipt. Shard missing, doubled, without receipt, of another tree, or with an emptied, lost or foreign recording: join refused. Shard re-run alone: joined.
- **Recorded time NaN, infinite, negative, 0, text, 1e300 or none, and a new script:** every script still planned once; the new one starts 5th or 6th of 15.
- **`--seccomp-bpf`:** the same files and reads for four scripts; `card_drift.mjs` fails here under both.
- **Mutants:** 4 in part 1 and the strace flag, 4 in part 2: all caught. `entities` has one more red, on the base too: `D16.md` is over its token cap.

## Notes
- **A script that doubles:** the queue helps little when it is the longest (shard 1: 64.3 to 63.0 min; 2: 63.3 to 61.3, modelled). No check names it; its time is only re-recorded at the next recording that is committed.
  Carry: dismissed: no check is lost, and the shard plan follows the new time
