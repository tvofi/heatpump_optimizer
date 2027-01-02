Fix done: 3facc7a1c2a6aff5d9d1608a8fc09ffe2eee05d3

# R13-COP-LEARNER (#5116 #5133 #5256 #5257 #5274)

Branch: `handoff-wip/r13-cop-learner` at the head above, with main merged in. All five findings are repaired; the group has no carries. TITLE.txt and BODY.md stand beside this file. No pull request was opened.

## The points that were open
- Home 284: cured. The watch was fed only the rows a fold's gates let through, which stand near the ask at any scale; it now reads every measured interval. A draw at the pump's maximum also counts where the ask left room for it. 480 random homes on both trees: mean errors of 284, 208, 357 and 427 are now +0.000, +0.000, +0.019 and +0.001 against main.
- One other home is worse than main by more than 0.02: 40 (0.216 against 0.184), an on/off pump asked for its maximum four times in five, update from a stored scale. Its true scale is 1.3; main stands at the limit of 1.6, this at 1.0. Not cured: after the scale went back to the configured one, one walk was read as an echo by chance and the finding was void 12 intervals later. **This is the one case against the rule that no house may be worse off; the decision is the lead's.**
- The house loss beside a scale put back: measured in a closed loop with the real optimizer, stored scale 1.6 and loss 1.4, 12 days at 0 and -7 C. The loss is right again about three days after the scale. In between one day peaked at 21.7 and 21.9 C (main 20.5 and 20.4). Afterwards -7 C runs 18.7 to 20.5 C, as a house newly set up on main does (18.8 to 20.6); main with both errors runs 19.2 to 20.6. At -7 C the 12 days cost 246 against 260, at 0 C 116 against 123. Not repaired here: what starts over together belongs to R13-LEARN-EVIDENCE.
- An empty answer on the heater question (note of 01:50Z): fixed. Only *Yes* tightens the stove limit. So #5256 is mended only in homes that answered *Yes*; the others keep main's limit.
- L7: the docs line is written (docs/configuration.md): an upside-down map stored earlier stays in use, check its rows.
- Ledger: no unpinned site. 82 added sites killed (5 of them driven again after a rewrite), 2 equivalent with reasons. The driver was this group's section of features_model.py with what it needs, cut out by a script, and guard_pins.py.
- `_interval_space_power` with R13-LEARN-EVIDENCE: keep its `return 0.0 if ... at_rest(...) else None` and this branch's `draw_with_element_kw(...)` as the last line. The hunks do not overlap in meaning. Their merge was not built here.

## Measured
- Finders' harnesses, main then head: #5133 error over the meter's 11.67, 0.00 (heat-led control 1.00, 1.00); #5256 1.61 and 1.89, 1.00 and 1.00; #5257 1.29 kW, 0.00; #5116 2, 0; #5274 1.26, 1.00. The harness of #5274 stops at the head where it types an upside-down map, which is now refused; its ratios were read with that one check passed over.
- Null control, 48 houses: 0 moved in each of the five arms that may not move, 48 in the one that must.
- Architecture score: dS +0.0035, `coord_footprint` 2070 to 2065. No budget rises; three are recorded lower.
- prepr (code steps and closures skipped as ordered): rc 0 at this head.

## Gate
Whole scoped gate at a38bdbd673ec: every script green but class_ratchet (one new silent-zero seam in the watch), repaired since. Ran again at this head: class_ratchet, features_model, guard_pins, config_flow_steps, typing_ruler, structure, doc_claims green; entities 1 of 3533 red, the template arm, red on main too (D16.md, 8 tokens over its cap). The other scripts were not repeated after the repair, which changes the form of one branch in plan_echo.py, one Swedish text pair and the pins; the null control and six random homes give the same figures before and after.

## Not as the brief asks
- The coordinator edit is one commit of its own (cf5ef471b81b), but not the last: main was merged and the watch repaired after it. Reordering needed a forced push over the published branch, which this box's permission check refused, and it was not worked round.
- The reviewer's other probes (p20 to p24, p5) were not repeated at this head. The 480 homes ran before the last two rewrites of the watch's form; six of them were repeated at this head.
- Read by the second reader and left as on main: readers that ask the efficiency at the outdoor temperature alone (the battery view, system identification, scenario savings).
