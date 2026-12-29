# `token_ledger.py`

- `token_ledger.py` — decision 0018 section 2's token ledger: every usage field
  of every seat, apart, keyed by group, role, dimension, model and seat
  (R11-PRE-TOKEN-LEDGER; the process convergence audit d5d7ff81, section 6 row
  a4). Its rules and null controls are the script's docstring; the commands are:
  - **The key a dispatch writes** (`cloud_dispatch.render` ends the seat line, the
    first after the role's constant block and its `SEAT_MARKER` line, of every cloud
    event with it, the published stub included; a local spawn writes
    it as its brief's first line, which no rule checks, so an unkeyed spawn's row
    is `seat=-` and `check_scopes.py --round` prints its refusal unread):

        python3 -I tools/audit/seat/token_ledger.py header --role <role> --group <G> --model <m> \
          [--dimension <D>] [--seat <name>]

  - **The ledger** (the beat's `scorecard` row runs it daily before
    `round_metrics.py produce`, into the file `round_metrics.py`'s `tokens`
    line reads):

        python3 -I tools/audit/seat/token_ledger.py collect [--projects <claude project dir> ...] \
          [--agy-brain <antigravity brain dir> ...] \
          [--cloud-repo <checkout> [--cloud-ref cloud-telemetry] [--cloud-yield-out <state>/scorecard/cloud-yield.json]] \
          --out <state>/scorecard/tokens.tsv

    Reads Claude `--projects` sessions, Antigravity `--agy-brain` conversation
    logs (`transcript_full.jsonl` preferred over `transcript.jsonl`), and
    optional `--cloud-repo` `refs/heads/cloud-telemetry` entries (via a scratch
    repo, leaving `<checkout>` refs untouched), attributing keys from either
    `Seat key:` or `HPO_SEAT_KEY` in the first user turn and extracting
    Anthropic `usage` or Gemini `usageMetadata`. Unrecorded cache fields stay
    numeric `0` with `telemetry=partial:absent=<fields>` (surfacing in
    `summary`), zero-usage sessions emit no fake `0` row, and an absent
    `--agy-brain` directory or absent/unreadable `cloud-telemetry` ref is left
    unread (`--projects` still refuses when missing). Invalid remote entries are
    skipped without corrupting valid rows; until a cloud row lands in the
    window, `round_metrics`' `tokens` line prints unread, never a partial.
  - **Cloud seat exit publish** (no transcript content beyond usage counts and
    `session_yield.py`'s count-only `yield.json`, pushed through
    `cloud_dispatch.publish_tree_updates` under `ref_privacy.refusal`). The
    session is named by a hashed key (`h-` and 16 hex digits) in the path, the
    rows and the commit message; a publish that would carry the raw id anywhere,
    or a mail-shaped label, is refused:

        python3 -I tools/audit/seat/token_ledger.py publish-cloud [--projects <dir> ...] \
          [--agy-brain <dir> ...] [--session-id "$CLAUDE_CODE_SESSION_ID"] [--repo <checkout>] \
          [--ref cloud-telemetry]

  - **Each field apart, per seat class and role:**

        python3 -I tools/audit/seat/token_ledger.py summary --ledger <state>/scorecard/tokens.tsv \
          [--since ISO] [--until ISO]

  - **Importable:** `sessions(dir)` yields each session's id, its own
    transcript and its subagent transcripts for Claude or Antigravity trees;
    `fetch_cloud_telemetry(repo_dir, ref)` reads `refs/heads/<ref>` from a
    scratch repo; `--self-test` verifies synthetic fixtures, cloud publish/collect
    privacy controls, and mutants (`--no-mutants`).
