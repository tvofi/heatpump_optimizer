INCOMPLETE
# b-text-docs-1: the first half of R13-TEXT-DOCS (22 findings) made ready to build

Measured at main 33fe6194ce and at the branches in flight. PREP.md says what to do, `sentences.json`
holds every sentence old and new, `apply.py` puts them into a checkout by their words and not by line,
`docs1.patch` is the result for the sentences nothing in flight touches.
137 sentences: 108 free now (106 of them in the patch), 22 to read again after a named group, 7 that a group in flight rewrites itself.

## Findings, heaviest first
1. **configuration.md 1184 "A pump in cooling is left alone" is false in the code, too.** The compressor
   frequency is still written in cooling (`coordinator.py` 7727 tests only Off and a stale plan), and so are
   the pump's own night hours (`pump_arbiter._write_night_schedule`). The sentence's promise is the sound one:
   owner R13-HOLD-LEDGER; until then the text names both writes.
2. **dashboard-card.md 819: an external hot-water station does show litres.** `process_plant.py` 230 publishes
   the tank volume (200) for every kind. One line of code (no volume for an external station) makes the text true.
3. **R13-SYSID-ONE-FIT changes no document**, while how-it-works.md 1476-1504 describes the fit it replaces.
   Five sentences wait for it here.
4. **D5-s2-01 is no finding.** README 499 "Eight more" is right; the count behind "nine" takes one name for two.
5. **D10-s2-74 is half right.** "62 total" stands; "six more are disabled" must be eight.
6. **setup.md 321:** the picture has seven sliders, the page eight fields: picture and text together.

## Followed and found right
Every sentence of the 22 findings still stands at main except two (setup 25cf989882, configuration d40142addf),
already rewritten. claims.py at main still counts README 4, configuration 12, dashboard-card 11, how-it-works 24, setup 3.
Nothing in flight touches ecl110.md or make_card_figures.mjs.

Left: read every new sentence once more against the code (they are drafts from the finders' evidence and the code at main), place the six points under "by hand" in PREP.md, and move the pins of tests/doc_claims.py.
