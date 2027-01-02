INCOMPLETE

# R13-SEAM-ENTITIES

Branch `handoff-wip/r13-seam-entities`, from main 33fe6194ce. All nine findings are met: #5125, #5126, #5127, #5128, #5129, #5130, #5141, #5400, #5401. No carries. `BODY.md` and `TITLE.txt` lie beside this file. The coordinator's edit is the last commit, alone; its call and `mixing_valve.recommend_target` belong together, so the commit before it does not run by itself.

## For the owner

- **Plan sensors in Off.** ADR-R13-011 has them unavailable. The two *Plan* sensors stay available and read `no plan`, because the card takes the setup page, the schedule editor and the manual plan from their attributes, which Home Assistant drops from an unavailable entity.
- **Climate without a thermometer.** It stays unavailable, as `tests/entities.py` records (A3(e)). The plan's survey says it must stay usable and calls that a product decision. Not decided here.
- **After a restart** the plan's sensors are now unavailable until the first plan, where they showed 0 or nothing. That is in the body's release note.

## The live review's findings

All eight blocking ones, and its notes on a reason, on the tank's asked temperature and on two stale pins, are met: *Enable newly added entities*; wood, peak, headroom and solar; the second heat source; a restart in Off; `active_now`; a place to read the reasons (the Input Problem sensor's `waiting_for`); the card beside a tank thermometer; the predicted room temperature. Run with its `seam_entities_live.py` in the real core: with the setting off, 12 of 84 entities were turned on before the repair and 0 after. Off for three days against a restart in Off, seven kinds of house: what still differs is measured now or is the last solve's own outcome.

## Not met, or not seen

- `m9_worth.py` (#5401) cannot run to its end here: it calls `recommend_target` with arguments that are gone. Its count, three reasons for one target, is one by the new check.
- `m4_defaults.py` and `m8_card.mjs` cannot see the repair: the first keeps its own registry, the second gives the card a sensor without attributes. `m8_card.mjs` reads 16 of 20, 7 on main. `dev/audit/harnesses/r13_entity_gate.py` asks the same of the real parts.
- Where a person had new entities kept off and later allows them, the next set-up turns on those whose input is there. The registry holds one word for both reasons.
- On a heat curve with only a state topic, both entities show 0.0 before the first message, as on main.
- The warm-start branches of #5401's finding are left: the judge dismissed that half.
- The reasons are codes, such as `new_plan`, on the sensor's page. The card does not list them in words.

## Overlap

`handoff-wip/r13-repairs-joined`, `handoff-wip/r13-hotfix-freq-split` and main merge with this branch without a conflict.
