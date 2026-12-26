Records move only, on top of handoff/r12-stateless-moves (e5f88abab7). Nothing is deleted.

Carry table (evidence checked in the tree; live roster: handoff/audit-r12-roster):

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
| .claude/workflows/carry-1921.json [2] | A move re-points every seat instrument that invokes the moved path | #2015 (09ba95d081); tools/audit/seat/moved_paths.py (7cef1c3243). Run now: merge_train.py --self-test 962/0, bus.sh --self-test 276/0, handover_prompt.py --self-test 20/0. moved_paths hits seen are unrelated prefixes (.claude/rules, docs/decisions) or fallbacks; its output was read only in part | done for R9-RO-8 |

Unowned, so their files stay: carry-3529 (its one item) and carry-3885 (items 3, 4, 5 and the remainder of item 1). Moved to `dev/archive/carries/`: carry-1645, carry-4239, carry-1921.

`wave-3l-groups.json` stays where it is, although its issues are closed (#457 included): it is the last file the `.claude/workflows/*-groups.json` glob of `delivery-status-tracking.md` and `writing-for-agents.md` matches, `policy_lint.mjs` refuses a glob that matches nothing, and the rules are out of this job's scope.

| design folder | built in full | action |
|---|---|---|
| 2026-09-05-away-plan-toggle | yes: the switch, the datetime entity, and the card's Plan-tab checkbox and return field | moved |
| 2026-09-05-monthly-savings-history | yes; some details were changed deliberately later | moved |
| 2026-09-05-wood-furnace-economics | no: the card's what-if fuel overrides, the Plan-tab legend wood chip and the `menu.add_slot_wood` entry are missing | stays |

Seen while reading the away toggle, by reading only, not reproduced and not fixed here: the card appears to show the UTC return time as local time, and the unique-id suffix fallback looks unable to match a renamed entity.

`tools/audit/archscore/ABOUT.md`: history passages moved unchanged to `dev/archive/archscore-history.md`; the reach table and every section a reader names stay. This base predates main's round-12 recalibration (#4921), which also edits ABOUT.md, so merging main will need that file resolved. `dev/README.md` now calls the September plan a frozen worklist.

CODEOWNERS: six lines named paths with no tracked file. No tracked file's owner changes (computed for every tracked file, before and after).

| removed line | where its files are | owner there |
|---|---|---|
| /tools/audit/briefs/ | dev/governance/roles/ and dimensions/ | @tvofi, already |
| /docs/decisions/ | dev/governance/decisions/ | @tvofi, already |
| /.claude/workflows/budget_raise_gate.py | tools/policy/budget_raise_gate.py | @tvofi, already |
| /tools/audit/README.md | removed in 72826387ff, no rename | n/a |
| /tools/audit/harnesses/README.md | removed in 72826387ff, no rename | n/a |
| /dev/audit/harnesses/README.md | never existed | n/a |

Closure tables: named entries of the moved files are dropped from `tests/closures.json` and `tools/ci/selftest_closures.json` by hand, no derivation. `tests/case_closures.json` keeps its carry-1645 entry: its spans index into the file list, and a hand prune broke them.

## Head

401f5102570f013b3dbb51f0f9bbfbfccb7f09b4

## Mutation proof

n/a: records move only. An earlier state of this branch moved the roster and pruned the case table by hand; `tests/entities.py` went red on two checks, and both edits were taken back.

## Null control

`tests/entities.py` passes at the base head.

## Figures

none

## Red checks

In this box `tests/golden.py` (no production file changed here; a non-canonical BLAS) and `tests/stress.py` (one CPU-time budget) failed in a full gate run made on an earlier head of this change on main; neither reads a file this changes. The gate was not repeated in full on this head: `entities.py`, `layout.py`, `policy_lint.mjs`, `case_select.py --self-test` and `closure.py selftest` were. The body lint's red-history read and the code-keyed `prepr.sh` steps were not run (scoped run).

## Approval

`.github/CODEOWNERS` is the owner's file to approve. This branch edits no policy text; the policy files that show in a diff against main come from its base, handoff/r12-stateless-moves. Not approved yet.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
