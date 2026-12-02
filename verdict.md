Design review: approve c47e10a137151956d9df989f7e77488587251afc

Group R11-SEAM-learners, note design.md at c47e10a137 (revision 3, answering the part-1 fixer's BLOCKED.md at 8dea5bb8e5). This is a delta review of `git diff bee723ac4d..c47e10a137 -- design.md` (276+/94-), which touches §3.3, §3.5, §6, §7 and §9. Revision 2's sections stand on verdict 9e06a05e1a. Code read at c33242b84f. Nothing was re-run.

## Anchors, against c33242b84f

All of the note's new anchors hold.

- `coordinator.py:5005-5010` is the tracking gate in `_interval_space_power`.
- `const.py:293` is `COP_TRACKING_ERROR_GATE` 0.3. The same gate guards the COP fold at `accuracy.py:1385`, so §3.5 is right to refuse widening it.
- `accuracy.py:969` is `ScaleDither.levels`, `:847` is `DITHER_SEED` and `:1334` is `owed_scale`.
- `coordinator.py:6155` is the cycle solve's `SolveRecord` build. `coordinator.py:11051` is the what-if build.
- In `optimizer.py`: `SolveLimits` is at `:3146`, `optimize` at `:4463`, `_build_space_power_caps` at `:4924`, and `_run_bounds`/`_stage_box` at `:557`/`:605`. The `power_caps_extra` precedent is at `:590-595`.
- `cop_duty_floor.py:201-202` is the open-loop reprice.
- In `sysid.py`: `_slab_outcome` is at `:2715`, `slab_ua_adoption_halfwidth` at `:1178`, `_ridged` takes `width_kw` at `:1015`, and `SLAB_INTERCEPT_PRIOR_SD_KW` is 0.1 at `:584`.

## Shape against the findings

- **§3.3.** Each of the three terms is priced alone, with a null: all switches off reproduces the base on all 20 nights. The figures support what the note keeps and drops:
  - The attenuation term keeps liveness at 7 of 8 and takes `quantised_0.1C` and `white_0.02` to 0 admitted. Its scale-1 choice is the least scale that does this.
  - The autocorrelation factor drops liveness to 4 of 8 and moves no miss share. It is rightly not built.
  - The intercept width has no value that both reaches `biased_admitted` 0 and keeps 6 of 8. At 0.12 kW it reaches 2 of 57 biased and keeps 6 of 8. It is rightly not built.
- **§3.5.** The cause is measured with a control. The `gate_off_*` twins read 671 on every row, and the null twins' tally is 1. It is not a freeze reason, so routing it to carry 2's stage is correct. Under A the scale stays at base, so the tracking gap returns to the null's.
- **§9.** A keeps one owner of the decision to probe: `MeasuredCop`, beside the a2 dither it already owns. The coordinator only carries the band, and `SolveLimits` gains one None-default field. C precedes A and has its own agreement check against the open loop. A's null 1 (band collapsed) is a perturbation that would move the finding's control.
- A's status is `pending owner confirmation` until the ruling is in `dev/programme/RULINGS.md`. That matches CLAUDE.md's rule on another agent's instruction.

## Sibling designs

I grepped the 59 `design/*` refs for `SolveLimits`, `owed_scale`, `ScaleDither` and `_build_space_power_caps`.

- `design/R11-OUTSIDE-ROOMS-3B` (09049ddbbd) also adds a `SolveLimits` field, and sets it at both builds. That is an adjacent field and a different concern, not a second owner. §7's rule for open `optimizer.py` pull requests covers the order.
- `design/r11-outside-cop-source` (37fdcb7a13, today) leaves `owed_scale` unchanged.
- `design/R11-CARRY-DRAWMAP` reads `owed_scale` and does not redefine it.

No sibling claims the probe's ownership.

## Routed

- The told COP and outdoor widths are recorded at 0/0 as an orchestrator ruling under mandate 6893738184, whose scope is `all` per `dev/audit/rca/R11-RCA-3729-OPEN-AXIS.md`. I checked this as a recommendation against its measurement, and the measurement supports it. Every livable pair ((0.01,0), (0,0.25), (0.01,0.25)) leaves `admitted_past_bar` at 6, its no-member value. The first pair that moves it, (0.02,0.25), adopts 4 of 8. "Not built" leaves the tree unchanged, so this blocks nothing. The ruling's record in RULINGS.md is the orchestrator's. decision: owner
- The intercept-width refusal leaves D7-s2-02 open at `biased_admitted` 3. That is a liveness-against-bias trade (0.12 kW buys 3→2 for the check's spare night), so the owner should see it beside the told widths. decision: owner

## Notes for the fixer

- The gate_off arms that §3.5's acceptance and §6's carry-3 row rely on exist only at 95df731b72 (handoff-wip/r11-seam-learners). `cop_dither_fabric.py` at c33242b84f has none. Land them in the tree, cherry-picked and named in the body, no later than A's pull request, before quoting the acceptance. Carry: R11-SEAM-learners (item dr4-b1)
- The mutation target "the noise term's `d^2/12` floor must fail the quantised-night test" may not be killable. On a night quantised at 0.1 °C with nothing else in it, the fit's white residual variance is itself near `d^2/12`. Show the floor mutant killed, or build the test night so the fitted variance is under `d^2/12` (long runs inside one reading step), and say which. Carry: R11-SEAM-learners (item dr4-b2)
- A's "the cycle is reported back as not excited" needs a reader. Derive it from the published plan's first step set against the owed band, in `accuracy.py` or at the coordinator's carrier. Do not derive it from a new `OptimizationResult` output, so that the optimizer still owns nothing new. Carry: R11-SEAM-learners (item dr4-b3)
- §7's order rule lists open `optimizer.py` pull requests only. A also edits `accuracy.py` (`MeasuredCop`, `ScaleDither`), and `design/r11-outside-cop-source` is in flight on that seam. List open heads touching `accuracy.py` the same way, and name the order in the body. Carry: R11-SEAM-learners (item dr4-b4)
- The noise-term pull request moves its `tests/features.py` spans to the seam script that `features_freeze.py --seam` names (carry 16). If that is a new seam script, the `tests/ci_budgets.json` raise needs the owner's approving review, or the mandate with `## Raise justification` and an `Architecture score: dS` line. Ask before pushing. Carry: R11-SEAM-learners (item dr4-b5)
