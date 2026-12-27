Records move only for `R12-OWNER-STATELESS-DOCS-P2-MOVES`, continuing `handoff/r12-stateless-records` (`401f5102570f013b3dbb51f0f9bbfbfccb7f09b4`) and merged cleanly with `origin/main` at `b4890a49eadbfa4738840c4523cfe221709d0b93` (`v11.3.2`). Nothing is deleted except six dead `.github/CODEOWNERS` lines matching zero tracked files.

Three-dot diff against `origin/main` (`b4890a49eadbfa4738840c4523cfe221709d0b93`): 17 files changed, 168 insertions(+), 172 deletions(-). `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, and `tests/golden/card_claimed_drift.txt` are byte-identical to `origin/main` (`v11.3.2`).

Carry table (carried from `handoff/r12-stateless-records`; `dev/programme/carries/` and `docs/design/` unchanged between `e5f88abab7` and `origin/main` `b4890a49ead`):

| carry | item (short) | evidence it is done | new owner |
|---|---|---|---|
| dev/programme/carries/carry-1645.json [1] | Guard the anchor lookups in check_initial_setup_menu and check_simulate_plan_fields so a doc rewrite fails by name | Commit 16e8fef927 (in HEAD). tests/doc_claims.py: `check_initial_setup_menu` returns through `_section` (named anchor FAIL); `check_simulate_plan_fields` returns after `R.check(..., m is not None)` | done |
| dev/programme/carries/carry-1645.json [2] | Fold the five F8.3 code-fact arms into the barrier with the same guard rule | Commit 16e8fef927. tests/doc_claims.py: `check_quick_setup_promises`, `check_card_version_tracks_stamp`, `check_curve_bias_no_weekly_bound`, `check_readme_currency_claim`, `check_service_fields`; anchor checks present in the arms | done |
| dev/programme/carries/carry-3529.json [1] | Write the plan's mode at once after setup and after a pump reconnect, not at the first plan | Not done. #4265 (f5c94d305a) only defers the unload hand-back; `off_restore` setup still leaves the write to the first plan (`_retakes`, pump_arbiter.py). tests/features_actuation.py #3529 section covers the unload grace only. #4285 (a4dd3e429c) added the carry file, not a fix | UNOWNED: r12 groups R12-GOV-selftest-policy and R12-OWNER-COMBI-LAYERED only mention #3529; neither text covers this write |
| dev/programme/carries/carry-3885.json [1] | Find why verified dispatches fire at already-graded heads; reuse the verdict only if the dispatch is needed | Partly done. #3895 (d7065ccff8, in HEAD): STALE-PIN named as the source of 20 of 27 duplicates, stopped for code-unit reds (`Sweep.code_red`, tools/ci/sweep.py; self-test "stale pin, #3885: a code unit red at the head is no stale verdict"). Not done: 7 duplicates unattributed, verdict reuse (needs a design) | UNOWNED (the remainder): no live group covers it; #3895's forward-carry names only "the next #3885 group" |
| dev/programme/carries/carry-3885.json [2] | A light push never warms the drift-baseline cache: measure, and carry the entry forward if it costs more | #3950 (827d1e2cfe, merged, in HEAD): `baseline_candidates` in tests/env_drift.py, restore-keys in .github/workflows/tests.yml; tests/entities.py "a light fork point resolves through its light ancestors to the heavy commit, nearest first (#3885)". The fix restores an ancestor's entry rather than re-keying one; the hit/miss log reading was not found | done |
| dev/programme/carries/carry-3885.json [3] | Sampling saves nothing until the omnibus span is split (P2a) and `needs` is tightened (P2b) | Not done. tests/entities.py still has a 15,135-line span (from line 32775; 0.78 of recorded seconds in tests/case_closures.json); `static_needs` shows no P2b commit | UNOWNED: no live group mentions the split or the needs work |
| dev/programme/carries/carry-3885.json [4] | Automatically re-record a table entry whose header_hash moved (P3) | Not done. #3980 (4ef8f59891) built P3 part A only (one recording replaces the entry); its body says part B, the nightly re-record job, is not built. No workflow calls case_select.py's `stale`/`underscoped` or `derive_closures.sh --cases` | UNOWNED: the live roster does not cover it (the R11-CI-CASE-SELECT-P3 row is on the r11 roster, not the live one) |
| dev/programme/carries/carry-3885.json [5] | Narrow the header fail-safe arms (per-name provenance), after a soundness replay | Not done. tests/case_select.py `plan` still returns full on any changed unit in the file-level header set ("the header reads ...") | UNOWNED: no live group covers it |
| dev/programme/carries/carry-4239.json [1] | Keep the slab estimate across restart and reload, with timestamp and age bound, in the versioned store | #4251 (d5151a8c3a, merged, in HEAD): slab_keep.py, `slab_seed.kept`; tests/features_surface.py section "#4239: the slab estimate kept across an unload and a setup", incl. "slab_seed.kept(): a raw stamp ahead of now, and a stamp the store bounded to now, are both refused (#4239)" | done |
| .claude/workflows/carry-1921.json [1] | A harness moved under dev/audit/ (INERT) must be carved out in the move commit | #2015 (09ba95d081, merged): `_is_header_corpus` in tests/closure.py matches dev/audit/rounds/round*/D*/*.py; tests/entities.py "every tracked file is either measured or deliberately classified" | done |
| .claude/workflows/carry-1921.json [2] | A move re-points every seat instrument that invokes the moved path | #2015 (09ba95d081); tools/audit/seat/moved_paths.py (7cef1c3243). Verified on `401f5102570`: merge_train.py --self-test 962/0, bus.sh --self-test 276/0, handover_prompt.py --self-test 20/0 | done for R9-RO-8 |

Unowned, so their files stay: `carry-3529.json` and `carry-3885.json`. Moved to `dev/archive/carries/`: `carry-1645.json`, `carry-4239.json`, `carry-1921.json`.

`wave-3l-groups.json` stays where it is: it is still the only file matching `.claude/workflows/*-groups.json` (required by `policy_lint.mjs`), and policy rules are out of this group's scope.

| design folder | built in full | action |
|---|---|---|
| 2026-09-05-away-plan-toggle | yes: the switch, the datetime entity, and the card's Plan-tab checkbox and return field | moved |
| 2026-09-05-monthly-savings-history | yes; some details were changed deliberately later | moved |
| 2026-09-05-wood-furnace-economics | no: the card's what-if fuel overrides, the Plan-tab legend wood chip and the `menu.add_slot_wood` entry are missing | stays |

Carry note from prior reading of `2026-09-05-away-plan-toggle` (not reproduced and not edited here): the card may render the UTC return time as local time and the unique-id suffix fallback may miss a renamed entity. Carry: dismissed: prior branch reading note only, outside this records-move diff; not reproduced here.

`tools/audit/archscore/ABOUT.md`: history passages moved unchanged to `dev/archive/archscore-history.md`; `origin/main`'s round-12 recalibration (`#4921`) merged cleanly, preserving both `#4921`'s updated metrics/tables and the extraction to `dev/archive/archscore-history.md`. `dev/README.md` describes the September plan as a frozen worklist.

`.github/CODEOWNERS`: six lines naming paths with zero tracked files on `origin/main` are removed. Verified across 23,830 tracked paths (`origin/main` union `HEAD`): 0 owner changes.

| removed line | where its files are | owner there |
|---|---|---|
| /tools/audit/briefs/ | dev/governance/roles/ and dimensions/ | @tvofi, already |
| /docs/decisions/ | dev/governance/decisions/ | @tvofi, already |
| /.claude/workflows/budget_raise_gate.py | tools/policy/budget_raise_gate.py | @tvofi, already |
| /tools/audit/README.md | removed in 72826387ff, no rename | n/a |
| /tools/audit/harnesses/README.md | removed in 72826387ff, no rename | n/a |
| /dev/audit/harnesses/README.md | never existed | n/a |

Closure tables: `tests/closures.json` auto-merged via `LEDGER-MERGE`, keeping only the removals of `dev/programme/carries/carry-1645.json` and `dev/programme/carries/carry-4239.json`. `tools/ci/selftest_closures.json` conflicted with `origin/main` additions (`dev/audit/rca/r12-early-red`, `dev/audit/rca/r12-friction-keys`); resolved by starting from `origin/main` and applying only the 18 exact deletions from `401f5102570` (preserving `indent=1, sort_keys=False`). `tests/case_closures.json` keeps its `carry-1645` entry untouched.

## Head

096c10eca2a00418d3b329d666b5d3fe15cc6897

## Mutation proof

n/a: records move only. On `401f5102570`'s earlier state, moving the roster and hand-pruning the case table turned `tests/entities.py` red on two checks and both edits were reverted.

## Null control

CODEOWNERS owner invariance verified before/after across all 23,830 paths (0 owner changes); all 6 removed patterns match 0 tracked files on `origin/main`. Fast checks run against this merge tree (zero edits to any of the 17 touched files between `0e3e1740ef6` and `b4890a49ead`):
- `tests/doc_claims.py` (at `fdf8cce7de3`, prior to `v11.3.2` merge touching no file in this diff): `ALL 486 checks PASSED`.
- `node tools/policy/brief_lint.mjs`: `TOTAL: 0 error(s) across 42 file(s)`.
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok: every generated rule is the generated form of its source`.
- `node tools/policy/policy_lint.mjs --budgets`: exit 0 (always-loaded ~3581/3849, corpus ~71420/71988, fixer ~6239/6352, record ~7208/7905, policy ~9935/10458).

## Figures

none

## Red checks

- `code-scanning alert 89 (py/redos)`: pre-existing on `origin/main` at `dev/audit/harnesses/mutant_guard.py:193` (introduced by `e1d4ff6046b`, untouched by this diff). `_GIT_RESTORES = re.compile(r"(?:^|[;&|(]\s*)git\s+(?:-[Cc]\s+\S+\s+)*(?:checkout|restore)\s")` has nested `\s+`/`\S+` quantifiers inside `(?:-[Cc]\s+\S+\s+)*`, matched via `_GIT_RESTORES.search(line)` at line 214 over AST-extracted strings and flattened f-strings (polynomial backtracking risk on adversarial strings). Cheaper detector: CodeQL `py/redos` itself; standing fix belongs outside this records-move PR (`R12-CLASS-CLOSE-GOV` tracks governance tooling defects; no production code touched here).
- `code-scanning alert 90 (py/redos)`: pre-existing on `origin/main` at `dev/audit/harnesses/mutant_guard.py:193` (same line and commit `e1d4ff6046b`, untouched by this diff); same nested quantifier pattern in `_GIT_RESTORES` evaluated at line 214.

Not run on this lightweight host (left for CI / cloud gate): `tests/entities.py`, `tests/features_plan.py`, `tests/replay.py`, `tools/audit/archscore/gate.py`, and full `prepr.sh`. Prior `401f5102570` reported `tests/golden.py` (non-canonical BLAS) and `tests/stress.py` (CPU-time budget) red in a box-local full run; neither reads any file moved here.

## Approval

`.github/CODEOWNERS` is owner-approved (`@tvofi`). No policy file appears in the three-dot diff against `origin/main` (`b4890a49eadbfa4738840c4523cfe221709d0b93`). Not approved yet.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
