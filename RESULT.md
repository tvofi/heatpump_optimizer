INCOMPLETE
# Second reader from the home's side: R13-SYSID-ONE-FIT at 485792f418 (base 4989674191)

## Findings by weight
1. BLOCKING, new in this branch. Heavy rain is priced at nothing, and a wrong heat loss is adopted.
   Who: a house the rain does not cool, or any house on a night when the forecast's rain does not fall.
   Line: sysid.py `_told_path_error`, `outdoors * [1, sky, sky]`: the weather axis scales the reading. The rain's effect is flat from 2 mm/h (`effective_heat_loss_coefficient`), so at 4 mm/h both shifts change nothing.
   Run through `step()` and `adoption_decision`, one-zone slab house, UA 0.15: told 1 or 2 mm/h: refused; told 3: UA 0.870 of the true, weight 0.03; told 4 or 6: UA 0.870, told half-width 0.018, weight 0.31, adopted. The base answers 1.000 in every case.
   Should: scale the effect (wind sensitivity and the rain multiplier's excess), not the reading. The branch's own test stops at 2.0 mm/h.
2. To decide before the handoff, new in this branch. From 3 m/s told wind the experiment ends after its one-hour settle and the person's press is used up.
   Line: `_begin_step_phase` -> `_unadoptable` -> `abort`. Default slab and default radiator house: +-11 % at 3 m/s, +-13 % at 4, +-16 % at 5. The base ran these nights (and adopted 9, 12, 15 % too much loss at weight 0.36 to 0.41).
   Should: wait for a calmer night as it does for a colder or dearer one, and say that the wind is why.
