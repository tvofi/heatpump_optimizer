Design review: approve 843b3cb9b29b6eed7a85c593f00fd9bccbd4b68a

decision: orchestrator, open: entity slots under a switch (below). No fixer is dispatched before it is ruled.

Read as a delta on e3d783b3, where my verdict was revise (c5511a7c). Both points are resolved, and the shape is the same.

1. **Texts lost after a refused submit.** "Shown" now means the last form the page drew. My three walks through the real `_page`, on the new prototype over both bases: 7 of 7 day texts kept (0 of 7 before), a day row revealed by a refused submit can be emptied, and a cleared text stays cleared.
2. **Numbers that keep the old value.** Each row declares what an emptied field stores: `""` for the 17 texts, `None` for 14 numbers of the building page, "kept" for the 17 numbers of the two thermal pages, as the docs promise. The probe reads 14 of 14 emptied and 17 of 17 kept on both bases. The three rows my script had not reached are among the 14.

The other changes were read: a value is emptied only if there was one, which keeps a room source's preset after a refusal; the silent window is read with a default, since a browser leaves an empty box out; and the two checks in `tests/doc_claims.py` that read the raw default are named with their repair.

**`tests/entities.py`**, asked for last time: the note says that it ran to the end on 18316ac1 with and without the prototype, with the same 8 checks failing in both. I read that result and did not rerun it. Not run by me either: `tests/config_flow_steps.py`, `tests/features.py`, `tests/golden.py`, the architecture score.

## Decision

**Entity slots under a switch.** With a wood tank probe stored and the wood switch off, turning the switch on in the page empties the stored probe, because the page did not show it. It is so today, before this design. The note leaves it out and recommends it for part 2. I recommend the same: it silently loses a sensor the user picked, it is the same rule (only a field the form showed can be emptied), and it costs one condition. decision: orchestrator

## Notes for the fixer

- If the decision is yes, add that case to check 1, and one where a slot that was shown is emptied while its switch is turned off in the same submit, which clears it today. Carry: R12-MOVE-M4-OPTIONS-SCHEMA (item D17-s1-05)
- The expert page's exception for the COP map has to be said in the field's own help too, not only in the docs. Carry: R12-MOVE-M4-OPTIONS-SCHEMA (item D17-s1-05)
