R11-CARRY-FOLD-REFUSAL, part C of the approved design of R11-CARRY-TOOLCHAIN (design/r11-carry-toolchain at 19ccdd8060, `Design review: approve` at c33c356248): the relay folds a CARRY-LANDED stop from a record the instrument writes, not from the seat's prose.

- `body_push.sh`: every refusal after the body exists goes through one `refuse <rc> <step output> <line>...`, which prints the lines, calls `keep_refused` with the record and exits. `keep_refused` adds `REFUSAL` to the kept tree on `handoff-wip/<topic>-body`: the refusing step's output verbatim, the `body_push:` lines (`body_push: REFUSED <KIND>`), `exit <rc>` last. The record passes `ref_privacy.py body-lines` as BODY.md does, or nothing is kept (a predictor's output can name a host path). Four copies of print-keep-exit become one.
- `cloud_relay.sh`: `stop_record` / `refused_kinds` / `stop_kinds` are the one reader. A stop is a BLOCKED.md at `handoff-wip/<topic>` (a wip tip without one is a step push and is skipped, as before); its kinds come from the kept body's `REFUSAL`; a kept body without `REFUSAL` is one `kept body ... predates REFUSAL: fold by hand` level line, never parsed; with no kept body BLOCKED.md is read for the level line and `owed_red_text` only, the refusal line accepted with leading whitespace and nothing else (carry 1). `carry_fold_arm` never folds from BLOCKED.md. `nobody_owed`'s `pending fold`, the arm's second reader of the same grammar, now reads the same function, so it says `pending fold` exactly when the arm would fold. A `stop-kinds <wip> <kept|''>` verb exposes the reader, which `body_push.sh --self-test` drives on the record it just kept.
- Instrument pages: `instruments/body_push.sh.md` and `instruments/cloud_relay.sh.md` name the record and the reading.
- `tools/ci/selftest_closures.json`: the `body-patch` step (which runs `body_push.sh --self-test`) now reads `cloud_relay.sh`, recorded by `selftest_scope.py record --step body-patch`.
- Harness: `dev/audit/harnesses/r11_fold_refusal_domain.sh`, the reader's generated input domain (step 8), classified by `ci_predict.py --apply-inert`.

Carries, re-measured at the merge base 659e9bd5d7:
- Carry 0 (R11-CARRY-FOLD-ARM's brief): the record (built here) and the indented reader (built here); "skips wip topics already superseded" is dismissed as built: `fold_superseded` and its self-test refs cf-n..cf-q are at the base.
- Carry 1 (indented reader): reproduced at the base, the two column-0 parse sites in `nobody_owed` and `carry_fold_arm` (enumerator in `## Figures`); built.
- Carry 2 (REFUSAL-RECORD): reproduced at the base (`keep_refused` wrote BODY.md and RESUME.md only); built. Its RCA file is dismissed: `git cat-file -e 659e9bd5d7:dev/audit/rca/R10-RCA-FIXER-NOBODY-STALL.md` exits 0, the file written by R11-CARRY-RELAY-P12 part 1. Its 65-against-6 fold-line figure is not re-measured: the tick-loop log lives on the orchestrator host and no in-tree enumerator reads it (design section 1).

Alternatives: widening only the BLOCKED.md reader (P611 arm 1) keeps the seat's prose as the input, superseded by arm 3 as the carry says; a REFUSAL written by `keep_refused` from a kind argument alone (no step output) loses what the relay's `owed_red_text` reads (`PREDICT <check>` lines), which the verbatim output keeps; parsing a kept body without `REFUSAL` would reintroduce the free-form read the design forbids.

## Head

a9ff8b8e0d82943446aed5b1c00ddd97c28d8ec8, base 659e9bd5d7f2812025ada5b60d014bd4dc65d0ce (origin/main at measurement: 659e9bd5d7, 2026-12-05T00:58Z). The `cloud_relay.sh` self-test and its four mutants were run at 7f61b4f6d0, whose `cloud_relay.sh` `git diff --quiet 7f61b4f6d0 HEAD -- tools/audit/seat/cloud_relay.sh` reads identical to the head's; everything else was re-run at the head.

## Mutation proof

No added `.py` line, so `MUTANT_CMD` draws nothing; the shell lines are mutated by hand through `mutant_run.py --probe --diff 659e9bd5d7...HEAD --spec <spec>` (a `git archive` copy; NULL and inert-edit arms green):

- `--cmd 'bash tools/audit/seat/body_push.sh --self-test'`: `PROOF refusalwrite` (the `REFUSAL` tree line in `keep_refused` replaced by `:`), `PROOF recordprivacy` (the `body-lines "$krec"` arm of the privacy predicate deleted). The self-test also carries its own `mut:refusal` and `mut:keep` copies (`MUTANT mut:refusal (<arm>)` for each of the four refusal kinds).
- `--cmd 'bash tools/audit/seat/cloud_relay.sh --self-test'`: `PROOF refusalread` (`stop_record`'s kept-body branch reading BLOCKED.md in place of `REFUSAL`), `PROOF indent` (`refused_kinds`' `^[[:space:]]*` back to `^`), `PROOF predates` (the predates branch never taken), `PROOF nobodykept` (`nobody_owed` reading a stop with no kept body).

`mutant_run.py` prints an advisory `rule C` beside each spec mutant: its added-line detection covers Python only, and each mutated line is an added line of this diff (`git diff 659e9bd5d7...HEAD`).

## Null control

- Failing test first: the record arms written into `body_push.sh --self-test` over the base's production lines, before the writer changed (and before the two `stop-kinds` arms were added): `body_push self-test: 74 checks, 7 failed` (the REFUSAL arm per kind, the head-stale record, the record-privacy arm and its null); at the head `76 checks, 0 failed`. The head's `cloud_relay.sh --self-test` with the base's production region (from `nobody_owed`'s comment to `pass()`, the new reader functions kept so the verb parses): `558 checks, 7 failed` (pending fold, the head-stale REFUSAL line, the two folds under indented and prose BLOCKED.md, the predates null and its level line, the indented no-kept-body level line); at the head `558 checks, 0 failed`.
- The brief's null: a stub `body_push.sh` refusal (the self-test's `landed` stub, exit 4) reaches the relay's reader with the record (`stop-kinds <BLOCKED.md quoting the output indented> <kept>` prints `CARRY-LANDED`, rc 0) and is missed without it (the `mut:refusal` copy's kept body: empty, rc 2).
- A `REFUSAL` naming CARRY-LANDED and BODY-LINT folds nothing (cf-b); a kept body without `REFUSAL` under a column-0 `body_push: REFUSED CARRY-LANDED` BLOCKED.md folds nothing and is the predates line (cf-t); a wip tip without BLOCKED.md beside a kept CARRY-LANDED `REFUSAL` folds nothing and is not on the level (cf-v).

## Figures

- `bash tools/audit/seat/body_push.sh --self-test`: `body_push self-test: 76 checks, 0 failed` at the head.
- `bash tools/audit/seat/cloud_relay.sh --self-test`: `cloud_relay self-test: 558 checks, 0 failed` at the head.
- Reader input domain: `bash dev/audit/harnesses/r11_fold_refusal_domain.sh` prints `corpus 480, read CARRY-LANDED alone: 15` (5 whitespace prefixes x 3 whitespace suffixes; quote markers `> `, `- `, `x `, lowercase, a doubled space, a missing colon, `cloud_relay:` and two kinds on one line are read as nothing); `--base` (the column-0 sed) prints `corpus 480, read CARRY-LANDED alone: 3`.
- Parse sites of the refusal grammar outside the writer: `git grep -c "s/^\(\[\[:space:\]\]\*\)\{0,1\}body_push: REFUSED " <rev> -- tools/audit/seat ':!tools/audit/seat/body_push.sh'` prints `cloud_relay.sh:2` at origin/main (`nobody_owed`, `carry_fold_arm`) and `cloud_relay.sh:1` at the head (`refused_kinds`, which both call). `cloud_dispatch.py`'s `REFUSED CARRY-LANDED` sentence is the fixer's instruction text, no reader, and stays true (the seat still pushes BLOCKED.md as its stop).
- Gate scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 1 script(s) run` (`tests/doc_claims.py`: `ALL 449 checks PASSED`). `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 tools/pr/ci_predict.py --base origin/main`: no closures, fast, governance or instrument red predicted.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
