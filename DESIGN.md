# R11-SHARED-LIST-FRAGMENTS, parts C2 (claim fragments) and S3 (structure budget delta fragments)

Architect note (designer.md), round 3. Read at `origin/main` 99d5cea938 (no predecessor handoff
head: K1 is dispatched, unbuilt); `origin/main` still reads 99d5cea938 for this revise, so every line
reference below resolves there. Inputs: the shared-list study (sections 2-5), the round-1 verdict
97b3c1f79e (required changes **R1**-**R8**, notes n1-n8) and the round-2 verdict 9166be1f56 (one
required change, **R9** below; notes n9-n12 are fixer constraints, n13 is dismissed by the verdict).

**Reader sweep (R9).** At 99d5cea938:
`git grep -n -e claimed_drift -e card_claimed_drift -e claims-for -e claimnotes -e _budgets.json 99d5cea938`
returns 4231 lines in 2742 files. 3453 lines in 2584 files are historical records and are excluded:
`dev/audit/rounds/`, `dev/audit/rca/`, `dev/archive/`, `dev/programme/rosters/`,
`dev/programme/triage/`, `dev/programme/plan-*`, `dev/programme/RULINGS.md`,
`dev/audit/config/bugclasses.json`. The other 778 lines in 158 files were each read and are assigned
below to a part, to "no change" (they name another `*_budgets.json` table, read keys only, or read
a path as fixture text), or to the historical class (decision records, delivery rows, `docs/design/`,
`RELEASE_NOTES.md`, `tools/policy/fixtures/`, and the `dev/audit/harnesses/` files the parts do not name).

New names (not in the tree, by design): `tools/policy/budget_fragments.py`,
`tests/golden/may_drift.txt`, `tests/golden/claims/`, `tests/structure_budgets.d/`, and the
functions `claim_fragments`, `authored_claims_of`, `suspended_of`, `compact_fragments`,
`own_fragment`, `effective_budgets`, `is_budget_path`, `fragment_error`, `FRAGMENT_DIRS`.

## Decisions, binding

Owner (2026-12-17): 1. C2 approved: per-branch fragments `tests/golden/claims/{solver,card}/*.txt`;
`claims-for:` and the `claimnotes` driver retire; may-drift moves to its own file. 2. May-drift
exclusivity stays strict; a branch suspends an entry for its own diff with a fragment-local
`suspend-may-drift:` line; the stamp owes it back verbatim. 3. The stamp writes
`tests/golden/claims/released/v<X.Y.Z>.txt`. 4. A budget raise is a positive delta in a branch
fragment; `budget_raise_gate` compares effective tables (base + fragments) at merge base and head
through one shared loader. 5. Stamp compaction folds fragments into bases and deletes them;
`STAMP_WRITES` and `release_stamp_holds` change. 6. K1 is a separate fixer. 7. Order K1 -> C2 -> S3.

Orchestrator, under mandate 7761231887, pending owner override (the verdict's routed decision):
"RETIRE the claims-autofix job, but only after the legacy-file window is closed." Its retirement
moves to C2c (**R7**, below).

## Owning seams (step 2)

- **C2**: `tests/env_drift.py` owns claim judgement (grammar, `authored_claims`, hygiene,
  may-drift, `STAMP_WRITES`, `release_stamp_holds`). `tests/card_rig.mjs` stays its JS port
  (`parseClaims`, `judgeCardClaims`), pinned to it on shared fixtures in `tests/entities.py`.
  `tools/release/stamp.py` only calls it.
- **S3**: `tools/policy/budget_fragments.py` owns `effective_budgets` and `is_budget_path`. It lives
  under `tools/policy/*.py` because `.github/workflows/budget-raise-gate.yml` restores exactly that
  pathspec from the base, so a PR cannot edit the loader that grades it. `tests/structure.py`,
  `tools/policy/budget_raise_gate.py`, `tools/release/stamp.py`, `tools/audit/merge_fastpath.py`
  and (through the gate's CLI) `tools/policy/policy_lint.mjs` call it; no JS copy of the predicate.

## Fragment identity, both kinds (R6)

- (a) A branch's own fragment of a kind (`claims/solver/`, `claims/card/`, `structure_budgets.d/`)
  is the one path its three-dot adds there; more than one per kind is refused. `own_fragment` finds
  it that way and never re-derives it from the branch name. Only when none exists does a writer
  create one: slug = branch name with `/` -> `-`, or `detached-<head short sha>` with no branch,
  plus `-2`, `-3`, ... while the path exists at the fork point or at `origin/main`.
- (b) The gate refuses an added path that `origin/main` already holds, not only one at the fork
  point: a byte-identical add/add merges silently and leaves the second merge's drift unclaimed on
  main's push run (fork = `HEAD^1`). The refusal names the rename remedy.
- (c) Foreign rule, both kinds: a fork-point fragment modified or deleted (listed `--no-renames`) is
  refused outside a stamp. A budget fragment is read-only to every later branch, as a claim is.

## C2 shape (step 3)

Layout: `tests/golden/claims/{solver,card}/<slug>.txt` in today's grammar (comment notes, bare
`name  # reason`, `shape:`; no `claims-for:`); `tests/golden/may_drift.txt` (the 19 `# may-drift:`
lines, verbatim); the archive per decision 3.

```
claim_fragments(repo, fork, head, kind) -> Fragments(added: {path: text}, foreign: [path], legacy: str|None)
authored_claims_of(frags) -> dict[str, list[str]]   # parse_claim_map over every added fragment
suspended_of(frags) -> set[str]                      # `# suspend-may-drift: <name>` lines in added fragments
```

`head=None` reads the working tree; `CLAIM_HEAD` (#1359) stays the head on a pull request.
`legacy` = the three-dot's authored lines of the old single file, read through today's
`authored_claims` while that file exists (transition).

```
judge:  three_dot_files(fork...head) -> claim_fragments -> authored map --> judge_drift / shaped_leaves / #996 arm
                                                 \-> suspended  --> may_drift(file) - suspended --> judge_drift
stamp:  stamp.py -> compact_fragments(): claims/{solver,card}/*.txt -> released/v<new>.txt; git rm fragments
```

| function (study section 2) | after C2 |
|---|---|
| 1-3, 9 claim / stale / shape / per-kind | unchanged rules over the authored map per kind; messages name the fragment path |
| 6 a line excuses only its own diff | structural: a merged fragment is at every later fork point, never added |
| 7 inherited | an added fragment whose parsed map equals a fork-point fragment's: `INHERITED CLAIMS`, remedy "delete the copied fragment" |
| 8 foreign / record-PR | identity rule (c); a three-dot that cannot move a kind adds no fragment of it |
| 4-5 may-drift, exclusivity | `MAY-DRIFT OUT OF SCOPE` on `may_drift.txt`; `CLAIMED AND MAY-DRIFT` when a claim names an unsuspended entry; new `SUSPENDED WITHOUT CLAIM` when a suspension has no claim of that name or names no entry; `MAY-DRIFT UNCOVERED` = `MAY_DRIFT_ALLOWED` minus (file entries plus `RUNNER_CONDITIONAL_4183`), every tree |
| 10 release expiry | retires with `claims-for:`; `stamp_claims_error` becomes "a stamp tree carries no fragment" |
| 11 notes, 12 driver refusals | fragment comments, archived per release; refusals retire with the driver (C2c) |

Decision 2's "owed back verbatim" holds by construction: no branch edits `may_drift.txt`, the
archive keeps the suspension line. `restore_suspended` and `rewrite_claims`
(`tools/release/stamp.py:639`, `tools/release/stamp.py:689`) retire.

Stamp recognition: `release_stamp_holds` keeps parent count 1, `stamp_ref_allows`, VERSION strictly
ahead, and replaces the `claims-for:` clauses with "no fragment under `claims/{solver,card}/` at
HEAD, no claim line in either legacy file while it exists, and `released/v<VERSION>.txt` added iff
the parent held a fragment or a legacy claim line". `STAMP_WRITES` becomes a predicate over
`git diff --name-status`: today's set (which already holds `M` of both legacy files), `A` of that
archive, `D` under `claims/{solver,card}/`, and in S3b `M` of `tests/structure_budgets.json` and `D`
under `tests/structure_budgets.d/`. **No stamp deletes a legacy file (R9):** a stamp may not write
`tests/closures.json`, `tests/case_closures.json` or `tests/closure.py`, and deleting the files
leaves stale entries in all three, so the deletion is C2c's, an ordinary pull request whose own gate
runs `tests/closure.py`.

**Transition (R7).** Open PRs #4333, #4331, #4324, #4301 edit `claimed_drift.txt`. C2a leaves both
legacy files on main byte-for-byte and reads a branch's authored lines in them as one more fragment,
so no in-flight branch moves. In the C2a-C2b-first-stamp window the legacy file keeps today's
`inherited_claims_error`, and the `claims-autofix` job keeps repairing it exactly as today, so
`ci-autofix.md`'s "wait for the bot" stays true for that file; an inherited *fragment* is never the
job's: its message names the hand remedy. The first stamp after C2b archives the legacy notes and
claims and leaves both files as their header comments, as today's stamp empties them. C2c, after
that stamp, deletes both files, removes the driver and retires the job, the legacy arm of
`inherited_claims_error` and `apply_inherited_claims` together: no window has an inherited red
without its repairer. A branch still editing a legacy file meets one modify/delete conflict at C2c's
merge, answered by moving its lines into a fragment. `_may_drift` reads `may_drift.txt` only; a `# may-drift:` line a
branch removed from the legacy file reads as a `suspend-may-drift:` of that name (none of the four
PRs does).

## S3 shape (step 3)

`tests/structure_budgets.json` stays the base (its keys are the metric set; `recorded_at` stays);
`tests/structure_budgets.d/<slug>.json` = `{"deltas": {"<metric>": <int>}, "reason": "<text>"}`.

```
budget_fragments.py:
  FRAGMENT_DIRS = {"tests/structure_budgets.json": "tests/structure_budgets.d/"}
  effective_budgets(ls, show, sha, path) -> dict | None     # base + sum of fragment deltas
  is_budget_path(path) -> bool                              # a *_budgets.json, or a path under a fragment dir
  fragment_error(base, frag) -> str | None                  # unknown key, non-int, recorded_at, empty
  python3 -I tools/policy/budget_fragments.py --effective <path> [--at <sha>] | --budget-paths <path>...
```

- `ratchet` in `tests/structure.py` reads `effective_budgets`; `regression_rows` runs against it, so
  `--allow-regression` and the #370 refusal are unchanged. From S3b, `--record` writes
  `own_fragment` = measured minus (effective without it), zero rows dropped, file deleted when empty.
- `raises_between` (`tools/policy/budget_raise_gate.py:756`) feeds `file_raises` the effective texts
  at `mb` and `head` for every `FRAGMENT_DIRS` key and skips fragment paths in the per-file loop;
  SCHEMA unchanged, so only-down stays leaf-wise.
- **R1**: `raiseJustification` (`tools/policy/policy_lint.mjs:7356`) selects its trigger paths by
  spawning `budget_fragments.py --budget-paths` (prints the paths `is_budget_path` accepts) instead of
  `endsWith('_budgets.json')`, so a fragment-only raise reaches `budget_raise_gate.py --check-body`.
- **R2**: `file_class` (`tools/audit/merge_fastpath.py:70`) assigns `budget` by `is_budget_path`, so
  a fragment-only budget PR routes serial in `merge_train.py`'s batch.
- Invariants: a fragment may name only base keys (`fragment_error`, added fragments only, n4); a
  metric added or retired edits the base (3 of main's 172 commits touching the table since 2026-10-18,
  `git log --first-parent`), so the count stays "base keys less `recorded_at`" and
  `tools/policy/counts.mjs`, `tools/policy/brief_lint.mjs`, `tools/policy/field_coverage.mjs` do not
  change. Summed `max_*` deltas carry the risk `ledger_merge.py`'s `sum` carries today.
- Stamp (S3b): base := effective, `recorded_at` := the stamp's parent, fragments deleted; refused
  unless every metric of `effective(HEAD)` equals `effective(HEAD^1)`.

**Grader ordering (R5): S3 is p1/p2.** The gate (`budget-raise-gate.yml`) and `merge_train.py`'s
`raise_hold` (`tools/audit/seat/merge_train.py:3413`) both run main's copy. **S3a (p1)** lands the
loader and every reader (ratchet, gate, R1, R2, merge_train predicates) while `--record` still
writes the base; S3a's diff carries no fragment, and any re-record it owes goes to the base as
today. **S3b (p2)**, after S3a merged, switches `--record` to `own_fragment`, adds the stamp fold and
the base-value lock, and drops ledgermerge; its diff carries no fragment either. C2a likewise
carries no claim fragment: it moves no golden.

## Alternatives (step 4)

- One fragment unit per kind as two `UNIT_DIRS`: lost, `env_drift.py --claims-only` reads both
  kinds, so both units select the same scripts.
- Precedence instead of `suspend-may-drift:`: lost, decision 2.
- S3 loader inside `tests/structure.py`: lost, the restore pathspec.
- Fragments that may add keys: lost, forces a JS port of the sum into three `.mjs` readers.
- Slug re-derived from the branch name at each read: lost, R6 (detached heads, recarried and fork
  branches, reused names).
- Shrinking `claims-autofix` to the copy case: lost to the orchestrator's decision above.

## Sibling design (R8)

`design/R11-PRE-SHARED-FILES` (approved at 20cafac7df) designs the same seams differently: budgets
by a merge-base ceiling and a `record-autofix` fold, closures by per-branch fragments (its M1, M2,
M3 for those two artifacts, and G1's budget clause). S3 and K1 supersede exactly those mechanisms,
so no seat builds both; C2c deletes `_stamp_emptied_side` (`tests/env_drift.py:1904`, that design's
part 5, #3837) with the driver. The r11 roster entry, which reads `done` with parts 2-4 unbuilt,
carries the supersession: the orchestrator writes it when this design is approved.

## Readers and writers, by part (step 5)

- C2a `tests/env_drift.py:241` `CLAIM_FILE`; `:1336` `_parse_claims`; `:1428` `_may_drift`; `:1489`
  `may_drift_error`; `:1540` `may_drift_coverage_error`; `:1787` `inherited_claims_error` (fragment
  arm added, legacy arm kept); `:2415` `claim_kinds`; `:2434` `foreign_claim_file_error`; `:2688`
  `check_claims_hygiene`; `:2768` `excusing_claims`.
- C2a JS **(R3)**: `tests/card_rig.mjs:655` `parseClaims`; `:723` `judgeCardClaims`;
  `tests/card_drift.mjs:782` `treeClaims`; `tests/card_drift.mjs:819` `judgeCardClaims`;
  `tests/card.mjs:12745` the unguarded `CLAIM_FILE` read (reads fragments, tolerates an absent
  legacy file). Fixtures moving to fragments: `tests/entities.py:25596` `_1255_ONE`,
  `tests/card.mjs:12850`-12916 (`ONE`, `TWO`, `foreign`). C2a and C2b add Python/JS agreement pins.
- C2b `tests/env_drift.py:1583` `claim_version_error`; `:1636` `stamp_claims_error`; `:2334`
  `STAMP_WRITES`; `:2346` `release_stamp_holds`; JS **(R3)** `tests/card_rig.mjs:757`
  `claimVersionError` and its callers `tests/card_drift.mjs:808` `stampError` and
  `tests/card.mjs:12747`; `tests/entities.py:25515` `_unstamped_problem`; `tools/release/stamp.py:639`
  `restore_suspended`, `:689` `rewrite_claims`, `:3197` `CLAIM_FILES`;
  `tools/audit/seat/orchestrator_tick.py:141` `CLAIMS_FOR`;
  `dev/audit/harnesses/ci-version-edit/recheck_stamp_forgery.py` re-pointed at the new clauses.
- C2b, further sites **(R9)**: `tools/release/stamp.py:159-162` is the one `CLAIM_FILES` list (the
  verdict's `:160-161` and the note's former `:3197` are the same tuple): its uses are the rewrite
  loop at `:3197-3212`, the staged paths at `:3243-3246` and the dry-run self-test at `:1979-2001`, all
  re-pointed at the archive write; the `rewrite_claims`/`restore_suspended` self-tests at
  `:1077-1117` and the docstring at `:123` retire with those functions.
  `tools/audit/seat/orchestrator_tick.py:137` `CLAIM_FILES` and the `claims` check at `:1508-1525`
  (a touched claim file's `claims-for:` against VERSION) retire with `claims-for:`, with their
  self-test at `:3477-3487` and the docstring at `:36`; a fragment carries no stamp to check.
  `dev/programme/HANDOVER.md:178-179` and `:1064` (the stamp emptying `claims-for:`) are updated in
  C2b's diff, outside the policy set.
- C2a `tests/closure.py:487` `UNIT_DIRS` gains `tests/golden/claims/` and `may_drift.txt`;
  `tools/audit/merge_fastpath.py:32` `CLAIM_FILES`; `tools/pr/prepr.sh:5041` step 6 lists added
  fragments and refuses foreign ones.
- C2a, further sites **(R9)**: `tools/pr/prepr.sh:3110-3135`, step 6's self-test fixture, gains the
  fragment arms beside its legacy-file arms (an own added fragment passes; a copy of main's fragment
  is refused naming the hand remedy; a fork-point fragment modified is refused); its legacy arms stay
  until C2c. `tools/audit/seat/merge_train.py:11815` (the "workflow, claim, budget and grader changes
  go serial" fixture) and `:12237`/`:12245` (overlap-grade cars) gain a
  `tests/golden/claims/solver/x.txt` twin of the claim car, so `merge_fastpath`'s claim class is
  pinned on a fragment. `.github/workflows/tests.yml:14` header comment names the fragment layout.
- C2c `.github/workflows/tests.yml:2891` claims-autofix job and `tests/env_drift.py:1730`
  `apply_inherited_claims` (R7); `tools/policy/policy_lint.mjs:6926` `AUTOFIX_BOT_COMMITS` entry;
  `tools/pr/app_approve.sh:253` inherited carry rule and `:266` `claim_driver_wrote`;
  `tests/env_drift.py:2037` `merge_claim_file`, `:2195` `install_merge_driver` (1829-2290, with
  `_stamp_emptied_side`); `tools/pr/merge_main_bot.py:645` `claim_driver`;
  `tools/audit/seat/merge_train.py:1743` `claim_attr`; `tools/audit/seat/remerge_main.sh:11`,
  `tools/audit/seat/review_carry.py:480`, `tools/audit/seat/churn_guard_selftest.py:442`
  `claimnotes`; `.claude/hooks/session-start.sh:95`; `.gitattributes` lines 13-14;
  `tests/closure.py:2705` remedy text; `dev/audit/harnesses/claim_merge_census.py` and
  `dev/audit/harnesses/claim_merge_mutants.py` headed historical-only.
- C2c, further sites **(R9)**:
  - The deletion of both legacy files, with everything that names them in the same diff:
    `tests/closure.py:4189-4207`, the #527 shrink guard, drops `tests/golden/card_claimed_drift.txt`
    from `raw_six` (the five left stay a strict subset of `tests/card_drift.mjs`'s closure, so the pin
    holds at both ends) and its count wording; `tests/closure.py:1886` comment. The stale closure
    entries are re-derived in the same diff: `tests/closures.json:1122` (`tests/card.mjs`), `:1274`
    (`tests/card_drift.mjs`), `:2665-2666` (`tests/entities.py`), `:3161-3162`
    (`tests/env_drift.py`), `:4739-4740` (`tests/golden.py`), and `tests/case_closures.json:328`
    (its `files` inventory); if K1 has landed, the same entries in K1's per-script files.
  - `tools/audit/seat/merge_train.py:1135-1155` `dirty_repair` and the `text_merge` docstring
    ("absorb main locally with the claimnotes driver"): a conflict in a claim file becomes a content
    conflict like any other, since fragments cannot conflict; its K15 (c) self-test at `:11280-11346`
    and the `:1586` comment go with it.
  - `tools/audit/seat/orchestrator_tick.py:4819-4867`, the claimnotes repair self-test, mirrors the
    same change.
  - `tools/pr/app_approve.sh:334` (the `merge=claimnotes` lookup in `.gitattributes`) and `:514`
    (the claimnotes union arm), beside `:253`/`:266`; the `claimnotes` arm of `driver_wrote` at
    `:269-275`, the `:74` comment, the claimnotes fixtures at `:1851-1943`, and the
    `claims: drop the claims main already carries` carry fixtures at `:960-966`, which retire with
    the `AUTOFIX_BOT_COMMITS` entry.
  - `tools/pr/merge_main_bot.py:391` and `:645-688`, the claimnotes fixtures around `claim_driver`;
    `tools/audit/seat/review_carry.py:439` fixture beside `:480`; `.claude/hooks/session-start.sh:12`,
    `:93-96` and its self-test at `:201-204`; `.github/workflows/tests.yml:2820` and `:2913` inside
    the job; `.gitattributes:4` comment.
  - Instrument pages: `tools/audit/seat/INSTRUMENTS.md:107`,
    `tools/audit/seat/instruments/remerge_main.sh.md:3`, `orchestrator_tick.py.md:9`,
    `merge_train.py.md:121`, `app_approve.sh.md:7`.
- Docs readers **(R4)**: `tests/README.md:302` and `:425` (C2b: `claims-for:`, the card file path),
  `tests/run.sh:792` comment (C2a path).
- S3a `tests/structure.py:3648` `ratchet`; `tools/policy/budget_raise_gate.py:756`
  `raises_between`, `:168` `SUFFIX`; `tools/policy/policy_lint.mjs:7356` `raiseJustification` (R1);
  `tools/audit/merge_fastpath.py:70` `file_class` (R2); `tools/audit/seat/merge_train.py:1351`
  `STRUCTURE_BUDGETS`, `:3433` `SUFFIX`, lines 3459 and 3730 (each becomes `is_budget_path`);
  `tools/pr/outside.py:207` refused paths gain the fragment directory; `tests/closure.py:487` gains
  `tests/structure_budgets.d/`.
- S3a, further sites **(R9)**:
  - `tools/policy/agreement.mjs:493`, the `budget-raise` concept, and its Python twin
    `tools/policy/agreement_py.py:325` `budget_raise()`: the corpus gains a fragment-only raise row
    and a fragment-only lowering row, and `raises_between` and `Train.raise_hold` must agree on both.
  - `tools/pr/prepr.sh:2522-2541`, the raise-gate self-test, copies `budget_raise_gate.py` alone into
    a throwaway repository; it copies `budget_fragments.py` beside it and gains a fragment-only
    raise branch (constraint d2).
  - `tools/policy/budget_raise_gate.py:1465-1610` self-test gains fragment-only raise, lowering and
    malformed-fragment arms; `:12` docstring.
  - `tools/audit/seat/merge_train.py:1541` `RAISE_FIXTURE`, `:6094` (the `show_fail` fixture keyed
    on the `_budgets.json` suffix, which also answers fragment reads), and `:11815-11830` (the
    structure-budget batching fixtures, which gain a fragment-only twin); docstrings at `:85`,
    `:118`, `:3419`, `:7182`. `tools/audit/seat/queue_pre_flight.py:548` follows `RAISE_FIXTURE`;
    `:55` docstring.
  - `tools/pr/outside.py:732-752` self-test gains a `tests/structure_budgets.d/x.json` path that must
    classify R; `:38` docstring. `tools/policy/policy_lint.mjs:4259-4260` fixtures gain a
    fragment-only path; `:7341` comment. `.github/workflows/budget-raise-gate.yml:2` comment.
  - `tests/features.py:43540-43548` and `tests/entities.py:39012-39112` drive the real ratchet over a
    scratch table by swapping `BUDGET_FILE` (constraint d1).
- S3b `tests/structure.py:3576` `record_budgets`; `tools/release/stamp.py:3197` fold;
  `tools/merge/ledger_merge.py:97` `LEDGERS` and `.gitattributes` drop the structure entry;
  fixtures `tools/pr/app_approve.sh:1950` (re-pointed at another ledger), `tools/pr/app_push.sh:1205`,
  `tools/pr/prepr.sh:3341`; `tests/features.py:43540` `_hpo_g_record` (a `record_budgets` fixture)
  asserts the fragment write; `tools/merge/ledger_merge.py:638` self-test arm and `:9-34` docstring
  drop the structure table.
- No change: `tools/policy/counts.mjs`, `tools/policy/brief_lint.mjs`,
  `tools/policy/field_coverage.mjs` (keys only); `tools/pr/ci_predict.py`;
  `dev/governance/rules/ratchet-budgets.md` (policy caps only). From the R9 sweep:
  `tools/audit/seat/orchestrator_tick.py:4425` (reads the gate's log; the path is fixture text),
  `tools/pr/app_approve.sh:1995` (a content-change carry refusal, path-agnostic),
  `tools/pr/app_push.sh:266` (comment on `--base`), `tools/ci/prelude.py:969` (machinery fixture),
  `tools/audit/seat/bus.sh:2728` (reads `outside.py`'s class), `.github/CODEOWNERS:85` (comment);
  every hit naming only `mutation_`, `coverage_`, `stress_`, `typing_`, `cycle_`, `ci_`, `policy_`,
  `machinery_` or `features_frozen_budgets.json`, those tables keep no fragments;
  `tools/ci/selftest_closures.json` names no claim file and is re-measured by its own absorb job;
  `.agents/skills/policy-rules/SKILL.md:14-15` and the `.claude/rules/`, `.cursor/rules/` copies
  regenerate with `rules_sync.mjs`.

## Policy diff (owner's approving review at merge)

- **C2a**: `CLAUDE.md` rule 3 (claims in the branch's own fragment, identity rule, may-drift file,
  suspension line, legacy files accepted until C2c deletes them);
  `dev/governance/rules/claim-files.md` rewritten short (layout, identity, suspension, foreign
  refusal, shape grammar, transition, n7, n8); `dev/governance/roles/fixer.md` step 4 path;
  `dev/governance/rules/ci-autofix.md` `INHERITED CLAIMS` row scoped to the legacy files.
- **C2b**: `CLAUDE.md` rule 3 drops `claims-for:` = `VERSION`.
- **C2c**: `claim-files.md` drops the driver and the transition; `ci-autofix.md` drops the
  `INHERITED CLAIMS` row; `CLAUDE.md` index lines for `ci-autofix.md` ("three jobs" -> two) and
  `claim-files.md`; `dev/governance/roles/orchestrator.md:159` (section 6, the `claimnotes` driver
  sentence) **(R4)**; `ci-autofix.md`'s `paths:` frontmatter (lines 5-6) drops the two legacy
  files with them.
- **S3a**: none (readers only). **S3b**: `CLAUDE.md` rule 2 (count = base keys less `recorded_at`; a
  re-record writes the branch's fragment; a raise is a positive delta graded on the effective table);
  `fixer.md` budget paragraph.
- Each part regenerates `.claude/rules/` and `.cursor/rules/` with `node tools/policy/rules_sync.mjs`;
  `policy_budgets.json` caps only go down.

## Parts, after-edges, evidence (steps 6-7)

| part | size | after | failing test first | mutation targets | null control |
|---|---|---|---|---|---|
| C2a readers, may_drift.txt, identity | L | K1 merged | entities.py: an added solver fragment excuses its drift, a fork-point one excuses nothing, a path `origin/main` holds is refused; JS twin via `judgeCardClaims` | `authored_claims_of`, foreign test, `suspended_of`, coverage set, the origin/main-held test | at 99d5cea938: authored maps of #4333/#4331/#4324/#4301 identical under old and new readers; `_may_drift` 20 names equal; coverage `None` |
| C2b stamp compaction, claims-for retirement | M | C2a | stamp.py self-test: two fragments -> archive written, both deleted, `release_stamp_holds` true; same tree with two parents false; `card.mjs` passes with a header-only legacy card file carrying no `claims-for:` line | `release_stamp_holds` clauses, `compact_fragments` deletion list, `stamp_claims_error` | archive = fragments + legacy files; a stamp with no fragment writes none |
| C2c legacy deletion, driver and claims-autofix retirement | M | first stamp after C2b | session-start expects no `merge.claimnotes`; app_approve refuses a claimnotes-driver tree; no workflow job writes `ci: drop inherited claims`; `card.mjs` and `closure.py`'s #527 guard pass with both legacy files deleted | `gitattributes_error` gone; `bot_paths` arms | `git merge-tree` of two fragment-adding branches: no conflict |
| S3a loader and readers (p1) | L | C2b | structure.py self-test: base 10 + fragments -3, +1 -> 8; raise gate, `raiseJustification` and `file_class` read a fragment-only `+1` as a raise | `effective_budgets` sum, `is_budget_path`, fragment skip in `raises_between` | `effective_budgets(origin/main)` equals the table; replay of the last 20 structure-touching merges: ledgermerge `sum` = base + fragments |
| S3b writer switch, fold, base lock (p2) | M | S3a, C2b | `--record` writes only `own_fragment`; fold equality refusal; a branch editing an existing base value refused | fold equality, base-value lock, `own_fragment` selection | a stamp with no fragment leaves the base byte-identical but `recorded_at` |

Hot files against the 9 open PRs (`gh pr list --state open --json files`): `tests/entities.py` (8),
`tests/closures.json` (4), `tests/golden/claimed_drift.txt` (#4333, #4331, #4324, #4301; transition),
`tests/structure_budgets.json` (#4324), `tests/golden/card_claimed_drift.txt` (#4324),
`.github/workflows/tests.yml` (#4332). None touches `env_drift.py`, `card_rig.mjs`, `stamp.py`,
`structure.py`, `budget_raise_gate.py` or the policy files. K1 shares `tests/closure.py`
`UNIT_DIRS`, `tests/closures.json`, `tools/pr/prepr.sh` and the closures-autofix block of
`tests.yml`: hence K1 -> C2a. Stamp-touching parts (C2b, S3b) run serial, each right after a stamp.
Policy-bearing parts (C2a, C2b, C2c, S3b) merge serial on the owner's review. Carries: none owed or
received; the R8 supersession is a roster edit, not a carry.

## Fixer constraints (verdict notes n1-n12, designer additions d1-d2)

- n1: `claim_fragments` reads only `claims/solver/*.txt` and `claims/card/*.txt`; an added path
  anywhere else under `tests/golden/claims/`, `released/` included, is refused outside the stamp.
- n2: every three-dot listing for the foreign test runs `--no-renames`.
- n3: the foreign refusal for a revert names the remedy: restore the fragment, claim the revert's
  own drift in a new one.
- n4: `fragment_error`'s unknown-key refusal applies to added fragments only; loading at a fork
  point or on main drops entries for retired keys. S3b's base-value lock allows a key added or
  removed in a diff that also changes `tests/structure.py`.
- n5: `effective_budgets` fails closed in the gate: a `fragment_error` or a JSON parse failure at
  `mb` or `head` is a refusal, never a skipped file.
- n6: `compact_fragments` groups each fragment under a `# released-in: v<X.Y.Z>` header, the
  release whose stamp first follows the fragment's adding merge on main's first-parent line, so
  fragments merged between C2a and C2b survive the old-format stamps and archive correctly.
- n7: `claim-files.md` states the behaviour change: a merged `suspend-may-drift:` stops binding
  later branches at once, where a legacy-file suspension bound them until the stamp.
- n8: `claim-files.md` states that `tools/pr/outside.py` refuses `tests/golden/` to outside PRs,
  so an outside contributor's claim rides our own PR's fragment.
- n9: identity rule (b)'s "path `origin/main` already holds" reads the run's reference,
  `GOLDEN_REF` (`origin/main` on a pull request, `HEAD^1` on main's push run;
  `tests/env_drift.py:1399` `fork_point`, `:2986`), never a literal `origin/main`, which on main's
  push run is HEAD and would refuse every newly merged fragment.
- n10: `raiseJustification`'s `--budget-paths` spawn fails closed as the `--check-body` spawn does:
  a status other than 0 is a refusal naming the failure, never "no budget path".
- n11: each `tests/entities.py` fixture that writes a legacy claim file moves with the function it
  pins, in that function's part. The sweep's clusters, all claim-term: `25484-25534`
  (`_unstamped_problem`, C2b), `25596-25598` (`_1255_ONE`, C2a), `26144-26318`, `26414-26521`,
  `26641-26662`, `26780-26820`, `26920`, `27009-27131`, `27189-27250`, `27312-27397`,
  `27564-27587`, `27631-27679`, `28067`, `34395-34420`, `34590-34591`, `47890-47927`.
  `capture_reaches(["tests/golden/claimed_drift.txt"])` at `47890` takes a fragment path by C2c.
- n12, checked at 99d5cea938: `dev/governance/rules/claim-files.md`'s `paths:` is already
  `tests/golden/**`, which matches `tests/golden/claims/**` and `tests/golden/may_drift.txt`, so it
  needs no new glob. `dev/governance/rules/ci-autofix.md` (lines 5-6) names only the two legacy
  files and gains no fragment glob, since no fragment is ever the bot's (C2a's message names the
  hand remedy); C2c drops those two lines.
- d1: in working-tree mode `effective_budgets` finds the fragment directory relative to the table
  it was given (`BUDGET_FILE.parent / "structure_budgets.d"`), never from the repository root, so
  the fixtures that swap `BUDGET_FILE` for a scratch table (`tests/features.py:43540-43548`,
  `tests/entities.py:39012-39112`) read zero fragments and not the live tree's deltas.
- d2: every Python reader loads `budget_fragments.py` by file path from its own `__file__`
  (`importlib.util.spec_from_file_location`), never by `import` resolution: the gate runs under
  `python3 -I`, which leaves the script directory off `sys.path`. The gate loads it from its own
  directory, which `budget-raise-gate.yml` restores (`tools/policy/*.py`) and prepr's fixture
  populates (`tools/pr/prepr.sh:2522-2541`).
