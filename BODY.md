R12-OWNER-ASSISTANT-GUIDE part 0: the setup assistant sends the house description whole, or says it is too long. Part of #4898.

The description was cut at 200 characters with no word to the user, because it went through the cap meant for the model's `reason` lines. It now keeps the markdown, URL and control-character stripping and loses the cap. When the prompt would pass its existing byte cap, the description field shows `assistant_notes_too_long` (six languages), nothing is sent, and the typed text stays in the box.

**Does the free text survive the button removal?** Yes. The description is a field of the first-setup AI Task step (`assistant_setup_ai_task`). The button that asks for tuning proposals builds its prompt with no user text, so faults 1 and 3 are not repaired here.

**Rules and constants added.** One rule: the user's description is never cut. No new constant; the refusal reuses `_MAX_PROMPT_BRIEF_BYTES`. A box longer than that many characters is refused before the regexes run; without that check the stripping work on a pasted text has no bound. The 200-character cap on model replies is unchanged.

**Left as is.** The stripping still removes `_`, `*`, `#`, brackets and URLs from the description, as it did before. It is not the reported cut.

**Combination matrix.** Every row (zones, emitters, valves, stores, heat sources, actuators, heating or cooling, each optional sensor) stays as today, for one reason: the change is in a first-setup form step that runs before any of them is configured and reads only the typed description. No solver, plan input or plant model is touched.

**Neighbours.** `handoff/r12-fix-nzone-config-flow-r3` and `handoff/r12-simplify-p14` change the refusal-only message in `async_step_assistant_setup_ai_task`; that line is theirs and is left as on main. Both also insert `describe_zones` beside `_sanitize_reason` in `assistant.py`, which calls it: expect a textual conflict there, and keep the reply cap for zone labels. Batch F (`assistant_flow.py`) and class-close-product part 3 had not landed on the base.

## Head

`06f04a4fbeb2d11f82e17c71f0d383c0f0a9b6a0`

## Mutation proof

Failing first at 659aa761a9d8: both new behaviour checks in `tests/assistant.py` failed and the third raised. At the head, each removal reddens its check: the reply cap put back on the description ("reaches the AI task whole"), the suggested value removed ("stays in the box"), the length check before stripping removed ("refused before it is cleaned").

## Null control

`render_setup_prompt` hashed for an empty box, a blank box, a short text, a text with markdown and URLs, and a 150-character non-ASCII text: identical at 659aa761a9d8 and with the change.

## Figures

- `python3 tests/assistant.py`: 191 checks passed at the head.
- `python3 tools/audit/archscore/score.py --diff 659aa761a9d8 HEAD` (at 8bc3568113): `Architecture score: dS +0.0000 NULL`.
- Scoped gate (`GATE_SCOPE=auto`) at 2b269831b4: one script failed, `tests/typing_ruler.py` (one `arg-type` in the refusal branch), fixed by restoring that branch as on main. The gate was not run again; at later commits `assistant.py`, `typing_ruler.py`, `structure.py` and `config_flow_steps.py` were re-run and passed, the last two before the test-only commit.

## Red checks

- `tests / mutation` at 06f04a4fbeb2: red by construction on the 4 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
