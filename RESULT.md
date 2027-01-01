Design done: 95fe8d3795484ebb54d05ed469c2ea8a476af095

Group R13-COMFORT-MONEY (#5184, D2-s3-01). The note is `design.md` on `design/r13-comfort-money`, with the prototype patch, the harnesses and their tables beside it. Base d162a52a6a.

**Shape.** `currency.price_level(code)` gives what a SEK-sized unit of money is in a currency (ECB reference rate of 15 December 2026; SEK exactly 1). The solve's configuration carries it as `money_level`; the comfort price and the default start price are multiplied by it, nothing else.

**Measured** on the prototype, 50 solver scenarios, against the same house in SEK:
- EUR-sized prices: today the plan costs 1.61 times as much (median; 2.13 at most) and rooms are 0.89 K warmer. With the level 1.00 (0.92 to 1.01).
- JPY and HUF: today up to 0.21 and 0.40 K further under the floor; with the level 0.00 and 0.01 K.
- SEK: 57 golden scenarios, coordinator payloads included, no drift.
- Structure ratchet passes without a raise; `duplication_copies` and `params_over_10` do not move. Archscore dS -0.0028 (`coord_footprint` +4): to be paid or explained by the fixer.
- Tests on the prototype: `features_model.py` passes; `features_surface.py` 1478 of 1479, the one that replaces the removed method; `features_actuation.py` passes.

**Questions only the owner can answer**
1. Somebody who pays in euro and has turned "How strictly to hold the temperature" down would get cold rooms after the update, up to 0.9 K further under the floor at 0.5. May the update change that stored setting once, by itself? It would set the figure that costs the same as before, but never past the normal 5: 0.2 becomes 2.3, 0.5 and 3 become 5, 5 and above stay. The release note says so. Recommended: yes. Otherwise the setting stays and only the release note warns.
2. Is the exchange rate to the krona the right yardstick, so that a degree of comfort is worth the same money in every country? The other way is each country's electricity price, which would hold rooms more strictly where electricity is dear. Recommended: the exchange rate; at four times the tested Swedish prices the rooms still stay within 0.09 K of where the floor holds today.

**For the fixer.** `store_schema.py` is needed and is not in the roster entry's files. Commits 2 and 3 of the note must ship together. `-store-save` and `-block-floor` were not on origin; read the first before commit 3.
**Not run here:** the full suite, mypy, mutants. The prototype runs one three-group house only.
**Carries proposed.** R13-PRICE-SOURCES: ask Tibber for its currency (Swedish prices on an instance set to EUR would lose up to 0.14 K at the floor); the TRY form bounds. R13-SEAM-OBJECTIVE: the descent's absolute stopping rule.
