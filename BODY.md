Closes #3798

The last open site of #3798: `WhatIfPanel.run`'s result branch in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` spliced `first.error` — the coordinator's English `str(whatif.Refused)` or solve-exception text — into the localized `errors.could_not_simulate` line.

**Route, measured at the merge base 3fe682eb2839.** `handle_simulate_plan` (services.py) refuses every answer whose `error` is truthy with a translated `HomeAssistantError` (`_simulate_refused`: `windows_<reason>`, `simulate_plan_no_plan`, `simulate_plan_no_prices`, `simulate_plan_<wood code>`, `simulate_plan_failed`), which the card's `catch` branch renders through `serviceFailureText`. So an error answer reached the result branch on one route only: an `error` that is the empty string, which `async_simulate` returns as `{"error": str(err)}` when a solve raises an exception with no message. That row was returned as a result and the card, reading `first.error` as falsy, rendered it as a successful summary.

**Fix.** (1) `handle_simulate_plan` refuses on the key's presence (`"error" in answer`), so the empty-text row is refused as `simulate_plan_failed` like every other solve failure. (2) The card's result branch treats any answer carrying an `error` key as no answer and renders its own localized `errors.no_answer`; it never interpolates server text.

**Alternatives and why each lost (fixer.md step 17).**
- *The brief's step 2: a translation key and placeholders on each refusal in the simulation result, translated by the card.* That builds a second translation table for the refusals the service already translates. The `exceptions` catalogues in `translations/{en,sv,de}.json` hold every key `_simulate_refused` raises, and a keyed result would reach only a branch the service contract never feeds once (1) lands. That is a parallel mechanism and a duplicated concept, refused by step 17 ("the existing mechanism, never a parallel one"; "no concept duplicated"). This departure from the brief's prescribed shape is recorded here for the orchestrator. The brief's goal is met in full: no refusal text reaches the card untranslated, in any shipped language, and the matrix below tests every row.
- *Keep `first.error` truthiness in the card and fix only the service.* This leaves the card splicing server text the moment any future answer carries a non-empty error past the service, so the card would hold the defect and only the service contract would keep it from showing. Lost.
- *A per-test clear of the result box in `tests/card.mjs`.* The DOM stub's `textContent` setter kept the node's children, and the DOM spec's setter replaces them. The stub is fixed instead (`tests/dom_stub.mjs`, fidelity argued from the DOM's own `textContent` setter), so no test needs the workaround.

**The issue's services.py sites, classified at the merge base 3fe682eb2839** (anchored to function. Rule: every `translation_placeholders` value and every English fallback argument at the site is read for an exception's text):
- `_refuse_quiet` (parse: `services.py:536-537`; overlap: `services.py:558-566`): FIXED. Placeholders are `err.token` / the overlap's window fields.
- `handle_set_thermal_params` dhw windows (services.py:940-941 → `_windows_refused`): FIXED. Placeholder `err.token`, English from `_english`.
- `handle_simulate_plan` invalid_windows (`_simulate_refused` → `_windows_refused`, services.py:490-492): FIXED.
- `handle_simulate_plan` `simulate_plan_failed` (`_simulate_refused`, services.py:512-516): FIXED for a non-empty error. **OPEN for the empty-text error** (services.py:1051, `answer.get("error")`), which returned unrefused. Fixed in this PR.
- `handle_apply_schedule` dhw windows (services.py:1234-1235 → `_windows_refused`): FIXED.
- `handle_apply_manual_plan` `manual_plan_<reason>` (services.py:1406-1412): FIXED. Placeholders `err.placeholders`, English from `_english`.
- `handle_diagnose_interval` `diagnose_interval_failed` (services.py:1527-1533): FIXED. Worker text is logged only. Pinned by the existing `features_surface.py` check "the diagnose_interval action refuses a worker failure…".

**Out of scope:** `serviceFailureText`'s `err.message` fallback when Home Assistant sends no translation key (brief item 5). Carry: dismissed: ruled out of scope by this group's brief, item 5

**D12 matrix.** The change reaches no configuration axis of `D12.md`: no buffer, secondary heat, mixing valve, DHW, control surface, sensor, emitter, zone or cooling key is read by either changed line. The axes it does reach are the refusal kind (each error answer `async_simulate` gives: `invalid_windows:`, `no_plan`, `no_prices`, `invalid_wood_slots`, `wood_fuel_not_ready`, a solve failure with text, a solve failure with empty text) × the card language for the card, and × the catalogue language for the service. Both language axes are `en`, `sv`, `de`, `fi`, `nb`, `da`, and each check derives its list rather than carrying one: `tests/card.mjs` iterates `Object.keys(STRINGS)` read from the card, and `tests/features_surface.py` every `translations/*.json`. Each asserts its own precondition, a floor of six languages ("the refused-simulation rows run in every STRINGS language"; "simulate_plan rows read every shipped catalogue"), so an empty or truncated derivation is red, and a seventh language joins the rows without an edit. Every row is tested:
- service: `tests/features_surface.py`, one row per error answer, "simulate_plan answers … as …, a key every shipped catalogue translates". Each asserts the raised key and placeholders and that every `translations/*.json` catalogue holds the key. Null control row: an accepted answer `{"cost_delta": 1.5}` is returned unchanged.
- card: `tests/card.mjs`, one row per error answer and card language, "a refused simulation (<error>) reads the <lang> no-answer line", plus one null-control row per language, "an accepted simulation renders its summary in <lang>", whose `innerHTML` equals `WhatIfPanel.summary(answer)`.
- goldens: no golden reads either changed line. `GOLDEN_MODE=drift tests/golden.py` result in `## Figures`.

## Head

`52b44c5b1ec1ab11f350c5e51693a43ea33955ea`, unchanged by this repair pass: the three reds below need no code change (measured with origin/main at edae518476f1ae787407ca818df01437cad956bb, 2026-12-12). The figures below this section were taken at 98f82f7e and still describe this tree; no production or test line moved since.

## Mutation proof

- `python3 tools/audit/seat/mutant_run.py --probe --diff 3fe682eb2839...HEAD --mutant 'custom_components/heatpump_optimizer/services.py:1051 LINE_REVERT' --cmd 'python3 tests/features_surface.py'` (PYTHONPATH=tests/hastub):
  `PROOF custom_components/heatpump_optimizer/services.py:1051 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `mutant_run.py --spec svc_spec.json --cmd 'python3 tests/features_surface.py'`: `SURVIVED NULL`, `KILLED svc_error_truthiness` (`"error" in answer` → `answer.get("error")`).
- `mutant_run.py --spec card_spec.json --timeout 400 --cmd 'sh -c "PYTHONPATH=tests/hastub python3 tests/plan_view.py && node tests/card.mjs"'`: `SURVIVED NULL`, `KILLED card_error_truthiness` (`"error" in first` → `first.error`), `KILLED card_splices_server_text` (`L("errors.no_answer")` → `L("errors.could_not_simulate", { err: first.error })`), `KILLED stub_text_keeps_children` (the stub's `this.children = []` under `set textContent` deleted).
- Card revert by hand: production files at the merge base and tests at the head, `node tests/card.mjs` (counts in `## Figures`).

## Null control

At the merge base, the new rows fail and the accepted-answer rows pass. Both runs are counted in `## Figures`. In `tests/features_surface.py` the failing row is the empty-text one, returned as a result. In `tests/card.mjs` every refusal row fails in every language: the English server text is spliced, and the empty-text row is rendered as a summary.

## Figures

- Card refusal rows: `node tests/card.mjs` (after `PYTHONPATH=tests/hastub python3 tests/plan_view.py`). Rule: 7 error answers × the `Object.keys(STRINGS)` languages (6 at this head) = 42 rows (`grep -c "refused simulation"` on the run's output → 42), plus 6 accepted-answer rows and the floor row. Head `ALL CARD CHECKS PASSED`. The 21-row merge-base revert count below predates the widening (3 languages); not re-taken.
- Language-axis mutants at this head, each applied to the head and reverted (`git checkout`):
  - M2 card `"error" in first` → `first.error`: `6 CARD CHECK(S) FAILED`, the empty-text row in each of en, sv, de, fi, nb, da.
  - N1 null control, `fi`'s `errors.no_answer` row deleted from `STRINGS`: `2 CARD CHECK(S) FAILED` ("every card language is key-for-key with en and keeps en's placeholders" and its planted null control). The refusal rows cannot see this deletion, because `L` falls back to `en` on both sides of their comparison; the key-for-key check is the one that pins a removed language row.
  - N2 the result branch hard-codes the en text in place of `L("errors.no_answer")`: `35 CARD CHECK(S) FAILED` = 7 rows × the 5 non-en languages; en's rows cannot separate this mutant, by construction.
  - N3 `simulate_plan_failed` deleted from `translations/fi.json`'s `exceptions`: `2 of 651 FEATURE CHECKS (surface) FAILED`, the two rows raising that key.
- Service refusal rows: `PYTHONPATH=tests/hastub python3 tests/features_surface.py`. Rule: 7 error answers, plus 1 accepted answer, plus the catalogue-floor row. Head `ALL 651 FEATURE CHECKS (surface) PASSED`. Merge base (at 72224506, 644 checks): `1 of 644 FEATURE CHECKS (surface) FAILED`, the empty-text row.
- Scoped gate: `python3 tests/closure.py select --diff fdb191b00845` → `MODE: SCOPED -- 21 script(s) run, 20 scoped out`. Re-run at this head: `tests/card.mjs`, `tests/features_surface.py`, `tests/plan_view.py`, `tests/doc_claims.py` (`ALL 473 checks PASSED`) and `tests/structure.py`, the delta's two test files being the only change since 260e570e; the rest of the selection ran rc=0 at 72224506 (`GOLDEN_MODE=drift tests/golden.py`: `NO UNCLAIMED DRIFT: 56`, `NO STALE FIXTURE`) and the reviewer's `env_drift.py --all` read 56/56 at 260e570e; not re-taken.
- `python3 tests/structure.py` → `STRUCTURE RATCHET PASSED`.
- `bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_surface.py` → `ran SkylakeX Haswell Sandybridge Nehalem; red on none`.
- `python3 tests/mutation_table.py --pin-killed --base origin/main` at this head → `PIN KILLED: nothing to pin` (0 new unpinned sites against fdb191b0). Its earlier run → `PIN KILLED: 1 pinned, 0 left unpinned` (services.py:1051 BOOLOP, killed by tests/features_surface.py). Its first run refused on the stale record `handle_simulate_plan.BOOLOP.81143c85`, which pinned the replaced line. That record was deleted and the new line re-pinned (`...BOOLOP.fb39dd91.json`).
- `python3 vacuous_probe.py --repo . --head HEAD --base 3fe682eb2839 --body BODY.md` (proto/vacuous-probe) → `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0`.
- The finding's own probe, which the issue names under the round-11 D14 N-untranslated-splice directory, is in no tree or ref this seat can reach (`git log --all -- 'dev/audit/rounds/round11/D14/N-untranslated-splice/*'` prints nothing). The card rows above apply the finding's rule — a refused simulation in a non-English card shows no server text — to the same inputs at both ends, as a companion.

- This repair pass, at head 52b44c5b with origin/main at edae5184 (2026-12-12):
  - `GATE_SCOPE=auto PYTHONPATH=tests/hastub ./tests/run.sh` → `MODE: SCOPED -- 21 script(s) run, 20 scoped out`, `3 TEST SCRIPT(S) FAILED`, rc=1. None of the three is this diff's.
    - `tests/entities.py`: `4 of 3073 ENTITY CHECKS FAILED`, the inherited features-freeze row and the three null controls that read it (`## Red checks`).
    - `tests/doc_claims.py`: `1 of 473 checks FAILED`, the comment ratchet's `REFUSE custom_components/heatpump_optimizer/sysid.py: long units 39 -> 41`. It reads the head's `sysid.py` against origin/main's. `git diff --quiet fdb191b0 HEAD -- custom_components/heatpump_optimizer/sysid.py` exits 0, so this diff does not touch the file. Main shortened it after the merge base (ac94855b20, 60e1bf0beb). On `git merge-tree --write-tree origin/main HEAD` the file equals main's. Run alone against the same tree, `tests/doc_claims.py` prints `ALL 473 checks PASSED`.
    - `tests/golden.py`: ended `exit 1` in the gate's parallel lane, on value differences against the committed fixtures, none of which this diff touches. Run alone, `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py` gives `NO UNCLAIMED DRIFT: 56`, `NO STALE FIXTURE: 56`, rc=0.
    - Every other selected script ran `ok`, `tests/card.mjs`, `tests/features.py` and `tests/features_surface.py` among them.
  - `node tools/policy/policy_lint_envmatrix.mjs "$PWD" <dir> "$(git rev-parse HEAD)"`: rc=0 against edae518 and rc=0 against 13ff565, every row `ok`.
  - `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` → `PRE-PR: 52b44c5b… rc=0`.
  - `python3 tests/mutation_table.py --pin-killed --base origin/main` → `PIN KILLED: nothing to pin`.
  - `vacuous_probe.py --head 52b44c5b --base fdb191b0` → `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0`.

## Red checks

- `tests / fast (3.14)` (shard 1/4, job 149815365791): inherited from main, not caused by this diff. Its one real refusal is `tests/entities.py`'s features-freeze row (`tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records`) and the three null controls that read it. The `a3:roster`, `a3:orjson`, `a3:finite`, `a3:device_class_state_class` and `a3:no_constructor_defaults` FAIL lines in the same log are planted null controls, each followed by its `ok ... fails ...` row. The job's summary is `4 of 3073 ENTITY CHECKS FAILED`, and all four are the freeze. Measured: `git show <rev>:tests/features.py | wc -l` gives 106245 at the merge base fdb191b0 and at 13ff565e, the main CI merged with, and 106244 at origin/main edae5184, where the budget is 106244. This diff does not touch `tests/features.py` (`git diff fdb191b0...HEAD --stat`). Main's own run at the merge base fails the same row: job 149634223556 (run 48678844406, `tests / fast (3.14, 2/4)`, `4 of 3073 ENTITY CHECKS FAILED`). Main paid the line in 4992abf0bd ("pay the line #4221's merge added past the features.py freeze"). `git merge-tree --write-tree origin/main HEAD` gives 106244 lines at a budget of 106244, so the next PR run's merge ref holds the freeze. Locally, `PYTHONPATH=tests/hastub python3 tests/entities.py` at this head gives `4 of 3073 ENTITY CHECKS FAILED`, the same four rows. Cheaper detector: none is owed by this PR. The cause landed on main through #4221's merge, and the merge-time detector for that is main's own gate. Carry: dismissed: inherited from main and repaired there by 4992abf0bd
- `governance / env-matrix` (job 149813309736): `pr / every corpus and record-mode check measured and pinned` refused with `MUTANTS: the entry point exited 1 on the corpus as it stands`, at baseline 13ff565. It does not reproduce. `node tools/policy/policy_lint_envmatrix.mjs "$PWD" <dir> "$(git rev-parse HEAD)"` at this head gives every row `ok`, rc=0, both against origin/main edae518 and in a clone whose `refs/remotes/origin/main` is pinned to 13ff565ec038 (the CI baseline). `node tools/policy/policy_lint_mutants.mjs` at the head gives `MUTANTS ok`, rc=0, with the entry exit-status control `DRIVEN` both ways. Null control: in the same workflow, between 06:55Z and 09:23Z on 2026-12-11, 22 other env-matrix jobs completed `success`, including main's 13ff565e (job 149808263607). Of the completed jobs, only this head's failed (enumerated with `actions/workflows/389816862/runs` → each run's `jobs`, filtered to `env-matrix`). The row's detail is cut at 240 characters (`why()` in `policy_lint_envmatrix.mjs`), so the entry's first refusal is unreadable in the log. Cheaper detector: none. The failure is not deterministic on this tree, so no earlier gate would have caught it, and the next run at the handed-off head re-measures it. Carry: dismissed: not reproducible at this head against either baseline
- `pr-contract / pr-contract` (job 149839734012): red because `governance / env-matrix` was not named under this heading. It is named above. Carry: dismissed: answered by this body

## Forward-carry

none

## Friction

- fixer-identity: contradiction: the brief's standing terms say `git user.name tvofi`, and the scheduled seat prompt says to pin `hpo-fixer` before any commit. The commits are authored `hpo-fixer`, the seat prompt being the later and seat-specific instruction. Carry: dismissed: the seat prompt resolves it for this seat; the dispatch template is the orchestrator's
- frugal-routing: cost: the session's frugal routing guard refuses a sixth inline read or search per prompt, including log polls of the seat's own background runs, so waits were handed to subagents. Carry: dismissed: a session plugin, not repository policy

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`


