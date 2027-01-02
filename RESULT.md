Fix review: merge 636bd5f6d89733390a67c7fd48571eb993b5b008

# Review of R13-BETA-CHANNEL, round 2: the delta 00578b1271..636bd5f6d8

The delta is one file, tools/release/stamp.py; the functions that changed are `notes_section`, `trial_run` and the self-test's `_stamp_run_rows`. main (33fe6194ce) merges cleanly.

## Blocking finding of round 1: resolved
Planted by me one at a time, whole `--self-test` each time; the unchanged file passes.
- push_always: killed by "without --push nothing is pushed".
- push_nokey: killed by "the push carries the key arguments and does not force". Dropping only the host file is killed by the same row.
- push_force: killed by the same row.
Also killed: heading compared stripped; second check removed, made `>`, blind to tags, blind to main's VERSION, without its fetch; message removed.
One survivor, not blocking: the "local tag counts as taken" line printed after a `--push` too (`if not args.push` made `if True`). It changes one printed line, no tag and no push.

## Notes 1 to 3: answered
1. Exact heading. No existing heading breaks it: all 59 `## v` headings of main's RELEASE_NOTES.md get the same answer from the old and the new comparison, and no `## v` heading in that file's history was ever added with a trailing blank. The planned `## v12.0.1` heading is exact.
   A regular `--bump patch --push` with the planned v12.0.1 notes was run on main's stamp.py and on the head merged into main, each with its own bare remote: both stamp v12.0.1 and push the tag. The stamped trees are equal outside this branch's own files, RELEASE_NOTES.md included. So this does not stop the v12.0.1 stamp if it merges first. A heading with a trailing blank would now be refused (rule 4, nothing written); before, `release.yml` would have refused it after the tag was out.
2. The race, on throwaway bare remotes, with the other stamp run by a second clone between the trial's checks and its push:

| what lands | result |
|---|---|
| v12.1.0, reviewed commit 00578b1271 (control) | both tags out: the finding reproduces |
| v12.1.0, head | refused, no trial tag at origin or locally |
| only main's VERSION 12.1.0, tag not out yet | refused |
| only the tag v12.1.0 | refused |
| a higher tag, v13.0.0 | refused |
| lower v12.0.1 | trial goes out |
| nothing | trial goes out |
| the same trial number | push refused by git, origin's tag unchanged |
| origin unreachable at the second read | stops with a git error, nothing pushed or tagged |
| v12.1.0 after the second read | both tags out: the remaining window is the one push |

3. Without `--push` the run prints `git tag -d v12.1.0-beta.1`. Followed as printed, the same number then goes out with `--push`; not followed, the run asks for beta.2 as before.

## Notes, not blocking
1. Note: round 1's note 4 is still owed, and by this group: the sentence is in lines this branch adds (README.md "To go back" and `trial_notes`), and it is not true for two cases. Checked in the code: a learning file from a newer store version is kept and not overwritten (`store.py` `keeps_document`), so after going back learning is not saved until that file is restored or deleted; a newer `CONFIG_ENTRY_VERSION` makes `async_migrate_entry` return False, so the integration does not load. The body names the gap but its Forward-carry says none, so nobody holds it. It is due before the first trial is cut, not before the merge. Cheapest: one text commit on this branch before the pull request opens, since it waits for v12.0.1 anyway; that head then needs only a delta read. Proposed for both places, in place of "that part then starts again, unless you restore the backup":
   "Then what it learns may not be saved, or the integration may not start, until you restore the backup."
   Carry: R13-BETA-CHANNEL
2. Note: when a lower regular version lands mid-run, the trial's notes name the version before it as the way back (v12.0.0, not v12.0.1). It still is a regular version that installs.
   Carry: dismissed: needs a patch stamp within the seconds of one run
3. Note: the last row of the table: git offers no push conditional on another ref, so a window of one push stays.
   Carry: dismissed: one operator cuts both

## How it was measured
Gate, disposition check and content check were stubbed in my own driver; the key push address was made unusable and origin was checked to be a local folder. The planned v12.0.1 notes, with a line added naming the two newest merges, served as the notes text in every run. No real key, no tag or stamp pushed to GitHub.

## Not checked
The scoped gate and tests/structure.py (the fixer reports both pass), the range's red history, a real pre-release on GitHub.
