Fix review: request-changes 04b1515cfc1898970e51d47c228030ee41f2e3e3

# R13-MESSAGE-PATH, review e, delta over 6b587fdfbd2d. Answers probe/pre-t-review-r13-message-path-final (there is no -c ref)

## Blocking
1. **New here: with zone groups the plan's warning is held to the wrong floor, and a cold house is not told.** `notifier._held_floor` takes `floors_at(...)[0]`, the first group's minimum; the plan's `room` is the mean of all groups by area (`zone_groups.house_temperatures`). Real coordinator, real plans, -10 outside (`dead.py`): a small garage without emitter first (minimum 10), living room minimum 19, the pump dies. At 6b587fdf the message comes 5 h later at 17.4. Here nothing has come after 10 h, at 15.4, and would not before the plan's coldest mean is half a degree under 10. The same with a hall of minimum 15 first whose living-room circuit dies: living room at 15.4 after 10 h, and 12.9 after 17 h with a larger such room first, and no message of any kind (6b587fdf: told); the cold alarm reads the first zone only, as the design rules, so the plan's warning is all such a house has. The builder names the cause ("the first group's floor can lower it") but not this effect. The body and docs/automations.md ("held to the floor in force") are then untrue for such a house. No check reaches it: the last group's floor in place of the first survives the section. Wanted: the groups' floors by the same area weights as the plan's `room`, and a check with an unheated low zone first. Tried: the garage house is told at 17.0, the hall house at 17.4, and a healthy house of 15 and 19 gets no message in 16 h. Carry: R13-MESSAGE-PATH

## The two blocking points before
- Floor in force: closed for a house without groups. `week_hol.py` 0 messages in 7 days, `week_floor.py` Economy 0 in 3 days; the old events still fire. Open with groups, see 1.
- The line that feeds the cold alarm: closed. Held value, mode Off and house minimum, each planted alone: each refused by its own check.

## Houses of my own (pump dies; hours after, room then)
| house | plan's warning | cold alarm |
|---|---|---|
| plain, minimum 19 | 4 h, 17.8 | 12 h, 14.7 |
| Economy | 8 h, 16.2 | 12 h, 14.7 |
| away at 16; holiday dates at 16 | 3 h, 15.0 | 11 h, 12.1 |
| Economy, holiday dates, dead sensor, room list | 6 h, 13.9 | 11 h, 12.1 |
| dead sensor, no list | "no thermometer read" at once after its hour | cannot, and says so |
| zone groups, unheated garage first, room list | never (also at 6b587fdf, no sensor of its own) | 12 h, 14.7 |

## Checked
At the head, whole: features 6454, entities 3535, features_surface 1646 pass; class_ratchet 27 classes, 0 failed; structure and doc_claims 493 pass. Own mutants: 8 of 9 killed (`mut.py`; the open `get_messages` by 26 checks of the whole script), the ninth is point 1. The refused sign-in sentence reads right in six languages. VERSION, manifest, notes and golden files untouched. Not run: a phone, a real core, archscore, the whole gate.
Docs: floor the warning names, who may call get_messages, refused sign-in text | README, docs, strings, blueprint | false: docs/automations.md on the floor in force, with zone groups
- Note: conflicts with main in 19 files, the same 19 as at 6b587fdf; the joining seat resolves them. Carry: R13-SEAM-NOTICES
