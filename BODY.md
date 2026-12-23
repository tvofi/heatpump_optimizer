R12-OWNER-HOME-PATH: what a push publishes is read, on every path. Owner order of 2026-12-23, so exempt from the round's instrument freeze.

- **CODEOWNERS (`@tvofi` approving review required before merge):** `.github/workflows/governance.yml` runs two more self-tests, and `.claude/hooks/session-start.sh` installs git's pre-push hook in each clone.
- **`tools/audit/seat/content_guard.py` (new):** reads each blob and message a push adds, a line a later commit takes out included, for branches and tags. `ref_privacy.py guard --commits` calls it, so each guarded script reads content; `state_docs.py` and `roster_edit.py` call it before their own push; `--pre-push` is git's hook.
- **`ref_privacy.py --check`:** reads each commit of a pull request's branch, not only its final diff.
- **`tools/audit/seat/origin_scan.py` (new), beat row `origin-scan`:** reads each ref that arrives on origin, whoever sent it, and raises one line per hit.
- **`state_docs.py`:** its documents named a `--roster-file` by its full local path. They now carry the file name.
- **Root cause:** `dev/audit/rca/R12-OWNER-HOME-PATH.md`.

A tracking ref vouches for its commits only while the remote still has that branch, so a push costs one `git ls-remote --heads`.

## Head

`760bd7e07932b439063ba5199f3bc133231ad121` (merge base `ed93672c04138000de371b57df5c5c09f228bab3`).

## Mutation proof

Each edit was made in a copy, and the self-test that went red is named:

- `content_guard.py`, a deleted branch vouches again: `what only a branch deleted on the remote still tracks`.
- `content_guard.py`, messages not read: `a commit message`.
- `content_guard.py`, lines the file already held not dropped: `an edit beside an old line of the same file`.
- `content_guard.py`, the hook exits 0: `a line the push adds`, `a line a later commit takes out`.
- `content_guard.py`, the tool-directory exemption removed: `a tool directory under ~ names nobody and passes`.
- `ref_privacy.py`, the branch's commits not read: `a branch whose later commit takes the lines out is refused all the same`.
- `origin_scan.py`, an old finding not carried: `work on top of the leak does not clear it`.
- `origin_scan.py`, a silent remote read as clean: `a remote that does not answer is not a clean pass`.

`beat_jobs_selftest.py` carries one mutant of its own for the new row.

## Null control

- With the hook taken away, the same planted line is sent: `null control: without our hook the same line goes out`.
- While the remote still has the branch, the same commits are sent: `null: the same while the remote has that branch`.
- The same tree built without the bad commits passes `--check`: `null: the same tree built without those commits passes`.
- `ref_privacy.py`'s self-test in an unedited copy of this head: 164 checks, 0 failed.
- `state_docs.py`: the self-test passes at the merge base; with the guard and without the file-name fix it refuses its own documents.

Each control pushes only to a bare repository it makes, with `GIT_ALLOW_PROTOCOL=file`.

## Figures

- `python3 -I tools/audit/seat/content_guard.py --self-test`
- `python3 -I tools/audit/seat/origin_scan.py --self-test`
- `python3 -I tools/audit/seat/ref_privacy.py --self-test`
- `python3 -I tools/audit/seat/ref_privacy.py --check`
- `python3 -I tools/audit/seat/state_docs.py --self-test`
- `python3 -I tools/audit/seat/beat_jobs.py --self-test`

## Red checks

`none` seen: CI has not run on this head. `tools/ci/selftest_closures.json` may need its recorded read for the changed governance step; the absorb job owns that.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
