# R13-INPUT-RANKING: one list of which sensor helps most

Measured at `handoff-wip/r13-settings-table-wip` b98e37619a; it merges cleanly with `handoff-wip/r13-card-helpers-wip` 013acfd5ac. Findings #5101, #5183, #5207, #5466, #5488, #5506; ADR-R13-009; the owner's ruling `clear-first-setup`.
Beside this note: `prototype.patch` (the program's half, without the card and five of the six languages), `worth.py` with `worth.txt`, `harnesses.txt`.

**Who owns what.** `setting_ranges.py`: which setting is mandatory. New `input_rank.py` (85 lines): which optional sensors help, in what order, and what is lost without each. `topology.py` words it in the home's language with the sensor names the card already draws. Nothing else states either fact.

```
input_rank.INPUTS, in order: key, gain (most, some, little), basis (measured, estimated), loses (a sentence), helps(house)
   missing(config): this home's own --> overview = last page of setup, entity, card
   offered(keys):   a page's fields, before the home is known --> the sensors page
```

Today there are four answers: money a month for three sensors (`rank_sensor_gaps`, invented efficiencies 3.2 and 2.6), degrees of uncertainty for others (`rank_sensor_advisor`), a list for pumps without a meter (`feedback_gaps`), and the word "recommended" in two field texts. They disagree for the same house: none of them ever names the indoor sensor in money, and the overview's list is always empty.

## The order is measured
