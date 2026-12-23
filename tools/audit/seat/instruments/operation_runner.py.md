# `operation_runner.py`

- `operation_runner.py` — symbol-keyed `(module, qualname, state)` actuator
  operation schema, AST discovery, hold/release runner over
  `{idle, partial, boost, dhw_only, post_upgrade, error_exit}`, and migration
  shim for legacy `file:line` `operation.tsv` ledgers. Path:
  `tools/audit/operation_runner.py`. Reuses `tools/audit/enumerate.py` for AST
  traversal and read-only domain filtering; line numbers are informational
  metadata only and never part of cell identity. `run` follows references
  resolved to `(module, qualname)`, reads every key a caller passes to
  `async_arm`, and calls a hold stale-gated when a stale plan skips every way
  the cycle reaches its writer. An `async_cycle` is an error retry or a stale
  release only where its `off` or `stale` can be true, and an
  `async_mode_change` a release only where it can enter `MODE_OFF`. A reference through an untyped object is not
  followed. Commands: `scan`, `run` (exits 1 on unreleased-hold findings,
  `--report-only` exits 0), `migrate` (`--legacy TSV`, JSON or symbol-keyed
  TSV output), `write-seed`, `verify`, and `schema`. Refusal: exit 2 on
  missing or malformed inputs, duplicate keys, `file:line` keys, unknown
  symbols, or a ledger value `schema` does not admit. Its null, planted,
  refactor-invariance, and migration controls run inside `product_reads.py`'s
  wired self-check.
