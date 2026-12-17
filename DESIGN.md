# R11-SHARED-LIST-FRAGMENTS, parts C2 (claim fragments) and S3 (structure budget delta fragments)

Architect note (designer.md). Read at `origin/main` 99d5cea938 (no predecessor handoff head: K1 is
dispatched, unbuilt). Input: the shared-list study (sections 2-5). Every reader below was enumerated
at that SHA with `git grep -n -e claimed_drift -e claimnotes -e claims-for` and
`git grep -n structure_budgets`, archives and round records excluded as historical.

New names this note introduces (not in the tree, by design): `tools/policy/budget_fragments.py`,
`tests/golden/may_drift.txt`, `tests/golden/claims/`, `tests/structure_budgets.d/`, and the
functions `claim_fragments`, `authored_claims_of`, `suspended_of`, `compact_fragments`,
`effective_budgets`, `is_budget_path`, `fragment_error`, `FRAGMENT_DIRS`.

## Owner decisions (2026-12-17), binding

1. C2 approved: per-branch fragments `tests/golden/claims/{solver,card}/<slug>.txt`; `claims-for:`
   and the `claimnotes` driver retire; may-drift moves to its own file.
2. May-drift exclusivity stays strict; a branch suspends an entry for its own diff with a
   fragment-local `suspend-may-drift:` line; the stamp owes it back verbatim.
3. The stamp writes the per-release archive `tests/golden/claims/released/v<X.Y.Z>.txt`.
4. A budget raise is a positive delta in a branch fragment; `budget_raise_gate` compares the
   effective tables (base + fragments) at merge base and head through one shared
   `effective_budgets(tree)` loader.
5. Stamp compaction: the stamp folds fragments into bases, deletes them, writes the archive;
   `STAMP_WRITES` and `release_stamp_holds` change.
6. K1 (closures timings to per-script files) is a separate fixer. 7. Order K1 -> C2 -> S3.

## Owning seams (step 2)

- **C2**: `tests/env_drift.py` owns claim judgement (it already owns the grammar, `authored_claims`,
  hygiene, may-drift, `STAMP_WRITES`, `release_stamp_holds`). `tests/card_rig.mjs` is its existing
  JS port (`parseClaims`, `judgeCardClaims`) and stays a port, pinned to it on shared fixtures in
  `tests/entities.py`. `tools/release/stamp.py` only calls it. One owner, no split.
- **S3**: a new `tools/policy/budget_fragments.py` owns `effective_budgets`. It must live under
  `tools/policy/*.py` because `.github/workflows/budget-raise-gate.yml` restores exactly that
  pathspec from the base commit: placed in `tests/structure.py`, the gate would import the head's
  copy and a pull request could edit the loader that grades it. `tests/structure.py` (ratchet,
  `--record`), `tools/policy/budget_raise_gate.py` (`raises_between`) and `tools/release/stamp.py`
  (fold) call it. JS readers need keys only, see S3 invariants.

## C2 shape (step 3)

Layout: `tests/golden/claims/solver/<slug>.txt`, `tests/golden/claims/card/<slug>.txt` (today's
grammar: comment notes, bare `name  # reason`, `shape:`; no `claims-for:`);
`tests/golden/may_drift.txt` (the 19 `# may-drift:` lines, verbatim); the archive per decision 3.
Slug = the branch name with `/` -> `-` (unique among open branches; a group id is not, since one
group ships several parts). A fragment whose path exists at the fork point is refused.

New interface in env_drift.py, replacing `_claimed`/`_claimed_at` as the claim source:

```
claim_fragments(repo, fork, head, kind) -> Fragments(added: {path: text}, foreign: [path], legacy: str|None)
authored_claims_of(frags) -> dict[str, list[str]]   # parse_claim_map over every added fragment
suspended_of(frags) -> set[str]                      # `# suspend-may-drift: <name>` lines in added fragments
```

`head=None` reads the working tree; `CLAIM_HEAD` (#1359) stays the head on a pull request. `foreign`
= a fork-point fragment modified or deleted. `legacy` = the three-dot's authored lines of the old
single file, read through today's `authored_claims` for one release (transition, below).

```
judge:  three_dot_files(fork...head) -> claim_fragments -> authored map --> judge_drift / shaped_leaves / #996 arm
                                                 \-> suspended  --> may_drift(file) - suspended --> judge_drift
stamp:  stamp.py -> compact_fragments(): read claims/{solver,card}/*.txt -> released/v<new>.txt; git rm fragments
```

How each kept function survives (study section 2 numbering):

| function | after C2 |
|---|---|
| 1-3, 9 claim / stale / shape / per-kind | unchanged rules over the authored map per kind; messages name the fragment path |
| 6 a line excuses only its own diff | structural: a merged fragment is at every later fork point, so it is never added |
| 7 inherited | an added fragment whose parsed map equals a fork-point fragment's map: `INHERITED CLAIMS`, same text |
| 8 foreign / record-PR | a three-dot that cannot move a kind adds no fragment of it; any `foreign` path refused unless the stamp |
| 4-5 may-drift, exclusivity | `MAY-DRIFT OUT OF SCOPE` on `may_drift.txt`; `CLAIMED AND MAY-DRIFT` when an authored claim names an unsuspended entry; new `SUSPENDED WITHOUT CLAIM` when a suspension has no authored claim of that name, or names no entry; `MAY-DRIFT UNCOVERED` = `MAY_DRIFT_ALLOWED` minus (file entries plus `RUNNER_CONDITIONAL_4183`), on every tree, no VERSION clause |
| 10 release expiry | retires with `claims-for:`; expiry is the three-dot; `stamp_claims_error` becomes "a stamp tree carries no fragment" |
| 11 notes | fragment comments; the archive keeps them per release |
| 12 driver refusals | retire with the driver (C2c) |

"The stamp owes it back verbatim" (decision 2) holds by construction: a branch never edits
`may_drift.txt`, so compaction leaves it byte-identical; the archive keeps the suspension line.
`restore_suspended` and `rewrite_claims` (`tools/release/stamp.py:639`, `tools/release/stamp.py:689`) retire.

Stamp recognition (decision 5): `release_stamp_holds` keeps parent count 1, `stamp_ref_allows`,
VERSION strictly ahead; replaces the `claims-for:` clauses with "no fragment under
`claims/{solver,card}/` at HEAD, and `released/v<VERSION>.txt` added iff the parent held one";
`STAMP_WRITES` becomes a predicate over `git diff --name-status`: today's set, plus `A` of that
archive, `D` under `claims/{solver,card}/`, `D` of the two legacy files (once), and in S3b `M` of
`tests/structure_budgets.json` and `D` under `tests/structure_budgets.d/`.

**Transition (in-flight branches).** Open PRs #4333, #4331, #4324, #4301 edit `claimed_drift.txt`
today. C2a leaves both legacy files on main byte-for-byte and reads a branch's authored lines in them
as one more fragment (today's `authored_claims`), so no in-flight branch moves. The first stamp after
C2b moves the legacy notes into that release's archive and deletes the files; a branch still editing
them then meets one modify/delete conflict, answered by moving its lines into a fragment
(`claim-files.md` says so). The driver stays installed until that stamp; C2c removes it.
During the transition `_may_drift` reads `may_drift.txt` only, and a `# may-drift:` line a branch
removed from the legacy file reads as a `suspend-may-drift:` of that name (none of the four PRs does).

## S3 shape (step 3)

`tests/structure_budgets.json` stays the base (its keys are the metric set, `recorded_at` stays);
`tests/structure_budgets.d/<slug>.json` = `{"deltas": {"<metric>": <int>}, "reason": "<text>"}`.

```
budget_fragments.py:
  FRAGMENT_DIRS = {"tests/structure_budgets.json": "tests/structure_budgets.d/"}
  effective_budgets(ls, show, sha, path) -> dict | None     # base + sum of fragment deltas
  is_budget_path(path) -> bool                              # a budget file, or a path under a fragment dir
  fragment_error(base, frag) -> str | None                  # unknown key, non-int, recorded_at, empty
  python3 -I tools/policy/budget_fragments.py --effective <path> [--at <sha>]   # prints the JSON
```

- `ratchet` in `tests/structure.py` reads `effective_budgets` where it loads the table today. `--record` writes the
  branch's own fragment = measured minus (effective without it), zero rows dropped, file deleted when
  empty; `regression_rows` runs against the effective table, so `--allow-regression` and the
  #370 refusal are unchanged. A gain is still recorded by the PR that earned it (#350).
- `raises_between` (`tools/policy/budget_raise_gate.py:756`) feeds `file_raises` the effective texts at `mb` and
  `head` for every `FRAGMENT_DIRS` key and skips fragment paths in the per-file loop; SCHEMA is
  unchanged, so only-down is leaf-wise as today.
- Invariants: a fragment may name only keys present in the base (`fragment_error`); a metric added
  or retired edits the base (rare: the key set changed in 3 of main's 172 commits touching the table since
  2026-10-18, `git log --first-parent`), so
  the count stays "base keys less `recorded_at`" and `tools/policy/counts.mjs`,
  `tools/policy/brief_lint.mjs` and `tools/policy/field_coverage.mjs`, which read keys only, do not
  change. Summed `max_*` deltas carry the same risk `ledger_merge.py`'s `sum` carries today.
- Stamp (S3b): base := effective, `recorded_at` := the stamp's parent, fragments deleted; refused
  unless every metric of `effective(HEAD)` equals `effective(HEAD^1)`.
- Transition: until S3b a branch may still edit the base (open PR #4324 does) and the `ledgermerge`
  driver still merges it; S3b refuses a branch's edit of an existing base value.

## Alternatives (step 4)

- One fragment unit per kind (`claims/solver/`, `claims/card/` as two `UNIT_DIRS`) instead of one
  `tests/golden/claims/` unit: lost, because `env_drift.py --claims-only` reads both kinds, so both
  units would select the same scripts.
- Precedence instead of `suspend-may-drift:` - lost: decision 2.
- S3 loader inside `tests/structure.py`: lost, the restore pathspec (above).
- Fragments that may add keys: lost, it forces a JS port of the sum into three `.mjs` readers.
- Retire `recorded_at` with S3: lost for now; it would change the counting rule's text and four
  readers for no conflict gain, since only the stamp writes the base.

## Readers and writers, by part (step 5)

Part letters: C2a readers, C2b stamp, C2c driver, S3a loader, S3b fold (table below). One
citation per line, each with the symbol it pins.

- C2a `tests/env_drift.py:241` `CLAIM_FILE`; `tests/env_drift.py:1336` `_parse_claims`;
  `tests/env_drift.py:1428` `_may_drift` (reads `may_drift.txt`); `tests/env_drift.py:1489`
  `may_drift_error`; `tests/env_drift.py:1540` `may_drift_coverage_error`; `tests/env_drift.py:1730`
  `apply_inherited_claims`; `tests/env_drift.py:1787` `inherited_claims_error`;
  `tests/env_drift.py:2415` `claim_kinds`; `tests/env_drift.py:2434` `foreign_claim_file_error`;
  `tests/env_drift.py:2688` `check_claims_hygiene`; `tests/env_drift.py:2768` `excusing_claims`.
- C2b `tests/env_drift.py:1583` `claim_version_error`; `tests/env_drift.py:1636`
  `stamp_claims_error`; `tests/env_drift.py:2334` `STAMP_WRITES`; `tests/env_drift.py:2346`
  `release_stamp_holds`. C2c `tests/env_drift.py:2037` `merge_claim_file`;
  `tests/env_drift.py:2195` `install_merge_driver` (with 1829-2290, the driver's helpers).
- C2a `tests/card_rig.mjs:655` `parseClaims`; `tests/card_rig.mjs:723` `judgeCardClaims`;
  `tests/card_drift.mjs:819` `judgeCardClaims`. C2b `tests/card_rig.mjs:757` `claimVersionError`.
- C2a `tests/entities.py:25596` `_1255_ONE` fixtures move to fragments.
- C2b `tests/entities.py:25515` `_unstamped_problem` retires with the stamp line. Both parts add Python/JS agreement pins on shared fragment fixtures.
- C2b `tools/release/stamp.py:639` `restore_suspended`; `tools/release/stamp.py:689`
  `rewrite_claims`; `tools/release/stamp.py:3197` `CLAIM_FILES` (the write and `git add`). S3b adds
  the fold there.
- C2b `.github/workflows/tests.yml:2891` `apply_inherited_claims`: the claims-autofix job retires
  (a fragment is inherited only by a deliberate copy); `tools/policy/policy_lint.mjs:6926`
  `AUTOFIX_BOT_COMMITS` drops its entry; `tests/closure.py:2705` `claimed_drift` remedy text.
- C2a `tests/closure.py:487` `UNIT_DIRS` gains `tests/golden/claims/`, plus the may-drift file as a
  file entry; S3a adds `tests/structure_budgets.d/`.
- C2a `tools/audit/merge_fastpath.py:32` `CLAIM_FILES` (the `claim` class covers fragments);
  `tools/pr/prepr.sh:5041` `claimed_drift` step 6 lists added fragments and refuses foreign ones.
- C2b `tools/audit/seat/orchestrator_tick.py:141` `CLAIMS_FOR` retires (a claim edit is a fragment
  named for the branch instead). C2b `tools/pr/app_approve.sh:253` `claimed_drift`: the inherited
  carry rule retires.
- C2c `tools/pr/app_approve.sh:266` `claim_driver_wrote`; `tools/pr/merge_main_bot.py:645`
  `claim_driver`; `tools/audit/seat/merge_train.py:1743` `claim_attr`;
  `tools/audit/seat/remerge_main.sh:11` `claimnotes`; `tools/audit/seat/review_carry.py:480`
  `claimnotes`; `tools/audit/seat/churn_guard_selftest.py:442` `claimnotes`;
  `.claude/hooks/session-start.sh:95` `env_drift` (driver install); `.gitattributes` lines 13-14.
- C2c harnesses: `dev/audit/harnesses/claim_merge_census.py` and
  `dev/audit/harnesses/claim_merge_mutants.py` become historical-only (header says so);
  C2b re-points `dev/audit/harnesses/ci-version-edit/recheck_stamp_forgery.py` at the new clauses.
- S3a `tests/structure.py:3576` `record_budgets`; `tests/structure.py:3648` `ratchet`;
  `tools/policy/budget_raise_gate.py:756` `raises_between`; `tools/policy/budget_raise_gate.py:168`
  `SUFFIX`; `tools/audit/seat/merge_train.py:1351` `STRUCTURE_BUDGETS`;
  `tools/audit/seat/merge_train.py:3433` `SUFFIX`, likewise its lines 3459 and 3730:
  each suffix test becomes the gate's new path predicate; `tools/pr/outside.py:207` `mutation_ledger` (the refused-path list
  gains the fragment directory); fixtures at `tools/pr/app_push.sh:1205` `max_cc`,
  `tools/pr/prepr.sh:3341` `class_excess_loc`.
- S3b `tools/merge/ledger_merge.py:97` `LEDGERS` and `.gitattributes` drop the structure entry.
- S3b `tools/pr/app_approve.sh:1950` `ledgermerge`: its fixture re-points at another ledger file.
- No change: `tools/policy/counts.mjs`, `tools/policy/brief_lint.mjs`,
  `tools/policy/field_coverage.mjs` (keys only); `tools/pr/ci_predict.py` (reads neither list);
  `dev/governance/rules/ratchet-budgets.md` (policy caps only).

## Policy diff (owner's approving review at merge)

- **C2a**: `CLAUDE.md` rule 3 (claims live in a branch's own fragment; may-drift in
  `may_drift.txt`; suspension line; legacy files accepted until the next stamp);
  `dev/governance/rules/claim-files.md` rewritten short (layout, slug, suspension, foreign refusal,
  shape grammar kept, transition); `dev/governance/roles/fixer.md` step 4 path.
- **C2b**: `CLAUDE.md` rule 3 drops `claims-for:` = `VERSION`, and the index line for
  `ci-autofix.md` ("three jobs" -> two); `dev/governance/rules/ci-autofix.md` drops the
  `INHERITED CLAIMS` row and its paths; `claim-files.md` drops the transition paragraph after the stamp.
- **C2c**: `claim-files.md` drops the driver; `CLAUDE.md` index line for `claim-files.md`.
- **S3a**: `CLAUDE.md` rule 2 (the count is the base table's keys less `recorded_at`; a re-record
  writes the branch's fragment; a raise is a positive delta, graded on the effective table);
  `fixer.md` budget paragraph (`--record` writes the fragment). `ratchet-budgets.md` governs the
  policy caps only and does not change.
- Each part regenerates `.claude/rules/` and `.cursor/rules/` with `node tools/policy/rules_sync.mjs`;
  `policy_budgets.json` caps only go down.

## Parts, after-edges, evidence (steps 6-7)

| part | size | after | failing test first | mutation targets | null control |
|---|---|---|---|---|---|
| C2a readers + may_drift.txt + transition | L | K1 merged (closure.py `UNIT_DIRS`, prepr.sh, closures.json) | entities.py: a branch adding a solver fragment with a claim excuses that drift and a fork-point fragment excuses nothing; JS twin through `judgeCardClaims` | `authored_claims_of`, the foreign test, `suspended_of`, the coverage set expression | at 99d5cea938: authored maps of #4333/#4331/#4324/#4301 identical under old and new readers; `_may_drift` maps equal (20 names); coverage `None` |
| C2b stamp compaction, claims-for retirement | M | C2a | stamp.py self-test: a stamp over two fragments writes the archive, deletes both, `release_stamp_holds` true; a forged branch commit with the same tree and two parents false | `release_stamp_holds` clauses, `compact_fragments` deletion list, `stamp_claims_error` | archive bytes = concatenated fragments + legacy files; a stamp with no fragment writes no archive |
| C2c driver removal | M | the first stamp after C2b | session-start self-check expects no `merge.claimnotes`; app_approve carry refuses a claimnotes-driver tree | `gitattributes_error` gone; `bot_paths` arms | `git merge-tree` of two fragment-adding branches: no conflict |
| S3a loader + readers + record | L | C2b (stamp.py, tests.yml, entities.py) | structure.py self-test: base 10 + fragments -3, +1 -> budget 8; `--record` writes only the branch's fragment; raise gate reads a `+1` fragment as a raise | `effective_budgets` sum, `is_budget_path`, the fragment skip in `raises_between` | `effective_budgets(origin/main)` equals the committed table (no fragments); replay the last 20 structure-touching merges: ledgermerge `sum` result equals base + fragments |
| S3b stamp fold + base lock + ledgermerge removal | M | S3a, C2b | stamp self-test: fold equality refusal; structure.py refuses a branch editing an existing base value | fold equality, the base-value refusal | a stamp with no fragment leaves the base byte-identical but `recorded_at` |

Hot files and serial position against the 9 open PRs (`gh pr list --state open --json files`):
`tests/entities.py` (8 open PRs), `tests/closures.json` (4), `tests/golden/claimed_drift.txt`
(#4333, #4331, #4324, #4301; transition above), `tests/structure_budgets.json` (#4324),
`tests/golden/card_claimed_drift.txt` (#4324), `.github/workflows/tests.yml` (#4332). None touches
`env_drift.py`, `card_rig.mjs`, `stamp.py`, `structure.py`, `budget_raise_gate.py` or the policy
files. K1 shares `tests/closure.py` `UNIT_DIRS`, `tests/closures.json`, `tools/pr/prepr.sh` and the
closures-autofix block of `tests.yml` with C2a/C2b: hence K1 -> C2a. Stamp-touching parts run
serial (C2b, then S3b) and each lands right after a stamp. Policy-bearing parts (C2a, C2b, S3a)
merge serial on the owner's review. Carries: none owed or received.
