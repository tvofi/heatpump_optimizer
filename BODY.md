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

`52b44c5b1ec1ab11f350c5e51693a43ea33955ea` is this PR's head, unchanged. The env-matrix repair pass found no cause in the branch (`## Red checks`), so it pushes no code commit. It was measured with origin/main at e6591256e96d, 2026-12-11T09:30Z, and the delta for review from 260e570e is unchanged.

98f82f7eee59fc8876fec1865c91eadd8c353193 (measured with origin/main at c2661b8329e35a662b0e2282c87f9cb5cbfbbfaf, 2026-12-11T07:00Z). The delta from the reviewed head 260e570e touches `tests/card.mjs` and `tests/features_surface.py` only (verdict/4237 acb1246b, class-open on the card-language axis); no production line moved, so the mutation proofs below still describe this tree.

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

## Red checks

Run 48734789518 at head 52b44c5b (merge ref cd17249a, origin/main 13ff565). Re-measured 2026-12-11T09:30Z, origin/main at e6591256e96d. No code changed: the head is still 52b44c5b.

- `governance / env-matrix` (job 149813309736): `FAIL pr / every corpus and record-mode check measured and pinned -- rc=1; MUTANTS: the entry point exited 1 on the corpus as it stands ... First refusal: (re`. The cut-off text is `(refused with no FIXTURE line)` (`firstRefusal` in `tools/policy/policy_lint_mutants.mjs`, which quotes only a `FIXTURE VACUOUS|OVER-FIRES` line). So the in-process green drive of `tools/policy/policy_lint.mjs` exited 1 on a corpus error that the log does not print. The same arm's own `pr / policy_lint rc=0 and every pin earned` row passed in that run. **The red does not reproduce, and this diff contains no file the entry point refuses.**
  - `node tools/policy/policy_lint.mjs` → rc=0, `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok`. Ran at head 52b44c5b, at CI's merge commit cd17249a, and at cd17249a with `GITHUB_TOKEN` set.
  - `node tools/policy/policy_lint_envmatrix.mjs "$PWD" <work> HEAD`, the env-matrix job's command:
    - head 52b44c5b, origin/main 9fcab2c: `16 declared outcome(s) held, 0 did not, across 6 environment shape(s)`;
    - merge commit cd17249a with `GITHUB_TOKEN`, origin/main e659125: `16 held, 0 did not`;
    - cd17249a with `GITHUB_TOKEN` and origin/main pinned to 13ff565 (CI's exact baseline): `16 held, 0 did not`, with `ok pr / every corpus and record-mode check measured and pinned`.
  - Null control on the attribution: `governance / env-matrix` on every other PR head updated between 2026-12-10T20:14Z and 2026-12-11T08:49Z is `success`. Enumerator: `commits/<head>/check-runs?check_name=governance / env-matrix` over the 25 most recently updated PRs. That is 21 green (#4235 at 07:23Z and #4222 at 07:33Z bracket this run), #4237 the one failure, and three PRs with no run.
  - Cheaper detector: none exists for this red. The cheapest detector is the env-matrix arm itself, which reads green when run locally on the same tree. This seat cannot re-run the job, since it pushes refs only. The next push to the PR head, or a re-run of job 149813309736, re-measures it.
- `tests / fast (3.14, 1/4)` (job 149815365791): `tests/case_select.py run tests/entities.py --sample` → `4 of 3073 ENTITY CHECKS FAILED`. All four are in `-- The tests/features.py freeze (R11-OWNER-FEATURES-SPLIT)`: the freeze row (`tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records`) and its three null-control rows (seam home, copy, copy aliases), which report the same `lines` refusal of the live tree.
  - The count is inherited: `wc -l tests/features.py` is 106245 at 13ff565 (CI's base) and at this head, and 106244 at origin/main e6591256 after hotfix #4238 (merged). `git diff --quiet $(git merge-base origin/main HEAD)...HEAD -- tests/features.py tests/features_frozen_budgets.json` exits 0, so this diff touches neither file.
  - The brief holds main merges ("absorbs are on hold"), so this head keeps the inherited count until the orchestrator merges main.
- `pr-contract / pr-contract` (job 149839734012): `[pr-body] check governance / env-matrix is red and ## Red checks does not name it`. This body names it above.
- Proof at this head: `GATE_SCOPE=auto PYTHONPATH=tests/hastub ./tests/run.sh` → `MODE: SCOPED -- 21 script(s) run, 20 scoped out`, rc=1. Three scripts were red, and none is reachable from this diff:
  - `tests/entities.py`: `4 of 3073 ENTITY CHECKS FAILED`, the same four freeze rows as the fast shard above.
  - `tests/golden.py`: the gate's own setting, `GOLDEN_MODE=strict GOLDEN_REF=origin/main`, compared this head with e6591256, which is 88 commits past its merge base fdb191b0 (`git log --oneline fdb191b0..origin/main | wc -l`). It printed `55 of 56 GOLDEN SCENARIOS CHANGED`. The comparison fixer.md step 5 requires, `GOLDEN_MODE=drift GOLDEN_REF=fdb191b0 python3 tests/golden.py`, gives rc=0, `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56 committed fixture(s)`.
  - `tests/doc_claims.py`: the comment ratchet refuses `custom_components/heatpump_optimizer/sysid.py: long units 39 -> 41`. `git diff --quiet fdb191b0 HEAD -- custom_components/heatpump_optimizer/sysid.py` exits 0, so this head's sysid.py is the merge base's. Main rewrote the file after the merge base (`git diff --stat fdb191b0 origin/main -- …/sysid.py`: 87 insertions, 98 deletions), so the 39 is main's count read against the base's file.
  - Every other selected script was ok, `tests/card.mjs` (`ALL CARD CHECKS PASSED`), `tests/features_surface.py` (`ALL 651`) and `tests/structure.py` (`STRUCTURE RATCHET PASSED`) among them.
  - The env-matrix pr arm at this head: rc=0, 16/16 (above).
  - `python3 tests/mutation_table.py --pin-killed --base origin/main` → `PIN KILLED: nothing to pin`.
- `gate` (job 149840744156): an aggregate whose inputs are the three reds above (`FAIL tests / fast (3.14, 1/4)`, `governance / env-matrix`, `pr-contract / pr-contract`). It has no cause of its own.

## Forward-carry

none

## Friction

- fixer-identity: contradiction: the brief's standing terms say `git user.name tvofi`, and the scheduled seat prompt says to pin `hpo-fixer` before any commit. The commits are authored `hpo-fixer`, the seat prompt being the later and seat-specific instruction. Carry: dismissed: the seat prompt resolves it for this seat; the dispatch template is the orchestrator's
- env-matrix-diagnosability: unclear: when `policy_lint_mutants.mjs`'s green drive exits non-zero on a corpus error rather than a fixture one, `firstRefusal` prints `(refused with no FIXTURE line)`, and the env-matrix row cuts that text off at `(re`. The log of job 149813309736 therefore does not name the error that turned it red, and that error could not be recovered from any local run. Carry: dismissed: an instrument outside this group's seam (the card's what-if refusal text), named here for the orchestrator's round-end triage
- frugal-routing: cost: the session's frugal routing guard refuses a sixth inline read or search per prompt, including log polls of the seat's own background runs, so waits were handed to subagents. Carry: dismissed: a session plugin, not repository policy

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`


