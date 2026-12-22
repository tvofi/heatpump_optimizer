Implements Round 12 group `R12-EVAL-CONVERGENCE-FIELDS` (card `E12-N-CONVERGENCE-FIELDS` from `dev/audit/yardstick/round12/EVALUATION.json` on `handoff/r12-evaluation` `15632f0f71`; approved shape `ADR-R12-025`).

This change touches **policy** (`dev/governance/roles/orchestrator.md`) and a **CODEOWNERS** path (`/tools/audit/seat/loop_ledger.py`): `@tvofi` approving review applies. `policy_budgets.json`, `policy_known_bad.json`, `VERSION`, `manifest.json`, and `RELEASE_NOTES.md` are untouched.

Changes:
- `tools/audit/seat/loop_ledger.py`: extracts `unrecorded(groups, names, root=None)` (reused by `reads()` for `refix`), adds `close_refusal(rosters, only_round=None, root=None)`, and adds `--require-recorded [--round N]` exiting `2` with one untruncated `loop_ledger: REFUSED` line (naming round, path, group, missing/inadmissible fields, and `roster_edit.py set-field` repair) per unrecorded owing group, or when no target roster is loaded. `--round` is refused without `--require-recorded` or when `< 1`; `names` still spans all loaded rosters so cross-round `caused_by.cause` references resolve. Report-only behavior without `--require-recorded` is unchanged (exit `0`).
- `dev/governance/roles/orchestrator.md`: adds `E12-N-CONVERGENCE-FIELDS` to section 9 requiring `roster_edit.py set-field` for fields `loop_ledger.py` owes (escape: `found_by`, `owned_by`, `caused_by`; other hotfix: `found_by`, `caused_by`; with `rca`: `caused_by`, `family`, `cm_kind`) at each merge, and `loop_ledger.py --require-recorded --round <N>` clean at round close. Tightens adjacent prose in section 9 with no loss of obligation so it stays under its per-file budget caps (`291/295` lines, `4243/4251` tokens).

Design note (alternatives considered per `fixer.md` step 17): `tools/audit/seat/postmerge.py` and `tools/audit/seat/closeout.py` were not modified because neither is in this group's `files` (`R12-TEXT-dev-docs` lists `closeout.py`; `R12-GOV-ci-hazards`, `R12-GOV-record-contracts`, and `R12-INSTR-OWED-LINES` list `postmerge.py`). `found_by`, `owned_by`, `caused_by` (requiring an `rca` record declaring the group), `family`, and `cm_kind` are judgement fields validated by `roster_lib.convergence_why` rather than derived by `postmerge.py`; `loop_ledger.py` owns both owed-field detection and the close refusal. Section 11 of `orchestrator.md` is untouched (`postmerge.py` self-test pins it).

## Head

12a5353ca465654aa08a65abf71456fb3f36c50b

Base: `origin/main` at `a8912b46825f7ab650b45c172e1630d8f8c82538`.

## Mutation proof

TDD failing-test-first run (before implementing `unrecorded`, `close_refusal`, `--require-recorded`, `--round`):
`python3 -I tools/audit/seat/loop_ledger.py --self-test --no-mutants` failed at `_self_test_close`: `NameError: name 'unrecorded' is not defined`.

All 8 new `MUTANTS` rows in `tools/audit/seat/loop_ledger.py` (executed inside `python3 -I tools/audit/seat/loop_ledger.py --self-test` against isolated copies) were killed (`loop_ledger self-test: 0 failed`):
- `unrecorded recorded check`: `bad = tuple()` -> FAIL `'unrecorded: clean roster is empty; dropped fields are named per group'`
- `close_refusal empty rosters`: `if False:` -> FAIL `'close_refusal: empty roster list and missing --round refuse'`
- `close_refusal round filter`: `targets = list(rosters)` -> FAIL `'close_refusal: --round filters target rosters while resolving cross-round cause names'`
- `close_refusal missing round`: `if False:` -> FAIL `'close_refusal: empty roster list and missing --round refuse'`
- `close_refusal cross-round names`: `for _, _, ro in targets` -> FAIL `'close_refusal: --round filters target rosters while resolving cross-round cause names'`
- `main require_recorded exit`: `if False:` -> FAIL `'CLI --require-recorded: empty dir, unrecorded round, and missing round exit 2'`
- `main round requires flag`: `if False:` -> FAIL `'CLI --round without --require-recorded is refused'`
- `main round positive`: `if False:` -> FAIL `'CLI --round < 1 is refused'`

## Null control

Unmodified `origin/main` `tools/audit/seat/loop_ledger.py` run against `dev/programme/rosters`:
- With `--require-recorded --round 11`: exits `2` with argparse `error: unrecognized arguments: --require-recorded --round 11` (no close-refusal check exists).
- Without flags: exits `0` despite printing `escapes unread (19 of 19 ...)`, `injected unread (19 of 19 ...)`, `refix unread (29 of 29 ...)`, and `loop unread (4 of 4 ...)`.

At head `12a5353ca465654aa08a65abf71456fb3f36c50b`:
- `python3 -I tools/audit/seat/loop_ledger.py --dir dev/programme/rosters --require-recorded --round 11` exits `2` and prints 29 untruncated `loop_ledger: REFUSED round 11 ...` lines (each naming its missing/inadmissible fields and `roster_edit.py set-field` repair).
- Self-test null controls: clean recorded roster (`wave-r9-groups.json` fixture) exits `0` with no `REFUSED`; plain-only roster (`wave-r12-groups.json` fixture with 0 owing groups) exits `0` with no `REFUSED`; empty directory exits `2` (`REFUSED no wave-r<N>-groups.json roster`); missing `--round 99` exits `2` (`REFUSED no wave-r99-groups.json roster`); `--round 9` on a directory holding clean round 9 and unrecorded round 10 exits `0`; report-only mode (no `--require-recorded`) on the unrecorded directory still exits `0`.

## Figures

- `python3 -I tools/audit/seat/loop_ledger.py --self-test` -> `loop_ledger self-test: 0 failed` (all checks and all 50 mutants killed, including 8 new `MUTANTS` rows).
- `python3 -I tools/audit/seat/postmerge.py --self-test --no-mutants` -> `postmerge self-test: 55 checks, 0 failed` (confirms `orchestrator.md` section 11 pin intact).
- `python3 -I tools/audit/seat/scorecard.py --self-test --no-mutants` -> `scorecard self-test: ok (without mutants)`.
- `python3 -I tools/audit/seat/roster_edit.py --self-test --no-mutants` -> `roster_edit self-test: 327 checks, 0 failed`.
- `node tools/policy/policy_lint.mjs` -> `KNOWN-BAD: 5 of 5 recorded defect(s) still present, in 6 recorded occurrence(s)`, `TOTAL: 0 error(s) across 58 policy file(s)`.
- `node tools/policy/policy_lint.mjs --budgets` -> `dev/governance/roles/orchestrator.md` `291/295` lines, `4243/4251` tokens (down from `293/295`, `4250/4251`); `corpus` `72261` (cap `72206 +band 500 = 72706`, down from `72268`).
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`.
- `python3 tools/audit/archscore/score.py --diff origin/main` -> `Architecture score: dS +0.0000 NULL`.
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `0 refused, 0 stale allow entries`.
- `python3 -I tools/audit/seat/ref_privacy.py --check` -> `0 refused`.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` -> `MODE: SCOPED -- 1 script(s) run, 43 scoped out.` (`tests/entities.py`).

## Red checks

none

## Pre-PR

`PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` at `12a5353ca465654aa08a65abf71456fb3f36c50b` passed every code and policy check:
- `ok policy_lint [141s]`, `ok mutants [540s]`, `ok rules_sync [0s]`, `ok fragments [2s]`, `ok hooks [16s]`, `ok codeowners_gap [4s]`
- `ok machinery ratchet [61s] ok nonproduction_merges 399 <= 454 + band 5; ok churn_per_kilo_product_lines 14740 <= 34898 + band 3636; ok target nonproduction_merges 399 <= 406 + band 5`
- `ok field coverage [813s] FIELD COVERAGE ok`, `ok agreement lane [36s] AGREEMENT ok`
- `ok temp paths [1s]`, `ok ref privacy [3s]`, `ok shell hazard [0s]`, `ok inline walks [2s]`, `ok pinned graders [1s]`, `ok wave-script [0s] 310 passed, 0 failed`, `ok no version edit [0s]`, `ok claim files [0s]`, `ok claims hygiene [1s]`
- `ok ci predict [745s] CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f`
- `ok merged structure [59s] STRUCTURE RATCHET PASSED`, `ok layout guard [1s]`, `ok throwaway git [1s]`, `ok preflight [0s]`, `ok figures [0s] FIGURES: 12 resolved, 0 not verified, 0 refused`, `ok figure blocks [0s]`, `ok carry [1s]`
- `skip closures` (`PREPR_SKIP_CLOSURES=1`); `skip diff mutants` (`MUTANT_CMD` unset; `loop_ledger.py --self-test` killed all 8 new `MUTANTS` rows directly)
- Initial `REFUSE pr-body` reported missing `## Approval` and unticked licence box; resolved below and re-checked with `prepr.sh --body-check`.

## Forward-carry

none

## Friction

none

## Approval

Pending owner approving review on this pull request (touches `dev/governance/roles/orchestrator.md`, policy per `CLAUDE.md`, and `tools/audit/seat/loop_ledger.py`, CODEOWNERS `@tvofi`, under decisions 0009 and 0013). Card `E12-N-CONVERGENCE-FIELDS` in `dev/audit/yardstick/round12/EVALUATION.json` (`handoff/r12-evaluation` `15632f0f71`) records the owner's acceptance of the card (`tvofi`, 2026-12-20, `gates_finders: false`); approved shape is `ADR-R12-025`. Merging this diff still requires the owner's approving review.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
