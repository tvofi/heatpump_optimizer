Fix review: merge 27de281a295b5c6eab9898dc1331e1bb68c5778d

Second review of #4853, by delta: `git diff 92f5094d 27de281a`. The SHA read is 27de281a295b5c6eab9898dc1331e1bb68c5778d, the tip of handoff/r12-fix-4853. It is not on the pull request yet, whose live head is adf2db0b14. 92f5094d's own content is judged on #4842 and #4857. The finding checked is the block at bc7a794f6e.

## The prior block

1. **Resolved: the minimum run on a climate supply switch.** `inputs.reads_on` holds the rule and `pump_arbiter.supply_on` applies it for `_held_for`, `block_link`, `_pump_off` and `frost_hold.gate`. No other code reads the switch's state but `early_cutoff._cycle_guard`, which asks a narrower question and says so.
   - The first reviewer's `climate_switch.py`: `min_run_lost` 0 at main, 5 at 92f5094d, 0 here. Here its one call to the deleted `switch_reads_on` is renamed to `supply_on` (`ev/climate_switch.head.py`). The controls, `switch` on and off and `climate` heat and off, give the same hold answer at all three.
   - The missing check exists: `tests/block_duty.py` drives every domain of the slot. The first review's survivor, main's rule put back in `_held_for`, is now killed.
   - The early cut-off now cuts a `climate` in `heat`, which main never did. The body states it. The existing refusals stand before the write, and the next plan cycle clears the cut and writes the plan's command (read, not driven).
2. **Resolved: #4710's open class.** The finder's `M8-D_config_reads.py --enumerate` returns 48 reads at main, 33 at 92f5094d and 16 here. The body dispositions all 16, and I read each one: 14 are truth tests; `quick_setup.stored_answers` asks whether a volume was recorded; `repairs._offer_schema` reads the submitted form.
   - `residual_reads.py`: 2 disagreements at main and at 92f5094d, 0 here.
   - `M8-D` disagreements 23, 0, 0; null disagreements 0 at all three.
   - The numeric table the rule cannot see is named in the body, with its two differences on a stored 0, and a check pins the 0 l tank.
3. **Resolved: the docs row.** `docs/configuration.md` no longer lists price source and weather on that page.

## Other steps

- Mutants, 19 by hand (`ev/mutants.txt`): 17 killed, the inert edit survives as it should, and one survives, named in the notes. Every edit the body names for the repair that I repeated is killed by the script it names. `presets ratio raw` survives `features_surface` and is killed by `config_flow_steps`, which owns it.
- The merge 2308d27fde re-made from its two parents gives the identical tree. No production line changes after the pin commit.
- Scripts passing here: block_duty, features_surface, features_inputs, features_model, config_flow_steps, manual_plan, structure, class_ratchet, typing_ruler, comment_ratchet, wood_advisor, doc_claims, and dst_checks under the zone `features.py` sets.
- `tests/entities.py` exits 0 here, both new P2 owner entries with their plants included; the FAIL lines in its output are its self-tests' planted fixtures.
- `env_drift.py --all origin/main`: no unclaimed drift, no stale fixture, 57 scenarios. `VERSION`, the manifest version, the notes heading and the goldens are untouched by the delta. The merge with origin/main ed93672c04 is clean.
- Architecture score for the delta: dS +0.0000 NULL, as the body says. The two structure rows that move go down, by 8 and by 1 line.
- No CI has run on this SHA. The checks at adf2db0b14 read cancelled, and the stand-in run for this SHA stopped at HEAD-MOVED. Not run here: `tests/features.py`, `tests/stress.py`, `tests/harness_headers.py` and the mutation lane; the body's figures for them are not verified by me.

## Notes

- Note: test-gap: the scenario source and template now come from `EntryConfig` in `validate_scenario_input`, and no check I ran fails when the source is read raw (`scenario source raw`, `ev/mutants.txt`). Driven at both ends over 35 stored pairs, only damaged values change, and they now validate as the default they are run with (`ev/scen.base.txt`, `ev/scen.head.txt`). The body's mutation proof does not claim this line.
  Carry: dismissed: only damaged stored values are affected
- Note: rule-reach: the new `option_reparse` entry sees a coercion only where it wraps the read. `thermal_model.configured_flow_min_lift_k` binds the read to a name first, so neither that entry nor the finder's rule returns it, and it reads a stored 0 as 5 K where `EntryConfig` reads 0.0. It is the same on main, the selector starts at 0.5, and no reader takes the `EntryConfig` field (`ev/rawget.head.txt`).
  Carry: dismissed: unreachable value, unchanged from main
