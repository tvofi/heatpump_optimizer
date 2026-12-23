# `content_guard.py`

- `content_guard.py` — reads what a push publishes: every blob and message its
  commits hold and the remote does not, a line a later commit takes out
  included, for branches and tags alike. What the remote holds is read from the
  tracking refs of branches it still has (`git ls-remote --heads`), so a branch
  deleted there vouches for nothing. Refuses a line that names a host, holds a credential, or a word of
  a withheld list (`--words FILE`, `$HPO_WITHHELD_WORDS`; the word is never
  printed); `--strict` adds addresses and unread archives. Callers:
  `ref_privacy.py guard --commits` (so `body_push.sh`, `handoff_push.sh`,
  `app_push.sh`, `wt_sync.sh`, `bus.sh`), `ref_privacy.py --check` in CI, and
  `state_docs.py` and `roster_edit.py` before their push. `--pre-push` is git's
  own hook and `--install` writes it; `.claude/hooks/session-start.sh` runs
  that in every clone, so a `git push` typed in a cloud seat is read too.
  When: nothing to run by hand; after `pre-push: refused`, rebuild the commits
  without the line and push again. A commit on top still publishes the first.
  Refusal: `CONTENT <class> <path> <n>`, never the text. What it cannot stop:
  `git push --no-verify`, a commit made through the GitHub API, a fork.
  `origin_scan.py` finds those after they arrive.
