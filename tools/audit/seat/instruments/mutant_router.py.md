# `mutant_router.py`

- `mutant_router.py` — reads `survivors.txt`, `mutation_table.py` text/JSON
  (`survived.json`, `tests/mutation_survivors.json`), or `mutant_run.py --diff`
  outputs, drops triaged-equivalent entries (`survivor_list.TRIAGED`, by file,
  line and operator, and `tests/mutation_ledger/survivor_triage/`),
  already-pinned rows (`tests/mutation_ledger/killed_by/`, unless the input
  itself says `PIN NOT REPRODUCED`), and stale file/line/anchor records (a
  site the checkout no longer draws; `--no-stale-check` keeps them, and then
  a `--diff` row is matched to no ledger row),
  deduplicates matching txt/JSON rows, optionally filters with
  `--changed-files FILE`, ranks surviving sites by risk (guards, branches,
  boundaries, clamps, control-flow deletions, constants), and emits compact
  Markdown (`--format md`) or JSON (`--format json`) briefs capped at `--top`
  (default 5) per owning module. A `--diff` row's text is shown as `mutated to`
  beside the source line, and the sites a run judged neither way (`SKIP`,
  `NOT RUN`, `TAIL CUT`, `FORKCAP`, `HAND-OWED`) are counted as `unmeasured`.
  Fails closed (exit 2) on malformed lines or JSON shapes, on a spec-mode
  `SURVIVED <name>`, which names no site, and on a run that reached no verdict
  (`REFUSED`, `INCONCLUSIVE`, `BASELINE FAILS`), unless `--warn-malformed` is
  passed; clean/empty input emits 0
  briefs (exit 0). Closes the orphan `survivors.txt` consumer gap
  (`R11-RCA-CLASS-I1`) without automating survivor triage (`ci-autofix.md`).
  `--self-test` covers empty/clean inputs, multi-module top-5 ranking,
  `--changed-files` filtering, malformed fail-closed refusal, dedup/stale/ledger
  filtering, and every line the producers' own `print` calls and report helpers
  emit in the table, `--pin-killed` and `--diff` modes.
