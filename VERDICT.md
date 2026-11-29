Fix review: blocked 3e1de5b09c27fbb6cca3475671136eedd86620da closures-phantom: tests/closures.json still lists the deleted dev/programme/carries/carry-3881.json under tests/entities.py, which tests/closure.py check refuses as PHANTOM

bus-nonce: 062ee47838323d47be5dc60b169d42c4

## Block

- Commit 8e0dcda906 deletes `dev/programme/carries/carry-3881.json`. Its message says "Drops its tests/closures.json entry", and the body says the same ("plus deleting ... and its `tests/closures.json` line"). The commit touches only the carry file. `tests/closures.json:2054` still lists `dev/programme/carries/carry-3881.json` in the `tests/entities.py` closure at this head. `tests/closure.py check`, the step `tests.yml` runs as "Fail if tests/closures.json under-approximates", applies its #1310 existence rule to the committed table and refuses this:
  - at the head: `PHANTOM: a committed closure lists a file that does not exist; ... tests/entities.py: dev/programme/carries/carry-3881.json ... python3 tests/closure.py prune` (ev/closure-check-head.txt).
  - null control at merge base 456613c0cf (file present): no PHANTOM; the command gets past the table check to `closure: no fresh recordings to check against` (ev/closure-check-base.txt; both runs used an empty --in-dir, so only the phantom check separates them).
  The repair is mechanical: run `python3 tests/closure.py prune` on the branch, or remove that one line, then re-run `closure.py check` to show no PHANTOM.

## Evidence

- Round: first round, so the review covers the whole three-dot diff `456613c0cf...3e1de5b09c` (3 files: the roster, the carry-3881 delete and the delivery row).
- Role contract check: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- Roster claim: the head blob of `dev/programme/rosters/wave-r11-groups.json` (dd06e7d4e9) is identical to `origin/handoff/audit-r11-roster` at c67a91412b and to fdd8b9110b. Main's blob is a361aacfe9.
- `grep -c PINS-sysid` on the roster: 4 at the head and 0 at the merge base, which matches the body.
- Carry resolution, with a null control: a probe body holding `Carry: #3921` gives `CARRY-AUDIT: ... 1 routed, 0 bad destination(s)` at the head. At the merge base it gives `BAD-DEST ... #3921 has no owner`.
- brief_lint: `TOTAL: 0 error(s) across 41 file(s)` at the head and `TOTAL: 0 error(s) across 42 file(s)` at the base, which matches the body (ev/brief-lint-*.txt).
- Mutation analogue: restoring carry-3881.json at the head gives `TOTAL: 1 error(s) across 42 file(s)`, `issue 3881 already has a live roster group (... R11-CARRY-D0-CONTINUATION)`. Deleting the file is therefore required, not vacuous (ev/brief-lint-mutant-restore-carry-3881.txt).
- Verbatim claim: the R11-CARRY-D0-CONTINUATION carry entry (roster line 8176) reproduces carry-3881.json's from, effect, control, remeasure and brief fields word for word.
- VERSION, the manifest and RELEASE_NOTES.md: the three-dot diff over them is empty.
- Merge with main: `git merge-tree --write-tree origin/main <head>` exits 0 (ev/merge-tree.txt).
- CI: `merge_train.py classify` printed `WAIT 3e1de5b09c27fbb6cca3475671136eedd86620da pending: gate red: none` (ev/classify.txt). I did not wait for green because this block stands on a local, deterministic check, whatever the CI state. The review packet's `introduced-red` refusal was the unreadable signal for a queued `instrument-self-tests` job, not a red.
- Finder's harness: none named. The PR is a data-only roster landing.
