Fix review: merge 6f7ec1d16af4f2e2b886cc91462fdfe4459bc0a8

pending-ci: gate

R12-MOVE-M3-DUPLICATION, second round, on batch C 18316ac1. A delta review from 554e1989: one commit. The block of the last review is repaired, and both unbuilt parts of D7-s1-07 are in. One thing is owed before the pull request opens: the body (below).

## The block, repaired

The card now compares its fields with what was stored when they were filled in, and both buttons send only what differs. I ran `tests/card.mjs` up to the end of its new block: 218 checks pass. Each new check judges the card's own calls by the service schemas.

| stored value | shown | what-if and save of another change | stored afterwards |
|---|---|---|---|
| silent fraction 0.4 | 0.6, which is what runs; the sensor publishes it so | taken, fraction not sent | 0.4 |
| day comfort 14 C | 14 C | taken, comfort not sent | 14 C |
| day end hour 0 | an empty field with a note | taken, day end not sent | 0; 24 only when the user picks 00:00 |

With nothing changed the what-if sends no setting and the save calls no service.

- **The checks see the fault.** Seven faults planted one at a time in the card, each caught: send every field (22 checks red), turn an empty day end into 24 (6), take the slider's rounded fraction on any edit (1), do not follow the stored value (1), leave the fraction out with the first silent row (1), save the comfort without the target (1), send the target always (15). Output in ev/planted-faults.txt.
- **The save's rules behind the schema** (`comfort_band.violations`, which the schema test does not reach): four stored states by five changes, all taken (ev/save-rules.txt). A contradiction already stored does not stop another change.
- **The stale comment** in `apply_schedule` is corrected, and `docs/dashboard-card.md` describes the new behaviour.

## D7-s1-07's two parts

- **The attribute loop in `climate.py`:** the entity's attributes over 3,000 random payloads, two-zone, hot water, unmeasured temperatures and empty payloads among them, are the same at 554e1989 and here (ev/attrs.py; 2,940 different answers).
- **The two humidity names:** a rename only; no caller in production, tests or tools keeps the old name. The mutation records moved with it.
- **Structure budgets:** two go down (`in_function_copies` 4 to 2, `inherited_excess_loc` 891 to 846), none up. I read the numbers and did not run `tests/structure.py`.

## Owed before the pull request opens

- `handoff-body/r12-fix-m3-duplication` still holds the body of 554e1989. It names the old head, calls D7-s1-07 built in part and says "Values already stored are not touched" about the old card. The new one needs the refusal of out-of-range values from automations as a behaviour change, in one plain sentence with the ranges, and the card's new behaviour: only changed settings are sent, an unchanged save does nothing. Carry: R12-MOVE-M3-DUPLICATION
- The join with card-visual-F ef96c477 conflicts in the card, `docs/dashboard-card.md` and `tests/features_surface.py`. Whichever comes second has to keep `follow`, `changes` and the new `whatif.` strings. Carry: R12-MOVE-M3-DUPLICATION

## Not run by me

The rest of `tests/card.mjs`, `tests/card_browser.mjs`, `tests/features_surface.py`, `tests/features.py`, `tests/entities.py`, `tests/stress.py`, `tests/structure.py`, the closures and the mutants. The author's log reports the card and the browser suite green at this head, `tests/entities.py` red on batch C's eight checks only, and the stress run still going.

The new texts in Swedish, German, Finnish, Norwegian and Danish read as the English does; no native reader has checked them.
