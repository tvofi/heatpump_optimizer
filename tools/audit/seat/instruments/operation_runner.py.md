# `operation_runner.py`

- `operation_runner.py` — symbol-keyed `(module, qualname, state)` actuator
  operation schema, AST discovery, state-machine hold/release runner over
  `{idle, partial, boost, dhw_only, post_upgrade, error_exit}`, and migration
  shim for legacy `file:line` `operation.tsv` ledgers. Path:
  `tools/audit/operation_runner.py`. Reuses `tools/audit/enumerate.py` for AST
  traversal and read-only domain filtering; line numbers are informational
  metadata only and never part of cell identity. Commands: `scan`, `run`
  (exits 1 on unreleased-hold findings, `--report-only` exits 0), `migrate`
  (`--legacy TSV`, JSON or symbol-keyed TSV output), `write-seed`, `verify`,
  and `schema`. Refusal: exit 2 on missing or malformed inputs, duplicate keys,
  `file:line` keys, invalid lifecycle states, or unknown symbols. Its null,
  perturbation, refactor-invariance, and migration controls run inside
  `product_reads.py`'s wired self-check.
