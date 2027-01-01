Fix done: 788116a2e0b95a6f8f0b361e7511e1d60c1474cc

Branch `handoff-wip/r13-hotfix-floor-reason`, merge base 2c64fe34c4503cd03de6a694d60c81cb6c48ed44. Ready for its fix review.

- The card now says: "..., and its minimum is 21 °C. The mold guard has raised that minimum from 19.5 °C." One sentence per source (mold guard, margin for forecast error, room below its target), in six languages.
- `why_now` floor gains `configured_c` and `raised_by`, both from the arrays the solve used. Old fields are unchanged.
- The repair notice for a plan under the comfort floor now says the floor can be higher than the setting, and why. It names the possible sources, not the one in force.
- Labels `comfort_floor` and `room_floor`, the narrative and the what-if view are unchanged: they show no limit as a number.
- When the margin and the room lift are both on, they add up; the larger one is named.

Checks:
- `prepr.sh` on BODY.md: rc 0, scoped, code and closure steps skipped as ordered. The red history was not read here.
- Scoped gate: 41 scripts ran once, at 3d5815ae5f; 38 green. entities, doc_claims and structure were red there for test placement, one long comment and an unrecorded gain. All three were repaired and rerun green; no production file changed after that gate. The whole gate was not run a second time.
- Mutation: 18 new sites killed and pinned, 0 left; `--max 0` accepts. Six stale pins dropped. The pin run used three drivers: guard_pins, features_surface, features_plan.
- No golden moved, no budget raised, `module_excess_loc` down by 3.
- `card_browser.mjs` was not run here; CI runs it.

Overlap: #5063 is merged. This head merges with main at c2da67a40c without a conflict, so main is not merged in. On that merged tree the card tests, guard_pins, features_surface, the new section of features_plan, structure and the mutation table were run; results: merge rc=0;plan-section rc=0;guard_pins rc=0;structure rc=0;mutation rc=0;surface rc=0;card rc=0 ALL CARD CHECKS PASSED;
