Design done: 891bd3afc2ad720b8c82818fc37aad4ab9b4fe07

Group R13-HONEST-SAVING, second round. Base origin/main 4989674191. Answers the one revise point of the review of 25fa82a8288d2549ab94554c6059b86923eeb3f5; nothing else in the design is changed.

## Changed
- The cap on cooler rooms counts the heat the house kept: `min(comfort_sek, max(fewer_kwh + stored_sek, 0.0))`, in `prototype.patch` (`ledger.py`), with its comment and the one in `payload.py`.
- `design.md`: the reason, the ablation for both kinds of house, the failing test, one more mutant.
- `cap_check.py` and `cap_check.txt`, new: the failing test, four hand-made houses.
- `plans.txt` measured again in full; in `week.txt` only the two rows of `direct_flow_carnot`.

## Measured
- `cap_check.py`: the first round's cap fails two of four houses (heat stored; pump too small), no cap fails one, this cap passes all. The null reads 0 in every part.
- `start_below_band`, one day: cooler rooms 0.00 to 13.05 (real prices), 0.00 to 12.33 (one price).
- `direct_flow_carnot`, one day: cooler rooms 14.84 to 0, less electricity 0 to 14.84. Five days settled one by one: 74 / 0 to 17 / 58.
- 50 houses, three arms: the parts add up to the cent. 776 drawn months: largest gap 0.
- The review's `hand.py`: months cut only because of stored heat, 87 to 0 of 600; its 30 h after an absence, 0.00 to 297.60.

## Read with care
- Other rows of `plans.txt` move too, mostly by under 1 and at most by about 3 SEK: the solver's plans differ a little between machines. The two houses above are the ones the cap changes, by the review's `caps.txt` (50 houses, 1 to 3 days).
- On a small pump cooler rooms can read above 0 again once the house has cooled down. It then never exceeds the heat the rooms went without.

## Not run on this form
- `tests/structure.py`, `tests/features.py`, the other suites, the architecture score, mutants: the server was full. The patch has the same number of lines as the first round's, whose results stand in the note.
- `week.txt`, the other eleven houses: five of them were run in part and agree with the old rows up to the solver's differences.

## Ruled
- The card may show the fourth line, "Less electricity". No question is open.
- The review's notes for the fixer (a word for a negative fourth line, a sentence in `docs/dashboard-card.md`, the remaining previews) stand in its RESULT.md and are not taken up here.
