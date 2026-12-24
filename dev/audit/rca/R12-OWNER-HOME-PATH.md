# R12-OWNER-HOME-PATH: the push guard read names, and the content went unread

**Trigger event.** Owner order, 2026-12-23: what a push publishes must be
checked mechanically, on every path. The guard existed and passed pushes whose
files it had not opened.

**Named cause.** Two checks shared one name and split the work with a gap
between them.

| check | since | what it reads |
|---|---|---|
| `ref_privacy.py guard` | 2026-10-16 | the ref's name, commit messages, commit identities |
| `ref_privacy.py --check`, in CI and `prepr.sh` | 2026-10-17 | the lines a pull request's diff adds to tracked files |
| `ref_privacy.py body-lines` | later | the text of a comment or a pull request body |
| `plan_public.py`, `wt_sync.sh` | their own rows | the page's allowed fields; the ref's slug |

Nothing read the files of a push that is not a pull request: evidence trees on
the bus refs, handoff bodies, worktree snapshots, a cloud seat's direct
`git push`. Nothing read a line that one commit adds and a later commit of the
same branch removes, because the final diff does not show it. The guard's own
page named the first gap under "what it does not catch"; no work was opened on
it.

**Process state: (c)**, followed and not effective. Each pusher called the
guard, as the registry demands, and `--check` proved that it did. The registry
proves the call, not what the call reads. For a direct push from a cloud seat
the state is **(a)**: no process existed.

**Cost test.** Benefit: one miss costs an owner order, a scan of every ref (19k
refs, 157k file versions, about 7 minutes of one core) and hours of a seat's
time. Cost: 1 to 4 s for each push, measured on nine live worktrees and one
branch of 25 files; one scan row of 900 s that reads only refs that moved; no
CI job added. Pays at the first occurrence.

**Countermeasure.**

1. `content_guard.py` reads each blob and message a push adds. `guard
   --commits` calls it. `state_docs.py`, `roster_edit.py`, `ci_probe.py`,
   `cloud_dispatch.py` and `stamp.py` call it before their own push. `--check`
   enumerates: each file `PUSHERS` calls `guarded` must read content, or stand
   in `UNREAD` with the reason its push holds nothing to read. The registry had
   proved the call alone, and four guarded pushers passed it without reading.
   A push that appends to a ref on origin is judged over that ref's tip
   (`bus.sh`, `body_push.sh`, `state_docs.py`, `roster_edit.py`,
   `cloud_dispatch.py`): such a ref only grows, so judged over main it would
   refuse every later push for a line none of them can take back. That line is
   the scan's to report.
   Each of the five leases its push on the tip it was judged over
   (`--force-with-lease=<ref>:<tip>`, an empty tip for a new ref): a plain push
   onto a ref deleted since would make it again, with every line the deletion
   took back. `roster_edit.py` and `roster_sync.py` drop the tracking ref of a
   branch origin no longer has, so no edit is built on it.
2. `content_guard.py --install` writes git's pre-push hook; the session-start
   hook runs it in each clone, as it does the merge drivers. A push typed by
   hand, in a cloud seat too, is read. Tags are read like branches: a clone
   that fetched a tag before it was cleaned holds the old object under the same
   name. Only what a branch of the remote is at now vouches; a tracking ref alone
   does not, since its branch may be gone or rebuilt. A checkout older than the
   guard is judged by the copy `origin/main` holds.
3. `ref_privacy.py --check` reads each commit of a pull request's branch, not
   only its final diff.
4. `origin_scan.py`, beat row `origin-scan`, reads each ref that arrives on
   origin, whoever sent it. A ref moved anywhere but forward is judged against
   main alone, so an older tip that still leaks is named again.

**Demonstrated.** Each part runs both controls against a bare repository it
makes itself, with `GIT_ALLOW_PROTOCOL=file` so that no test can reach a
network: the planted line refused, the same push without it sent, and the
planted line sent once the hook is gone. A test that pushes and does not set
that variable is the defect to look for in review.

**The pull request's own reds.** `instrument-self-tests` and `closures` were red
on #4899 for three review rounds before a round named them. Cause: a new module
that `ref_privacy.py` imports travels with it, and three readers of that fact
were not told: the harness that copies the guard into a scratch tree, the
wave-script job's restore list, and `tests/closure.py`'s `INERT_EXCEPT`, without
which no re-record of the scripts that read it is accepted. Its self-tests
also built repositories with a raw `git init`, and the changed step's recording
was stale. Process state **(b)**: each has a check that runs on a seat
(`throwaway_git.py --check`, `agreement_py.py --restore`, `selftest_scope.py
static`, `owner_only_channel.py`), and the rounds ran the changed files' own
self-tests alone. No new detector: those checks name every one of these sites in
seconds. `selftest_scope.py select --base origin/main` names the steps a diff
reaches, and a diff that adds a file under `tools/` reaches all of them.

**What stays possible.** `git push --no-verify`, a commit made through the
GitHub API, a fork's pull request and a push from a clone where neither the
checkout nor `origin/main` has the guard are found by the scan, within one row
interval, after they are public. A host's name in a form no class describes
passes everything.
