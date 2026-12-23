R12-OWNER-HOME-PATH: what a push publishes is read, on every path. Owner order of 2026-12-23, so exempt from the round's instrument freeze.

- **CODEOWNERS (`@tvofi` approving review required before merge):** `.github/workflows/governance.yml` runs two more self-tests, and `.claude/hooks/session-start.sh` installs git's pre-push hook in each clone.
- **`tools/audit/seat/content_guard.py` (new):** reads each blob and message a push adds, a line a later commit takes out included, for branches and tags. `ref_privacy.py guard --commits` calls it, now from `bus.sh` too; `state_docs.py`, `roster_edit.py`, `ci_probe.py`, `cloud_dispatch.py` (both pushes) and `stamp.py` call it before their own push; `--pre-push` is git's hook.
- **Enumeration rule:** `ref_privacy.py --check` lists every tracked file with a push site; each one `PUSHERS` calls `guarded` must read content, or stand in `UNREAD` with the reason its push holds nothing to read. Three stand there: `heartbeat.sh` and `prepr_receipt.py` push a commit on the empty tree, `prune_refs.py` tags commits the remote holds. Run at `553bac30` the rule refuses exactly `bus.sh`, `ci_probe.py`, `cloud_dispatch.py` and `stamp.py`.
- **Append rule:** a push that puts a commit on the tip of its own ref on origin is judged over that tip, so a line the ref already publishes refuses no later push, and a new one is refused. The class is each `guarded` file outside `UNREAD`, by the parent its pushed commit gets: `bus.sh`, `body_push.sh` (the body and the kept refused body), `state_docs.py` and `roster_edit.py` appended and were judged over main, closed here; `cloud_dispatch.py` already read over its tip; `app_push.sh`, `push.sh`, `ci_probe.py`, `wt_sync.sh` and `stamp.py` push commits their author can rebuild, and stay judged over main.
- **`ref_privacy.py --check`:** reads each commit of a pull request's branch, not only its final diff.
- **`tools/audit/seat/origin_scan.py` (new), beat row `origin-scan`:** reads each ref that arrives on origin, whoever sent it, and raises one line per hit. A ref moved anywhere but forward is judged against main alone, and one moved to a commit already judged takes what was found there, or nothing. A pass is bounded, goes on where the last ended, and says how many refs are left.
- **`session-start.sh`:** prints `push guard: NOT INSTALLED` and the reason when a clone keeps a pre-push hook of its own. Its self-test installs the guard in a throwaway clone and leaves this clone's hook as it was.
- **A checkout without the guard:** the hook runs the copy `origin/main` holds; with none there either it says `nothing was judged` and passes.
- **`state_docs.py`:** its documents named a `--roster-file` by its full local path. They now carry the file name.
- **Root cause:** `dev/audit/rca/R12-OWNER-HOME-PATH.md`.

Only what a branch of the remote is at now vouches for a commit, so a push costs one `git ls-remote --heads`. A tracking ref whose branch is gone or was rebuilt vouches for nothing.

## Head

`b5bc7cb2fd69127e6143941a6455c8f58ff97e3f` (merge base `d92805c868dc0cd558f0b95c643a9781fc9f41a7`). It adds the repair of the second review to `bab690e1ca7cd51a6f47c05df3d91f0d03223bb5`.

## Mutation proof

Each edit was made in a copy, and the self-test that went red is named. The first eight are this repair's; the first four are the repair's own revert.

- `bus.sh`, no `--over`: `a clean round is sent over an earlier round that holds an address`.
- `body_push.sh`, no `--over` on either guard: `a clean body is sent over a body that held an address`, `... and a refused one is kept over a kept body that held one`.
- `state_docs.py`, judged over main: `over a state that holds an address, a clean one is sent`.
- `roster_edit.py`, judged over main: the self-test stops on the refused clean edit (`CONTENT email old.log`), rc 1.
- `origin_scan.py`, the old finding kept on a move to a judged commit, or findings looked up while refs trade commits: `a branch rebuilt on a commit judged clean under another name is cleared, and the leak it left is named where it went`.
- `content_guard.py`, main's older tip does not vouch: `work on main as this clone last fetched it, main's own history not charged`.
- `content_guard.py`, main's tracking ref vouches when the remote has no main: `null: the same when the remote has no main`.
- `session-start.sh`, its self-test free to install here: `this clone's own pre-push hook is as it was`.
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

`mutant_run.py --probe --diff bab690e1...HEAD`:

```
PROOF tools/audit/seat/state_docs.py:663 LINE_REVERT: killed by tools/audit/seat/state_docs.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/seat/roster_edit.py:1429 LINE_REVERT: killed by tools/audit/seat/roster_edit.py, which the diff changed; green on the head and on an inert edit
```

`beat_jobs_selftest.py` carries one mutant of its own for the new row.

## Null control

- Over a ref that holds an address, a push that adds one is still refused, in `bus.sh`, `body_push.sh`, `state_docs.py` and `roster_edit.py`.
- From a checkout without the guard: a leak is refused while `origin/main` holds the guard, clean work is sent, and the same leak is sent when main has no guard.
- The second review's own harness (`ev/bus_wedge.sh`, `ev/probe.py` of `probe/pre-4899-bab690e1`), unchanged. At `bab690e1` a clean round over one that holds a scratch root or an address is refused, and R1 names a rebuilt branch; at this head both rounds are sent, R1 is clean, and a round that adds an address is refused at both.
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
- `bash tools/audit/seat/bus.sh --self-test` (275 checks, 0 failed; 6 failed with the new arms and no fix)
- `bash tools/audit/seat/body_push.sh --self-test`
- `python3 -I tools/audit/seat/roster_edit.py --self-test` (329 checks, 0 failed)
- `bash .claude/hooks/session-start.sh --self-test`

## Red checks

`none` seen: CI has not run on this head. The scoped gate names four scripts (`class_ratchet.py`, `doc_claims.py`, `entities.py`, `harness_headers.py`); all four exit 0 here. `tools/ci/selftest_closures.json` may need its recorded read for the changed governance step; the absorb job owns that.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
