# `content_guard.py`

- `content_guard.py` — reads what a push publishes: every blob and message its
  commits hold and the remote does not, a line a later commit takes out
  included, for branches and tags alike. What the remote holds is what
  `git ls-remote --heads` says its branches are at now, so a branch deleted or
  rebuilt there vouches for nothing it no longer holds. Refuses a line that names a host or holds a credential;
  `--strict` adds addresses and unread archives. Callers:
  `ref_privacy.py guard --commits` (so `body_push.sh`, `handoff_push.sh`,
  `app_push.sh`, `push.sh`, `wt_sync.sh`, `bus.sh`), `ref_privacy.py --check` in CI, and
  `state_docs.py`, `roster_edit.py`, `ci_probe.py`, `cloud_dispatch.py` and
  `stamp.py` before their push. `ref_privacy.py`'s `UNREAD` names the pushers
  that read nothing, and why. `--pre-push` is git's
  own hook and `--install` writes it; `.claude/hooks/session-start.sh` runs
  that in every clone, so a `git push` typed in a cloud seat is read too, and
  prints `push guard: NOT INSTALLED` where the clone keeps a hook of its own.
  When: nothing to run by hand; after `pre-push: refused`, rebuild the commits
  without the line and push again. A commit on top still publishes the first.
  Refusal: `CONTENT <class> <path> <n>`, never the text. What it cannot stop:
  `git push --no-verify`, a commit made through the GitHub API, a fork.
  `origin_scan.py` finds those after they arrive.
