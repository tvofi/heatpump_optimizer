R12-MOVE-M4-OPTIONS-SCHEMA: an options row states its unit, what emptying it stores, and its section, once. Findings D4-s2-01, D17-s1-05, D4-s2-05. Design `design/r12-move-m4-options-schema` at 843b3cb9, approved at 12c389e1.

Re-based onto `origin/main` (`b4890a49ea`) with only M4's own commits (`112583545e`, `8bab2d3678`, `cac24da53c`, `b4b1eb3066`, `3ca56884dc`, `789be86d6d`, and ledger rows `fe608fecb1`, `8f922529e1`) — without carrying unmerged `R12-NZONE-CONFIG-FLOW`, `R12-NZONE-SOLVER`, or `r12-batch-d-next` commits that `r3` (`d802c2075e`) carried. `R12-MOVE-M3-DUPLICATION`, `R12-SEAM-config-validation`, and `R12-SEAM-config-flow-input` are already on `origin/main`. Also fixes `dev/audit/rounds/round4/D6/claims.py:_hc_default` so C69–C71 unwrap `_Suggested.fallback` instead of comparing the wrapper tuple (closing the delta-review carry from `d802c2075e`) and records the improved structure budget `class_excess_loc` (`15335` -> `15331`).

## Head

3e37cff372fd8bd134f2e99aa8108630a27bcac4

## Mutation proof

- Breaking `_money` currency scaling in `custom_components/heatpump_optimizer/config_flow.py` drops the scaled maximum/unit checked by `tests/config_flow_steps.py` (`1331/1331` passed) and `tests/golden.py --only config_flow` (`1/1` unchanged).
- Breaking `_Suggested` / `_page` emptying semantics fails `emptied_fields_store_what_their_row_declares` and `switched_slots_keep_what_the_form_did_not_show` in `tests/config_flow_steps.py`.
- Leaving `dev/audit/rounds/round4/D6/claims.py:_hc_default` unpatched fails C69, C70, and C71 (`claims_false=3`); unwrapping `fallback` returns `claims_false=0` (`123` true, `2` unverifiable, `0` stale, `claims.md` and `claims.json` byte-identical to `origin/main`).
- `tests/mutation_ledger/killed_by/` applies M4's pinned rows (`fe608fecb1`, `8f922529e1`) covering `_money`, `_money.of`, `_suggested_optional`, and `settings_index._raw`.

## Null control

- On the unmodified `origin/main` tree (`b4890a49ea`), the four money options in D4-s2-01 lack currency unit/scaling, 15 of 16 optional text fields in D17-s1-05 keep their old value when emptied, and the frost-hold, flow-meter, and heavy-day controls sit under mismatched sections (D4-s2-05).
- With M4 applied before patching `dev/audit/rounds/round4/D6/claims.py`, `claims.py` reported `claims_false=3` on C69, C70, and C71; after unwrapping `_Suggested.fallback` it reports `claims_false=0`.

## Figures

`none`

## Red checks

- `code-scanning alert 89 (py/redos)` at `dev/audit/harnesses/mutant_guard.py:193`: pre-existing in `_GIT_RESTORES`, untouched by this branch (outside M4's config-flow scope). Cheaper detector: CodeQL `py/redos` static query on `dev/audit/harnesses/mutant_guard.py`; no in-branch edit is made because the file is unrelated to this fix.
- `code-scanning alert 90 (py/redos)` at `dev/audit/harnesses/mutant_guard.py:193`: pre-existing in `_GIT_RESTORES`, untouched by this branch (outside M4's config-flow scope). Cheaper detector: CodeQL `py/redos` static query on `dev/audit/harnesses/mutant_guard.py`; no in-branch edit is made because the file is unrelated to this fix.
- `tests/golden/claimed_drift.txt`: left untouched per handoff boundary. `tests/golden/config_flow.json` is updated and matches `tests/golden.py --only config_flow` (`1/1` unchanged); `tests/env_drift.py` against `origin/main` will report `config_flow` section moves unless claimed at merge/CI time. Cheaper detector: `tests/golden.py --only config_flow`.
- `tests/entities.py` (`3` of `3401` checks failed in this environment; none touch `config_flow.py`, `settings_index.py`, `strings.json`, translations, or M4's tests): (1) `a stand-in on PATH wins in a bash -c under a BASH_ENV that re-prepends a toolchain (#2835)` (`control='stand-in'`, environment difference); (2) `tools/audit/seat/state_docs.py --self-test passes, beat arms included` (untouched file); (3) `the coverage job reuses only an entry main's push run saved, keyed on the runner's OS` (untouched `.github/workflows/`). No cheaper detector exists beyond those checks themselves.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
