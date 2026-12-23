R12-OWNER-HOME-PATH: what a push publishes is read, on every path. Owner order of 2026-12-23, so exempt from the round's instrument freeze.

- **CODEOWNERS (`@tvofi` approving review required before merge):** `.github/workflows/governance.yml` runs two more self-tests, and `.claude/hooks/session-start.sh` installs git's pre-push hook in each clone.
- **`tools/audit/seat/content_guard.py` (new):** reads each blob and message a push adds, a line a later commit takes out included, for branches and tags. `ref_privacy.py guard --commits` calls it, now from `bus.sh` too; `state_docs.py`, `roster_edit.py`, `ci_probe.py`, `cloud_dispatch.py` (both pushes) and `stamp.py` call it before their own push; `--pre-push` is git's hook.
- **Enumeration rule:** `ref_privacy.py --check` lists every tracked file with a push site; each one `PUSHERS` calls `guarded` must read content, or stand in `UNREAD` with the reason its push holds nothing to read. Three stand there: `heartbeat.sh` and `prepr_receipt.py` push a commit on the empty tree, `prune_refs.py` tags commits the remote holds. Run at `553bac30` the rule refuses exactly `bus.sh`, `ci_probe.py`, `cloud_dispatch.py` and `stamp.py`.
- **`ref_privacy.py --check`:** reads each commit of a pull request's branch, not only its final diff.
- **`tools/audit/seat/origin_scan.py` (new), beat row `origin-scan`:** reads each ref that arrives on origin, whoever sent it, and raises one line per hit. A ref moved anywhere but forward is judged against main alone. A pass is bounded, goes on where the last ended, and says how many refs are left.
- **`session-start.sh`:** prints `push guard: NOT INSTALLED` and the reason when a clone keeps a pre-push hook of its own.
- **`state_docs.py`:** its documents named a `--roster-file` by its full local path. They now carry the file name.
- **Root cause:** `dev/audit/rca/R12-OWNER-HOME-PATH.md`.

Only what a branch of the remote is at now vouches for a commit, so a push costs one `git ls-remote --heads`. A tracking ref whose branch is gone or was rebuilt vouches for nothing.

## Head

`bab690e1ca7cd51a6f47c05df3d91f0d03223bb5` (merge base `d92805c868dc0cd558f0b95c643a9781fc9f41a7`).

## Mutation proof

Each edit was made in a copy, and the self-test that went red is named:

- `content_guard.py`, a tracking ref vouches again: `what only a branch deleted on the remote still tracks`, `the old commits of a branch rebuilt on the remote, still tracked here`.
- `content_guard.py`, the pushed ref's remote sha not known: `work on a remote commit no ref here holds, under that branch`.
- `content_guard.py`, file names not judged: `a file whose name alone is the finding`.
- `content_guard.py`, a refused path echoed: `a refused path is withheld, not echoed`.
- `ref_privacy.py`, the registry does not ask for content: `a guarded file that reads no content and states no reason is refused`.
- `ref_privacy.py`, one reading call clears the file: `one guard call of two without --commits is refused`.
- `ci_probe.py`, the commits unread: `push refuses a commit whose file names a host, before any API write`.
- `stamp.py`, the commit unread: `content: a stamp commit holding a host's path is undone, named, and pushes nothing`.
- `origin_scan.py`, a moved ref vouched for by its old tip: `a branch whose clean top commit is amended still publishes the leak and is still named`, and the same for one moved back.
- `origin_scan.py`, the cursor ignored: `... and the next goes on behind it, though the first has moved again`.
- `origin_scan.py`, the backlog not said: `a pass out of budget judges nothing and says how many are left`.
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
- `ref_privacy.py`'s self-test in an unedited copy of this head: 168 checks, 0 failed.
- The new reads refuse none of 43 pushes already made: the last 8 stamps, 25 dispatch refs and 10 review refs.
- `state_docs.py`: the self-test passes at the merge base; with the guard and without the file-name fix it refuses its own documents.

Each control pushes only to a bare repository it makes, with `GIT_ALLOW_PROTOCOL=file`.

## Figures

- `python3 -I tools/audit/seat/content_guard.py --self-test`
- `python3 -I tools/audit/seat/origin_scan.py --self-test`
- `python3 -I tools/audit/seat/ref_privacy.py --self-test`
- `python3 -I tools/audit/seat/ref_privacy.py --check`
- `python3 -I tools/audit/seat/state_docs.py --self-test`
- `python3 -I tools/audit/seat/beat_jobs.py --self-test`
- `python3 -I tools/audit/seat/ci_probe.py --self-test`
- `python3 -I tools/audit/seat/cloud_dispatch.py --self-test`
- `python3 -I tools/release/stamp.py --self-test`
- `bash tools/audit/seat/bus.sh --self-test`
- `bash .claude/hooks/session-start.sh --self-test`

## Red checks

`none` seen: CI has not run on this head. `tools/ci/selftest_closures.json` may need its recorded read for the changed governance step; the absorb job owns that.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
