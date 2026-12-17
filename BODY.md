R11-SHARED-LIST-FRAGMENTS part K1: each script's recorded `{seconds, rc}` leaves the shared `recorded` table in `tests/closures.json`. It now lives in one file per script, `tests/closures_recorded/<script>.json`. Two branches that record different scripts then write different paths.

- One reader and one writer, both in `tests/closure.py`, the table's owner: `recorded_table` (work tree), `recorded_table_at` (a git ref, for `tools/ci/shards.py`) and `write_recorded`. Every reader the enumeration below returns now calls them: `closure.py` lane-plan and its self-test, `tests/gate_lock.py` (`_recorded_seconds`, `needs_lease`), `tests/mutation_table.py` (`recorded_entries`), `tools/ci/shards.py` (`timings`/`outputs`), `tools/audit/seat/mutant_run.py` (`recorded_seconds`) and `tools/pr/ci_predict.py` (`repairs`).
- Migration: `migrate_recorded`, reached by `python3 tests/closure.py canonical` and by both merge paths. A script that already has a file keeps it, because the files are newer than any table a stale branch merges back. A script with no file takes the table's entry, and the `recorded` key is dropped. `layout_errors` refuses a table that still carries the key, so `check` (CI's `closures` job) refuses a stale branch's re-added table. It names the repair, `closure.py canonical`.
- Classification: `tests/closures_recorded/` is a `UNIT_DIRS` ledger, the `tests/mutation_ledger/` layout. It is in `tests/entities.py`'s closure, the script measured to read it (Figures). A changed recording now selects `tests/entities.py` alone. Before this diff it rewrote `tests/closures.json`, a gate file, and so forced FULL.
- Merge: `.gitattributes` routes `tests/closures_recorded/**` to `ledgermerge`. `tools/merge/ledger_merge.py`'s new `numbers_rule` gives the directory `closures.json`'s `max` rule, with the `SECONDS_BAND` noise band. Without that rule, two branches re-timing the same script would no longer merge as they did. `gitattributes_error` refuses a `.gitattributes` that does not route the directory.
- `closures-autofix`: `apply_under_scoped_recordings` snapshots and restores the recordings with the table, and counts a changed recording as `changed`. The push step in `tests.yml` adds `tests/closures_recorded` beside `tests/closures.json`.

Alternatives not taken:
- A CI artifact holding the timings: the owner ruled for committed per-script files.
- A new loader module under `tests/`: it would be a new file to classify, and `closure.py` already owns the table and is imported by `shards.py`.
- `gate_lock.py` reading the files directly: that would leave a second reader. It now imports `closure` (import 72 ms, `python3 -X importtime`), and `tests/entities.py`'s `_gl_stub_tree` copies `closure.py` beside it.

No change under `custom_components/` or `www/`, so D12's combination matrix reaches no axis.

## Head

Measured at d6dd4bb8 unless a line names another commit. Each named commit is an ancestor of d6dd4bb8, and 30a20ed1..d6dd4bb8 changed only repair 6's files. Base: main 99d5cea938fce3eb7836ee9f6c272274def7d642, the merge base (`git merge-base origin/main HEAD`).

Repairs in this head, in order:
1. The loader, writer and migration in `tests/closure.py`. The 43 recordings moved by `closure.py canonical`.
2. `tests/entities.py`'s closure gains the unit directory, the reader measured in Figures.
3. Pins for the full fold's retire and the autofix restore (`_selftest_recorded`, `_af5_run`).
4. `tools/pr/ci_predict.py`'s `repairs` reader, which the census found after step 1. It is pinned by `recorded_repair_self_test`.
5. Comment-only: the recordings comment drops a figure the tree cannot re-derive.
6. `tools/policy/policy_lint.mjs`'s `AUTOFIX_BOT_COMMITS` registers `tests/closures_recorded/` as a path `ci: re-record closures` may add, and the push step's `git add` names it with the trailing `/`, as `tests/mutation_ledger/` is named. Without this, `tests/entities.py` failed `and its bot identity, messages and paths are the ones the autofix jobs commit [disagreeing jobs: ['closures-autofix'] ...]` at 30a20ed1. The two policy sentences were also cut to fit their `files_tokens` caps. At 30a20ed1 they read `ERROR [budgets] .claude/rules/gate-scoping.md: about 800 tokens ... exceeds its cap of 794` and `tools/audit/briefs/D3.md: about 604 tokens ... cap of 600`, which also failed `the template arm turns the acceptance red ... the real template -> rc=1 (must be 0)` in `tests/entities.py`.

## Mutation proof

`PROOF tools/merge/ledger_merge.py:516 LINE_REVERT: killed by tools/merge/ledger_merge.py, which the diff changed; green on the head and on an inert edit` (`python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant 'tools/merge/ledger_merge.py:516 LINE_REVERT' --cmd 'python3 tools/merge/ledger_merge.py --self-test'`).

`tools/ci/shards.py:180 LINE_REVERT` drew `VACUOUS ... rule B`. The cause is `mutant_run`'s `git archive` copy, which has no `.git`, so `shards.py --self-test`'s READERS check (`git grep`) fails on the unedited copy: `FAIL #3902: every file naming the fast job is routed in READERS ... not a git repository`. `--copy-tree` drew the same result. So that site and the `closure.py` and `ci_predict.py` added lines (HAND-OWED: added, not 1:1) were mutated by hand, each beside an unmutated control. M1 to M4 ran in a detached worktree at 3c5c5f80, M5 and M6 in the working tree that became edfe2c87, and M7 in the one that became 0748af86:

- control `python3 tools/ci/shards.py --self-test`: rc=0, 0 FAIL.
- M1 `shards.py:180` reverted to `((recorded or {}).get("recorded") or {})`: rc=1, `FAIL timings drop a failed run, a stub, a NaN and a zero; span sums stand for their script: got {'tests/f.py': 50.0}`.
- control `PYTHONPATH=tests/hastub python3 tests/closure.py selftest`: rc=0.
- M2 `recorded_table` keys keep `.json` (`out[rel] = entry`): rc=1, a `KeyError` in `_selftest_layout`'s `recorded_table(a)[script]`, so no FAIL line. Killed by a crash, not a pin.
- M3 `migrate_recorded` overwrites an existing file: rc=1, `FAIL migrate_recorded keeps an existing file, writes a missing one and drops the key [moved=2 {'tests/a.py': {'rc': 0, 'seconds': 99.0}, ...`.
- M4 `layout_errors` accepts a legacy `recorded`: rc=1, 3 FAIL, among them `FAIL check refuses a legacy recorded table in its own layout [rc=0 ...`.
- M5 full merge `retire=False`: it first SURVIVED (rc=0). Pin added in edfe2c87: `FAIL a full merge writes the recordings it took and retires every other [rc=0 44 of 43 gone={'rc': 0, 'seconds': 1.0}]`.
- M6 autofix `_restore` leaves the recordings: it first SURVIVED. Pin added (`_af5_run` now records the driver too), driven by the `_af5_run` block alone: `FAIL a merge that still fails check is restored, not pushed: the table and its recordings status=skip-still-fails recorded={'tests/features.py': {'rc': 0, 'seconds': 50.0}}`.
- M7 `ci_predict.repairs` reverted to `json.loads(...closures.json...).get("recorded", {})`: `FAIL the --single repair line sums the scripts' per-script recordings (42 s), not a legacy table's -- [... took 999 s in all)]`, `ci_predict self-test: 1 failed`; at the head `0 failed`.

## Unpinned sites

- `tests/gate_lock.py` `_recorded`'s `except (ImportError, SyntaxError, OSError): return None` arm, which sends a tree whose `closure.py` cannot load to the exclusive lease. It is pinned by no check, as the pre-diff "table unreadable" arm was not. Disposition: a value check by hand at 30a20ed1. In a temp tree holding `gate_lock.py` without `closure.py`, `_recorded()` returned `None` and `needs_lease` on `tests/features.py` returned `lease`. Control: with `closure.py` copied in and no recordings, `_recorded()` returned `{}` and `needs_lease` returned `slot`. Carry: dismissed: the fail-closed arm keeps the pre-diff direction, and no seat reaches it short of a corrupted tree.
- `tests/closure.py` `recorded_table`'s `except OSError: continue` and `recorded_table_at`'s `return None` after a failing `git show`. Carry: dismissed: the ref arm's other `None` is pinned (`recorded_table_at is None at a ref git cannot read`), and the `OSError` arm needs an unreadable file under a readable directory, which `rglob` does not yield as a race in any test host.

## Null control

- Migration, lossless. The command reads the merge base's table with `git show 99d5cea9:tests/closures.json` and the head's loader with `closure.recorded_table()`, and compares them per script. It printed `scripts old 43 new 43` and `differ: []`. Its control perturbs one script's seconds (`tests/stress.py` to 1.0), and then it printed `differ: ['tests/stress.py']`.
- `closure.py selftest` at the head before the data moved: `2 of 132 closure shrink pins FAILED`, the two live-tree pins (`the committed tests/closures.json is in the layout [['recorded: the timings live one file per script under tests/closures_recorded/, not in this table']]` and `the tree's recordings are per-script files ... [0 recording(s)]`). After `closure.py canonical`: `ALL 132 closure shrink pins PASSED`.
- `layout_errors` refuses a legacy table and passes the same table with the key removed (`_selftest_recorded`). `migrate_recorded` on a table with no legacy key writes nothing (same).

## Figures

- Reader census (fixer.md step 8), at 0748af86: `git grep -nE "\"recorded\"|'recorded'|\.recorded\b|\[\"recorded\"\]|recorded\.seconds" -- ':!dev/archive' ':!dev/audit/rca' ':!dev/audit/waves' ':!dev/audit/rounds' ':!*.log' ':!*.tsv' ':!*.out'`. The `grep -v` dropped other meanings of the word: `recorded_at`, `roster_lib`, `processes`, `Results(`, `PRICES`, `survivor_repeats`, and features.py's sysid `"recorded"`. Every site it returned was dispositioned:
  - closed in this diff: `tools/pr/ci_predict.py:1568`, the one reader the first sweep missed.
  - the migration's own legacy key: `tests/closure.py`'s `migrate_recorded`, `layout_errors` and their self-test fixtures.
  - generic `merge3` fixtures in the old shape, kept because a stale branch's table still merges through them: `tools/merge/ledger_merge.py` self-test fixtures.
  - not this table: `tests/card_browser.mjs:1156`, `tests/mutation_table.py:3187`, `tests/structure.py:3613`, `tests/typing_ruler.py:682`, `tools/audit/seat/token_ledger.py`, `tools/policy/policy_lint.mjs:4247`.
  - historical records that read the table at refs before this change: `dev/audit/harnesses/r10_rca_ci_critpath_3/replay.py:165,268`, `dev/audit/harnesses/r9_ci2b_closures_merge.py:84,87`, `dev/programme/triage/s6-batch38.md:64`, and the planted `tools/policy/fixtures/figures/unverifiable.md:8`.
  - Readers that take the table and its seconds by other names, from the scout sweep over `closures.json|CLOSURES|seconds` in `tests/` `tools/` `.github/`, all switched: `tests/gate_lock.py`, `tests/mutation_table.py`, `tools/ci/shards.py`, `tools/audit/seat/mutant_run.py`. Not readers of the seconds, `closures` keys only: `tools/ci/prelude.py`, `tools/ci/nightly_gate.py`.
- Recordings reader trace. A Python audit hook (`sys.addaudithook` on `open`) at 6a6df7e0 counted the files under `closures_recorded` each reader opened. `gate_lock.needs_lease` on `tests/features.py` opened `43`, and `mutation_table.recorded_seconds()` opened `43`. The control, no reader called, opened `0`. This is the measurement behind adding `tests/closures_recorded/` to `tests/entities.py`'s closure, which calls both (`tests/entities.py` `needs_lease` in its lease census, `recorded_seconds` in the RCA mutant checks).
- Scope of a recording change: `closure.select(['tests/closures_recorded/tests/stress.py.json'])` printed `scoped ['tests/entities.py']`. Control: `closure.select(['tests/closure.py'])` printed `full`. `closure.orphan_files()` printed `[]`; before the closure entry it listed all 43 recordings.
- Scope of this diff: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` printed `MODE: FULL -- every test script runs, nothing is scoped out. reason: .github/workflows/tests.yml changes the gate itself`. That is a gate file, so CI runs the suite (fixer.md step 5).
- Run locally at 30a20ed1, with `PYTHONPATH=tests/hastub`: `tests/closure.py selftest` printed `ALL 133 closure shrink pins PASSED`; `tools/ci/shards.py --self-test` `28 checks, 0 failed`; `tools/merge/ledger_merge.py --self-test` `all passed`; `tools/pr/ci_predict.py --self-test` `0 failed`; `tools/audit/seat/mutant_run.py --self-test` `125 checks, 0 failed`.
- At 3c5c5f80: `tests/layout.py` and `tests/harness_headers.py` rc=0.
- `tests/doc_claims.py` printed `ALL 473 checks PASSED` at 30a20ed1. `PYTHONPATH=tests/hastub python3 tests/entities.py` printed `ALL 3135 ENTITY CHECKS PASSED` at d6dd4bb8. At 30a20ed1 it printed `2 of 3135 ENTITY CHECKS FAILED`, the two repair 6 names.
- `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`. `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)` printed `Architecture score: dS +0.0000 NULL`.
- `PYTHONPATH=tests/hastub python3 tests/comment_ratchet.py --base $(git merge-base origin/main HEAD)` printed `long_units_base=2259 long_units_head=2259` and `comment_ratchet: OK`. `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: nothing to pin`.
- `node .claude/workflows/policy_lint.mjs` (the path `layout.locate` resolves) exited 0 at d6dd4bb8. At 30a20ed1 it printed `TOTAL: 2 error(s) across 58 policy file(s)`, the two token caps in repair 6.
- `node tools/policy/rules_sync.mjs` regenerated `.claude/rules/gate-scoping.md` and `.cursor/rules/gate-scoping.mdc` from the edited rule: `RULES-SYNC: 2 file(s) written, 10 source(s)`.

## Approval

Pending: the owner's approving review at the head. These edits change only where a policy sentence says the seconds live, not what a seat must do.
- `dev/governance/rules/gate-scoping.md`, with its generated copies: "`closures.json` seconds at or above `SLOT_MIN_SECONDS`" became "recorded seconds at or above".
- `dev/governance/dimensions/D3.md` item 5: "`closures.json`'s recorded seconds" became "the recorded seconds".
- `tools/policy/policy_lint.mjs` `AUTOFIX_BOT_COMMITS`: `ci: re-record closures` may also add files under `tests/closures_recorded/` (repair 6).

`ci-autofix.md` and `tests/README.md` name no such field (census above), so they are unchanged.

## Red checks

none

## Forward-carry

- `closures-autofix` runs the base's pinned `tests/closure.py` (`tests.yml`, `git checkout "$PINNED" -- tests/closure.py`). Until this merges, an autofix firing on this pull request runs main's merge, which writes a `recorded` table back into `tests/closures.json`. This head's `check` then refuses that table with `recorded: the timings live one file per script under tests/closures_recorded/, not in this table`, and `python3 tests/closure.py canonical` folds it into the files, keeping the newer files. After the merge, the base is this code. Carry: dismissed: transient to this pull request, and the refusal names its own repair.

## Friction

- fixer-identity: contradiction: the seat's fire text pins `git config user.name hpo-fixer`, and PROMPT.md's standing terms say `tvofi`. The commits use `hpo-fixer`, the seat's own text. Carry: dismissed: the dispatch template's two lines disagree, and the relay re-authors through the App.
- mutant-run-archive-git: unclear: `mutant_run.py --probe`, with or without `--copy-tree`, runs the killing check in a copy with no `.git`. So a self-test that runs `git grep` (`tools/ci/shards.py --self-test`'s READERS check) is `VACUOUS rule B` on every site it would kill, and the site is mutated by hand. Carry: dismissed: a one-instance observation, recorded here with its evidence.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
