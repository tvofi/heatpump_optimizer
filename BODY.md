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

`b74130a768335a0561b75426171c37c6db2bc03f` merges origin/main `3f85f410e7b9` (the merge base, 2026-12-18) into `1b698cc53b6714aaf82740c5edfe53baa394ced9`. The PR read `DIRTY`, and `tests/closures.json` conflicted even with the merge drivers installed (`LEDGER-MERGE: refused tests/closures.json: recorded: both sides changed it differently`). Resolution, no production line changed:
- `closures` and `inert_reads` are main's. The branch changed only `tests/entities.py`'s closure, by adding `tests/closures_recorded/`, which was re-added to main's list. `_comment` is the branch's, and main left it unchanged. The `recorded` key is dropped.
- Main's `recorded` table was written to the per-script files by `closure.write_recorded(..., retire=True)`. Main re-timed 12 scripts and added `tests/features_dhw.py`, whose file is new. Main's values win over the files, because at `1b698cc5` the files equalled the old merge base's table (`recorded_table(...) == base['recorded']` printed `True`). Afterwards, `recorded_table(...) == origin/main's recorded` printed `True`.
- Checked at the merged head: main's diff since the old base adds no reader of a `recorded` key, by `git diff <old base> origin/main` grepped for `recorded|closures.json` over its changed `tests/`/`tools/` files. The one hit is a comment in `tests/closure.py`.
- Re-run at the merged head: `closure.py select` printed `MODE: FULL` (`.github/workflows/tests.yml`, a gate file, as before); `closure.py selftest` printed `ALL 133 closure shrink pins PASSED`; `structure.py` printed `STRUCTURE RATCHET PASSED`; `mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: nothing to pin`; `comment_ratchet.py --base 3f85f410e7b9` printed `long_units_base=2257 long_units_head=2257` and `comment_ratchet: OK`; `vacuous_probe.py` printed `PASS -- 0 changed production file(s); rule A 0, B 0, C 0`. The earlier figures below describe the heads they name.

`1b698cc53b6714aaf82740c5edfe53baa394ced9` merges the authored code head `d27e2f16290fa3eac233a18b34ddb9c08b781369`.

`546f73e185372cc13fa6cea82455bba582a67785` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4336.md`. The authored code head is `d6dd4bb8069846c76ea9b583b48b361367139b33`.

d6dd4bb8069846c76ea9b583b48b361367139b33, measured as below unless a line names another commit. Each named commit is an ancestor of it, and 30a20ed1..d6dd4bb8 changed only repair 6's files. The merge base (`git merge-base origin/main HEAD`) is main 99d5cea9.

Repairs in this head, in order:
1. The loader, writer and migration in `tests/closure.py`. The 43 recordings moved by `closure.py canonical`.
2. `tests/entities.py`'s closure gains the unit directory, the reader measured in Figures.
3. Pins for the full fold's retire and the autofix restore (`_selftest_recorded`, `_af5_run`).
4. `tools/pr/ci_predict.py`'s `repairs` reader, which the census found after step 1. It is pinned by `recorded_repair_self_test`.
5. Comment-only: the recordings comment drops a figure the tree cannot re-derive.
6. `tools/policy/policy_lint.mjs`'s `AUTOFIX_BOT_COMMITS` registers `tests/closures_recorded/` as a path `ci: re-record closures` may add, and the push step's `git add` names it with the trailing `/`, as `tests/mutation_ledger/` is named. Without this, `tests/entities.py` failed `and its bot identity, messages and paths are the ones the autofix jobs commit [disagreeing jobs: ['closures-autofix'] ...]` at 30a20ed1. The two policy sentences were also cut to fit their `files_tokens` caps. At 30a20ed1 they read `ERROR [budgets] .claude/rules/gate-scoping.md: about 800 tokens ... exceeds its cap of 794` and `tools/audit/briefs/D3.md: about 604 tokens ... cap of 600`, which also failed `the template arm turns the acceptance red ... the real template -> rc=1 (must be 0)` in `tests/entities.py`.

Repairs on `546f73e185372cc13fa6cea82455bba582a67785`, at the code head `d27e2f16290fa3eac233a18b34ddb9c08b781369` (origin/main `99d5cea938fc`, unmoved, 2026-12-18T00:02Z), for `governance / instrument-self-tests` red at run 50168816112:
7. `tools/audit/seat/mutant_run.py` `recorded_seconds` reads `tests/closures_recorded/<script>.json` once per command word (`RECORDED_DIR`) instead of importing `tests/closure.py`. Prepr's self-test `MR` fixture copies only `mutant_run.py` and `mutant_guard.py`, so the import raised `ModuleNotFoundError: No module named 'closure'`. Two self-test arms pin it: a lone copy with no `closure.py` beside it reads `('check_fix.py', 400.0)`, and `RECORDED_DIR + "/" == closure.RECORDED_REL` ties the literal to its owner.
8. `dev/audit/config/scopes.json` `_coverage_excluded` gains `tests/closures_recorded/**`, classified as `tests/mutation_ledger/**` is: data, its reader `tests/closure.py` measured.
9. `tests/closure.py` `_selftest_recorded` builds its repository with `throwaway_git_init` and reads it under `throwaway_git_environ`. Its raw `git init` was refused by `tests/throwaway_git.py --check` (`REFUSE tests/closure.py:5226`), which turned prepr's three raw-git self-test arms red.

Alternatives not taken for 7: copying `tests/closure.py` into prepr's `MR` fixture leaves a seat tool depending on a test module that any other lone copy hits. An `except ImportError: return None` fallback silently reads the 60 s floor where a recording exists. Reading the one file a command word names is the smaller reader and keeps `recorded_table` the table's reader.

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

Repair 7, failing test first: the two new `mutant_run.py --self-test` arms run against the 546f73e1 `recorded_seconds` printed `FAIL bound: a copy of this tool with no tests/closure.py beside it reads the recording, as prepr's scratch tree runs it` then `NameError: name 'RECORDED_DIR' is not defined`. At the head: `mutant_run self-test: 127 checks, 0 failed`. `--list` over `546f73e1...HEAD` draws no `LINE_REVERT` on a production line; its two production mutants, run with `--cmd 'python3 -I tools/audit/seat/mutant_run.py --self-test'`: `mutant_run.py:325` (`RECORDED_DIR`) and `:336` (the per-file `json.loads`) were mutated by hand in place (the `--mutant` run over the archive copy crashed when a self-test-line mutant removed its own copy); each replaced by `pass` gave rc=1 with `FAIL spec: the NULL mutant reports SURVIVED and a pinned mutant KILLED` among its FAIL lines, and the unmutated head gives rc 0 (control, above).
Repair 9: `tests/throwaway_git.py --check` at 546f73e1 printed `1 raw git init or clone site(s) refused`, at the head `0 ... refused`; `python3 -I tests/closure.py selftest` at the head printed `ALL 133 closure shrink pins PASSED`, with `ok recorded_table_at reads the committed recordings the work tree holds`.

## Unpinned sites

- `tests/gate_lock.py` `_recorded`'s `except (ImportError, SyntaxError, OSError): return None` arm, which sends a tree whose `closure.py` cannot load to the exclusive lease. It is pinned by no check, as the pre-diff "table unreadable" arm was not. Disposition: a value check by hand at 30a20ed1. In a temp tree holding `gate_lock.py` without `closure.py`, `_recorded()` returned `None` and `needs_lease` on `tests/features.py` returned `lease`. Control: with `closure.py` copied in and no recordings, `_recorded()` returned `{}` and `needs_lease` returned `slot`. Carry: dismissed: the fail-closed arm keeps the pre-diff direction, and no seat reaches it short of a corrupted tree.
- `tests/closure.py` `recorded_table`'s `except OSError: continue` and `recorded_table_at`'s `return None` after a failing `git show`. Carry: dismissed: the ref arm's other `None` is pinned (`recorded_table_at is None at a ref git cannot read`), and the `OSError` arm needs an unreadable file under a readable directory, which `rglob` does not yield as a race in any test host.

## Null control

- Migration, lossless. The command reads the merge base's table with `git show 99d5cea9:tests/closures.json` and the head's loader with `closure.recorded_table()`, and compares them per script. It printed `scripts old 43 new 43` and `differ: []`. Its control perturbs one script's seconds (`tests/stress.py` to 1.0), and then it printed `differ: ['tests/stress.py']`.
- `closure.py selftest` at the head before the data moved: `2 of 132 closure shrink pins FAILED`, the two live-tree pins (`the committed tests/closures.json is in the layout [['recorded: the timings live one file per script under tests/closures_recorded/, not in this table']]` and `the tree's recordings are per-script files ... [0 recording(s)]`). After `closure.py canonical`: `ALL 132 closure shrink pins PASSED`.
- `layout_errors` refuses a legacy table and passes the same table with the key removed (`_selftest_recorded`). `migrate_recorded` on a table with no legacy key writes nothing (same).

## Figures

- At the head: `python3 tests/structure.py` `STRUCTURE RATCHET PASSED`; `tests/comment_ratchet.py --base 99d5cea938fc` `long_units_base=2259 long_units_head=2259`, `comment_ratchet: OK`; `tests/mutation_table.py --pin-killed --base origin/main` `PIN KILLED: nothing to pin`; `vacuous_probe.py` `PASS -- 0 changed production file(s); rule A 0, B 0, C 0`; `tests/closure.py no-copies` `no test file defines a symbol production also defines`.
- Repairs 7 to 9, the three red `instrument-self-tests` steps run locally as `governance.yml` runs them, each at the head and at 546f73e1 (control):
  - `python3 -I dev/audit/harnesses/owner_only_channel.py`: head `RESULT arms=48 failed=0`; 546f73e1 `RESULT arms=48 failed=1`.
  - the `self-tests-outside-seat` run block (26 commands, `RUNNER_TEMP` set to a scratch dir): every command exited 0 at the head; its `check_scopes.py --self-test --repo .` at 546f73e1 exited 1 with `SELF-TEST FAILED (accepted: owned twice False, unowned False; ...`.
  - `bash tools/pr/prepr.sh --self-test`: head `608 passed, 0 failed`, rc 0; CI at 546f73e1 `601 passed, 7 failed`; after repair 7 alone (7544c58f) `605 passed, 3 failed`, the three raw-git arms repair 9 closed.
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

- `governance / instrument-self-tests` (run 50168816112, head `546f73e18537`): introduced by this diff and fixed at this head (repairs 7 to 9; Figures). Cheaper detector: running the three governance steps (`owner_only_channel.py`, the `self-tests-outside-seat` block, `prepr.sh --self-test`) before the handoff; standing cost about ten minutes per handoff that changes a seat tool or a tracked directory, against a CI round trip and a repair seat.
- `governance / policy-docs` (run 50168816112, head `546f73e18537`): the step `Refuse a window of merges past the machinery caps` failed with `FAIL target nonproduction_merges 419 <= 406 + band 5 (296 merge(s) past anchor 95e30c6d40ec, 48 down per 290)` and `machinery_ratchet: refused; pay by landing production work, record an exemption the change earns (ratchet-budgets.md), or ask the owner for a raise`. This PR did not cause it: the check grades the candidate merge on its base (`#4336 as the candidate on 99d5cea938fc`), counts merges across the whole 580-merge window (161 production, 369 machinery, 50 record), and this PR adds one non-production merge to a window already past the target trajectory; the same step printed `ok   nonproduction_merges 419 <= 454 + band 5` against the standing cap. The cheaper detector exists and is the same check: `python3 -I tools/audit/machinery_ratchet.py --check-event` is offline, reads git history only and runs in seconds, so it could run before the push; its standing cost is one local command per push that this seat did not run, and nothing about a single non-production PR changes the window except by landing. The remedy is the ratchet's own (land production work, an exemption, or an owner raise), not a change to this diff.
- `gate` (head `546f73e18537`): this check only aggregates the red above; it printed `FAIL run(s) [50168816112] at this head are still being judged; their gate decides` and no other check failed. This PR did not cause it and no other check contributed: the cause is the `governance / policy-docs` machinery_ratchet `nonproduction_merges` window answered above. The cheaper detector is the same as the policy-docs entry: `python3 -I tools/audit/machinery_ratchet.py --check-event`, offline, seconds, one local command per push. The remedy is the ratchet's own, not a change to this diff.

## Forward-carry

- `closures-autofix` runs the base's pinned `tests/closure.py` (`tests.yml`, `git checkout "$PINNED" -- tests/closure.py`). Until this merges, an autofix firing on this pull request runs main's merge, which writes a `recorded` table back into `tests/closures.json`. This head's `check` then refuses that table with `recorded: the timings live one file per script under tests/closures_recorded/, not in this table`, and `python3 tests/closure.py canonical` folds it into the files, keeping the newer files. After the merge, the base is this code. Carry: dismissed: transient to this pull request, and the refusal names its own repair.

## Friction

- fixer.md: contradiction: the seat's fire text pins `git config user.name hpo-fixer`, and PROMPT.md's standing terms say `tvofi`. The commits use `hpo-fixer`, the seat's own text. Carry: dismissed: the dispatch template's two lines disagree, and the relay re-authors through the App.
- fixer.md: unclear: `mutant_run.py --probe`, with or without `--copy-tree`, runs the killing check in a copy with no `.git`. So a self-test that runs `git grep` (`tools/ci/shards.py --self-test`'s READERS check) is `VACUOUS rule B` on every site it would kill, and the site is mutated by hand. Carry: dismissed: a one-instance observation, recorded here with its evidence.
- fixer.md: contradiction: the seat's frame names its return refs `handoff/r11-shared-list-fragments-k1-4336-ist` and forbids writing any other branch; the per-PR task says to hand off on `r11-shared-list-fragments-k1-1217`. This head is pushed under the frame's topic. Carry: dismissed: the relay reads both topics and folds the head.
- gate-scoping.md: cost: `tests/entities.py` under this container's global git config crashed in `_stamp_git` (`git merge ... returned non-zero exit status 128`: the config signs commits through a helper absent here); run with `GIT_CONFIG_GLOBAL` set to a file holding only an identity it printed `ALL 3135 ENTITY CHECKS PASSED` at the head. `prepr.sh` was run under the same setting, scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`), rc 0. Carry: dismissed: a property of this container, not of the tree.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none



