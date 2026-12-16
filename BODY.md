Part 2 of the approved AI setup assistant design (design c2f7dd7b69, `Design review: approve` at 4ff78a55a0; part 1 is #4271): the suggestible mark and its registry assertion on `_OPTION_FIELDS` in `config_flow.py`; the pure core `assistant.py` (catalog filter over the settings index, five-boolean plant-shape guard bound to `ThermalParameters.from_config`, literal brief path table, `hpo-suggest/1` parser and validator with 8 kB / 12 kB caps); the flow mixins in `assistant_flow.py` (Advanced menu `assistant` step, review preparing every owning page through `_SAVES` before one `_save_or_menu` write, 5-minute single-use staging slot, `finish_setup` -> `assistant_setup` pre-filling `quick_setup`); the two admin response-only actions `export_tuning_brief` and `suggest_settings`; the card's admin-only Setup assistant section; disclaimers and capability guidance in `README.md`, `docs/setup.md`, `docs/configuration.md`; `tests/assistant.py`.

This resume merged `origin/main` (b07ba1e0a4, v10.4.11) into aab7708278: `tests/golden/claimed_drift.txt` conflicted (`CONFLICTING CLAIMS: config_flow`) and was resolved by hand to main's file plus this branch's one `config_flow` claim, `claims-for: 10.4.11`. Steps 2-8 were re-executed on the merged tree; the full-diff mutation run left 35 survivors, and the checks added to `tests/assistant.py` kill 27 of them.

## Head

14ac81e76f2c289e5a08cbcb741c85a013376a82, measured on `origin/main` b07ba1e0a4 (merge base of the head), 2026-12-16T07:59Z.

## Mutation proof

`tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --cmd 'python3 tests/assistant.py' --mutant '<site>'`, `PYTHONPATH=tests/hastub`:

- `PROOF custom_components/heatpump_optimizer/config_flow.py:1780 LINE_REVERT: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit` (the fix's own revert: the `suggest` mark on `dhw_daily_consumption` removed).
- `PROOF custom_components/heatpump_optimizer/assistant.py:406 GUARD_OFF: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit` (the single-item plant-shape guard).
- `PROOF custom_components/heatpump_optimizer/assistant_flow.py:163 GUARD_OFF: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit` (the 5-minute staging expiry).
- `PROOF custom_components/heatpump_optimizer/assistant_flow.py:447 STMT_DEL: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`.

Diff arm over the two new modules: `mutant_run.py --diff <base>...HEAD --path custom_components/heatpump_optimizer/assistant.py --path custom_components/heatpump_optimizer/assistant_flow.py --report-only --cmd 'python3 tests/assistant.py'` at 62196135c0 drew 547 mutants (the `--list` count) and printed 35 `SURVIVED` lines. Each of these 27 now probes `PROOF` (killed by tests/assistant.py) at the head: assistant.py 43 CONST_SWAP, 44 CONST_SWAP, 180 CONST_SWAP, 223 CONST_SWAP, 231 STMT_DEL, 234 STMT_DEL, 237 STMT_DEL, 274 CONST_SWAP, 313 CONST_SWAP, 315 CONST_SWAP, 333 STMT_DEL, 347 CONST_SWAP, 353 CONST_SWAP, 608 CALL_DEL, 615 STMT_DEL, 617 STMT_DEL, 621 CONST_SWAP, 621 STMT_DEL, 680 CONST_SWAP, 736 CONST_SWAP, 737 CONST_SWAP; assistant_flow.py 223 CALL_DEL, 229 CALL_DEL, 231 CALL_DEL, 292 CALL_DEL, 423 STMT_DEL, 433 STMT_DEL. assistant_flow.py 447 STMT_DEL is killed by `tests/config_flow_steps.py` (above).

Ledger: `python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 4 --scripts tests/assistant.py,tests/config_flow_steps.py` named 3 new unpinned sites: `assistant.py:569 BOOLOP` is killed by `survivor: brief config block marks an absent key unset` and pinned under `tests/mutation_ledger/killed_by/assistant.py/`; `:207 RETURN_DEL` and `:441 GUARD_OFF` carry `equivalent` records under `tests/mutation_ledger/survivor_triage/assistant.py/`; the re-run reads `PIN KILLED: 1 pinned, 0 left unpinned`. The unrestricted driver set (every closure script, `tests/env_drift.py` at 154 s a baseline among them) did not finish inside this seat's 30-minute background limit; the `mutation-autofix` lane covers it.

## Unpinned sites

The seven remaining `mutant_run.py` survivors, each equivalent:

- `assistant.py:207 RETURN_DEL` (`_widget_spec`): `return None` is the function's last statement; `pass` also returns `None`.
- `assistant.py:441 GUARD_OFF` and `assistant.py:442 RETURN_DEL` (`_parse_json_envelope`): an empty text falls through to `json.loads("")`, which raises `ValueError`, caught on the next lines into the same `(None, "unknown-format")`.
- `assistant.py:789 CONST_SWAP` (`parse_setup_answer`): the shape function is a constant, so the guard's baseline equals every probe whatever the constant is; no item can be refused as `changes-plant-shape` either way.
- `assistant_flow.py:300 STMT_DEL` and `assistant_flow.py:448 STMT_DEL`: bare class-body annotations (`_assistant_ctx: FlowContext`, `_assistant_multiline: Callable[[], Any]`) with no value; deleting one changes no runtime attribute.
- `assistant_flow.py:387 STMT_DEL` (`self._assistant_review = {...}` after revalidation): the review form is built from the revalidated items, and Home Assistant's form schema refuses a submitted key outside it, so the wider stale key set it leaves behind is never reached through a submit.

## Null control

Each roster null control, run at the head with `PYTHONPATH=tests/hastub python3 tests/assistant.py` (85 checks) unless named otherwise:

- Never opened: `null control 1: unused assistant leaves data, options, and diagnostics byte-identical` passes; `GOLDEN_MODE=drift python3 tests/env_drift.py --all origin/main` reads `NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main`, every plan and coordinator capture byte-identical or a may-drift entry that did not move, only the claimed `config_flow` moving (4 leaves, ADD-ONLY: `_initial.finish_setup.menu` 3 -> 4, `_menu.advanced` 17 -> 18, `assistant` / `_seeded.assistant` present on one side only). An install not setting the new keys therefore plans and learns byte-identically.
- Restating stored values: `null control 5: restating stored values shows empty review and calls async_update_entry 0 times`.
- Planted values: `planted secrets absent by substring` and `coordinates absent as numeric leaves down to 2 decimals` (full-precision coordinates, entry name, entity ids in a stored slot and in `input_problems`, a friendly name in `problem_messages`).
- Path table: `null control 7: removing 'residual' row removes only that leaf`.
- Design null controls 3 and 4: `null control 3: full-feature catalog is subset of page fields`, `null control 4: dropping DHW, wood, PV, or zone shrinks catalog`; null control 6 (nothing staged: today's menu): `single-use pop returns next init to normal menu`, `expired slot (> 5 min) drops and shows normal menu`, `unload clears staged slot`.
- Each guard check has its control: `buffer registry-copy controls kill unmark and shape guard separately`, `zone key refused by gate normally and by shape guard when gate removed`.

D12 combination matrix (design section 5), row by row, by check name in `tests/assistant.py`: DHW absent -> `DHW absent refuses tank key and volume with distinct classes`; DHW present / combi -> `combi key refused when combi disabled`; buffer default and store, valve throttling and not -> `buffer registry-copy controls kill unmark and shape guard separately`; `two_zone_mode` levels -> `zone key refused by gate normally and by shape guard when gate removed`; wood and PV on/off -> `wood and PV gates allow active rows and refuse gated or unmarked rows`; `mixing_valve_mode` behind a throttling valve -> `multi-page atomic refusal: flow_curve_cop_enabled error leaves price_weight unwritten`; building preset on -> `hand-edit equality on building_preset (window_area)`, `survivor: two-page review save equals hand saves in page order`; context enums, money rows, R2 temperatures, entities, units/away -> `all never-suggestible rows (R2, plant shape, nameplate, money, enums, entities, heat_curve, away) refused`, `zero never-suggestible keys are marked`, `roles carry booleans only and inputs carries integer count only`; emitter/structure/foundation/era -> `setup parser accepts valid questionnaire levels and refuses layout/valve/PV/invalid enum`; language -> `tests/entities.py` (all six translation files, green); HA floor vs typed -> part 3 (design A) only, C is version-independent; control surface -> `control surface parity: service and options review accept/refuse identical keys`.

## Figures

- Architecture score: `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`
- Mutation survivors over the new modules: `python3 tools/audit/seat/mutant_run.py --diff $(git merge-base origin/main HEAD)...HEAD --path custom_components/heatpump_optimizer/assistant.py --path custom_components/heatpump_optimizer/assistant_flow.py --report-only --cmd 'python3 tests/assistant.py'`
- Golden drift: `GOLDEN_MODE=drift python3 tests/env_drift.py --all origin/main`
- Assistant checks: `python3 tests/assistant.py`
- Structure ratchet: `python3 tests/structure.py`

## Raise justification

`tests/ci_budgets.json` `script_runs_per_push` 70 -> 72 and `script_runs_full_case_pr` 82 -> 84 (main still reads 70 and 82 at b07ba1e0a4): `tests/assistant.py` is one new script, measured once by closures and once by the coverage fast stage per push, and once more each on a full-case pull-request run.

Payments tried: fold into `tests/config_flow_steps.py`, delete or merge an existing script, host in `tests/finite_boundary.py`; each refused below.

- Fold the assistant checks into `tests/config_flow_steps.py` (keeps the script count flat): refused as a payment: it moves code into an unmeasured place without improving it (`fixer.md` step 17), puts a pure-core concern (parser, brief, caps) in the flow walker, and widens that script's closure so every `config_flow.py` edit re-runs the assistant checks and the reverse.
- Delete or merge an existing script: no script was found redundant with `tests/assistant.py`; the closest, `tests/config_flow_steps.py` and `tests/features_surface.py`, pin the flow walk and the service surface the assistant does not re-test.
- Keep the assistant checks in an existing pure-core script (`tests/finite_boundary.py`): refused for the same reason as the first, and that script's P1 class boundary does not own the flow half.

Architecture score: dS +0.0253 IMPROVES

(`python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`, IMPROVES: `literal_clone_copies` 114 -> 112, from the shared `_entry_id_schema`; no other metric moves, `private_cross_module` included).

## Red checks

- `budget-raise-gate`: red by design until the raise is approved at the head (`tests/ci_budgets.json` `script_runs_per_push` 70 -> 72, `script_runs_full_case_pr` 82 -> 84; mandate 6893738184, scope all, admits an agent approval once no payment exists, `## Raise justification` above). No cheaper detector exists: the gate is the detector for a cap that went up, and it runs at no standing cost beyond its own check.

## Forward-carry

The three roster carries, each built at this head (`Carry: R11-AI-SETUP-ASSISTANT-P2`, the group's own seam):

- Carry 0, `DiagnosisReport` numeric fields in the brief path table: `_BRIEF_PATH_TABLE` in `assistant.py` lists `predicted`, `actual`, `residual`, `unexplained` under source `last_diagnosis`, every `float` field of `DiagnosisReport` in `payload.py`; `contributions` (`dict[str, float]`) and `interval_end` (`str`) are not scalar numbers. Null control 7 removes the `residual` row and only that leaf leaves the brief. Carry: R11-AI-SETUP-ASSISTANT-P2
- Carry 1, `flow_curve_cop_enabled` behind a throttling valve on the building page save: refused by the page's own `flow_curve_needs_direct_plant` error, nothing written (the multi-page review leaves `price_weight` at its stored 1.0), pinned by `multi-page atomic refusal: flow_curve_cop_enabled error leaves price_weight unwritten`. Carry: R11-AI-SETUP-ASSISTANT-P2
- Carry 2, the token and model-size guidance in `docs/setup.md` and `docs/configuration.md` opens "As cited capability guidance (estimated, not a measured floor in this repository)"; `score.py --diff` reads no move of `private_cross_module` across the mixin boundary, and no private flow helper was renamed. Carry: R11-AI-SETUP-ASSISTANT-P2

## Friction

- fixer.md: cost: step 5: `PREPR_SKIP_CLOSURES=1` used for `tools/pr/prepr.sh` per the brief; `tests/run.sh` in the diff makes the gate `MODE: FULL`, so closures-autofix and CI own the recordings. Carry: dismissed: the owner's ruling (triage s6-batch194 P616) directs it
- fixer.md: contradiction: the stored seat prompt pins `git config user.name hpo-fixer` while the resume brief names `tvofi`; this seat kept `hpo-fixer` (same e-mail) as the earlier commits on this branch do. Carry: dismissed: identity recorded, no rule changed

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
