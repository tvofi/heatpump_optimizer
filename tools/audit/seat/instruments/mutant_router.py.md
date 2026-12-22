# `mutant_router.py`

- `mutant_router.py` — reads `survivors.txt`, `mutation_table.py` text/JSON
  (`survived.json`, `tests/mutation_survivors.json`), or `mutant_run.py --diff`
  outputs, drops triaged-equivalent entries (`survivor_list.TRIAGED` and
  `tests/mutation_ledger/survivor_triage/`), already-pinned rows
  (`tests/mutation_ledger/killed_by/`), and stale file/line/anchor records,
  deduplicates matching txt/JSON rows, optionally filters with
  `--changed-files FILE`, ranks surviving sites by risk (guards, branches,
  boundaries, clamps, control-flow deletions, constants), and emits compact
  Markdown (`--format md`) or JSON (`--format json`) briefs capped at `--top`
  (default 5) per owning module. Fails closed (exit 2) on malformed lines or
  JSON shapes unless `--warn-malformed` is passed; clean/empty input emits 0
  briefs (exit 0). Closes the orphan `survivors.txt` consumer gap
  (`R11-RCA-CLASS-I1`) without automating survivor triage (`ci-autofix.md`).
  `--self-test` covers empty/clean inputs, multi-module top-5 ranking,
  `--changed-files` filtering, malformed fail-closed refusal, dedup/stale/ledger
  filtering, and producer anchor checks.
