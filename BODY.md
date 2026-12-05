R11-CARRY-TICK-OWED-P2: part (b) of design 780a64c4a8 section 6 (one fire-stamp grammar) and its part 3 (one reader of a group's model field), with carry 2 (a delivery row's group read as the longest roster-member prefix).

- `owed_watch.fire_stamp` is the fire ledger's one stamp parse: `FIRED_STAMP` takes the `FIRED ` / `- FIRED ` leads verdict_audit already read (P634) and keeps `Z` optional as owed_watch read it; an impossible date reads None where `owed_watch.fired` and `verdict_audit.recent_lines` raised. `sweep_gantt.recent_fired` and `verdict_audit.recent_lines` call it and keep their own 12 h windows (`LIVE_H`, `HELD_H`).
- `roster_lib.group_model(group, role)` is the one reader of a group's model field: `model.<role>`, else a string `model` as the fixer's, else `<role>Model`. `cloud_dispatch.resolve_model` / `model_refusal`, `review_strength.fixer_of` and `plan_table.detail`'s models column call it. Precedence is cloud_dispatch's (the reader that decides what runs); the string-model arm is review_strength's (R10-REPLAY-OPEN-LOG), applied to the fixer only, the one reading the tree has.
- `review_strength.row_group`: of each `GROUP_RE` match, its longest `-`-segment prefix that is a roster member; `GROUP_RE` and `roster_lib.GROUP_NAME` are unchanged.

Carries, each re-measured at 659e9bd5d7 (harness arms under `## Figures`) and built here: Carry 0 (items 4427fe25, the second and third stamp parser): `owed_watch.fire_stamp`, the `stamp` arm. Carry 1 (ROSTER-MODEL-ONE-READER): `roster_lib.group_model`, the `model` arms. Carry 2 (item cad3a5a6, `GROUP_RE` and a lower-case part suffix): `review_strength.row_group`, the `rows` arm.

Alternatives: a new shared stamp module lost to the design's ruling that owed_watch owns the parse; narrowing the grammar to owed_watch's old regex would have dropped the P634 shapes verdict_audit's self-test pins. Stripping a `-pN` suffix (as `roster_lib.group_for_branch` does) lost to the longest-member prefix the carry names: it also resolves a member whose own id ends in a lower-case segment (`R11-SEAM-store-cells`) and a `-pN` that is itself a group.

## Head

0a13c06ac9024d3c53f006dcd8ae49aed52bb778 code (handoff/r11-carry-tick-owed-p2 tip), merge base 659e9bd5d7f2812025ada5b60d014bd4dc65d0ce, measured 2026-12-05T01:25:00Z (origin/main d0f1058f4f then; `git merge-tree --write-tree origin/main HEAD` reports no conflict).

## Mutation proof

- `mutant_run.py --probe --diff origin/main...HEAD --mutant 'tools/audit/seat/cloud_dispatch.py:191 LINE_REVERT' --cmd 'python3 -I tools/audit/seat/cloud_dispatch.py --self-test'`: `PROOF tools/audit/seat/cloud_dispatch.py:191 LINE_REVERT: killed by tools/audit/seat/cloud_dispatch.py, which the diff changed; green on the head and on an inert edit`.
- The other hunks are multi-line (`HAND-OWED`), each reverted by hand to its base body in a `git archive` copy of the head, the file's self-test run:
  - M1 `owed_watch.FIRED_STAMP` back to `^(\d{4}...)Z?`: sweep_gantt self-test AssertionError (rc 1); verdict_audit `20 checks, 4 failed` (`FIRED-prefixed fire inside 12 h…`, `'- FIRED' prefix…`, `every ledger shape owed_watch stamps ages here alike…`, its null control).
  - M2 `sweep_gantt.recent_fired` back to its own regex: sweep_gantt self-test AssertionError on the agreement arm (rc 1); verdict_audit 0 failed.
  - M3 `verdict_audit.recent_lines` back to its own regex: self-test raises `ValueError: time data '2026-13-06T10:00' does not match format` (rc 1); with that corpus line removed, `FAIL every ledger shape owed_watch stamps ages here alike: 32 of 50 inside 12 h` (`20 checks, 1 failed`).
  - H1 `review_strength.fixer_of` base body: `146 checks, 2 failed` (`fixer: a group holding only the legacy fixerModel reads it…`, `census: the fixer model review_strength strata read is the one cloud_dispatch runs, for all 885 roster groups`).
  - H2 `cloud_dispatch.resolve_model` base body: self-test raises `Refusal: R10-S rules no model for its fixer (roster model.fixer): pass --model` (rc 1).
  - H3 `review_strength.row_group` as the base's exact lookup of the first match: `146 checks, 1 failed` (`a delivery row's group is the longest roster-member prefix of a match…`).
  - plan_table models line back to `fixerModel`/`reviewerModel`: `28 checks, 1 failed` (`models column: model.fixer over fixerModel…`, got `sonnet/opus`).

## Unpinned sites

`prepr.sh` diff mutants (`MUTANT_IN_PLACE=1`, `MUTANT_CMD` the seven changed modules' self-tests) at 0a13c06ac9 (`prepr.sh` rc 0): 10 SURVIVED, each dispositioned here.
- review_strength.py:698 CMP_BOUND (`<=` to `<`) and CONST_SWAP (`("dict", True)` to `("dict", False)`): the census's shape precondition, a self-test line; equivalent on this tree, whose rosters hold more shapes than the three required, `(dict, no fixerModel)` among them (wave-r10's 5 and wave-r9's 7 `object`-only groups).
- sweep_gantt.py:78 and verdict_audit.py:33 LINE_REVERT: the docstring line; no behaviour.
- owed_watch.py:100 RETURN_DEL (`return None` under `except ValueError`) and review_strength.py:319 RETURN_DEL (`row_group`'s final `return None`): equivalent, deletion falls through to the implicit None.
- cloud_dispatch.py:1360 STMT_DEL, owed_watch.py:721 STMT_DEL, plan_table.py:209 STMT_DEL and :212 CALL_DEL: self-test assertion lines; deleting one removes a check, no production behaviour. Each arm's own kill is under `## Mutation proof`.

## Null control

- H4: an inert comment on `fixer_of`'s return line: review_strength `146 checks, 0 failed`.
- Each agreement arm carries its own: 20 h later `recent_fired` / `recent_lines` keep nothing while `owed_watch.fired` still stamps 48 of the 50 lines (the window is the caller's); plan_table's legacy-only fixture still reads `sonnet/opus`; `group_model` reads a string `model` as no reviewer ruling (`model_refusal("reviewer", {"model": "sonnet"}, opus)` is None).
- Harness `rows` arm: `0 a base-resolved row now reads as another group` (the null control for the 13 rows gained: none reassigned).

## Figures

- `python3 -I dev/audit/harnesses/tick_owed_p2_readers.py` (sha1 19b05eb643581f6ee65b69b35c4668b8cc621407), run in a `git archive 659e9bd5d7` copy (base) and at the head:
  - `stamp owed_watch.fired`: base `raised ValueError (month must be in 1..12, not 13)`; head `reads all 50 lines`.
  - `stamp sweep_gantt.recent_fired`: base `4 of 49 lines disagree`; head `0 of 50`.
  - `stamp verdict_audit.recent_lines`: base `16 of 49 lines disagree`; head `0 of 50`.
  - `model review_strength.fixer_of vs cloud_dispatch.resolve_model`: base `37 of 885 groups disagree` (R10-THERMAL-POWER-OPTION: fixerModel opus, strata read `none`; R10-REPLAY-OPEN-LOG: string `sonnet`, dispatch refused); head `0 of 885`.
  - `model plan_table models column vs cloud_dispatch.resolve_model`: base `21 of 885`; head `0 of 885`.
  - `rows`: base rule `898 of 2103 delivery rows name a roster group`; head `row_group: 911 of 2103`, `0` reassigned.
- Class enumeration, stamp grammar (rule: every leading-stamp parse under `tools/`, `git grep -nE 'FIRED_STAMP|fire_stamp|recent_fired|recent_lines|\\d\{4\}-\\d\\d-\\d\\dT' -- tools`, every file it returns): owed_watch.py (the owner, `fire_stamp`); sweep_gantt.py and verdict_audit.py (closed here); ci_probe.py (a self-test of its own close log), gh_calls.py (`STAMP`/`LINE`, the gh-call log), merge_train.py (`LOG_STAMP`, the train log) and tools/plan/size_durations.py (`DISPATCHED`, the dispatch record): other ledgers, not the fire ledger. orchestrator_tick.py reads the ledger only through `owed_watch.fired`.
- Class enumeration, model field (rule: `git grep -nE '\.get\("model"\)|\["model"\]|fixerModel|reviewerModel|Model"\)' -- tools`, every file it returns): cloud_dispatch.py (`model_refusal`, `resolve_model`), review_strength.py (`fixer_of`), plan_table.py (`detail`'s models column): closed here; roster_lib.py: the owner (`group_model`); handover_prompt.py (prose and a fixture), instruments/cloud_dispatch.py.md (prose), tools/policy/fixtures/wave-1b-931dffe.json (data): no reader; finder_overlap.py and token_ledger.py (a seat's model), plan_page.py and tools/plan/replan.py (the plan's `generated.model`): not a group's field.
- Census preconditions: review_strength's census arm refuses unless the shapes `(dict, fixerModel)`, `(str, no fixerModel)` and `(None, fixerModel)` are among the groups it reads (so an empty read refuses too).
- Self-tests at the head (`python3 -I tools/audit/seat/<f>.py --self-test`): owed_watch `84 checks, 0 failed`; sweep_gantt `18 checks, 0 failed`; verdict_audit `20 checks, 0 failed`; roster_lib `135 checks, 0 failed`; cloud_dispatch `213 checks, 0 failed`; review_strength `146 checks, 0 failed`; plan_table `28 checks, 0 failed`.
- Gate scope, `python3 tests/closure.py select --diff 659e9bd5d7…`: `MODE: SCOPED -- 2 script(s) run, 36 scoped out`; `tests/doc_claims.py` rc 0; `tests/entities.py` (`PYTHONPATH=tests/hastub`) `ALL 2896 ENTITY CHECKS PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 tools/audit/archscore/score.py --diff 659e9bd5d7 HEAD`: `Architecture score: dS +0.0000 NULL`.
- `python3 tools/pr/ci_predict.py --apply-inert`: applied `inert_reads tests/harness_headers.py: dev/audit/harnesses/tick_owed_p2_readers.py`. prepr.sh's ci predict then named `governance / instrument-self-tests` UNDER-SCOPED on step review-strength-enumerator (the census reads dev/programme/rosters and cloud_dispatch.py); repaired by `python3 tools/ci/selftest_scope.py record --step review-strength-enumerator`; `python3 tools/pr/ci_predict.py` at f54be8c958: `no closures, fast, governance or instrument red predicted against 659e9bd5d7f2`.
- agreement.mjs: not registered. Each concept now has one parse in Python (`owed_watch.fire_stamp`, `roster_lib.group_model`) that every reader the enumerations return calls; agreement.mjs's pairs compare two readers, and none remains. The census arms above are the agreement checks.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: none
