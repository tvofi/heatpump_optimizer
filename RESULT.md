INCOMPLETE

Review of everything but the engine at 948da55b12ecec673ed78b4488912f4f82f06f70. No verdict yet. Checkpoint 5.

New since checkpoint 3:
- **Optimality is red, on Haswell and SkylakeX:** `dhw|one|winter_narrow|shoulder` 0.147 % against 0.1 %; 0 % at d3371c25c8. No user is hurt: the head's plan is 0.6 % cheaper than d3371c25c8's (18.931 against 19.050). The cell needs a stated limit in `_CERT_BARS`. out/cert_cell.txt
- **doc_claims is red:** docs/ figure dhw-demand-windows.svg no longer matches what the program draws. The base passes the same file, so this batch moved it. Regenerate and commit; it is neither production code nor under tests/, so no seat has it yet.
- **A check weakened without a true reason:** tests/card.mjs:18521 and :18219 asked for an external hot-water station in the process view and now take any hot-water tank. The head still publishes and draws a station (out/station_head.txt, out/shots/en-station-head-process-light-1100.png). Put the station back.
- **F stays open:** the old published target also passes features_surface.
- **G closed, commit 3d54748ca9:** not ten but all 56 claims compared with my own capture of main and head: every stated figure is right, no moved fixture is unclaimed but direct_flow_carnot, which is a may-drift entry. out/claims_3d54748c.txt
- **#4942 holds:** 96 limited solves over the four kinds of combi store with one, two and three zones (the unasked kind with three zones only), and 8 on separate tanks: no step over 3.000 kW; without the limit the same houses go to 5 kW. Checkpoint 4 said 37 cases, which was a miscount. out/cap_*.txt
- features_plan, with the stand-ins completed: 689 of 689 pass.
- Economics check of tests/stress.py: not loosened. out/economics.txt
- Scenarios of tests/stress.py judged neither against main nor 2ac50c3b08: all 54, list in out/unjudged.md.
- Checks lost in merges: out/lost_in_merge.md. 19 of the 25 pins hold on this head word for word, six have parts whose code is gone: out/lost_pins_on_head.txt.
- **tests/setup_outcomes.py is red, 4 of 87 arms of its self-test:** its combi fixtures still answer with the old checkbox. `stv_store_combi_hybrid` is refused instead of driven, `refused_combi_small_buffer` expects no refusal and gets none, and three combi tags of its taxonomy are empty. So the smoke test drives no combi hybrid house. The fixtures need the new `combi_store` answer. The two "over_max=0.5" lines are planted by the self-test, no plan does that.
