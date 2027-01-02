Fix done: 93e0b45e0f0df41e0b78bce9fc550e5d98f69b25

# R13-SEAM-ENTITIES

Branch `handoff-wip/r13-seam-entities`, from main 33fe6194ce. Met: #5125, #5126, #5127, #5128, #5129, #5130, #5141, #5400, and the half of #5401 that the judge let stand. No carries. `BODY.md` and `TITLE.txt` lie beside this file. The coordinator's edit is the last commit, alone; its call and `mixing_valve.recommend_target` belong together, so the commit before it does not run by itself.

## For the owner

- **Plan sensors in Off.** ADR-R13-011 has them unavailable. The two *Plan* sensors stay available and read `no plan`, because the card takes the setup page, the schedule editor and the manual plan from their attributes, which Home Assistant drops from an unavailable entity.
- **Climate without a thermometer.** It stays unavailable, as `tests/entities.py` records (A3(e)). The plan's survey says it must stay usable and calls that a product decision. Not decided here.
- **After a restart** the plan's sensors are now unavailable until the first plan, where they showed 0 or nothing. That is in the body's release note.

## The live review's findings

All blocking ones and the notes are met but the two named below: *Enable newly added entities*; wood, peak, headroom and solar; the second heat source; a restart in Off; `active_now`; a place to read the reasons (the Input Problem sensor's `waiting_for`); the card beside a tank thermometer; the predicted room temperature; a step that no longer runs, in Auto and Economy. Run with its `seam_entities_live.py` in the real core: with the setting off, 12 of 84 entities were turned on before the repair and 0 after. Off for three days against a restart in Off, seven kinds of house: what still differs is measured now or is the last solve's own outcome.

## Not met, or not seen

- `m9_worth.py` (#5401) cannot run to its end here: it calls `recommend_target` with arguments that are gone. Its count, three reasons for one target, is one by the new check.
- `m4_defaults.py` and `m8_card.mjs` cannot see the repair: the first keeps its own registry, the second gives the card a sensor without attributes. `m8_card.mjs` reads 16 of 20, 7 on main. `dev/audit/harnesses/r13_entity_gate.py` asks the same of the real parts.
- Where a person had new entities kept off and later allows them, the next set-up turns on those whose input is there. The registry holds one word for both reasons.
- On a heat curve with only a state topic, both entities show 0.0 before the first message. On main only the sensor does. To tell "no report yet" from a reported 0 the coordinator needs one more attribute, which raises `coordinator_attrs` and two limits beside it. Not taken.
- Adding an input in Options can leave the plan's sensors unavailable until the next solve, where the second reload ends the running one. Read by the second reader from the code, not run.
- The warm-start branches of #5401's finding are left: the judge dismissed that half.
- The reasons are codes, such as `new_plan`, on the sensor's page. The card does not list them in words.

## Before the pull request

- **Licence box.** It is unticked in `BODY.md`. Whoever opens the pull request makes that statement. It is the only thing `prepr.sh` refuses, with the code steps and closures skipped as the brief says.
- **Runs.** The pins are my own runs: 53 sites pinned, one triaged as equivalent, `--max 0` passes. The servers' run at e745b7323d is older than this head.
- **Replay.** `cycle_cost` was over its limit for two fixtures with four jobs beside it. Main was over the same limit for synthetic-dhw-only in the same minutes: cpu 3.02, limit 2.708. Read it once on a quiet machine.

## Overlap

Main and `handoff-wip/r13-hotfix-freq-split` merge with this branch without a conflict. `handoff-wip/r13-repairs-joined` conflicts in one place: both add their section at the end of `tests/features_surface.py`. Keep both. The ledger merge resolves the two tables and asks for `tests/structure.py` again on the joined tree.
- For the v12.1 join: record the goldens `coord_grid_fee`, `coord_minimal`, `coord_pv_forecast_sensor` and `coord_two_zone` on the joined tree. Their `waiting_for` lies on lines that the NOTICES and MESSAGE-PATH groups change too.
