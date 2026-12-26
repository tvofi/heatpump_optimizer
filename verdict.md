Fix review: blocked 06f04a4fbeb2d11f82e17c71f0d383c0f0a9b6a0 mutation-vacuous: render_setup_prompt's `except ValueError` re-raise as DescriptionTooLong survives; the prompt-cap refusal has no test
pending-ci: gate

Round 1. Read: the diff 659aa761a9d8..head (10 files). The production code behaves as the body says; what blocks is one missing check. One added test clears it.

## Blocking

1. mutation-vacuous: the refusal the change is about is not tested. The body's rule is "when the prompt would pass its existing byte cap, the description field shows the message". That refusal is made in `assistant.py` by `except ValueError as err: raise DescriptionTooLong(str(err)) from err`. Replacing that raise with a bare `raise` leaves `tests/assistant.py` green (rc 0). Both refusal checks use texts over 12288 characters (20000 and 13000), so only the earlier length guard answers them.
   What the mutant does to a user: in English, a description of 11002 to 12288 plain characters, or from 5501 characters of "å", raises a plain ValueError, which the form step does not catch, so the step ends in an error instead of the message. At the head the same texts give DescriptionTooLong, which is right.
   Repair: one check through `async_step_assistant_setup_ai_task` with a text under 12288 characters whose prompt is over the cap (for example "å" * 6000): `assistant_notes_too_long` on the description field and nothing sent.
   Carry: R12-OWNER-ASSISTANT-GUIDE

## Notes (none blocks)

2. Note: untested-strip: sending the description without any cleaning (`{notes}` for `{_plain_text(notes)}`) also survives at the head. The same removal survives at 659aa761a9d8, so the gap is older than this change; a check on a text with a link beside the one above would close it.
   Carry: R12-OWNER-ASSISTANT-GUIDE
3. Note: docstring: "nothing is cut" is not exact. The cleaning still drops URLs and the characters `* _ ` # [ ] ~ >`, silently: "~150 m2, >5 kW, sensor.my_temp_up" is sent as "150 m2, 5 kW, sensor.mytempup". The body discloses this as left as is, and it was so before. "No length cut" would be true.
   Carry: R12-OWNER-ASSISTANT-GUIDE
4. Note: stale-body: the Red checks section points to `## Unpinned sites`, and the body has no such section, so the 4 sites are not named.
   Carry: R12-OWNER-ASSISTANT-GUIDE
5. Note: wrong-reference: #4898 is the pull request "ci: absorb main's measured self-test reads", not an item about the assistant. The body, the four commit subjects and the review order all cite it.
   Carry: R12-OWNER-ASSISTANT-GUIDE
6. Note: cleaning-cost: the cleaning is quadratic on unclosed brackets. The worst text the guard admits, 12288 "[", took 0.49 s here against 0.002 s at the base, whose input was limited to 800 characters. It needs a pasted text of nothing but brackets, once, in a setup form.
   Carry: dismissed: pathological input only

## Combination matrix (D12)

Accepted, on the body's single reason, which I checked against the diff: only `assistant.py`, `assistant_flow.py` and the texts change; the one caller that passes a description is the first-setup AI Task step; no solver, plan input or plant model is in the diff. So every row (zones, emitters, valves, stores, heat sources, actuators, heating or cooling, optional sensors) plans as today for the same answers. The proposals only pre-fill the quick-setup form, which the user reviews. No plant comparison was run: there is no plan difference for it to measure.

Null control, taken by me at both ends: the prompt for an empty box, a blank box, a short text, a text with markdown and a URL, and 150 characters of "å" hashes identically at 659aa761a9d8 and at the head.

## Simplicity

One rule (never cut by length) and no new constant. The length guard has a general reason: it bounds the cleaning. No special case found. Architecture score re-derived: dS +0.0000 NULL.

## Mutants at the head (mine, targeted; `tests/assistant.py`)

| removed or changed | result |
|---|---|
| reply cap put back on the description | killed |
| length guard removed | killed |
| suggested value removed | killed |
| message put on `base` | killed |
| DescriptionTooLong not caught in the step | killed |
| raw cap on model replies removed | killed |
| prompt-cap refusal not translated | SURVIVED, item 1 |
| description not cleaned | SURVIVED, item 2 |
| guard `>` to `>=` | survived, equivalent: at 12288 characters the prompt is over its cap anyway |

The first three are the body's own proofs and they hold.

## Merge

Merges cleanly with main fa4cebec (`git merge-tree`, exit 0). VERSION, manifest, notes heading, claim files and budgets are untouched. The finder left no harness for this item; the probes above are the reviewer's own.

## What I ran at the head

- `tests/assistant.py`: 191 checks passed. `tests/config_flow_steps.py`: 1292 passed. `tests/typing_ruler.py` and `tests/structure.py`: passed, so the typing repair holds.
- Scoped gate (`GATE_SCOPE=auto`, 25 scripts selected), started by me and stopped unfinished once the verdict was settled. Passed in it: `env_drift.py --claims-only` and `--all` (no fixture moved unclaimed), `plan_view.py`, `closure.py selftest`, `card.mjs`, `arch_score_head.py`, `features.py`.
- Run singly, passed: `finite_boundary`, `class_ratchet`, `deployment_shape`, `debug_collect`, `features_inputs`, `manual_plan`, `boost_duration`, `block_duty`, `doc_claims`, `features_surface`.
- NOT established: `entities.py` was ended by my 15-minute limit with no result. Its partial log shows one failing check, that a bare write reads the cached bytecode; I ran it with bytecode writing switched off, which probably explains it, but I did not confirm that by a second run. The other FAIL lines in it read like the planted controls of the instruments' self-tests, also not confirmed. Read this script in CI. `features_plan`, `features_model`, `features_actuation`, `golden` and `harness_headers` have no finished run here. The gate is therefore pending CI, not passed.
- Red history was not read here (no pull request, and the box does not read it).
