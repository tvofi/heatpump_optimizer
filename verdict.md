Fix review: merge c530e75d38cab4a3b7cd340d8b4005b6c9069296
pending-ci: gate

Round 3, a delta review of c621c322..c530e75d: three test files, 19 insertions and 5 deletions. Against 82b033b48a no file under `custom_components/`, no document, budget, golden, claim file or version moved. The head was fetched again just before this verdict and had not moved. Nothing gave a reason for a full review.

## The earlier findings

### 1. What the plan sensor shows is not compared with the fixture (round 1): resolved

Series keyed by label or by place, rows as a mapping, rows that say `id`, and rows without a temperature are each still refused at this head.
Carry: dismissed: resolved at this head

### 2. Rows joined by place in the list (round 1): resolved

Round 2 read this as resolved. The card file is unchanged since, and the check for it passes here.
Carry: dismissed: resolved at this head

### 3. The steps of a series are not read (round 2): resolved

I planted part 3 in the plan sensor as design 75477dff declares it, one difference at a time, and ran the head's own section of `tests/features_surface.py`:

| Planted in the sensor | c530e75d |
|---|---|
| nothing (null control) | passes |
| one step without a value | passes |
| each step a `{"t", "v"}` row | fails |
| each step a word | fails |
| one word, the last step of the last group | fails |
| each step a pair | fails |
| a series that maps its steps | fails |
| keyed by label | fails |

Called directly over 25 cases, `shape_faults` differs between the two heads only where a step is no number. All seven such cases passed at c621c322 and are refused here. Allowing None is right: the card's code turns such a step into a gap in the line.
Carry: dismissed: resolved at this head

## Mutation proof

Ten wrong versions of the changed condition, one at a time. Nine fail the section, among them the round 2 file itself, no value check, `any` for `all`, None refused, no length check, and no check that a series is a list. The last is round 2's surviving mutant. The tenth is note 1.

`tests/card.mjs`: with the tag strip removed, exactly one check fails, "every sign pairing of the two pricings reads its own side", as the body says. The new loop ends when a pass changes nothing. This answers the roster row's CodeQL carry; CodeQL itself was not run here.

## Notes, none of them blocking

1. A surviving mutant: `isinstance(v, (float, int, type(None)))` for `_is_a(v, float | None)` passes, because no planted series holds a flag. The code as written does refuse a flag.
   Carry: dismissed: unlikely producer slip, and the present code refuses it
2. No check in `tests/card.mjs` feeds a step without a value into a zone's series. That the card draws a gap there was read in the code, not run.
   Carry: R12-NZONE-CYCLE-SURFACE
3. Part 3 should give the shape check rows its real builder made. The body carries this.
   Carry: R12-NZONE-CYCLE-SURFACE
4. The head conflicts with main at 771c3df737 in the card file. 82b033b48a conflicts in the same file alone, and round 1 read the same conflict at the base the brief names. Both claim files resolve. CI runs nothing until it is merged.
   Carry: dismissed: inherited from the named base
5. The body is still at `handoff-wip/r12-nzone-card-docs-body`, beside a REFUSAL: `body_push` refused it on the predicted ledger red (a stale pin in `optimizer.py`) and the unmerged main. This delta touches neither. The body names this head.
   Carry: dismissed: inherited reds named in the body

## What was run at this head

- `tests/features_surface.py`: 1148 checks, all pass, the body's figure.
- `tests/card.mjs`: all pass, 27 of them in the zone groups' block, the body's figure.
- The body's count of twenty-four planted differences was recounted and holds.

## Carried over, not taken again

From round 1 at 82b033b48a: duty 2, the null control over the 992 installs, the pictures, the clone and rule counts, the architecture score and the card's drift. No file they read under `custom_components/` or in the documents has moved. The combination matrix stands for the same reason: this group changes no production Python, so every row's cost and comfort number is the base's. The independent plant was not run.

## Not done

- The full gate and the mutation table: left to CI.
- `tests/doc_claims.py`, `tests/entities.py` and `tests/card_browser.mjs` were not run at this head.
- The red history of the commits below was not read here.
- The harness is the reviewer's own, described above and not committed.
