INCOMPLETE
R13-SEAM-ENTITIES, live review. Newest head read whole: 9c4d8447c6, against the merge base 4989674191. The fixer has not frozen a head, so this is no verdict.
All 11 findings sent so far are settled by runs of my own (FOUND.tsv); none is open at 9c4d8447c6.

How: seam_entities_live.py sets a house up in a real Home Assistant 2026.12.0 over its own registries and stores, walks it through 12 situations of a day and lays base against head. seam_card_live.mjs draws the card from the same states.
In every house the entity id, unique id, name key, class, unit, state class, options, category, enabled state and features are the same at both ends, and so are the log lines. What differs, and why:
- with a plan past its limit, and from a start until the first plan, ten sensors and, where present, the predicted room, the wood pair and the solar surplus are unavailable; the two Plan sensors say "no plan"; six attributes of the climate entity are null (#5141)
- Input Problem has waiting_for, each unavailable entity and its reason (#5130); Last Optimization has plan_stale and plan_stale_limit_minutes
- the heat curve's read-back is null without a topic and shows with a state topic alone (#5129)
- DHW Temperature's dhw_required_temperature follows the window of now when no plan is in force
Update from v12.0.0 with the registry filled: no entity gone, renamed or new, same calls to the pump; an input added in Options before the update gets its entities turned on, with one more set-up (#5128).
Failed first refresh, new and after an update: the entry retries, then the same entities; until the first plan the plan sensors are unavailable.
