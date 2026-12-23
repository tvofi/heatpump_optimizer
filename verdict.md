Fix review: blocked ea1c5325e21dffadca1f80ff5b648130a806c64d wrong-caption: the COP tile this repair adds says "no heat right now" or "idle" beside a positive Heat output

Round 2 of this review: the delta 5f34c4dd35..head (the repair 057b0fd6a5), against the visual review's 14 findings. The head's merge commit adds nothing to the repair's tree. All 14 findings are resolved as asked; the block is on a caption the repair itself added.

## Blocking

1. **`processCopTile` gives a false reason for a missing COP.** Its last fallback is `process.no_heat`, and `process.idle` comes before it, and neither looks at the heat figure. A COP sensor that reads 0 therefore puts a false sentence next to the tile that contradicts it.
   - Reader sees: "Heat output 7.4 kW measured", heat pump "running", and "COP now — no heat right now" (`ev/blocking-cop-caption.png`).
   - Where: a COP sensor is assigned and reads 0, and no COP can be calculated, because the heat is only assumed or the electricity meter is absent or reads 0. An install with an electricity meter, no heat meter and a COP sensor at 0 reads "7.4 kW assumed" beside "no heat right now".
   - Measured over 1440 combinations of six sensors on one plant (`ev/reviewer_grid.mjs`, `ev/grid_head.txt`): 40 say "no heat right now" beside a positive Heat output. 18 say "idle" beside one; in those the switch reads off while the heat reads positive, so the inputs themselves disagree. 4 say "no heat right now" with the pump's own state "unknown" and no heat figure at all.
   - At 5f34c4dd35: 0 of 1440. The tile was left out there, so this is new in the repair.
   - Closes it: say "no heat right now" only when the heat figure is known and not above zero, and "idle" only when no positive heat is shown. For the rest, leave the tile out as before or use a true word. Add the COP sensor at 0 to the "process view COP" check, which today only varies the heat meter.
   Carry: none, repaired in this pull request

2. **Three lines the repair adds for cooling can be removed with no check going red.** Each changes what is drawn (`ev/survivors_drawn.txt`, head and mutant side by side), and each was applied alone to the card at this head (`ev/mutants.txt`).
   - `&& !dhw` in `processRunState`'s `cooling`: without it, charging hot water in a "Cool + DHW" mode is titled "Cooling output" and lights the Cooling box.
   - `|| (coolingMode && (heat || 0) < 0)` in the same function: without it, a cooling pump seen only through a signed heat meter reads "idle" and "Heat output -7.4 kW".
   - `Math.abs(meterQ)` in `processFlows`: without it, the heat pump's flow from a signed meter goes from "7.1 L/min calculated" to "16.7 L/min assumed".
   - Closes it: two states in the "process view cooling" block, hot-water charging in a cooling mode and a signed meter as the only reading, the second also asserting the flow's provenance.
   Carry: none, repaired in this pull request

## The visual review's findings

| finding | at this head |
|---|---|
| 1 cooling | resolved: status, box, tile and COP differ from the same readings heating; right too for "Cool + DHW", stopped, and a signed meter |
| 2 raw key | resolved: "set" in six languages; no program key in any probe |
| 3 "to taps" | resolved: whole in the German and Finnish pictures; the edge check passes over 504 renders |
| 4 silent sensors | resolved: "no reading" against "not configured"; Stored and COP stay |
| 5 heat pump's figure | resolved: same figure as the tile, "electric 2.1 kW" under it |
| 6 negative COP | resolved for the defrost case; item 1 is the caption that replaced it |
| 7 to 14 | resolved: read from the before and after pictures and this review's own renders |

## What was run

- Visual step: 504 renders made here at this head (light and dark, 1280, 768 and 375 px, rows M01 to M27), every process-view browser check green, no text overlap, straddle or non-orthogonal pipe in the manifest. Contact sheets in `ev/`. Read at full size: cooling and heating, silent, defrost, the alerts, fault values, phone. The other cells were read only as contact sheets.
- The visual review's own harness is not published, only its pictures and text. The probes and the state grid here are this reviewer's; the matrix is the pull request's.
- Mutation proof: the new card checks on 5f34c4dd35's card give 17 red (the body says 16, for an earlier commit). The unmutated control is 71 of 71. The body's eight card mutants are all killed. My five others: two killed, three survive (item 2). For the Python lines, the body's four sites were probed with `mutant_run.py --probe`: 4 of 4 `PROOF` (`ev/proofs.txt`).
- `tests/card.mjs` passes; `tests/features_surface.py` 847 of 847; `env_drift.py --all` against the merge base: no unclaimed drift, no stale fixture; `card_drift.mjs`: 49 states moved and claimed, 1 identical.
- `VERSION`, the manifest and the release notes are untouched; no budget file moves. It merges into main without a conflict; both claim files print `MERGE-CLAIM: resolved`.

## Notes

- Note: root-cause-unanswered: the `CodeQL` check is red at this head. Alert 86 is new in this diff: `tests/card.mjs:17478`, `cssRule` escapes dots but not backslashes. It is harmless there, since the selectors are constants, but `pr-contract` asks the body to answer each alert, and the body names only alert 85. Carry: none, repaired or answered in this pull request
- Note: pending-ci: gate. Its red is "still being judged; their gate decides", from a run at the draft edit. `tests / mutation`, `closures`, `coverage`, two `fast` shards and `instrument-self-tests` were still running when read (`ev/checks.txt`). Carry: none, CI's own run decides

RESULT cop_caption cells=1440 no_heat_beside_heat=40 idle_beside_heat=18 no_heat_unknown=4 previous_head=0
RESULT card_mutants body=8 killed=8 reviewer=5 killed=2 survivors=3
RESULT renders=504 textOverlaps=0 straddles=0 nonOrthogonal=0
