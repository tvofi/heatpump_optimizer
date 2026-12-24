# `policy_reread_check.py`

- `policy_reread_check.py` — says whether a session owes a policy re-read:
  OK when `--stamp`'s instant is later than the newest compaction in
  `--transcript` (Claude `subtype == "compact_boundary"`, or Antigravity
  `transcript.jsonl` / `transcript_full.jsonl` compaction/checkpoint entries
  such as `CORTEX_STEP_TYPE_CHECKPOINT`, `CORTEX_STEP_TYPE_COMPACTION`, or
  `compaction_summary` timed by `timestamp`, `createdAt`, or `metadata`, never
  plain `type == "summary"` or quoted text), else OWED; `--write-stamp`
  records a finished re-read in the format the check reads. When: the sweep's
  step 0 (`sweep_template.md`), after every compaction. Refusal: it fails
  closed -- no stamp, an unparseable one, one ahead of the clock, an unreadable
  transcript, or a non-JSON line naming a compaction/checkpoint marker each
  print OWED, never OK. `--self-test` drives both arms and mutants (`--no-mutants`
  skips mutants).
