Fix review: merge c8553d6411
pending-ci: gate

Round 2, a delta review of `git diff 06f04a4fbeb2..c8553d641193d17da49fb920a323d20def2db5dd`: one commit, `tests/assistant.py` (+8) and one docstring line in `assistant.py`. No production behaviour changes in it. The body names this head.

## The last verdict's findings

| Item | Now |
|---|---|
| 1. mutation-vacuous (blocking) | **Resolved.** The new check sends `"å" * 6000`, under the length guard and over the prompt cap, through `async_step_assistant_setup_ai_task`; the message is on the description field and nothing is sent. With the raise replaced by a bare `raise` the script now ends in the uncaught `ValueError` (exit 1) |
| 2. untested-strip | Resolved. With the cleaning removed, "a description with a link is sent cleaned" fails |
| 3. docstring | Resolved: "No length cut" |
| 4. stale-body | The pointer to a missing section is gone. The 4 unpinned sites are still not named; see note 1 |
| 5. wrong-reference | Resolved in the body. The older commit subjects still carry the number |
| 6. cleaning-cost | Dismissed last time; unchanged |

## Notes (none blocks)

1. Note: red-check: the body answers the red `tests / mutation` at 06f04a4fbeb2 with "4 unpinned sites" and the autofix, without naming them. Read the job's summary line at this head before the merge.
   Carry: R12-OWNER-ASSISTANT-GUIDE
2. Note: coupled-check: the new prompt-cap check compares with a call count taken before the check above it. With the length guard removed, both fail together, although only the first behaviour is broken. It hides nothing.
   Carry: dismissed: diagnostic wording only

## Run at the head

- `tests/assistant.py`: 193 checks passed. `tests/config_flow_steps.py`: 1292 passed. `tests/typing_ruler.py` and `tests/structure.py`: exit 0.
- Three mutants, `tests/assistant.py`: the two that survived last time are killed, and removing the length guard is still killed.
- Null control: the prompt for an empty box, a blank box, a short text, a text with markdown and links, and 150 characters of "å" hashes the same at 659aa761a9d8 and here.
- `git merge-tree` against main fa4cebec: no conflict. VERSION, manifest, notes heading, claim files and budgets untouched.

Combination matrix: the last verdict's answer stands, since the delta changes no production behaviour. The change is in a first-setup form step that reads only the typed description, so every row plans as today and there is no plan difference to compare.

Not run here: the gate, and `tests/entities.py`, which had no finished run last time either. CI must show both green. The red history of the range was not read in this box.
