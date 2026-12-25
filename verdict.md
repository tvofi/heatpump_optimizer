Fix review: merge 98ce470e4953d1451e6f63e8ee6fc4c5090339bc
pending-ci: gate

Group R12-SIMPLIFY-P15, first round. Merge base 381da76e7e8f303993c2fafa6b79775b8ae1e422. Scope: the P15 rows of decisions.tsv at audit/r12-special-cases-judge b752a0e03207.

## What was measured here

The judge's rows carry no harness ("read"); the probes below are the reviewer's own, one-off, not in the tree.

RESULT differential, base against head, one seed, same inputs: breach causes 40000 cases, 0 differ. encode_row 40000 cases with hostile values, lengths, stamps and metadata. Differences are only these: stamps in 1970 and 2101 refused (302 + 307); an all-zero-after-rounding snowfall column left out (2148); a wrong-length snowfall column with nothing positive left out instead of refused (121); a None column refused as ValueError where the base raised TypeError (1641). The first three are declared in the body. No other input class changed.
RESULT golden drift, env_drift.py --all against the merge base: 57 scenarios, no unclaimed drift, no stale fixture, rc 0. Claim files untouched, and nothing needed claiming.
RESULT array lengths: all 28 publish_causes calls made by features_surface.py (23 with caps, 2 with an Off mask, 1 with reasons, 14 naming a cause) and the 7 made by features_inputs.py had arrays covering the plan. By reading, both production callers (the solve record and the what-if) build caps, reasons and the Off mask at the length of the price horizon. Removing the two length guards is sound for them.
RESULT head: debug_collect 236, features_inputs 256, features_surface 1205, finite_boundary 164 checks, all pass. structure.py rc 0, class_ratchet.py rc 0, archscore dS +0.0000 NULL.
RESULT merged with origin/main 659aa761 locally: merges without conflict; debug_collect 236, features_inputs 290, features_surface 1319 checks, all pass.
RESULT VERSION, manifest, notes, goldens, closures and budgets: not in the diff.

## Mutation proof

Null: an unmutated copy passes. Twenty-three hand mutants, twenty-one killed. Killed: the except in record_solve, the reader call in encode_row, the metadata normalisation, the snowfall test (off, >= 0, > 1), the datetime guard, the awareness guard, the year range and its bound, the unknown-price mask, the forecast load's repair, _recording without final and without closed, the breach floor bound and its default, the nameplate arm and its bound, the Off mask, the quiet-window floor, and the merge the judge refused (a floor for every pump). Survivors: notes 1 and 2. The driver was run with --list only; its table was not re-run here.

## Scope

- KEEP rows: quiet_windows.py and silent_mode.py are unchanged and got a check. That check fails on the merge the judge refused.
- M46b left out: accepted by reading. The boost overlay rewrites space_reason, heat_pump_on and power after the pin, so a duty stored at the pin could go stale.
- py3-15 left out: confirmed by running. debugger._finite and entity._finite differ on an array, a set, a tuple and a mapping proxy, so merging them would change values.
- Special cases: none added, no constant added. The one new rule, a refused row is dropped and not raised into the solve, is general.

## Combination matrix

The diff touches no plan input, solver, plant model or write, so no D12 row has a number that can move. The null control is the 57 unmoved goldens plus the 40000 equal breach causes; no plant replay was run. The rows that do reach the diff (collection on or off, price source, optional columns, cap kinds, Off steps, pump floor, mode block) are in the body, each with a test.

## Findings

1. Note: test-gap: horizon_summary with its sort removed passes debug_collect.py, because the check's two rows are already in time order. The base check had the same order, so this is not a loss. Swapping the two rows pins it.
Carry: dismissed: weakness already in the base check, behaviour unchanged
2. Note: test-gap: the judge kept levels_clamped because a general floor would refuse installs whose control is not declared. The new check drives a declared on/off and a declared modulating pump on a switch, not a setpoint-only pump with no modulation declared. A mutant applying the floor to those passes features_inputs, features_surface, features_actuation, guard_pins and manual_plan. config_flow_steps fails on it, but over the config key's listed default, not the floor. features.py and features_plan.py did not finish under this mutant, so they are unread. Production is unchanged and correct; one more row in the new check would pin the reason.
Carry: dismissed: production unchanged here, optional extra row
3. Note: observability: record_solve drops a refused row with no log line. An encoding fault that used to fail the solve would now show only as missing forecast rows in the bundle. Not failing the solve is right; a debug line would name the cause.
Carry: dismissed: diagnostic record only, no control effect
4. Note: body-figure: the body does not list that a None column is now refused as ValueError, not TypeError. No production caller passes one.
Carry: dismissed: paperwork without behavioural effect

## Not checked

The gate and mutation table (left to CI), the body's red history, and its line and branch counts. The body's stress.py failure on the base was not reproduced here.
