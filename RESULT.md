RCA done

# Root causes of R13-HOTFIX-LIVE-1: seven defects, five causes

Every defect was reproduced on v12.0.0 and tried at the fix, `4989674191b5`. Process states are those of `defect-root-cause.md`.

| defect | caused by | found_by | owned_by | state | countermeasure or refusal |
|---|---|---|---|---|---|
| #5064 set-point climbs | #4972 (v11.3.3) for the rounding; see 1 below | live; D16-s2-71 on its own | D16 | c | none new: the check of #5792; rest in R13-SEAM-POWER-LOOP, grid in R13-SEAM-WRITE-DOOR |
| #5065 hot water in a quarter that is over | original (not bisected) | live | D16 | a | none new: the checks of #5540 |
| #5079 hot water in a running quarter refused | #3869 (v10.1.9) | live | D16 | c | none new: the checks of #5540 |
| #5066 limit without its source | #4937 (v11.3.1) | live | D4 | a | none new: the checks of #5077; list of limits in R13-CAPS-AND-FLOORS |
| #5067 emitter learner trusts one sample | #5016 (v11.3.4) | live; D15-s2-78 | D2 | c | none new: the check of #5081; rule in R13-EMITTER-KNOWN and R13-SEAM-LEARN-EVIDENCE |
| #5070 buffer loss nobody learned | #27 (v3.6.1) for the value; #5033 kept it | live; D15-s2-79 | D1 | c | none new: the checks of #5075; rule in R13-EMITTER-KNOWN |
| #5138 two floors, mixed heating, no plan | #5033 (v12.0.0), bisected | D12-s2-04 | D12 | c | none new: the solve in #5792; one steady house in R13-SEAM-STEP-KERNEL |

**Shared causes.** #5065 and #5079: nobody counted how much of the running quarter is left. #5067 and #5070: a learned figure was used without weighing its sample count. The other three stand alone.

**What links the five.** No test or finder brief varied the input that mattered: the entity's step, the solve's duration, the sample count, the number of emitters on a floor, a limit raised above its setting.

## Needs a decision or a correction

1. **#5064's "since v11.3.3" is not confirmed.** On 240 simulated houses v11.3.3 uses less energy in total than v11.3.2 at every step size (1 K: 273.6 against 283.0 kWh). The rounding is #4972's, and it cancels most of that change's gain on coarse steps. The issue's 0.89 to 0.93 kWh for the older law was not reproduced here.
2. **#5064 still climbs at the fix where no start hysteresis is read** (3.68 kWh in the first hour, as v12.0.0). #5792 states this.
3. **Two more figures have #5070's shape at the fix:** the hot-water standby rate once its anchors are stored, and the house heat-loss scale. With 0 samples both are kept. R13-EMITTER-KNOWN's list has hot water but not the house scale. No installation with such a value is known.

## One proposal, not built (instruments are frozen)

Narrow what exists: give the finders' universe the missing levels, and no new check.

| where | add |
|---|---|
| D12 step 1, `objective.json` population | kinds of emitter on a floor: one, two |
| D16 step 4 | entity step: 0.1, 0.5 and 1 K |
| D16 step 3 | a plan published after its first quarter, and one with less than the shortest run left |
| D1 step 2 | a stored learned value with 0 samples |
| D2 step 5 | a first sample that agrees leaves the plan alone |
| D4 step 1 | a limit in a sentence, in a house where something raises it |

- **Rungs.** Nothing to delete, and no repair can supply a level nobody listed. This is the third rung, so no refusal is needed.
- **Cost.** At 1 to 13 s a probe, about 13 levels take under 3 minutes a round if run singly. Crossing them with every other level would add thousands of pairs to today's 28,425: not proposed.
- **Gain.** The seven defects were open for 5.3 to 19.6 h each. Six of the seven were met by a user first.
- **Null.** The probes are silent at the fix, except for point 2. They were not run as a finder would run them.
- The briefs are policy, so the owner decides. Suggested carrier: R13-SEVERITY-TEXT, which lands before round 14's finders.

## Files

- One analysis per cause, on `refs/heads/handoff-wip/r13-rca-hotfixes`, `dev/audit/rca/`: `r13-rca-coarse-step.md`, `r13-rca-started-quarter.md`, `r13-rca-raised-limit.md`, `r13-rca-unsampled-figure.md`, `r13-rca-circuits-by-floor.md`.
- Here: `issue-<N>.md` for each defect, `probes/`, `logs/`.
- Not done: #5065's first release, a run of #27's loader, and the older power loop's own overrun. Chances in the cost tests rest on one escape each.
