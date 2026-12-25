# `session_yield.py`

- `session_yield.py` — decision 0018 section 3's three session reads
  (R11-NO-READ-BUILDERS-C, part C of the R11-PRE-NO-READ-BUILDERS design):
  loads per rule (card E11-N-RULE-YIELD), each instrument refusal with its
  outcome (card E11-N-INSTRUMENT-YIELD), and a run line per Workflow call
  (card E11-N-GATE-CAUSE). It walks the transcripts through
  `token_ledger.sessions()`, subagent files included, and writes nothing. Its
  rules and null controls are the script's docstring; the command is:

      python3 -I tools/audit/seat/session_yield.py [--projects <claude project dir> ...] \
        [--cloud-projects <dir> ...] [--agy-brain <antigravity brain dir> ...] \
        [--cloud-telemetry <file-or-dir> ...] [--cloud-repo <checkout> [--cloud-ref cloud-telemetry]] \
        [--since ISO] [--until ISO] [--repo <checkout>]

  A refusal is an attributed non-zero exit (Claude `Bash` or Antigravity
  `run_command` / `CORTEX_STEP_TYPE_RUN_COMMAND`) or a hook denial (`PreToolUse:`,
  `BeforeTool:`, `agy_hook_bridge:`), never a wording; `usage`, `crash`,
  `not-run`, `killed`, `deferred`, `unread`, `masked` and `marked at exit 0` are
  scope rows beside it, each counted. Antigravity edits (`replace_file_content`,
  `write_to_file`, etc.) resolve `outcome=fix`, and successful `view_file` reads
  of tracked rules count as rule loads. `--cloud-telemetry` and `--cloud-repo`
  load strictly validated count-only `yield.json` records published by
  `token_ledger.py publish-cloud` (no refusal line text, commands, or workflow
  names), emitting `refusal-count` lines when present. A class given no
  directory (or an absent `--agy-brain` / `cloud-telemetry` ref) prints
  `NO-READ`, never 0. `--self-test` verifies Claude, Antigravity, and cloud
  count-only fixtures plus mutants (`--no-mutants`).
