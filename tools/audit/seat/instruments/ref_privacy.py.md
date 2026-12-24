# `ref_privacy.py`

- `ref_privacy.py` — the one owner of what a push may say about the host
  (#2310): `slug <path>` names a local path for a ref (`<root>-<rest>` under
  a named root, else `ext-<leaf>-<hash>`); `guard --ref R [--message M]
  [--commits REV [--over BASE] [--adopt-email ADDR] -C DIR]` refuses a ref name or commit message carrying the
  home directory, an account name (excluding generic tool-runtime names like
  `antigravity` while keeping their home directory protected), the uid, a
  session temp root, a host path, an owner-only id, or a user-scoped tool
  directory (`local-tool-path` for `.gemini` config/brain or host-local Claude
  state, while permitting tracked `.agents/` and `.claude/` repo paths), or a
  message carrying a tool's attribution, or an author or committer email outside
  the numbered-noreply grammar (`unnumbered-email`; `--adopt-email` admits one
  outside author) (exit 3, the class named, the text not echoed); `--commits`
  reads what the push publishes first, `--over BASE` every commit REV adds over
  BASE; what the commits hold is read by `content_guard.py`; `--check` refuses a tracked file with a push site its `PUSHERS`
  registry does not name, and a `guarded` entry that calls no guard, or
  that neither reads what it publishes nor says why in `UNREAD`. When:
  before every push an instrument composes; a new pusher registers in `PUSHERS`
  in the same diff. Refusal: a push that would publish the host never runs.
  `--self-test` times ATTRIBUTION on cases walked out of each expression's own
  repeated classes; regex syntax that walk does not read refuses, so extend
  `_repeated_classes` with it, and `policy_lint.mjs`'s `backtrackingCases`.
