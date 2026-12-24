Fix review: merge dec1f2eb21c85b3a0a2b6d2068c3b9f2385d73b4

pending-ci: gate

Read as one commit on ef96c477829cbb93eaccacfc363367b79ff21369, where my verdict was merge. The landing also waits for tvofi's yes to the pictures.

## Read

- **One source for the colour.** The pipe and the open way on it call the same function with the same pipe segment, so they cannot take two temperatures. Without a reading neither gets a colour, and the stylesheet gives both the same neutral grey. A closed way gets none.
- **The weaker browser check is right.** Black met 4.5:1 against a closed way, and a temperature colour cannot at every temperature. The check now asks 3:1 for the fill, the bound WCAG 1.4.11 sets for graphics, and 4.5:1 for the outlines of open and closed ways alike. `tests/card.mjs` holds the 3:1 at each whole degree from 10 to 65 °C, and for the neutral grey, in both themes. Open and closed are also told apart by the empty fill and by the words under the drawing.
- **The re-recorded golden is honest.** The check beside it takes out the ways' colour and the legend's words for it and finds the old digests, so nothing else in the drawing moved.
- **Pictures.** The valve close-ups in light and dark, and the process card in light: a filled way matches its pipe, and each closed way reads as an outline. The page text and the picture description say the same as the drawing.

## Run

- `node tests/card.mjs` at this head: 2,277 checks, all pass.
- Two planted faults, each caught by three checks: every way in the first way's colour (the golden, "every open way has its own pipe's colour", the mixing valve), and a closed way painted too (the golden, the same walk, the diverter).

Not run by me: `tests/card_browser.mjs`, `tests/card_drift.mjs`, `tests/features.py`, `tests/entities.py`, `tests/doc_claims.py`, `tests/frontend.py`, `tests/harness_headers.py`, the full gate.

No findings.
