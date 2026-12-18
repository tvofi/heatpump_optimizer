Hotfix, owner order 2026-12-18 ("Investigate and fix"), group R11-HOTFIX-AI-ASK-SILENT. The card's AI setup assistant "Ask" gave the owner no visible answer.

Root cause (owner's install, HA 2026.12.2, v10.4.17; established before dispatch, confirmed here, transport not re-derived): `suggest_settings` returns in 4-6 s with accepted=2 refused=0. The card showed nothing because (a) `attachSetupAssistant`'s `runAction` changed nothing on screen while the call ran; (b) the result table and the enabled Apply button rendered below the brief block, past the fold, and the status line stayed empty whenever there were results; (c) only the 0/0 case wrote text. Options had the same silent shape: an empty submit of the assistant page returned to the menu.

Fix, in the owning seams:
- Card (`setupAssistantHtml`, `attachSetupAssistant`): the busy state lives on the host (`_asstBusy`), so a render during the call keeps it: every assistant button and the AI Task picker render disabled, the clicked button reads "Working…" with `aria-busy`, the status names the call ("Asking <entity> — this can take up to a minute…"), and a second press makes no second call. Every terminal path renders once with busy cleared.
- Card outcome text (`assistantOutcomeText`): items ("Suggestions: N — review them below, then press Apply.", with the refused count when any), no usable item (every one refused), nothing to change (every item already at its value: the old `setup.assistant_empty`), no item at all; every error keeps `setup.assistant_err`.
- Visibility: the status line now renders above the result table, and the render ending an outcome scrolls it into view (`scrollIntoView({block: "start"})`), so the status and the table under it are both on screen. Chosen over moving the results above the brief: the paste path's Validate sits under the answer field, and its results there would land above what the user just typed; one scroll target serves both paths.
- Options (`assistant_flow.py`): an empty submit renders `assistant_no_source` on the page; the only capable AI Task entity is preselected (`suggested_value`), and a reply pasted beside that preselection is the source chosen (`assistant_source`, a pure helper, which also pays the `functions_cc_over_15` row back). With two or more entities nothing is preselected and both sources stay `assistant_one_source`. The field hint "Leave empty to go back" and `assistant_bad_format`'s "or leave it empty to go back" are removed from the options strings, since they no longer hold.
- Sweeps that pinned "every options page answers an untouched submit with the menu" (#100): the assistant page is now a registered exception, `EMPTY_SUBMIT_REFUSED` in `tests/nightly_ha.py` (page -> its error key), read by the nightly `a5:pages_ok` walk (`empty_submit_refused` maps that form to kind `refused`, accepted only for a registered page with its own error), by entities.py's untouched-save sweep and displayed-values sweep, and by config_flow_steps' cross-page no-op save, which now recovers the refused flow with a pasted reply and a saved review (`recover`). An entities.py self-test pins that `refused` passes only on `assistant` with `assistant_no_source`, and fails on `learning` or with another error. Consequence for users: the Options assistant page is left by closing the dialog, not by an empty submit.
- Strings: six new card keys in en, sv, de, fi, nb, da (parity pinned by card.mjs's "every card language is key-for-key with en"); `assistant_no_source` in strings.json and the six translations.

D12 matrix (axes the change reaches: the AI Task surface and the paste surface; no plant axis is read by either file):

| row | behaviour | test |
|---|---|---|
| no ai_task service, no entity | no picker, no Ask; paste path unchanged; Options empty submit is `assistant_no_source` | card.mjs "AI Task picker hidden without…"; assistant.py "sources: an empty submit without the service…" |
| capable entity, no generate_data service | no entity at all | assistant.py "sources: a capable entity without the generate_data service is no entity at all"; card.mjs "AI Task picker hidden with entities but no ai_task service" |
| one capable entity (+ one incapable) | preselected; paste beside it is reviewed, no AI call | assistant.py "sources: the one capable entity is preselected…", "…a reply pasted beside the preselected entity…" |
| two capable entities | none preselected; both is `assistant_one_source` | assistant.py "sources: two capable entities preselect none", "sources: both on the page…" |
| entity without structured-output support (HA 2025.7 schema without `structure`) | `assistant_ai_task_unavailable` on the page; card shows the error status | assistant.py "outcome: a generate_data schema without structure is unavailable"; card.mjs "Ask failure visible: unavailable" |
| reply with items / items+refused / all refused / all unchanged / no item | each its own status line | card.mjs "Ask result…", "Ask outcome visible: …" ×4 |
| timeout / transport error / unreadable answer | `setup.assistant_err` status, controls live again | card.mjs "Ask failure visible: timeout/unavailable/unreadable"; assistant.py "outcome: timeout is failed…" |

## Head

`c98544d0236123eb73d1920b19c518d5f5190dc8` is the merge base (origin/main at dispatch). Measured head: `84160520ca5a5b21df89d3e01eb527f48a09ed17`, measured 2026-12-18 21:43Z against origin/main `c98544d0236123eb73d1920b19c518d5f5190dc8`.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff c98544d0236123eb73d1920b19c518d5f5190dc8...HEAD --mutant 'custom_components/heatpump_optimizer/assistant_flow.py:467 LINE_REVERT' --cmd 'python3 tests/assistant.py'` (PYTHONPATH=tests/hastub), taken at commit 1 of the branch, before the `assistant_source` refactor moved that line:

PROOF custom_components/heatpump_optimizer/assistant_flow.py:467 LINE_REVERT: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit

`mutant_run.py --diff <base>...HEAD --cmd 'python3 tests/assistant.py'` over every `--list` mutant of the diff's added `.py` lines: no `SURVIVED` line, rc 0. Its control: the same run before the "entity list needs the generate_data service" check printed `SURVIVED assistant_flow.py:70 GUARD_OFF` and `:71 RETURN_DEL`; that check was added and kills both.

Card (JS, hand-mutated; `node tests/card.mjs`, PYTHONPATH=tests/hastub), one mutant per line, the reverting edit and the check that goes red:
- `if (host._asstBusy) return;` deleted: rc 13, the second press issues a second call that never settles ("Ask in progress: a second press makes no second call" cannot be reached).
- `host._asstReveal = true;` deleted in `suggest`: FAIL "Ask result: the status sits above the table and is scrolled into view", "Ask outcome visible: accepted and refused", "…no usable item".
- `busy || off` -> `off` in the button helper: FAIL "Ask in progress: every assistant button and the picker are disabled".
- the `none_usable` return deleted: FAIL "Ask outcome visible: no usable item".
- `host._asstReveal = true;` deleted in `runAction`'s catch: FAIL "Ask failure visible: timeout", "…unavailable", "…unreadable".
- the busy status assignment deleted: FAIL "Ask in progress: the Ask button says it is working and the status names the entity".
- `host._asstBusy = "";` deleted in `finally`: FAIL "validate renders table and enables apply button", "apply calls suggest_settings with stage true", "Ask renders the result and enables Apply".

Driver: the scratch script that applied each edit to the card, ran `node tests/card.mjs`, and restored the file (all seven KILLED).

Failing first: the new card.mjs block run against the base card fails "Ask in progress: every assistant button and the picker are disabled" and "…the Ask button says it is working and the status names the entity", then hangs on the second press (rc 13). The new assistant.py checks against the base `assistant_flow.py`: 7 of 172 FAIL (every empty-submit row, the preselection rows, and the pre-existing boundary row that now pins `blank_opt`).

## Null control

The copy-paste path's calls are byte-identical: card.mjs's pre-existing "validate renders table and enables apply button", "apply calls suggest_settings with stage true", "Ask calls suggest_settings with exactly entry_id, ai_task_entity, stage false", "Apply after Ask sends the accepted items…" and "a paste Validate after Ask returns Apply to the paste path" pass unmodified at the head; they would fail had a payload key, the stage flag or Apply's answer text moved. "sources: two capable entities preselect none" and "sources: both on the page is assistant_one_source" pass at the base and the head: the two-source refusal is unchanged where no preselection exists. `GOLDEN_MODE=drift python3 tests/golden.py` at the head: rc 0 (no solver input is touched).

## Figures

- `python3 tests/assistant.py` (PYTHONPATH=tests/hastub): ALL 172 assistant checks PASSED at the head; 7 of 172 FAILED with the base `assistant_flow.py`.
- `node tests/card.mjs` (PYTHONPATH=tests/hastub, after `python3 tests/plan_view.py`): ALL CARD CHECKS PASSED at the head.
- `python3 tests/config_flow_steps.py`: 0 failed; `RESULT unrecovered_flow_error_triples=0`. Before the test change it read 2 failed and `UNRECOVERED options/assistant/assistant_no_source`: the cross-page no-op save now meets the page's refusal and recovers on the same flow with a pasted reply.
- `python3 tests/structure.py`: rc 0 at the head; before `assistant_source` it read `FAIL functions_cc_over_15 26 > 25 (+1)`.
- `python3 tools/audit/archscore/score.py --diff c98544d0236123eb73d1920b19c518d5f5190dc8`: `Architecture score: dS +0.0000 NULL`.
- Scoped gate: `python3 tests/closure.py select --diff c98544d0236123eb73d1920b19c518d5f5190dc8` printed `MODE: SCOPED -- 24 script(s) run, 19 scoped out`; each named script run with PYTHONPATH=tests/hastub, GOLDEN_MODE=drift: rc 0 for all 25 (config_flow_steps.py, entities.py and card_drift.mjs re-run after their repairs: 1022 checks, 3223 checks, "6 state(s) moved and claimed, 44 identical"; tests/debug_collect.py joined the scope with the nightly_ha.py change, 200 checks). `run_always`: env_drift `--claims-only`, closure `selftest`, layout, harness_headers rc 0.

## Red checks

none

`python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: 11 pinned, 0 left unpinned`, after deleting the four `async_step_assistant` BOOLOP/GUARD_OFF pins (7589e877, f98f574a) whose lines moved into `assistant_source` (the table refused them as naming no site).

## Unpinned sites

none: every listed `.py` mutant is killed, and each card line the diff adds carrying a decision is hand-mutated above.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
